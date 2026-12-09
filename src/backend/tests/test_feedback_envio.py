"""Testes do envio de feedback (issue #50) e das estratégias de envio (ADR-011).

Rodar a partir de src/backend:  python -m pytest

Cada teste usa um banco SQLite em memória (fixture `app` do conftest.py). A
sessão é criada direto no cookie de teste, sem passar pelo login, que já tem
os próprios testes (test_auth.py e test_sessao.py).
"""

import re

import pytest
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError

from models import Equipe, Feedback, Papel, PontoMelhoria, StatusPontoMelhoria, TipoFeedback
from repositories.feedback_repository import FeedbackRepository
from services.auth_service import MENSAGEM_SESSAO_EXPIRADA
from services.estrategias_envio import (
    MENSAGEM_ANONIMO_INVALIDO,
    MENSAGEM_DESTINATARIO_INVALIDO,
    MENSAGEM_LIDER_INVALIDO,
    MENSAGEM_PERFIL_NAO_ENVIA,
    EnvioAnonimoParaLider,
    EnvioColaboradorParaLider,
    EnvioLiderParaColaborador,
    EstrategiaInvalida,
    PerfilSemEstrategia,
    escolher_estrategia,
)
from services.feedback_service import (
    MENSAGEM_SO_PUBLICADOR,
    AcessoNegado,
    ErroDeValidacao,
    FeedbackService,
    SemEstrategia,
)

FORMATO_DATA_UTC = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")


@pytest.fixture
def equipe(sessao, criar_usuario):
    """Uma equipe com líder, dois colaboradores ativos e um inativo, e outra equipe ao lado."""
    lider = criar_usuario("lider@exemplo.com", Papel.LIDER, "Líder da Equipe")
    time = Equipe(nome="Equipe A", lider=lider)
    sessao.add(time)
    sessao.commit()

    zeca = criar_usuario("zeca@exemplo.com", nome="Zeca", equipe=time)
    agata = criar_usuario("agata@exemplo.com", nome="Ágata", equipe=time)
    inativo = criar_usuario("inativo@exemplo.com", nome="Inativo", equipe=time, ativo=False)
    # O líder também é membro da própria equipe: não pode aparecer como destinatário.
    lider.equipe = time
    sessao.commit()

    outro_lider = criar_usuario("outro.lider@exemplo.com", Papel.LIDER, "Outro Líder")
    outra_equipe = Equipe(nome="Equipe B", lider=outro_lider)
    sessao.add(outra_equipe)
    sessao.commit()
    de_fora = criar_usuario("defora@exemplo.com", nome="De Fora", equipe=outra_equipe)

    return {
        "lider": lider,
        "zeca": zeca,
        "agata": agata,
        "inativo": inativo,
        "outro_lider": outro_lider,
        "de_fora": de_fora,
    }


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


@pytest.fixture
def lider_logado(entrar_como, equipe):
    return entrar_como(equipe["lider"])


def corpo_valido(destinatario_id, **mudancas):
    corpo = {
        "destinatario_id": destinatario_id,
        "conteudo": "Ótima apresentação na reunião de ontem.",
        "pontos_melhoria": ["Chegar no horário", "Revisar os slides antes"],
    }
    corpo.update(mudancas)
    return corpo


def contar(sessao, modelo):
    return sessao.scalar(select(func.count()).select_from(modelo))


def assert_erro(resposta, status, mensagem):
    assert resposta.status_code == status
    assert resposta.get_json() == {"sucesso": False, "mensagem": mensagem}


# ---------- POST /feedbacks: envio válido ----------

def test_envio_valido_grava_feedback_e_pontos(lider_logado, equipe, sessao):
    zeca = equipe["zeca"]
    resposta = lider_logado.post("/feedbacks", json=corpo_valido(zeca.id))

    assert resposta.status_code == 201
    dados = resposta.get_json()
    assert dados["sucesso"] is True
    feedback = dados["feedback"]
    assert feedback["destinatario"] == {"id": zeca.id, "nome": "Zeca"}
    assert feedback["conteudo"] == "Ótima apresentação na reunião de ontem."
    assert FORMATO_DATA_UTC.match(feedback["criado_em"])
    assert [p["descricao"] for p in feedback["pontos_melhoria"]] == [
        "Chegar no horário",
        "Revisar os slides antes",
    ]
    assert all(p["status"] == "ABERTO" for p in feedback["pontos_melhoria"])
    assert set(feedback) == {"id", "destinatario", "conteudo", "criado_em", "pontos_melhoria"}

    gravado = sessao.get(Feedback, feedback["id"])
    assert gravado.tipo == TipoFeedback.LIDER_PARA_COLABORADOR
    assert gravado.anonimo is False
    assert gravado.autor_id == equipe["lider"].id
    assert gravado.destinatario_id == zeca.id
    assert len(gravado.pontos_melhoria) == 2
    assert all(p.status == StatusPontoMelhoria.ABERTO for p in gravado.pontos_melhoria)


