"""Testes complementares do login (issues #9 e #28).

Completam o test_auth.py com casos de borda: validação de entrada, resposta
idêntica nos três motivos de 401, uso do hash fictício, métodos HTTP não
aceitos e a garantia de que nenhuma senha aparece em texto puro (código,
respostas, logs e saída do terminal, mesmo quando há erro interno).

Rodar a partir de src/backend:  python -m pytest

Como no test_auth.py, as senhas são geradas na hora com `secrets` e cada
teste usa um banco SQLite em memória (fixture `app` do conftest.py).
"""

import io
import logging
import re
import secrets
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

import pytest

from models import Papel
from repositories.usuario_repository import UsuarioRepository
from services.auth_service import MENSAGEM_CREDENCIAIS_INVALIDAS

PASTA_BACKEND = Path(__file__).resolve().parent.parent

MENSAGEM_CAMPOS_VAZIOS = "Preencha e-mail e senha."
MENSAGEM_PERFIL_INVALIDO = "Perfil inválido. Use 'publicador', 'receptor' ou 'admin'."
MENSAGEM_NAO_E_JSON = "Envie e-mail, senha e perfil em JSON."

# Marca "use a senha certa do publicador", para o teste poder mandar None.
_SENHA_CERTA = object()


@pytest.fixture
def senhas():
    return {
        "publicador": secrets.token_urlsafe(12),
        "receptor": secrets.token_urlsafe(12),
    }


@pytest.fixture
def client(app, criar_usuario, senhas):
    criar_usuario("publicador@exemplo.com", Papel.LIDER, "Pessoa Publicadora", senhas["publicador"])
    criar_usuario("receptor@exemplo.com", Papel.COLABORADOR, "Pessoa Receptora", senhas["receptor"])
    return app.test_client()


@pytest.fixture
def login(client, senhas):
    """Faz o login do publicador; cada argumento pode ser trocado no teste."""

    def _login(email="publicador@exemplo.com", senha=_SENHA_CERTA, perfil="publicador", **extra):
        corpo = {
            "email": email,
            "senha": senhas["publicador"] if senha is _SENHA_CERTA else senha,
            "perfil": perfil,
            **extra,
        }
        return client.post("/auth/login", json=corpo)

    return _login


def assert_erro_400(resposta, mensagem):
    assert resposta.status_code == 400
    assert resposta.get_json() == {"sucesso": False, "mensagem": mensagem}


# ---------- Login válido ----------

def test_resposta_de_sucesso_so_tem_nome_email_e_perfil(login, senhas):
    resposta = login()

    assert set(resposta.get_json()["usuario"]) == {"nome", "email", "perfil"}
    texto = resposta.get_data(as_text=True)
    assert "scrypt:" not in texto
    assert senhas["publicador"] not in texto


def test_senha_com_acentos_e_simbolos(app, criar_usuario):
    senha = "sênha-çãO-✓-#42"
    criar_usuario("acentos@exemplo.com", Papel.LIDER, senha=senha)

    resposta = app.test_client().post(
        "/auth/login", json={"email": "acentos@exemplo.com", "senha": senha, "perfil": "publicador"}
    )

    assert resposta.status_code == 200


def test_senha_com_espacos_nas_pontas_nao_e_aparada(login, senhas):
    # Diferente do e-mail, a senha vale exatamente como foi digitada.
    assert login(senha=f" {senhas['publicador']}").status_code == 401
    assert login(senha=f"{senhas['publicador']} ").status_code == 401


# ---------- Login inválido ----------

def test_senha_diferencia_maiusculas_de_minusculas(login, senhas):
    senha = senhas["publicador"]
    trocada = senha.swapcase()
    if trocada == senha:  # senha gerada só com números e símbolos
        trocada = senha + "A"

    assert login(senha=trocada).status_code == 401


def test_senha_de_outro_usuario_nao_serve(login, senhas):
    assert login(senha=senhas["receptor"]).status_code == 401


def test_os_tres_motivos_de_401_devolvem_exatamente_a_mesma_resposta(login, senhas):
    respostas = [
        login(senha="senha-errada"),
        login(email="ninguem@exemplo.com"),
        login(email="receptor@exemplo.com", senha=senhas["receptor"]),  # perfil errado
    ]

    assert {r.status_code for r in respostas} == {401}
    assert len({r.get_data() for r in respostas}) == 1
    assert respostas[0].get_json() == {"sucesso": False, "mensagem": MENSAGEM_CREDENCIAIS_INVALIDAS}


def test_email_inexistente_confere_a_senha_contra_o_hash_ficticio(login):
    with mock.patch("services.auth_service.simular_verificacao") as simular:
        login(email="ninguem@exemplo.com", senha="qualquer-senha")

    simular.assert_called_once_with("qualquer-senha")


def test_email_existente_nao_usa_o_hash_ficticio(login):
    with mock.patch("services.auth_service.simular_verificacao") as simular:
        login(senha="senha-errada")

    simular.assert_not_called()


# ---------- Validação da entrada ----------

def test_email_e_senha_ausentes(client):
    resposta = client.post("/auth/login", json={"perfil": "publicador"})

    assert_erro_400(resposta, MENSAGEM_CAMPOS_VAZIOS)


