"""Controller do cadastro de contas: recebe a requisição HTTP e monta a resposta.

Rotas (issue #77, ADR-012):
- GET e POST /usuarios/lideres: o administrador lista e cadastra líderes.
- GET e POST /usuarios/colaboradores: o líder (publicador) lista e cadastra
  os colaboradores da própria equipe.

Todas exigem sessão (login_obrigatorio, #42). Não tem regra de negócio
(fica em services/) nem acessa o banco (fica em repositories/).
"""

from flask import Blueprint, g, jsonify, request

from repositories.usuario_repository import UsuarioRepository
from services.usuario_service import AcessoNegado, Conflito, ErroDeValidacao, UsuarioService

from .respostas import metodo_nao_permitido
from .sessao import login_obrigatorio

usuario_bp = Blueprint("usuario", __name__, url_prefix="/usuarios")


def _servico() -> UsuarioService:
    return UsuarioService(UsuarioRepository())


def _executar(acao, status_sucesso: int):
    """Chama o service e traduz as exceções dele em status HTTP."""
    try:
        resultado = acao()
    except AcessoNegado as erro:
        return jsonify(sucesso=False, mensagem=str(erro)), 403
    except ErroDeValidacao as erro:
        return jsonify(sucesso=False, mensagem=str(erro)), 400
    except Conflito as erro:
        return jsonify(sucesso=False, mensagem=str(erro)), 409
    return jsonify(sucesso=True, **resultado), status_sucesso


@usuario_bp.get("/lideres")
@login_obrigatorio
def listar_lideres():
    return _executar(lambda: {"lideres": _servico().listar_lideres(g.usuario)}, 200)


@usuario_bp.post("/lideres")
@login_obrigatorio
def cadastrar_lider():
    dados = request.get_json(silent=True)
    return _executar(lambda: {"usuario": _servico().cadastrar_lider(g.usuario, dados)}, 201)


@usuario_bp.get("/colaboradores")
@login_obrigatorio
def listar_colaboradores():
    return _executar(lambda: _servico().listar_colaboradores(g.usuario), 200)


@usuario_bp.post("/colaboradores")
@login_obrigatorio
def cadastrar_colaborador():
    dados = request.get_json(silent=True)
    return _executar(lambda: {"usuario": _servico().cadastrar_colaborador(g.usuario, dados)}, 201)


@usuario_bp.route("/lideres", methods=["PUT", "PATCH", "DELETE"])
def lideres_metodo_nao_permitido():
    return metodo_nao_permitido("GET, POST")


@usuario_bp.route("/colaboradores", methods=["PUT", "PATCH", "DELETE"])
def colaboradores_metodo_nao_permitido():
    return metodo_nao_permitido("GET, POST")
