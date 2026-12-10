# Login

| | |
|---|---|
| **Status** | Em revisão |
| **Perfis** | Publicador / Receptor / Admin |
| **Issue** | #9 (back-end) · #16 (integração com a tela) · #6 (tela) · #13 (banco de dados) · #28 (testes complementares)  · #42 (sessão no back-end) · #77 (perfil do administrador) |
| **Última atualização** | 2026-12-10 |

---

## 👤 Para o usuário

### O que é

O login permite que a pessoa entre no FeedBerry com o seu e-mail e a sua senha, no perfil em que ela está cadastrada.

### Quem usa

- **Líder**, pelo acesso do **publicador**: entra para escrever e enviar feedbacks.
- **Colaborador**, pelo acesso do **receptor**: entra para ver os feedbacks que recebeu.
- **Administrador**, pelo perfil **admin**: entra para cadastrar os líderes ([Cadastro de usuários](cadastro-de-usuarios.md)). Por enquanto só pela API; a aba dele na tela está na #78.

Cada conta entra em um perfil só, que vem do cadastro (ADR-006).

### Como usar

1. Abra o FeedBerry (com o servidor rodando, no endereço `http://127.0.0.1:5000/`).
2. Escolha a aba do seu perfil: **Publicador** se você for líder, **Receptor** se você for colaborador.
3. Digite o seu e-mail e a sua senha.
4. Se quiser continuar conectado depois de fechar o navegador, marque **Manter conectado**.
5. Clique em **Entrar**. O botão mostra "Entrando..." enquanto o FeedBerry confere os dados.
6. Se estiver tudo certo, você vai para a home do seu perfil, com o seu nome na saudação.
7. Para sair, clique em **Sair**, no canto superior direito da home.

### Telas

Os prints da tela de login estão em [Tela de login](tela-de-login.md). Depois de entrar, a pessoa vai para a [home do publicador](home-publicador.md) ou para a [home do receptor](home-receptor.md).

### Dúvidas comuns

| Situação | O que fazer |
|----------|-------------|
| "Preencha e-mail e senha." | Algum campo ficou em branco. Preencha os dois. |
| "E-mail inválido." | O e-mail está sem `@` ou sem domínio (ex.: `maria.com`). Confira o que foi digitado. |
| "E-mail ou senha inválidos." | O e-mail, a senha ou o perfil escolhido não conferem. Confira os dados e se você está na aba do seu perfil. A senha é apagada para você digitar de novo. |
| "Não foi possível conectar ao FeedBerry. Verifique sua conexão." | O servidor está desligado ou não há rede. Confira se o `python app.py` está rodando. |
| "Não foi possível concluir agora. Tente novamente em instantes." | O servidor teve um erro inesperado. Tente de novo; se continuar, avise a equipe. |
| Abri o endereço da home e voltei para a tela de login | As homes só abrem para quem entrou. Faça login de novo; a sessão acaba ao fechar o navegador (ou em 7 dias sem uso, com "Manter conectado"). |
| Abri a home do outro perfil e fui para a minha | Cada conta só abre as páginas do próprio perfil. O FeedBerry leva você para a sua home. |

---

## ⚙️ Funcionamento

### Objetivo

