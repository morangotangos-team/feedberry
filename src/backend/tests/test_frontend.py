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

    assert len(formularios) == 3  # publicador, receptor e administrador (#78)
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


# ---------- tela de envio de feedback (issue #52) ----------
# As páginas de /publicador/ pedem sessão (#42), então os testes leem os arquivos
# direto do disco, como os da #43.


def _todos_os_js():
    return sorted(PASTA_FRONTEND.rglob("*.js"))


@pytest.mark.parametrize(
    "caminho", ["/publicador/enviar-feedback.html", "/publicador/enviar-feedback.js", "/publicador/enviar-feedback.css"]
)
def test_tela_de_envio_sem_sessao_redireciona_para_o_login(client, caminho):
    resposta = client.get(caminho)

    assert resposta.status_code == 302
    assert resposta.headers["Location"] == "/"


def test_formulario_de_envio_usa_post():
    # Como no login (#36): se o JavaScript falhar, nada do que foi digitado vai para a URL.
    html = _ler_do_front("publicador/enviar-feedback.html")
    formularios = re.findall(r"<form\b[^>]*>", html)

    assert len(formularios) == 1
    assert re.search(r'\bmethod="post"', formularios[0], re.IGNORECASE)
    assert "novalidate" in formularios[0]


def test_formulario_de_envio_tem_rotulos_e_area_de_erro_acessiveis():
    html = _ler_do_front("publicador/enviar-feedback.html")

    for campo in ("campo-destinatario", "campo-conteudo"):
        assert f'<label class="rotulo" for="{campo}">' in html
    assert "<legend" in html  # pontos de melhoria agrupados em um fieldset
    assert re.search(r'<p class="envio__erro-api" role="alert" data-erro-api></p>', html)
    assert 'maxlength="2000"' in html
    assert ">0/2000<" in html
    assert 'href="home.html"' in html  # Cancelar volta para a home


def test_tela_de_envio_segue_a_protecao_das_homes():
    codigo = _ler_do_front("publicador/enviar-feedback.js")

    assert "obterUsuarioLogado()" in codigo
    assert "sessao=expirada" not in codigo  # sem sessão ao abrir: pode ser quem nunca entrou
    assert "location.replace(LOGIN)" in codigo
    assert "paginaAtual: 'enviar'" in codigo  # item Enviar ativo no menu


def test_tela_de_envio_tem_os_limites_do_back_end():
    codigo = _ler_do_front("publicador/enviar-feedback.js")

    assert "conteudo: 2000" in codigo
    assert "pontoMelhoria: 300" in codigo
    assert "minPontos: 1" in codigo
    assert "maxPontos: 10" in codigo


def test_tela_de_envio_evita_envio_duplo_e_escapa_o_texto_da_api():
    codigo = _ler_do_front("publicador/enviar-feedback.js")

    assert "if (enviando) return;" in codigo
    assert "'Enviando...'" in codigo
    assert "escaparHtml(d.nome)" in codigo
    assert "Feedback enviado para ${nome}." in codigo


def test_servico_de_feedback_usa_as_rotas_do_contrato():
    codigo = _ler_do_front("servicos/feedback.js")

    assert "from './api.js'" in codigo
    assert "'/feedbacks/destinatarios'" in codigo
    assert "'/feedbacks'" in codigo
    assert "/feedbacks/enviados?" in codigo
    for campo in ("destinatario_id", "conteudo", "pontos_melhoria"):
        assert campo in codigo


def test_nenhum_fetch_fora_de_servicos_api_js():
    com_fetch = [
        str(arquivo.relative_to(PASTA_FRONTEND))
        for arquivo in _todos_os_js()
        if re.search(r"\bfetch\(", arquivo.read_text(encoding="utf-8"))
    ]

    assert [c.replace("\\", "/") for c in com_fetch] == ["servicos/api.js"]


def test_publicador_nao_importa_de_receptor():
    for arquivo in (PASTA_FRONTEND / "publicador").glob("*.js"):
        assert "receptor/" not in "\n".join(
            linha for linha in arquivo.read_text(encoding="utf-8").splitlines() if linha.startswith("import")
        ), arquivo.name


