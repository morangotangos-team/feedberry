"""Acesso aos usuários, pelo banco de dados (ORM).

Mantém o método buscar_por_email e o mesmo formato de retorno de quando os
usuários ficavam no data/usuarios.json, para que o AuthService e as regras
de login não mudem.

Também guarda o cadastro de contas (issue #76, ADR-012): o administrador
cadastra líderes (cada um com a sua equipe) e o líder cadastra colaboradores.
Quem pode cadastrar quem é regra da camada de serviço (#77), não daqui.
"""

import unicodedata

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError

from extensions import ConexaoBanco
from models import Equipe, Papel, Usuario

# ADR-006: no MVP, publicador é o líder e receptor é o colaborador. O login
# usa o perfil e o banco guarda o papel do domínio; a tradução fica só aqui.
# Quando o canal líder <-> gestor entrar, este mapa deixa de ser um para um.
# O administrador (ADR-012) entra com o perfil "admin" (issue #77).
PERFIL_POR_PAPEL = {
    Papel.LIDER: "publicador",
    Papel.COLABORADOR: "receptor",
    Papel.ADMIN: "admin",
}


class EmailJaCadastrado(Exception):
    """Já existe uma conta com esse e-mail, ativa ou desativada."""


class EquipeJaExiste(Exception):
    """Já existe uma equipe com esse nome."""


