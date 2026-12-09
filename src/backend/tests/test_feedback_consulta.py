"""Testes da consulta dos feedbacks enviados e recebidos (issue #51).

Rodar a partir de src/backend:  python -m pytest

Cada teste usa um banco SQLite em memória (fixture `app` do conftest.py). Os
feedbacks são gravados direto no banco, com datas fixas, para controlar a
ordem. A sessão é criada direto no cookie de teste, sem passar pelo login.
"""

from contextlib import contextmanager
from datetime import datetime, timedelta, timezone

import pytest
from sqlalchemy import event

from extensions import db
from models import Equipe, Feedback, Papel, PontoMelhoria, StatusPontoMelhoria, TipoFeedback
from services.auth_service import MENSAGEM_SESSAO_EXPIRADA
from services.feedback_service import (
    MENSAGEM_LIMITE_INVALIDO,
    MENSAGEM_SO_PUBLICADOR_CONSULTA,
    MENSAGEM_SO_RECEPTOR_CONSULTA,
)

INICIO = datetime(2026, 12, 1, 9, 0, tzinfo=timezone.utc)
ABERTO = StatusPontoMelhoria.ABERTO
EM_ANDAMENTO = StatusPontoMelhoria.EM_ANDAMENTO
CONCLUIDO = StatusPontoMelhoria.CONCLUIDO


@pytest.fixture
def pessoas(criar_usuario):
    return {
        "lider": criar_usuario("lider@exemplo.com", Papel.LIDER, "Líder de Teste"),
        "outro_lider": criar_usuario("outro.lider@exemplo.com", Papel.LIDER, "Outro Líder"),
        "ana": criar_usuario("ana@exemplo.com", nome="Ana"),
        "bruno": criar_usuario("bruno@exemplo.com", nome="Bruno"),
    }


@pytest.fixture
def criar_feedback(sessao):
    """Grava um feedback com pontos [(descrição, status)], numa data fixa."""

    def _criar(autor, destinatario, dias=0, pontos=(("Ponto", ABERTO),), **campos):
        campos.setdefault("tipo", TipoFeedback.LIDER_PARA_COLABORADOR)
        feedback = Feedback(
            autor=autor,
            destinatario=destinatario,
            conteudo=f"Feedback do dia {dias}",
            criado_em=INICIO + timedelta(days=dias),
            pontos_melhoria=[PontoMelhoria(descricao=d, status=s) for d, s in pontos],
            **campos,
        )
        sessao.add(feedback)
        sessao.commit()
        return feedback

    return _criar


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def entrar_como(client):
    """Cria a sessão de um usuário, do jeito que o POST /auth/login cria."""

    def _entrar(usuario):
        perfil = "publicador" if usuario.papel == Papel.LIDER else "receptor"
        with client.session_transaction() as sessao_http:
            sessao_http["usuario_id"] = usuario.id
            sessao_http["perfil"] = perfil
        return client

    return _entrar


def assert_erro(resposta, status, mensagem):
    assert resposta.status_code == status
    assert resposta.get_json() == {"sucesso": False, "mensagem": mensagem}


@contextmanager
def contar_consultas():
    """Conta os SELECTs feitos nas tabelas de feedback dentro do bloco.

    A leitura do usuário da sessão fica de fora: ela não depende de quantos
    feedbacks existem.
    """
    consultas = []

    def _registrar(_conexao, _cursor, sql, *_args):
        texto = sql.lstrip().upper()
        if texto.startswith("SELECT") and ("FEEDBACK" in texto or "PONTO_MELHORIA" in texto):
            consultas.append(sql)

    event.listen(db.engine, "before_cursor_execute", _registrar)
    try:
        yield consultas
    finally:
        event.remove(db.engine, "before_cursor_execute", _registrar)


# ---------- GET /feedbacks/enviados ----------

def test_enviados_do_mais_novo_para_o_mais_antigo_com_os_pontos(
    entrar_como, pessoas, criar_feedback
):
    lider, ana, bruno = pessoas["lider"], pessoas["ana"], pessoas["bruno"]
    antigo = criar_feedback(lider, ana, dias=0)
    novo = criar_feedback(
        lider, bruno, dias=2, pontos=[("Primeiro", ABERTO), ("Segundo", CONCLUIDO)]
    )

    resposta = entrar_como(lider).get("/feedbacks/enviados")

    assert resposta.status_code == 200
    dados = resposta.get_json()
    assert dados["sucesso"] is True
    assert [f["id"] for f in dados["feedbacks"]] == [novo.id, antigo.id]
    primeiro = dados["feedbacks"][0]
    assert primeiro == {
        "id": novo.id,
        "destinatario": {"id": bruno.id, "nome": "Bruno"},
        "conteudo": "Feedback do dia 2",
        "criado_em": "2026-12-03T09:00:00Z",
        "pontos_melhoria": [
            {"id": novo.pontos_melhoria[0].id, "descricao": "Primeiro", "status": "ABERTO"},
            {"id": novo.pontos_melhoria[1].id, "descricao": "Segundo", "status": "CONCLUIDO"},
        ],
    }


