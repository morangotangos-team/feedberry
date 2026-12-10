# Como cadastrar líderes e colaboradores

Guia para o **administrador** cadastrar os líderes e para o **líder** (perfil publicador) cadastrar as pessoas da equipe dele. Issue #78 · requisito RF02 · caso de uso UC02 (Criar conta).

> Os prints foram feitos com dados de exemplo. Os nomes e textos na sua tela serão os da sua empresa.

## Quem cadastra quem

No FeedBerry **ninguém cria a própria conta**: não existe "Criar conta" na tela de login (ADR-012).

| Quem | Entra pelo | Cadastra | Onde |
| --- | --- | --- | --- |
| **Administrador** | Acesso do **administrador** | Os **líderes**, cada um com a sua equipe | Home do administrador → **Cadastrar líder** |
| **Líder** | Acesso do **publicador** | Os **colaboradores** da própria equipe | Menu **Equipe** 👥 |
| **Colaborador** | Acesso do **receptor** | Ninguém | — |

Quem é cadastrado recebe uma **senha inicial**, escolhida por quem cadastrou. Passe essa senha para a pessoa **por um canal seguro**: pessoalmente ou por uma mensagem direta, nunca em um grupo ou por e-mail aberto.

## Parte 1 · Administrador: cadastrar um líder

### Entrar como administrador

1. Abra o FeedBerry e clique na aba **🛡️ Administrador**, no alto do formulário (ou use as setas ← → do teclado quando uma aba estiver selecionada). O título muda para **Acesso do administrador**.
2. Digite o seu e-mail e a sua senha e clique em **Entrar**.
3. Você chega à **home do administrador**.

O passo a passo do login, com as mensagens de erro, está em [Como entrar no FeedBerry](entrar-no-feedberry.md).

![Aba Administrador na tela de login](imagens/cadastrar-usuarios/1-login-administrador.png)

### A home do administrador

A home mostra:

- a saudação, com o botão **Cadastrar líder**;
- o **resumo**: quantos líderes, quantas equipes e quantos colaboradores existem;
- o bloco **Líderes**: nome, e-mail, equipe e quantidade de colaboradores de cada líder, em ordem alfabética. Um líder desativado aparece com o selo **Inativo**.

Enquanto nenhum líder foi cadastrado, o bloco mostra **"Nenhum líder cadastrado ainda"**, com um atalho para o cadastro.

![Home do administrador sem líderes](imagens/cadastrar-usuarios/2-home-do-administrador-vazia.png)

### Passo a passo

1. Clique em **Cadastrar líder** (na saudação, no estado vazio ou no menu 🧑‍💼).
2. Preencha:
   - **Nome**: o nome do líder, como vai aparecer no FeedBerry;
   - **E-mail**: o e-mail com que o líder vai entrar;
   - **Nome da equipe**: a equipe que esse líder vai conduzir (ex.: "Produto");
   - **Senha inicial** e **Confirmar senha**: a mesma senha nos dois campos. Use o olho (👁️) para conferir o que digitou.
3. Clique em **Cadastrar**. Enquanto o FeedBerry cria a conta, o botão mostra **Cadastrando...** e fica desativado, para a conta não ser criada duas vezes.
4. Pronto: você volta para a home com o aviso **"Conta de {nome} criada."**, e o líder aparece no bloco **Líderes**.
5. Passe o e-mail e a senha inicial para o líder por um canal seguro. Ele já pode entrar pelo **Acesso do publicador**.

Mudou de ideia? **Cancelar** volta para a home sem criar nada.

![Formulário de cadastro de líder preenchido](imagens/cadastrar-usuarios/3-cadastrar-lider.png)

![Líder cadastrado: aviso e lista de líderes](imagens/cadastrar-usuarios/6-lider-cadastrado.png)

## Parte 2 · Líder: cadastrar um colaborador

