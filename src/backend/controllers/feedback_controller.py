"""Controller dos feedbacks: recebe a requisição HTTP e monta a resposta.

Rotas:
- GET /feedbacks/destinatarios e POST /feedbacks: envio (issue #50). Este
  controller é o cliente do padrão Strategy (ADR-011): escolhe a estratégia
  de envio pelo perfil da sessão e pelo `anonimo` do corpo, e a entrega ao
  FeedbackService com definir_estrategia().
- GET /feedbacks/enviados e GET /feedbacks/recebidos: consulta (issue #51).

Não tem regra de negócio (fica em services/) nem acessa o banco (fica em
repositories/).
"""

from flask import Blueprint, g, jsonify, request

from repositories.feedback_repository import FeedbackRepository
from services.estrategias_envio import EstrategiaInvalida, PerfilSemEstrategia, escolher_estrategia
from services.feedback_service import AcessoNegado, ErroDeValidacao, FeedbackService

from .respostas import metodo_nao_permitido
from .sessao import login_obrigatorio

feedback_bp = Blueprint("feedback", __name__, url_prefix="/feedbacks")


def _servico() -> FeedbackService:
    return FeedbackService(FeedbackRepository())


@feedback_bp.get("/destinatarios")
@login_obrigatorio
def listar_destinatarios():
    try:
        servico = _servico()
        servico.definir_estrategia(escolher_estrategia(g.usuario["perfil"]))
        destinatarios = servico.listar_destinatarios(g.usuario)
    except (AcessoNegado, PerfilSemEstrategia) as erro:
        return jsonify(sucesso=False, mensagem=str(erro)), 403
    return jsonify(sucesso=True, destinatarios=destinatarios), 200


@feedback_bp.post("")
@login_obrigatorio
def enviar():
    dados = request.get_json(silent=True)
    if not isinstance(dados, dict):
        return jsonify(sucesso=False, mensagem="Envie o feedback em JSON."), 400

    try:
        # Cliente do Strategy: cria a estratégia e entrega ao contexto.
        servico = _servico()
        servico.definir_estrategia(escolher_estrategia(g.usuario["perfil"], dados.get("anonimo")))
        feedback = servico.enviar(g.usuario, dados)
    except (AcessoNegado, PerfilSemEstrategia) as erro:
        return jsonify(sucesso=False, mensagem=str(erro)), 403
    except (ErroDeValidacao, EstrategiaInvalida) as erro:
        return jsonify(sucesso=False, mensagem=str(erro)), 400

    return jsonify(sucesso=True, feedback=feedback), 201


@feedback_bp.get("/enviados")
@login_obrigatorio
def consultar_enviados():
    return _consultar(FeedbackService.consultar_enviados)


@feedback_bp.get("/recebidos")
@login_obrigatorio
def consultar_recebidos():
    return _consultar(FeedbackService.consultar_recebidos)


def _consultar(consulta):
    try:
        resultado = consulta(_servico(), g.usuario, request.args.get("limite"))
    except AcessoNegado as erro:
        return jsonify(sucesso=False, mensagem=str(erro)), 403
    except ErroDeValidacao as erro:
        return jsonify(sucesso=False, mensagem=str(erro)), 400
    return jsonify(sucesso=True, **resultado), 200


@feedback_bp.route("", methods=["GET", "PUT", "PATCH", "DELETE"])
def feedbacks_metodo_nao_permitido():
    return metodo_nao_permitido("POST")


@feedback_bp.route("/destinatarios", methods=["POST", "PUT", "PATCH", "DELETE"])
def destinatarios_metodo_nao_permitido():
    return metodo_nao_permitido("GET")


@feedback_bp.route("/enviados", methods=["POST", "PUT", "PATCH", "DELETE"])
def enviados_metodo_nao_permitido():
    return metodo_nao_permitido("GET")


@feedback_bp.route("/recebidos", methods=["POST", "PUT", "PATCH", "DELETE"])
def recebidos_metodo_nao_permitido():
    return metodo_nao_permitido("GET")