def test_enviados_tem_o_mesmo_formato_do_201_do_envio(entrar_como, pessoas, sessao):
    lider, ana = pessoas["lider"], pessoas["ana"]
    sessao.add(Equipe(nome="Equipe", lider=lider, membros=[ana]))
    sessao.commit()
    cliente = entrar_como(lider)

    enviado = cliente.post(
        "/feedbacks",
        json={"destinatario_id": ana.id, "conteudo": "Texto", "pontos_melhoria": ["Ponto"]},
    ).get_json()["feedback"]
    consultado = cliente.get("/feedbacks/enviados").get_json()["feedbacks"][0]

    assert consultado == enviado


def test_empate_na_data_desempata_pelo_id_mais_novo(entrar_como, pessoas, criar_feedback):
    lider, ana = pessoas["lider"], pessoas["ana"]
    primeiro = criar_feedback(lider, ana, dias=1)
    segundo = criar_feedback(lider, ana, dias=1)

    resposta = entrar_como(lider).get("/feedbacks/enviados")

    assert [f["id"] for f in resposta.get_json()["feedbacks"]] == [segundo.id, primeiro.id]


def test_lider_nao_ve_os_enviados_de_outro_lider(entrar_como, pessoas, criar_feedback):
    meu = criar_feedback(pessoas["lider"], pessoas["ana"])
    criar_feedback(pessoas["outro_lider"], pessoas["bruno"])

    dados = entrar_como(pessoas["lider"]).get("/feedbacks/enviados").get_json()

    assert [f["id"] for f in dados["feedbacks"]] == [meu.id]
    assert dados["resumo"]["total"] == 1


def test_id_na_url_nao_escolhe_de_quem_sao_os_feedbacks(entrar_como, pessoas, criar_feedback):
    criar_feedback(pessoas["outro_lider"], pessoas["bruno"])
    outro_id = pessoas["outro_lider"].id

    resposta = entrar_como(pessoas["lider"]).get(
        f"/feedbacks/enviados?autor_id={outro_id}&usuario_id={outro_id}&id={outro_id}"
    )

    assert resposta.get_json()["feedbacks"] == []


def test_receptor_em_enviados_responde_403(entrar_como, pessoas):
    resposta = entrar_como(pessoas["ana"]).get("/feedbacks/enviados")

    assert_erro(resposta, 403, MENSAGEM_SO_PUBLICADOR_CONSULTA)


# ---------- GET /feedbacks/recebidos ----------

def test_recebidos_do_mais_novo_para_o_mais_antigo_com_autor(
    entrar_como, pessoas, criar_feedback
):
    lider, outro, ana = pessoas["lider"], pessoas["outro_lider"], pessoas["ana"]
    antigo = criar_feedback(lider, ana, dias=0)
    novo = criar_feedback(outro, ana, dias=5, pontos=[("A", ABERTO), ("B", ABERTO)])

    resposta = entrar_como(ana).get("/feedbacks/recebidos")

    assert resposta.status_code == 200
    feedbacks = resposta.get_json()["feedbacks"]
    assert [f["id"] for f in feedbacks] == [novo.id, antigo.id]
    assert feedbacks[0] == {
        "id": novo.id,
        "autor": {"id": outro.id, "nome": "Outro Líder"},
        "anonimo": False,
        "conteudo": "Feedback do dia 5",
        "criado_em": "2026-12-06T09:00:00Z",
        "pontos_melhoria": [
            {"id": novo.pontos_melhoria[0].id, "descricao": "A", "status": "ABERTO"},
            {"id": novo.pontos_melhoria[1].id, "descricao": "B", "status": "ABERTO"},
        ],
    }


def test_receptor_nao_ve_os_feedbacks_de_outro(entrar_como, pessoas, criar_feedback):
    meu = criar_feedback(pessoas["lider"], pessoas["ana"])
    criar_feedback(pessoas["lider"], pessoas["bruno"])

    dados = entrar_como(pessoas["ana"]).get("/feedbacks/recebidos").get_json()

    assert [f["id"] for f in dados["feedbacks"]] == [meu.id]
    assert dados["resumo"]["total"] == 1


def test_feedback_anonimo_volta_sem_autor(entrar_como, pessoas, criar_feedback):
    criar_feedback(
        None, pessoas["ana"], tipo=TipoFeedback.COLABORADOR_PARA_LIDER, anonimo=True
    )

    feedback = entrar_como(pessoas["ana"]).get("/feedbacks/recebidos").get_json()["feedbacks"][0]

    assert feedback["autor"] is None
    assert feedback["anonimo"] is True


def test_publicador_em_recebidos_responde_403(entrar_como, pessoas):
    resposta = entrar_como(pessoas["lider"]).get("/feedbacks/recebidos")

    assert_erro(resposta, 403, MENSAGEM_SO_RECEPTOR_CONSULTA)


# ---------- Resumo e limite ----------