1. Entre pelo **Acesso do publicador** com a conta que o administrador criou para você.
2. No menu, clique em **Equipe** 👥 (na lateral; no celular, na barra de baixo). Se você tentar enviar um feedback antes de ter alguém na equipe, a tela de envio também mostra o botão **Cadastrar colaborador**.
3. A tela tem duas partes: o formulário **Cadastrar colaborador** e, ao lado (no celular, abaixo), a lista **Minha equipe**, com o nome da sua equipe e as pessoas que já estão nela.
4. Preencha **Nome**, **E-mail**, **Senha inicial** e **Confirmar senha**.
5. Clique em **Cadastrar**. O botão mostra **Cadastrando...** enquanto a conta é criada.
6. Pronto: aparece o aviso **"Conta de {nome} criada."**, a pessoa entra na lista **Minha equipe** e o formulário fica vazio para o próximo cadastro.
7. Passe o e-mail e a senha inicial para a pessoa por um canal seguro. Ela entra pelo **Acesso do receptor**.

A partir daí, a pessoa também aparece na lista **Colaborador** da tela [Enviar feedback](enviar-feedback.md).

![Cadastro de colaborador com a lista Minha equipe](imagens/cadastrar-usuarios/7-cadastrar-colaborador.png)

![Colaborador cadastrado: aviso e lista atualizada](imagens/cadastrar-usuarios/8-colaborador-cadastrado.png)

![O colaborador novo já aparece no envio de feedback](imagens/cadastrar-usuarios/9-novo-colaborador-no-envio.png)

## Limites

| Campo | Regra |
| --- | --- |
| Nome | Obrigatório, até 120 caracteres. |
| E-mail | Obrigatório, em formato válido (ex.: `nome@empresa.com`), até 254 caracteres. Cada e-mail só pode ter uma conta. |
| Nome da equipe (só no cadastro de líder) | Obrigatório, até 120 caracteres. |
| Senha inicial | De 8 a 128 caracteres. |
| Confirmar senha | Igual à senha inicial. |

Espaços no começo e no fim do nome, do e-mail e da equipe são ignorados. A senha vale exatamente como foi digitada.

## Mensagens de erro e o que fazer

### Erros no formulário

Aparecem em vermelho, logo abaixo do campo, e o cursor vai sozinho para o primeiro campo com problema. Quando você corrige o campo, a mensagem dele some. Nada é enviado enquanto houver um erro.

![Mensagens de erro junto dos campos](imagens/cadastrar-usuarios/4-erros-de-validacao.png)

| Mensagem | O que fazer |
| --- | --- |
| Preencha o nome. | Escreva o nome da pessoa. |
| O nome pode ter no máximo 120 caracteres. | Encurte o nome (use, por exemplo, nome e sobrenome). |
| Preencha o e-mail. | Escreva o e-mail com que a pessoa vai entrar. |
| E-mail inválido. | Confira se tem `@` e o domínio completo (ex.: `nome@empresa.com`). |
| O e-mail pode ter no máximo 254 caracteres. | Confira o e-mail: ele está longo demais. |
| Preencha o nome da equipe. | Escreva o nome da equipe que o líder vai conduzir. |
| O nome da equipe pode ter no máximo 120 caracteres. | Use um nome mais curto para a equipe. |
| A senha precisa ter pelo menos 8 caracteres. | Escolha uma senha inicial maior. |
| A senha pode ter no máximo 128 caracteres. | Escolha uma senha inicial menor. |
| Repita a senha para confirmar. | Digite a senha inicial de novo em **Confirmar senha**. |
| As senhas não conferem. | Os dois campos estão diferentes. Use o olho (👁️) para conferir e digite de novo. |

### Erros do servidor

Aparecem em vermelho, acima do botão **Cadastrar**. **O nome, o e-mail e a equipe continuam preenchidos**; só a senha e a confirmação são apagadas, por segurança. Corrija o que a mensagem pede, digite a senha de novo e clique em **Cadastrar**.

![Mensagem do servidor acima do botão Cadastrar](imagens/cadastrar-usuarios/5-erro-do-servidor.png)

