"""Testes da API de cadastro de contas (issue #77, ADR-012).

Rodar a partir de src/backend:  python -m pytest

Hierarquia: o administrador cadastra líderes (cada um com a sua equipe) e o
líder cadastra os colaboradores da própria equipe. As senhas são geradas na
hora com `secrets`: nenhuma senha fica no código.
"""

import json
import re
import secrets

import pytest
from flask import g
from sqlalchemy import func, select

from models import Equipe, Papel, Usuario
from services.auth_service import MENSAGEM_CREDENCIAIS_INVALIDAS, MENSAGEM_SESSAO_EXPIRADA
from services.security import verificar_senha
from services.usuario_service import (
    MENSAGEM_EMAIL_EM_USO,
    MENSAGEM_EMAIL_INVALIDO,
    MENSAGEM_EQUIPE_EM_USO,
    MENSAGEM_EQUIPE_INVALIDA,
    MENSAGEM_LIDER_SEM_EQUIPE,
    MENSAGEM_NAO_E_JSON,
    MENSAGEM_NOME_INVALIDO,
    MENSAGEM_SENHA_INVALIDA,
    MENSAGEM_SO_ADMIN,
    MENSAGEM_SO_LIDER,
)

FORMATO_DATA = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")


def nova_senha() -> str:
    return secrets.token_urlsafe(12)


def contar(sessao, modelo) -> int:
    return sessao.scalar(select(func.count()).select_from(modelo))


def buscar_usuario(sessao, email):
    return sessao.scalar(select(Usuario).where(Usuario.email == email))


@pytest.fixture(autouse=True)
def usuario_lido_a_cada_requisicao(app):
    """Nos testes, o app context da fixture `app` fica aberto, e o Flask o
    reaproveita em todas as requisições: o `g` (onde a sessao.py guarda o
    usuário logado) passaria de uma requisição para outra. Como estes testes
    alternam admin, líder e colaborador, o `g` é limpo antes de cada uma, como
    acontece no servidor de verdade."""

    def _limpar():
        g.pop("usuario_logado", None)
        g.pop("usuario", None)

    app.before_request_funcs.setdefault(None, []).insert(0, _limpar)


@pytest.fixture
def senhas():
    return {
        "admin": nova_senha(),
        "lider": nova_senha(),
        "colaborador": nova_senha(),
        "sem_equipe": nova_senha(),
    }


@pytest.fixture
def contas(sessao, criar_usuario, senhas):
    """Administrador, um líder com equipe, um colaborador dele e um líder sem equipe."""
    admin = criar_usuario("admin@exemplo.com", Papel.ADMIN, "Administrador", senhas["admin"])
    lider = criar_usuario("lider@exemplo.com", Papel.LIDER, "Líder da Equipe", senhas["lider"])
    equipe = Equipe(nome="Equipe Original", lider=lider)
    sessao.add(equipe)
    sessao.commit()
    lider.equipe = equipe
    sessao.commit()
    colaborador = criar_usuario(
        "colaborador@exemplo.com",
        Papel.COLABORADOR,
        "Colaborador da Equipe",
        senhas["colaborador"],
        equipe_id=equipe.id,
    )
    sem_equipe = criar_usuario(
        "sem.equipe@exemplo.com", Papel.LIDER, "Líder Sem Equipe", senhas["sem_equipe"]
    )
    return {
        "admin": admin,
        "lider": lider,
        "equipe": equipe,
        "colaborador": colaborador,
        "sem_equipe": sem_equipe,
    }


PERFIL_DA_CONTA = {
    "admin": "admin",
    "lider": "publicador",
    "colaborador": "receptor",
    "sem_equipe": "publicador",
}
EMAIL_DA_CONTA = {
    "admin": "admin@exemplo.com",
    "lider": "lider@exemplo.com",
    "colaborador": "colaborador@exemplo.com",
    "sem_equipe": "sem.equipe@exemplo.com",
}