def test_home_do_publicador_usa_a_tela_de_envio_e_os_enviados_da_api():
    home = _ler_do_front("publicador/home.js")
    mock = _ler_do_front("publicador/dados-mock.js")

    assert "enviar: 'enviar-feedback.html'" in home
    assert "listarEnviados({ limite: 4 })" in home
    assert "resumo.pontos_melhoria_em_aberto" in home
    assert "feedbacksEnviados" not in home
    assert "feedbacksEnviados" not in mock


def test_card_de_feedback_do_mvp_nao_mostra_tipo_competencias_nem_agradecer():
    js = _ler_do_front("componentes/card-feedback/card-feedback.js")
    css = _ler_do_front("componentes/card-feedback/card-feedback.css")

    for removido in ("TIPOS", "competencias", "agradecer", "Agradecer", "feedback.tipo"):
        assert removido not in js
    assert "chip--" not in css
    for campo in ("conteudo", "criado_em", "pontos_melhoria"):
        assert f"feedback.{campo}" in js
    assert "ponto de melhoria" in js


# ---------- feedbacks recebidos na home do receptor (issue #53) ----------
# Também leem os arquivos direto do disco: as páginas de /receptor/ pedem sessão (#42).


def test_servico_de_feedback_lista_os_recebidos_pela_rota_do_contrato():
    codigo = _ler_do_front("servicos/feedback.js")

    assert "export async function listarRecebidos({ limite = 4 } = {})" in codigo
    assert "/feedbacks/recebidos?" in codigo
    assert "pontos_melhoria_em_aberto" in codigo


def test_receptor_nao_importa_de_publicador():
    for arquivo in (PASTA_FRONTEND / "receptor").glob("*.js"):
        assert "publicador/" not in "\n".join(
            linha for linha in arquivo.read_text(encoding="utf-8").splitlines() if linha.startswith("import")
        ), arquivo.name


def test_home_do_receptor_usa_os_recebidos_da_api():
    home = _ler_do_front("receptor/home.js")
    mock = _ler_do_front("receptor/dados-mock.js")

    assert "listarRecebidos({ limite: 4 })" in home
    assert "resumo.pontos_melhoria_em_aberto" in home
    assert "valor: resumo ? total" in home  # "recebidos" do resumo vem de resumo.total
    # recebidos e pontos de melhoria saíram dos dados de exemplo; metas e lembretes ficaram
    for removido in ("feedbacksRecebidos", "pontosMelhoria"):
        assert removido not in home
        assert removido not in mock
    for ficou in ("export const metas", "export const lembretes"):
        assert ficou in mock
    assert "agradecer" not in home  # o card do MVP não tem mais Agradecer (#52)


def test_home_do_receptor_tem_carregando_erro_e_estado_vazio():
    home = _ler_do_front("receptor/home.js")

    assert '<p class="carregando" role="status">Carregando feedbacks recebidos...</p>' in home
    assert '<div role="alert">' in home
    assert "'Não foi possível carregar os feedbacks recebidos'" in home
    assert "'Você ainda não recebeu feedbacks'" in home
    assert "'Quando o seu líder enviar, eles aparecem aqui.'" in home
    assert "if (erro.status === 401) return;" in home  # a API já levou para o login
    assert ".carregando{" in _ler_do_front("receptor/home.css")


def test_home_do_receptor_abre_o_detalhe_pelo_botao_do_card():
    home = _ler_do_front("receptor/home.js")
    card = _ler_do_front("componentes/card-feedback/card-feedback.js")

    assert "verDetalhe: true" in home
    assert "[data-acao=\"ver-feedback\"]" in home
    assert "abrirDetalheFeedback(feedback, { modo: 'recebido', origem: botao })" in home
    # o botão é um <button> de verdade (abre pelo teclado) e só aparece quando pedido
    assert "verDetalhe = false" in card
    assert '<button class="btn ghost sm card-feedback__ver" type="button" data-acao="ver-feedback"' in card
    assert 'aria-haspopup="dialog"' in card