def test_tipo_e_anonimo_enviados_pelo_front_sao_ignorados(lider_logado, equipe, sessao):
    corpo = corpo_valido(equipe["zeca"].id, tipo="COLABORADOR_PARA_LIDER", anonimo=True)
    resposta = lider_logado.post("/feedbacks", json=corpo)

    assert resposta.status_code == 201
    gravado = sessao.get(Feedback, resposta.get_json()["feedback"]["id"])
    assert gravado.tipo == TipoFeedback.LIDER_PARA_COLABORADOR
    assert gravado.anonimo is False
    assert gravado.autor_id == equipe["lider"].id


def test_conteudo_e_pontos_sao_gravados_sem_espacos_nas_pontas(lider_logado, equipe, sessao):
    corpo = corpo_valido(equipe["zeca"].id, conteudo="  Texto  ", pontos_melhoria=["  Ponto  "])
    resposta = lider_logado.post("/feedbacks", json=corpo)

    assert resposta.status_code == 201
    gravado = sessao.get(Feedback, resposta.get_json()["feedback"]["id"])
    assert gravado.conteudo == "Texto"
    assert gravado.pontos_melhoria[0].descricao == "Ponto"


def test_aceita_os_limites_exatos(lider_logado, equipe):
    corpo = corpo_valido(
        equipe["zeca"].id,
        conteudo="é" * 2000,
        pontos_melhoria=["ã" * 300] * 10,
    )
    resposta = lider_logado.post("/feedbacks", json=corpo)

    assert resposta.status_code == 201
    assert len(resposta.get_json()["feedback"]["pontos_melhoria"]) == 10


def test_feedback_no_limite_com_emojis_nao_e_barrado_pelo_tamanho_do_corpo(lider_logado, equipe):
    # 5.000 emojis (4 bytes cada em UTF-8) passariam do antigo limite de 16 KB.
    corpo = corpo_valido(
        equipe["zeca"].id, conteudo="🍓" * 2000, pontos_melhoria=["🍓" * 300] * 10
    )
    resposta = lider_logado.post("/feedbacks", json=corpo)

    assert resposta.status_code == 201


# ---------- POST /feedbacks: pontos de melhoria inválidos ----------

@pytest.mark.parametrize(
    ("pontos", "mensagem"),
    [
        (None, "Registre pelo menos um ponto de melhoria."),
        ([], "Registre pelo menos um ponto de melhoria."),
        ("Um ponto só", "Envie os pontos de melhoria em uma lista."),
        (["Ok", "   "], "O ponto de melhoria 2 está vazio."),
        (["Ok", 123], "O ponto de melhoria 2 está vazio."),
        (["Ponto"] * 11, "Registre no máximo 10 pontos de melhoria."),
        (["Ok", "x" * 301], "O ponto de melhoria 2 pode ter no máximo 300 caracteres."),
    ],
)
def test_pontos_invalidos_respondem_400_e_nada_e_gravado(
    lider_logado, equipe, sessao, pontos, mensagem
):
    corpo = corpo_valido(equipe["zeca"].id, pontos_melhoria=pontos)
    if pontos is None:
        del corpo["pontos_melhoria"]
    resposta = lider_logado.post("/feedbacks", json=corpo)

    assert_erro(resposta, 400, mensagem)
    assert contar(sessao, Feedback) == 0
    assert contar(sessao, PontoMelhoria) == 0


# ---------- POST /feedbacks: conteúdo inválido ----------

@pytest.mark.parametrize(
    ("conteudo", "mensagem"),
    [
        ("", "Escreva o feedback."),
        ("   \n  ", "Escreva o feedback."),
        (None, "Escreva o feedback."),
        (42, "Escreva o feedback."),
        ("x" * 2001, "O feedback pode ter no máximo 2000 caracteres."),
    ],
)
def test_conteudo_invalido_responde_400(lider_logado, equipe, sessao, conteudo, mensagem):
    resposta = lider_logado.post("/feedbacks", json=corpo_valido(equipe["zeca"].id, conteudo=conteudo))

    assert_erro(resposta, 400, mensagem)
    assert contar(sessao, Feedback) == 0


