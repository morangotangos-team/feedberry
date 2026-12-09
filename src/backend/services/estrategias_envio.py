"""Estratégias de envio de feedback: padrão de projeto Strategy (ADR-011).

Cada tipo de feedback tem uma regra diferente para o mesmo trabalho, que é
enviar um feedback:

| Estratégia                  | Quem envia | Para quem               | Autor guardado | Pontos de melhoria |
|-----------------------------|------------|-------------------------|----------------|--------------------|
| EnvioLiderParaColaborador   | publicador | colaborador da equipe   | sim            | obrigatórios       |
| EnvioColaboradorParaLider   | receptor   | líder da própria equipe | sim            | opcionais          |
| EnvioAnonimoParaLider       | receptor   | líder da própria equipe | não            | opcionais          |

Papéis do padrão:

- Strategy (interface): EstrategiaEnvioFeedback.
- Estratégias concretas: as três classes acima.
- Contexto: FeedbackService (services/feedback_service.py), que recebe a
  estratégia e só chama os métodos dela, sem nenhum `if` de tipo.
- Cliente: o feedback_controller, que pede a estratégia a escolher_estrategia
  com o perfil da sessão e o que a pessoa marcou (identificado ou anônimo) e
  a entrega ao contexto.

Um tipo novo (ex.: feedback entre colegas) é uma classe nova aqui e uma linha
em escolher_estrategia. O FeedbackService não muda.
"""

from abc import ABC, abstractmethod

from models import TipoFeedback

PERFIL_PUBLICADOR = "publicador"
PERFIL_RECEPTOR = "receptor"

# A mesma mensagem para destinatário vazio, inexistente, inativo, de outra
# equipe ou o próprio autor: assim a API não revela quem existe.
MENSAGEM_DESTINATARIO_INVALIDO = "Escolha um colaborador da sua equipe."
MENSAGEM_LIDER_INVALIDO = "Escolha o líder da sua equipe."
MENSAGEM_PERFIL_NAO_ENVIA = "Este perfil não pode enviar feedbacks."
MENSAGEM_ANONIMO_INVALIDO = "O campo anonimo deve ser true ou false."


class EstrategiaInvalida(Exception):
    """O pedido não combina com nenhuma estratégia (ex.: `anonimo` que não é booleano)."""


class PerfilSemEstrategia(Exception):
    """O perfil da sessão não tem estratégia de envio."""


class EstrategiaEnvioFeedback(ABC):
    """Interface Strategy: o que muda de um tipo de feedback para outro.

    - perfil: quem pode usar a estratégia. O contexto confere de novo, para
      que uma estratégia nunca seja usada pelo perfil errado.
    - exige_pontos_melhoria: se o feedback precisa de pelo menos um ponto.
    - mensagem_destinatario_invalido: o erro quando o destinatário não vale.
    - destinatarios(): quem pode receber o feedback dessa pessoa.
    - montar(): os campos que o banco grava e que dependem do tipo.
    """

    perfil: str
    exige_pontos_melhoria: bool
    mensagem_destinatario_invalido: str

    @abstractmethod
    def destinatarios(self, repositorio, autor_id: int) -> list[dict]:
        """Pessoas (id e nome) para quem o autor pode enviar este tipo de feedback."""

    @abstractmethod
    def montar(self, autor_id: int) -> dict:
        """Tipo, autor e anonimato do feedback, no formato de FeedbackRepository.gravar."""


class EnvioLiderParaColaborador(EstrategiaEnvioFeedback):
    """RF03 e RF04 (UC03, UC04): o líder envia ao colaborador, com pontos de melhoria."""

    perfil = PERFIL_PUBLICADOR
    exige_pontos_melhoria = True
    mensagem_destinatario_invalido = MENSAGEM_DESTINATARIO_INVALIDO

    def destinatarios(self, repositorio, autor_id: int) -> list[dict]:
        return repositorio.listar_colaboradores_da_equipe(autor_id)

    def montar(self, autor_id: int) -> dict:
        return {"tipo": TipoFeedback.LIDER_PARA_COLABORADOR, "autor_id": autor_id, "anonimo": False}


class EnvioColaboradorParaLider(EstrategiaEnvioFeedback):
    """RF12 (UC12): o colaborador envia ao líder da equipe, identificado."""

    perfil = PERFIL_RECEPTOR
    exige_pontos_melhoria = False
    mensagem_destinatario_invalido = MENSAGEM_LIDER_INVALIDO

    def destinatarios(self, repositorio, autor_id: int) -> list[dict]:
        return repositorio.listar_lider_do_colaborador(autor_id)

    def montar(self, autor_id: int) -> dict:
        return {"tipo": TipoFeedback.COLABORADOR_PARA_LIDER, "autor_id": autor_id, "anonimo": False}


class EnvioAnonimoParaLider(EstrategiaEnvioFeedback):
    """RF13 (UC13): o colaborador envia ao líder da equipe sem se identificar.

    O autor não é gravado (autor_id None): nem quem acessa o banco descobre
    quem escreveu (RNF04, CHECK autor_conforme_anonimato do modelo).
    """

    perfil = PERFIL_RECEPTOR
    exige_pontos_melhoria = False
    mensagem_destinatario_invalido = MENSAGEM_LIDER_INVALIDO

    def destinatarios(self, repositorio, autor_id: int) -> list[dict]:
        return repositorio.listar_lider_do_colaborador(autor_id)

    def montar(self, autor_id: int) -> dict:
        return {"tipo": TipoFeedback.COLABORADOR_PARA_LIDER, "autor_id": None, "anonimo": True}


def escolher_estrategia(perfil: str, anonimo=None) -> EstrategiaEnvioFeedback:
    """Usada pelo cliente (controller): devolve a estratégia do pedido.

    - Publicador: sempre líder para colaborador. O `anonimo` é ignorado,
      porque o feedback do líder é sempre identificado.
    - Receptor: anônimo só com o booleano true. Qualquer outro valor que não
      seja booleano é recusado, em vez de virar "identificado" sem querer e
      expor quem queria ficar anônimo.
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
