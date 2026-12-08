# Envio de feedback

| | |
|---|---|
| **Status** | Em revisão (só o back-end; a tela é a #52) |
| **Perfis** | Publicador (líder) |
| **Issue** | #50 |
| **Última atualização** | 2026-12-08 |

---

## 👤 Para o usuário

> 🚧 Esta parte será escrita com a tela de envio, na issue #52. Por enquanto o botão **Enviar feedback** da home do publicador ainda leva para "Tela em construção".

---

## ⚙️ Funcionamento

### Objetivo

Permitir que o **líder** (perfil publicador, [ADR-006](../Arquitetura/ADRs/ADR-006-perfil-da-conta.md)) envie um feedback a um **colaborador da própria equipe**, já com os **pontos de melhoria** que o colaborador vai acompanhar (RF03, que inclui o RF04; UC03, que inclui o UC04). O feedback e os pontos ficam nas tabelas `feedback` e `ponto_melhoria` (issue #13; ver [Banco de dados](../Arquitetura/banco-de-dados/README.md)).

### Contrato da API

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

**Exemplo** (PowerShell, com o servidor rodando e o usuário `lider@exemplo.com` do `seeds.py`):

```powershell
$s = New-Object Microsoft.PowerShell.Commands.WebRequestSession
Invoke-RestMethod -Method Post http://127.0.0.1:5000/auth/login -WebSession $s -ContentType "application/json" `
  -Body '{"email":"lider@exemplo.com","senha":"<senha>","perfil":"publicador"}'
Invoke-RestMethod http://127.0.0.1:5000/feedbacks/destinatarios -WebSession $s
Invoke-RestMethod -Method Post http://127.0.0.1:5000/feedbacks -WebSession $s -ContentType "application/json; charset=utf-8" `
  -Body '{"destinatario_id":2,"conteudo":"Texto","pontos_melhoria":["Ponto"]}'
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

### Arquivos envolvidos

| Arquivo | Responsabilidade |
|---------|------------------|
| `src/backend/controllers/feedback_controller.py` | Blueprint `/feedbacks`: lê o JSON, chama o service e converte as exceções em `400` e `403` |
| `src/backend/controllers/respostas.py` | Resposta `405` compartilhada com o controller de login |
| `src/backend/services/feedback_service.py` | Regras RN01 a RN09, com as exceções `ErroDeValidacao` e `AcessoNegado`, e o formato do feedback na API (`feedback_para_resposta`, reaproveitado pela #51) |
| `src/backend/repositories/feedback_repository.py` | Lista os colaboradores ativos da equipe de um líder e grava o feedback com os pontos em uma transação |
| `src/backend/config.py` | `MAX_CONTENT_LENGTH` de 64 KB: um feedback dentro das regras, mesmo cheio de acentos ou emojis, nunca recebe `413` |
| `src/backend/tests/test_feedback_envio.py` | Testes das duas rotas e da transação |

### Limitações conhecidas

- Ainda não há tela: o front-end entra na #52.
- Os limites (2000 e 300) contam **caracteres** do Python. No JavaScript, `texto.length` conta um emoji como 2. A tela da #52 deve contar com `[...texto].length` para bater com o back-end.
- Não existe ainda a gestão de equipes (quem lidera quem). As equipes vêm do banco ou do `seeds.py`.
- Fora do escopo: listar enviados e recebidos (#51), mudar o status dos pontos (acompanhamento do UC04), metas (UC05), feedback do colaborador para o líder e anônimo (UC12 e UC13, adiados pelo ADR-006) e aviso por e-mail.

### Rastreabilidade

| Issue | Requisito | Caso de uso |
|-------|-----------|-------------|
| #50 | RF03, RF04 | UC03, UC04 |

### Histórico

| Data | Autor(a) | Alteração |
|------|----------|-----------|
| 2026-12-08 | Fernando | Criação da documentação (parte Funcionamento) |