# ---------- POST /feedbacks: destinatário inválido ----------

@pytest.mark.parametrize(
    "destinatario",
    ["de_fora", "inativo", "lider", "outro_lider", "inexistente", "vazio", "texto", "booleano"],
)
def test_destinatario_invalido_responde_sempre_a_mesma_mensagem(
    lider_logado, equipe, sessao, destinatario
):
    ids = {nome: usuario.id for nome, usuario in equipe.items()}
    ids.update(inexistente=99_999, vazio=None, texto=str(equipe["zeca"].id), booleano=True)
    resposta = lider_logado.post("/feedbacks", json=corpo_valido(ids[destinatario]))

    assert_erro(resposta, 400, MENSAGEM_DESTINATARIO_INVALIDO)
    assert contar(sessao, Feedback) == 0


# ---------- POST /feedbacks: corpo, sessão e perfil ----------

def test_corpo_que_nao_e_json_responde_400(lider_logado):
    resposta = lider_logado.post("/feedbacks", data="conteudo=oi")

    assert_erro(resposta, 400, "Envie o feedback em JSON.")


def test_json_que_nao_e_objeto_responde_400(lider_logado):
    resposta = lider_logado.post("/feedbacks", json=["não", "é", "objeto"])

    assert_erro(resposta, 400, "Envie o feedback em JSON.")


def test_receptor_nao_envia_feedback(entrar_como, equipe, sessao):
    cliente = entrar_como(equipe["zeca"])
    resposta = cliente.post("/feedbacks", json=corpo_valido(equipe["agata"].id))

    assert_erro(resposta, 403, MENSAGEM_SO_PUBLICADOR)
    assert contar(sessao, Feedback) == 0


def test_sem_sessao_responde_401(client, equipe, sessao):
    resposta = client.post("/feedbacks", json=corpo_valido(equipe["zeca"].id))

    assert_erro(resposta, 401, MENSAGEM_SESSAO_EXPIRADA)
    assert contar(sessao, Feedback) == 0


def test_outros_metodos_em_feedbacks_respondem_405(lider_logado):
    resposta = lider_logado.put("/feedbacks", json={})

    assert resposta.status_code == 405
    assert resposta.headers["Allow"] == "POST"


# ---------- GET /feedbacks/destinatarios ----------

def test_destinatarios_sao_os_colaboradores_ativos_da_equipe_em_ordem_alfabetica(
    lider_logado, equipe
):
    resposta = lider_logado.get("/feedbacks/destinatarios")

    assert resposta.status_code == 200
    assert resposta.get_json() == {
        "sucesso": True,
        "destinatarios": [
            {"id": equipe["agata"].id, "nome": "Ágata"},
            {"id": equipe["zeca"].id, "nome": "Zeca"},
        ],
    }


def test_lider_sem_equipe_recebe_lista_vazia(entrar_como, criar_usuario):
    sozinho = criar_usuario("sozinho@exemplo.com", Papel.LIDER, "Líder Sem Equipe")
    resposta = entrar_como(sozinho).get("/feedbacks/destinatarios")

    assert resposta.status_code == 200
    assert resposta.get_json() == {"sucesso": True, "destinatarios": []}


def test_receptor_nao_lista_destinatarios(entrar_como, equipe):
    resposta = entrar_como(equipe["zeca"]).get("/feedbacks/destinatarios")

    assert_erro(resposta, 403, MENSAGEM_SO_PUBLICADOR)


def test_destinatarios_sem_sessao_responde_401(client):
    resposta = client.get("/feedbacks/destinatarios")

    assert_erro(resposta, 401, MENSAGEM_SESSAO_EXPIRADA)


def test_outros_metodos_em_destinatarios_respondem_405(lider_logado):
    resposta = lider_logado.post("/feedbacks/destinatarios", json={})

    assert resposta.status_code == 405
    assert resposta.headers["Allow"] == "GET"


# ---------- Transação (repositório) ----------

