"""Controller do envio de feedback: recebe a requisição HTTP e monta a resposta.

Rotas: GET /feedbacks/destinatarios e POST /feedbacks (issue #50).

Não tem regra de negócio (fica em services/) nem acessa o banco (fica em
repositories/).
"""

from flask import Blueprint, g, jsonify, request

from repositories.feedback_repository import FeedbackRepository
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
        destinatarios = _servico().listar_destinatarios(g.usuario)
    except AcessoNegado as erro:
        return jsonify(sucesso=False, mensagem=str(erro)), 403
    return jsonify(sucesso=True, destinatarios=destinatarios), 200


@feedback_bp.post("")
@login_obrigatorio
def enviar():
    dados = request.get_json(silent=True)
    if not isinstance(dados, dict):
        return jsonify(sucesso=False, mensagem="Envie o feedback em JSON."), 400

    try:
        feedback = _servico().enviar(g.usuario, dados)
    except AcessoNegado as erro:
        return jsonify(sucesso=False, mensagem=str(erro)), 403
    except ErroDeValidacao as erro:
        return jsonify(sucesso=False, mensagem=str(erro)), 400

    return jsonify(sucesso=True, feedback=feedback), 201


@feedback_bp.route("", methods=["GET", "PUT", "PATCH", "DELETE"])
def feedbacks_metodo_nao_permitido():
    return metodo_nao_permitido("POST")


@feedback_bp.route("/destinatarios", methods=["POST", "PUT", "PATCH", "DELETE"])
def destinatarios_metodo_nao_permitido():
    return metodo_nao_permitido("GET")