class UsuarioRepository:
    def __init__(self, sessao=None):
        self.sessao = sessao if sessao is not None else ConexaoBanco.obter().sessao

    def buscar_por_email(self, email: str):
        """Devolve o usuário ativo com esse e-mail (sem diferenciar maiúsculas) ou None.

        Usuário desativado é tratado como inexistente, então não consegue
        entrar e recebe a mesma mensagem genérica do login.
        """
        email = email.strip().lower()
        usuario = self.sessao.scalar(
            select(Usuario).where(Usuario.email == email, Usuario.ativo.is_(True))
        )
        if usuario is None:
            return None
        return {**self._dados(usuario), "senha_hash": usuario.senha_hash}

    def buscar_por_id(self, usuario_id: int):
        """Devolve o usuário ativo com esse id ou None, no formato de
        buscar_por_email, mas sem o hash da senha.

        Usado pela sessão (ADR-009): o cookie guarda só o id, e a cada
        requisição o usuário é lido de novo. Assim, quem foi desativado
        depois de entrar perde o acesso na hora.
        """
        if not isinstance(usuario_id, int) or isinstance(usuario_id, bool):
            return None
        usuario = self.sessao.scalar(
            select(Usuario).where(Usuario.id == usuario_id, Usuario.ativo.is_(True))
        )
        if usuario is None:
            return None
        return self._dados(usuario)

    # ---------- Cadastro de contas (issue #76, ADR-012) ----------

    def email_em_uso(self, email: str) -> bool:
        """True se alguma conta usa esse e-mail, inclusive desativada.

        O e-mail de uma conta desativada não é reaproveitado: o histórico de
        feedbacks dela continua ligado àquele endereço.
        """
        email = email.strip().lower()
        return self.sessao.scalar(select(Usuario.id).where(Usuario.email == email)) is not None

    def equipe_nome_em_uso(self, nome: str) -> bool:
        """True se já existe equipe com esse nome, sem diferenciar maiúsculas.

        A comparação é feita em Python (casefold), porque o lower() do SQLite
        não converte letras acentuadas ("Ágil" e "ágil" seriam diferentes).
        """
        procurado = nome.strip().casefold()
        nomes = self.sessao.scalars(select(Equipe.nome))
        return any(existente.strip().casefold() == procurado for existente in nomes)

    def buscar_equipe_liderada(self, lider_id: int):
        """Devolve a equipe (id e nome) liderada por essa conta, ou None."""
        equipe = self.sessao.scalar(select(Equipe).where(Equipe.lider_id == lider_id))
        if equipe is None:
            return None
        return {"id": equipe.id, "nome": equipe.nome}

    def criar_lider_com_equipe(self, nome, email, senha_hash, nome_equipe, criado_por_id) -> dict:
        """Grava o líder e a equipe dele na mesma transação: ou os dois, ou nada.

        O líder também é membro da equipe que lidera (como no seed). Levanta
        EmailJaCadastrado ou EquipeJaExiste se o banco recusar por duplicidade.
        """
        lider = Usuario(
            nome=nome,
            email=email,
            senha_hash=senha_hash,
            papel=Papel.LIDER,
            criado_por_id=criado_por_id,
        )
        equipe = Equipe(nome=nome_equipe, lider=lider)
        lider.equipe = equipe
        self._gravar(lider, equipe)
        return self._dados_do_cadastro(lider)

    def criar_colaborador(self, nome, email, senha_hash, equipe_id, criado_por_id) -> dict:
        """Grava um colaborador na equipe informada. Levanta EmailJaCadastrado se o e-mail já existe."""
        colaborador = Usuario(
            nome=nome,
            email=email,
            senha_hash=senha_hash,
            papel=Papel.COLABORADOR,
            equipe_id=equipe_id,
            criado_por_id=criado_por_id,
        )
        self._gravar(colaborador)
        return self._dados_do_cadastro(colaborador)

    def listar_lideres(self) -> list[dict]:
        """Líderes com a equipe e o total de colaboradores ativos, em ordem alfabética."""
        colaboradores_ativos = (
            select(func.count(Usuario.id))
            .where(
                Usuario.equipe_id == Equipe.id,
                Usuario.papel == Papel.COLABORADOR,
                Usuario.ativo.is_(True),
            )
            .correlate(Equipe)
            .scalar_subquery()
        )
        linhas = self.sessao.execute(
            select(Usuario, Equipe, colaboradores_ativos)
            .outerjoin(Equipe, Equipe.lider_id == Usuario.id)
            .where(Usuario.papel == Papel.LIDER)
        ).all()
        lideres = [
            {
                "id": lider.id,
                "nome": lider.nome,
                "email": lider.email,
                "ativo": lider.ativo,
                "equipe": None if equipe is None else {"id": equipe.id, "nome": equipe.nome},
                "total_colaboradores": total or 0,
            }
            for lider, equipe, total in linhas
        ]
        return sorted(lideres, key=_ordem_alfabetica)

    def listar_colaboradores_da_equipe(self, equipe_id: int) -> list[dict]:
        """Colaboradores da equipe, ativos e desativados, em ordem alfabética."""
        colaboradores = self.sessao.scalars(
            select(Usuario).where(
                Usuario.equipe_id == equipe_id, Usuario.papel == Papel.COLABORADOR
            )
        )
        lista = [
            {
                "id": colaborador.id,
                "nome": colaborador.nome,
                "email": colaborador.email,
                "ativo": colaborador.ativo,
                "criado_em": colaborador.criado_em,
            }
            for colaborador in colaboradores
        ]
        return sorted(lista, key=_ordem_alfabetica)

    def _gravar(self, *objetos) -> None:
        """Commit único; duplicidade vira exceção própria, para o service não depender do SQLAlchemy."""
        try:
            self.sessao.add_all(objetos)
            self.sessao.commit()
        except IntegrityError as erro:
            self.sessao.rollback()
            mensagem = str(erro.orig).lower()
            if "usuario.email" in mensagem or "uq_usuario_email" in mensagem:
                raise EmailJaCadastrado("Já existe uma conta com este e-mail.") from erro
            if "equipe.nome" in mensagem or "uq_equipe_nome" in mensagem:
                raise EquipeJaExiste("Já existe uma equipe com este nome.") from erro
            raise
        except Exception:
            self.sessao.rollback()
            raise

    @staticmethod
    def _dados_do_cadastro(usuario: Usuario) -> dict:
        equipe = usuario.equipe
        return {
            "id": usuario.id,
            "nome": usuario.nome,
            "email": usuario.email,
            "perfil": PERFIL_POR_PAPEL.get(usuario.papel),
            "equipe": None if equipe is None else {"id": equipe.id, "nome": equipe.nome},
            "criado_em": usuario.criado_em,
        }

    @staticmethod
    def _dados(usuario: Usuario) -> dict:
        return {
            "id": usuario.id,
            "nome": usuario.nome,
            "email": usuario.email,
            "perfil": PERFIL_POR_PAPEL.get(usuario.papel),
        }


def _ordem_alfabetica(pessoa: dict):
    """Sem diferenciar acentos nem maiúsculas: "Ágata" vem antes de "Zeca"."""
    sem_acento = unicodedata.normalize("NFKD", pessoa["nome"])
    sem_acento = "".join(letra for letra in sem_acento if not unicodedata.combining(letra))
    return (sem_acento.casefold(), pessoa["id"])
