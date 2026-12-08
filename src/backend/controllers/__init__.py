"""Camada de controllers: rotas HTTP (blueprints) de cada funcionalidade."""

from .auth_controller import auth_bp
from .sessao import login_obrigatorio

__all__ = ["auth_bp", "login_obrigatorio"]
