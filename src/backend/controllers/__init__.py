"""Camada de controllers: rotas HTTP (blueprints) de cada funcionalidade."""

from .auth_controller import auth_bp
from .feedback_controller import feedback_bp
from .sessao import login_obrigatorio

__all__ = ["auth_bp", "feedback_bp", "login_obrigatorio"]