def test_limite_corta_a_lista_mas_o_resumo_conta_todos(entrar_como, pessoas, criar_feedback):
    for dia in range(5):
        criar_feedback(pessoas["lider"], pessoas["ana"], dias=dia, pontos=[("P", ABERTO)])

    dados = entrar_como(pessoas["ana"]).get("/feedbacks/recebidos?limite=2").get_json()

    assert [f["conteudo"] for f in dados["feedbacks"]] == ["Feedback do dia 4", "Feedback do dia 3"]
    assert dados["resumo"] == {"total": 5, "pontos_melhoria_em_aberto": 5}


def test_limite_padrao_e_20(entrar_como, pessoas, criar_feedback):
    for dia in range(21):
        criar_feedback(pessoas["lider"], pessoas["ana"], dias=dia)

    dados = entrar_como(pessoas["lider"]).get("/feedbacks/enviados").get_json()

    assert len(dados["feedbacks"]) == 20
    assert dados["resumo"]["total"] == 21


def test_limite_aceita_1_e_50(entrar_como, pessoas, criar_feedback):
    criar_feedback(pessoas["lider"], pessoas["ana"])
    cliente = entrar_como(pessoas["lider"])

    assert cliente.get("/feedbacks/enviados?limite=1").status_code == 200
    assert cliente.get("/feedbacks/enviados?limite=50").status_code == 200


@pytest.mark.parametrize("limite", ["0", "51", "-1", "abc", "", "2.5", " 5", "+5", "１"])
@pytest.mark.parametrize("rota", ["enviados", "recebidos"])
def test_limite_invalido_responde_400(entrar_como, pessoas, rota, limite):
    usuario = pessoas["lider"] if rota == "enviados" else pessoas["ana"]

    resposta = entrar_como(usuario).get(f"/feedbacks/{rota}", query_string={"limite": limite})

    assert_erro(resposta, 400, MENSAGEM_LIMITE_INVALIDO)


def test_pontos_em_aberto_contam_aberto_e_em_andamento_e_ignoram_concluido(
    entrar_como, pessoas, criar_feedback
):
    criar_feedback(
        pessoas["lider"],
        pessoas["ana"],
        pontos=[("A", ABERTO), ("B", EM_ANDAMENTO), ("C", CONCLUIDO)],
    )
    criar_feedback(pessoas["lider"], pessoas["ana"], dias=1, pontos=[("D", CONCLUIDO)])
    # De outra pessoa: não entra na conta da Ana.
    criar_feedback(pessoas["lider"], pessoas["bruno"], pontos=[("E", ABERTO)])

    resumo = entrar_como(pessoas["ana"]).get("/feedbacks/recebidos").get_json()["resumo"]

    assert resumo == {"total": 2, "pontos_melhoria_em_aberto": 2}


@pytest.mark.parametrize("rota", ["enviados", "recebidos"])
def test_pessoa_sem_feedbacks_recebe_lista_vazia_e_resumo_zerado(entrar_como, pessoas, rota):
    usuario = pessoas["lider"] if rota == "enviados" else pessoas["ana"]

    resposta = entrar_como(usuario).get(f"/feedbacks/{rota}")

    assert resposta.status_code == 200
    assert resposta.get_json() == {
        "sucesso": True,
        "feedbacks": [],
        "resumo": {"total": 0, "pontos_melhoria_em_aberto": 0},
    }


# ---------- Sessão, métodos e consultas ao banco ----------

@pytest.mark.parametrize("rota", ["enviados", "recebidos"])
def test_sem_sessao_responde_401(client, rota):
    assert_erro(client.get(f"/feedbacks/{rota}"), 401, MENSAGEM_SESSAO_EXPIRADA)


@pytest.mark.parametrize("rota", ["enviados", "recebidos"])
def test_outros_metodos_respondem_405(entrar_como, pessoas, rota):
    resposta = entrar_como(pessoas["lider"]).post(f"/feedbacks/{rota}", json={})

    assert resposta.status_code == 405
    assert resposta.headers["Allow"] == "GET"


def test_numero_de_consultas_nao_cresce_com_os_feedbacks(entrar_como, pessoas, criar_feedback):
    """Sem N+1: os pontos vêm de uma vez, não com uma consulta por feedback."""
    cliente = entrar_como(pessoas["ana"])
    criar_feedback(pessoas["lider"], pessoas["ana"], pontos=[("A", ABERTO), ("B", ABERTO)])
    with contar_consultas() as com_um:
        cliente.get("/feedbacks/recebidos")

    for dia in range(1, 8):
        criar_feedback(pessoas["lider"], pessoas["ana"], dias=dia, pontos=[("A", ABERTO)] * 3)
    with contar_consultas() as com_oito:
        resposta = cliente.get("/feedbacks/recebidos")

    assert len(resposta.get_json()["feedbacks"]) == 8
    assert len(com_oito) == len(com_um)
    # Lista (com autor e destinatário), pontos, total e pontos em aberto.
    assert len(com_oito) == 4
