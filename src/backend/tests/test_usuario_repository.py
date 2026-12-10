"""Testes do cadastro de contas no repositório e do comando flask criar-admin (issue #76, ADR-012).

Rodar a partir de src/backend:  python -m pytest

As senhas são geradas na hora com `secrets`: nenhuma senha fica no código.
"""

import logging
import secrets

import pytest
from sqlalchemy import select

from comandos import (
    MENSAGEM_ADMIN_CRIADO,
    MENSAGEM_ADMIN_JA_EXISTE,
    ErroNaCriacaoDoAdmin,
    criar_administrador,
)
from models import Equipe, Papel, Usuario
from repositories.usuario_repository import (
    EmailJaCadastrado,
    EquipeJaExiste,
    UsuarioRepository,
)
from services.security import gerar_hash_senha, verificar_senha


@pytest.fixture
def repositorio(sessao):
    return UsuarioRepository(sessao)


@pytest.fixture
def admin(criar_usuario):
    return criar_usuario("admin@exemplo.com", Papel.ADMIN, "Administrador")


def hash_qualquer():
    return gerar_hash_senha(secrets.token_urlsafe(12))


def contar(sessao, modelo):
    return len(sessao.scalars(select(modelo)).all())


# ---------- email_em_uso ----------

def test_email_em_uso_considera_conta_ativa(repositorio, criar_usuario):
    criar_usuario("pessoa@exemplo.com")

    assert repositorio.email_em_uso("pessoa@exemplo.com") is True
    assert repositorio.email_em_uso("  PESSOA@Exemplo.com ") is True
    assert repositorio.email_em_uso("outra@exemplo.com") is False


def test_email_em_uso_considera_conta_desativada(repositorio, sessao, criar_usuario):
    pessoa = criar_usuario("pessoa@exemplo.com")
    pessoa.desativar()
    sessao.commit()

    assert repositorio.email_em_uso("pessoa@exemplo.com") is True


# ---------- equipe_nome_em_uso ----------

def test_equipe_nome_em_uso_sem_diferenciar_maiusculas(repositorio, sessao):
    sessao.add(Equipe(nome="Ágil e Produto"))
    sessao.commit()

    assert repositorio.equipe_nome_em_uso("ágil e produto") is True
    assert repositorio.equipe_nome_em_uso("  ÁGIL E PRODUTO ") is True
    assert repositorio.equipe_nome_em_uso("Agil e Produto") is False
    assert repositorio.equipe_nome_em_uso("Outra") is False


# ---------- criar_lider_com_equipe ----------

def test_cria_lider_com_a_equipe_dele(repositorio, sessao, admin):
    dados = repositorio.criar_lider_com_equipe(
        "Líder Novo", " Lider.Novo@Exemplo.com ", hash_qualquer(), "Time de Produto", admin.id
    )

    lider = sessao.get(Usuario, dados["id"])
    assert lider.papel is Papel.LIDER
    assert lider.email == "lider.novo@exemplo.com"
    assert lider.criado_por_id == admin.id
    assert lider.equipe_liderada.nome == "Time de Produto"
    assert lider.equipe == lider.equipe_liderada
    assert dados["perfil"] == "publicador"
    assert dados["equipe"] == {"id": lider.equipe_liderada.id, "nome": "Time de Produto"}
    assert "senha_hash" not in dados


def test_lider_com_equipe_repetida_nao_fica_gravado_sozinho(repositorio, sessao, admin):
    repositorio.criar_lider_com_equipe("Primeiro", "primeiro@exemplo.com", hash_qualquer(), "Produto", admin.id)

    with pytest.raises(EquipeJaExiste):
        repositorio.criar_lider_com_equipe("Segundo", "segundo@exemplo.com", hash_qualquer(), "Produto", admin.id)

    assert sessao.scalar(select(Usuario).where(Usuario.email == "segundo@exemplo.com")) is None
    assert contar(sessao, Equipe) == 1


def test_lider_com_email_repetido_nao_cria_a_equipe(repositorio, sessao, admin, criar_usuario):
    criar_usuario("ocupado@exemplo.com")

    with pytest.raises(EmailJaCadastrado):
        repositorio.criar_lider_com_equipe("Líder", "ocupado@exemplo.com", hash_qualquer(), "Produto", admin.id)

    assert contar(sessao, Equipe) == 0


# ---------- criar_colaborador ----------

