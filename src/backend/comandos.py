"""Comandos de linha de comando do FeedBerry (flask <comando>).

flask criar-admin (issue #76, ADR-012): cria o administrador fixo, uma vez
só, na instalação do sistema. Rodar a partir de src/backend, depois do
`flask db upgrade`:

    # PowerShell
    $env:ADMIN_NOME = "Administrador"
    $env:ADMIN_EMAIL = "admin@empresa.com"
    $env:ADMIN_SENHA = "<senha com 12 caracteres ou mais>"
    flask criar-admin

A senha vem só da variável de ambiente e é gravada como hash scrypt. Ela
nunca fica no código e nunca é impressa. Rodar de novo não muda nada: o
administrador é inalterável depois de criado.
"""

import os
import re

import click
from sqlalchemy import select

from extensions import ConexaoBanco
from models import Papel, Usuario
from services.security import gerar_hash_senha

MIN_CARACTERES_SENHA_ADMIN = 12
_FORMATO_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

MENSAGEM_ADMIN_CRIADO = "Administrador criado."
MENSAGEM_ADMIN_JA_EXISTE = "O administrador já existe."


class ErroNaCriacaoDoAdmin(Exception):
    """Faltou uma variável ou algum dado é inválido. Nada foi gravado."""


def criar_administrador(sessao=None, ambiente=None) -> bool:
    """Cria o administrador a partir das variáveis ADMIN_*.

    Devolve True se criou e False se ele já existia (nesse caso não muda
    nada, mesmo que as variáveis sejam outras). Levanta ErroNaCriacaoDoAdmin
    sem gravar nada quando falta dado ou algum dado é inválido.
    """
    sessao = sessao if sessao is not None else ConexaoBanco.obter().sessao
    ambiente = ambiente if ambiente is not None else os.environ

    if sessao.scalar(select(Usuario.id).where(Usuario.papel == Papel.ADMIN)) is not None:
        return False

    nome = ambiente.get("ADMIN_NOME", "").strip()
    email = ambiente.get("ADMIN_EMAIL", "").strip().lower()
    senha = ambiente.get("ADMIN_SENHA", "")

    faltando = [
        variavel
        for variavel, valor in (("ADMIN_NOME", nome), ("ADMIN_EMAIL", email), ("ADMIN_SENHA", senha.strip()))
        if not valor
    ]
    if faltando:
        raise ErroNaCriacaoDoAdmin("Defina a(s) variável(is) de ambiente: " + ", ".join(faltando) + ".")
    if len(nome) > 120:
        raise ErroNaCriacaoDoAdmin("ADMIN_NOME pode ter no máximo 120 caracteres.")
    if len(email) > 254 or not _FORMATO_EMAIL.match(email):
        raise ErroNaCriacaoDoAdmin("ADMIN_EMAIL não é um e-mail válido.")
    if len(senha) < MIN_CARACTERES_SENHA_ADMIN:
        raise ErroNaCriacaoDoAdmin(
            f"ADMIN_SENHA precisa ter pelo menos {MIN_CARACTERES_SENHA_ADMIN} caracteres."
        )
    if sessao.scalar(select(Usuario.id).where(Usuario.email == email)) is not None:
        raise ErroNaCriacaoDoAdmin("Já existe uma conta com o e-mail de ADMIN_EMAIL.")

    try:
        sessao.add(
            Usuario(nome=nome, email=email, senha_hash=gerar_hash_senha(senha), papel=Papel.ADMIN)
        )
        sessao.commit()
    except Exception:
        sessao.rollback()
        raise
    return True


@click.command("criar-admin")
def criar_admin():
    """Cria o administrador fixo a partir de ADMIN_NOME, ADMIN_EMAIL e ADMIN_SENHA."""
    try:
        criado = criar_administrador()
    except ErroNaCriacaoDoAdmin as erro:
        raise click.ClickException(str(erro)) from None
    click.echo(MENSAGEM_ADMIN_CRIADO if criado else MENSAGEM_ADMIN_JA_EXISTE)