def test_senha_so_com_espacos(login):
    assert_erro_400(login(senha="     "), MENSAGEM_CAMPOS_VAZIOS)


@pytest.mark.parametrize("email", ["ma ria@exemplo.com", "a@@b.com", "maria@exemplo .com"])
def test_outros_formatos_de_email_invalidos(login, email):
    assert_erro_400(login(email=email), "E-mail inválido.")


@pytest.mark.parametrize("perfil", ["PUBLICADOR", " publicador", 1, ["publicador"], {"a": 1}])
def test_perfil_so_aceita_o_texto_exato(login, perfil):
    assert_erro_400(login(perfil=perfil), MENSAGEM_PERFIL_INVALIDO)


def test_perfil_ausente(client, senhas):
    resposta = client.post(
        "/auth/login", json={"email": "publicador@exemplo.com", "senha": senhas["publicador"]}
    )

    assert_erro_400(resposta, MENSAGEM_PERFIL_INVALIDO)


@pytest.mark.parametrize(
    "email, senha",
    [
        (123, "qualquer-senha"),
        (None, "qualquer-senha"),
        (["a@b.com"], "qualquer-senha"),
        ("publicador@exemplo.com", 123),
        ("publicador@exemplo.com", None),
    ],
)
def test_tipos_errados_nos_campos(login, email, senha):
    assert_erro_400(login(email=email, senha=senha), MENSAGEM_CAMPOS_VAZIOS)


@pytest.mark.parametrize(
    "dados, tipo",
    [
        ("email=a@b.com&senha=x", "application/x-www-form-urlencoded"),
        ("texto qualquer", "text/plain"),
        ("{quebrado", "application/json"),
        ("", "application/json"),
        (None, None),
    ],
)
def test_corpo_que_nao_e_json(client, dados, tipo):
    resposta = client.post("/auth/login", data=dados, content_type=tipo)

    assert_erro_400(resposta, MENSAGEM_NAO_E_JSON)


@pytest.mark.parametrize("corpo", [["a", "b"], "texto", 42, None])
def test_json_que_nao_e_objeto(client, corpo):
    assert_erro_400(client.post("/auth/login", json=corpo), MENSAGEM_NAO_E_JSON)


def test_campos_extras_sao_ignorados(login):
    assert login(admin=True, perfil_real="receptor").status_code == 200


@pytest.mark.parametrize("metodo", ["get", "put", "patch", "delete"])
def test_outros_metodos_recebem_405_em_json(client, metodo):
    resposta = getattr(client, metodo)("/auth/login")

    assert resposta.status_code == 405
    assert resposta.headers["Allow"] == "POST"
    assert resposta.get_json()["sucesso"] is False


# ---------- Senha nunca em texto puro ----------

def test_codigo_nao_tem_senha_literal():
    # Procura atribuições como senha = "abc123" ou password: "abc" fora dos testes.
    # Valores entre < > são exemplos de documentação (ex.: "<senha do líder>").
    padrao = re.compile(r"""(senha|password|passwd|secret)\w*\s*[:=]\s*["'](?!<)[^"']+["']""", re.IGNORECASE)
    achados = []
    for arquivo in PASTA_BACKEND.rglob("*.py"):
        if {"tests", ".venv", "__pycache__"} & set(arquivo.parts):
            continue
        for numero, linha in enumerate(arquivo.read_text(encoding="utf-8").splitlines(), 1):
            if padrao.search(linha) and not linha.lstrip().startswith("#"):
                achados.append(f"{arquivo.relative_to(PASTA_BACKEND)}:{numero}: {linha.strip()}")

    assert achados == []


def test_senha_nao_aparece_nas_respostas_nos_logs_nem_na_saida(app, login, senhas, caplog):
    senha_secreta = "SenhaMuitoSecreta-XYZ-987"
    saida, erro = io.StringIO(), io.StringIO()

    with caplog.at_level(logging.DEBUG), redirect_stdout(saida), redirect_stderr(erro):
        respostas = [
            login(senha=senha_secreta),
            login(email="ninguem@exemplo.com", senha=senha_secreta),
            login(email="x", senha=senha_secreta),
            login(),
        ]

    tudo = caplog.text + saida.getvalue() + erro.getvalue()
    for senha in (senha_secreta, senhas["publicador"]):
        assert senha not in tudo
        for resposta in respostas:
            assert senha not in resposta.get_data(as_text=True)


def test_erro_interno_nao_vaza_a_senha(app, client, senhas):
    # Simula uma falha no banco. Sem o modo de teste, o Flask responde 500
    # com a página padrão, em vez de repassar a exceção para o teste.
    app.config.update(TESTING=False, PROPAGATE_EXCEPTIONS=False)
    app.logger.disabled = True  # o traceback esperado só polui a saída dos testes
    try:
        with mock.patch.object(UsuarioRepository, "buscar_por_email", side_effect=RuntimeError("banco fora do ar")):
            resposta = client.post(
                "/auth/login",
                json={"email": "publicador@exemplo.com", "senha": senhas["publicador"], "perfil": "publicador"},
            )
    finally:
        app.logger.disabled = False

    assert resposta.status_code == 500
    assert senhas["publicador"] not in resposta.get_data(as_text=True)
