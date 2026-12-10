"""Conta de quem usa o FeedBerry (UC01 Fazer login, UC02 Criar conta)."""

from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, ForeignKey, Index, String, event, text
from sqlalchemy.orm import Mapped, attributes, mapped_column, relationship, validates

from extensions import db

from .enums import Papel
from .tipos import DataHoraUTC, agora_utc, coluna_enum

if TYPE_CHECKING:
    from .equipe import Equipe
    from .feedback import Feedback
    from .lembrete import Lembrete
    from .meta_desenvolvimento import MetaDesenvolvimento


class UsuarioNaoPodeSerApagado(Exception):
    """Usuários não são apagados, só desativados, para o histórico não sumir."""


class AdministradorInalteravel(Exception):
    """O administrador fixo não muda depois de criado, e ninguém vira administrador (ADR-012)."""


class AdministradorSemEquipe(Exception):
    """O administrador não pertence a equipe nem lidera equipe (ADR-012)."""


# Campos do administrador que nunca mudam depois da criação.
CAMPOS_FIXOS_DO_ADMIN = ("nome", "email", "senha_hash", "papel", "ativo")

# Índice único parcial: no máximo uma linha com papel ADMIN. O WHERE vale
# igual no SQLite e no PostgreSQL.
SO_O_ADMIN = text("papel = 'ADMIN'")


class Usuario(db.Model):
    __tablename__ = "usuario"
    __table_args__ = (
        # Garante no banco o que o @validates faz na aplicação: e-mail em minúsculas.
        CheckConstraint("email = lower(email)", name="email_minusculo"),
        CheckConstraint("tentativas_login_falhas >= 0", name="tentativas_nao_negativas"),
        # ADR-012: o administrador não pertence a nenhuma equipe.
        CheckConstraint("papel <> 'ADMIN' OR equipe_id IS NULL", name="admin_sem_equipe"),
        # ADR-012: existe no máximo um administrador.
        Index(
            "ux_usuario_admin_unico",
            "papel",
            unique=True,
            sqlite_where=SO_O_ADMIN,
            postgresql_where=SO_O_ADMIN,
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(120))
    email: Mapped[str] = mapped_column(String(254), unique=True)
    # Só o hash scrypt (services/security.py). A senha nunca é guardada.
    senha_hash: Mapped[str] = mapped_column(String(255))
    papel: Mapped[Papel] = mapped_column(coluna_enum(Papel, "papel"), default=Papel.COLABORADOR)
    # use_alter: usuario e equipe apontam uma para a outra (membro e líder).
    equipe_id: Mapped[int | None] = mapped_column(
        ForeignKey("equipe.id", ondelete="SET NULL", use_alter=True)
    )
    ativo: Mapped[bool] = mapped_column(default=True)
    # Base para o bloqueio após 3 tentativas do fluxograma de login.
    tentativas_login_falhas: Mapped[int] = mapped_column(default=0)
    criado_em: Mapped[datetime] = mapped_column(DataHoraUTC(), default=agora_utc)
    # Quem cadastrou a conta (ADR-012): o administrador cadastra líderes, e o
    # líder cadastra colaboradores. Nulo para o administrador e para as contas
    # criadas antes do cadastro existir (inclusive as do seed).
    criado_por_id: Mapped[int | None] = mapped_column(
        ForeignKey("usuario.id", ondelete="RESTRICT")
    )

    criado_por: Mapped[Usuario | None] = relationship(
        remote_side="Usuario.id", foreign_keys=[criado_por_id]
    )
    equipe: Mapped[Equipe | None] = relationship(
        back_populates="membros", foreign_keys=[equipe_id]
    )
    # post_update nos dois lados do par lider/equipe_liderada (ver Equipe.lider).
    equipe_liderada: Mapped[Equipe | None] = relationship(
        back_populates="lider", foreign_keys="Equipe.lider_id", post_update=True
    )
    feedbacks_recebidos: Mapped[list[Feedback]] = relationship(
        back_populates="destinatario", foreign_keys="Feedback.destinatario_id"
    )
    feedbacks_escritos: Mapped[list[Feedback]] = relationship(
        back_populates="autor", foreign_keys="Feedback.autor_id"
    )
    metas: Mapped[list[MetaDesenvolvimento]] = relationship(
        back_populates="colaborador", foreign_keys="MetaDesenvolvimento.colaborador_id"
    )
    lembretes_recebidos: Mapped[list[Lembrete]] = relationship(
        back_populates="destinatario", foreign_keys="Lembrete.destinatario_id"
    )

    @validates("email")
    def _normalizar_email(self, _chave, email: str) -> str:
        return email.strip().lower()

    def desativar(self) -> None:
        self.ativo = False

    def __repr__(self) -> str:
        return f"<Usuario {self.id} {self.email} {self.papel.value if self.papel else None}>"


@event.listens_for(Usuario, "before_delete")
def _impedir_exclusao(_mapper, _conexao, usuario: Usuario):
    raise UsuarioNaoPodeSerApagado(
        f"O usuário {usuario.id} não pode ser apagado. Use usuario.desativar()."
    )


@event.listens_for(Usuario, "before_update")
def _proteger_administrador(_mapper, _conexao, usuario: Usuario):
    """O administrador é inalterável, e nenhuma conta existente vira administrador.

    Roda antes do UPDATE, dentro do flush: o erro desfaz o flush inteiro, então
    nada é gravado. O índice único parcial e o CHECK de equipe continuam
    valendo para quem acessa o banco sem passar pelo ORM.
    """
    historico_papel = attributes.get_history(usuario, "papel")
    papel_antes = historico_papel.deleted[0] if historico_papel.deleted else usuario.papel

    if papel_antes is Papel.ADMIN:
        alterados = [
            campo
            for campo in CAMPOS_FIXOS_DO_ADMIN
            if attributes.get_history(usuario, campo).has_changes()
        ]
        if alterados:
            raise AdministradorInalteravel(
                "O administrador não pode ser alterado (" + ", ".join(alterados) + ")."
            )
    elif usuario.papel is Papel.ADMIN:
        raise AdministradorInalteravel("Uma conta existente não pode virar administrador.")
