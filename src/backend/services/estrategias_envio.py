"""Estratégias de envio de feedback (padrão Strategy, ADR-011).

Cada tipo de envio é uma estratégia. O FeedbackService (contexto) usa a
estratégia que recebe, e o feedback_controller (cliente) escolhe qual usar.
"""

from abc import ABC, abstractmethod

from models import TipoFeedback

PERFIL_PUBLICADOR = "publicador"
PERFIL_RECEPTOR = "receptor"

# Mensagem única para qualquer destinatário inválido: a API não revela quem existe.
MENSAGEM_DESTINATARIO_INVALIDO = "Escolha um colaborador da sua equipe."
MENSAGEM_LIDER_INVALIDO = "Escolha o líder da sua equipe."
MENSAGEM_PERFIL_NAO_ENVIA = "Este perfil não pode enviar feedbacks."
MENSAGEM_ANONIMO_INVALIDO = "O campo anonimo deve ser true ou false."


class EstrategiaInvalida(Exception):
    """O pedido não combina com nenhuma estratégia (400)."""


class PerfilSemEstrategia(Exception):
    """O perfil não tem estratégia de envio (403)."""


class EstrategiaEnvioFeedback(ABC):
    """Interface: o que muda de um tipo de envio para outro."""

    perfil: str
    exige_pontos_melhoria: bool
    mensagem_destinatario_invalido: str

    @abstractmethod
    def destinatarios(self, repositorio, autor_id: int) -> list[dict]:
        """Pessoas (id e nome) que podem receber o feedback."""

    @abstractmethod
    def montar(self, autor_id: int) -> dict:
        """Tipo, autor e anonimato que vão para o banco."""


class EnvioLiderParaColaborador(EstrategiaEnvioFeedback):
    """RF03: líder envia a um colaborador da equipe."""

    perfil = PERFIL_PUBLICADOR
    exige_pontos_melhoria = True
    mensagem_destinatario_invalido = MENSAGEM_DESTINATARIO_INVALIDO

    def destinatarios(self, repositorio, autor_id: int) -> list[dict]:
        return repositorio.listar_colaboradores_da_equipe(autor_id)

    def montar(self, autor_id: int) -> dict:
        return {"tipo": TipoFeedback.LIDER_PARA_COLABORADOR, "autor_id": autor_id, "anonimo": False}


class EnvioColaboradorParaLider(EstrategiaEnvioFeedback):
    """RF12: colaborador envia ao líder da equipe, identificado."""

    perfil = PERFIL_RECEPTOR
    exige_pontos_melhoria = False
    mensagem_destinatario_invalido = MENSAGEM_LIDER_INVALIDO

    def destinatarios(self, repositorio, autor_id: int) -> list[dict]:
        return repositorio.listar_lider_do_colaborador(autor_id)

    def montar(self, autor_id: int) -> dict:
        return {"tipo": TipoFeedback.COLABORADOR_PARA_LIDER, "autor_id": autor_id, "anonimo": False}


class EnvioAnonimoParaLider(EstrategiaEnvioFeedback):
    """RF13: colaborador envia ao líder da equipe sem gravar o autor."""

    perfil = PERFIL_RECEPTOR
    exige_pontos_melhoria = False
    mensagem_destinatario_invalido = MENSAGEM_LIDER_INVALIDO

    def destinatarios(self, repositorio, autor_id: int) -> list[dict]:
        return repositorio.listar_lider_do_colaborador(autor_id)

    def montar(self, autor_id: int) -> dict:
        return {"tipo": TipoFeedback.COLABORADOR_PARA_LIDER, "autor_id": None, "anonimo": True}


def escolher_estrategia(perfil: str, anonimo=None) -> EstrategiaEnvioFeedback:
    """Escolhe a estratégia pelo perfil e pelo campo `anonimo`.

    O publicador sempre envia identificado. Para o receptor, `anonimo` que não
    é booleano é recusado, para não expor quem queria ficar anônimo.
    """
    if perfil == PERFIL_PUBLICADOR:
        return EnvioLiderParaColaborador()
    if perfil == PERFIL_RECEPTOR:
        if anonimo is None or anonimo is False:
            return EnvioColaboradorParaLider()
        if anonimo is True:
            return EnvioAnonimoParaLider()
        raise EstrategiaInvalida(MENSAGEM_ANONIMO_INVALIDO)
    raise PerfilSemEstrategia(MENSAGEM_PERFIL_NAO_ENVIA)
