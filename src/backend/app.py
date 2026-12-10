"""Ponto de entrada do back-end do FeedBerry.

Rodar a partir de src/backend:  python app.py
Depois abra http://127.0.0.1:5000/ para usar a tela de login.
Modo debug (só na sua máquina): defina FLASK_DEBUG=1 antes de rodar.
Banco de dados: flask db upgrade (cria ou atualiza o esquema).
Administrador: flask criar-admin, uma vez, na instalação (ver comandos.py).
"""

import secrets

from flask import Flask

from comandos import criar_admin
from config import PASTA_FRONTEND, Config
from controllers import auth_bp, feedback_bp, usuario_bp
from controllers.sessao import proteger_paginas_dos_perfis
from extensions import ConexaoBanco


def create_app(config_extra=None):
    # O Flask entrega os arquivos de src/frontend/ na raiz do site, na mesma
    # origem da API (ADR-005). Assim a tela chama fetch("/auth/login") sem CORS.
    app = Flask(__name__, static_folder=str(PASTA_FRONTEND), static_url_path="")
    app.config.from_object(Config)
    if config_extra:
        app.config.update(config_extra)

    if not app.config.get("SECRET_KEY"):
        # Sem SECRET_KEY no ambiente, gera uma chave só para este processo.
        # Nunca há chave fixa no código; o preço é que reiniciar o servidor
        # derruba todas as sessões (ADR-009).
        app.config["SECRET_KEY"] = secrets.token_hex(32)
        app.logger.warning(
            "SECRET_KEY não definida: usando uma chave aleatória. As sessões "
            "acabam quando o servidor reinicia. Defina SECRET_KEY fora do "
            "desenvolvimento."
        )

    # Mantém acentos legíveis nas respostas JSON.
    app.json.ensure_ascii = False

    # Banco e migrações pelo ponto de acesso único (Singleton, ADR-010).
    ConexaoBanco.obter().iniciar(app)

    # Registra os modelos no metadata, para o Flask-Migrate enxergar as tabelas.
    import models  # noqa: F401

    # flask criar-admin: cria o administrador fixo na instalação (ADR-012).
    app.cli.add_command(criar_admin)

    app.register_blueprint(auth_bp)
    app.register_blueprint(feedback_bp)
    app.register_blueprint(usuario_bp)
    # Páginas de /admin/, /publicador/ e /receptor/ só abrem com a sessão do perfil.
    app.before_request(proteger_paginas_dos_perfis)

    @app.get("/")
    def tela_de_login():
        return app.send_static_file("index.html")

    return app


if __name__ == "__main__":
    # Boa prática de segurança: o debug não fica fixo no código. O depurador
    # do Werkzeug executa código Python, então só deve ser ligado de propósito
    # em desenvolvimento, com FLASK_DEBUG=1 (o Flask lê essa variável sozinho).
    create_app().run()
