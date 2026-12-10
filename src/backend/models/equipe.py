"""Equipe: define quem é líder de quem (UC07, UC08)."""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import ForeignKey, String, event
from sqlalchemy.orm import Mapped, Session, mapped_column, relationship

from extensions import db

from .enums import Papel
from .tipos import DataHoraUTC, agora_utc
from .usuario import AdministradorSemEquipe, Usuario


class Equipe(db.Model):
    __tablename__ = "equipe"

    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(120), unique=True)
    # Único: uma pessoa lidera no máximo uma equipe. Opcional para permitir
    # criar a equipe antes de escolher o líder.
    lider_id: Mapped[int | None] = mapped_column(
        ForeignKey("usuario.id", ondelete="RESTRICT"), unique=True
    )
    criado_em: Mapped[datetime] = mapped_column(DataHoraUTC(), default=agora_utc)

    # post_update: a equipe e o líder apontam um para o outro, então o
    # SQLAlchemy grava o lider_id em um UPDATE depois de inserir os dois.
    lider: Mapped[Usuario | None] = relationship(
        back_populates="equipe_liderada", foreign_keys=[lider_id], post_update=True
    )
    membros: Mapped[list[Usuario]] = relationship(
        back_populates="equipe", foreign_keys="Usuario.equipe_id"
    )

    def __repr__(self) -> str:
        return f"<Equipe {self.id} {self.nome}>"


@event.listens_for(Session, "before_flush")
def _administrador_nao_lidera_equipe(sessao, _contexto, _instancias):
    """Recusa equipe cujo líder é o administrador (ADR-012).

    Fica no modelo, e não em CHECK, porque depende do papel guardado em outra
    tabela. Ser membro de equipe já é barrado pelo CHECK admin_sem_equipe.
    """
    with sessao.no_autoflush:
        for objeto in (*sessao.new, *sessao.dirty):
            if not isinstance(objeto, Equipe):
                continue
            # Confere o objeto e o id: quem mudou só um dos dois também é barrado.
            candidatos = [objeto.lider]
            if objeto.lider_id is not None:
                candidatos.append(sessao.get(Usuario, objeto.lider_id))
            if any(lider is not None and lider.papel is Papel.ADMIN for lider in candidatos):
                raise AdministradorSemEquipe("O administrador não pode liderar uma equipe.")