@pytest.fixture
def entrar(app, contas, senhas):
    """Devolve um client já logado com a conta pedida."""

    def _entrar(conta):
        client = app.test_client()
        resposta = client.post(
            "/auth/login",
            json={
                "email": EMAIL_DA_CONTA[conta],
                "senha": senhas[conta],
                "perfil": PERFIL_DA_CONTA[conta],
            },
        )
        assert resposta.status_code == 200, resposta.get_json()
        return client

    return _entrar


def corpo_lider(**campos):
    return {
        "nome": "Líder de Teste",
        "email": "novo.lider@exemplo.com",
        "senha": nova_senha(),
        "equipe": "Time de Produto",
        **campos,
    }


def corpo_colaborador(**campos):
    return {
        "nome": "Colaborador de Teste",
        "email": "novo.colaborador@exemplo.com",
        "senha": nova_senha(),
        **campos,
    }


def assert_erro(resposta, status, mensagem):
    assert resposta.status_code == status
    assert resposta.get_json() == {"sucesso": False, "mensagem": mensagem}


# ---------- Admin cadastra líder ----------


def test_admin_cadastra_lider_com_a_equipe(entrar, sessao, contas):
    corpo = corpo_lider(nome="  Líder de Teste  ", email="  Novo.Lider@Exemplo.com ")
    resposta = entrar("admin").post("/usuarios/lideres", json=corpo)

    assert resposta.status_code == 201
    dados = resposta.get_json()
    assert dados["sucesso"] is True
    usuario = dados["usuario"]
    assert set(usuario) == {"id", "nome", "email", "perfil", "equipe", "criado_em"}
    assert usuario["nome"] == "Líder de Teste"
    assert usuario["email"] == "novo.lider@exemplo.com"
    assert usuario["perfil"] == "publicador"
    assert usuario["equipe"]["nome"] == "Time de Produto"
    assert FORMATO_DATA.match(usuario["criado_em"])

    lider = buscar_usuario(sessao, "novo.lider@exemplo.com")
    assert lider.papel is Papel.LIDER
    assert lider.criado_por_id == contas["admin"].id
    assert lider.senha_hash != corpo["senha"]
    assert verificar_senha(lider.senha_hash, corpo["senha"])
    equipe = sessao.get(Equipe, usuario["equipe"]["id"])
    assert equipe.lider_id == lider.id
    assert lider.equipe_id == equipe.id


def test_nome_da_equipe_e_gravado_sem_espacos_nas_pontas(entrar, sessao, contas):
    resposta = entrar("admin").post("/usuarios/lideres", json=corpo_lider(equipe="  Vendas  "))

    assert resposta.status_code == 201
    assert resposta.get_json()["usuario"]["equipe"]["nome"] == "Vendas"


def test_admin_lista_lideres_em_ordem_alfabetica(entrar, contas):
    client = entrar("admin")
    client.post(
        "/usuarios/lideres",
        json=corpo_lider(nome="Ágata", email="agata@exemplo.com", equipe="Equipe A"),
    )

    resposta = client.get("/usuarios/lideres")

    assert resposta.status_code == 200
    dados = resposta.get_json()
    assert dados["sucesso"] is True
    nomes = [lider["nome"] for lider in dados["lideres"]]
    assert nomes == ["Ágata", "Líder da Equipe", "Líder Sem Equipe"]
    original = dados["lideres"][1]
    assert set(original) == {"id", "nome", "email", "ativo", "equipe", "total_colaboradores"}
    assert original["equipe"] == {"id": contas["equipe"].id, "nome": "Equipe Original"}
    assert original["total_colaboradores"] == 1
    assert dados["lideres"][2]["equipe"] is None


# ---------- Líder cadastra colaborador ----------


def test_lider_cadastra_colaborador_na_propria_equipe(entrar, sessao, contas):
    corpo = corpo_colaborador()
    resposta = entrar("lider").post("/usuarios/colaboradores", json=corpo)

    assert resposta.status_code == 201
    usuario = resposta.get_json()["usuario"]
    assert usuario["perfil"] == "receptor"
    assert usuario["equipe"] == {"id": contas["equipe"].id, "nome": "Equipe Original"}

    colaborador = buscar_usuario(sessao, "novo.colaborador@exemplo.com")
    assert colaborador.papel is Papel.COLABORADOR
    assert colaborador.equipe_id == contas["equipe"].id
    assert colaborador.criado_por_id == contas["lider"].id
    assert verificar_senha(colaborador.senha_hash, corpo["senha"])


