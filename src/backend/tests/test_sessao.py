"""Testes da sessão no back-end (issue #42, ADR-009).

Rodar a partir de src/backend:  python -m pytest

Cada teste usa um banco SQLite em memória (fixture `app` do conftest.py) e
senhas geradas na hora com `secrets`.
"""

import logging
import secrets

import pytest
from flask import Blueprint, g, jsonify
from sqlalchemy import select

from app import create_app
from controllers import login_obrigatorio
from models import Papel, Usuario
from services.auth_service import MENSAGEM_SESSAO_EXPIRADA

SESSAO_EXPIRADA = {"sucesso": False, "mensagem": MENSAGEM_SESSAO_EXPIRADA}


@pytest.fixture
def senhas():
    return {
        "publicador": secrets.token_urlsafe(12),
        "receptor": secrets.token_urlsafe(12),
    }


@pytest.fixture
def client(app, criar_usuario, senhas):
    criar_usuario(
        "publicador@exemplo.com", Papel.LIDER, "Pessoa Publicadora", senhas["publicador"]
    )
    criar_usuario(
        "receptor@exemplo.com", Papel.COLABORADOR, "Pessoa Receptora", senhas["receptor"]
    )
    return app.test_client()


@pytest.fixture
def entrar(client, senhas):
    """Faz login com o perfil informado e devolve a resposta."""

    def _entrar(perfil="publicador", **extras):
        return client.post(
            "/auth/login",
            json={
                "email": f"{perfil}@exemplo.com",
                "senha": senhas[perfil],
                "perfil": perfil,
                **extras,
            },
        )

    return _entrar


def cookie_da_sessao(resposta):
    cookies = [c for c in resposta.headers.getlist("Set-Cookie") if c.startswith("session=")]
    assert len(cookies) == 1
    return cookies[0]


# ---------- Cookie da sessão ----------

def test_login_com_sucesso_devolve_cookie_httponly_e_samesite_lax(entrar):
    cookie = cookie_da_sessao(entrar())

    assert "HttpOnly" in cookie
    assert "SameSite=Lax" in cookie


def test_cookie_nao_e_secure_por_padrao(entrar):
    # Em http://127.0.0.1 um cookie Secure não seria enviado de volta.
    assert "Secure" not in cookie_da_sessao(entrar())


def test_cookie_secure_pode_ser_ligado_por_configuracao(app, entrar):
    app.config["SESSION_COOKIE_SECURE"] = True

    assert "Secure" in cookie_da_sessao(entrar())


def test_sessao_guarda_so_o_id_e_o_perfil(client, entrar, sessao):
    entrar()
    usuario = sessao.scalar(select(Usuario).where(Usuario.email == "publicador@exemplo.com"))

    with client.session_transaction() as dados:
        assert dict(dados) == {"usuario_id": usuario.id, "perfil": "publicador"}


def test_login_que_falha_nao_cria_sessao(client):
    resposta = client.post(
        "/auth/login",
        json={"email": "publicador@exemplo.com", "senha": "senha-errada", "perfil": "publicador"},
    )

    assert resposta.status_code == 401
    assert not any(c.startswith("session=") for c in resposta.headers.getlist("Set-Cookie"))
    assert client.get("/auth/me").status_code == 401


# ---------- Manter conectado ----------

def test_lembrar_gera_sessao_permanente(entrar):
    cookie = cookie_da_sessao(entrar(lembrar=True))

    assert "Expires=" in cookie


def test_sem_lembrar_o_cookie_dura_ate_fechar_o_navegador(entrar):
    cookie = cookie_da_sessao(entrar())

    assert "Expires=" not in cookie
    assert "Max-Age=" not in cookie


@pytest.mark.parametrize("valor", [False, "true", 1, None])
def test_so_o_booleano_true_liga_o_lembrar(entrar, valor):
    assert "Expires=" not in cookie_da_sessao(entrar(lembrar=valor))


# ---------- GET /auth/me ----------

def test_me_sem_login_responde_401(client):
    resposta = client.get("/auth/me")

    assert resposta.status_code == 401
    assert resposta.get_json() == SESSAO_EXPIRADA


def test_me_depois_do_login_devolve_o_usuario(client, entrar):
    entrar()

    resposta = client.get("/auth/me")

    assert resposta.status_code == 200
    assert resposta.get_json() == {
        "sucesso": True,
        "usuario": {
            "nome": "Pessoa Publicadora",
            "email": "publicador@exemplo.com",
            "perfil": "publicador",
        },
    }


