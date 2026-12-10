"""adiciona papel admin e criado_por

Issue #76 (ADR-012). Administrador fixo e cadastro de contas:
- papel ADMIN no CHECK da coluna usuario.papel;
- índice único parcial ux_usuario_admin_unico (no máximo um ADMIN);
- CHECK ck_usuario_admin_sem_equipe (o ADMIN não pertence a equipe);
- coluna usuario.criado_por_id (quem cadastrou a conta), FK para usuario.

O Alembic não detecta sozinho a troca do CHECK do enum: essa parte foi
escrita à mão. No SQLite, o batch recria a tabela usuario com os dados.
Dicionário de dados: docs/Arquitetura/banco-de-dados/README.md

Revision ID: 154692c44fdc
Revises: 5a8af6886dba
Create Date: 2026-12-10 10:25:52.727202

"""
from contextlib import contextmanager

from alembic import context, op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '154692c44fdc'
down_revision = '5a8af6886dba'
branch_labels = None
depends_on = None

SO_O_ADMIN = sa.text("papel = 'ADMIN'")


@contextmanager
def _recriando_usuario_no_sqlite():
    """Desliga a checagem de FKs enquanto o batch recria a tabela usuario.

    No SQLite, o batch copia a tabela, apaga a original e renomeia a cópia.
    Com o PRAGMA foreign_keys ligado (extensions.py), apagar a usuario com
    equipes e feedbacks apontando para ela falha. Os dados não mudam, então
    as FKs voltam a valer no fim, e o foreign_key_check confere que nada
    ficou órfão. Em outros bancos não faz nada.
    """
    if context.is_offline_mode() or op.get_bind().dialect.name != "sqlite":
        yield
        return
    op.execute("PRAGMA foreign_keys=OFF")
    try:
        yield
        orfaos = op.get_bind().execute(sa.text("PRAGMA foreign_key_check")).fetchall()
        if orfaos:
            raise RuntimeError(f"Chaves estrangeiras quebradas depois da migração: {orfaos}")
    finally:
        op.execute("PRAGMA foreign_keys=ON")


def upgrade():
    with _recriando_usuario_no_sqlite(), op.batch_alter_table('usuario', schema=None) as batch_op:
        # Troca o CHECK do enum para aceitar ADMIN.
        batch_op.drop_constraint(op.f('ck_usuario_papel'), type_='check')
        batch_op.create_check_constraint(
            op.f('ck_usuario_papel'), "papel IN ('COLABORADOR', 'LIDER', 'ADMIN')"
        )
        batch_op.create_check_constraint(
            op.f('ck_usuario_admin_sem_equipe'), "papel <> 'ADMIN' OR equipe_id IS NULL"
        )
        batch_op.add_column(sa.Column('criado_por_id', sa.Integer(), nullable=True))
        batch_op.create_foreign_key(
            batch_op.f('fk_usuario_criado_por_id_usuario'),
            'usuario', ['criado_por_id'], ['id'], ondelete='RESTRICT',
        )
        batch_op.create_index(
            'ux_usuario_admin_unico', ['papel'], unique=True,
            sqlite_where=SO_O_ADMIN, postgresql_where=SO_O_ADMIN,
        )


def downgrade():
    # Voltar apagaria o administrador e o registro de quem cadastrou cada
    # conta. Em vez de perder isso em silêncio, o downgrade para com erro.
    # No modo offline (--sql) não há banco para consultar.
    if not context.is_offline_mode() and op.get_bind().execute(
        sa.text("SELECT count(*) FROM usuario WHERE papel = 'ADMIN'")
    ).scalar():
        raise RuntimeError(
            "Existe um administrador no banco: o downgrade desta migração "
            "apagaria a conta dele. Faça um backup e trate isso à mão antes."
        )

    with _recriando_usuario_no_sqlite(), op.batch_alter_table('usuario', schema=None) as batch_op:
        batch_op.drop_index(
            'ux_usuario_admin_unico',
            sqlite_where=SO_O_ADMIN, postgresql_where=SO_O_ADMIN,
        )
        batch_op.drop_constraint(
            batch_op.f('fk_usuario_criado_por_id_usuario'), type_='foreignkey'
        )
        batch_op.drop_column('criado_por_id')
        batch_op.drop_constraint(op.f('ck_usuario_admin_sem_equipe'), type_='check')
        batch_op.drop_constraint(op.f('ck_usuario_papel'), type_='check')
        batch_op.create_check_constraint(
            op.f('ck_usuario_papel'), "papel IN ('COLABORADOR', 'LIDER')"
        )