def test_equipe_enviada_pelo_front_e_ignorada(entrar, sessao, contas):
    outra = Equipe(nome="Outra Equipe")
    sessao.add(outra)
    sessao.commit()

    resposta = entrar("lider").post(
        "/usuarios/colaboradores", json=corpo_colaborador(equipe_id=outra.id, equipe="Outra Equipe")
    )

    assert resposta.status_code == 201
    assert buscar_usuario(sessao, "novo.colaborador@exemplo.com").equipe_id == contas["equipe"].id


def test_lider_lista_so_os_colaboradores_da_propria_equipe(entrar, sessao, contas, criar_usuario):
    outra = Equipe(nome="Outra Equipe")
    sessao.add(outra)
    sessao.commit()
    criar_usuario("de.fora@exemplo.com", Papel.COLABORADOR, "De Fora", equipe_id=outra.id)

    resposta = entrar("lider").get("/usuarios/colaboradores")

    assert resposta.status_code == 200
    dados = resposta.get_json()
    assert dados["sucesso"] is True
    assert dados["equipe"] == {"id": contas["equipe"].id, "nome": "Equipe Original"}
    assert [c["email"] for c in dados["colaboradores"]] == ["colaborador@exemplo.com"]
    colaborador = dados["colaboradores"][0]
    assert set(colaborador) == {"id", "nome", "email", "ativo", "criado_em"}
    assert FORMATO_DATA.match(colaborador["criado_em"])


# ---------- O papel vem da rota, nunca do corpo ----------


@pytest.mark.parametrize(
    "extras",
    [
        {"papel": "ADMIN"},
        {"perfil": "admin"},
        {"papel": "ADMIN", "perfil": "admin", "ativo": False, "criado_por_id": 999},
    ],
)
def test_campos_de_papel_no_corpo_sao_ignorados(entrar, sessao, contas, extras):
    admin = entrar("admin")
    lider = entrar("lider")

    r1 = admin.post("/usuarios/lideres", json=corpo_lider(**extras))
    r2 = lider.post("/usuarios/colaboradores", json=corpo_colaborador(**extras))

    assert r1.status_code == 201
    assert r2.status_code == 201
    assert r1.get_json()["usuario"]["perfil"] == "publicador"
    assert r2.get_json()["usuario"]["perfil"] == "receptor"
    admins = sessao.scalar(select(func.count()).where(Usuario.papel == Papel.ADMIN))
    assert admins == 1
    for email, criador in (
        ("novo.lider@exemplo.com", contas["admin"].id),
        ("novo.colaborador@exemplo.com", contas["lider"].id),
    ):
        conta = buscar_usuario(sessao, email)
        assert conta.ativo is True
        assert conta.criado_por_id == criador


# ---------- Acesso ----------


@pytest.mark.parametrize("conta", ["lider", "colaborador"])
@pytest.mark.parametrize("metodo", ["get", "post"])
def test_so_o_admin_usa_as_rotas_de_lideres(entrar, sessao, conta, metodo):
    antes = contar(sessao, Usuario)
    resposta = getattr(entrar(conta), metodo)("/usuarios/lideres", json=corpo_lider())

    assert_erro(resposta, 403, MENSAGEM_SO_ADMIN)
    assert contar(sessao, Usuario) == antes


@pytest.mark.parametrize("conta", ["admin", "colaborador"])
@pytest.mark.parametrize("metodo", ["get", "post"])
def test_so_o_lider_usa_as_rotas_de_colaboradores(entrar, sessao, conta, metodo):
    antes = contar(sessao, Usuario)
    resposta = getattr(entrar(conta), metodo)("/usuarios/colaboradores", json=corpo_colaborador())

    assert_erro(resposta, 403, MENSAGEM_SO_LIDER)
    assert contar(sessao, Usuario) == antes