def test_me_depois_do_logout_responde_401(client, entrar):
    entrar()
    client.post("/auth/logout")

    resposta = client.get("/auth/me")

    assert resposta.status_code == 401
    assert resposta.get_json() == SESSAO_EXPIRADA


def test_usuario_desativado_depois_de_entrar_perde_a_sessao(client, entrar, sessao):
    entrar()
    usuario = sessao.scalar(select(Usuario).where(Usuario.email == "publicador@exemplo.com"))
    usuario.desativar()
    sessao.commit()

    resposta = client.get("/auth/me")

    assert resposta.status_code == 401
    assert resposta.get_json() == SESSAO_EXPIRADA
    with client.session_transaction() as dados:
        assert "usuario_id" not in dados


def test_usuario_que_mudou_de_papel_perde_a_sessao(client, entrar, sessao):
    entrar()
    usuario = sessao.scalar(select(Usuario).where(Usuario.email == "publicador@exemplo.com"))
    usuario.papel = Papel.COLABORADOR
    sessao.commit()

    assert client.get("/auth/me").status_code == 401


def test_cookie_adulterado_nao_vale(app, client):
    # Um cookie assinado com outra chave (ex.: montado por quem não tem a
    # SECRET_KEY) é ignorado pelo Flask.
    outro = create_app({"TESTING": True, "SECRET_KEY": secrets.token_hex(32)})
    with outro.test_request_context():
        from flask import session
        session["usuario_id"] = 1
        session["perfil"] = "publicador"
        valor = outro.session_interface.get_signing_serializer(outro).dumps(dict(session))
    client.set_cookie("session", valor)

    assert client.get("/auth/me").status_code == 401


def test_me_nao_expoe_id_nem_hash(client, entrar):
    entrar()

    corpo = client.get("/auth/me").get_json()

    assert set(corpo["usuario"]) == {"nome", "email", "perfil"}


# ---------- Troca de sessão e logout ----------

def test_novo_login_troca_a_sessao(client, entrar):
    entrar("publicador")
    entrar("receptor")

    assert client.get("/auth/me").get_json()["usuario"]["perfil"] == "receptor"


def test_logout_com_sessao_responde_204_e_apaga_o_cookie(client, entrar):
    entrar()

    resposta = client.post("/auth/logout")

    assert resposta.status_code == 204
    assert resposta.get_data() == b""
    assert any(
        c.startswith("session=;") and "Expires=Thu, 01 Jan 1970" in c
        for c in resposta.headers.getlist("Set-Cookie")
    )


def test_logout_sem_sessao_responde_204(client):
    assert client.post("/auth/logout").status_code == 204


@pytest.mark.parametrize(
    "metodo, caminho, permitido",
    [("get", "/auth/logout", "POST"), ("delete", "/auth/logout", "POST"),
     ("post", "/auth/me", "GET"), ("put", "/auth/me", "GET")],
)
def test_metodos_errados_respondem_405(client, metodo, caminho, permitido):
    resposta = getattr(client, metodo)(caminho)

    assert resposta.status_code == 405
    assert resposta.headers["Allow"] == permitido
    assert resposta.is_json


# ---------- Decorador login_obrigatorio ----------

@pytest.fixture
def app_com_rota_protegida(criar_usuario, senhas):
    from conftest import CONFIG_DE_TESTE
    from extensions import db

    app = create_app(CONFIG_DE_TESTE)
    rotas = Blueprint("rota_de_teste", __name__)

    @rotas.get("/teste/protegida")
    @login_obrigatorio
    def protegida():
        return jsonify(id=g.usuario["id"], perfil=g.usuario["perfil"])

    app.register_blueprint(rotas)
    with app.app_context():
        db.create_all()
        criar_usuario("publicador@exemplo.com", Papel.LIDER, senha=senhas["publicador"])
        yield app
        db.session.remove()
        db.drop_all()


def test_login_obrigatorio_sem_sessao_responde_401_em_json(app_com_rota_protegida):
    resposta = app_com_rota_protegida.test_client().get("/teste/protegida")

    assert resposta.status_code == 401
    assert resposta.get_json() == SESSAO_EXPIRADA


