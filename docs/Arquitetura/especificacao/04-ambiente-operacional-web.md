# 4. Ambiente operacional web

Seção 4 do documento da Parte III (Arquitetura e Desenho Detalhado). Explica o **ambiente operacional** em que o **FeedBerry** roda: os softwares de apoio de uma aplicação web (navegador, servidor web e servidor de aplicação), o protocolo HTTP, o ciclo completo de uma requisição, a sessão e as formas de invocar a aplicação. O **fluxo de login** é o fio condutor de toda a seção.

| | |
|---|---|
| **Issue** | [#45](https://github.com/morangotangos-team/feedberry/issues/45) |
| **Autor** | Enzo Guntijo Ghislotti |
| **Revisora** | Paula Silvério de Castro |
| **Base** | Branch `develop` em 2026-12-08 (depois do merge do PR [#55](https://github.com/morangotangos-team/feedberry/pull/55), sessão no back-end) |
| **Fontes** | Código em `src/` · [ADRs](../ADRs/README.md) (ADR-001, ADR-003, ADR-005, ADR-007, ADR-008 e ADR-009) · [Login](../../Funcionalidades/login.md) · capturas HTTP feitas no servidor local em 2026-12-08 |
| **Última atualização** | 2026-12-08 |

> **Convenção:** o que **não existe** no código aparece marcado como **«proposto»**. Os caminhos de código são relativos a `src/`.
>
> **Capturas:** as mensagens HTTP desta seção são **reais**. Foram capturadas em 2026-12-08 com o servidor rodando na máquina do autor (`python app.py`, Werkzeug 3.1.9, Python 3.12.15, Flask 3.1.3), com o `curl -v` (que mostra a mensagem exatamente como ela passa pela conexão) e com o navegador. A senha do usuário de teste foi trocada por `********`; o resto está como veio do servidor.
>
> **Diagramas:** as Figuras 4.1, 4.2 e 4.4 são escritas em Mermaid dentro deste arquivo, que o GitHub desenha direto na página. As Figuras 4.3a e 4.3b são imagens SVG nesta mesma pasta, feitas com a skill diagram-design.

## 4.1 Componentes do ambiente

Uma aplicação web não roda sozinha: ela depende de um **navegador** do lado do usuário, de um **servidor web** que recebe as conexões, de um **servidor de aplicação** que executa o código e, no caso do FeedBerry, de um **banco de dados**. A Figura 4.1 mostra esses nós como eles estão hoje.

```mermaid
flowchart TB
    U(["Líder ou colaborador"])

    subgraph CLI["Máquina do usuário"]
        NAV["<b>Navegador</b><br/>HTML, CSS e JS (módulos ES)<br/>cookie session"]
    end

    subgraph SRV["Servidor: 127.0.0.1:5000 (python app.py)"]
        WZ["<b>Werkzeug</b><br/>servidor web + WSGI<br/>(servidor de desenvolvimento)"]
        subgraph APP["Aplicação Flask: create_app()"]
            direction LR
            ST["arquivos estáticos<br/>src/frontend/"]
            C["controllers/"]
            S["services/"]
            R["repositories/"]
            M["models/ (ORM)"]
        end
    end

    DB[("<b>Banco</b><br/>SQLite: instance/feedberry.db<br/>ou PostgreSQL via DATABASE_URL")]
    GF["fonts.googleapis.com<br/>(fontes das telas)"]

    U --> NAV
    NAV -- "HTTP/1.1<br/>HTML, CSS, JS e JSON" --> WZ
    WZ -- "WSGI" --> APP
    C --> S --> R --> M
    M -- "SQL via SQLAlchemy" --> DB
    NAV -. "HTTPS (só as fontes)" .-> GF
```

**Figura 4.1:** Componentes do ambiente operacional do FeedBerry em desenvolvimento. O Werkzeug faz o papel de servidor web e de servidor de aplicação no mesmo processo. A única origem externa que o navegador acessa é a das fontes do Google.

A Tabela 4.1 resume o papel de cada componente e onde ele aparece no FeedBerry.

**Tabela 4.1:** Componentes do ambiente e seu papel no FeedBerry

| Componente | Software (hoje) | Papel no processamento | Onde aparece no FeedBerry |
|------------|-----------------|------------------------|---------------------------|
| Navegador | Qualquer navegador moderno (Chrome, Edge, Firefox) | Faz as requisições HTTP, guarda e devolve o cookie, interpreta HTML e CSS, executa o JavaScript e desenha a tela | `frontend/index.html`, `frontend/login/login.js`, `frontend/servicos/api.js` (`fetch`) |
| Servidor web | Servidor de desenvolvimento do **Werkzeug** | Escuta a porta TCP, lê a mensagem HTTP, monta o ambiente WSGI e devolve a resposta em bytes | `backend/app.py` (`create_app().run()`) |
| Servidor de aplicação | **Flask** sobre o mesmo Werkzeug | Roteia a URL, executa o código da aplicação (camadas), cria a sessão e gera a resposta | `backend/app.py`, `backend/controllers/`, `backend/services/`, `backend/repositories/` |
| Banco de dados | **SQLite** (desenvolvimento e testes); **PostgreSQL** por configuração | Guarda usuários, equipes, feedbacks e metas | `backend/models/`, `backend/config.py` (`DATABASE_URL`), [ADR-007](../ADRs/ADR-007-orm-e-banco-de-dados.md) |

### 4.1.1 Navegador

O navegador é o **cliente** da aplicação. No login, ele:

1. pede `GET /` e recebe o `index.html`;
2. lê o HTML, encontra os `<link>` e o `<script type="module">` e pede cada CSS e cada módulo JavaScript (`login/login.js`, que importa `servicos/auth.js`, que importa `servicos/api.js`);
3. executa o `login.js`, que valida os campos e chama `requisitar('/auth/login', { metodo: 'POST', ... })` em `servicos/api.js`, que usa o `fetch`;
4. recebe a resposta com o cabeçalho `Set-Cookie`, **guarda o cookie** e passa a mandá-lo em toda requisição seguinte para o mesmo endereço;
5. troca de página (`location.assign('publicador/home.html')`), pede a home e monta a tela com os componentes JavaScript.

O FeedBerry não usa framework no front-end ([ADR-001](../ADRs/ADR-001-frontend-sem-framework.md)): o navegador recebe arquivos HTML, CSS e JS do jeito que estão em `src/frontend/`, sem etapa de build.

### 4.1.2 Servidor web e servidor de aplicação

São dois papéis diferentes:

- O **servidor web** cuida da rede: abre a porta, aceita a conexão TCP, lê a mensagem HTTP, entrega arquivos e devolve a resposta. Não sabe nada de regra de negócio.
- O **servidor de aplicação** executa o código da aplicação para gerar uma resposta **dinâmica**, como conferir a senha no banco e devolver um JSON.

Em Python, os dois lados conversam pela interface **WSGI** (PEP 3333): o servidor web transforma a requisição em um dicionário (`environ`) e chama a aplicação, que devolve o status, os cabeçalhos e o corpo.

**Hoje**, o comando `python app.py` sobe o **servidor de desenvolvimento do Werkzeug**, que faz **os dois papéis no mesmo processo**: ele escuta em `127.0.0.1:5000` e chama a aplicação Flask pelo WSGI. O cabeçalho `Server: Werkzeug/3.1.9 Python/3.12.15`, presente em todas as capturas desta seção, mostra isso. A própria documentação do Werkzeug avisa que esse servidor serve só para desenvolvimento: ele não foi feito para segurança, desempenho nem muitos acessos ao mesmo tempo.

**Em produção (proposto)**, os papéis seriam separados, como mostra a Figura 4.2:

```mermaid
flowchart LR
    NAV["Navegador"] -- "HTTPS :443" --> NG["<b>Nginx</b> «proposto»<br/>servidor web: TLS,<br/>arquivos estáticos,<br/>proxy reverso"]
    NG -- "HTTP local (proxy)" --> GU["<b>Gunicorn</b> «proposto»<br/>servidor de aplicação WSGI<br/>(vários workers)"]
    GU -- "WSGI" --> FL["Aplicação Flask<br/>create_app()"]
    FL -- "SQL" --> PG[("PostgreSQL «proposto»<br/>DATABASE_URL")]
```

**Figura 4.2:** Ambiente de produção **proposto**. Nada desta figura está configurado; deploy e HTTPS estão fora do escopo da issue #45.

**Tabela 4.2:** Ambiente de hoje × ambiente de produção proposto

| Aspecto | Hoje (desenvolvimento) | Produção «proposto» |
|---------|------------------------|---------------------|
| Servidor web | Werkzeug (o mesmo processo da aplicação) | **Nginx**: termina o TLS (HTTPS), entrega `src/frontend/` direto do disco e repassa `/auth/...` para o servidor de aplicação |
| Servidor de aplicação | Werkzeug + Flask, um processo | **Gunicorn** com vários *workers* chamando `create_app()`. No Windows, onde o Gunicorn não roda, o **Waitress** cumpre o mesmo papel |
| Protocolo | HTTP, sem criptografia | HTTPS (TLS) entre navegador e Nginx |
| Cookie `Secure` | Desligado (`SESSION_COOKIE_SECURE` vazio) | Ligado com `SESSION_COOKIE_SECURE=1` |
| `SECRET_KEY` | Gerada a cada vez que o servidor sobe (aviso no log) | Fixa, vinda da variável de ambiente; **obrigatória** com mais de um *worker*, senão cada um assinaria os cookies com uma chave diferente ([ADR-009](../ADRs/ADR-009-sessao-por-cookie-assinado.md)) |
| Banco | SQLite em `src/backend/instance/feedberry.db` | PostgreSQL, trocando só a `DATABASE_URL` (RNF08) |

Como a aplicação é criada pela função `create_app()` e não depende do servidor que a chama, essa troca **não muda o código**: muda só o comando que sobe o processo e as variáveis de ambiente.

### 4.1.3 Telas e API na mesma origem: por que não há CORS

Para o navegador, a **origem** de uma página é a combinação de **esquema + host + porta**. A política de mesma origem impede que o JavaScript de uma origem leia respostas de outra, a não ser que o servidor libere com os cabeçalhos de **CORS**.

No FeedBerry, o Flask entrega os arquivos de `src/frontend/` na raiz do site **e** responde a API, tudo em `http://127.0.0.1:5000` ([ADR-005](../ADRs/ADR-005-frontend-servido-pelo-flask.md)):

```python
# backend/app.py
app = Flask(__name__, static_folder=str(PASTA_FRONTEND), static_url_path="")
```

Assim, a tela chama `fetch('/auth/login')` com **URL relativa**, e a requisição vai para a mesma origem da página. Por isso:

- não é preciso configurar CORS nem instalar o `flask-cors`;
- o navegador manda o cookie de sessão sem nenhuma configuração extra (`credentials` padrão do `fetch` é `same-origin`);
- a falta de CORS liberado **reforça a proteção contra CSRF**: outro site não consegue mandar um `POST` com `Content-Type: application/json` para a API sem passar pela checagem de CORS, que vai falhar ([ADR-009](../ADRs/ADR-009-sessao-por-cookie-assinado.md), item 9).

Antes do ADR-005, o front-end rodava em `http://localhost:8000` (`python -m http.server`) e a API em `http://127.0.0.1:5000`. Eram duas origens (portas diferentes) e o login só funcionaria com CORS.

### 4.1.4 Banco de dados

O servidor de aplicação fala com o banco pelo **ORM SQLAlchemy** ([ADR-007](../ADRs/ADR-007-orm-e-banco-de-dados.md)). O código monta consultas em Python, e o SQLAlchemy as traduz para o SQL do banco configurado:

- sem `DATABASE_URL`, usa SQLite em `src/backend/instance/feedberry.db` (pasta fora do Git);
- com `DATABASE_URL=postgresql://...`, usa PostgreSQL, sem mudar código (RNF08).

No login, o `UsuarioRepository.buscar_por_email` gera um único `SELECT` na tabela `usuario`. Nas páginas protegidas, o `buscar_por_id` faz uma busca pela chave primária a cada requisição (Seção 4.4).

## 4.2 HTTP na prática

O **HTTP** é o protocolo de aplicação que o navegador e o servidor usam para conversar. É um protocolo de **requisição e resposta**, em texto (no HTTP/1.1), que roda sobre uma conexão TCP (RFC 9110 e RFC 9112).

### 4.2.1 Estrutura da mensagem

Toda mensagem HTTP/1.1, de requisição ou de resposta, tem quatro partes:

1. **Linha inicial:** na requisição, `método caminho versão` (ex.: `POST /auth/login HTTP/1.1`); na resposta, `versão status frase` (ex.: `HTTP/1.1 200 OK`);
2. **Cabeçalhos:** linhas `Nome: valor` com informações sobre a mensagem;
3. **Linha em branco:** marca o fim dos cabeçalhos;
4. **Corpo** (opcional): os dados, no formato indicado pelo `Content-Type`.

### 4.2.2 Requisição e resposta reais do login

O Quadro 4.1 é a requisição de login enviada ao servidor local, e o Quadro 4.2 é a resposta que ele devolveu.

**Quadro 4.1:** Requisição real do `POST /auth/login` (perfil publicador, com "Manter conectado")

```http
POST /auth/login HTTP/1.1
Host: 127.0.0.1:5000
User-Agent: curl/8.19.0
Accept: */*
Content-Type: application/json
Content-Length: 90

{"email":"validacao@exemplo.com","senha":"********","perfil":"publicador","lembrar":true}
```

**Quadro 4.2:** Resposta real do servidor ao Quadro 4.1

```http
HTTP/1.1 200 OK
Server: Werkzeug/3.1.9 Python/3.12.15
Date: Tue, 08 Dec 2026 14:46:40 GMT
Content-Type: application/json
Content-Length: 116
Vary: Cookie
Set-Cookie: session=eyJfcGVybWFuZW50Ijp0cnVlLCJwZXJmaWwiOiJwdWJsaWNhZG9yIiwidXN1YXJpb19pZCI6M30.axgYUA.Hyzhd8qLllp2AlP6CAZQaBCJ8RE; Expires=Tue, 15 Dec 2026 14:46:40 GMT; HttpOnly; Path=/; SameSite=Lax
Connection: close

{"sucesso":true,"usuario":{"email":"validacao@exemplo.com","nome":"Usuário de Validação","perfil":"publicador"}}
```

A próxima requisição do mesmo cliente já leva o cookie de volta (Quadro 4.3).

**Quadro 4.3:** Requisição real do `GET /auth/me` logo depois do login, com o cookie

```http
GET /auth/me HTTP/1.1
Host: 127.0.0.1:5000
User-Agent: curl/8.19.0
Accept: */*
Cookie: session=eyJfcGVybWFuZW50Ijp0cnVlLCJwZXJmaWwiOiJwdWJsaWNhZG9yIiwidXN1YXJpb19pZCI6M30.axgYUA.Hyzhd8qLllp2AlP6CAZQaBCJ8RE
```

A resposta foi `200 OK` com o mesmo JSON do usuário, e um `Set-Cookie` novo, com a validade empurrada para 7 dias a partir daquele momento (Seção 4.4.3).

Lendo os quadros:

- **Linha inicial:** o método `POST` e o caminho `/auth/login` decidem qual função do Flask atende (`login()` em `controllers/auth_controller.py`). A resposta `200 OK` diz que deu certo.
- **`Content-Type: application/json`:** na requisição, avisa que o corpo é JSON; o controller lê com `request.get_json()`. Na resposta, o `servicos/api.js` só tenta ler o corpo como JSON quando o servidor manda esse cabeçalho (`lerJson`).
- **`Content-Length`:** tamanho do corpo em bytes. O Flask recusa corpos acima de 16 KB (`MAX_CONTENT_LENGTH`) com 413.
- **`Set-Cookie` / `Cookie`:** é como o servidor entrega a sessão e como o navegador a devolve. Os atributos estão explicados na Seção 4.4.
- **`Vary: Cookie`:** o Flask avisa a caches intermediários que a resposta muda conforme o cookie, para que a resposta de um usuário não seja entregue a outro.
- **`Connection: close`:** o servidor de desenvolvimento fecha a conexão TCP depois de cada resposta; cada requisição abre uma conexão nova.
- **Corpo:** o JSON tem só nome, e-mail e perfil (`dados_publicos`), nunca o `id` nem o hash da senha.

No navegador, a mesma troca acontece pelo `fetch` do `servicos/api.js`. O navegador acrescenta cabeçalhos próprios (como `User-Agent` do navegador, `Origin`, `Accept-Language` e os `Sec-Fetch-*`), que podem ser vistos no DevTools, na aba **Rede** (*Network*), clicando na requisição `login`. Um detalhe observado no navegador: o `servicos/auth.js` de hoje **ainda não envia** o campo `lembrar` (envia só `email`, `senha` e `perfil`). Isso está no escopo da issue [#43](https://github.com/morangotangos-team/feedberry/issues/43) (Seção 4.4.4).

### 4.2.3 Métodos usados

**Tabela 4.3:** Métodos HTTP no FeedBerry

| Método | Significado (RFC 9110) | Onde o FeedBerry usa |
|--------|------------------------|----------------------|
| `GET` | Pedir uma representação de um recurso, sem efeito colateral | Páginas (`/`, `/publicador/home.html`), CSS, JS e `GET /auth/me` |
| `POST` | Enviar dados para o servidor processar | `POST /auth/login` (credenciais) e `POST /auth/logout` (encerra a sessão) |
| `PUT`, `PATCH`, `DELETE` | Substituir, alterar parcialmente e apagar | Ainda não usados. Nas rotas `/auth/*`, respondem **405** |

### 4.2.4 Por que o login é `POST` e não `GET`

Em um `GET`, os dados de um formulário vão na **URL** (`/?email=...&senha=...`). A URL fica no histórico do navegador, nos favoritos, nos logs do servidor e de proxies, e pode vazar no cabeçalho `Referer`. Uma senha nunca pode ir para a URL.

No `POST`, os dados vão no **corpo** da mensagem (Quadro 4.1). Por isso:

- o `login.js` envia as credenciais com `POST` pelo `fetch`;
- os dois formulários de `index.html` têm `method="post"` (issue [#36](https://github.com/morangotangos-team/feedberry/issues/36), PR [#37](https://github.com/morangotangos-team/feedberry/pull/37)): se o JavaScript falhar antes de interceptar o envio, o navegador também não põe a senha na URL;
- o servidor recusa `GET /auth/login` com **405** e `Allow: POST` (Quadro 4.4).

**Quadro 4.4:** Resposta real a um `GET /auth/login`

```http
HTTP/1.1 405 METHOD NOT ALLOWED
Server: Werkzeug/3.1.9 Python/3.12.15
Date: Tue, 08 Dec 2026 14:45:52 GMT
Content-Type: application/json
Content-Length: 65
Allow: POST
Connection: close

{"mensagem":"Método não permitido. Use POST.","sucesso":false}
```

O `POST` sozinho não criptografa nada: em HTTP sem TLS, o corpo também viaja em texto. Por isso o ambiente de produção proposto usa HTTPS (Tabela 4.2).

### 4.2.5 Códigos de status

O código de status é o número de três dígitos da linha inicial da resposta. O primeiro dígito diz a classe: **2xx** sucesso, **3xx** redirecionamento, **4xx** erro do cliente e **5xx** erro do servidor. A Tabela 4.4 lista os códigos que o FeedBerry devolve, **todos observados** no servidor local.

**Tabela 4.4:** Códigos de status do FeedBerry

| Status | Quando o FeedBerry devolve | Onde no código | O que o front-end faz |
|--------|----------------------------|----------------|-----------------------|
| **200 OK** | Página, CSS ou JS encontrado; login aceito; `GET /auth/me` com sessão válida | `app.py` (`tela_de_login`, arquivos estáticos), `auth_controller.py` | Desenha a página ou usa o JSON |
| **204 No Content** | `POST /auth/logout`, com ou sem sessão (corpo vazio) | `auth_controller.py` (`logout`) | — (tela de logout é da #43) |
| **302 Found** | Página de `/publicador/` ou `/receptor/` **sem sessão** (`Location: /`) ou com **perfil errado** (`Location: /publicador/home.html`, por exemplo) | `controllers/sessao.py` (`proteger_paginas_dos_perfis`) | O navegador segue o `Location` sozinho |
| **304 Not Modified** | O navegador pede de novo um CSS ou JS que já tem, mandando `If-None-Match` com o `ETag`, e o arquivo não mudou | Werkzeug (`send_static_file`), que manda `Cache-Control: no-cache` e `ETag` | Reusa a cópia do cache, sem baixar de novo |
| **400 Bad Request** | Corpo que não é JSON; e-mail ou senha vazios; e-mail em formato errado; perfil inválido | `auth_controller.py`, `auth_service.py` (`ErroDeValidacao`) | Mostra a `mensagem` do JSON no formulário |
| **401 Unauthorized** | Login com credenciais erradas (mesma mensagem para qualquer causa, RNF03); `/auth/me` sem sessão, com sessão de conta desativada ou com **cookie adulterado** | `auth_controller.py`, `sessao.py` (`login_obrigatorio`) | Mostra a mensagem e limpa a senha |
| **404 Not Found** | Arquivo que não existe (ex.: `/nao-existe.html`) | Werkzeug | — |
| **405 Method Not Allowed** | Método errado em `/auth/login`, `/auth/logout` ou `/auth/me`, com o cabeçalho `Allow` | `auth_controller.py` (`_metodo_nao_permitido`) | — |
| **413 Content Too Large** | Corpo acima de 16 KB (`MAX_CONTENT_LENGTH`) | `config.py`; resposta HTML do Werkzeug, que ainda usa o nome antigo, "Request Entity Too Large" | `api.js` mostra "Os dados enviados são grandes demais." |
| **500 Internal Server Error** | Erro não tratado no servidor. Foi observado ao subir o servidor **sem** ter rodado `flask db upgrade`: a tabela `usuario` não existia | Flask (qualquer exceção não tratada) | `api.js` mostra a mensagem genérica, porque a resposta não é JSON |

Observação de corretude: a RFC 9110 diz que um **401** deve vir com o cabeçalho `WWW-Authenticate`, que indica o esquema de autenticação. O FeedBerry não manda esse cabeçalho, porque a autenticação é por formulário e cookie, não por um esquema HTTP (como Basic ou Bearer). É uma prática comum em APIs com sessão por cookie, mas é um desvio da norma.

## 4.3 Ciclo completo de uma requisição

Esta seção segue o usuário do momento em que ele digita o endereço até a home do publicador aparecer na tela. A Tabela 4.5 lista as etapas e **o resultado que cada uma produz**; as Figuras 4.3a e 4.3b mostram a mesma sequência entre os componentes.

**Tabela 4.5:** Etapas do ciclo de uma requisição e o resultado de cada uma

| # | Etapa | O que acontece no FeedBerry | Resultado da etapa |
|---|-------|-----------------------------|--------------------|
| 1 | Análise da URL | O usuário digita `http://127.0.0.1:5000/`. O navegador separa esquema (`http`), host (`127.0.0.1`), porta (`5000`) e caminho (`/`) | Os dados para abrir a conexão |
| 2 | Resolução de nome (DNS) | `127.0.0.1` já é um endereço IP, então não há consulta DNS. Com `localhost`, o sistema operacional resolve pelo arquivo `hosts`. Com um domínio (produção «proposto»), o navegador pergunta ao DNS. Nas telas, a única consulta DNS real é a de `fonts.googleapis.com`, para as fontes | O endereço IP do servidor |
| 3 | Conexão TCP | O navegador faz o *three-way handshake* (SYN, SYN-ACK, ACK) com a porta 5000 | Uma conexão TCP aberta |
| 3a | TLS «proposto» | Em HTTPS, depois do TCP o navegador e o Nginx negociam o TLS e o navegador confere o certificado. **Não existe hoje**: o servidor local usa HTTP | Um canal criptografado |
| 4 | Envio da requisição | O navegador escreve a mensagem HTTP na conexão (como no Quadro 4.1) | A mensagem chega ao Werkzeug |
| 5 | Servidor web → aplicação | O Werkzeug lê a mensagem, monta o `environ` do WSGI e chama a aplicação Flask | O objeto `request` do Flask |
| 6 | Processamento na aplicação | O Flask roda o `before_request` (`proteger_paginas_dos_perfis`), escolhe a rota pelo método e pelo caminho e executa as camadas: **controller** (`auth_controller.login`) → **service** (`AuthService.autenticar`, valida e confere o hash scrypt) → **repository** (`UsuarioRepository.buscar_por_email`) → **ORM** → **banco** (`SELECT ... FROM usuario`) | Um usuário autenticado (ou uma exceção que vira 400 ou 401) |
| 7 | Geração da resposta | O controller grava o id e o perfil na sessão (`iniciar_sessao`) e devolve o JSON. Ao fim da requisição, o Flask assina a sessão e põe o `Set-Cookie`; o Werkzeug escreve a resposta e fecha a conexão (`Connection: close`) | A resposta HTTP do Quadro 4.2 |
| 8 | Renderização no cliente | Para **HTML**: o navegador monta o DOM, pede cada CSS e módulo JS, aplica os estilos e executa o JS, que monta a tela com os componentes (`layoutHome`, `saudacao`, `secao`...). Para **JSON**: o `login.js` lê o resultado e chama `location.assign('publicador/home.html')`, o que começa um ciclo novo, do passo 1, para a home | A tela desenhada para o usuário |

Medições feitas no navegador, com a API `performance` (Navigation Timing), ao abrir a home do publicador logo depois do login, no servidor local: conexão TCP em **0,9 ms**, primeiro byte da resposta em **2,5 ms** depois do envio, **40** arquivos pedidos (CSS e módulos JS), `DOMContentLoaded` em **215 ms** e carga completa em **1,2 s**. A maior parte do tempo de carga é das fontes externas e da quantidade de módulos, não do servidor. São números de uma máquina de desenvolvimento, só para ilustrar a ordem de grandeza de cada etapa.

O carregamento da tela de login (`GET /` e os CSS e JS) segue as etapas 1 a 8 da Tabela 4.5 e não se repete nas figuras. A Figura 4.3a mostra o login, e a Figura 4.3b mostra a abertura da home com o cookie, com os nomes das classes e funções do código.

![Figura 4.3a: diagrama de sequência do login, do POST /auth/login até o 200 com Set-Cookie](fig-4-3a-sequencia-login.svg)

**Figura 4.3a:** Login. O navegador envia as credenciais em JSON; o Werkzeug repassa ao Flask pelo WSGI; o `auth_controller` chama o `AuthService`, que busca o usuário no `UsuarioRepository` (um `SELECT` no SQLite) e confere a senha com o scrypt. Com a senha certa, o controller cria a sessão (`iniciar_sessao`) e devolve 200 com o `Set-Cookie`. Em destaque: o Flask, onde a sessão nasce, e a resposta com o cookie.

![Figura 4.3b: diagrama de sequência da abertura da home do publicador com o cookie, com o caminho do 200 e o do 302](fig-4-3b-sequencia-home.svg)

**Figura 4.3b:** Abertura da home do publicador. O navegador manda o cookie junto com o pedido; o `before_request` (`sessao.py`) confere a assinatura e relê o usuário no banco pelo id. O fragmento `ALT` mostra os dois resultados: com cookie válido e conta ativa, a página sai com 200; sem cookie, com cookie inválido ou com a conta desativada, a resposta é 302 para `/`. Depois o navegador pede os CSS e módulos JS (200 ou 304) e o `home.js` monta a tela.

> Figuras feitas com a skill [diagram-design](https://github.com/cathrynlavery/diagram-design) (tipo *Sequence*), com as cores do FeedBerry (`src/frontend/estilos/tokens.css`). O fonte editável de cada uma é o `.html` de mesmo nome, nesta pasta.

### 4.3.1 Dentro do servidor: o caminho pelas camadas

O passo 6 da Tabela 4.5 é onde o FeedBerry se diferencia de um servidor de arquivos. A organização em camadas ([ADR-003](../ADRs/ADR-003-backend-flask-em-camadas.md), [ADR-008](../ADRs/ADR-008-camadas-do-backend-em-pastas.md)) separa o que cada parte faz:

**Tabela 4.6:** Camadas do back-end no processamento do `POST /auth/login`

| Camada | Arquivo | O que faz no login | Não faz |
|--------|---------|--------------------|---------|
| Controller | `backend/controllers/auth_controller.py` | Lê o JSON, chama o serviço, traduz exceções em 400 ou 401, inicia a sessão e monta a resposta HTTP | Regra de negócio, acesso ao banco |
| Sessão | `backend/controllers/sessao.py` | Grava e lê a sessão; protege rotas (`login_obrigatorio`) e páginas (`before_request`) | Conferir senha |
| Service | `backend/services/auth_service.py` | Valida e-mail, senha e perfil; confere o hash; usa a mesma mensagem para qualquer falha (RNF03) | Saber de HTTP ou de SQL |
| Repository | `backend/repositories/usuario_repository.py` | Busca o usuário ativo por e-mail ou por id e traduz o papel (`LIDER` → `publicador`) | Regra de negócio |
| Model / ORM | `backend/models/usuario.py` | Mapeia a tabela `usuario` para a classe `Usuario` | — |

Um **arquivo estático** (CSS, JS, `index.html`) não passa por essas camadas: o Flask o encontra em `src/frontend/` e o Werkzeug o entrega direto, com `ETag` e `Cache-Control: no-cache`. A única exceção são as pastas `/publicador/` e `/receptor/`, que passam antes pelo `before_request` da sessão.

## 4.4 Sessão e manutenção de estado

### 4.4.1 O problema: o HTTP não guarda estado

O HTTP é **sem estado** (*stateless*): cada requisição é independente, e o servidor não lembra das anteriores. No FeedBerry isso fica ainda mais visível, porque o servidor de desenvolvimento **fecha a conexão TCP depois de cada resposta** (`Connection: close`). O `GET /publicador/home.html` chega numa conexão nova, sem nenhum vínculo com o `POST /auth/login` que veio antes.

Para saber **quem** está fazendo a requisição, a aplicação precisa que o próprio cliente leve essa informação em toda requisição. O FeedBerry faz isso com um **cookie de sessão assinado** (issue [#42](https://github.com/morangotangos-team/feedberry/issues/42), PR [#55](https://github.com/morangotangos-team/feedberry/pull/55), [ADR-009](../ADRs/ADR-009-sessao-por-cookie-assinado.md)).

### 4.4.2 Como o FeedBerry lembra quem entrou

1. **Login:** depois de conferir a senha, `iniciar_sessao` limpa qualquer sessão anterior e grava só o **id** e o **perfil** do usuário na sessão do Flask.
2. **Resposta:** o Flask transforma a sessão em JSON, codifica em Base64, **assina com HMAC** usando a `SECRET_KEY` (biblioteca `itsdangerous`) e manda no `Set-Cookie`.
3. **Requisições seguintes:** o navegador devolve o cookie no cabeçalho `Cookie`. O Flask confere a assinatura; se bater, a sessão é lida.
4. **A cada requisição protegida**, o usuário é **lido de novo no banco** (`usuario_logado` → `AuthService.usuario_da_sessao` → `buscar_por_id`). Se a conta foi desativada ou mudou de perfil, a sessão é apagada e a resposta é 401 (API) ou 302 para `/` (páginas).

O valor do cookie tem três partes separadas por ponto (Quadro 4.5):

**Quadro 4.5:** O cookie `session` do Quadro 4.2, separado em partes

| Parte | Valor | Significado |
|-------|-------|-------------|
| Conteúdo (Base64) | `eyJfcGVybWFuZW50Ijp0cnVlLCJwZXJmaWwiOiJwdWJsaWNhZG9yIiwidXN1YXJpb19pZCI6M30` | Decodificado: `{"_permanent":true,"perfil":"publicador","usuario_id":3}` |
| Data da assinatura | `axgYUA` | Momento em que o cookie foi assinado |
| Assinatura (HMAC) | `Hyzhd8qLllp2AlP6CAZQaBCJ8RE` | Calculada com a `SECRET_KEY`; sem a chave, não dá para gerar uma assinatura válida |

O conteúdo é **legível** por quem tem o cookie, mas **não é alterável**. Para comprovar, o conteúdo foi trocado à mão para `"perfil":"receptor"`, mantendo a assinatura antiga, e o `GET /auth/me` com esse cookie respondeu **401**. É por isso que nada sensível vai no cookie: nem senha, nem hash, nem nome, nem e-mail.

### 4.4.3 Atributos do cookie

**Tabela 4.7:** Atributos do cookie de sessão e o que cada um protege

| Atributo | Valor no FeedBerry | O que faz | Onde é configurado |
|----------|--------------------|-----------|--------------------|
| `HttpOnly` | ligado | O JavaScript da página não lê o cookie. Um script injetado (XSS) não consegue roubá-lo. **Verificado:** no navegador, depois do login, `document.cookie` devolve uma string vazia | `config.py` (`SESSION_COOKIE_HTTPONLY`) |
| `SameSite` | `Lax` | O navegador não manda o cookie em `POST` vindo de outro site (proteção contra CSRF), mas manda ao seguir um link para o FeedBerry | `config.py` (`SESSION_COOKIE_SAMESITE`) |
| `Secure` | desligado hoje | Com ele ligado, o cookie só viaja por HTTPS. Em `http://127.0.0.1` o cookie não funcionaria, então fica para produção «proposto» | `config.py` (`SESSION_COOKIE_SECURE`, pela variável de ambiente) |
| `Path` | `/` | O cookie vale para todo o site: telas e API | Padrão do Flask |
| `Expires` | 7 dias, só com "Manter conectado" | Com `lembrar: true`, a sessão é **permanente** e o cookie tem data de validade (`Expires=Tue, 15 Dec 2026 ...` no Quadro 4.2). Sem `lembrar`, o cookie não tem `Expires` e some quando o navegador fecha | `config.py` (`PERMANENT_SESSION_LIFETIME`), `sessao.py` (`session.permanent`) |

A sessão permanente é **renovada a cada requisição**: o `GET /auth/me` do Quadro 4.3 recebeu um `Set-Cookie` novo, com `Expires=Tue, 15 Dec 2026 14:46:41 GMT`, um segundo depois do login. Os 7 dias contam a partir do **último uso**, não do login.

**Logout:** o `POST /auth/logout` apaga a sessão e devolve um cookie vazio já vencido, o que faz o navegador apagar o dele:

```http
HTTP/1.1 204 NO CONTENT
Set-Cookie: session=; Expires=Thu, 01 Jan 1970 00:00:00 GMT; Max-Age=0; HttpOnly; Path=/; SameSite=Lax
```

A Figura 4.4 junta os estados possíveis da sessão e o que faz passar de um para o outro.

```mermaid
stateDiagram-v2
    state "Sem sessão" as Sem
    state "Sessão do navegador<br/>(cookie sem Expires)" as Temp
    state "Sessão permanente<br/>(Expires = último uso + 7 dias)" as Perm

    [*] --> Sem
    Sem --> Temp: POST /auth/login 200, sem lembrar
    Sem --> Perm: POST /auth/login 200, com lembrar
    Temp --> Sem: navegador fechado
    Perm --> Perm: requisição com o cookie (renova)
    Perm --> Sem: 7 dias sem uso
    Temp --> Sem: POST /auth/logout 204
    Perm --> Sem: POST /auth/logout 204
    Temp --> Sem: conta desativada ou perfil mudou (401 ou 302)
    Perm --> Sem: conta desativada ou perfil mudou (401 ou 302)
    Temp --> Sem: SECRET_KEY trocada (ou servidor reiniciado sem SECRET_KEY)
    Perm --> Sem: SECRET_KEY trocada (ou servidor reiniciado sem SECRET_KEY)
```

**Figura 4.4:** Estados da sessão no FeedBerry e os eventos que mudam o estado.

### 4.4.4 Estado no front-end: o que está no código hoje

A sessão do servidor (#42) já está na `develop`, mas a **tela ainda não usa a sessão**. Isso é o escopo da issue [#43](https://github.com/morangotangos-team/feedberry/issues/43), ainda aberta. Hoje:

- depois do login, o `servicos/auth.js` guarda a identidade (`nome`, `email`, `perfil`) no `sessionStorage` ou no `localStorage` (chave `fb-usuario`), e as homes leem de lá **só para mostrar o nome**. Isso é estado de **apresentação**, não autenticação: quem decide se a página abre é o servidor, pelo cookie;
- o `auth.js` ainda **não manda** o campo `lembrar` no `POST /auth/login`. Por isso, mesmo com a caixa "Manter conectado" marcada, o servidor cria a sessão **sem** `Expires`, e o "Manter conectado" vale só para o `localStorage`;
- o botão **Sair** ainda não chama o `POST /auth/logout`.

Mesmo assim, as homes **já estão protegidas pelo servidor**: abrir `/publicador/home.html` sem cookie devolve `302` para `/`, e abrir `/receptor/home.html` com a sessão de um publicador devolve `302` para `/publicador/home.html` (Tabela 4.4).

### 4.4.5 Alternativas de manutenção de estado

**Tabela 4.8:** Mecanismos de sessão considerados no [ADR-009](../ADRs/ADR-009-sessao-por-cookie-assinado.md)

| Mecanismo | Onde fica o estado | Vantagens | Desvantagens | No FeedBerry |
|-----------|--------------------|-----------|--------------|--------------|
| **Cookie assinado do Flask** | No próprio cookie, no navegador (o servidor só tem a chave) | Nenhuma dependência nem tabela nova; funciona sem configuração na mesma origem; `HttpOnly` protege de XSS | Não dá para derrubar uma sessão específica pelo servidor; o conteúdo é legível; trocar a chave derruba todas as sessões | ✅ **Escolhido** |
| **Token JWT** no cabeçalho `Authorization` | No token, guardado pelo JavaScript | Bom para APIs usadas por outros clientes (app móvel, outros domínios) | Dependência nova (`PyJWT`); no `localStorage` o token fica exposto a XSS; revogar exige uma lista no servidor | ❌ |
| **Sessão no servidor** (tabela ou Redis, com `Flask-Session`) | No servidor; o cookie leva só um id aleatório | Permite derrubar uma sessão e "sair de todos os dispositivos" | Tabela ou serviço novo, limpeza das sessões vencidas, mais uma consulta por requisição | ❌ (a observar) |
| **Só `sessionStorage`/`localStorage`** | No navegador, sem assinatura | Simples | Não é autenticação: qualquer um escreve o que quiser, e o servidor não sabe quem chama | ❌ (era o estado antes da #42) |
| **HTTP Basic** | Em nenhum lugar; a senha vai em toda requisição | Nativo do HTTP | A senha viaja sempre; sem logout de verdade; janela de login do navegador | ❌ |

## 4.5 Formas de invocação e resultados

### 4.5.1 Como a aplicação é iniciada

Antes de receber qualquer requisição, o processo precisa ser iniciado. Os comandos rodam dentro de `src/backend`:

**Tabela 4.9:** Comandos que invocam a aplicação e o resultado de cada um

| Comando | O que faz | Resultado |
|---------|-----------|-----------|
| `pip install -r requirements.txt` (na raiz, com o `.venv` ativo) | Instala Flask, Flask-SQLAlchemy, Flask-Migrate, SQLAlchemy, Alembic e pytest | Bibliotecas no ambiente virtual |
| `flask --app app db upgrade` | Chama `create_app()` e aplica as migrações do Alembic | Arquivo `instance/feedberry.db` com as tabelas |
| `python seeds.py` (com `SEED_SENHA_*` definidas) | Cria a equipe e os usuários de teste, com a senha em hash scrypt | Usuários no banco |
| `python app.py` | Chama `create_app()`, que configura o Flask, registra as rotas e o `before_request` e sobe o Werkzeug em `127.0.0.1:5000` | Servidor escutando a porta; aviso no log se a `SECRET_KEY` não estiver definida |

Um cuidado observado ao preparar esta seção: o caminho do SQLite é resolvido a partir da pasta onde o comando roda. Rodando `python src/backend/app.py` da **raiz** do repositório, o Flask procura o banco em `./instance/` (e não em `src/backend/instance/`), não acha as tabelas e o login responde **500**. Por isso os comandos devem rodar de dentro de `src/backend`, como diz o `app.py`.

### 4.5.2 Formas de invocação pelo navegador

Depois que o servidor está rodando, o FeedBerry é invocado de quatro formas, cada uma com um resultado diferente (Tabela 4.10).

**Tabela 4.10:** Formas de invocação da aplicação e o resultado de cada uma

| Forma | Exemplo real | Quem dispara | Resposta do servidor | Resultado na tela |
|-------|--------------|--------------|----------------------|-------------------|
| **Página estática** | `GET /` | O usuário, ao digitar o endereço ou seguir um link | `200`, `Content-Type: text/html`, o `index.html` (5.583 bytes) | O navegador monta o DOM e pede os CSS e JS da página |
| **Recurso estático** | `GET /login/login.js`; de novo com `If-None-Match` | O navegador, ao ler o HTML | `200` com `ETag`, ou `304 Not Modified` sem corpo | O JS é executado e o CSS aplicado; no 304, a cópia do cache é reusada |
| **Chamada de API** | `fetch POST /auth/login` (Quadro 4.1); `GET /auth/me` | O JavaScript da página (`servicos/api.js`) | `200` com JSON e `Set-Cookie`; ou `400`/`401` com `{"sucesso": false, "mensagem": ...}` | **Sem recarregar a página**: o JS mostra o erro no formulário ou leva para a home |
| **Redirecionamento** | `GET /publicador/home.html` sem cookie | O usuário, ao abrir a home direto pelo endereço | `302 Found` com `Location: /` | O navegador pede `/` sozinho e mostra a tela de login |

A diferença principal está no **tipo de resultado**. Uma página ou um recurso estático devolve um **documento** que o navegador desenha. Uma chamada de API devolve **dados** (JSON), que o JavaScript usa para mudar só uma parte da tela. Um redirecionamento não devolve conteúdo útil: devolve um endereço novo, e o navegador começa outro ciclo (Seção 4.3).

## 4.6 Pontos em aberto

1. **Front-end da sessão:** usar `GET /auth/me` e `POST /auth/logout` nas telas e mandar o `lembrar` no login (issue [#43](https://github.com/morangotangos-team/feedberry/issues/43)).
2. **HTTPS e servidor de produção «proposto»:** Nginx + Gunicorn (ou Waitress no Windows), `SESSION_COOKIE_SECURE=1` e `SECRET_KEY` fixa no ambiente. Fora do escopo da disciplina até agora.
3. **Fontes externas:** as telas dependem de `fonts.googleapis.com`. Sem internet, a página abre com as fontes padrão do sistema. Esta é a única origem externa do sistema.
4. **`WWW-Authenticate` no 401:** desvio da RFC 9110 registrado na Seção 4.2.5. Não muda o funcionamento.

## Referências

ANTHROPIC. **Claude** (modelo Claude Opus 5.5). Assistente de inteligência artificial. Disponível em: https://claude.ai. Acesso em: 8 dez. 2026. Usado para ler o código e os ADRs, rodar o servidor local, capturar as mensagens HTTP e redigir a primeira versão desta seção, depois revisada pelo autor. Prompt usado: "No nosso trabalho foi aberta novas issues no nome de Enzo guntijo ghislotti, quero que voce resolva ela seguindo os padroes que eu te falei".

BARTH, A. **RFC 6265**: HTTP State Management Mechanism. Internet Engineering Task Force, abr. 2011. Disponível em: https://www.rfc-editor.org/rfc/rfc6265. Acesso em: 8 dez. 2026.

EBY, P. J. **PEP 3333**: Python Web Server Gateway Interface v1.0.1. Python Software Foundation, 2010. Disponível em: https://peps.python.org/pep-3333/. Acesso em: 8 dez. 2026.

FIELDING, R.; NOTTINGHAM, M.; RESCHKE, J. (ed.). **RFC 9110**: HTTP Semantics. Internet Engineering Task Force, jun. 2022. Disponível em: https://www.rfc-editor.org/rfc/rfc9110. Acesso em: 8 dez. 2026.

FIELDING, R.; NOTTINGHAM, M.; RESCHKE, J. (ed.). **RFC 9112**: HTTP/1.1. Internet Engineering Task Force, jun. 2022. Disponível em: https://www.rfc-editor.org/rfc/rfc9112. Acesso em: 8 dez. 2026.

LAVERY, C. **diagram-design**: editorial diagrams as self-contained HTML + SVG. Skill para agentes de IA, versão 2.6. Licença MIT. Disponível em: https://github.com/cathrynlavery/diagram-design. Acesso em: 8 dez. 2026. Usada para desenhar as Figuras 4.3a e 4.3b.

MOZILLA. **Same-origin policy** e **Cross-Origin Resource Sharing (CORS)**. MDN Web Docs. Disponível em: https://developer.mozilla.org/en-US/docs/Web/Security/Same-origin_policy e https://developer.mozilla.org/en-US/docs/Web/HTTP/CORS. Acesso em: 8 dez. 2026.

PALLETS. **Flask Documentation** (3.1.x): Sessions; Configuration Handling; Deploying to Production. Disponível em: https://flask.palletsprojects.com/en/stable/. Acesso em: 8 dez. 2026.

PALLETS. **Werkzeug Documentation** (3.1.x): Serving WSGI Applications (aviso sobre o servidor de desenvolvimento). Disponível em: https://werkzeug.palletsprojects.com/en/stable/serving/. Acesso em: 8 dez. 2026.

## Histórico

| Data | Autor(a) | Alteração |
|------|----------|-----------|
| 2026-12-08 | Enzo Guntijo Ghislotti | Criação da seção 4 da Parte III (issue #45), com base na `develop` depois do PR #55 (sessão no back-end) |
| 2026-12-08 | Enzo Guntijo Ghislotti | Figura 4.3 refeita com a skill diagram-design e dividida em 4.3a (login) e 4.3b (home com o cookie) |