def test_403_vem_antes_da_validacao_do_corpo(entrar):
    resposta = entrar("colaborador").post("/usuarios/lideres", data="nao e json")

    assert_erro(resposta, 403, MENSAGEM_SO_ADMIN)


@pytest.mark.parametrize("rota", ["/usuarios/lideres", "/usuarios/colaboradores"])
@pytest.mark.parametrize("metodo", ["get", "post"])
def test_sem_sessao_responde_401(app, contas, rota, metodo):
    resposta = getattr(app.test_client(), metodo)(rota, json={})

    assert_erro(resposta, 401, MENSAGEM_SESSAO_EXPIRADA)


@pytest.mark.parametrize("rota", ["/usuarios/lideres", "/usuarios/colaboradores"])
@pytest.mark.parametrize("metodo", ["put", "patch", "delete"])
def test_outros_metodos_respondem_405(app, rota, metodo):
    resposta = getattr(app.test_client(), metodo)(rota)

    assert resposta.status_code == 405
    assert resposta.headers["Allow"] == "GET, POST"
    assert resposta.get_json()["sucesso"] is False


# ---------- Validação ----------


@pytest.mark.parametrize(
    "rota, conta, montar",
    [
        ("/usuarios/lideres", "admin", corpo_lider),
        ("/usuarios/colaboradores", "lider", corpo_colaborador),
    ],
)
@pytest.mark.parametrize(
    "campos, mensagem",
    [
        ({"nome": ""}, MENSAGEM_NOME_INVALIDO),
        ({"nome": "   "}, MENSAGEM_NOME_INVALIDO),
        ({"nome": None}, MENSAGEM_NOME_INVALIDO),
        ({"nome": 123}, MENSAGEM_NOME_INVALIDO),
        ({"nome": "x" * 121}, MENSAGEM_NOME_INVALIDO),
        ({"email": ""}, MENSAGEM_EMAIL_INVALIDO),
        ({"email": "maria.com"}, MENSAGEM_EMAIL_INVALIDO),
        ({"email": "ma ria@exemplo.com"}, MENSAGEM_EMAIL_INVALIDO),
        ({"email": ["a@b.com"]}, MENSAGEM_EMAIL_INVALIDO),
        ({"email": "a" * 243 + "@exemplo.com"}, MENSAGEM_EMAIL_INVALIDO),
        ({"senha": "1234567"}, MENSAGEM_SENHA_INVALIDA),
        ({"senha": "x" * 129}, MENSAGEM_SENHA_INVALIDA),
        ({"senha": None}, MENSAGEM_SENHA_INVALIDA),
        ({"senha": 12345678}, MENSAGEM_SENHA_INVALIDA),
    ],
)
def test_dados_invalidos_respondem_400_e_nada_e_gravado(
    entrar, sessao, rota, conta, montar, campos, mensagem
):
    client = entrar(conta)
    usuarios, equipes = contar(sessao, Usuario), contar(sessao, Equipe)

    resposta = client.post(rota, json=montar(**campos))

    assert_erro(resposta, 400, mensagem)
    assert contar(sessao, Usuario) == usuarios
    assert contar(sessao, Equipe) == equipes


def test_limites_exatos_sao_aceitos(entrar, sessao):
    corpo = corpo_lider(
        nome="n" * 120,
        email="a" * 242 + "@exemplo.com",
        senha="s" * 128,
        equipe="e" * 120,
    )
    resposta = entrar("admin").post("/usuarios/lideres", json=corpo)

    assert resposta.status_code == 201
    corpo = corpo_colaborador(email="b@exemplo.com", senha="12345678")
    assert entrar("lider").post("/usuarios/colaboradores", json=corpo).status_code == 201


def test_senha_nao_passa_por_strip(entrar, sessao):
    senha = "  com espacos  "
    resposta = entrar("lider").post("/usuarios/colaboradores", json=corpo_colaborador(senha=senha))

    assert resposta.status_code == 201
    colaborador = buscar_usuario(sessao, "novo.colaborador@exemplo.com")
    assert verificar_senha(colaborador.senha_hash, senha)
    assert not verificar_senha(colaborador.senha_hash, senha.strip())


