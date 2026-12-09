# 3. Requisitos não funcionais

Seção 3 do documento da Parte III (Arquitetura e Desenho Detalhado). Descreve os requisitos não funcionais (RNF) do **FeedBerry** pelas características da ISO/IEC 25010 e dá o racional dos mecanismos de arquitetura que atendem cada um.

| | |
|---|---|
| **Issue** | [#38](https://github.com/morangotangos-team/feedberry/issues/38) |
| **Autora** | Paula Silvério de Castro |
| **Revisor** | Fernando |
| **Base** | Branch `develop` em 2026-12-08 (depois do merge dos PRs [#12](https://github.com/morangotangos-team/feedberry/pull/12), [#29](https://github.com/morangotangos-team/feedberry/pull/29), [#30](https://github.com/morangotangos-team/feedberry/pull/30), [#35](https://github.com/morangotangos-team/feedberry/pull/35), [#37](https://github.com/morangotangos-team/feedberry/pull/37) e [#55](https://github.com/morangotangos-team/feedberry/pull/55)) |
| **Fontes** | [Requisitos não funcionais](../../Artefatos_Requisitos/requisitos/Requisitos%20nao%20funcionais.md) (RNF01 a RNF08) · [Pesquisa documental (LGPD e ISO 25010)](../../Artefatos_Requisitos/pesquisa-documental/Pesquisa%20documental%20(LGPD%20e%20ISO%2025010).md) · [ADRs](../ADRs/README.md) (ADR-001 a ADR-009) · código em `src/` |
| **Última atualização** | 2026-12-08 |

> ⚠️ Os requisitos continuam como **proposta**: ainda não foram validados com o cliente. Os RNF09 e RNF10 são **decisões da equipe** tomadas nesta seção.

## 3.1 Descrição dos RNF pela ISO/IEC 25010

### 3.1.1 Modelo usado

A seção usa o modelo de qualidade do produto da **ISO/IEC 25010:2023** (ISO/IEC, 2023), com nove características. A edição de 2023 renomeou duas características da edição de 2011: **usabilidade** passou a se chamar *capacidade de interação* e **portabilidade** passou a se chamar *flexibilidade*. Nas tabelas, o nome de 2011 aparece entre parênteses para casar com a pesquisa documental e com o enunciado.

### 3.1.2 Classificação dos RNF

| RNF | Requisito | Característica | Subcaracterística | Critério verificável | Fonte |
|-----|-----------|----------------|-------------------|----------------------|-------|
| **RNF01** | Registrar um feedback deve ser simples e rápido, para que o uso não seja abandonado. | Capacidade de interação (usabilidade) | Operabilidade; apreensibilidade | **Proposta da equipe, a validar com o cliente:** um líder que já usou o sistema uma vez registra um feedback em até **3 passos** (abrir o formulário, preencher, enviar) e em até **2 minutos**, sem ajuda. | E1-11, E1-13 |
| **RNF02** | As senhas devem ser guardadas só como hash, nunca em texto puro. | Segurança | Confidencialidade | Nenhuma senha em texto puro no banco, no código, no seed, nas migrações ou nos logs; o campo guardado começa com `scrypt:` e tem salt diferente a cada geração. | DE (#9) |
| **RNF03** | A resposta do login não deve revelar se um e-mail está cadastrado. | Segurança | Confidencialidade; resistência | E-mail inexistente, senha errada e perfil diferente do cadastrado devolvem o **mesmo status HTTP e a mesma mensagem** ("E-mail ou senha inválidos."), e o e-mail inexistente também passa por uma verificação de hash. | DE (#9) |
| **RNF04** | O autor de um feedback anônimo não deve ser guardado nem exibido. | Segurança | Confidencialidade | Todo feedback com `anonimo = true` tem `autor_id` nulo no banco, e nenhuma tela mostra nome ou avatar do autor de um feedback anônimo. | Q2-L · LGPD |
| **RNF05** | As telas devem funcionar em computador e em celular. | Flexibilidade (portabilidade) | Adaptabilidade | Em larguras de 360 px a 1920 px, as telas não têm rolagem horizontal e todas as ações ficam visíveis; abaixo de 820 px o layout passa para uma coluna. | DE (#6, #15) |
| **RNF06** | As telas devem permitir navegação por teclado e uso com leitor de tela. | Capacidade de interação (usabilidade) | Inclusividade (acessibilidade, na edição de 2011) | Todas as ações da tela podem ser feitas só pelo teclado; todo campo e botão tem rótulo lido pelo leitor de tela; o campo com erro recebe o foco e `aria-invalid`. | DE (#6) |
| **RNF07** | O histórico de feedbacks não pode ser perdido: usuários são desativados, não apagados. | Segurança | Integridade | Tentar apagar um usuário falha (na aplicação e no banco), e um usuário desativado não entra no sistema, mas os feedbacks dele continuam no histórico. | Q1-K (4/4) · E1-8 · LGPD |
| **RNF08** | O banco de dados deve poder ser trocado de SQLite para PostgreSQL só por configuração. | Flexibilidade (portabilidade) | Adaptabilidade | Trocar a variável `DATABASE_URL` e rodar `flask db upgrade` cria o mesmo esquema no PostgreSQL, sem mudar nenhuma linha de código, e os testes passam nos dois bancos. | DE (#13) |
| **RNF09** | O login e as consultas do histórico devem responder rápido mesmo com o histórico crescendo. | Eficiência de desempenho | Comportamento temporal; utilização de recursos | **Decisão da equipe:** o `POST /auth/login` e a consulta do histórico de um colaborador respondem em até **2 s** com um banco de 1.000 feedbacks, e a API recusa requisições acima de 16 KB. | DE (esta seção) |
| **RNF10** | O código deve ser fácil de entender, testar e mudar por qualquer integrante. | Manutenibilidade | Modularidade; reusabilidade; testabilidade; modificabilidade | **Decisão da equipe:** cada camada do back-end fica na sua pasta e só chama a camada de baixo; os perfis do front não importam um do outro; toda regra do login e do banco tem teste automatizado, e a suíte (`pytest`) passa antes de cada merge. | DE (esta seção) |

**Códigos de fonte:** os mesmos dos [requisitos não funcionais](../../Artefatos_Requisitos/requisitos/Requisitos%20nao%20funcionais.md) (E1-n entrevista com o líder, Q1-x e Q2-x formulários, DE decisão da equipe). LGPD indica a ligação feita na pesquisa documental (BRASIL, 2018).

### 3.1.3 Cobertura das características da norma

| Característica (ISO/IEC 25010:2023) | RNF | Decisão |
|-------------------------------------|-----|---------|
| Adequação funcional | — | **Não se aplica como RNF.** A completude e a correção das funções são tratadas pelos requisitos funcionais (RF01 a RF14) e pelos casos de teste de cada caso de uso, não por um requisito de qualidade à parte. |
| Eficiência de desempenho | RNF09 | **RNF novo (decisão da equipe).** Nenhum artefato de levantamento fala de tempo de resposta, mas o histórico (RF10) cresce sem limite e o scrypt (RNF02) é lento de propósito, então o tempo precisa de um limite. |
| Compatibilidade | — | **Não se aplica no MVP.** O FeedBerry não troca dados com outros sistemas: a tela e a API são do mesmo produto e ficam na mesma origem (ADR-005). Se o envio de lembretes (RF14) usar um serviço externo de notificação, entra um RNF de interoperabilidade. |
| Capacidade de interação (usabilidade) | RNF01, RNF06 | Coberta. |
| Confiabilidade | — | **Não se aplica no MVP.** Nenhum artefato pede disponibilidade ou tolerância a falhas, e o sistema roda localmente na disciplina. A perda de dados, que é a preocupação real dos líderes (Q1-K), está coberta pelo RNF07 (integridade). |
| Segurança | RNF02, RNF03, RNF04, RNF07 | Coberta. |
| Manutenibilidade | RNF10 | **RNF novo (decisão da equipe).** Os ADRs já tomaram decisões de manutenibilidade (ADR-002, ADR-003, ADR-008) sem um requisito que as justificasse. |
| Flexibilidade (portabilidade) | RNF05, RNF08 | Coberta. |
| Segurança de uso (*safety*) | — | **Não se aplica.** O FeedBerry não controla equipamentos nem processos físicos, então uma falha não põe em risco a vida, a saúde ou o ambiente. O dano possível às pessoas (exposição de um feedback ou do autor de um anônimo) é de segurança da informação e está nos RNF03 e RNF04. |

## 3.2 Racional dos mecanismos de arquitetura

Para cada RNF: o mecanismo que o atende, por que ele atende, onde está (ADR e código) e como foi verificado. Os caminhos de código são relativos a `src/`.

| RNF | Mecanismo | Por que atende | ADR | Código | Verificação | Situação |
|-----|-----------|----------------|-----|--------|-------------|----------|
| **RNF01** | — | Ainda não existe a tela de registro de feedback; a home do publicador só tem o botão **Enviar feedback**. | — | `frontend/publicador/home.html` (só o ponto de entrada) | — | ⏳ **Pendente** |
| **RNF02** | Hash **scrypt** com salt aleatório (`generate_password_hash` do Werkzeug) | O scrypt é lento e gasta memória de propósito, o que encarece o ataque de força bruta se o banco vazar; o salt impede que senhas iguais tenham o mesmo hash. O banco só tem a coluna `senha_hash`. | [ADR-004](../ADRs/ADR-004-hash-scrypt.md) | `backend/services/security.py` · `backend/models/usuario.py` | `test_banco_guarda_so_o_hash_da_senha`, `test_hash_usa_salt_diferente_a_cada_vez`, `test_senha_nao_aparece_nos_logs`, `test_migracoes_e_seed_nao_guardam_senha_nem_hash` | ✅ Atendido |
| **RNF03** | **Mensagem única** para qualquer falha de credencial e **hash fictício** quando o e-mail não existe | Com a mesma resposta, quem testa e-mails não descobre quais estão cadastrados; com o hash fictício, o tempo de resposta também não denuncia o e-mail inexistente. A comparação do hash é em tempo constante. | [ADR-004](../ADRs/ADR-004-hash-scrypt.md) | `backend/services/auth_service.py` (`MENSAGEM_CREDENCIAIS_INVALIDAS`) · `backend/services/security.py` (`simular_verificacao`) | `test_senha_errada_retorna_erro_generico`, `test_email_nao_cadastrado_retorna_erro_generico`, `test_perfil_diferente_do_cadastrado_retorna_erro_generico`, `test_email_errado_e_senha_errada_tem_a_mesma_resposta` | ✅ Atendido. Diverge do fluxograma (CT04, CT05) |
| **RNF04** | Regra no **banco**: `CHECK` que obriga `autor_id` nulo no feedback anônimo e só aceita anônimo do colaborador para o líder; o card do front não lê o autor quando `anonimo` é verdadeiro | Se o autor não é gravado, ele não pode vazar nem por consulta direta ao banco (princípio da minimização da LGPD). A regra no banco vale para qualquer acesso, não só para o da aplicação. | [ADR-007](../ADRs/ADR-007-orm-e-banco-de-dados.md) (regras de uma linha ficam no banco) · [ADR-002](../ADRs/ADR-002-componentes-compartilhados.md) | `backend/models/feedback.py` (`ck_feedback_autor_conforme_anonimato`, `ck_feedback_anonimo_so_para_lider`) · `frontend/componentes/card-feedback/card-feedback.js` | `test_feedback_anonimo_com_autor_e_rejeitado`, `test_feedback_anonimo_do_colaborador_para_o_lider_e_aceito_sem_autor`, `test_feedback_anonimo_do_lider_para_o_colaborador_e_rejeitado` | 🟡 Parcial: modelo e exibição prontos; envio do anônimo (tela e API) ⏳ pendente |
| **RNF05** | **CSS responsivo** com `@media (max-width: 820px)`, medidas com `clamp()` e cores e espaçamentos em tokens | O mesmo HTML se adapta à largura da tela sem uma versão separada para celular. Os componentes compartilhados levam o comportamento responsivo para todas as telas que os usam. | [ADR-001](../ADRs/ADR-001-frontend-sem-framework.md) · [ADR-002](../ADRs/ADR-002-componentes-compartilhados.md) | `frontend/login/login.css` · `frontend/componentes/layout-home/layout-home.css` · `frontend/estilos/tokens.css` | Manual, nas telas existentes (RN11 de `tela-de-login.md`); sem teste automatizado | ✅ Atendido nas telas existentes |
| **RNF06** | HTML semântico com **atributos ARIA** (`role="tab"`, `aria-selected`, `aria-controls`, `aria-invalid`, `aria-label`) e **navegação por teclado** nas abas (setas, Home e End) | O leitor de tela anuncia as abas, o estado da senha e o campo com erro; o foco vai para o campo com erro, então quem usa só o teclado não se perde. | [ADR-001](../ADRs/ADR-001-frontend-sem-framework.md) | `frontend/index.html` · `frontend/login/login.js` | Manual (RN02, RN06 e RN07 de `tela-de-login.md`); sem teste automatizado | 🟡 Parcial: atendido no login; homes não verificadas |
| **RNF07** | **Desativação em vez de exclusão**: `usuario.desativar()`, bloqueio de `DELETE` no ORM (`before_delete`) e chaves estrangeiras com `ON DELETE RESTRICT`; o login só busca usuários ativos | Quem sai da equipe é desativado, e o histórico de feedbacks em que ele aparece continua íntegro. O `RESTRICT` protege o histórico mesmo de quem apaga direto no banco. | [ADR-007](../ADRs/ADR-007-orm-e-banco-de-dados.md) | `backend/models/usuario.py` · `backend/models/feedback.py` · `backend/repositories/usuario_repository.py` | `test_usuario_nao_pode_ser_apagado_so_desativado`, `test_banco_nao_apaga_usuario_que_tem_feedback`, `test_usuario_desativado_nao_consegue_entrar` | ✅ Atendido no modelo; tela de desativação ⏳ pendente (sem caso de uso) |
| **RNF08** | **ORM SQLAlchemy** com migrações Alembic e URL do banco lida de `DATABASE_URL`; enums como texto com `CHECK` (`native_enum=False`) | O código fala com o ORM, não com SQL de um banco específico, e os enums funcionam igual no SQLite e no PostgreSQL. Trocar o banco é trocar a URL. | [ADR-007](../ADRs/ADR-007-orm-e-banco-de-dados.md) | `backend/config.py` (`_url_do_banco`) · `backend/extensions.py` · `backend/migrations/` | `test_migracao_cria_o_banco_do_zero_igual_aos_modelos` (só no SQLite) | 🟡 Parcial: nunca rodado no PostgreSQL, e o driver `psycopg` não está no `requirements.txt` |
| **RNF09** | **Índice do histórico** na tabela de feedback e **limite de 16 KB** no corpo das requisições (`MAX_CONTENT_LENGTH`) | O índice evita ler a tabela inteira a cada consulta do histórico; o limite impede que uma requisição enorme ocupe a memória do servidor. | [ADR-007](../ADRs/ADR-007-orm-e-banco-de-dados.md) | `backend/models/feedback.py` (`ix_feedback_destinatario_id_criado_em`) · `backend/config.py` | `test_indice_do_historico_existe`, `test_requisicao_grande_demais_e_recusada`. O tempo de 2 s ainda não foi medido | 🟡 Parcial: falta a medição e a API do histórico |
| **RNF10** | **Camadas em pastas** no back-end (`controllers` → `services` → `repositories` → `models`), **componentes compartilhados** no front e **testes automatizados** com `pytest` | Cada camada muda sem afetar as outras (o banco entrou no PR #30 sem mudar rotas nem serviço). Os componentes evitam código repetido entre os perfis. Os testes avisam quando uma mudança quebra uma regra. | [ADR-002](../ADRs/ADR-002-componentes-compartilhados.md) · [ADR-003](../ADRs/ADR-003-backend-flask-em-camadas.md) · [ADR-008](../ADRs/ADR-008-camadas-do-backend-em-pastas.md) | `backend/controllers/`, `backend/services/`, `backend/repositories/`, `backend/models/` · `frontend/componentes/` · `backend/tests/` | 122 testes passando na `develop` em 2026-12-08 | ✅ Atendido no back-end; front sem testes de componente |

### 3.2.1 Lacunas encontradas

1. **Sessão no servidor (autenticidade):** resolvida no back-end pela issue [#42](https://github.com/morangotangos-team/feedberry/issues/42) (PR [#55](https://github.com/morangotangos-team/feedberry/pull/55)): cookie assinado do Flask, `HttpOnly` e `SameSite=Lax`, usuário relido no banco a cada requisição e páginas `/publicador/` e `/receptor/` protegidas ([ADR-009](../ADRs/ADR-009-sessao-por-cookie-assinado.md), `backend/controllers/sessao.py`). Ainda falta a tela usar a sessão ([#43](https://github.com/morangotangos-team/feedberry/issues/43)). O mecanismo reforça o RNF03 e o RNF07 (conta desativada perde o acesso na próxima requisição).
2. **Bloqueio após tentativas erradas:** o campo `tentativas_login_falhas` existe em `models/usuario.py`, mas nenhuma regra o usa. Depende da dúvida 9 da análise (o que acontece após 3 tentativas).
3. **Status dos ADRs:** os ADR-003 a ADR-009 ainda estão como **Proposto**, mas os PRs de origem já estão na `develop`. Pela regra do [README dos ADRs](../ADRs/README.md), o status deveria ser **Aceito**.

## 3.3 Matriz RNF × ISO/IEC 25010 × mecanismo × ADR × código

| RNF | Característica | Subcaracterística | Mecanismo | ADR | Código | Situação |
|-----|----------------|-------------------|-----------|-----|--------|----------|
| RNF01 | Capacidade de interação | Operabilidade | — | — | — | ⏳ Pendente |
| RNF02 | Segurança | Confidencialidade | Hash scrypt com salt | ADR-004 | `services/security.py` | ✅ |
| RNF03 | Segurança | Confidencialidade; resistência | Mensagem única + hash fictício | ADR-004 | `services/auth_service.py`, `services/security.py` | ✅ |
| RNF04 | Segurança | Confidencialidade | `CHECK` no banco + card sem autor | ADR-007, ADR-002 | `models/feedback.py`, `card-feedback.js` | 🟡 |
| RNF05 | Flexibilidade | Adaptabilidade | CSS responsivo e tokens | ADR-001, ADR-002 | `login.css`, `layout-home.css` | ✅ |
| RNF06 | Capacidade de interação | Inclusividade | ARIA + teclado | ADR-001 | `index.html`, `login.js` | 🟡 |
| RNF07 | Segurança | Integridade | Desativação + `RESTRICT` | ADR-007 | `models/usuario.py`, `models/feedback.py` | ✅ |
| RNF08 | Flexibilidade | Adaptabilidade | ORM + `DATABASE_URL` | ADR-007 | `config.py`, `migrations/` | 🟡 |
| RNF09 | Eficiência de desempenho | Comportamento temporal; utilização de recursos | Índice + limite de requisição | ADR-007 | `models/feedback.py`, `config.py` | 🟡 |
| RNF10 | Manutenibilidade | Modularidade; testabilidade | Camadas, componentes e testes | ADR-002, ADR-003, ADR-008 | `backend/*/`, `frontend/componentes/`, `backend/tests/` | ✅ |

A matriz de rastreabilidade completa (requisito × fonte × issue × documento × código) está em [Matriz de rastreabilidade](../../Artefatos_Requisitos/rastreabilidade/Matriz%20de%20rastreabilidade.md), atualizada com o estado da `develop` em 2026-12-08.

## Referências

ANTHROPIC. **Claude** (modelo Claude Opus 5.5). Assistente de inteligência artificial. Disponível em: https://claude.ai. Acesso em: 1 dez. 2026. Usado para conferir o código e os ADRs contra os RNF e para redigir a primeira versão desta seção, depois revisada pela autora. Prompt usado: "Resolva as Issues que estão atribuidas a Paula".

BRASIL. Lei nº 13.709, de 14 de agosto de 2018. Lei Geral de Proteção de Dados Pessoais (LGPD). **Diário Oficial da União**, Brasília, DF, 15 ago. 2018.

INTERNATIONAL ORGANIZATION FOR STANDARDIZATION; INTERNATIONAL ELECTROTECHNICAL COMMISSION. **ISO/IEC 25010:2023**: Systems and software engineering — Systems and software Quality Requirements and Evaluation (SQuaRE) — Product quality model. 2. ed. Genebra: ISO, 2023.

## Histórico

| Data | Autor(a) | Alteração |
|------|----------|-----------|
| 2026-12-01 | Paula Silvério de Castro | Criação da seção 3 da Parte III (issue #38) |
| 2026-12-08 | Paula Silvério de Castro | Base atualizada para a `develop` de 2026-12-08: sessão no back-end (#42, ADR-009) registrada nas lacunas, contagem de testes e matriz de rastreabilidade atualizadas; revisão por Fernando |
