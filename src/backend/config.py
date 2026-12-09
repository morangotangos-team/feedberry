"""Configurações do back-end do FeedBerry."""

import os
from datetime import timedelta
from pathlib import Path

PASTA_BACKEND = Path(__file__).resolve().parent

# Telas do front-end, entregues pelo próprio Flask na mesma origem da API (ADR-005).
PASTA_FRONTEND = PASTA_BACKEND.parent / "frontend"

# Sem DATABASE_URL, usa um SQLite em src/backend/instance/feedberry.db. Um
# caminho relativo no SQLite é resolvido pelo Flask-SQLAlchemy dentro da
# pasta instance/ da aplicação, que fica fora do Git.
BANCO_PADRAO = "sqlite:///feedberry.db"


def _url_do_banco() -> str:
    url = os.environ.get("DATABASE_URL", "").strip() or BANCO_PADRAO
    # Alguns serviços (ex.: Heroku, Render) entregam "postgres://", que o
    # SQLAlchemy 2.x não aceita mais. O nome certo é "postgresql://".
    if url.startswith("postgres://"):
        url = "postgresql://" + url[len("postgres://"):]
    return url


def _ligado(nome: str) -> bool:
    """Lê uma variável de ambiente do tipo liga/desliga (1, true, sim, on)."""
    return os.environ.get(nome, "").strip().lower() in ("1", "true", "sim", "on")


class Config:
    SQLALCHEMY_DATABASE_URI = _url_do_banco()

    # Boa prática de segurança: limita o tamanho das requisições. Sem limite,
    # um corpo enorme seria lido inteiro na memória. Acima disso, o Flask
    # responde 413. O maior corpo válido é o do envio de feedback: até 5.000
    # caracteres (2.000 do texto + 10 pontos de 300), que com acentos e
    # emojis passam de 16 KB. Com 64 KB, um feedback dentro das regras
    # recebe as mensagens da API (400), nunca um 413.
    MAX_CONTENT_LENGTH = 64 * 1024

    # Sessão por cookie assinado do próprio Flask (ADR-009). A chave nunca fica
    # no código: vem da variável de ambiente SECRET_KEY. Sem ela, o create_app
    # gera uma chave aleatória ao subir e avisa no log.
    SECRET_KEY = os.environ.get("SECRET_KEY", "").strip() or None

    # HttpOnly: o JavaScript da página não lê o cookie (o Flask já liga por padrão).
    SESSION_COOKIE_HTTPONLY = True
    # Lax: o navegador não manda o cookie em POST vindo de outro site.
    SESSION_COOKIE_SAMESITE = "Lax"
    # Secure: o cookie só viaja por HTTPS. Ligue com SESSION_COOKIE_SECURE=1
    # quando o FeedBerry estiver atrás de HTTPS; em http://127.0.0.1 fica desligado.
    SESSION_COOKIE_SECURE = _ligado("SESSION_COOKIE_SECURE")
    # "Manter conectado": quanto tempo a sessão permanente dura sem uso.
    PERMANENT_SESSION_LIFETIME = timedelta(days=7)
