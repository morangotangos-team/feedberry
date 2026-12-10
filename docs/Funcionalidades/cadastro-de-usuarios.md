# Cadastro de usuários

| | |
|---|---|
| **Status** | Em revisão (front-end na #78; API na #77; banco na #76) |
| **Perfis** | Administrador / Publicador (líder) |
| **Issue** | #76 (banco) · #77 (API) · #78 (telas) |
| **Última atualização** | 2026-12-10 |

- **Guia para o usuário:** [Como cadastrar líderes e colaboradores](../Documentacao_De_Usuario/cadastrar-usuarios.md)

---

## 👤 Para o usuário

### O que é

As contas do FeedBerry são criadas por quem está acima na hierarquia, nunca pela própria pessoa (ADR-012): o **administrador** cadastra os **líderes**, cada um com a sua equipe, e cada **líder** cadastra os **colaboradores** da própria equipe. Quem é cadastrado recebe um e-mail e uma senha inicial e já pode entrar.

### Quem usa

- **Administrador**: entra pela aba **Administrador** do login, vê os líderes cadastrados na home e cadastra novos líderes, com o nome da equipe de cada um.
- **Líder** (perfil publicador): pelo item **Equipe** 👥 do menu, cadastra os colaboradores e vê a lista **Minha equipe**. Os colaboradores cadastrados passam a aparecer no envio de feedback.
- **Colaborador** (perfil receptor): não cadastra ninguém. Entra pelo **Acesso do receptor** com o e-mail e a senha inicial que o líder passou.

### Como usar

**Administrador: cadastrar um líder**

1. No login, clique na aba **Administrador**, entre com o seu e-mail e a sua senha.
2. Na home, clique em **Cadastrar líder**.
3. Preencha **Nome**, **E-mail**, **Nome da equipe**, **Senha inicial** e **Confirmar senha**.
4. Clique em **Cadastrar**. Você volta para a home com o aviso "Conta de {nome} criada." e o líder aparece no bloco **Líderes**.
5. Passe o e-mail e a senha inicial para o líder por um canal seguro. Ele entra pelo **Acesso do publicador**.

**Líder: cadastrar um colaborador**

1. Entre pelo **Acesso do publicador** e clique em **Equipe** 👥 no menu.
2. Preencha **Nome**, **E-mail**, **Senha inicial** e **Confirmar senha**.
3. Clique em **Cadastrar**. Aparece o aviso "Conta de {nome} criada.", a pessoa entra na lista **Minha equipe** e o formulário fica vazio para o próximo cadastro.
4. Passe o e-mail e a senha inicial para a pessoa por um canal seguro. Ela entra pelo **Acesso do receptor** e já aparece na lista de destinatários do envio de feedback.

### Telas

| Tela | O que aparece |
|------|---------------|
| Login, aba Administrador | Terceira aba, ao lado de Publicador e Receptor, com o título "Acesso do administrador" |
| Home do administrador | Saudação com **Cadastrar líder**, resumo (líderes, equipes, colaboradores) e o bloco **Líderes** (nome, e-mail, equipe e quantidade de colaboradores); sem líderes, "Nenhum líder cadastrado ainda" com o atalho para o cadastro |
| Cadastrar líder | Nome, E-mail, Nome da equipe, Senha inicial, Confirmar senha, o aviso sobre a senha inicial, **Cadastrar** e **Cancelar** |
| Minha equipe (líder) | O formulário Cadastrar colaborador (sem o nome da equipe) e, ao lado ou abaixo no celular, a lista **Minha equipe** |
| Envio de feedback sem colaboradores | "Você ainda não tem colaboradores na sua equipe" com o botão **Cadastrar colaborador** |

![Home do administrador com os líderes](../Documentacao_De_Usuario/imagens/cadastrar-usuarios/6-lider-cadastrado.png)

![Cadastro de líder](../Documentacao_De_Usuario/imagens/cadastrar-usuarios/3-cadastrar-lider.png)

![Minha equipe: cadastro de colaborador e lista](../Documentacao_De_Usuario/imagens/cadastrar-usuarios/8-colaborador-cadastrado.png)

### Dúvidas comuns

| Situação | O que fazer |
|----------|-------------|
| Não acho "Criar conta" no login | Não existe cadastro livre. Peça a conta ao administrador (líder) ou ao seu líder (colaborador). |
| "As senhas não conferem." | **Senha inicial** e **Confirmar senha** estão diferentes. Use o olho (👁️) para conferir. |
| A mensagem do servidor diz que o e-mail já tem conta | A pessoa já foi cadastrada, ou o e-mail está errado. Confira a lista de líderes ou **Minha equipe**. O nome e o e-mail continuam no formulário; só as senhas são apagadas. |
| Cadastrei o colaborador, mas ele não aparece no envio de feedback | Recarregue a tela de envio. A lista de destinatários é carregada quando a tela abre. |
| Quero editar ou desativar uma conta | Ainda não existe. Fica para outra issue. |

Todas as mensagens de erro, com o que fazer em cada uma, estão no [guia do usuário](../Documentacao_De_Usuario/cadastrar-usuarios.md#mensagens-de-erro-e-o-que-fazer).

---

## ⚙️ Funcionamento

> Esta parte descreve o **front-end** (#78). As regras do banco e da API (validação no servidor, hash da senha, quem pode chamar cada rota) ficam com a #76 e a #77.

### Objetivo

Cobrir o RF02 (UC02 Criar conta), que até aqui só existia pelo `seeds.py`, seguindo a hierarquia administrador → líder → colaborador decidida no ADR-012.

### Contrato com o back-end (#77)

| Método e rota | Uso | Resposta |
|---|---|---|
| `POST /auth/login` com `perfil: "admin"` | Aba Administrador do login | Mesmo formato do login atual, com `perfil: "admin"` |
| `GET /usuarios/lideres` | Home do administrador | 200 `{sucesso, lideres: [{id, nome, email, ativo, equipe: {id, nome}, total_colaboradores}]}` |
| `POST /usuarios/lideres` `{nome, email, senha, equipe}` | Cadastrar líder | 201 `{sucesso, usuario}` · 400/409 `{sucesso: false, mensagem}` · 401 · 403 |
| `GET /usuarios/colaboradores` | Lista "Minha equipe" | 200 `{sucesso, equipe: {id, nome}, colaboradores: [{id, nome, email, ativo, criado_em}]}` |
| `POST /usuarios/colaboradores` `{nome, email, senha}` | Cadastrar colaborador | 201 `{sucesso, usuario}` · 400/409 `{sucesso: false, mensagem}` · 401 · 403 |

### Regras de negócio (front-end)

| # | Regra |
|---|-------|
| RN01 | Não há cadastro livre: o login não tem "Criar conta" (ADR-012). |
| RN02 | O login tem a aba **Administrador**, no mesmo `tablist` das outras (setas, Home e End). Com `perfil = "admin"`, o login leva para `admin/home.html`. |
| RN03 | As páginas novas (`admin/home.html`, `admin/cadastrar-lider.html` e `publicador/cadastrar-colaborador.html`) têm a mesma proteção das homes (#43): sem sessão vão para o login; com outro perfil, para a home do perfil. |
| RN04 | Validação no navegador com as regras do back-end: nome de 1 a 120 caracteres; e-mail válido com até 254; senha de 8 a 128; nome da equipe de 1 a 120; e a confirmação igual à senha ("As senhas não conferem."). Nome, e-mail e equipe são lidos sem espaços nas pontas; a senha, como foi digitada. |
| RN05 | Cada erro aparece junto do campo (`aria-invalid` e `aria-describedby`) e o foco vai para o primeiro campo com erro. Nada é enviado enquanto houver erro. |
| RN06 | Enquanto envia, o botão fica desativado com "Cadastrando...": vários cliques geram uma requisição só. Depois do 201 o botão continua desativado até a tela voltar para a home (admin) ou limpar o formulário (líder). |
| RN07 | Erro da API (400, 409 e os demais, menos 401): a `mensagem` aparece em `role="alert"` acima do botão; nome, e-mail e equipe continuam; só a senha e a confirmação são limpas. 401 leva para o login com "Sua sessão expirou" (`servicos/api.js`). |
| RN08 | Sucesso: o administrador volta para a home com o toast "Conta de {nome} criada."; o líder fica na tela, com o toast, o formulário vazio e a lista **Minha equipe** atualizada. |
| RN09 | A senha nunca vai para a URL (os formulários usam `method="post"`, como o login na #36), para o `localStorage`, para o `sessionStorage` nem para o console. Os campos de senha usam `autocomplete="new-password"` e o botão de mostrar/ocultar do login. O único dado guardado é o texto do aviso para a home, no `sessionStorage`. |
| RN10 | Todo texto vindo da API passa por `escaparHtml` (`utils/escapar-html.js`). Toda chamada passa por `servicos/api.js` (por `servicos/usuarios.js`). |
| RN11 | `publicador/` não importa de `admin/` nem de `receptor/`, e `admin/` não importa das pastas dos outros perfis. O que é igual nas duas telas de cadastro está no componente `formulario-cadastro`. |
| RN12 | As telas funcionam no teclado e com leitor de tela (RNF06), nos temas claro e escuro e no celular (RNF05). Em "Minha equipe", a lista fica ao lado do formulário em telas largas e abaixo dele em telas de até 1080 px. |

### Arquivos envolvidos

| Arquivo | Responsabilidade |
|---------|------------------|
| `src/frontend/index.html`, `login/login.js`, `login/login.css` | Aba e formulário do administrador; redirecionamento para `admin/home.html` |
| `src/frontend/servicos/usuarios.js` | `listarLideres()`, `cadastrarLider()`, `listarColaboradores()` e `cadastrarColaborador()`, por `servicos/api.js` |
| `src/frontend/admin/home.html`, `home.js`, `home.css` | Home do administrador: saudação, resumo e bloco **Líderes** |
| `src/frontend/admin/cadastrar-lider.html`, `.js`, `.css` | Formulário de cadastro de líder |
| `src/frontend/publicador/cadastrar-colaborador.html`, `.js`, `.css` | Formulário de cadastro de colaborador e lista **Minha equipe** |
| `src/frontend/publicador/home.js`, `enviar-feedback.js` | Item **Equipe** no menu; atalho **Cadastrar colaborador** no estado vazio dos destinatários |
| `src/frontend/componentes/formulario-cadastro/` | Comportamento comum aos dois formulários (validação, erros, envio, senha) |
| `src/frontend/utils/validacao.js` | `validarCadastro()` e `LIMITES_CADASTRO`, iguais ao back-end |
| `src/frontend/utils/mostrar-senha.js` | Botão de mostrar/ocultar a senha (login e cadastros) |
| `src/backend/tests/test_frontend.py` | Testes das páginas novas (POST, `new-password`, limites, proteção, imports, `escaparHtml`) |

### Limitações conhecidas

- O servidor só protege as pastas `publicador/` e `receptor/` (#42). A pasta `admin/` precisa entrar em `PASTAS_DOS_PERFIS` (`src/backend/controllers/sessao.py`) na #77; até lá, a proteção das páginas do administrador é só a do front-end (RN03), e as rotas da API continuam exigindo o perfil.
- Não dá para editar, desativar ou trocar de equipe um líder ou colaborador, nem trocar a senha no primeiro acesso, "Esqueci minha senha" ou gerar a senha inicial automaticamente.
- A tela "Minha equipe" mostra o selo **Inativo** quando a API devolve `ativo: false`, mas ainda não há como desativar uma conta pela interface.

### Rastreabilidade

| Issue | Requisito | Caso de uso |
|-------|-----------|-------------|
| #78 (telas) · relacionadas: #76 (banco), #77 (API), #43 (sessão no front), #52 (envio de feedback), #6 e #36 (login) | [RF02](../Artefatos_Requisitos/requisitos/Requisitos%20funcionais.md) · RNF05, RNF06 | UC02 Criar conta |

### Histórico

| Data | Autor(a) | Alteração |
|------|----------|-----------|
| 2026-12-10 | Aimê | Parte **Para o usuário** e funcionamento do front-end (issue #78) |
