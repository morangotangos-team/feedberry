"""Acesso aos feedbacks e aos pontos de melhoria, pelo banco de dados (ORM).

Só lê e grava. As regras de quem pode enviar, para quem, com que conteúdo e
quem consulta o quê ficam em services/feedback_service.py. Os dados saem daqui como dicionários,
como no UsuarioRepository, para que o service não dependa do ORM.
"""

from sqlalchemy import func, select
from sqlalchemy.orm import joinedload, selectinload

from extensions import ConexaoBanco
from models import Equipe, Feedback, Papel, PontoMelhoria, StatusPontoMelhoria, Usuario

# Pontos que ainda pedem atenção de quem recebeu o feedback.
STATUS_EM_ABERTO = (StatusPontoMelhoria.ABERTO, StatusPontoMelhoria.EM_ANDAMENTO)


class FeedbackRepository:
    def __init__(self, sessao=None):
        self.sessao = sessao if sessao is not None else ConexaoBanco.obter().sessao

    def listar_colaboradores_da_equipe(self, lider_id: int) -> list[dict]:
        """Colaboradores ativos da equipe que essa pessoa lidera (id e nome).

        Líder sem equipe, ou equipe sem colaboradores, devolve a lista vazia.
        O próprio líder nunca entra na lista.
        """
        colaboradores = self.sessao.scalars(
            select(Usuario)
            .join(Equipe, Usuario.equipe_id == Equipe.id)
            .where(
                Equipe.lider_id == lider_id,
                Usuario.id != lider_id,
                Usuario.papel == Papel.COLABORADOR,
                Usuario.ativo.is_(True),
            )
            .order_by(Usuario.nome, Usuario.id)
        )
        return [{"id": usuario.id, "nome": usuario.nome} for usuario in colaboradores]

    def listar_lider_do_colaborador(self, colaborador_id: int) -> list[dict]:
        """O líder ativo da equipe dessa pessoa (id e nome), em uma lista.

        A lista tem no máximo um item. Fica vazia quando a pessoa não tem
        equipe, a equipe não tem líder, o líder está inativo ou a pessoa é o
        próprio líder. É uma lista para ter o mesmo formato de
        listar_colaboradores_da_equipe (as duas são usadas pelas estratégias
        de envio, ADR-011).
        """
        equipe_do_colaborador = (
            select(Usuario.equipe_id).where(Usuario.id == colaborador_id).scalar_subquery()
        )
        lider = self.sessao.scalar(
            select(Usuario)
            .join(Equipe, Equipe.lider_id == Usuario.id)
            .where(
                Equipe.id == equipe_do_colaborador,
                Usuario.id != colaborador_id,
                Usuario.ativo.is_(True),
            )
        )
        return [] if lider is None else [{"id": lider.id, "nome": lider.nome}]

    def gravar(self, tipo, autor_id, destinatario_id, conteudo, anonimo, descricoes) -> dict:
        """Grava o feedback e os pontos de melhoria na mesma transação.

        Ou grava tudo, ou nada: se o commit falhar, nada fica no banco. Os
        pontos nascem com o status padrão do modelo (ABERTO).
        """
        feedback = Feedback(
            tipo=tipo,
            autor_id=autor_id,
            destinatario_id=destinatario_id,
            conteudo=conteudo,
            anonimo=anonimo,
            pontos_melhoria=[PontoMelhoria(descricao=descricao) for descricao in descricoes],
        )
        try:
            self.sessao.add(feedback)
            self.sessao.commit()
        except Exception:
            self.sessao.rollback()
            raise
        return self._dados(feedback)

    def listar_enviados(self, autor_id: int, limite: int) -> list[dict]:
        """Feedbacks escritos por essa pessoa, do mais novo para o mais antigo."""
        return self._listar(Feedback.autor_id == autor_id, limite)

    def listar_recebidos(self, destinatario_id: int, limite: int) -> list[dict]:
        """Feedbacks recebidos por essa pessoa, do mais novo para o mais antigo."""
        return self._listar(Feedback.destinatario_id == destinatario_id, limite)

    def resumir_enviados(self, autor_id: int) -> dict:
        return self._resumir(Feedback.autor_id == autor_id)

    def resumir_recebidos(self, destinatario_id: int) -> dict:
        return self._resumir(Feedback.destinatario_id == destinatario_id)

    def _listar(self, filtro, limite: int) -> list[dict]:
        # Autor e destinatário vêm no mesmo SELECT (joinedload) e os pontos em
        # um segundo SELECT para todos os feedbacks de uma vez (selectinload).
        # São sempre 2 consultas, não uma por feedback (N+1).
        feedbacks = self.sessao.scalars(
            select(Feedback)
            .where(filtro)
            .options(
                joinedload(Feedback.autor),
                joinedload(Feedback.destinatario),
                selectinload(Feedback.pontos_melhoria),
            )
            .order_by(Feedback.criado_em.desc(), Feedback.id.desc())
            .limit(limite)
        )
        return [self._dados(feedback) for feedback in feedbacks]

    def _resumir(self, filtro) -> dict:
        """Contagens de todos os feedbacks do filtro (sem limite)."""
        total = self.sessao.scalar(select(func.count(Feedback.id)).where(filtro))
        em_aberto = self.sessao.scalar(
            select(func.count(PontoMelhoria.id))
            .join(Feedback, PontoMelhoria.feedback_id == Feedback.id)
            .where(filtro, PontoMelhoria.status.in_(STATUS_EM_ABERTO))
        )
        return {"total": total, "pontos_melhoria_em_aberto": em_aberto}

    @staticmethod
    def _pessoa(usuario: Usuario | None):
        return None if usuario is None else {"id": usuario.id, "nome": usuario.nome}

    @classmethod
    def _dados(cls, feedback: Feedback) -> dict:
        pontos = sorted(feedback.pontos_melhoria, key=lambda ponto: ponto.id)
        return {
            "id": feedback.id,
            "autor": cls._pessoa(feedback.autor),
            "destinatario": cls._pessoa(feedback.destinatario),
            "anonimo": feedback.anonimo,
            "conteudo": feedback.conteudo,
            "criado_em": feedback.criado_em,
            "pontos_melhoria": [
                {"id": ponto.id, "descricao": ponto.descricao, "status": ponto.status.value}
                for ponto in pontos
            ],
        }