Conferir o e-mail, a senha e o perfil de quem quer entrar, sem nunca guardar a senha em texto puro, e **lembrar no servidor quem entrou** (sessão), até o logout. Os usuários ficam na tabela `usuario` do banco de dados (issue #13; ver [Banco de dados](../Arquitetura/banco-de-dados/README.md)). A sessão segue a [ADR-009](../Arquitetura/ADRs/ADR-009-sessao-por-cookie-assinado.md) (issue #42).

### Como rodar e testar

Requisito: Python com suporte a `hashlib.scrypt` (compilado com OpenSSL 1.1 ou superior). Para conferir, `python -c "import hashlib; hashlib.scrypt"` não deve dar erro.

Na raiz do repositório:

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows (no Linux/macOS: source .venv/bin/activate)
pip install -r requirements.txt
cd src/backend
flask db upgrade              # cria o banco em src/backend/instance/feedberry.db
python seeds.py               # cria os usuários de teste (ver abaixo)
python app.py                 # sobe a tela e a API em http://127.0.0.1:5000 (sem SECRET_KEY, avisa no log)
python -m pytest              # roda os testes
```

**Chave da sessão**: defina a variável `SECRET_KEY` com um valor aleatório e longo (gere com `python -c "import secrets; print(secrets.token_hex(32))"`). Ela nunca vai para o repositório. Sem ela, o servidor gera uma chave nova a cada vez que sobe e avisa no log, e reiniciar o servidor desconecta todo mundo. Quando houver HTTPS, defina também `SESSION_COOKIE_SECURE=1`.

```powershell
$env:SECRET_KEY = "<chave gerada>"; python app.py
```

Com o servidor rodando, abra `http://127.0.0.1:5000/` no navegador para usar a tela de login. O próprio Flask entrega as telas de `src/frontend/`, no mesmo endereço da API, como decide a [ADR-005](../Arquitetura/ADRs/ADR-005-frontend-servido-pelo-flask.md).

Os comandos `flask`, `python seeds.py`, `python app.py` e `pytest` precisam ser rodados de dentro de `src/backend`, porque os imports (`from services import ...`) partem dessa pasta.

Para ligar o modo debug na sua máquina, defina `FLASK_DEBUG=1` antes de `python app.py` (PowerShell: `$env:FLASK_DEBUG=1`). Ele não fica ligado no código porque o depurador permite executar código Python pelo navegador e, quando há erro, mostra o código e as variáveis (inclusive a senha recebida). Use só no seu computador.

**Requisição**: `POST /auth/login` com corpo JSON:

```json
{ "email": "lider@exemplo.com", "senha": "<senha>", "perfil": "publicador", "lembrar": true }
```

`lembrar` é opcional ("Manter conectado"). Só o booleano `true` liga a sessão permanente.

**Respostas**:

| Situação | Status | Corpo |
|----------|--------|-------|
| Login válido | `200` | `{"sucesso": true, "usuario": {"nome": "...", "email": "...", "perfil": "publicador"}}` + cookie `session` (troca a sessão anterior, se houver) |
| E-mail, senha ou perfil não conferem | `401` | `{"sucesso": false, "mensagem": "E-mail ou senha inválidos."}` |
| Campo vazio | `400` | `{"sucesso": false, "mensagem": "Preencha e-mail e senha."}` |
| E-mail em formato inválido | `400` | `{"sucesso": false, "mensagem": "E-mail inválido."}` |
| Perfil ausente ou diferente de `publicador`/`receptor`/`admin` | `400` | `{"sucesso": false, "mensagem": "Perfil inválido. Use 'publicador', 'receptor' ou 'admin'."}` |
| Corpo que não é JSON (ou JSON que não é um objeto) | `400` | `{"sucesso": false, "mensagem": "Envie e-mail, senha e perfil em JSON."}` |
| Método diferente de `POST` | `405` | `{"sucesso": false, "mensagem": "Método não permitido. Use POST."}`, com o cabeçalho `Allow: POST` |
| Requisição maior que 64 KB | `413` | Resposta padrão do Flask (página HTML, não JSON) |
| Erro inesperado no servidor (ex.: banco fora do ar) | `500` | Resposta padrão do Flask (página HTML, não JSON), sem a senha |

**Sessão** (issue #42):

| Método e rota | Sem sessão | Com sessão |
|---------------|------------|------------|
| `POST /auth/logout` | `204` | Apaga a sessão → `204` |
| `GET /auth/me` | `401` `{"sucesso": false, "mensagem": "Sessão expirada. Entre novamente."}` | `200` `{"sucesso": true, "usuario": {"nome": "...", "email": "...", "perfil": "..."}}` |
| Rota da API com `@login_obrigatorio` | `401` com a mesma mensagem do `/auth/me` | Executa a rota, com o usuário em `g.usuario` |
| Página em `/admin/`, `/publicador/` ou `/receptor/` | `302` para `/` | Perfil certo: `200`. Perfil errado: `302` para a home do próprio perfil |

Os outros métodos em `/auth/logout` e `/auth/me` respondem `405`, com o método certo no cabeçalho `Allow`. A tela de login (`/`) e os arquivos compartilhados (`/login/`, `/componentes/`, `/estilos/`, `/servicos/`, `/utils/`) continuam abrindo sem sessão.

Para proteger uma rota nova da API:

```python
from flask import g
from controllers import login_obrigatorio

@feedback_bp.post("")
@login_obrigatorio
def enviar():
    autor_id = g.usuario["id"]   # id, nome, email e perfil de quem está logado
```

**Usuários de teste**: o `seeds.py` cria `lider@exemplo.com` (entra como **publicador**), `colaborador@exemplo.com` (entra como **receptor**) e `validacao@exemplo.com` (Usuário de Validação, entra como **publicador**; é o que o grupo usa para testar pela tela). Cada pessoa escolhe as senhas da sua máquina pelas variáveis de ambiente, que nunca vão para o repositório:

```powershell
$env:SEED_SENHA_LIDER = "<senha>"; $env:SEED_SENHA_COLABORADOR = "<senha>"; $env:SEED_SENHA_VALIDACAO = "<senha>"; python seeds.py
```

Detalhes (Bash, PostgreSQL, começar do zero) em [Banco de dados § Como rodar](../Arquitetura/banco-de-dados/README.md#1-como-rodar).

### Regras de negócio

| # | Regra |
|---|-------|
| RN01 | O login usa e-mail e senha. O e-mail não diferencia maiúsculas de minúsculas e os espaços nas pontas são ignorados. |
| RN02 | Cada usuário tem **um único perfil**: publicador, receptor ou admin. O perfil vem do papel da conta: `LIDER` entra como publicador, `COLABORADOR` como receptor (ADR-006) e `ADMIN` como admin (ADR-012, #77). |
| RN03 | O front-end informa o perfil escolhido. O login só é aceito se esse perfil for o mesmo do cadastro. |
| RN04 | E-mail inexistente, senha errada e perfil diferente do cadastrado retornam **a mesma mensagem genérica** ("E-mail ou senha inválidos."), para não revelar quais e-mails estão cadastrados. |
| RN05 | Campos vazios e e-mail sem formato válido são recusados antes de consultar os usuários. |
| RN06 | Nenhuma senha é guardada em texto puro (nem no código, nem no banco, nem no seed, nem nas migrações, nem em logs). Só o hash é guardado. |
| RN07 | A resposta de sucesso devolve nome, e-mail e perfil, nunca o hash da senha. |
| RN08 | A tela e a API ficam no mesmo endereço: o Flask entrega `src/frontend/` e a tela chama `POST /auth/login` por URL relativa, sem precisar de CORS. |
| RN09 | O navegador valida com as mesmas regras e mensagens do back-end. Campo vazio e e-mail em formato inválido nem chegam a ser enviados. |
| RN10 | Enquanto a resposta não volta, o botão **Entrar** fica desabilitado ("Entrando..."), para não enviar duas vezes. Quando as credenciais não conferem (`401`), a senha é apagada do campo. |
| RN11 | No sucesso, o navegador guarda **só a identidade** devolvida pela API (nome, e-mail e perfil): no `sessionStorage`, ou no `localStorage` se "Manter conectado" estiver marcado. A senha nunca é guardada. Em seguida, a pessoa vai para a home do perfil devolvido. |
| RN12 | **Sair** apaga a identidade guardada e volta para a tela de login. |
| RN13 | Toda chamada à API passa por `servicos/api.js`, que trata resposta sem JSON, requisição grande demais (`413`) e falha de rede, sempre com uma mensagem para o usuário. |
| RN14 | Usuário desativado (`ativo = false`) não consegue entrar e recebe a mesma mensagem genérica da RN04. Usuários não são apagados, só desativados. |
| RN15 | No login com sucesso, o servidor apaga qualquer sessão anterior e cria uma nova, que guarda **só o id do usuário e o perfil**. Nunca a senha, o hash ou outros dados. Login que falha não cria nem muda a sessão. |
| RN16 | A sessão é um cookie assinado com a `SECRET_KEY`, com `HttpOnly` e `SameSite=Lax` (e `Secure` quando `SESSION_COOKIE_SECURE=1`). A `SECRET_KEY` vem do ambiente, nunca do código. |
| RN17 | Com `lembrar: true`, a sessão dura 7 dias sem uso (renovada a cada requisição). Sem `lembrar`, ela acaba quando o navegador é fechado. |
| RN18 | A cada requisição protegida, o usuário é lido de novo no banco. Conta desativada, inexistente ou com outro perfil perde a sessão na hora: `401` na API e `302` para `/` nas páginas. |
| RN19 | As páginas de `/admin/`, `/publicador/` e `/receptor/` só abrem com a sessão do perfil correspondente. Sem sessão, vão para a tela de login; com o perfil errado, para a home do próprio perfil. |
| RN20 | `POST /auth/logout` apaga a sessão e sempre responde `204`. |

### Segurança das senhas

**Qual técnica foi escolhida e por quê?**

**scrypt**, pela função `generate_password_hash` do **Werkzeug**, que já vem instalado com o Flask. Os motivos:

- É um algoritmo feito para senhas e está entre os aceitos pela OWASP para guardá-las (a primeira escolha da OWASP é o Argon2id). Ele é propositalmente **lento** e usa bastante **memória** (cerca de 32 MiB por verificação com os parâmetros atuais), o que encarece muito um ataque de força bruta com GPU ou hardware dedicado.
- Gera um **salt aleatório para cada senha**. Duas pessoas com a mesma senha ficam com hashes diferentes.
- O hash guardado já leva o método e os parâmetros (`scrypt:32768:8:1$<salt>$<hash>`). Se um dia os parâmetros mudarem, os hashes antigos continuam sendo verificados.
- A comparação é feita em **tempo constante** (`check_password_hash`).
- **Não adiciona dependência nova** ao projeto e usa só o que o Flask já traz.

Além disso, quando o e-mail não existe, o sistema verifica a senha contra um hash fictício. Assim a resposta leva o mesmo tempo nos dois casos, e o tempo não revela se o e-mail está cadastrado.

Os parâmetros padrão do Werkzeug (N = 2¹⁵) estão **abaixo do que a OWASP sugere para produção** (N = 2¹⁷). Para este projeto, que ainda usa dados de teste, eles bastam. Antes de ir para produção, é preciso aumentá-los (veja "Limitações conhecidas").

**Que alternativas foram consideradas e por que foram descartadas?**

| Alternativa | Por que foi descartada |
|-------------|------------------------|
| Senha em texto puro | Qualquer vazamento expõe todas as senhas. Proibido pelos critérios de aceite. |
| Criptografia reversível (ex.: AES) | Quem tiver a chave consegue recuperar todas as senhas. Para login não é preciso recuperar a senha, só conferir. |
| Hash rápido (MD5, SHA-1, SHA-256), mesmo com salt | São feitos para ser rápidos: uma GPU testa bilhões de senhas por segundo. Sem salt, ainda há as tabelas pré-calculadas (*rainbow tables*). |
| Argon2id (`argon2-cffi`) | É a primeira recomendação da OWASP e seria a melhor escolha se a dependência extra fosse aceita. Ficou de fora só para não adicionar uma dependência. É a evolução natural: a troca fica restrita a `services/security.py`. |
| bcrypt (`bcrypt`) | Também é seguro, mas exige dependência nova e considera só os primeiros 72 bytes da senha. |
| PBKDF2 (também disponível no Werkzeug) | É seguro com muitas iterações, mas usa pouca memória, o que facilita ataques com GPU em comparação com o scrypt. |

**Como a escolha protege as senhas se o banco de dados vazar?**

A coluna `usuario.senha_hash` guarda só o hash scrypt e o salt de cada usuário, nunca a senha. Quem obtiver uma cópia do banco:

1. **não consegue reverter o hash**: scrypt é uma função de mão única;
2. **não consegue usar tabelas pré-calculadas**: cada senha tem um salt único;
3. **precisa testar senha por senha**, pagando o custo de CPU e de cerca de 32 MiB de memória em cada tentativa, o que torna o ataque lento e caro;
4. **não descobre quem usa a mesma senha**, porque hashes da mesma senha são diferentes.

O que o vazamento **não** impede:

- **Senhas fracas ou muito comuns** (ex.: `123456`) podem ser descobertas mesmo assim, porque o ataque é feito fora do sistema, sem limite de tentativas e freado só pelo custo do scrypt. Por isso, no cadastro (fora do escopo desta issue) vale exigir senhas fortes.
- **Os outros dados continuam expostos**: nome, e-mail e papel ficam legíveis no banco. O hash protege só a senha.

Se um banco com usuários reais vazar, as senhas devem ser tratadas como comprometidas: invalidar os hashes, pedir uma nova senha a todos e avisar as pessoas. Por isso, o banco local (`src/backend/instance/`) fica fora do Git, e os usuários de teste são criados pelo seed, com senhas vindas de variáveis de ambiente.

**Como conferimos que nenhuma senha aparece em texto puro (RN06)?**

Os testes automáticos (`test_auth.py` e `test_auth_complementar.py`) verificam que:

- o banco guarda só o hash scrypt, e cada hash da mesma senha é diferente;
- nenhum arquivo `.py` fora dos testes tem uma senha escrita no código;
- a senha enviada não volta em nenhuma resposta (sucesso, erro `400`, `401` ou `500`);
- a senha enviada não aparece nos logs nem na saída do terminal durante o login.

O código não registra (em log) o corpo da requisição. O servidor de desenvolvimento do Flask registra só o método, o caminho e o status.

### Arquivos envolvidos

| Arquivo | Responsabilidade |
|---------|------------------|
| `src/backend/app.py` | Cria a aplicação Flask, registra as rotas e entrega as telas de `src/frontend/` |
| `src/backend/config.py` | Configurações (conexão com o banco pela `DATABASE_URL`, pasta do front-end, limite de tamanho, `SECRET_KEY` e cookie da sessão) |
| `src/backend/controllers/auth_controller.py` | Controller: rotas `POST /auth/login`, `POST /auth/logout` e `GET /auth/me` |
| `src/backend/controllers/sessao.py` | Cria, lê e apaga a sessão; decorador `login_obrigatorio`; proteção das páginas de cada perfil |
| `src/backend/services/auth_service.py` | Serviço: regras do login (validação dos campos, conferência de senha e perfil) e do usuário da sessão |
| `src/backend/services/security.py` | Serviço: geração e verificação do hash das senhas (scrypt) |
| `src/backend/repositories/usuario_repository.py` | Busca o usuário ativo no banco (por e-mail ou por id) e traduz o papel da conta para o perfil do login |
| `src/backend/models/usuario.py` | Tabela `usuario` (ORM) |
| `src/backend/seeds.py` | Usuários de teste, com as senhas vindas de variáveis de ambiente |
| `src/backend/tests/test_auth.py` | Testes de login válido, inválido e do armazenamento seguro, com um banco SQLite em memória |
| `src/backend/tests/test_auth_complementar.py` | Testes de casos de borda: validação de entrada, mesma resposta nos três motivos de `401`, hash fictício, métodos não aceitos (`405`) e senha fora do código, das respostas, dos logs e da saída do terminal, inclusive em erro interno |
| `src/backend/tests/test_sessao.py` | Testes da sessão: cookie, `lembrar`, `/auth/me`, logout, `login_obrigatorio` e proteção das páginas |
| `src/backend/tests/test_frontend.py` | Testes da entrega das telas pelo Flask |
| `src/frontend/servicos/api.js` | Única porta para a API: monta o JSON, lê a resposta e traduz erros em mensagens |
| `src/frontend/servicos/auth.js` | `login()`, `usuarioLogado()` e `sair()`: chama a API e guarda só a identidade |
| `src/frontend/utils/validacao.js` | Validação do login no navegador, com as mesmas regras do back-end |
| `src/frontend/login/login.js` | Envia o formulário, mostra "Entrando..." e as mensagens, e leva para a home do perfil |
| `src/frontend/componentes/layout-home/layout-home.js` | Botão **Sair** das homes: apaga a identidade guardada |
| `src/frontend/publicador/home.js` e `receptor/home.js` | Mostram o nome de quem entrou na saudação |

### Limitações conhecidas

- Cada pessoa entra em um perfil só: o líder não recebe feedback pela home e o colaborador não publica (ADR-006). O canal de comunicação entre líder e gestor, em que o líder também recebe, fica para depois do MVP.
- O cadastro de usuários existe só na API ([Cadastro de usuários](cadastro-de-usuarios.md), #77); as telas e a aba do administrador estão na #78. Não há recuperação de senha.
- A sessão no back-end está pronta (#42), mas a tela ainda não a usa por completo (#43): o botão **Sair** só apaga a identidade guardada no navegador, sem chamar `POST /auth/logout`, e o login ainda não envia `lembrar`. Até a #43, a sessão dura até fechar o navegador.
- Não dá para derrubar uma sessão específica pelo servidor: um cookie copiado vale até expirar, até a conta ser desativada ou até a `SECRET_KEY` mudar (ADR-009).
- Não há token CSRF; a proteção vem do `SameSite=Lax` e da exigência de JSON nas rotas de escrita (ADR-009).
- As homes continuam com dados de exemplo. Só o nome vem do login.
- O bloqueio após 3 tentativas erradas (CT06 do fluxograma de login) ainda não foi implementado. A coluna `usuario.tentativas_login_falhas` já existe para isso. Sem limite de tentativas, cada requisição custa uma verificação scrypt (cerca de 32 MiB), o que também permite sobrecarregar o servidor com muitas requisições.
- Os erros `413` e `500` voltam com a página HTML padrão do Flask, não em JSON. A tela trata os dois com uma mensagem genérica (`servicos/api.js`).
- As mensagens separadas "Usuário não encontrado" (CT04) e "Senha incorreta" (CT05) do fluxograma foram trocadas por uma única mensagem genérica (RN04). Por isso, a opção "Criar conta" também não é oferecida a partir do erro.
- O scrypt usa os parâmetros padrão do Werkzeug (N = 2¹⁵). A OWASP sugere N = 2¹⁷ para produção. Dá para aumentar mudando o `METODO_HASH` em `services/security.py` (ex.: `scrypt:131072:8:1`), lembrando que isso também aumenta o uso de memória por tentativa (cerca de 128 MiB).

### Rastreabilidade

| Issue | Requisito | Caso de uso |
|-------|-----------|-------------|
| #9 (back-end) | [RF01](../Artefatos_Requisitos/requisitos/Requisitos%20funcionais.md) | UC01 Fazer login |
| #16 (integração com a tela) | [RF01](../Artefatos_Requisitos/requisitos/Requisitos%20funcionais.md) | UC01 Fazer login |
| #6 (tela) | [RF01](../Artefatos_Requisitos/requisitos/Requisitos%20funcionais.md) | UC01 Fazer login |
| #13 (banco de dados) | [RF01](../Artefatos_Requisitos/requisitos/Requisitos%20funcionais.md) | UC01 Fazer login, UC02 Criar conta (tabela `usuario`) |
| #42 (sessão no back-end) | [RF01](../Artefatos_Requisitos/requisitos/Requisitos%20funcionais.md) | UC01 Fazer login (sessão, logout e proteção das rotas) |
| #77 (perfil do administrador) | [RF01](../Artefatos_Requisitos/requisitos/Requisitos%20funcionais.md), [RF02](../Artefatos_Requisitos/requisitos/Requisitos%20funcionais.md) | UC01 Fazer login, UC02 Criar conta |

### Histórico

| Data | Autor(a) | Alteração |
|------|----------|-----------|
| 2026-11-11 | Enzo | Criação da documentação do back-end de login |
| 2026-11-16 | Fernando | Usuários passam a vir do banco de dados (#13): seed, perfil derivado do papel (RN02), usuário desativado não entra (RN14) |
| 2026-11-17 | Enzo | Integração da tela de login com a API (issue #16): como usar pela tela, regras RN08 a RN13, arquivos do front-end, limitações e rastreabilidade com RF01 |
| 2026-11-18 | Fernando | Back-end em camadas com pastas próprias (ADR-008): `auth/` dividido em `controllers/` e `services/`; regra do usuário desativado renumerada de RN08 para RN14 |
| 2026-11-18 | Fernando | Perfil decidido para o MVP (ADR-006): publicador é o líder e receptor é o colaborador. "Quem usa", passo a passo, RN02 e limitações atualizados |
| 2026-11-18 | Fernando | Usuário de Validação (`validacao@exemplo.com`) volta como usuário de teste, agora criado pelo seed (`SEED_SENHA_VALIDACAO`) |
| 2026-12-01 | Fernando | Testes complementares em `src/backend/tests` (issue #28). Incorporada a revisão que estava em `Teste de Doc e Codigo/`: respostas `405` e `500`, nuance da OWASP sobre scrypt e Argon2id, o que o vazamento não impede e como a RN06 é conferida. Removida a menção ao PR #29, já incorporado |
| 2026-12-08 | Fernando | Sessão no back-end (#42, ADR-009): `POST /auth/logout`, `GET /auth/me`, `login_obrigatorio`, proteção das páginas dos perfis e `lembrar`; regras RN15 a RN20, `SECRET_KEY`, limitações e dúvidas comuns atualizadas. Revisão: Paula |
| 2026-12-10 | Paula Silvério de Castro | Perfil `admin` do administrador fixo (#77, ADR-012): RN02, RN19, tabela de respostas, sessão, limitações e rastreabilidade |