def test_se_um_ponto_falha_no_banco_nada_e_gravado(equipe, sessao):
    # Sem passar pelo service: o banco recusa o ponto vazio (CHECK
    # descricao_preenchida), e o feedback não pode ficar gravado sozinho.
    with pytest.raises(IntegrityError):
        FeedbackRepository(sessao).gravar(
            tipo=TipoFeedback.LIDER_PARA_COLABORADOR,
            autor_id=equipe["lider"].id,
            destinatario_id=equipe["zeca"].id,
            conteudo="Texto",
            anonimo=False,
            descricoes=["Ponto bom", "   "],
        )

    assert contar(sessao, Feedback) == 0
    assert contar(sessao, PontoMelhoria) == 0


# ---------- Strategy: escolha da estratégia (cliente) ----------

def test_publicador_sempre_usa_lider_para_colaborador():
    assert isinstance(escolher_estrategia("publicador"), EnvioLiderParaColaborador)
    assert isinstance(escolher_estrategia("publicador", True), EnvioLiderParaColaborador)


@pytest.mark.parametrize("anonimo", [None, False])
def test_receptor_identificado_usa_colaborador_para_lider(anonimo):
    assert isinstance(escolher_estrategia("receptor", anonimo), EnvioColaboradorParaLider)


def test_receptor_anonimo_usa_anonimo_para_lider():
    assert isinstance(escolher_estrategia("receptor", True), EnvioAnonimoParaLider)


@pytest.mark.parametrize("anonimo", ["true", "sim", 1, 0, [], {}])
def test_anonimo_que_nao_e_booleano_e_recusado(anonimo):
    with pytest.raises(EstrategiaInvalida, match=MENSAGEM_ANONIMO_INVALIDO):
        escolher_estrategia("receptor", anonimo)


@pytest.mark.parametrize("perfil", ["admin", "", None])
def test_perfil_sem_estrategia_e_recusado(perfil):
    with pytest.raises(PerfilSemEstrategia, match=MENSAGEM_PERFIL_NAO_ENVIA):
        escolher_estrategia(perfil)


# ---------- Strategy: contexto (FeedbackService) ----------

def test_contexto_sem_estrategia_nao_envia(equipe, sessao):
    servico = FeedbackService(FeedbackRepository(sessao))
    usuario = {"id": equipe["lider"].id, "perfil": "publicador"}

    with pytest.raises(SemEstrategia):
        servico.enviar(usuario, corpo_valido(equipe["zeca"].id))
    assert contar(sessao, Feedback) == 0


def test_contexto_confere_o_perfil_da_estrategia(equipe, sessao):
    servico = FeedbackService(FeedbackRepository(sessao), EnvioLiderParaColaborador())
    usuario = {"id": equipe["zeca"].id, "perfil": "receptor"}

    with pytest.raises(AcessoNegado, match=MENSAGEM_PERFIL_NAO_ENVIA):
        servico.enviar(usuario, corpo_valido(equipe["agata"].id))
    assert contar(sessao, Feedback) == 0


def test_trocar_a_estrategia_muda_o_envio_sem_mudar_o_contexto(equipe, sessao):
    servico = FeedbackService(FeedbackRepository(sessao))
    zeca = {"id": equipe["zeca"].id, "perfil": "receptor"}
    corpo = {"destinatario_id": equipe["lider"].id, "conteudo": "Obrigado pelo apoio."}

    servico.definir_estrategia(EnvioColaboradorParaLider())
    identificado = sessao.get(Feedback, servico.enviar(zeca, corpo)["id"])

    servico.definir_estrategia(EnvioAnonimoParaLider())
    anonimo = sessao.get(Feedback, servico.enviar(zeca, corpo)["id"])

    assert (identificado.tipo, identificado.autor_id, identificado.anonimo) == (
        TipoFeedback.COLABORADOR_PARA_LIDER,
        equipe["zeca"].id,
        False,
    )
    assert (anonimo.tipo, anonimo.autor_id, anonimo.anonimo) == (
        TipoFeedback.COLABORADOR_PARA_LIDER,
        None,
        True,
    )


# ---------- Opção A: envio do receptor bloqueado na API (MVP, ADR-006) ----------
# As estratégias do receptor existem, mas a API ainda não as expõe. O 403 vem
# antes de escolher a estratégia, então nenhum corpo do receptor recebe 400.

@pytest.mark.parametrize(
    "extra",
    [{}, {"anonimo": False}, {"anonimo": True}, {"anonimo": "true"}],
    ids=["identificado", "anonimo-false", "anonimo-true", "anonimo-invalido"],
)
def test_receptor_nao_envia_ao_lider_pela_api(entrar_como, equipe, sessao, extra):
    cliente = entrar_como(equipe["zeca"])
    corpo = {"destinatario_id": equipe["lider"].id, "conteudo": "As reuniões ajudaram.", **extra}
    resposta = cliente.post("/feedbacks", json=corpo)

    assert_erro(resposta, 403, MENSAGEM_SO_PUBLICADOR)
    assert contar(sessao, Feedback) == 0