def test_status_dos_pontos_e_traduzido_em_um_so_lugar():
    status = _ler_do_front("utils/status.js")

    assert "ABERTO: 'Em aberto'" in status
    assert "EM_ANDAMENTO: 'Em andamento'" in status
    assert "CONCLUIDO: 'Concluído'" in status
    # nenhum outro arquivo monta a sua própria tabela de tradução dos valores da API
    for arquivo in _todos_os_js():
        if arquivo.name == "status.js":
            continue
        codigo = arquivo.read_text(encoding="utf-8")
        assert not re.search(r"\b(ABERTO|EM_ANDAMENTO|CONCLUIDO)\s*:", codigo), arquivo.name


def test_detalhe_do_feedback_e_um_dialog_acessivel():
    js = _ler_do_front("componentes/detalhe-feedback/detalhe-feedback.js")

    assert "document.createElement('dialog')" in js
    assert ".showModal()" in js  # modal: o foco fica dentro dele
    assert "setAttribute('aria-labelledby', ID_TITULO)" in js
    assert 'data-acao="fechar-detalhe"' in js and ">Fechar</button>" in js
    assert "addEventListener('close'" in js  # Esc e Fechar passam pelo evento close
    assert "origem.focus()" in js  # o foco volta para o card


def test_detalhe_do_feedback_nao_testa_o_perfil_e_escapa_o_texto():
    js = _ler_do_front("componentes/detalhe-feedback/detalhe-feedback.js")

    for proibido in (".perfil", "perfil ===", "perfil !==", "'receptor'", "'publicador'", "fetch(", "servicos/"):
        assert proibido not in js
    for campo in ("feedback.conteudo", "ponto.descricao", "titulo", "dataCompleta(feedback.criado_em)"):
        assert f"escaparHtml({campo})" in js
    assert "from '../../utils/status.js'" in js
    # anônimo: nunca lê o autor (UC13)
    assert "feedback.anonimo ? null : feedback.autor?.nome" in js
    assert "'Feedback anônimo'" in js


def test_detalhe_do_feedback_esta_no_css_e_no_readme_dos_componentes():
    assert '@import url("./detalhe-feedback/detalhe-feedback.css");' in _ler_do_front("componentes/componentes.css")
    readme = _ler_do_front("componentes/README.md")
    assert "`detalhe-feedback`" in readme
    assert "abrirDetalheFeedback" in readme
    assert "status.js" in readme


# ---------- telas de cadastro de usuários (issue #78) ----------
# Não há cadastro livre (ADR-012): o administrador cadastra os líderes e cada
# líder cadastra os colaboradores. As páginas de /publicador/ pedem sessão (#42),
# então os testes leem os arquivos direto do disco, como os da #43.

PAGINAS_DE_CADASTRO = ["admin/cadastrar-lider.html", "publicador/cadastrar-colaborador.html"]


def test_login_tem_a_aba_do_administrador_no_mesmo_padrao(client):
    html = client.get("/").get_data(as_text=True)

    assert re.search(r'role="tab" id="aba-admin" data-perfil="admin"', html)
    assert 'aria-controls="painel-admin" aria-selected="false" tabindex="-1"' in html
    assert re.search(r'role="tabpanel" id="painel-admin" aria-labelledby="aba-admin" hidden', html)
    assert "Acesso do administrador" in html
    assert 'aria-controls="admin-senha"' in html  # botão de mostrar a senha


def test_login_nao_tem_cadastro_livre(client):
    html = client.get("/").get_data(as_text=True)
    sem_comentarios = re.sub(r"<!--.*?-->", "", html, flags=re.DOTALL).lower()

    assert "criar conta" not in sem_comentarios
    links = re.findall(r"<a\b[^>]*>.*?</a>", sem_comentarios, flags=re.DOTALL)
    assert links  # "Esqueci minha senha"
    assert not [link for link in links if "cadastr" in link or "conta" in link]


def test_login_js_leva_o_administrador_para_a_home_dele():
    codigo = _ler_do_front("login/login.js")

    assert "admin: { titulo: 'Acesso do administrador', home: 'admin/home.html' }" in codigo
    assert "ativarMostrarSenha()" in codigo


