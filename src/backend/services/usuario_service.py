"""Regras do cadastro de contas (RF02, UC02; issue #77, ADR-012).

Hierarquia: o administrador fixo cadastra os líderes (cada um com a sua
equipe) e cada líder cadastra os colaboradores da própria equipe. Não há
cadastro livre.

- O papel da conta nova vem da ação (cadastrar_lider ou
  cadastrar_colaborador), nunca dos dados enviados: papel, perfil,
  equipe_id, ativo e criado_por_id do corpo são ignorados. Nenhuma ação
  cria administrador.
- A senha é gravada só como hash (RNF02, ADR-004) e nunca aparece em
  resposta, log ou mensagem de erro.

Não acessa o banco: recebe um repositório (repositories/usuario_repository.py).
"""

import re
from datetime import timezone

from repositories.usuario_repository import EmailJaCadastrado, EquipeJaExiste

from .security import gerar_hash_senha

PERFIL_ADMIN = "admin"
PERFIL_PUBLICADOR = "publicador"

MAX_CARACTERES_NOME = 120
MAX_CARACTERES_EMAIL = 254
MIN_CARACTERES_SENHA = 8
MAX_CARACTERES_SENHA = 128
MAX_CARACTERES_EQUIPE = 120

MENSAGEM_SO_ADMIN = "Só o administrador pode cadastrar líderes."
MENSAGEM_SO_LIDER = "Só o líder pode cadastrar colaboradores."
MENSAGEM_NAO_E_JSON = "Envie os dados do usuário em JSON."
MENSAGEM_NOME_INVALIDO = f"Informe o nome (até {MAX_CARACTERES_NOME} caracteres)."
MENSAGEM_EMAIL_INVALIDO = "E-mail inválido."
MENSAGEM_SENHA_INVALIDA = (
    f"A senha deve ter de {MIN_CARACTERES_SENHA} a {MAX_CARACTERES_SENHA} caracteres."
)
MENSAGEM_EQUIPE_INVALIDA = f"Informe o nome da equipe (até {MAX_CARACTERES_EQUIPE} caracteres)."
MENSAGEM_EMAIL_EM_USO = "Já existe uma conta com este e-mail."
MENSAGEM_EQUIPE_EM_USO = "Já existe uma equipe com este nome."
MENSAGEM_LIDER_SEM_EQUIPE = "Você ainda não tem uma equipe. Fale com o administrador."

# O mesmo formato do login (services/auth_service.py).
_FORMATO_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class ErroDeValidacao(Exception):
    """Os dados da conta estão incompletos ou fora das regras (400)."""


class AcessoNegado(Exception):
    """A conta logada não tem o perfil que a ação exige (403)."""


class Conflito(Exception):
    """E-mail ou equipe já usados, ou líder sem equipe (409)."""


