# Envio e consulta de feedback

| | |
|---|---|
| **Status** | Em revisão (só o back-end; as telas são a #52 e a #53) |
| **Perfis** | Publicador (líder) / Receptor (colaborador) |
| **Issue** | #50 (envio), #51 (consulta); envio do colaborador ao líder com o padrão Strategy ([ADR-011](../Arquitetura/ADRs/ADR-011-strategy-no-envio-de-feedback.md)) |
| **Última atualização** | 2026-12-09 |

---

## 👤 Para o usuário

> 🚧 Esta parte será escrita com as telas: a de envio e a home do publicador na #52, e a home do receptor na #53. Por enquanto o botão **Enviar feedback** da home do publicador ainda leva para "Tela em construção", e as duas homes mostram dados de exemplo.

---

## ⚙️ Funcionamento

### Objetivo

**Envio** (#50): permitir que o **líder** (perfil publicador, [ADR-006](../Arquitetura/ADRs/ADR-006-perfil-da-conta.md)) envie um feedback a um **colaborador da própria equipe**, já com os **pontos de melhoria** que o colaborador vai acompanhar (RF03, que inclui o RF04; UC03, que inclui o UC04). O feedback e os pontos ficam nas tabelas `feedback` e `ponto_melhoria` (issue #13; ver [Banco de dados](../Arquitetura/banco-de-dados/README.md)).

**Envio do colaborador ao líder** ([ADR-011](../Arquitetura/ADRs/ADR-011-strategy-no-envio-de-feedback.md)): o **colaborador** (perfil receptor) envia um feedback ao **líder da própria equipe**, identificado (RF12, UC12) ou **anônimo** (RF13, UC13). Por enquanto só a API: a home do receptor ainda não tem a tela de envio.

Cada tipo de envio é uma **estratégia** do padrão Strategy, em `src/backend/services/estrategias_envio.py`. O controller escolhe a estratégia pelo perfil da sessão e pelo campo `anonimo`, e o `FeedbackService` só usa a estratégia que recebeu:

| Estratégia | Perfil | Destinatário | Pontos de melhoria | Autor gravado |
|---|---|---|---|---|
| `EnvioLiderParaColaborador` | Publicador | Colaborador ativo da equipe que ele lidera | Obrigatórios (1 a 10) | Sim |
| `EnvioColaboradorParaLider` | Receptor (sem `anonimo` ou com `false`) | Líder ativo da própria equipe | Opcionais (0 a 10) | Sim |
| `EnvioAnonimoParaLider` | Receptor com `"anonimo": true` | Líder ativo da própria equipe | Opcionais (0 a 10) | **Não** |

**Consulta** (#51): cada lado consulta os próprios feedbacks. O líder vê os que **enviou** e o colaborador vê os que **recebeu**, com os pontos de melhoria (RF09, UC09). Essas rotas vão substituir os dados de exemplo (`dados-mock.js`) das duas homes.

### Contrato da API: envio

As duas rotas exigem sessão (`@login_obrigatorio`, issue #42, [ADR-009](../Arquitetura/ADRs/ADR-009-sessao-por-cookie-assinado.md)).

| Método e rota | Quem usa | Resposta |
|---|---|---|
| `GET /feedbacks/destinatarios` | Publicador e receptor | `200` `{"sucesso": true, "destinatarios": [{"id": 2, "nome": "..."}]}`, em ordem alfabética. Para o publicador, os colaboradores da equipe; para o receptor, o líder da equipe (lista com um item, ou vazia) |
| `POST /feedbacks` | Publicador e receptor | `201` `{"sucesso": true, "feedback": {...}}` · `400` · `401` · `403` |

**Corpo do `POST /feedbacks`**:

```json
{
  "destinatario_id": 2,
  "conteudo": "Texto do feedback",
  "pontos_melhoria": ["Primeiro ponto", "Segundo ponto"]
}
```

**Corpo do receptor** (ao líder; `pontos_melhoria` é opcional e `anonimo` também):

```json
{
  "destinatario_id": 1,
  "conteudo": "Texto do feedback",
  "anonimo": true
}
```

**Feedback devolvido no `201`**. É o mesmo formato de um item de `GET /feedbacks/enviados` (#51):

```json
{
  "id": 10,
  "destinatario": { "id": 2, "nome": "Colaborador de Teste" },
  "conteudo": "Texto do feedback",
  "criado_em": "2026-12-08T14:30:00Z",
  "pontos_melhoria": [
    { "id": 1, "descricao": "Primeiro ponto", "status": "ABERTO" }
  ]
}
```

`criado_em` vem sempre em UTC, no formato `AAAA-MM-DDTHH:MM:SSZ`. A tela converte para o horário local.

**Erros** (corpo sempre `{"sucesso": false, "mensagem": "..."}`):

| Situação | Status | `mensagem` |
|---|---|---|
| Sem sessão | `401` | "Sessão expirada. Entre novamente." |
| Perfil sem estratégia de envio (nem publicador nem receptor) | `403` | "Este perfil não pode enviar feedbacks." |
| Corpo que não é um objeto JSON | `400` | "Envie o feedback em JSON." |
| Destinatário vazio, inexistente, inativo, de outra equipe ou o próprio líder | `400` | "Escolha um colaborador da sua equipe." |
| Receptor com destinatário que não é o líder ativo da própria equipe | `400` | "Escolha o líder da sua equipe." |
| Receptor com `anonimo` que não é `true` nem `false` (ex.: `"true"`, `1`) | `400` | "O campo anonimo deve ser true ou false." |
| Conteúdo vazio ou só com espaços | `400` | "Escreva o feedback." |
| Conteúdo com mais de 2000 caracteres | `400` | "O feedback pode ter no máximo 2000 caracteres." |
| Nenhum ponto de melhoria (só no envio do publicador) | `400` | "Registre pelo menos um ponto de melhoria." |
| `pontos_melhoria` que não é uma lista | `400` | "Envie os pontos de melhoria em uma lista." |
| Mais de 10 pontos | `400` | "Registre no máximo 10 pontos de melhoria." |
| Ponto vazio (ou que não é texto) | `400` | "O ponto de melhoria N está vazio." |
| Ponto com mais de 300 caracteres | `400` | "O ponto de melhoria N pode ter no máximo 300 caracteres." |
| Requisição maior que 64 KB | `413` | Resposta padrão do Flask |
| Outro método nas rotas | `405` | "Método não permitido. Use POST." (ou GET), com o cabeçalho `Allow` |

`N` é a posição do ponto na lista, começando em 1. A validação segue a ordem do formulário: destinatário, conteúdo e pontos. A primeira regra que falha é a que volta.

### Contrato da API: consulta

As duas rotas exigem sessão. O id da pessoa vem **sempre da sessão**: nenhum parâmetro da URL ou do corpo escolhe de quem são os feedbacks.

| Método e rota | Quem usa | Resposta |
|---|---|---|
| `GET /feedbacks/enviados?limite=N` | Publicador | `200` `{"sucesso": true, "feedbacks": [...], "resumo": {...}}` · `400` · `401` · `403` |
| `GET /feedbacks/recebidos?limite=N` | Receptor | `200` `{"sucesso": true, "feedbacks": [...], "resumo": {...}}` · `400` · `401` · `403` |

**Item de `enviados`**: o mesmo formato do `201` do `POST /feedbacks`, acima.

**Item de `recebidos`**:

```json
{
  "id": 10,
  "autor": { "id": 1, "nome": "Líder de Teste" },
  "anonimo": false,
  "conteudo": "Texto do feedback",
  "criado_em": "2026-12-08T14:30:00Z",
  "pontos_melhoria": [
    { "id": 1, "descricao": "Primeiro ponto", "status": "ABERTO" }
  ]
}
```

**`resumo`**: conta **todos** os feedbacks da pessoa, não só os que vieram por causa do `limite`:

```json
{ "total": 12, "pontos_melhoria_em_aberto": 5 }
```

- `status` do ponto: `ABERTO`, `EM_ANDAMENTO` ou `CONCLUIDO` (valores do banco; o front-end traduz para o texto da tela).
- `pontos_melhoria_em_aberto`: pontos com status `ABERTO` ou `EM_ANDAMENTO`.
- `limite`: opcional, padrão 20, de 1 a 50, só com dígitos.

| Situação | Status | `mensagem` |
|---|---|---|
| Sem sessão | `401` | "Sessão expirada. Entre novamente." |
| Receptor em `/enviados` | `403` | "Só o publicador pode consultar os feedbacks enviados." |
| Publicador em `/recebidos` | `403` | "Só o receptor pode consultar os feedbacks recebidos." |
| `limite` fora de 1 a 50 ou que não é um número inteiro (`0`, `51`, `abc`, `2.5`, `+5`, vazio) | `400` | "O limite deve ser um número de 1 a 50." |
| Outro método nas rotas | `405` | "Método não permitido. Use GET.", com o cabeçalho `Allow` |

**Exemplo** (PowerShell, com o servidor rodando e o usuário `lider@exemplo.com` do `seeds.py`):

```powershell
$s = New-Object Microsoft.PowerShell.Commands.WebRequestSession
Invoke-RestMethod -Method Post http://127.0.0.1:5000/auth/login -WebSession $s -ContentType "application/json" `
  -Body '{"email":"lider@exemplo.com","senha":"<senha>","perfil":"publicador"}'
Invoke-RestMethod http://127.0.0.1:5000/feedbacks/destinatarios -WebSession $s
Invoke-RestMethod -Method Post http://127.0.0.1:5000/feedbacks -WebSession $s -ContentType "application/json; charset=utf-8" `
  -Body '{"destinatario_id":2,"conteudo":"Texto","pontos_melhoria":["Ponto"]}'
Invoke-RestMethod "http://127.0.0.1:5000/feedbacks/enviados?limite=5" -WebSession $s
```

### Regras de negócio

| # | Regra |
|---|-------|
| RN01 | O **publicador** (papel `LIDER`) envia aos colaboradores da equipe que lidera. O **receptor** (papel `COLABORADOR`) envia ao líder da própria equipe. Quem decide as regras de cada caso é a estratégia de envio (ADR-011). |
| RN02 | O destinatário precisa ser um **colaborador** (papel `COLABORADOR`) **ativo** da equipe que o usuário logado lidera (`equipe.lider_id`). O líder não envia para si mesmo. |
| RN03 | Destinatário vazio, inexistente, inativo, de outra equipe ou o próprio líder recebem **a mesma mensagem**, para a API não revelar quem existe. |
| RN04 | O `tipo` vem da estratégia, nunca do corpo: `LIDER_PARA_COLABORADOR` para o publicador e `COLABORADOR_PARA_LIDER` para o receptor. O `anonimo` do corpo é ignorado no envio do publicador (sempre identificado) e, no do receptor, só aceita `true` ou `false`. O autor é sempre o usuário da sessão, e no anônimo ele **não é gravado** (`autor_id` nulo, RNF04). |
| RN05 | O conteúdo é obrigatório e tem no máximo 2000 caracteres. |
| RN06 | O feedback do publicador tem de 1 a 10 pontos de melhoria; o do receptor, de 0 a 10. Cada ponto tem cada um com 1 a 300 caracteres. Os pontos nascem com o status `ABERTO` e ficam na ordem em que foram enviados. |
| RN07 | O conteúdo e os pontos são gravados sem os espaços das pontas. Os limites de tamanho valem depois disso. |
| RN08 | O feedback e os pontos são gravados na **mesma transação**: ou grava tudo, ou nada. |
| RN09 | `GET /feedbacks/destinatarios` lista os colaboradores ativos da equipe em ordem alfabética, sem diferenciar acentos nem maiúsculas ("Ágata" vem antes de "Zeca"). Líder sem equipe, ou com equipe sem colaboradores, recebe a lista vazia (`200`). |
| RN10 | Cada pessoa vê **só os próprios** feedbacks: o publicador, os que escreveu (`autor_id`); o receptor, os que recebeu (`destinatario_id`). O id vem da sessão, nunca da URL. |
| RN11 | Perfil errado (receptor em `/enviados`, publicador em `/recebidos`) recebe `403`. |
| RN12 | Os feedbacks vêm do mais novo para o mais antigo (`criado_em` e, no empate, `id`, decrescentes). Os pontos de cada feedback vêm na ordem em que foram criados. |
| RN13 | Feedback **anônimo** nunca traz o autor: `autor` é `null`. Só o colaborador envia anônimos, e só ao líder (UC13). |
| RN14 | O `resumo` conta todos os feedbacks da pessoa, sem o `limite`. Pessoa sem feedbacks recebe a lista vazia e o resumo zerado (`200`). |
| RN15 | A consulta faz sempre o mesmo número de acessos ao banco, não importa quantos feedbacks existam: os pontos vêm todos de uma vez (sem N+1). |

### Arquivos envolvidos

| Arquivo | Responsabilidade |
|---------|------------------|
| `src/backend/controllers/feedback_controller.py` | Blueprint `/feedbacks` (envio e consulta): lê o JSON e o `limite`, chama o service e converte as exceções em `400` e `403` |
| `src/backend/controllers/respostas.py` | Resposta `405` compartilhada com o controller de login |
| `src/backend/services/estrategias_envio.py` | Padrão Strategy (ADR-011): a interface `EstrategiaEnvioFeedback`, as três estratégias de envio e `escolher_estrategia`, usada pelo controller |
| `src/backend/services/feedback_service.py` | Contexto do Strategy no envio (`definir_estrategia`, `enviar`, `listar_destinatarios`) e regras RN01 a RN14, com as exceções `ErroDeValidacao` e `AcessoNegado`. `feedback_para_resposta` é a única função que monta o JSON de um feedback (visões de quem enviou e de quem recebeu) |
| `src/backend/repositories/feedback_repository.py` | Lista os colaboradores ativos da equipe de um líder e o líder ativo da equipe de um colaborador, grava o feedback com os pontos em uma transação e consulta os enviados e recebidos (com `joinedload` e `selectinload`) e as contagens do resumo |
| `src/backend/config.py` | `MAX_CONTENT_LENGTH` de 64 KB: um feedback dentro das regras, mesmo cheio de acentos ou emojis, nunca recebe `413` |
| `src/backend/tests/test_feedback_envio.py` | Testes do envio, da transação e das estratégias (escolha, contexto e envio do receptor) |
| `src/backend/tests/test_feedback_consulta.py` | Testes da consulta, do resumo, do `limite` e do número de consultas ao banco |

### Limitações conhecidas

- O envio do receptor (RF12, RF13) existe só na API: a home do receptor ainda não tem a tela de envio.
- O líder ainda não lê os feedbacks que recebe do colaborador: `GET /feedbacks/recebidos` é só do receptor (RN11).
- Feedback anônimo não aparece em lista de enviados, porque o autor não é gravado.
- A consulta traz só os mais recentes (até 50). O histórico completo, com filtros e paginação, é o UC10 (RF10).
- Os limites (2000 e 300) contam **caracteres** do Python. No JavaScript, `texto.length` conta um emoji como 2. A tela da #52 deve contar com `[...texto].length` para bater com o back-end.
- Não existe ainda a gestão de equipes (quem lidera quem). As equipes vêm do banco ou do `seeds.py`.
- Fora do escopo: mudar o status dos pontos (acompanhamento do UC04), metas (UC05), e aviso por e-mail.

### Rastreabilidade

| Issue | Requisito | Caso de uso |
|-------|-----------|-------------|
| #50 | RF03, RF04 | UC03, UC04 |
| #51 | RF09 | UC09 |
| ADR-011 | RF12, RF13 | UC12, UC13 |

### Histórico

| Data | Autor(a) | Alteração |
|------|----------|-----------|
| 2026-12-08 | Fernando | Criação da documentação (parte Funcionamento) |
| 2026-12-08 | Fernando | Consulta dos feedbacks enviados e recebidos (#51) |
| 2026-12-09 | Enzo | Padrão Strategy no envio (ADR-011) e envio do colaborador ao líder, identificado ou anônimo (RF12, RF13), só na API |