def test_login_obrigatorio_com_sessao_entrega_o_usuario(app_com_rota_protegida, senhas):
    client = app_com_rota_protegida.test_client()
    client.post(
        "/auth/login",
        json={"email": "publicador@exemplo.com", "senha": senhas["publicador"], "perfil": "publicador"},
    )

    resposta = client.get("/teste/protegida")

    assert resposta.status_code == 200
    assert resposta.get_json()["perfil"] == "publicador"
    assert isinstance(resposta.get_json()["id"], int)


# ---------- Páginas dos perfis ----------

PAGINAS = {
    "publicador": ["/publicador/home.html", "/publicador/home.js", "/publicador/home.css"],
    "receptor": ["/receptor/home.html", "/receptor/home.js", "/receptor/home.css"],
}


@pytest.mark.parametrize("caminho", PAGINAS["publicador"] + PAGINAS["receptor"])
def test_pagina_de_perfil_sem_sessao_redireciona_para_o_login(client, caminho):
    resposta = client.get(caminho)

    assert resposta.status_code == 302
    assert resposta.headers["Location"] == "/"


@pytest.mark.parametrize(
    "perfil, caminho, destino",
    [
        ("receptor", "/publicador/home.html", "/receptor/home.html"),
        ("publicador", "/receptor/home.html", "/publicador/home.html"),
    ],
)
def test_perfil_errado_redireciona_para_a_propria_home(client, entrar, perfil, caminho, destino):
    entrar(perfil)

    resposta = client.get(caminho)

    assert resposta.status_code == 302
    assert resposta.headers["Location"] == destino


@pytest.mark.parametrize("perfil", ["publicador", "receptor"])
def test_perfil_certo_abre_as_proprias_paginas(client, entrar, perfil):
    entrar(perfil)

    for caminho in PAGINAS[perfil]:
        assert client.get(caminho).status_code == 200, caminho


def test_paginas_fecham_depois_do_logout(client, entrar):
    entrar()
    client.post("/auth/logout")

    resposta = client.get("/publicador/home.html")

    assert resposta.status_code == 302
    assert resposta.headers["Location"] == "/"


def test_paginas_fecham_para_usuario_desativado(client, entrar, sessao):
    entrar()
    usuario = sessao.scalar(select(Usuario).where(Usuario.email == "publicador@exemplo.com"))
    usuario.desativar()
    sessao.commit()

    assert client.get("/publicador/home.html").headers["Location"] == "/"


@pytest.mark.parametrize(
    "caminho",
    [
        "/Publicador/home.html",
        "/PUBLICADOR/home.html",
        "/./publicador/home.html",
        "/publicador/./home.html",
        "/publicador./home.html",
    ],
)
def test_variacoes_do_caminho_tambem_sao_protegidas(client, caminho):
    resposta = client.get(caminho)

    # Ou redireciona para o login ou nem existe; nunca entrega a página.
    assert resposta.status_code in (302, 404)
    if resposta.status_code == 302:
        assert resposta.headers["Location"] == "/"


@pytest.mark.parametrize(
    "caminho",
    [
        "/",
        "/login/login.js",
        "/login/login.css",
        "/componentes/componentes.css",
        "/componentes/menu/menu.js",
        "/estilos/base.css",
        "/servicos/auth.js",
        "/utils/validacao.js",
    ],
)
def test_arquivos_compartilhados_e_login_continuam_publicos(client, caminho):
    assert client.get(caminho).status_code == 200


# ---------- SECRET_KEY ----------

def test_sem_secret_key_gera_chave_aleatoria_e_avisa(caplog):
    with caplog.at_level(logging.WARNING):
        app_1 = create_app({"TESTING": True, "SECRET_KEY": None})
        app_2 = create_app({"TESTING": True, "SECRET_KEY": None})

    assert app_1.config["SECRET_KEY"]
    assert app_1.config["SECRET_KEY"] != app_2.config["SECRET_KEY"]
    assert "SECRET_KEY" in caplog.text


def test_secret_key_vem_da_variavel_de_ambiente(monkeypatch):
    import importlib

    import config

    chave = secrets.token_hex(32)
    monkeypatch.setenv("SECRET_KEY", chave)
    try:
        importlib.reload(config)
        assert config.Config.SECRET_KEY == chave
    finally:
        monkeypatch.delenv("SECRET_KEY")
        importlib.reload(config)
