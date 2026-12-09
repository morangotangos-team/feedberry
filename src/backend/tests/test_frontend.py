"""Testes da entrega das telas pelo Flask (issue #16, ADR-005).

Rodar a partir de src/backend:  python -m pytest
"""

import re

import pytest

from app import create_app
from config import PASTA_FRONTEND


@pytest.fixture
def client():
    return create_app({"TESTING": True}).test_client()


def test_raiz_entrega_a_tela_de_login(client):
    resposta = client.get("/")

    assert resposta.status_code == 200
    assert "text/html" in resposta.content_type
    assert 'data-perfil="publicador"' in resposta.get_data(as_text=True)


# As páginas de /publicador/ e /receptor/ pedem sessão (issue #42); os testes
# delas ficam em test_sessao.py.
@pytest.mark.parametrize("caminho", ["/login/login.js", "/servicos/auth.js", "/componentes/menu/menu.js"])
def test_arquivos_do_front_sao_entregues(client, caminho):
    assert client.get(caminho).status_code == 200


def test_arquivos_fora_do_front_nao_sao_entregues(client):
    resposta = client.get("/../backend/data/usuarios.json")

    assert resposta.status_code == 404


def test_api_de_login_continua_no_mesmo_endereco(client):
    resposta = client.post("/auth/login", json={})

    assert resposta.status_code == 400
    assert resposta.is_json


@pytest.mark.parametrize("metodo", ["get", "put", "patch", "delete"])
def test_login_por_outro_metodo_responde_405(client, metodo):
    # Servir as telas na raiz não pode transformar GET /auth/login em 404.
    resposta = getattr(client, metodo)("/auth/login")

    assert resposta.status_code == 405
    assert resposta.headers["Allow"] == "POST"
    assert resposta.is_json


def test_formularios_de_login_enviam_por_post(client):
    # Sem method, o navegador usa GET e, se o JS não carregar, põe e-mail e
    # senha na URL (issue #36). Com POST, os dados vão no corpo da requisição.
    html = client.get("/").get_data(as_text=True)
    formularios = re.findall(r"<form\b[^>]*>", html)

    assert len(formularios) == 2  # publicador e receptor
    for formulario in formularios:
        assert re.search(r'\bmethod="post"', formulario, re.IGNORECASE), formulario


# ---------- sessão no front (issue #43) ----------
# O front não guarda a identidade: pergunta ao servidor (GET /auth/me). As rotas
# de /publicador/ e /receptor/ pedem sessão (#42), inclusive os .js, então estes
# testes leem os arquivos direto do disco.


def _ler_do_front(caminho):
    return (PASTA_FRONTEND / caminho).read_text(encoding="utf-8")


def test_contrato_de_sessao_sem_login(client):
    # O front depende disto: sem sessão, /auth/me responde 401 em JSON e o
    # logout responde 204 (sem corpo).
    me = client.get("/auth/me")
    logout = client.post("/auth/logout")

    assert me.status_code == 401
    assert me.is_json
    assert logout.status_code == 204


def test_auth_js_nao_guarda_a_identidade_no_navegador():
    codigo = _ler_do_front("servicos/auth.js")

    # Só pode apagar a chave antiga; gravar a identidade no navegador não pode.
    assert "setItem" not in codigo


def test_auth_js_conversa_com_as_rotas_de_sessao():
    codigo = _ler_do_front("servicos/auth.js")

    assert "'/auth/me'" in codigo
    assert "'/auth/logout'" in codigo
    assert "lembrar" in codigo


def test_api_trata_204_e_sessao_expirada():
    codigo = _ler_do_front("servicos/api.js")

    assert "status === 204" in codigo
    assert "sessao=expirada" in codigo
    assert "'/auth/login', '/auth/me'" in codigo  # estas tratam o 401 na própria tela


@pytest.mark.parametrize("caminho", ["publicador/home.js", "receptor/home.js"])
def test_home_so_monta_a_tela_depois_de_confirmar_a_sessao(caminho):
    codigo = _ler_do_front(caminho)

    assert "obterUsuarioLogado()" in codigo
    assert "sessao=expirada" not in codigo  # sem sessão ao abrir: pode ser quem nunca entrou
    assert "location.replace(LOGIN)" in codigo  # o Voltar não reabre a home
    assert "usuarioLogado" not in codigo  # leitura antiga do navegador


def test_sair_so_volta_ao_login_depois_da_resposta_do_servidor():
    codigo = _ler_do_front("componentes/layout-home/layout-home.js")

    assert "await sair()" in codigo
    assert "location.replace(urlLogin)" in codigo


def test_login_mostra_o_aviso_de_sessao_expirada_de_forma_acessivel(client):
    html = client.get("/").get_data(as_text=True)

    assert re.search(r'<p class="login__aviso" role="status" data-aviso></p>', html)


def test_login_js_mostra_o_aviso_e_leva_quem_ja_tem_sessao():
    codigo = _ler_do_front("login/login.js")

    assert "'Sua sessão expirou. Entre novamente.'" in codigo
    assert "obterUsuarioLogado()" in codigo
    # a caixa só aparece depois de conferir a sessão (sem o formulário piscar)
    assert "setAttribute('aria-busy', 'true')" in codigo
    assert codigo.count("removeAttribute('aria-busy')") == 2