@pytest.mark.parametrize("equipe", ["", "   ", None, 7, "x" * 121])
def test_equipe_invalida_responde_400(entrar, sessao, equipe):
    equipes = contar(sessao, Equipe)
    resposta = entrar("admin").post("/usuarios/lideres", json=corpo_lider(equipe=equipe))

    assert_erro(resposta, 400, MENSAGEM_EQUIPE_INVALIDA)
    assert buscar_usuario(sessao, "novo.lider@exemplo.com") is None
    assert contar(sessao, Equipe) == equipes


@pytest.mark.parametrize(
    "rota, conta", [("/usuarios/lideres", "admin"), ("/usuarios/colaboradores", "lider")]
)
@pytest.mark.parametrize("corpo", ["nome=a&email=b", "[1, 2]", '"texto"'])
def test_corpo_que_nao_e_objeto_json_responde_400(entrar, rota, conta, corpo):
    resposta = entrar(conta).post(rota, data=corpo, content_type="application/json")

    assert_erro(resposta, 400, MENSAGEM_NAO_E_JSON)


# ---------- Conflitos ----------


@pytest.mark.parametrize(
    "rota, conta, montar",
    [
        ("/usuarios/lideres", "admin", corpo_lider),
        ("/usuarios/colaboradores", "lider", corpo_colaborador),
    ],
)
@pytest.mark.parametrize("email", ["colaborador@exemplo.com", "  Colaborador@EXEMPLO.com "])
def test_email_repetido_responde_409(entrar, sessao, rota, conta, montar, email):
    usuarios, equipes = contar(sessao, Usuario), contar(sessao, Equipe)

    resposta = entrar(conta).post(rota, json=montar(email=email))

    assert_erro(resposta, 409, MENSAGEM_EMAIL_EM_USO)
    assert contar(sessao, Usuario) == usuarios
    assert contar(sessao, Equipe) == equipes


def test_email_de_conta_desativada_tambem_responde_409(entrar, sessao, contas):
    contas["colaborador"].desativar()
    sessao.commit()

    resposta = entrar("lider").post(
        "/usuarios/colaboradores", json=corpo_colaborador(email="colaborador@exemplo.com")
    )

    assert_erro(resposta, 409, MENSAGEM_EMAIL_EM_USO)


@pytest.mark.parametrize("equipe", ["Equipe Original", "  equipe ORIGINAL "])
def test_equipe_repetida_responde_409_e_o_lider_nao_fica_gravado(entrar, sessao, equipe):
    usuarios, equipes = contar(sessao, Usuario), contar(sessao, Equipe)

    resposta = entrar("admin").post("/usuarios/lideres", json=corpo_lider(equipe=equipe))

    assert_erro(resposta, 409, MENSAGEM_EQUIPE_EM_USO)
    assert buscar_usuario(sessao, "novo.lider@exemplo.com") is None
    assert contar(sessao, Usuario) == usuarios
    assert contar(sessao, Equipe) == equipes


@pytest.mark.parametrize("metodo", ["get", "post"])
def test_lider_sem_equipe_responde_409(entrar, sessao, metodo):
    usuarios = contar(sessao, Usuario)

    resposta = getattr(entrar("sem_equipe"), metodo)(
        "/usuarios/colaboradores", json=corpo_colaborador()
    )

    assert_erro(resposta, 409, MENSAGEM_LIDER_SEM_EQUIPE)
    assert contar(sessao, Usuario) == usuarios


# ---------- Login das contas cadastradas e do administrador ----------