# ---------- Strategy: estratégias do receptor no contexto (RF12, RF13) ----------
# Testadas direto no FeedbackService, sem passar pela API.

def servico_do_receptor(sessao, estrategia):
    return FeedbackService(FeedbackRepository(sessao), estrategia)


def receptor(usuario):
    return {"id": usuario.id, "perfil": "receptor"}


def test_receptor_envia_feedback_identificado_ao_lider(equipe, sessao):
    lider = equipe["lider"]
    servico = servico_do_receptor(sessao, EnvioColaboradorParaLider())
    feedback = servico.enviar(
        receptor(equipe["zeca"]), {"destinatario_id": lider.id, "conteudo": "As reuniões ajudaram."}
    )

    assert feedback["destinatario"] == {"id": lider.id, "nome": "Líder da Equipe"}
    assert feedback["pontos_melhoria"] == []
    gravado = sessao.get(Feedback, feedback["id"])
    assert gravado.tipo == TipoFeedback.COLABORADOR_PARA_LIDER
    assert gravado.autor_id == equipe["zeca"].id
    assert gravado.anonimo is False


def test_receptor_envia_feedback_anonimo_sem_gravar_o_autor(equipe, sessao):
    servico = servico_do_receptor(sessao, EnvioAnonimoParaLider())
    corpo = {
        "destinatario_id": equipe["lider"].id,
        "conteudo": "Gostaria de mais retorno nas entregas.",
        "pontos_melhoria": ["Marcar conversas individuais"],
    }
    feedback = servico.enviar(receptor(equipe["zeca"]), corpo)

    assert "autor" not in feedback
    gravado = sessao.get(Feedback, feedback["id"])
    assert gravado.tipo == TipoFeedback.COLABORADOR_PARA_LIDER
    assert gravado.anonimo is True
    assert gravado.autor_id is None
    assert [p.descricao for p in gravado.pontos_melhoria] == ["Marcar conversas individuais"]


@pytest.mark.parametrize("destinatario", ["agata", "outro_lider", "de_fora", "zeca", "inexistente"])
def test_receptor_so_envia_ao_lider_da_propria_equipe(equipe, sessao, destinatario):
    ids = {nome: usuario.id for nome, usuario in equipe.items()}
    ids["inexistente"] = 99_999
    servico = servico_do_receptor(sessao, EnvioColaboradorParaLider())

    with pytest.raises(ErroDeValidacao, match=MENSAGEM_LIDER_INVALIDO):
        servico.enviar(
            receptor(equipe["zeca"]), {"destinatario_id": ids[destinatario], "conteudo": "Texto"}
        )
    assert contar(sessao, Feedback) == 0


def test_pontos_do_receptor_continuam_validados(equipe, sessao):
    servico = servico_do_receptor(sessao, EnvioColaboradorParaLider())
    corpo = {"destinatario_id": equipe["lider"].id, "conteudo": "Texto", "pontos_melhoria": ["  "]}

    with pytest.raises(ErroDeValidacao, match="O ponto de melhoria 1 está vazio."):
        servico.enviar(receptor(equipe["zeca"]), corpo)
    assert contar(sessao, Feedback) == 0


def test_destinatario_do_receptor_e_o_lider_da_equipe(equipe, sessao):
    servico = servico_do_receptor(sessao, EnvioColaboradorParaLider())

    assert servico.listar_destinatarios(receptor(equipe["zeca"])) == [
        {"id": equipe["lider"].id, "nome": "Líder da Equipe"}
    ]


def test_receptor_sem_equipe_nao_tem_destinatario(sessao, criar_usuario):
    sozinho = criar_usuario("sozinho@exemplo.com", nome="Sem Equipe")
    servico = servico_do_receptor(sessao, EnvioColaboradorParaLider())

    assert servico.listar_destinatarios(receptor(sozinho)) == []


def test_lider_inativo_nao_e_destinatario(equipe, sessao):
    equipe["lider"].desativar()
    sessao.commit()
    servico = servico_do_receptor(sessao, EnvioColaboradorParaLider())

    assert servico.listar_destinatarios(receptor(equipe["zeca"])) == []
