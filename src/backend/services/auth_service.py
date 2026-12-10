"""Regras do login: valida os dados, confere as credenciais e diz quem está na sessão."""

import re

from .security import simular_verificacao, verificar_senha

# "admin" é o administrador fixo (ADR-012, issue #77).
PERFIS_VALIDOS = ("publicador", "receptor", "admin")
MENSAGEM_CREDENCIAIS_INVALIDAS = "E-mail ou senha inválidos."
MENSAGEM_SESSAO_EXPIRADA = "Sessão expirada. Entre novamente."

_FORMATO_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class ErroDeValidacao(Exception):
    """Os dados enviados estão incompletos ou em formato errado."""


class CredenciaisInvalidas(Exception):
    """E-mail, senha ou perfil não conferem. A causa exata não é revelada."""


class AuthService:
    def __init__(self, repositorio):
        self.repositorio = repositorio

    def autenticar(self, email, senha, perfil) -> dict:
        email = email.strip().lower() if isinstance(email, str) else ""
        senha = senha if isinstance(senha, str) else ""

        if not email or not senha.strip():
            raise ErroDeValidacao("Preencha e-mail e senha.")
        if not _FORMATO_EMAIL.match(email):
            raise ErroDeValidacao("E-mail inválido.")
        if perfil not in PERFIS_VALIDOS:
            raise ErroDeValidacao("Perfil inválido. Use 'publicador', 'receptor' ou 'admin'.")

        usuario = self.repositorio.buscar_por_email(email)
        if usuario is None:
            simular_verificacao(senha)
            raise CredenciaisInvalidas()

        senha_correta = verificar_senha(usuario["senha_hash"], senha)
        if not senha_correta or usuario["perfil"] != perfil:
            raise CredenciaisInvalidas()

        return {
            "id": usuario["id"],
            "nome": usuario["nome"],
            "email": usuario["email"],
            "perfil": usuario["perfil"],
        }

    def usuario_da_sessao(self, usuario_id, perfil):
        """Devolve o usuário (id, nome, e-mail e perfil) dono da sessão, ou None.

        None quando a conta não existe mais, foi desativada ou mudou de
        perfil depois do login: nos três casos a sessão deixa de valer.
        """
        if usuario_id is None:
            return None
        usuario = self.repositorio.buscar_por_id(usuario_id)
        if usuario is None or usuario["perfil"] != perfil:
            return None
        return usuario


def dados_publicos(usuario: dict) -> dict:
    """O que a API devolve sobre o usuário: nome, e-mail e perfil (sem o id)."""
    return {"nome": usuario["nome"], "email": usuario["email"], "perfil": usuario["perfil"]}
