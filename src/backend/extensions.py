"""Extensões do Flask compartilhadas pela aplicação.

Ficam em um módulo próprio para que os modelos importem o `db` sem importar
o app.py (o que criaria import circular).

O gerenciador do banco é um Singleton (ADR-010): `ConexaoBanco.obter()` é o
único ponto de acesso, e `db` e `migrate` abaixo são só apelidos para os
atributos dessa instância única.
"""

import threading

from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import MetaData, event
from sqlalchemy.engine import Engine

# Dá nomes previsíveis às constraints (pk_, fk_, uq_, ck_, ix_). Sem isso,
# cada banco inventa um nome, e as migrações não conseguem apagar ou alterar
# uma constraint depois (o SQLite, em especial, depende desses nomes).
CONVENCAO_DE_NOMES = {
    "ix": "ix_%(table_name)s_%(column_0_N_name)s",
    "uq": "uq_%(table_name)s_%(column_0_N_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}



class ConexaoBanco:
    """Gerenciador do banco, com uma única instância na aplicação inteira.

    Só o gerenciador é único. A sessão continua sendo uma por requisição ou
    thread (scoped_session do Flask-SQLAlchemy), a conexão vem do pool do
    engine, e o engine é criado por app no `iniciar`. Assim, cada app dos
    testes continua com o próprio banco (ADR-010).
    """

    _instancia = None
    _trava = threading.Lock()

    def __new__(cls):
        # Confere duas vezes: a primeira evita pegar a trava em toda chamada,
        # e a segunda impede que duas threads criem duas instâncias.
        if cls._instancia is None:
            with cls._trava:
                if cls._instancia is None:
                    instancia = super().__new__(cls)
                    instancia.db = SQLAlchemy(metadata=MetaData(naming_convention=CONVENCAO_DE_NOMES))
                    instancia.migrate = Migrate()
                    cls._instancia = instancia
        return cls._instancia

    @classmethod
    def obter(cls) -> "ConexaoBanco":
        """Ponto de acesso único: devolve sempre a mesma instância."""
        return cls()

    @property
    def sessao(self):
        """Sessão da requisição ou thread atual (não é única)."""
        return self.db.session

    def iniciar(self, app) -> None:
        """Liga o banco e as migrações a um app. Pode ser chamado para vários apps."""
        # Import aqui dentro: config.py não depende deste módulo, mas assim
        # quem só importa os modelos não precisa carregar a configuração.
        from config import PASTA_BACKEND

        self.db.init_app(app)
        # render_as_batch: o SQLite não altera colunas nem constraints com ALTER
        # TABLE; no modo batch o Alembic recria a tabela quando precisa.
        self.migrate.init_app(
            app, self.db, directory=str(PASTA_BACKEND / "migrations"), render_as_batch=True
        )


# Apelidos para a instância única, para os modelos continuarem usando db.Model
# sem mudança. Não crie outra instância do SQLAlchemy: use estes ou ConexaoBanco.obter().
db = ConexaoBanco.obter().db
migrate = ConexaoBanco.obter().migrate


@event.listens_for(Engine, "connect")
def _ligar_chaves_estrangeiras_no_sqlite(conexao_dbapi, _registro):
    """O SQLite só confere chaves estrangeiras se isso for ligado a cada conexão.

    Sem este PRAGMA, o SQLite aceitaria um feedback para um usuário que não
    existe e ignoraria o ON DELETE RESTRICT. Em outros bancos não faz nada.
    """
    if type(conexao_dbapi).__module__.startswith("sqlite3"):
        cursor = conexao_dbapi.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()
