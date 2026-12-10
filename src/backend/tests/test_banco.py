"""Testes da migração e do seed (issue #13)."""

import logging
import secrets
from pathlib import Path

import pytest
from alembic.autogenerate import compare_metadata
from alembic.migration import MigrationContext
from flask_migrate import downgrade, upgrade
from sqlalchemy import inspect, select, text

import seeds
from app import create_app
from extensions import db
from models import Equipe, Papel, Usuario

PASTA_BACKEND = Path(__file__).resolve().parent.parent
TABELAS = {"usuario", "equipe", "feedback", "ponto_melhoria", "meta_desenvolvimento", "lembrete"}


# ---------- Migração ----------

def test_migracao_cria_o_banco_do_zero_igual_aos_modelos(tmp_path):
    arquivo = tmp_path / "feedberry.db"
    app = create_app({"TESTING": True, "SQLALCHEMY_DATABASE_URI": f"sqlite:///{arquivo}"})

    with app.app_context():
        upgrade()
        assert TABELAS <= set(inspect(db.engine).get_table_names())

        # Nenhuma diferença entre o que a migração criou e os modelos:
        # se alguém mudar um modelo e esquecer a migração, este teste falha.
        with db.engine.connect() as conexao:
            diferencas = compare_metadata(MigrationContext.configure(conexao), db.metadata)
        assert diferencas == []

        downgrade(revision="base")
        assert not TABELAS & set(inspect(db.engine).get_table_names())
        db.engine.dispose()


REVISAO_INICIAL = "5a8af6886dba"


def _dados_da_revisao_inicial(conexao):
    """Equipe, líder, colaborador, feedback e ponto, gravados com o esquema antigo."""
    data = "'2026-01-01 00:00:00'"
    conexao.execute(text(
        "INSERT INTO usuario (id, nome, email, senha_hash, papel, ativo, tentativas_login_falhas, criado_em)"
        f" VALUES (1, 'Líder', 'lider@exemplo.com', 'h', 'LIDER', 1, 0, {data}),"
        f" (2, 'Colaborador', 'colaborador@exemplo.com', 'h', 'COLABORADOR', 1, 0, {data})"
    ))
    conexao.execute(text(f"INSERT INTO equipe (id, nome, lider_id, criado_em) VALUES (1, 'Equipe', 1, {data})"))
    conexao.execute(text("UPDATE usuario SET equipe_id = 1"))
    conexao.execute(text(
        "INSERT INTO feedback (id, tipo, autor_id, destinatario_id, conteudo, anonimo, criado_em)"
        f" VALUES (1, 'LIDER_PARA_COLABORADOR', 1, 2, 'Bom trabalho.', 0, {data})"
    ))
    conexao.execute(text(
        "INSERT INTO ponto_melhoria (feedback_id, descricao, status, atualizado_em)"
        f" VALUES (1, 'Organizar a agenda', 'ABERTO', {data})"
    ))
    conexao.commit()


def _retrato(conexao):
    return {
        "usuario": conexao.execute(text("SELECT id, email, papel, equipe_id FROM usuario ORDER BY id")).all(),
        "equipe": conexao.execute(text("SELECT id, nome, lider_id FROM equipe")).all(),
        "feedback": conexao.execute(text("SELECT id, autor_id, destinatario_id FROM feedback")).all(),
        "pontos": conexao.execute(text("SELECT count(*) FROM ponto_melhoria")).scalar(),
    }


def test_migracao_do_admin_preserva_os_dados_na_ida_e_na_volta(tmp_path):
    # Issue #76: no SQLite, a migração recria a tabela usuario. Com equipes e
    # feedbacks apontando para ela, isso não pode apagar nem quebrar nada.
    arquivo = tmp_path / "feedberry.db"
    app = create_app({"TESTING": True, "SQLALCHEMY_DATABASE_URI": f"sqlite:///{arquivo}"})

    with app.app_context():
        upgrade(revision=REVISAO_INICIAL)
        with db.engine.connect() as conexao:
            _dados_da_revisao_inicial(conexao)
            antes = _retrato(conexao)

        upgrade()
        with db.engine.connect() as conexao:
            assert _retrato(conexao) == antes
            assert conexao.execute(text("SELECT criado_por_id FROM usuario")).scalars().all() == [None, None]
            assert conexao.execute(text("PRAGMA foreign_key_check")).all() == []

        downgrade(revision=REVISAO_INICIAL)
        with db.engine.connect() as conexao:
            assert _retrato(conexao) == antes
            assert "criado_por_id" not in {c["name"] for c in inspect(conexao).get_columns("usuario")}
        db.engine.dispose()


def test_downgrade_com_administrador_no_banco_e_recusado(tmp_path, capfd):
    arquivo = tmp_path / "feedberry.db"
    app = create_app({"TESTING": True, "SQLALCHEMY_DATABASE_URI": f"sqlite:///{arquivo}"})

    with app.app_context():
        upgrade()
        db.session.add(Usuario(nome="Administrador", email="admin@exemplo.com", senha_hash="h", papel=Papel.ADMIN))
        db.session.commit()
        db.session.remove()

        # O Flask-Migrate mostra o erro e encerra o comando com código 1.
        with pytest.raises(SystemExit):
            downgrade(revision=REVISAO_INICIAL)
        assert "Existe um administrador no banco" in capfd.readouterr().err
        assert db.session.scalar(select(Usuario).where(Usuario.papel == Papel.ADMIN)) is not None
        db.session.remove()
        db.engine.dispose()