def test_cria_colaborador_na_equipe(repositorio, sessao, admin):
    lider = repositorio.criar_lider_com_equipe("Líder", "lider@exemplo.com", hash_qualquer(), "Produto", admin.id)

    dados = repositorio.criar_colaborador(
        "Colaboradora", "colab@exemplo.com", hash_qualquer(), lider["equipe"]["id"], lider["id"]
    )

    colaboradora = sessao.get(Usuario, dados["id"])
    assert colaboradora.papel is Papel.COLABORADOR
    assert colaboradora.equipe_id == lider["equipe"]["id"]
    assert colaboradora.criado_por_id == lider["id"]
    assert dados["perfil"] == "receptor"
    assert dados["criado_em"].tzinfo is not None


def test_colaborador_com_email_de_conta_desativada_e_recusado(repositorio, sessao, criar_usuario):
    antiga = criar_usuario("antiga@exemplo.com")
    antiga.desativar()
    sessao.commit()

    with pytest.raises(EmailJaCadastrado):
        repositorio.criar_colaborador("Nova", "antiga@exemplo.com", hash_qualquer(), None, None)
    assert contar(sessao, Usuario) == 1


def test_repositorio_guarda_so_o_hash(repositorio, sessao, admin):
    senha = secrets.token_urlsafe(12)
    dados = repositorio.criar_lider_com_equipe("Líder", "lider@exemplo.com", gerar_hash_senha(senha), "Produto", admin.id)

    lider = sessao.get(Usuario, dados["id"])
    assert senha not in lider.senha_hash
    assert verificar_senha(lider.senha_hash, senha)


# ---------- Listagens ----------

def test_listar_lideres_em_ordem_alfabetica_com_total_de_colaboradores_ativos(repositorio, sessao, admin):
    zeca = repositorio.criar_lider_com_equipe("Zeca", "zeca@exemplo.com", hash_qualquer(), "Equipe Z", admin.id)
    agata = repositorio.criar_lider_com_equipe("Ágata", "agata@exemplo.com", hash_qualquer(), "Equipe A", admin.id)
    for numero in range(2):
        repositorio.criar_colaborador(f"Pessoa {numero}", f"p{numero}@exemplo.com", hash_qualquer(), agata["equipe"]["id"], agata["id"])
    desativada = repositorio.criar_colaborador("Saiu", "saiu@exemplo.com", hash_qualquer(), agata["equipe"]["id"], agata["id"])
    sessao.get(Usuario, desativada["id"]).desativar()
    sessao.commit()

    lideres = repositorio.listar_lideres()

    assert [lider["nome"] for lider in lideres] == ["Ágata", "Zeca"]
    assert lideres[0] == {
        "id": agata["id"],
        "nome": "Ágata",
        "email": "agata@exemplo.com",
        "ativo": True,
        "equipe": {"id": agata["equipe"]["id"], "nome": "Equipe A"},
        "total_colaboradores": 2,
    }
    assert lideres[1]["total_colaboradores"] == 0
    assert lideres[1]["equipe"]["id"] == zeca["equipe"]["id"]


def test_listar_lideres_nao_inclui_admin_nem_colaborador(repositorio, admin, criar_usuario):
    criar_usuario("colab@exemplo.com")
    assert repositorio.listar_lideres() == []


def test_listar_colaboradores_da_equipe(repositorio, sessao, admin):
    lider = repositorio.criar_lider_com_equipe("Líder", "lider@exemplo.com", hash_qualquer(), "Produto", admin.id)
    outro = repositorio.criar_lider_com_equipe("Outro", "outro@exemplo.com", hash_qualquer(), "Vendas", admin.id)
    equipe_id = lider["equipe"]["id"]
    repositorio.criar_colaborador("Zeca", "zeca@exemplo.com", hash_qualquer(), equipe_id, lider["id"])
    saiu = repositorio.criar_colaborador("Ágata", "agata@exemplo.com", hash_qualquer(), equipe_id, lider["id"])
    repositorio.criar_colaborador("De Fora", "fora@exemplo.com", hash_qualquer(), outro["equipe"]["id"], outro["id"])
    sessao.get(Usuario, saiu["id"]).desativar()
    sessao.commit()

    colaboradores = repositorio.listar_colaboradores_da_equipe(equipe_id)

    assert [(c["nome"], c["ativo"]) for c in colaboradores] == [("Ágata", False), ("Zeca", True)]
    assert set(colaboradores[0]) == {"id", "nome", "email", "ativo", "criado_em"}


# ---------- Login do administrador (#77: só pelo perfil "admin") ----------

def test_admin_nao_entra_como_publicador_nem_como_receptor(app, criar_usuario):
    senha = secrets.token_urlsafe(16)
    criar_usuario("admin@exemplo.com", Papel.ADMIN, "Administrador", senha=senha)
    client = app.test_client()

    for perfil in ("publicador", "receptor"):
        resposta = client.post(
            "/auth/login", json={"email": "admin@exemplo.com", "senha": senha, "perfil": perfil}
        )
        assert resposta.status_code == 401


