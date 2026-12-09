# Envio e consulta de feedback

| | |
|---|---|
| **Status** | Em revisão (só o back-end; as telas são a #52 e a #53) |
| **Perfis** | Publicador (líder) / Receptor (colaborador) |
| **Issue** | #50 (envio), #51 (consulta) |
| **Última atualização** | 2026-12-08 |

---

## 👤 Para o usuário

> 🚧 Esta parte será escrita com as telas: a de envio e a home do publicador na #52, e a home do receptor na #53. Por enquanto o botão **Enviar feedback** da home do publicador ainda leva para "Tela em construção", e as duas homes mostram dados de exemplo.

---

## ⚙️ Funcionamento

### Objetivo

**Envio** (#50): permitir que o **líder** (perfil publicador, [ADR-006](../Arquitetura/ADRs/ADR-006-perfil-da-conta.md)) envie um feedback a um **colaborador da própria equipe**, já com os **pontos de melhoria** que o colaborador vai acompanhar (RF03, que inclui o RF04; UC03, que inclui o UC04). O feedback e os pontos ficam nas tabelas `feedback` e `ponto_melhoria` (issue #13; ver [Banco de dados](../Arquitetura/banco-de-dados/README.md)).

**Consulta** (#51): cada lado consulta os próprios feedbacks. O líder vê os que **enviou** e o colaborador vê os que **recebeu**, com os pontos de melhoria (RF09, UC09). Essas rotas vão substituir os dados de exemplo (`dados-mock.js`) das duas homes.

### Contrato da API: envio

As duas rotas exigem sessão (`@login_obrigatorio`, issue #42, [ADR-009](../Arquitetura/ADRs/ADR-009-sessao-por-cookie-assinado.md)).

| Método e rota | Quem usa | Resposta |
|---|---|---|
| `GET /feedbacks/destinatarios` | Publicador | `200` `{"sucesso": true, "destinatarios": [{"id": 2, "nome": "..."}]}`, em ordem alfabética |
| `POST /feedbacks` | Publicador | `201` `{"sucesso": true, "feedback": {...}}` · `400` · `401` · `403` |

**Corpo do `POST /feedbacks`**:

```json
{
  "destinatario_id": 2,
  "conteudo": "Texto do feedback",
  "pontos_melhoria": ["Primeiro ponto", "Segundo ponto"]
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
| Conta com perfil receptor (nas duas rotas) | `403` | "Só o publicador pode enviar feedbacks." |
| Corpo que não é um objeto JSON | `400` | "Envie o feedback em JSON." |
| Destinatário vazio, inexistente, inativo, de outra equipe ou o próprio líder | `400` | "Escolha um colaborador da sua equipe." |
| Conteúdo vazio ou só com espaços | `400` | "Escreva o feedback." |
| Conteúdo com mais de 2000 caracteres | `400` | "O feedback pode ter no máximo 2000 caracteres." |
| Nenhum ponto de melhoria | `400` | "Registre pelo menos um ponto de melhoria." |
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
| RN01 | Só quem entrou com o perfil **publicador** (papel `LIDER`) envia feedback e lista os destinatários. O receptor recebe `403`. |
| RN02 | O destinatário precisa ser um **colaborador** (papel `COLABORADOR`) **ativo** da equipe que o usuário logado lidera (`equipe.lider_id`). O líder não envia para si mesmo. |
| RN03 | Destinatário vazio, inexistente, inativo, de outra equipe ou o próprio líder recebem **a mesma mensagem**, para a API não revelar quem existe. |
| RN04 | O `tipo` é sempre `LIDER_PARA_COLABORADOR` e o `anonimo` é sempre `false`. O front-end não escolhe esses campos: se mandar, eles são ignorados. O autor é sempre o usuário da sessão. |
| RN05 | O conteúdo é obrigatório e tem no máximo 2000 caracteres. |
| RN06 | Cada feedback tem de 1 a 10 pontos de melhoria, cada um com 1 a 300 caracteres. Os pontos nascem com o status `ABERTO` e ficam na ordem em que foram enviados. |
| RN07 | O conteúdo e os pontos são gravados sem os espaços das pontas. Os limites de tamanho valem depois disso. |
| RN08 | O feedback e os pontos são gravados na **mesma transação**: ou grava tudo, ou nada. |
| RN09 | `GET /feedbacks/destinatarios` lista os colaboradores ativos da equipe em ordem alfabética, sem diferenciar acentos nem maiúsculas ("Ágata" vem antes de "Zeca"). Líder sem equipe, ou com equipe sem colaboradores, recebe a lista vazia (`200`). |
| RN10 | Cada pessoa vê **só os próprios** feedbacks: o publicador, os que escreveu (`autor_id`); o receptor, os que recebeu (`destinatario_id`). O id vem da sessão, nunca da URL. |
| RN11 | Perfil errado (receptor em `/enviados`, publicador em `/recebidos`) recebe `403`. |
| RN12 | Os feedbacks vêm do mais novo para o mais antigo (`criado_em` e, no empate, `id`, decrescentes). Os pontos de cada feedback vêm na ordem em que foram criados. |
| RN13 | Feedback **anônimo** nunca traz o autor: `autor` é `null`. No MVP o colaborador não recebe anônimos, mas a regra já fica garantida para o UC13. |
| RN14 | O `resumo` conta todos os feedbacks da pessoa, sem o `limite`. Pessoa sem feedbacks recebe a lista vazia e o resumo zerado (`200`). |
| RN15 | A consulta faz sempre o mesmo número de acessos ao banco, não importa quantos feedbacks existam: os pontos vêm todos de uma vez (sem N+1). |

### Arquivos envolvidos

| Arquivo | Responsabilidade |
|---------|------------------|
| `src/backend/controllers/feedback_controller.py` | Blueprint `/feedbacks` (envio e consulta): lê o JSON e o `limite`, chama o service e converte as exceções em `400` e `403` |
| `src/backend/controllers/respostas.py` | Resposta `405` compartilhada com o controller de login |
| `src/backend/services/feedback_service.py` | Regras RN01 a RN14, com as exceções `ErroDeValidacao` e `AcessoNegado`. `feedback_para_resposta` é a única função que monta o JSON de um feedback (visões de quem enviou e de quem recebeu) |
| `src/backend/repositories/feedback_repository.py` | Lista os colaboradores ativos da equipe de um líder, grava o feedback com os pontos em uma transação e consulta os enviados e recebidos (com `joinedload` e `selectinload`) e as contagens do resumo |
| `src/backend/config.py` | `MAX_CONTENT_LENGTH` de 64 KB: um feedback dentro das regras, mesmo cheio de acentos ou emojis, nunca recebe `413` |
| `src/backend/tests/test_feedback_envio.py` | Testes do envio e da transação |
| `src/backend/tests/test_feedback_consulta.py` | Testes da consulta, do resumo, do `limite` e do número de consultas ao banco |

### Limitações conhecidas

- Ainda não há tela: o front-end entra na #52 (publicador) e na #53 (receptor).
- A consulta traz só os mais recentes (até 50). O histórico completo, com filtros e paginação, é o UC10 (RF10).
- Os limites (2000 e 300) contam **caracteres** do Python. No JavaScript, `texto.length` conta um emoji como 2. A tela da #52 deve contar com `[...texto].length` para bater com o back-end.
- Não existe ainda a gestão de equipes (quem lidera quem). As equipes vêm do banco ou do `seeds.py`.
- Fora do escopo: mudar o status dos pontos (acompanhamento do UC04), metas (UC05), feedback do colaborador para o líder e anônimo (UC12 e UC13, adiados pelo ADR-006) e aviso por e-mail.

### Rastreabilidade

| Issue | Requisito | Caso de uso |
|-------|-----------|-------------|
| #50 | RF03, RF04 | UC03, UC04 |
| #51 | RF09 | UC09 |

### Histórico

| Data | Autor(a) | Alteração |
|------|----------|-----------|
| 2026-12-08 | Fernando | Criação da documentação (parte Funcionamento) |
| 2026-12-08 | Fernando | Consulta dos feedbacks enviados e recebidos (#51) |
