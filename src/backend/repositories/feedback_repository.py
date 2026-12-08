"""Acesso aos feedbacks e aos pontos de melhoria, pelo banco de dados (ORM).

Só lê e grava. As regras de quem pode enviar, para quem e com que conteúdo
ficam em services/feedback_service.py. Os dados saem daqui como dicionários,
como no UsuarioRepository, para que o service não dependa do ORM.
"""

from sqlalchemy import select

from extensions import db
from models import Equipe, Feedback, Papel, PontoMelhoria, Usuario


class FeedbackRepository:
    def __init__(self, sessao=None):
        self.sessao = sessao if sessao is not None else db.session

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

    @staticmethod
    def _dados(feedback: Feedback) -> dict:
        pontos = sorted(feedback.pontos_melhoria, key=lambda ponto: ponto.id)
        return {
            "id": feedback.id,
            "destinatario": {"id": feedback.destinatario.id, "nome": feedback.destinatario.nome},
            "conteudo": feedback.conteudo,
            "criado_em": feedback.criado_em,
            "pontos_melhoria": [
                {"id": ponto.id, "descricao": ponto.descricao, "status": ponto.status.value}
                for ponto in pontos
            ],
        }
