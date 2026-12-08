"""Controller do login e da sessão: recebe a requisição HTTP e monta a resposta.

Rotas: POST /auth/login, POST /auth/logout e GET /auth/me (ADR-009).

Não tem regra de negócio (fica em services/) nem acessa o banco (fica em
repositories/).
"""

from flask import Blueprint, g, jsonify, request

from repositories.usuario_repository import UsuarioRepository
from services.auth_service import (
    MENSAGEM_CREDENCIAIS_INVALIDAS,
    AuthService,
    CredenciaisInvalidas,
    ErroDeValidacao,
    dados_publicos,
)

from .sessao import encerrar_sessao, iniciar_sessao, login_obrigatorio

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")


@auth_bp.post("/login")
def login():
    dados = request.get_json(silent=True)
    if not isinstance(dados, dict):
        return jsonify(sucesso=False, mensagem="Envie e-mail, senha e perfil em JSON."), 400

    repositorio = UsuarioRepository()
    servico = AuthService(repositorio)

    try:
        usuario = servico.autenticar(dados.get("email"), dados.get("senha"), dados.get("perfil"))
    except ErroDeValidacao as erro:
        return jsonify(sucesso=False, mensagem=str(erro)), 400
    except CredenciaisInvalidas:
        return jsonify(sucesso=False, mensagem=MENSAGEM_CREDENCIAIS_INVALIDAS), 401

    # "Manter conectado": só o booleano true liga a sessão permanente.
    iniciar_sessao(usuario, lembrar=dados.get("lembrar") is True)
    return jsonify(sucesso=True, usuario=dados_publicos(usuario)), 200


@auth_bp.post("/logout")
def logout():
    # Sem sessão também responde 204: o resultado (ninguém logado) é o mesmo.
    encerrar_sessao()
    return "", 204


@auth_bp.get("/me")
@login_obrigatorio
def usuario_atual():
    return jsonify(sucesso=True, usuario=dados_publicos(g.usuario)), 200


def _metodo_nao_permitido(permitido):
    # Como o Flask também entrega as telas na raiz do site, um GET em /auth/login
    # cairia na busca de arquivos estáticos e voltaria 404. Estas rotas garantem
    # a resposta correta do HTTP: 405, com o método aceito no cabeçalho Allow.
    resposta = jsonify(sucesso=False, mensagem=f"Método não permitido. Use {permitido}.")
    resposta.status_code = 405
    resposta.headers["Allow"] = permitido
    return resposta


@auth_bp.route("/login", methods=["GET", "PUT", "PATCH", "DELETE"])
def login_metodo_nao_permitido():
    return _metodo_nao_permitido("POST")


@auth_bp.route("/logout", methods=["GET", "PUT", "PATCH", "DELETE"])
def logout_metodo_nao_permitido():
    return _metodo_nao_permitido("POST")


@auth_bp.route("/me", methods=["POST", "PUT", "PATCH", "DELETE"])
def me_metodo_nao_permitido():
    return _metodo_nao_permitido("GET")