# ---------- flask criar-admin ----------

@pytest.fixture
def ambiente_admin():
    return {
        "ADMIN_NOME": "Administrador",
        "ADMIN_EMAIL": "Admin@Empresa.com",
        "ADMIN_SENHA": secrets.token_urlsafe(16),
    }


def test_criar_admin_cria_uma_vez(sessao, ambiente_admin):
    assert criar_administrador(sessao, ambiente_admin) is True

    admin = sessao.scalar(select(Usuario).where(Usuario.papel == Papel.ADMIN))
    assert admin.email == "admin@empresa.com"
    assert admin.equipe_id is None
    assert admin.criado_por_id is None
    assert verificar_senha(admin.senha_hash, ambiente_admin["ADMIN_SENHA"])


def test_criar_admin_de_novo_nao_muda_nada(sessao, ambiente_admin):
    criar_administrador(sessao, ambiente_admin)
    hash_antes = sessao.scalar(select(Usuario.senha_hash).where(Usuario.papel == Papel.ADMIN))

    outro_ambiente = {"ADMIN_NOME": "Outro", "ADMIN_EMAIL": "outro@empresa.com", "ADMIN_SENHA": secrets.token_urlsafe(16)}
    assert criar_administrador(sessao, outro_ambiente) is False

    admins = sessao.scalars(select(Usuario).where(Usuario.papel == Papel.ADMIN)).all()
    assert len(admins) == 1
    assert admins[0].nome == "Administrador"
    assert admins[0].senha_hash == hash_antes


@pytest.mark.parametrize("variavel", ["ADMIN_NOME", "ADMIN_EMAIL", "ADMIN_SENHA"])
def test_criar_admin_sem_variavel_falha_sem_criar(sessao, ambiente_admin, variavel):
    del ambiente_admin[variavel]

    with pytest.raises(ErroNaCriacaoDoAdmin, match=variavel):
        criar_administrador(sessao, ambiente_admin)
    assert contar(sessao, Usuario) == 0


def test_criar_admin_com_senha_curta_falha_sem_criar(sessao, ambiente_admin):
    ambiente_admin["ADMIN_SENHA"] = "a" * 11

    with pytest.raises(ErroNaCriacaoDoAdmin, match="12 caracteres"):
        criar_administrador(sessao, ambiente_admin)
    assert contar(sessao, Usuario) == 0


def test_criar_admin_com_email_invalido_ou_em_uso_falha(sessao, ambiente_admin, criar_usuario):
    ambiente_admin["ADMIN_EMAIL"] = "sem-arroba"
    with pytest.raises(ErroNaCriacaoDoAdmin, match="e-mail"):
        criar_administrador(sessao, ambiente_admin)

    criar_usuario("ocupado@empresa.com")
    ambiente_admin["ADMIN_EMAIL"] = "ocupado@empresa.com"
    with pytest.raises(ErroNaCriacaoDoAdmin, match="e-mail"):
        criar_administrador(sessao, ambiente_admin)
    assert sessao.scalar(select(Usuario).where(Usuario.papel == Papel.ADMIN)) is None


def test_comando_flask_criar_admin(app, ambiente_admin, monkeypatch, caplog):
    for variavel, valor in ambiente_admin.items():
        monkeypatch.setenv(variavel, valor)
    runner = app.test_cli_runner()

    with caplog.at_level(logging.DEBUG):
        primeira = runner.invoke(args=["criar-admin"])
        segunda = runner.invoke(args=["criar-admin"])

    assert primeira.exit_code == 0
    assert MENSAGEM_ADMIN_CRIADO in primeira.output
    assert segunda.exit_code == 0
    assert MENSAGEM_ADMIN_JA_EXISTE in segunda.output
    # A senha nunca aparece na saída nem nos logs.
    senha = ambiente_admin["ADMIN_SENHA"]
    assert senha not in primeira.output + segunda.output
    assert senha not in caplog.text


def test_comando_flask_criar_admin_com_erro_sai_com_codigo_1(app, monkeypatch):
    monkeypatch.delenv("ADMIN_NOME", raising=False)
    monkeypatch.delenv("ADMIN_EMAIL", raising=False)
    monkeypatch.setenv("ADMIN_SENHA", "curta")

    resultado = app.test_cli_runner().invoke(args=["criar-admin"])

    assert resultado.exit_code == 1
    assert "ADMIN_NOME" in resultado.output
    assert "curta" not in resultado.output