class UsuarioService:
    def __init__(self, repositorio):
        self.repositorio = repositorio

    # ---------- Administrador: líderes ----------

    def listar_lideres(self, usuario: dict) -> list[dict]:
        """Todos os líderes, com a equipe e o total de colaboradores ativos."""
        _exigir_perfil(usuario, PERFIL_ADMIN, MENSAGEM_SO_ADMIN)
        return self.repositorio.listar_lideres()

    def cadastrar_lider(self, usuario: dict, dados) -> dict:
        """O administrador cadastra um líder, que nasce com a sua equipe."""
        _exigir_perfil(usuario, PERFIL_ADMIN, MENSAGEM_SO_ADMIN)
        dados = _exigir_objeto(dados)
        nome, email, senha = _validar_conta(dados)
        nome_equipe = _validar_texto(
            dados.get("equipe"), MAX_CARACTERES_EQUIPE, MENSAGEM_EQUIPE_INVALIDA
        )

        self._exigir_email_livre(email)
        if self.repositorio.equipe_nome_em_uso(nome_equipe):
            raise Conflito(MENSAGEM_EQUIPE_EM_USO)

        criado = self._gravar(
            self.repositorio.criar_lider_com_equipe,
            nome=nome,
            email=email,
            senha_hash=gerar_hash_senha(senha),
            nome_equipe=nome_equipe,
            criado_por_id=usuario["id"],
        )
        return usuario_para_resposta(criado)

    # ---------- Líder: colaboradores ----------

    def listar_colaboradores(self, usuario: dict) -> dict:
        """A equipe do líder logado e os colaboradores dela (ativos e desativados)."""
        _exigir_perfil(usuario, PERFIL_PUBLICADOR, MENSAGEM_SO_LIDER)
        equipe = self._equipe_do_lider(usuario)
        colaboradores = self.repositorio.listar_colaboradores_da_equipe(equipe["id"])
        return {
            "equipe": equipe,
            "colaboradores": [
                {**colaborador, "criado_em": _data_iso(colaborador["criado_em"])}
                for colaborador in colaboradores
            ],
        }

    def cadastrar_colaborador(self, usuario: dict, dados) -> dict:
        """O líder cadastra um colaborador, sempre na equipe que ele lidera."""
        _exigir_perfil(usuario, PERFIL_PUBLICADOR, MENSAGEM_SO_LIDER)
        dados = _exigir_objeto(dados)
        # A equipe vem do líder logado, nunca do corpo (equipe_id é ignorado).
        equipe = self._equipe_do_lider(usuario)
        nome, email, senha = _validar_conta(dados)

        self._exigir_email_livre(email)

        criado = self._gravar(
            self.repositorio.criar_colaborador,
            nome=nome,
            email=email,
            senha_hash=gerar_hash_senha(senha),
            equipe_id=equipe["id"],
            criado_por_id=usuario["id"],
        )
        return usuario_para_resposta(criado)

    # ---------- Apoio ----------

    def _equipe_do_lider(self, usuario: dict) -> dict:
        equipe = self.repositorio.buscar_equipe_liderada(usuario["id"])
        if equipe is None:
            raise Conflito(MENSAGEM_LIDER_SEM_EQUIPE)
        return equipe

    def _exigir_email_livre(self, email: str) -> None:
        # Inclui contas desativadas: o e-mail delas não é reaproveitado.
        if self.repositorio.email_em_uso(email):
            raise Conflito(MENSAGEM_EMAIL_EM_USO)

    @staticmethod
    def _gravar(criar, **campos) -> dict:
        """Grava pelo repositório. Se outra requisição gravou o mesmo e-mail ou
        a mesma equipe entre a conferência e o commit, o banco recusa e a
        resposta continua sendo 409."""
        try:
            return criar(**campos)
        except EmailJaCadastrado as erro:
            raise Conflito(MENSAGEM_EMAIL_EM_USO) from erro
        except EquipeJaExiste as erro:
            raise Conflito(MENSAGEM_EQUIPE_EM_USO) from erro


def _exigir_perfil(usuario: dict, perfil: str, mensagem: str) -> None:
    if usuario.get("perfil") != perfil:
        raise AcessoNegado(mensagem)


def _exigir_objeto(dados) -> dict:
    if not isinstance(dados, dict):
        raise ErroDeValidacao(MENSAGEM_NAO_E_JSON)
    return dados


def _validar_conta(dados: dict) -> tuple[str, str, str]:
    """Nome, e-mail e senha: os campos comuns a líderes e colaboradores."""
    nome = _validar_texto(dados.get("nome"), MAX_CARACTERES_NOME, MENSAGEM_NOME_INVALIDO)
    email = _validar_email(dados.get("email"))
    senha = _validar_senha(dados.get("senha"))
    return nome, email, senha


def _validar_texto(valor, maximo: int, mensagem: str) -> str:
    """Texto obrigatório, gravado sem os espaços das pontas."""
    texto = valor.strip() if isinstance(valor, str) else ""
    if not texto or len(texto) > maximo:
        raise ErroDeValidacao(mensagem)
    return texto


def _validar_email(email) -> str:
    email = email.strip().lower() if isinstance(email, str) else ""
    if not email or len(email) > MAX_CARACTERES_EMAIL or not _FORMATO_EMAIL.match(email):
        raise ErroDeValidacao(MENSAGEM_EMAIL_INVALIDO)
    return email


def _validar_senha(senha) -> str:
    """A senha não passa por strip: os espaços fazem parte dela."""
    if not isinstance(senha, str) or not MIN_CARACTERES_SENHA <= len(senha) <= MAX_CARACTERES_SENHA:
        raise ErroDeValidacao(MENSAGEM_SENHA_INVALIDA)
    return senha


def _data_iso(data) -> str:
    return data.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def usuario_para_resposta(usuario: dict) -> dict:
    """O JSON da conta cadastrada (201). Nunca leva a senha nem o hash."""
    return {
        "id": usuario["id"],
        "nome": usuario["nome"],
        "email": usuario["email"],
        "perfil": usuario["perfil"],
        "equipe": usuario["equipe"],
        "criado_em": _data_iso(usuario["criado_em"]),
    }
