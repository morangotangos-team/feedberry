"""Sessão de quem entrou (ADR-009): criar, ler, apagar e proteger rotas e páginas.

A sessão é o cookie assinado do próprio Flask. Ele guarda só o id do usuário
e o perfil, nunca a senha nem o hash. A cada requisição protegida o usuário
é lido de novo no banco (pelo AuthService), para que uma conta desativada
perca o acesso na hora.

Para proteger uma rota nova da API, basta o decorador:

    @feedback_bp.post("")
    @login_obrigatorio
    def enviar():
        autor_id = g.usuario["id"]
        ...
"""

import posixpath
from functools import wraps

from flask import g, jsonify, redirect, request, session

from repositories.usuario_repository import UsuarioRepository
from services.auth_service import MENSAGEM_SESSAO_EXPIRADA, AuthService

# Pastas do front-end que só abrem para quem entrou com aquele perfil. O
# resto (/, /login/, /componentes/, /estilos/, /servicos/, /utils/) é público.
PASTAS_DOS_PERFIS = ("admin", "publicador", "receptor")

_CHAVE_ID = "usuario_id"
_CHAVE_PERFIL = "perfil"


def iniciar_sessao(usuario: dict, lembrar: bool) -> None:
    """Troca qualquer sessão anterior pela de quem acabou de entrar."""
    session.clear()
    session[_CHAVE_ID] = usuario["id"]
    session[_CHAVE_PERFIL] = usuario["perfil"]
    # Permanente: o cookie dura PERMANENT_SESSION_LIFETIME (7 dias).
    # Sem lembrar, o session.clear() já deixou a sessão não permanente: o
    # cookie some quando o navegador é fechado.
    if lembrar:
        session.permanent = True


def encerrar_sessao() -> None:
    session.clear()


def usuario_logado():
    """Devolve o usuário da sessão (id, nome, e-mail e perfil) ou None.

    Se a sessão aponta para uma conta que não vale mais (desativada, apagada
    ou com outro perfil), a sessão é apagada.
    """
    if "usuario_logado" in g:
        return g.usuario_logado

    usuario = None
    if _CHAVE_ID in session:
        servico = AuthService(UsuarioRepository())
        usuario = servico.usuario_da_sessao(session.get(_CHAVE_ID), session.get(_CHAVE_PERFIL))
        if usuario is None:
            encerrar_sessao()

    g.usuario_logado = usuario
    return usuario


def resposta_sessao_expirada():
    return jsonify(sucesso=False, mensagem=MENSAGEM_SESSAO_EXPIRADA), 401


def login_obrigatorio(rota):
    """Decorador das rotas da API: sem sessão válida, responde 401 em JSON.

    Com sessão, o usuário fica em g.usuario (id, nome, e-mail e perfil).
    """

    @wraps(rota)
    def rota_protegida(*args, **kwargs):
        usuario = usuario_logado()
        if usuario is None:
            return resposta_sessao_expirada()
        g.usuario = usuario
        return rota(*args, **kwargs)

    return rota_protegida


def _pasta_do_perfil(caminho: str):
    """Diz de qual perfil é a pasta do caminho pedido, ou None se for pública.

    O caminho é normalizado antes da comparação para que variações como
    /./publicador/, //publicador/, /Publicador/ ou /publicador./ (que o
    Windows abre como a mesma pasta) não escapem da proteção.
    """
    caminho = posixpath.normpath(caminho.replace("\\", "/")).lstrip("/")
    primeira_pasta = caminho.split("/", 1)[0].rstrip(". ").lower()
    return primeira_pasta if primeira_pasta in PASTAS_DOS_PERFIS else None


def proteger_paginas_dos_perfis():
    """before_request: as páginas de cada perfil só abrem com a sessão daquele perfil.

    - Sem sessão: 302 para a tela de login (/).
    - Com o perfil errado: 302 para a home do próprio perfil.
    """
    if request.endpoint != "static":
        return None
    pasta = _pasta_do_perfil((request.view_args or {}).get("filename", ""))
    if pasta is None:
        return None

    usuario = usuario_logado()
    if usuario is None:
        return redirect("/")
    if usuario["perfil"] != pasta:
        return redirect(f"/{usuario['perfil']}/home.html")
    return None
