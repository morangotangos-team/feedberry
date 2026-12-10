# Matriz de rastreabilidade

Última atividade da **2ª etapa** do [Processo de levantamento de requisitos](../../Processos_De_Requisitos/Processo%20de%20levantamento%20de%20requisitos.md). Liga cada requisito à sua origem (artefato de levantamento), ao caso de uso, à issue, ao documento, ao código e à situação atual.

| | |
|---|---|
| **Issue** | [#24](https://github.com/morangotangos-team/feedberry/issues/24) · [#31](https://github.com/morangotangos-team/feedberry/issues/31) · [#38](https://github.com/morangotangos-team/feedberry/issues/38) |
| **Requisitos** | [Requisitos funcionais](../requisitos/Requisitos%20funcionais.md) · [Requisitos não funcionais](../requisitos/Requisitos%20nao%20funcionais.md) |
| **Casos de uso** | [Análise dos artefatos](../analise/Analise%20dos%20artefatos.md) (UC01 a UC14) |
| **Base** | Branch `develop` em 2026-12-08 (depois do merge dos PRs [#12](https://github.com/morangotangos-team/feedberry/pull/12), [#29](https://github.com/morangotangos-team/feedberry/pull/29), [#30](https://github.com/morangotangos-team/feedberry/pull/30), [#35](https://github.com/morangotangos-team/feedberry/pull/35), [#37](https://github.com/morangotangos-team/feedberry/pull/37) e [#55](https://github.com/morangotangos-team/feedberry/pull/55)) |
| **Última atualização** | 2026-12-09 |

> ⚠️ As prioridades e os requisitos saem como **proposta**: ainda não foram validados com o cliente.

## 1. Como ler

**Fontes** (códigos da [análise dos artefatos](../analise/Analise%20dos%20artefatos.md)):

| Código | Artefato |
|--------|----------|
| **Q1-x** | Formulário 1 (líderes), pergunta da coluna x |
| **Q2-x** | Formulário 2 (colaboradores), pergunta da coluna x |
| **FL** | Fluxograma da página de login (CT01 a CT06) |
| **E1-n** | Entrevista com o líder, pergunta n da transcrição (`entrevista/Entrevista com Lider/Entrevista-lider_transcricao.md`) |
| **E2** | Gravação da reunião, ainda sem transcrição (não usada) |
| **DE** | Decisão da equipe (sem origem nos artefatos de levantamento) |

**Situação:**

| Símbolo | Significado |
|---------|-------------|
| ✅ Atendido | Funciona de ponta a ponta na `develop` |
| 🟡 Parcial | Existe só uma parte (tela com dados de exemplo, modelo de dados ou back-end sem integração) |
| 🔵 Em revisão | O que existe está em PR aberto, ainda fora da `develop` (nenhum item na `develop` em 2026-12-08) |
| ⛔ Sem issue | Nenhuma issue cobre a implementação |

Todos os caminhos de código citados estão na `develop` em 2026-12-08 (PRs #12, #29, #30, #35, #37 e #55 já integrados).

## 2. Requisitos funcionais

| Requisito | Caso de uso | Fonte | Issue | Documento | Código | Situação |
|-----------|-------------|-------|-------|-----------|--------|----------|
| **RF01** Fazer login com e-mail e senha | UC01 | FL (CT01–CT05) | [#6](https://github.com/morangotangos-team/feedberry/issues/6) (tela, fechada) · [#9](https://github.com/morangotangos-team/feedberry/issues/9) (back-end) · [#16](https://github.com/morangotangos-team/feedberry/issues/16) (integração) · [#13](https://github.com/morangotangos-team/feedberry/issues/13) (banco) · [#42](https://github.com/morangotangos-team/feedberry/issues/42) (sessão no back-end) · [#43](https://github.com/morangotangos-team/feedberry/issues/43) (sessão no front-end) | [tela-de-login.md](../../Funcionalidades/tela-de-login.md) · [login.md](../../Funcionalidades/login.md) · [ADR-009](../../Arquitetura/ADRs/ADR-009-sessao-por-cookie-assinado.md) | `src/frontend/index.html`, `src/frontend/login/` · `src/backend/controllers/auth_controller.py`, `src/backend/controllers/sessao.py`, `src/backend/services/auth_service.py`, `src/backend/repositories/usuario_repository.py`, `src/backend/models/usuario.py` | 🟡 Parcial: login integrado; sessão, logout, `GET /auth/me` e proteção das homes no back-end prontos (#42, PR #55); falta a tela usar a sessão (#43) |
| **RF02** Criar conta | UC02 | FL (CT04) · DE ([ADR-012](../../Arquitetura/ADRs/ADR-012-administrador-fixo-e-cadastro-de-contas.md)) | [#76](https://github.com/morangotangos-team/feedberry/issues/76) (banco) · [#77](https://github.com/morangotangos-team/feedberry/issues/77) (API) · [#78](https://github.com/morangotangos-team/feedberry/issues/78) (telas) | [cadastro-de-usuarios.md](../../Funcionalidades/cadastro-de-usuarios.md) · [ADR-012](../../Arquitetura/ADRs/ADR-012-administrador-fixo-e-cadastro-de-contas.md) | `src/backend/models/usuario.py`, `src/backend/comandos.py` · `src/backend/controllers/usuario_controller.py`, `src/backend/services/usuario_service.py`, `src/backend/repositories/usuario_repository.py` | 🟡 Parcial: banco (#76) e API (#77) 🔵 em revisão; faltam as telas (#78). Sem cadastro livre: administrador → líder → colaborador |
| **RF03** Enviar feedback ao colaborador | UC03 | Q1-F, Q1-G, Q1-L · E1-6, E1-11 | [#15](https://github.com/morangotangos-team/feedberry/issues/15) (home, fechada) · [#13](https://github.com/morangotangos-team/feedberry/issues/13) · [#50](https://github.com/morangotangos-team/feedberry/issues/50) (API) · [#52](https://github.com/morangotangos-team/feedberry/issues/52) (tela) | [home-publicador.md](../../Funcionalidades/home-publicador.md) · [envio-de-feedback.md](../../Funcionalidades/envio-de-feedback.md) | Botão **Enviar feedback** em `src/frontend/publicador/home.html` (sem tela de envio) · `src/backend/models/feedback.py` · `src/backend/controllers/feedback_controller.py`, `src/backend/services/feedback_service.py`, `src/backend/repositories/feedback_repository.py` | 🟡 Parcial: API de envio 🔵 em revisão (#50); falta a tela de envio (#52) |
| **RF04** Registrar pontos de melhoria no feedback | UC04 | Q1-M, Q2-L · E1-12 | [#15](https://github.com/morangotangos-team/feedberry/issues/15) · [#13](https://github.com/morangotangos-team/feedberry/issues/13) · [#50](https://github.com/morangotangos-team/feedberry/issues/50) (registro na API) | [home-publicador.md](../../Funcionalidades/home-publicador.md) · [envio-de-feedback.md](../../Funcionalidades/envio-de-feedback.md) | `src/frontend/componentes/card-meta-ponto/` (exibição) · `src/backend/models/ponto_melhoria.py` · `src/backend/services/feedback_service.py` (1 a 10 pontos, status `ABERTO`) | 🟡 Parcial: registro junto com o feedback 🔵 em revisão (#50); exibição com dados de exemplo; atualização de status ⛔ sem issue |
| **RF05** Definir metas de desenvolvimento | UC05 | Q1-K, Q2-I, Q2-K, Q2-M · E1-11, E1-12 | [#13](https://github.com/morangotangos-team/feedberry/issues/13) | [home-receptor.md](../../Funcionalidades/home-receptor.md) (só exibição) | `src/backend/models/meta_desenvolvimento.py` | 🟡 Parcial (só o modelo); tela de cadastro ⛔ sem issue |
| **RF06** Agendar retorno / lembrete de acompanhamento | UC06 | Q1-K, Q1-L, Q1-M, Q2-M · E1-7, E1-10 | [#15](https://github.com/morangotangos-team/feedberry/issues/15) · [#13](https://github.com/morangotangos-team/feedberry/issues/13) | [home-publicador.md](../../Funcionalidades/home-publicador.md) | Botão **Agendar retorno** em `src/frontend/publicador/` (mostra só um aviso) · `src/backend/models/lembrete.py` | 🟡 Parcial: botão sem fluxo; agendamento ⛔ sem issue |
| **RF07** Acompanhar evolução da equipe | UC07 | Q1-I, Q1-L, Q1-M · E1-1, E1-7 | [#15](https://github.com/morangotangos-team/feedberry/issues/15) · [#13](https://github.com/morangotangos-team/feedberry/issues/13) | [home-publicador.md](../../Funcionalidades/home-publicador.md) | `src/frontend/componentes/card-resumo/`, `card-meta-ponto/` · `src/backend/models/equipe.py`, `ponto_melhoria.py` | 🟡 Parcial: resumo com dados de exemplo; tela de acompanhamento ⛔ sem issue |
| **RF08** Gerar relatórios | UC08 | Q1-K, Q2-K | — | Citado como fora do escopo nas duas homes | — (será consulta sobre as tabelas do PR #30) | ⛔ Sem issue |
| **RF09** Visualizar feedbacks recebidos | UC09 | Q2-F, Q2-G | [#15](https://github.com/morangotangos-team/feedberry/issues/15) · [#13](https://github.com/morangotangos-team/feedberry/issues/13) · [#51](https://github.com/morangotangos-team/feedberry/issues/51) (API) · [#53](https://github.com/morangotangos-team/feedberry/issues/53) (tela) | [home-receptor.md](../../Funcionalidades/home-receptor.md) · [envio-de-feedback.md](../../Funcionalidades/envio-de-feedback.md) | `src/frontend/receptor/`, `src/frontend/componentes/card-feedback/` · `src/backend/models/feedback.py` · `GET /feedbacks/recebidos` em `src/backend/controllers/feedback_controller.py`, `src/backend/services/feedback_service.py`, `src/backend/repositories/feedback_repository.py` | 🟡 Parcial: API 🔵 em revisão (#51); a tela ainda usa dados de exemplo (#53) |
| **RF10** Consultar histórico de feedbacks | UC10 | Q1-H, Q1-K (4/4), Q2-H, Q2-K, Q2-L, Q2-M · E1-6, E1-8, E1-11, E1-12 | [#15](https://github.com/morangotangos-team/feedberry/issues/15) · [#13](https://github.com/morangotangos-team/feedberry/issues/13) | [home-publicador.md](../../Funcionalidades/home-publicador.md) · [home-receptor.md](../../Funcionalidades/home-receptor.md) | Blocos "recentes" (últimos 4) e link "Ver todos" nas duas homes · índice de histórico em `src/backend/models/feedback.py` | 🟡 Parcial: só os 4 mais recentes; tela de histórico completo ⛔ sem issue |
| **RF11** Acompanhar metas e evolução pessoal | UC11 | Q2-I, Q2-L, Q2-M | [#15](https://github.com/morangotangos-team/feedberry/issues/15) · [#13](https://github.com/morangotangos-team/feedberry/issues/13) | [home-receptor.md](../../Funcionalidades/home-receptor.md) | Bloco "Minhas metas" em `src/frontend/receptor/`, `componentes/card-meta-ponto/` · `src/backend/models/meta_desenvolvimento.py` | 🟡 Parcial: exibição com dados de exemplo |
| **RF12** Enviar feedback ao líder | UC12 | Q2-J | [#13](https://github.com/morangotangos-team/feedberry/issues/13) | [home-publicador.md](../../Funcionalidades/home-publicador.md) (cita UC12 no botão **Enviar feedback**) | Tipo `COLABORADOR_PARA_LIDER` em `src/backend/models/enums.py` · `EnvioColaboradorParaLider` em `src/backend/services/estrategias_envio.py` ([ADR-011](../../Arquitetura/ADRs/ADR-011-strategy-no-envio-de-feedback.md)) | 🟡 Parcial: estratégia de envio pronta no service (ADR-011), mas fora da API no MVP (o receptor recebe 403); tela ⛔ sem issue. Ver pendência 3 da seção 6 |
| **RF13** Enviar feedback anônimo | UC13 | Q2-K (2), Q2-L | [#15](https://github.com/morangotangos-team/feedberry/issues/15) · [#13](https://github.com/morangotangos-team/feedberry/issues/13) | [home-receptor.md](../../Funcionalidades/home-receptor.md) | Exibição "Anônimo" em `src/frontend/componentes/card-feedback/` · regras de anonimato em `src/backend/models/feedback.py` · `EnvioAnonimoParaLider` em `src/backend/services/estrategias_envio.py` ([ADR-011](../../Arquitetura/ADRs/ADR-011-strategy-no-envio-de-feedback.md)) | 🟡 Parcial: exibição, modelo e estratégia de envio no service (ADR-011), fora da API no MVP; tela de envio ⛔ sem issue |
| **RF14** Receber lembretes | UC14 | Q1-K, Q2-K, Q2-L, Q2-M · E1-10, E1-11, E1-12 | [#15](https://github.com/morangotangos-team/feedberry/issues/15) · [#13](https://github.com/morangotangos-team/feedberry/issues/13) | [home-publicador.md](../../Funcionalidades/home-publicador.md) · [home-receptor.md](../../Funcionalidades/home-receptor.md) | `src/frontend/componentes/lista-lembretes/` · `src/backend/models/lembrete.py` | 🟡 Parcial: lista com dados de exemplo; envio real (Serviço de notificação) ⛔ sem issue |

## 3. Requisitos não funcionais

| Requisito | Fonte | Issue | Documento | Código | Situação |
|-----------|-------|-------|-----------|--------|----------|
| **RNF01** Usabilidade: registrar um feedback deve ser simples e rápido | E1-11, E1-13 | [#38](https://github.com/morangotangos-team/feedberry/issues/38) (critério) | [Seção 3](../../Arquitetura/especificacao/03-requisitos-nao-funcionais.md) | — | ⛔ Sem issue de implementação (critério proposto na Seção 3, a validar com o cliente) |
| **RNF02** Segurança: senha guardada só como hash, nunca em texto puro | DE ([#9](https://github.com/morangotangos-team/feedberry/issues/9)) | [#9](https://github.com/morangotangos-team/feedberry/issues/9) | `Funcionalidades/login.md` (RN06) · ADR-004 · [Seção 3](../../Arquitetura/especificacao/03-requisitos-nao-funcionais.md) | `src/backend/services/security.py` | ✅ Atendido |
| **RNF03** Segurança: a resposta do login não revela se o e-mail está cadastrado | DE ([#9](https://github.com/morangotangos-team/feedberry/issues/9)) | [#9](https://github.com/morangotangos-team/feedberry/issues/9) | `Funcionalidades/login.md` (RN04) · [Seção 3](../../Arquitetura/especificacao/03-requisitos-nao-funcionais.md) | `src/backend/services/auth_service.py`, `src/backend/services/security.py` | ✅ Atendido. Diverge do FL (CT04, CT05) |
| **RNF04** Privacidade: o autor de um feedback anônimo não é guardado nem exibido | Q2-L (imparcialidade, privacidade) | [#15](https://github.com/morangotangos-team/feedberry/issues/15) · [#13](https://github.com/morangotangos-team/feedberry/issues/13) | [home-receptor.md](../../Funcionalidades/home-receptor.md) | `src/frontend/componentes/card-feedback/` · `src/backend/models/feedback.py` | 🟡 Parcial. Depende da dúvida 4 da análise |
| **RNF05** Responsividade: as telas funcionam em computador e celular | DE ([#6](https://github.com/morangotangos-team/feedberry/issues/6), [#15](https://github.com/morangotangos-team/feedberry/issues/15)) | [#6](https://github.com/morangotangos-team/feedberry/issues/6) · [#15](https://github.com/morangotangos-team/feedberry/issues/15) | [tela-de-login.md](../../Funcionalidades/tela-de-login.md) (RN11) · homes | `src/frontend/login/login.css`, `src/frontend/componentes/layout-home/` | ✅ Atendido nas telas existentes |
| **RNF06** Acessibilidade: navegação por teclado e suporte a leitor de tela no login | DE ([#6](https://github.com/morangotangos-team/feedberry/issues/6)) | [#6](https://github.com/morangotangos-team/feedberry/issues/6) | [tela-de-login.md](../../Funcionalidades/tela-de-login.md) (RN02, RN06, RN07) | `src/frontend/login/login.js` | ✅ Atendido na tela de login |
| **RNF07** Integridade: o histórico não pode sumir (usuários são desativados, não apagados) | Q1-K (4/4) · E1-8 | [#13](https://github.com/morangotangos-team/feedberry/issues/13) | `Arquitetura/banco-de-dados/README.md` · ADR-007 | `src/backend/models/usuario.py`, `src/backend/models/feedback.py` | ✅ Atendido no modelo; tela de desativação ⛔ sem issue |
| **RNF08** Portabilidade: o banco pode trocar de SQLite para PostgreSQL por configuração | DE ([#13](https://github.com/morangotangos-team/feedberry/issues/13)) | [#13](https://github.com/morangotangos-team/feedberry/issues/13) | ADR-007 | `src/backend/config.py`, `src/backend/migrations/` | 🟡 Parcial: nunca rodado no PostgreSQL (sem driver no `requirements.txt`) |
| **RNF09** Desempenho: login e histórico respondem rápido com o histórico crescendo | DE ([#38](https://github.com/morangotangos-team/feedberry/issues/38)) | [#38](https://github.com/morangotangos-team/feedberry/issues/38) | [Seção 3](../../Arquitetura/especificacao/03-requisitos-nao-funcionais.md) · ADR-007 | `src/backend/models/feedback.py` (índice do histórico), `src/backend/config.py` (`MAX_CONTENT_LENGTH`) | 🟡 Parcial: tempo de 2 s ainda não medido; API do histórico ⛔ sem issue |
| **RNF10** Manutenibilidade: código em camadas, componentes compartilhados e testes automatizados | DE ([#38](https://github.com/morangotangos-team/feedberry/issues/38)) | [#38](https://github.com/morangotangos-team/feedberry/issues/38) | [Seção 3](../../Arquitetura/especificacao/03-requisitos-nao-funcionais.md) · ADR-002, ADR-003, ADR-008 | `src/backend/controllers/`, `services/`, `repositories/`, `models/` · `src/frontend/componentes/` · `src/backend/tests/` | ✅ Atendido no back-end (122 testes passando em 2026-12-08); front sem testes de componente |

## 4. Requisitos sem issue

Requisitos (ou partes) que nenhuma issue aberta ou fechada cobre.

| Requisito | O que falta |
|-----------|-------------|
| RF12, RF13 | Fora do MVP (decisão do grupo no PR #70). Falta liberar o envio do receptor na API (as estratégias já existem, ADR-011) e a tela de envio do colaborador para o líder (identificado e anônimo). O líder → colaborador está na #50 (API) e na #52 (tela) |
| RF04 | Atualização do status dos pontos de melhoria (o registro está na #50) |
| RF05 | Tela e API de cadastro de metas |
| RF06 | Fluxo de agendamento de retorno |
| RF07 | Tela de acompanhamento da equipe |
| RF08 | Tudo: conteúdo e formato do relatório (dúvida 8 da análise) |
| RF10, RF11 | Tela e API de histórico completo, com filtros e paginação. A API dos mais recentes, que troca os dados de exemplo (`dados-mock.js`), está na #51 (RF09) |
| RF14 | Envio real dos lembretes e definição do canal (dúvida 6 da análise) |
| RNF01 | Issue de validação com usuários (o critério está proposto na Seção 3) |
| RNF09 | Medição do tempo de resposta e API do histórico |

## 5. Itens do código sem requisito de origem

Itens que existem no código e não vêm de nenhum requisito nem de artefato de levantamento.

| Item | Onde está | Observação |
|------|-----------|------------|
| Perfis **publicador / receptor** (abas do login e campo `perfil` da API) | `src/frontend/index.html`, `src/frontend/login/login.js` · `src/backend/controllers/`, `src/backend/services/` | A análise usa os atores **Líder / Colaborador**. ADR-006: no MVP, publicador é o líder e receptor é o colaborador |
| Tema claro / escuro | `src/frontend/utils/tema.js`, `tema-inicial.js` | Decisão da equipe; não aparece nos questionários nem na entrevista |
| "Manter conectado" | `src/frontend/index.html` · `lembrar` em `POST /auth/login` (#42) | O back-end já cria a sessão permanente (7 dias); a tela passa a enviar `lembrar` na #43 |
| "Esqueci minha senha" (recuperação de senha) | `src/frontend/index.html`, `src/frontend/login/login.js` | Só visual. Pode responder à dúvida 9 da análise |
| Botão **Agradecer** no feedback recebido | `src/frontend/receptor/home.js`, `src/frontend/componentes/card-feedback/` | Não há caso de uso de agradecer feedback |
| Tipo do feedback (elogio, construtivo, ideia) e competências | `src/frontend/publicador/dados-mock.js`, `src/frontend/receptor/dados-mock.js` | Não existem no modelo de dados (`models/feedback.py`), que usa outro `tipo` (direção do feedback) |
| Senha com no mínimo 6 caracteres | `src/frontend/login/login.js` | Regra do protótipo; a #16 prevê retirar |
| Contador de tentativas de login | `tentativas_login_falhas` em `src/backend/models/usuario.py` | Vem do FL (CT06), que não virou caso de uso nem requisito (dúvida 9) |
| Equipes (quem é líder de quem) | `src/backend/models/equipe.py` | Sustenta RF07 e RF08, mas a gestão de equipes não tem caso de uso (dúvida 3) |
| Desativação de usuário | `ativo` em `src/backend/models/usuario.py` | Não há caso de uso de desativar conta |

## 6. Pendências e divergências

1. **E2 sem transcrição:** a gravação da reunião não foi usada como fonte. Quando for transcrita, a coluna **Fonte** deve ser complementada.
2. **FL × back-end:** o fluxograma prevê as mensagens "Usuário não encontrado" (CT04) e "Senha incorreta" (CT05); o back-end responde com uma mensagem única (RNF03). O fluxograma precisa ser atualizado ou a decisão registrada.
3. **RF12 × perfis:** o colaborador entra como **receptor**, mas o botão **Enviar feedback** está só na home do **publicador**. Com os perfis do MVP (ADR-006), o colaborador não tem por onde enviar feedback ao líder (RF12, RF13). **Decidido no PR #70:** RF12 e RF13 ficam fora do MVP, que é só o envio do líder e o recebimento do colaborador. As estratégias do receptor existem no service (ADR-011), mas a API responde 403 a ele.
4. **Rastreabilidade nos documentos de funcionalidade:** `home-publicador.md` e `home-receptor.md` não têm a tabela de rastreabilidade do template de funcionalidade; só `tela-de-login.md` tem a tabela (RF01).
5. **Dúvidas abertas com o cliente:** as 10 dúvidas da seção 5 da análise continuam sem resposta e afetam RF02, RF06, RF08, RF13 e RF14.

## Histórico

| Data | Autor(a) | Alteração |
|------|----------|-----------|
| 2026-11-16 | Paula Silvério de Castro | Criação da matriz de rastreabilidade (issues #24 e #31) |
| 2026-12-08 | Fernando | RF01: sessão no back-end (#42, ADR-009), com a limitação de `auth.js` resolvida no back-end; caminhos de código atualizados para a estrutura do ADR-008; "Manter conectado" com `lembrar` no back-end |
| 2026-12-08 | Paula Silvério de Castro | Atualização com o estado da `develop` (issue #38): PRs #12, #29 e #30 já integrados, sem itens 🔵 Em revisão; RNF09 e RNF10 incluídos; ligação com a Seção 3 da Parte III |
| 2026-12-08 | Fernando | RF03 e RF04: API de envio de feedback com pontos de melhoria (#50) e tela de envio prevista na #52 |
| 2026-12-08 | Fernando | RF09: API de consulta dos feedbacks enviados e recebidos (#51) |
| 2026-12-09 | Enzo | RF12 e RF13: estratégias de envio do colaborador ao líder, identificado ou anônimo, com o padrão Strategy (ADR-011) |
| 2026-12-09 | Paula Silvério de Castro | RF12 e RF13 fora do MVP (opção A do PR #70): o envio do receptor fica bloqueado na API; pendência 3 decidida |
| 2026-12-10 | Paula Silvério de Castro | RF02: sai de "⛔ Sem issue". Banco (#76), API de cadastro (#77) e telas (#78), com a hierarquia administrador → líder → colaborador do ADR-012 |
