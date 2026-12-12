# 💻 Código-fonte

Esta pasta tem o código-fonte da aplicação **FeedBerry**: o back-end em Flask e o front-end em HTML, CSS e JavaScript. O Flask entrega as telas e a API no mesmo endereço ([ADR-005](../docs/Arquitetura/ADRs/ADR-005-frontend-servido-pelo-flask.md)).

```
src/
├── backend/          API em Flask, em camadas (ADR-003, ADR-008)
│   ├── app.py            cria a aplicação e registra as rotas
│   ├── config.py         configurações (banco, SECRET_KEY, cookie da sessão)
│   ├── extensions.py     conexão única com o banco (Singleton, ADR-010)
│   ├── controllers/      rotas HTTP (login, sessão e feedbacks)
│   ├── services/         regras de negócio (login, senhas, envio e consulta de feedbacks)
│   ├── repositories/     acesso ao banco de dados
│   ├── models/           tabelas do banco (ORM, ADR-007)
│   ├── migrations/       migrações do banco (Flask-Migrate)
│   ├── seeds.py          usuários de teste
│   └── tests/            testes automatizados (pytest)
└── frontend/         telas, sem framework (ADR-001)
    ├── index.html        tela de login
    ├── login/            script e estilo do login
    ├── publicador/       home do líder
    ├── receptor/         home do colaborador
    ├── componentes/      partes compartilhadas entre as telas (ADR-002)
    ├── servicos/         chamadas à API
    ├── estilos/          cores, fontes e temas
    └── utils/            funções auxiliares
```

## Como rodar

Na raiz do repositório:

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows (no Linux/macOS: source .venv/bin/activate)
pip install -r requirements.txt
cd src/backend
flask db upgrade              # cria ou atualiza o banco
python seeds.py               # usuários de teste (senhas pelas variáveis SEED_SENHA_*)
python app.py                 # tela e API em http://127.0.0.1:5000/
python -m pytest              # testes
```

Detalhes de cada parte:

- Back-end, login e sessão: [docs/Funcionalidades/login.md](../docs/Funcionalidades/login.md)
- Banco de dados: [docs/Arquitetura/banco-de-dados/README.md](../docs/Arquitetura/banco-de-dados/README.md)
- Front-end: [frontend/README.md](frontend/README.md)
- Funcionalidades: [docs/Funcionalidades/README.md](../docs/Funcionalidades/README.md)
