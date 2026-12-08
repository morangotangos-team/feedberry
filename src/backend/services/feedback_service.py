"""Regras do envio de feedback do líder para o colaborador (RF03, RF04; UC03, UC04).

Não acessa o banco: recebe um repositório (repositories/feedback_repository.py).
"""

import unicodedata
from datetime import timezone

from models import TipoFeedback

PERFIL_PUBLICADOR = "publicador"

MAX_CARACTERES_CONTEUDO = 2000
MAX_PONTOS = 10
MAX_CARACTERES_PONTO = 300

MENSAGEM_SO_PUBLICADOR = "Só o publicador pode enviar feedbacks."
# A mesma mensagem para destinatário vazio, inexistente, inativo, de outra
# equipe ou o próprio líder: assim a API não revela quem existe.
MENSAGEM_DESTINATARIO_INVALIDO = "Escolha um colaborador da sua equipe."


class ErroDeValidacao(Exception):
    """Os dados do feedback estão incompletos ou fora das regras (400)."""


class AcessoNegado(Exception):
    """A conta logada não tem o perfil que a ação exige (403)."""


class FeedbackService:
    def __init__(self, repositorio):
        self.repositorio = repositorio

    def listar_destinatarios(self, usuario: dict) -> list[dict]:
        """Colaboradores ativos da equipe do líder, em ordem alfabética."""
        self._exigir_publicador(usuario)
        colaboradores = self.repositorio.listar_colaboradores_da_equipe(usuario["id"])
        return sorted(colaboradores, key=lambda c: (_chave_alfabetica(c["nome"]), c["id"]))

    def enviar(self, usuario: dict, dados: dict) -> dict:
        """Valida e grava um feedback do líder logado para um colaborador da equipe.

        `tipo` e `anonimo` não são lidos de `dados`: o feedback do líder é
        sempre LIDER_PARA_COLABORADOR e identificado.
        """
        self._exigir_publicador(usuario)

        destinatario_id = self._validar_destinatario(usuario["id"], dados.get("destinatario_id"))
        conteudo = _validar_conteudo(dados.get("conteudo"))
        descricoes = _validar_pontos(dados.get("pontos_melhoria"))

        feedback = self.repositorio.gravar(
            tipo=TipoFeedback.LIDER_PARA_COLABORADOR,
            autor_id=usuario["id"],
            destinatario_id=destinatario_id,
            conteudo=conteudo,
            anonimo=False,
            descricoes=descricoes,
        )
        return feedback_para_resposta(feedback)

    @staticmethod
    def _exigir_publicador(usuario: dict) -> None:
        if usuario.get("perfil") != PERFIL_PUBLICADOR:
            raise AcessoNegado(MENSAGEM_SO_PUBLICADOR)

    def _validar_destinatario(self, lider_id: int, destinatario_id) -> int:
        # bool é subclasse de int no Python: true não pode virar o id 1.
        if not isinstance(destinatario_id, int) or isinstance(destinatario_id, bool):
            raise ErroDeValidacao(MENSAGEM_DESTINATARIO_INVALIDO)
        ids_da_equipe = {c["id"] for c in self.repositorio.listar_colaboradores_da_equipe(lider_id)}
        if destinatario_id not in ids_da_equipe:
            raise ErroDeValidacao(MENSAGEM_DESTINATARIO_INVALIDO)
        return destinatario_id


def _validar_conteudo(conteudo) -> str:
    conteudo = conteudo.strip() if isinstance(conteudo, str) else ""
    if not conteudo:
        raise ErroDeValidacao("Escreva o feedback.")
    if len(conteudo) > MAX_CARACTERES_CONTEUDO:
        raise ErroDeValidacao(
            f"O feedback pode ter no máximo {MAX_CARACTERES_CONTEUDO} caracteres."
        )
    return conteudo


def _validar_pontos(pontos) -> list[str]:
    if pontos is None or pontos == []:
        raise ErroDeValidacao("Registre pelo menos um ponto de melhoria.")
    if not isinstance(pontos, list):
        raise ErroDeValidacao("Envie os pontos de melhoria em uma lista.")
    if len(pontos) > MAX_PONTOS:
        raise ErroDeValidacao(f"Registre no máximo {MAX_PONTOS} pontos de melhoria.")

    descricoes = []
    for numero, ponto in enumerate(pontos, start=1):
        descricao = ponto.strip() if isinstance(ponto, str) else ""
        if not descricao:
            raise ErroDeValidacao(f"O ponto de melhoria {numero} está vazio.")
        if len(descricao) > MAX_CARACTERES_PONTO:
            raise ErroDeValidacao(
                f"O ponto de melhoria {numero} pode ter no máximo "
                f"{MAX_CARACTERES_PONTO} caracteres."
            )
        descricoes.append(descricao)
    return descricoes


def _chave_alfabetica(nome: str) -> str:
    """Ordena como uma pessoa espera: sem diferenciar acentos nem maiúsculas.

    Sem isso, "Ágata" ficaria depois de "Zé", porque o banco compara bytes.
    """
    sem_acentos = unicodedata.normalize("NFKD", nome)
    sem_acentos = "".join(letra for letra in sem_acentos if not unicodedata.combining(letra))
    return sem_acentos.casefold()


def feedback_para_resposta(feedback: dict) -> dict:
    """Formato de um feedback na API. É o mesmo de GET /feedbacks/enviados (#51)."""
    criado_em = feedback["criado_em"].astimezone(timezone.utc)
    return {**feedback, "criado_em": criado_em.strftime("%Y-%m-%dT%H:%M:%SZ")}