@pytest.mark.parametrize("caminho", PAGINAS_DE_CADASTRO)
def test_formularios_de_cadastro_usam_post(caminho):
    # Como no login (#36): se o JavaScript falhar, a senha nunca vai para a URL.
    html = _ler_do_front(caminho)
    formularios = re.findall(r"<form\b[^>]*>", html)

    assert len(formularios) == 1
    assert re.search(r'\bmethod="post"', formularios[0], re.IGNORECASE)
    assert "novalidate" in formularios[0]


@pytest.mark.parametrize("caminho", PAGINAS_DE_CADASTRO)
def test_senhas_do_cadastro_usam_new_password_e_o_botao_de_mostrar(caminho):
    html = _ler_do_front(caminho)
    senhas = re.findall(r'<input\b[^>]*type="password"[^>]*>', html)

    assert len(senhas) == 2  # senha inicial e confirmação
    for campo in senhas:
        assert 'autocomplete="new-password"' in campo, campo
        assert 'maxlength="128"' in campo, campo
    assert html.count("data-alternar-senha") == 2
    assert "Passe a senha inicial para a pessoa por um canal seguro" in html


@pytest.mark.parametrize("caminho", PAGINAS_DE_CADASTRO)
def test_formularios_de_cadastro_tem_rotulos_limites_e_erros_acessiveis(caminho):
    html = _ler_do_front(caminho)

    for campo in ("nome", "email", "senha", "confirmacao"):
        assert f'<label class="rotulo" for="campo-{campo}">' in html
        assert f'data-erro-campo="{campo}"' in html
    assert re.search(r'<input id="campo-nome" name="nome"[^>]*maxlength="120"', html)
    assert re.search(r'<input id="campo-email" name="email" type="email"[^>]*maxlength="254"', html)
    assert re.search(r'<p class="cadastro__erro-api" role="alert"[^>]*data-erro-api></p>', html)
    assert 'href="home.html">Cancelar</a>' in html


def test_cadastro_de_lider_tem_o_nome_da_equipe():
    html = _ler_do_front("admin/cadastrar-lider.html")

    assert '<label class="rotulo" for="campo-equipe">Nome da equipe</label>' in html
    assert re.search(r'<input id="campo-equipe" name="equipe"[^>]*maxlength="120"', html)
    assert 'name="equipe"' not in _ler_do_front("publicador/cadastrar-colaborador.html")


def test_validacao_do_cadastro_tem_os_limites_do_back_end():
    codigo = _ler_do_front("utils/validacao.js")

    for limite in ("nome: 120", "email: 254", "senhaMinimo: 8", "senhaMaximo: 128", "equipe: 120"):
        assert limite in codigo
    assert "'As senhas não conferem.'" in codigo


def test_formulario_de_cadastro_evita_envio_duplo_e_so_limpa_as_senhas_no_erro():
    codigo = _ler_do_front("componentes/formulario-cadastro/formulario-cadastro.js")

    assert "if (enviando) return;" in codigo
    assert "'Cadastrando...'" in codigo
    assert "botao.disabled = true" in codigo
    assert "const CAMPOS_DE_SENHA = ['senha', 'confirmacao'];" in codigo
    assert "[data-erro-api]" in codigo
    assert ".perfil" not in codigo  # o componente não testa o perfil


def test_senha_nao_vai_para_o_armazenamento_nem_para_o_console():
    arquivos = [
        "componentes/formulario-cadastro/formulario-cadastro.js",
        "servicos/usuarios.js",
        "admin/cadastrar-lider.js",
        "publicador/cadastrar-colaborador.js",
        "utils/mostrar-senha.js",
    ]
    for caminho in arquivos:
        codigo = _ler_do_front(caminho)
        assert "localStorage" not in codigo, caminho
        assert "console." not in codigo, caminho
    # o único dado guardado é o texto do aviso para a home
    assert "sessionStorage.setItem(CHAVE_AVISO, texto)" in _ler_do_front("admin/cadastrar-lider.js")