def test_migracoes_e_seed_nao_guardam_senha_nem_hash():
    arquivos = list((PASTA_BACKEND / "migrations").rglob("*.py")) + [
        PASTA_BACKEND / "seeds.py",
        PASTA_BACKEND / "comandos.py",
    ]

    for arquivo in arquivos:
        conteudo = arquivo.read_text(encoding="utf-8")
        assert "scrypt:" not in conteudo, arquivo
        assert "bulk_insert" not in conteudo, arquivo


# ---------- Seed ----------

@pytest.fixture
def senhas_do_seed(monkeypatch):
    senhas = {
        "SEED_SENHA_LIDER": secrets.token_urlsafe(12),
        "SEED_SENHA_COLABORADOR": secrets.token_urlsafe(12),
        "SEED_SENHA_VALIDACAO": secrets.token_urlsafe(12),
    }
    for variavel, senha in senhas.items():
        monkeypatch.setenv(variavel, senha)
    return senhas


def test_seed_cria_equipe_lider_e_colaborador(sessao, senhas_do_seed):
    criados = seeds.popular_banco(sessao)

    assert criados == ["lider@exemplo.com", "colaborador@exemplo.com", "validacao@exemplo.com"]
    equipe = sessao.scalar(select(Equipe))
    assert equipe.lider.email == "lider@exemplo.com"
    assert equipe.lider.papel is Papel.LIDER
    assert {u.email for u in equipe.membros} == {"lider@exemplo.com", "colaborador@exemplo.com"}


def test_seed_guarda_so_o_hash_e_nao_loga_a_senha(sessao, senhas_do_seed, caplog):
    with caplog.at_level(logging.DEBUG):
        seeds.popular_banco(sessao)

    for usuario in sessao.scalars(select(Usuario)):
        assert usuario.senha_hash.startswith("scrypt:")
        for senha in senhas_do_seed.values():
            assert senha not in usuario.senha_hash
    for senha in senhas_do_seed.values():
        assert senha not in caplog.text


def test_seed_pode_rodar_de_novo_sem_duplicar(sessao, senhas_do_seed):
    seeds.popular_banco(sessao)

    assert seeds.popular_banco(sessao) == []
    assert len(sessao.scalars(select(Usuario)).all()) == 3
    assert len(sessao.scalars(select(Equipe)).all()) == 1


def test_seed_sem_senha_no_ambiente_nao_grava_nada(sessao, monkeypatch):
    monkeypatch.setenv("SEED_SENHA_LIDER", secrets.token_urlsafe(12))
    monkeypatch.delenv("SEED_SENHA_COLABORADOR", raising=False)

    with pytest.raises(seeds.SenhaDoSeedAusente, match="SEED_SENHA_COLABORADOR"):
        seeds.popular_banco(sessao)
    assert sessao.scalars(select(Usuario)).all() == []


def test_usuarios_do_seed_entram_com_o_perfil_traduzido(app, sessao, senhas_do_seed):
    seeds.popular_banco(sessao)
    client = app.test_client()

    lider = client.post(
        "/auth/login",
        json={"email": "lider@exemplo.com", "senha": senhas_do_seed["SEED_SENHA_LIDER"], "perfil": "publicador"},
    )
    colaborador = client.post(
        "/auth/login",
        json={
            "email": "colaborador@exemplo.com",
            "senha": senhas_do_seed["SEED_SENHA_COLABORADOR"],
            "perfil": "receptor",
        },
    )

    assert lider.status_code == 200
    assert lider.get_json()["usuario"]["perfil"] == "publicador"
    assert colaborador.status_code == 200
    assert colaborador.get_json()["usuario"]["perfil"] == "receptor"


def test_seed_cria_o_usuario_de_validacao_fora_da_equipe(app, sessao, senhas_do_seed):
    seeds.popular_banco(sessao)

    validacao = sessao.scalar(select(Usuario).where(Usuario.email == "validacao@exemplo.com"))
    assert validacao.nome == "Usuário de Validação"
    assert validacao.papel is Papel.LIDER
    assert validacao.equipe is None
    assert sessao.scalar(select(Equipe)).lider.email == "lider@exemplo.com"

    resposta = app.test_client().post(
        "/auth/login",
        json={
            "email": "validacao@exemplo.com",
            "senha": senhas_do_seed["SEED_SENHA_VALIDACAO"],
            "perfil": "publicador",
        },
    )
    assert resposta.status_code == 200
    assert resposta.get_json()["usuario"]["nome"] == "Usuário de Validação"


def test_seed_nao_cria_administrador(sessao, senhas_do_seed, monkeypatch):
    # ADR-012: o administrador só nasce pelo flask criar-admin.
    monkeypatch.setenv("ADMIN_NOME", "Administrador")
    monkeypatch.setenv("ADMIN_EMAIL", "admin@exemplo.com")
    monkeypatch.setenv("ADMIN_SENHA", secrets.token_urlsafe(16))

    seeds.popular_banco(sessao)

    assert sessao.scalar(select(Usuario).where(Usuario.papel == Papel.ADMIN)) is None
    assert all(usuario.criado_por_id is None for usuario in sessao.scalars(select(Usuario)))