def test_contas_cadastradas_entram_com_o_perfil_certo(app, entrar):
    lider = corpo_lider()
    colaborador = corpo_colaborador()
    assert entrar("admin").post("/usuarios/lideres", json=lider).status_code == 201
    assert entrar("lider").post("/usuarios/colaboradores", json=colaborador).status_code == 201

    client = app.test_client()
    for corpo, perfil, outro in (
        (lider, "publicador", "receptor"),
        (colaborador, "receptor", "publicador"),
    ):
        certo = client.post(
            "/auth/login", json={"email": corpo["email"], "senha": corpo["senha"], "perfil": perfil}
        )
        assert certo.status_code == 200
        assert certo.get_json()["usuario"]["perfil"] == perfil
        errado = client.post(
            "/auth/login", json={"email": corpo["email"], "senha": corpo["senha"], "perfil": outro}
        )
        assert_erro(errado, 401, MENSAGEM_CREDENCIAIS_INVALIDAS)


def test_admin_entra_com_o_perfil_admin(app, contas, senhas):
    client = app.test_client()
    resposta = client.post(
        "/auth/login",
        json={"email": "admin@exemplo.com", "senha": senhas["admin"], "perfil": "admin"},
    )

    assert resposta.status_code == 200
    assert resposta.get_json()["usuario"] == {
        "nome": "Administrador",
        "email": "admin@exemplo.com",
        "perfil": "admin",
    }
    assert client.get("/auth/me").get_json()["usuario"]["perfil"] == "admin"


@pytest.mark.parametrize("perfil", ["publicador", "receptor"])
def test_admin_nao_entra_pelas_outras_abas(app, contas, senhas, perfil):
    resposta = app.test_client().post(
        "/auth/login",
        json={"email": "admin@exemplo.com", "senha": senhas["admin"], "perfil": perfil},
    )

    assert_erro(resposta, 401, MENSAGEM_CREDENCIAIS_INVALIDAS)


@pytest.mark.parametrize("conta", ["lider", "colaborador"])
def test_outras_contas_nao_entram_pela_aba_admin(app, contas, senhas, conta):
    resposta = app.test_client().post(
        "/auth/login",
        json={"email": EMAIL_DA_CONTA[conta], "senha": senhas[conta], "perfil": "admin"},
    )

    assert_erro(resposta, 401, MENSAGEM_CREDENCIAIS_INVALIDAS)


@pytest.mark.parametrize(
    "metodo, rota",
    [
        ("get", "/feedbacks/destinatarios"),
        ("post", "/feedbacks"),
        ("get", "/feedbacks/enviados"),
        ("get", "/feedbacks/recebidos"),
    ],
)
def test_admin_nao_envia_nem_recebe_feedback(entrar, metodo, rota):
    resposta = getattr(entrar("admin"), metodo)(rota, json={"destinatario_id": 1, "conteudo": "Oi"})

    assert resposta.status_code == 403
    assert resposta.get_json()["sucesso"] is False


def test_pasta_admin_so_abre_para_o_admin(app, entrar):
    sem_sessao = app.test_client().get("/admin/home.html")
    assert sem_sessao.status_code == 302
    assert sem_sessao.headers["Location"] == "/"

    lider = entrar("lider").get("/admin/home.html")
    assert lider.status_code == 302
    assert lider.headers["Location"] == "/publicador/home.html"

    admin = entrar("admin").get("/publicador/home.html")
    assert admin.status_code == 302
    assert admin.headers["Location"] == "/admin/home.html"


# ---------- A senha nunca aparece ----------


def test_respostas_nunca_trazem_senha_nem_hash(entrar, sessao):
    admin = entrar("admin")
    lider = entrar("lider")
    corpo_l = corpo_lider()
    corpo_c = corpo_colaborador()

    respostas = [
        admin.post("/usuarios/lideres", json=corpo_l),
        admin.get("/usuarios/lideres"),
        lider.post("/usuarios/colaboradores", json=corpo_c),
        lider.get("/usuarios/colaboradores"),
        lider.post("/usuarios/colaboradores", json=corpo_colaborador(senha="curta")),
    ]

    hashes = [u.senha_hash for u in sessao.scalars(select(Usuario))]
    for resposta in respostas:
        texto = json.dumps(resposta.get_json(), ensure_ascii=False)
        assert "senha" not in texto.replace("A senha deve ter", "")
        assert corpo_l["senha"] not in texto
        assert corpo_c["senha"] not in texto
        assert "curta" not in texto
        assert not any(h in texto for h in hashes)
