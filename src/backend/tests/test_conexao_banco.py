"""Testes do Singleton na conexão com o banco (issue #62, ADR-010)."""

import re
import threading
from pathlib import Path

from sqlalchemy import select, text

import extensions
from app import create_app
from extensions import ConexaoBanco
from models import Papel, Usuario

PASTA_BACKEND = Path(__file__).resolve().parent.parent


def _em_threads(funcao, quantidade=8):
    """Roda `funcao` em várias threads que começam juntas e devolve os resultados."""
    largada = threading.Barrier(quantidade)
    resultados = [None] * quantidade

    def executar(indice):
        largada.wait()
        resultados[indice] = funcao()

    threads = [threading.Thread(target=executar, args=(i,)) for i in range(quantidade)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    return resultados


# ---------- Instância única ----------

def test_obter_devolve_sempre_a_mesma_instancia():
    assert ConexaoBanco.obter() is ConexaoBanco.obter()
    assert ConexaoBanco() is ConexaoBanco.obter()


def test_varias_threads_recebem_a_mesma_instancia(monkeypatch):
    # Começa sem instância, para que as threads disputem a criação de verdade.
    # O monkeypatch devolve a instância original no fim do teste.
    monkeypatch.setattr(ConexaoBanco, "_instancia", None)

    instancias = _em_threads(ConexaoBanco.obter)

    assert all(instancia is instancias[0] for instancia in instancias)


def test_alias_db_e_migrate_apontam_para_o_singleton():
    assert extensions.db is ConexaoBanco.obter().db
    assert extensions.migrate is ConexaoBanco.obter().migrate


def test_codigo_cria_um_unico_sqlalchemy():
    criacoes = []
    for arquivo in PASTA_BACKEND.rglob("*.py"):
        if "tests" in arquivo.relative_to(PASTA_BACKEND).parts:
            continue
        for numero, linha in enumerate(arquivo.read_text(encoding="utf-8").splitlines(), 1):
            if re.search(r"\bSQLAlchemy\(", linha):
                criacoes.append(f"{arquivo.name}:{numero}")

    assert criacoes and all(c.startswith("extensions.py:") for c in criacoes)
    assert len(criacoes) == 1


# ---------- O que não é único ----------

def test_dois_apps_com_bancos_diferentes_nao_dividem_dados(tmp_path):
    banco = ConexaoBanco.obter()
    app_a = create_app({"TESTING": True, "SQLALCHEMY_DATABASE_URI": f"sqlite:///{tmp_path / 'a.db'}"})
    app_b = create_app({"TESTING": True, "SQLALCHEMY_DATABASE_URI": f"sqlite:///{tmp_path / 'b.db'}"})

    with app_a.app_context():
        banco.db.create_all()
        banco.sessao.add(Usuario(nome="Só no A", email="a@exemplo.com", papel=Papel.LIDER, senha_hash="x"))
        banco.sessao.commit()
        engine_a = banco.db.engine

    with app_b.app_context():
        banco.db.create_all()
        assert banco.db.engine is not engine_a
        assert banco.sessao.scalar(select(Usuario)) is None

    for app in (app_a, app_b):
        with app.app_context():
            banco.sessao.remove()
            banco.db.drop_all()
            banco.db.engine.dispose()


def test_threads_com_app_context_proprio_recebem_sessoes_diferentes(app):
    banco = ConexaoBanco.obter()

    def sessao_da_thread():
        with app.app_context():
            sessao = banco.sessao()  # a sessão de verdade, atrás do scoped_session
            # Mesma thread e mesmo contexto: a mesma sessão.
            assert banco.sessao() is sessao
            banco.sessao.remove()
            return sessao

    sessoes = _em_threads(sessao_da_thread, quantidade=4)

    assert len({id(sessao) for sessao in sessoes}) == len(sessoes)
    assert all(sessao is not banco.sessao() for sessao in sessoes)


def test_repositorio_usa_a_sessao_do_singleton_por_padrao(app):
    from repositories.usuario_repository import UsuarioRepository

    assert UsuarioRepository().sessao is ConexaoBanco.obter().sessao


def test_chaves_estrangeiras_continuam_ligadas_no_sqlite(app):
    assert ConexaoBanco.obter().sessao.execute(text("PRAGMA foreign_keys")).scalar() == 1
