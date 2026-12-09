"""Regras do feedback do líder para o colaborador.

- Envio, com os pontos de melhoria (RF03, RF04; UC03, UC04; issue #50).
- Consulta dos enviados, pelo líder, e dos recebidos, pelo colaborador
  (RF09; UC09; issue #51).

Não acessa o banco: recebe um repositório (repositories/feedback_repository.py).
"""

import re
import unicodedata
from datetime import timezone

from models import TipoFeedback

PERFIL_PUBLICADOR = "publicador"
PERFIL_RECEPTOR = "receptor"

MAX_CARACTERES_CONTEUDO = 2000
MAX_PONTOS = 10
MAX_CARACTERES_PONTO = 300

LIMITE_PADRAO = 20
LIMITE_MAXIMO = 50
_SO_DIGITOS = re.compile(r"^[0-9]+$")

MENSAGEM_SO_PUBLICADOR = "Só o publicador pode enviar feedbacks."
MENSAGEM_SO_PUBLICADOR_CONSULTA = "Só o publicador pode consultar os feedbacks enviados."
MENSAGEM_SO_RECEPTOR_CONSULTA = "Só o receptor pode consultar os feedbacks recebidos."
MENSAGEM_LIMITE_INVALIDO = f"O limite deve ser um número de 1 a {LIMITE_MAXIMO}."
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
        _exigir_perfil(usuario, PERFIL_PUBLICADOR, MENSAGEM_SO_PUBLICADOR)
        colaboradores = self.repositorio.listar_colaboradores_da_equipe(usuario["id"])
        return sorted(colaboradores, key=lambda c: (_chave_alfabetica(c["nome"]), c["id"]))

    def enviar(self, usuario: dict, dados: dict) -> dict:
        """Valida e grava um feedback do líder logado para um colaborador da equipe.

        `tipo` e `anonimo` não são lidos de `dados`: o feedback do líder é
        sempre LIDER_PARA_COLABORADOR e identificado.
        """
        _exigir_perfil(usuario, PERFIL_PUBLICADOR, MENSAGEM_SO_PUBLICADOR)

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
        return feedback_para_resposta(feedback, ENVIADO)

    def consultar_enviados(self, usuario: dict, limite) -> dict:
        """Os feedbacks que o líder logado escreveu e o resumo de todos eles.

        O id vem sempre da sessão (`usuario`): ninguém escolhe pela URL de
        quem são os feedbacks.
        """
        _exigir_perfil(usuario, PERFIL_PUBLICADOR, MENSAGEM_SO_PUBLICADOR_CONSULTA)
        limite = validar_limite(limite)
        feedbacks = self.repositorio.listar_enviados(usuario["id"], limite)
        return {
            "feedbacks": [feedback_para_resposta(f, ENVIADO) for f in feedbacks],
            "resumo": self.repositorio.resumir_enviados(usuario["id"]),
        }

    def consultar_recebidos(self, usuario: dict, limite) -> dict:
        """Os feedbacks que o colaborador logado recebeu e o resumo de todos eles."""
        _exigir_perfil(usuario, PERFIL_RECEPTOR, MENSAGEM_SO_RECEPTOR_CONSULTA)
        limite = validar_limite(limite)
        feedbacks = self.repositorio.listar_recebidos(usuario["id"], limite)
        return {
            "feedbacks": [feedback_para_resposta(f, RECEBIDO) for f in feedbacks],
            "resumo": self.repositorio.resumir_recebidos(usuario["id"]),
        }

    def _validar_destinatario(self, lider_id: int, destinatario_id) -> int:
        # bool é subclasse de int no Python: true não pode virar o id 1.
        if not isinstance(destinatario_id, int) or isinstance(destinatario_id, bool):
            raise ErroDeValidacao(MENSAGEM_DESTINATARIO_INVALIDO)
        ids_da_equipe = {c["id"] for c in self.repositorio.listar_colaboradores_da_equipe(lider_id)}
        if destinatario_id not in ids_da_equipe:
            raise ErroDeValidacao(MENSAGEM_DESTINATARIO_INVALIDO)
        return destinatario_id


def _exigir_perfil(usuario: dict, perfil: str, mensagem: str) -> None:
    if usuario.get("perfil") != perfil:
        raise AcessoNegado(mensagem)


def validar_limite(limite) -> int:
    """`?limite=N` da consulta: opcional (padrão 20), só dígitos, de 1 a 50."""
    if limite is None:
        return LIMITE_PADRAO
    if not isinstance(limite, str) or not _SO_DIGITOS.match(limite):
        raise ErroDeValidacao(MENSAGEM_LIMITE_INVALIDO)
    numero = int(limite)
    if not 1 <= numero <= LIMITE_MAXIMO:
        raise ErroDeValidacao(MENSAGEM_LIMITE_INVALIDO)
    return numero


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


ENVIADO = "enviado"
RECEBIDO = "recebido"


def feedback_para_resposta(feedback: dict, visao: str) -> dict:
    """O JSON de um feedback na API. É a única função que monta esse formato.

    - ENVIADO (quem escreveu): traz o destinatário. Usado pelo 201 do
      POST /feedbacks e por GET /feedbacks/enviados, que têm o mesmo formato.
    - RECEBIDO (quem recebeu): traz o autor e o `anonimo`. Feedback anônimo
      nunca traz o autor, mesmo que ele existisse no banco (UC13).
    """
    criado_em = feedback["criado_em"].astimezone(timezone.utc)
    if visao == ENVIADO:
        pessoa = {"destinatario": feedback["destinatario"]}
    else:
        anonimo = feedback["anonimo"]
        pessoa = {"autor": None if anonimo else feedback["autor"], "anonimo": anonimo}
    return {
        "id": feedback["id"],
        **pessoa,
        "conteudo": feedback["conteudo"],
        "criado_em": criado_em.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "pontos_melhoria": feedback["pontos_melhoria"],
    }
