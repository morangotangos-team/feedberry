# Revisão cruzada dos artefatos

Cada artefato é revisado por um integrante diferente do autor. As revisões registradas aqui foram tiradas das aprovações dos pull requests (PRs) no GitHub: o revisor é quem aprovou o PR que colocou o artefato no repositório.

| | |
|---|---|
| **Issue** | [#34](https://github.com/morangotangos-team/feedberry/issues/34) |
| **Situação** | Conferido com o histórico de PRs da `develop` em 2026-12-01 |
| **Última atualização** | 2026-12-01 |

## 1. Checklist do revisor

1. **Conteúdo:** o artefato está completo e sem erros de digitação ou de informação.
2. **Fonte:** o que está escrito tem origem nas entrevistas, nos questionários, na pesquisa ou em uma decisão da equipe registrada.
3. **Coerência:** o artefato não contradiz os outros (mesmos códigos de UC, RF e RNF, mesmos nomes de atores).
4. **Repositório:** o arquivo está na pasta certa, com o PDF ao lado do original, e entrou por PR revisado.

## 2. Distribuição e resultado

Regras usadas para preencher a tabela:

- **Revisor(a)** e **Data** são de quem aprovou o PR e de quando aprovou.
- Uma aprovação só conta se o revisor for **diferente do autor**. Quando quem aprovou é o próprio autor, ou o PR foi mesclado sem aprovação, o resultado fica em branco e a observação diz o que falta.
- Quando o autor não está registrado, o resultado também fica em branco: sem o autor, não dá para conferir se o revisor é outra pessoa.

| # | Artefato | Autor(a) | Revisor(a) | Data | Resultado | Observações |
|---|----------|----------|------------|------|-----------|-------------|
| 1 | Processo de levantamento de requisitos | Paula | Fernando | 17/10/2026 | ☐ Aprovado ☑ Com ajustes | PR #1: ajuste pedido (seção 3) e corrigido no mesmo PR, depois aprovado |
| 2 | Pesquisa documental (LGPD e ISO/IEC 25010) | *a registrar* | Fernando | 17/11/2026 | ☐ Aprovado ☐ Com ajustes | Entrou pelo PR #33 (aprovado pelo Fernando). Falta registrar o autor |
| 3 | Transcrição da entrevista com o líder | Aimê | Fernando | 13/11/2026 | ☑ Aprovado ☐ Com ajustes | PR #22 |
| 4 | Transcrição da entrevista com o colaborador | Aimê | Fernando | 17/11/2026 | ☑ Aprovado ☐ Com ajustes | PR #32 (só o PDF; não há versão em `.md`) |
| 5 | Questionários e respostas | Fernando | | | ☐ Aprovado ☐ Com ajustes | Links dos formulários por commit direto (3d15f4d, 05/11/2026); respostas pelo PR #33, aprovado pelo próprio autor. Falta revisor |
| 6 | Síntese das entrevistas e dos questionários | Paula | Fernando | 17/11/2026 | ☑ Aprovado ☐ Com ajustes | PR #33 |
| 7 | BPMN do processo atual | Paula | Fernando | 17/11/2026 | ☑ Aprovado ☐ Com ajustes | PR #33 |
| 8 | Análise do sistema análogo (ABA+) | *a registrar* | Fernando | 17/11/2026 | ☐ Aprovado ☐ Com ajustes | Entrou pelo PR #33 (aprovado pelo Fernando). Falta registrar o autor |
| 9 | Análise dos artefatos (atores e casos de uso) | Paula | Fernando | 10/11/2026 | ☑ Aprovado ☐ Com ajustes | PR #11 |
| 10 | Diagrama de contexto | Paula | Fernando | 10/11/2026 | ☑ Aprovado ☐ Com ajustes | PR #11 |
| 11 | Diagrama de casos de uso | Paula | Fernando | 10/11/2026 | ☑ Aprovado ☐ Com ajustes | PR #11 |
| 12 | Fluxograma e casos de teste do login | Aimê | Fernando | 10/11/2026 | ☑ Aprovado ☐ Com ajustes | PR #4 |
| 13 | Requisitos funcionais | Paula | Fernando | 17/11/2026 | ☑ Aprovado ☐ Com ajustes | PR #32 |
| 14 | Requisitos não funcionais | Paula | Fernando | 17/11/2026 | ☑ Aprovado ☐ Com ajustes | PR #32 |
| 15 | Matriz de rastreabilidade | Paula | Fernando | 17/11/2026 | ☑ Aprovado ☐ Com ajustes | PR #32 |
| 16 | Protótipos | *a registrar* | Fernando | 17/11/2026 | ☐ Aprovado ☐ Com ajustes | Entrou pelo PR #33 (aprovado pelo Fernando). Falta registrar o autor |
| 17 | Documento Visão | *a registrar* | Fernando | 17/11/2026 | ☐ Aprovado ☐ Com ajustes | Entrou pelo PR #33 (aprovado pelo Fernando). Falta registrar o autor |
| 18 | UC03 Registrar e enviar feedback | Fernando | | | ☐ Aprovado ☐ Com ajustes | No Documento Visão (PR #33), aprovado pelo próprio autor. Falta revisor |
| 19 | UC10 Consultar histórico de feedbacks | Paula | Fernando | 17/11/2026 | ☑ Aprovado ☐ Com ajustes | No Documento Visão, PR #33 |
| 20 | UC05 Definir metas de desenvolvimento | Enzo | Fernando | 17/11/2026 | ☑ Aprovado ☐ Com ajustes | No Documento Visão, PR #33 |
| 21 | UC13 Enviar feedback anônimo ao líder | Aimê | Fernando | 17/11/2026 | ☑ Aprovado ☐ Com ajustes | No Documento Visão, PR #33 |
| 22 | UC07 Gerar painel de evolução da equipe | Matheus | Fernando | 17/11/2026 | ☑ Aprovado ☐ Com ajustes | No Documento Visão, PR #33 |
| 23 | Padrão de commit e GitFlow | Fernando | | | ☐ Aprovado ☐ Com ajustes | Criado por commit direto na `develop` (18038ab, 07/11/2026) e alterado nos PRs #8 e #49, os dois mesclados sem aprovação. Falta revisor |
| 24 | Organização do repositório | Paula | Fernando | 17/11/2026 | ☑ Aprovado ☐ Com ajustes | PR #33 |
| 25 | Documentação de funcionalidades (processo e template) | Fernando | | | ☐ Aprovado ☐ Com ajustes | PR #8, mesclado sem aprovação. Falta revisor |

**Resumo:** 17 artefatos revisados (16 aprovados direto e 1 com ajustes), 4 sem autor registrado e 4 sem revisor diferente do autor.

## 3. Ajustes pedidos

Ajustes pedidos nas revisões dos PRs e divergências entre artefatos encontradas nesta conferência (item 3 do checklist).

| # do artefato | Ajuste pedido | Revisor(a) | Corrigido em (PR ou data) |
|---------------|---------------|------------|---------------------------|
| 1 | Converter o processo para Markdown, para melhor visualização no GitHub | Fernando | PR #1 (17/10/2026) |
| 9 | A análise ainda diz que E1 e E2 estão "pendentes de transcrição" (seção 1), mas as duas transcrições já estão no repositório (PRs #22 e #32). Atualizar a situação e a coluna **Fonte** | Conferência de 01/12/2026 | Pendente |
| 14, 15 | Os requisitos não funcionais e a matriz dizem que a E2 "ainda não tem transcrição e não foi usada", mas a transcrição está no PR #32 e a síntese (artefato 6) já usa a E2 | Conferência de 01/12/2026 | Matriz: [#38](https://github.com/morangotangos-team/feedberry/issues/38). Requisitos não funcionais: pendente |
| 4 | A transcrição com o colaborador só existe em PDF. Os outros artefatos têm o original (`.md`) ao lado do PDF (item 4 do checklist) | Conferência de 01/12/2026 | Pendente |
| 12 | O fluxograma prevê as mensagens "Usuário não encontrado" (CT04) e "Senha incorreta" (CT05); o login responde com uma mensagem única (RNF03). Atualizar o fluxograma ou registrar a decisão | Conferência de 01/12/2026 | Pendente (também na seção 6 da matriz) |
| 2, 8, 16, 17 | Registrar o autor de cada artefato e confirmar que não é o Fernando, que aprovou o PR #33 | Conferência de 01/12/2026 | Pendente |
| 5, 18, 23, 25 | Pedir a revisão de um integrante diferente do Fernando | Conferência de 01/12/2026 | Pendente |

## 4. Assinaturas

| Integrante | Assinatura | Data |
|------------|------------|------|
| Fernando | | |
| Paula | | |
| Enzo | | |
| Aimê | | |
| Matheus | | |

## Histórico

| Data | Autor(a) | Alteração |
|------|----------|-----------|
| 2026-11-17 | Paula Silvério de Castro | Criação da revisão cruzada (PR #33) |
| 2026-12-01 | Paula Silvério de Castro | Correção pela issue #34: datas e revisores conferidos com os PRs, observação do artefato 23 corrigida, artefato 25 incluído, ajustes e divergências registrados na seção 3 |