| Situação | Mensagem (exemplo) | O que fazer |
| --- | --- | --- |
| O e-mail já tem uma conta | A mensagem do servidor, por exemplo "Já existe uma conta com este e-mail." | Confira se a pessoa já foi cadastrada (na lista de líderes ou em **Minha equipe**). Se for outra pessoa, use outro e-mail. |
| O servidor recusou os dados | A mensagem explica o motivo (ex.: e-mail inválido) | Siga o que a mensagem diz. |
| Você não tem permissão | A mensagem do servidor (ex.: só o administrador cadastra líderes) | Confira se entrou pelo acesso certo: **Administrador** para cadastrar líderes, **Publicador** para cadastrar colaboradores. |
| Sem internet ou servidor fora do ar | Não foi possível conectar ao FeedBerry. Verifique sua conexão. | Confira a conexão e tente de novo. |
| Falha inesperada | Não foi possível concluir agora. Tente novamente em instantes. | Espere um pouco e tente de novo. Se continuar, avise quem cuida do FeedBerry. |
| Sessão expirada | Sua sessão expirou. Entre novamente. (na tela de login) | Entre de novo e refaça o cadastro: o que estava digitado não fica salvo. |

### Outras situações

| Situação | O que aparece | O que fazer |
| --- | --- | --- |
| A lista de líderes ou a lista **Minha equipe** não carregou | "Não foi possível carregar os líderes" (ou "a sua equipe") e o motivo | Recarregue a página. O formulário de cadastro continua funcionando. |
| A sua equipe ainda está vazia | "Ninguém na sua equipe ainda", no lugar da lista | Cadastre o primeiro colaborador no formulário ao lado. |
| Você abriu a tela de envio sem ninguém na equipe | "Você ainda não tem colaboradores na sua equipe" e o botão **Cadastrar colaborador** | Clique no botão e cadastre as pessoas da equipe. |
| Abriu uma tela de cadastro sem estar logado (ou com outro perfil) | O FeedBerry leva você para o login (ou para a sua home) | Entre pelo acesso certo. |

![Tela de envio sem colaboradores, com o atalho para cadastrar](imagens/cadastrar-usuarios/10-envio-sem-colaboradores.png)

## Segurança da senha inicial

- A senha só é enviada ao servidor no momento do cadastro: ela não aparece no endereço da página, não fica salva no navegador e não é mostrada depois.
- O navegador pode oferecer para **salvar** ou **gerar** uma senha: isso vale para a conta da outra pessoa. Se você salvar, guarde com o e-mail dela, não com o seu.
- Por enquanto a pessoa continua com a senha inicial: trocar a senha no primeiro acesso e "Esqueci minha senha" ainda não existem.

## Acessibilidade, tema e celular

- Tudo funciona só com o teclado: nas abas do login, use **← →**, **Home** e **End**; nos formulários, **Tab** passa pelos campos e **Enter** envia.
- Os leitores de tela anunciam o nome de cada campo, a regra da senha, o aviso de segurança, as mensagens de erro e o aviso de conta criada.
- As telas funcionam nos temas claro e escuro (botão **🌙 Tema noturno** / **☀️ Tema claro** no alto) e no celular.

![Minha equipe no tema escuro, ainda sem ninguém](imagens/cadastrar-usuarios/11-equipe-vazia-tema-escuro.png)

![Cadastro de colaborador no celular](imagens/cadastrar-usuarios/12-celular.png)

![Home do administrador no celular, no tema escuro](imagens/cadastrar-usuarios/13-home-do-administrador-celular-escuro.png)

## O que ainda não existe

- Editar, desativar ou trocar de equipe um líder ou um colaborador.
- Trocar a senha no primeiro acesso e "Esqueci minha senha".
- Gerar a senha inicial automaticamente.
- Cadastro livre ("Criar conta" no login): por decisão do grupo, ele não vai existir (ADR-012).
