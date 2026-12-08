# ADR-009: Sessão por cookie assinado do Flask

- **Status:** Proposto
- **Data:** 2026-12-08
- **Quem decidiu:** Fernando (autoria), Paula (revisão), no PR de origem
- **Origem:** [#42](https://github.com/morangotangos-team/feedberry/issues/42) (sessão no back-end); usada pela [#43](https://github.com/morangotangos-team/feedberry/issues/43) (front-end da sessão) e pela [#50](https://github.com/morangotangos-team/feedberry/issues/50) (envio de feedback)
- **Relacionados:** [ADR-003](ADR-003-backend-flask-em-camadas.md) e [ADR-008](ADR-008-camadas-do-backend-em-pastas.md) (camadas), [ADR-004](ADR-004-hash-scrypt.md) (senhas), [ADR-005](ADR-005-frontend-servido-pelo-flask.md) (telas na mesma origem da API), [ADR-006](ADR-006-perfil-da-conta.md) (perfil da conta)

## Contexto

Até a #42, o `POST /auth/login` conferia as credenciais e devolvia o usuário em JSON, mas o servidor não guardava que a pessoa tinha entrado. Não havia logout nem forma de saber quem estava logado, e as homes (`/publicador/home.html` e `/receptor/home.html`) abriam para qualquer um que digitasse o endereço. O front-end guardava a identidade no `sessionStorage`/`localStorage`, o que só servia para mostrar o nome na tela.

As próximas APIs (envio de feedback, metas) precisam saber **quem** está fazendo a requisição, e a Parte III da disciplina pede que o documento explique o mecanismo de sessão e de manutenção de estado da aplicação.

Restrições:

- O front-end e a API estão na **mesma origem**, servidos pelo Flask (ADR-005). O navegador manda cookies sem configuração de CORS.
- O grupo prefere não adicionar dependências que não sejam necessárias (como no ADR-004).
- Há um único processo do Flask e nenhum serviço extra (Redis, por exemplo) no ambiente.

## Decisão

Usamos a **sessão padrão do Flask**: um cookie assinado com a `SECRET_KEY` (HMAC, pela biblioteca `itsdangerous`, que já vem com o Flask). O conteúdo do cookie é legível por quem o tem, mas não pode ser alterado sem a chave.

1. **O que vai no cookie:** só o **id do usuário** e o **perfil**. Nunca a senha, o hash ou outros dados pessoais.
2. **A cada requisição protegida, o usuário é lido de novo no banco.** Se a conta foi desativada (`ativo = false`) ou mudou de perfil depois do login, a sessão é apagada e a resposta é 401 (API) ou 302 para `/` (páginas).
3. **Login:** `session.clear()` e só depois grava id e perfil. Um login novo sempre troca a sessão anterior.
4. **"Manter conectado"** (`lembrar: true` no login): sessão permanente, com validade de `PERMANENT_SESSION_LIFETIME` (7 dias, renovada a cada requisição). Sem `lembrar`, o cookie não tem data de validade e some quando o navegador é fechado.
5. **Logout:** `POST /auth/logout` apaga a sessão e responde 204, com ou sem sessão.
6. **Cookie:** `HttpOnly` (o JavaScript da página não lê o cookie), `SameSite=Lax` e `Secure` ligado pela variável `SESSION_COOKIE_SECURE=1` quando houver HTTPS.
7. **`SECRET_KEY`:** vem da variável de ambiente `SECRET_KEY`. Sem ela, o `create_app` gera uma chave aleatória ao subir e avisa no log. Nunca há chave fixa no código nem no repositório.
8. **Proteção:**
   - API: o decorador `login_obrigatorio` (`controllers/sessao.py`) responde 401 em JSON sem sessão e deixa o usuário em `g.usuario` para a rota.
   - Páginas: um `before_request` faz as pastas `/publicador/` e `/receptor/` exigirem a sessão do perfil correspondente. Sem sessão, 302 para `/`; com o perfil errado, 302 para a home do próprio perfil. O resto do front-end (`/`, `/login/`, `/componentes/`, `/estilos/`, `/servicos/`, `/utils/`) continua público.
9. **CSRF:** não há token CSRF no MVP. O `SameSite=Lax` impede que o cookie vá junto em `POST` vindo de outro site, e as rotas de escrita exigem corpo JSON (um formulário HTML de outro site não consegue enviar `application/json` sem passar pelo CORS, que não está liberado).

## Consequências

- **Positivas:**
  - Nenhuma dependência nova e nenhuma tabela nova: o Flask já traz tudo.
  - O servidor não guarda estado de sessão; o cookie leva o estado, e o banco é consultado só para confirmar que a conta ainda vale.
  - Desativar uma conta tira o acesso na próxima requisição, porque o usuário é relido a cada vez.
  - As próximas APIs só precisam do `@login_obrigatorio` e de `g.usuario["id"]`.
- **Negativas:**
  - **Não dá para derrubar uma sessão específica pelo servidor.** Um cookie copiado continua valendo até expirar, até o usuário ser desativado ou até a `SECRET_KEY` mudar (o que derruba **todas** as sessões).
  - O logout apaga o cookie do navegador, mas uma cópia do cookie antigo feita antes continua válida até expirar.
  - Sem `SECRET_KEY` no ambiente, reiniciar o servidor derruba todas as sessões, e mais de um processo do servidor teria chaves diferentes. Em produção a variável é obrigatória na prática.
  - O conteúdo do cookie (id e perfil) é legível, só não é alterável. Por isso nada sensível vai nele.
  - Cada requisição protegida faz uma consulta ao banco (busca por chave primária).
- **A observar:**
  - Se surgir a necessidade de "sair de todos os dispositivos" ou de derrubar sessões pelo servidor, migrar para sessão guardada no servidor (alternativa abaixo) e registrar em um ADR novo.
  - Se o front-end passar a ficar em outra origem, o `SameSite=Lax` e a ausência de token CSRF precisam ser revistos.
  - O bloqueio após tentativas falhas de login (`tentativas_login_falhas`) continua fora deste ADR.

## Alternativas consideradas

| Alternativa | Por que não foi escolhida |
|-------------|---------------------------|
| **Token JWT** no cabeçalho `Authorization` | Exigiria dependência nova (ex.: `PyJWT`) e guardar o token no navegador. No `localStorage` ele fica exposto a qualquer XSS; em cookie, volta a ser uma sessão por cookie com mais trabalho. Também não dá para revogar sem uma lista no servidor. Como front-end e API estão na mesma origem, o cookie resolve com menos código. |
| **Sessão guardada no servidor** (tabela no banco ou `Flask-Session` com Redis) | Permitiria derrubar uma sessão específica e "sair de todos os dispositivos", mas exige tabela nova ou dependência nova, limpeza das sessões vencidas e mais uma consulta por requisição. Para o MVP, reler o usuário a cada requisição já cobre o caso mais importante (conta desativada). |
| **Continuar só com a identidade no `sessionStorage`/`localStorage`** | Não é autenticação: qualquer um escreve o que quiser no armazenamento do navegador, e o servidor não sabe quem está chamando a API. |
| **HTTP Basic Auth** (e-mail e senha em toda requisição) | A senha viajaria em toda requisição, o navegador mostraria a própria janela de login e não haveria logout de verdade. |