def test_servico_de_usuarios_usa_as_rotas_do_contrato():
    codigo = _ler_do_front("servicos/usuarios.js")

    assert "from './api.js'" in codigo
    assert codigo.count("'/usuarios/lideres'") == 2  # GET e POST
    assert codigo.count("'/usuarios/colaboradores'") == 2
    for funcao in ("listarLideres()", "cadastrarLider({ nome, email, senha, equipe })",
                   "listarColaboradores()", "cadastrarColaborador({ nome, email, senha })"):
        assert f"export async function {funcao}" in codigo


@pytest.mark.parametrize(
    "caminho", ["admin/home.js", "admin/cadastrar-lider.js", "publicador/cadastrar-colaborador.js"]
)
def test_paginas_de_cadastro_seguem_a_protecao_das_homes(caminho):
    codigo = _ler_do_front(caminho)

    assert "obterUsuarioLogado()" in codigo
    assert "sessao=expirada" not in codigo
    assert "location.replace(LOGIN)" in codigo
    assert "logado.perfil !== PERFIL" in codigo


def test_home_do_admin_lista_os_lideres_e_leva_ao_cadastro():
    codigo = _ler_do_front("admin/home.js")

    assert "const PERFIL = 'admin';" in codigo
    assert "listarLideres()" in codigo
    assert "'Nenhum líder cadastrado ainda'" in codigo
    assert "cadastrarLider: 'cadastrar-lider.html'" in codigo
    for campo in ("lider.nome", "lider.email", "lider.equipe", "lider.total_colaboradores"):
        assert campo in codigo
    # o administrador não tem feedbacks, metas nem lembretes
    for outro in ("feedback", "metas", "lembretes", "dados-mock"):
        assert outro not in codigo.lower().split("regra:")[1], outro


@pytest.mark.parametrize("caminho", ["admin/home.js", "publicador/cadastrar-colaborador.js"])
def test_texto_da_api_passa_por_escapar_html(caminho):
    codigo = _ler_do_front(caminho)

    assert "from '../utils/escapar-html.js'" in codigo
    assert "${escaparHtml(" in codigo
    assert not re.search(r"\$\{(lider|c)\.(nome|email)\}", codigo)


def test_sucesso_mostra_o_aviso_da_conta_criada():
    lider = _ler_do_front("admin/cadastrar-lider.js")
    colaborador = _ler_do_front("publicador/cadastrar-colaborador.js")

    assert "Conta de ${criado.nome ?? dados.nome} criada." in lider
    assert "location.replace(HOME)" in lider
    assert "Conta de ${criado.nome ?? dados.nome} criada." in colaborador
    assert "carregarEquipe();" in colaborador  # atualiza "Minha equipe"
    assert "controle.limpar()" in colaborador


def test_publicador_tem_o_item_equipe_e_o_atalho_para_cadastrar():
    for caminho in ("publicador/home.js", "publicador/enviar-feedback.js"):
        codigo = _ler_do_front(caminho)
        assert "equipe: 'cadastrar-colaborador.html'" in codigo, caminho
        assert "rotulo: 'Equipe'" in codigo, caminho
    envio = _ler_do_front("publicador/enviar-feedback.js")
    assert "acao: { texto: 'Cadastrar colaborador', href: ROTAS.equipe }" in envio


@pytest.mark.parametrize("pasta,proibidas", [("publicador", ("admin/", "receptor/")), ("admin", ("publicador/", "receptor/"))])
def test_perfis_nao_importam_uns_dos_outros(pasta, proibidas):
    for arquivo in (PASTA_FRONTEND / pasta).glob("*.js"):
        imports = "\n".join(
            linha for linha in arquivo.read_text(encoding="utf-8").splitlines() if linha.startswith("import")
        )
        for proibida in proibidas:
            assert proibida not in imports, f"{arquivo.name} importa de {proibida}"


def test_cadastro_de_colaborador_sem_sessao_redireciona_para_o_login(client):
    resposta = client.get("/publicador/cadastrar-colaborador.html")

    assert resposta.status_code == 302
    assert resposta.headers["Location"] == "/"


def test_formulario_de_cadastro_esta_no_css_e_no_readme_dos_componentes():
    assert '@import url("./formulario-cadastro/formulario-cadastro.css");' in _ler_do_front("componentes/componentes.css")
    assert "`formulario-cadastro`" in _ler_do_front("componentes/README.md")
