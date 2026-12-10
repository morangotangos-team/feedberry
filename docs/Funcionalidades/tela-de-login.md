# Tela de login

| | |
|---|---|
| **Status** | Em revisão (integrada à API de login na #16) |
| **Perfis** | Publicador / Receptor / Administrador |
| **Issue** | #6 · #16 (integração com a API) · #36 (envio por POST) · #78 (aba Administrador) |
| **Última atualização** | 2026-12-10 |

---

## 👤 Para o usuário

### O que é

A tela de login é a porta de entrada do FeedBerry. Nela a pessoa escolhe o tipo de acesso (publicador, receptor ou administrador), digita o e-mail e a senha e clica em **Entrar**.

- **Guia para o usuário:** [Como entrar no FeedBerry](../Documentacao_De_Usuario/entrar-no-feedberry.md)

### Quem usa

- **Líder**, pelo acesso do **publicador**: entra para escrever e enviar feedbacks para o time.
- **Colaborador**, pelo acesso do **receptor**: entra para ler os feedbacks que recebeu e acompanhar as suas metas.
- **Administrador**, pelo acesso do **administrador** (#78): entra para cadastrar os líderes e as equipes ([guia](../Documentacao_De_Usuario/cadastrar-usuarios.md)).

### Como usar

1. Abra o FeedBerry. A tela começa no **Acesso do publicador**.
2. Se você for colaborador, clique na aba **Receptor**, no alto do formulário. O título muda para **Acesso do receptor**. Se você for o administrador, clique na aba **Administrador** (título **Acesso do administrador**).
3. Digite o seu e-mail.
4. Digite a sua senha. Para conferir o que digitou, clique no olho (👁️) ao lado do campo; clique de novo para esconder.
5. Clique em **Entrar**. Se os dados conferirem, você vai para a home do seu perfil. O passo a passo completo, com "Manter conectado" e **Sair**, está em [Login](login.md).

O botão **🌙 Tema noturno**, no canto superior direito, troca entre o tema claro e o escuro. A escolha fica lembrada no navegador.

### Telas

| Tela | O que aparece |
|------|---------------|
| Acesso do publicador | Abas **Publicador** (selecionada) e **Receptor**, título "Acesso do publicador", campos de e-mail e senha, "Manter conectado", "Esqueci minha senha" e o botão **Entrar** |
| Acesso do receptor | Os mesmos campos, com a aba **Receptor** selecionada e o título "Acesso do receptor" |
| Acesso do administrador | Os mesmos campos, com a aba **Administrador** selecionada e o título "Acesso do administrador" (#78) |
| Mensagem de erro | O campo com problema fica com a borda destacada e a mensagem aparece logo abaixo da senha |
| Celular | A identidade visual (logo, morango e frase) vai para o topo e o formulário ocupa a largura da tela |

![Acesso do publicador](imagens/login/tela-login-publicador.png)

![Acesso do receptor](imagens/login/tela-login-receptor.png)

![Acesso do administrador](../Documentacao_De_Usuario/imagens/cadastrar-usuarios/1-login-administrador.png)

![Mensagem de erro no celular](imagens/login/tela-login-celular-erro.png)

### Dúvidas comuns

| Situação | O que fazer |
|----------|-------------|
| "Preencha e-mail e senha." | O e-mail ou a senha ficou em branco. Preencha os dois e tente de novo. |
| "E-mail inválido." | O e-mail está sem `@` ou sem domínio (ex.: `maria.com`). Confira o que foi digitado. |
| "E-mail ou senha inválidos." | Os dados não conferem, ou você está na aba do outro perfil. As demais mensagens vindas do servidor estão em [Login](login.md). |
| "Recuperação de senha em breve" | O link **Esqueci minha senha** ainda é só visual. |
| Não sei qual aba escolher | Líder usa **Publicador**; colaborador usa **Receptor**; o administrador usa **Administrador**. |
| Não sei em qual acesso estou | Veja a aba destacada e o título do formulário ("Acesso do publicador", "Acesso do receptor" ou "Acesso do administrador"). |
| Não tenho conta e não acho "Criar conta" | Não existe cadastro livre (ADR-012): o administrador cria as contas dos líderes, e cada líder cria as dos colaboradores. Peça a sua conta a quem cuida do FeedBerry ou ao seu líder. |
| Cliquei em **Entrar** e nada aconteceu (ou apareceu "Method Not Allowed") | A tela foi aberta pelo arquivo `index.html` (endereço começando com `file:///`) ou o JavaScript não carregou. Abra a tela por http://127.0.0.1:5000/, com o `python app.py` rodando em `src/backend/`. Aberta pelo arquivo, o botão **Entrar** não funciona. |

---

## ⚙️ Funcionamento

### Objetivo

Dar ao publicador, ao receptor e ao administrador uma entrada clara e separada no FeedBerry, com a identidade visual do projeto, e barrar no navegador os erros de preenchimento mais comuns antes de qualquer envio.

A tela foi feita em HTML, CSS e JavaScript (#6) e, na #16, foi ligada à API de login: ela envia as credenciais para `POST /auth/login` e leva a pessoa para a home do perfil. As regras do back-end e da integração estão em [Login](login.md).

### Como rodar e testar

Com a API (login real), a partir de `src/backend/`:

```bash
python app.py
```

| Tela | Endereço |
|------|----------|
| Acesso do publicador | http://127.0.0.1:5000/ |
| Acesso do receptor | http://127.0.0.1:5000/#receptor |
| Acesso do administrador | http://127.0.0.1:5000/#admin |

Só as telas, sem API (o **Entrar** mostra erro de conexão), dentro de `src/frontend/`: `python -m http.server` e abra http://localhost:8000/. Os módulos ES não funcionam abrindo o HTML direto do disco (`file://`).

### Regras de negócio

| # | Regra |
|---|-------|
| RN01 | Há três acessos, publicador, receptor e administrador (#78), cada um com o seu formulário e o seu título. A tela abre no publicador. O login do administrador envia `perfil: "admin"` e, no sucesso, leva para `admin/home.html`. |
| RN02 | A troca entre os acessos é feita pelas abas, por clique ou pelo teclado (setas, Home e End). O acesso escolhido vai para o endereço (`#publicador`, `#receptor` ou `#admin`), o que permite abrir a tela direto em um deles. |
| RN03 | O título da aba do navegador acompanha o acesso selecionado. |
| RN04 | O e-mail é obrigatório e precisa ter formato válido, com a mesma regra do back-end. Espaços nas pontas são ignorados. |
| RN05 | A senha é obrigatória. Não há tamanho mínimo no login (essa é uma regra de cadastro). |
| RN06 | A validação mostra **um erro por vez**, na ordem e-mail → senha. O campo com erro recebe o foco e é marcado com `aria-invalid`. A mensagem some quando a pessoa volta a digitar. |
| RN07 | A senha começa oculta. O botão do olho mostra ou oculta a senha e atualiza o seu rótulo para leitores de tela. |
| RN08 | "Esqueci minha senha" é só visual: mostra o aviso "Recuperação de senha em breve". |
| RN09 | Com os campos válidos, a tela envia as credenciais para a API e segue as regras RN08 a RN13 de [Login](login.md). A senha nunca é guardada. |
| RN10 | Cores e fontes vêm de `estilos/tokens.css`. A tela funciona nos temas claro e escuro. |
| RN11 | Abaixo de 820 px de largura o layout passa de duas colunas para uma. |
| RN12 | Os três formulários são enviados por POST (`method="post"`), para a senha nunca aparecer na URL, mesmo se o JavaScript falhar. Sem JS, o navegador envia os dados no corpo da requisição para o próprio endereço da tela, e o Flask responde 405 sem expor nada; o caminho normal continua sendo o envio pela API (RN09). |

### Arquivos envolvidos

| Arquivo | Responsabilidade |
|---------|------------------|
| `src/frontend/index.html` | Estrutura da tela: identidade visual, abas e os três formulários |
| `src/frontend/login/login.css` | Layout da tela, abas, formulário e ajuste para celular |
| `src/frontend/login/login.js` | Troca de abas, mostrar/ocultar senha, validação, envio para a API e redirecionamento |
| `src/frontend/utils/validacao.js` | Regras de validação do login, iguais às do back-end |
| `src/frontend/utils/mostrar-senha.js` | Botão de mostrar/ocultar a senha, o mesmo dos formulários de cadastro (#78) |
| `src/frontend/servicos/` | Chamada à API e identidade de quem entrou (detalhes em [Login](login.md)) |
| `src/frontend/estilos/tokens.css` e `base.css` | Cores, fontes, temas e estilos gerais (botões, tipografia) |
| `src/frontend/componentes/berry/` | Ilustração do morango |
| `src/frontend/componentes/cabecalho/` | Marca (logo) do FeedBerry |
| `src/frontend/componentes/toast/` | Aviso temporário usado em "Esqueci minha senha" |
| `src/frontend/utils/tema.js` e `tema-inicial.js` | Tema claro/escuro e a escolha lembrada no navegador |

### Limitações conhecidas

- A sessão no back-end já existe (#42) e protege as homes, mas a tela ainda não envia `lembrar`: até a #43, "Manter conectado" só lembra quem entrou no navegador, e a sessão do servidor acaba ao fechar o navegador (ver [Login](login.md)).
- "Esqueci minha senha" não recupera a senha.
- O back-end responde a e-mail inexistente e a senha errada com uma mensagem só ("E-mail ou senha inválidos."). As mensagens "Usuário não encontrado" (CT04) e "Senha incorreta" (CT05) do fluxograma não serão usadas.
- **Não há link "Criar conta" (UC02), e não vai haver:** o grupo decidiu que não existe cadastro livre (ADR-012). O administrador cadastra os líderes e cada líder cadastra os colaboradores, em telas próprias (#78, [guia](../Documentacao_De_Usuario/cadastrar-usuarios.md)).
- Não há bloqueio após 3 tentativas erradas (CT06).
- Em telas com menos de 400 px de largura, as três abas aparecem sem o ícone, para caberem na linha.
- As fontes são carregadas do Google Fonts. Sem internet, a tela usa as fontes do sistema.
- A documentação do back-end e da integração fica em [Login](login.md). Este documento continua cuidando só da tela.
- Os prints acima são de antes da integração: ainda mostram a dica "Protótipo" e o placeholder "Mínimo de 6 caracteres", que saíram da tela. Os arquivos ficam em `docs/Funcionalidad/imagens/login/`, pasta com nome errado (#26).

### Rastreabilidade

| Issue | Requisito | Caso de uso |
|-------|-----------|-------------|
| #6 (tela) · relacionadas: #9 (back-end), #16 (integração), #78 (aba Administrador) | [RF01](../Artefatos_Requisitos/requisitos/Requisitos%20funcionais.md) · RNF05, RNF06 | UC01 Fazer login · fluxograma de login (CT01 a CT05) |

### Histórico

| Data | Autor(a) | Alteração |
|------|----------|-----------|
| 2026-11-13 | Paula Silvério de Castro | Criação da documentação da tela de login (o código entrou pelos PRs #14 e #21) |
| 2026-11-16 | Paula Silvério de Castro | Rastreabilidade: requisito "A definir" trocado por RF01 (issue #24) |
| 2026-11-17 | Enzo | Integração com a API (issue #16): status, passo a passo, mensagens, como rodar, RN04, RN05, RN09, arquivos e limitações |
| 2026-11-18 | Fernando | "Quem usa", passo a passo e dúvidas comuns: líder entra como publicador e colaborador como receptor (ADR-006) |
| 2026-11-18 | Paula Silvério de Castro | Formulários enviados por POST para a senha não ir para a URL (issue #36): RN12 e dúvida comum sobre abrir a tela pelo arquivo |
| 2026-12-10 | Aimê | Aba **Administrador** (issue #78): perfis, passo a passo, telas, RN01, RN02, RN12, arquivos, observação sobre "Criar conta" (ADR-012) e guia [Como entrar no FeedBerry](../Documentacao_De_Usuario/entrar-no-feedberry.md) |
