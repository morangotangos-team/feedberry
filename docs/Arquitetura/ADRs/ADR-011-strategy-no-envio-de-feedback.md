# ADR-011: Strategy no envio de feedback

- **Status:** Proposto
- **Data:** 2026-12-09
- **Quem decidiu:** Enzo e Matheus (apresentação do padrão Strategy na disciplina). Fernando (gerente de projetos) confirmou na revisão do PR #70 que, no MVP, só o envio do líder fica exposto na API (opção A)
- **Origem:** apresentação "Padrão de projeto Strategy" (Enzo e Matheus); [PR #70](https://github.com/morangotangos-team/feedberry/pull/70)
- **Relacionados:** [ADR-006](ADR-006-perfil-da-conta.md) (perfil da conta), [ADR-008](ADR-008-camadas-do-backend-em-pastas.md) (camadas do back-end), [ADR-010](ADR-010-singleton-na-conexao-com-o-banco.md) (Singleton, o outro padrão de projeto do back-end)

## Contexto

O modelo de dados já prevê três jeitos de enviar um feedback (`models/feedback.py` e `models/enums.py`):

| Tipo | Quem envia | Para quem | Autor guardado | Requisito |
|---|---|---|---|---|
| Líder → colaborador | líder (publicador) | colaborador da equipe dele | sim | RF03, RF04 (UC03, UC04) |
| Colaborador → líder | colaborador (receptor) | o líder da equipe dele | sim | RF12 (UC12) |
| Anônimo | colaborador (receptor) | o líder da equipe dele | **não** (RNF04) | RF13 (UC13) |

A tarefa é sempre a mesma (validar e gravar um feedback), mas três partes mudam de um tipo para outro: **quem pode receber**, **se os pontos de melhoria são obrigatórios** e **o que vai para o banco** (`tipo`, `autor_id` e `anonimo`).

Até a issue #50, o `FeedbackService.enviar` só conhecia o primeiro tipo, com essas regras escritas direto no método. Acrescentar os outros dois do mesmo jeito levaria a um `if tipo == ... elif ...` dentro do `enviar` e do `_validar_destinatario`. Cada tipo novo (por exemplo, feedback entre colegas ou do líder para o gestor, citado no ADR-006) exigiria mexer de novo no mesmo método e testar de novo os tipos que já funcionavam.

## Decisão

O envio de feedback segue o padrão de projeto **Strategy** (GAMMA et al., 2000). Cada tipo de feedback é uma estratégia, em `src/backend/services/estrategias_envio.py`.

| Papel no padrão | No FeedBerry |
|---|---|
| **Strategy** (interface) | `EstrategiaEnvioFeedback` (classe abstrata): `perfil`, `exige_pontos_melhoria`, `mensagem_destinatario_invalido`, `destinatarios(repositorio, autor_id)` e `montar(autor_id)` |
| **Estratégias concretas** | `EnvioLiderParaColaborador`, `EnvioColaboradorParaLider` e `EnvioAnonimoParaLider` |
| **Contexto** | `FeedbackService` (`services/feedback_service.py`): recebe a estratégia com `definir_estrategia()` (ou no construtor) e, em `enviar` e `listar_destinatarios`, só chama os métodos dela, sem nenhum `if` de tipo |
| **Cliente** | `feedback_controller.py`: confere se o perfil tem o envio liberado (`PERFIS_COM_ENVIO_NA_API`), chama `escolher_estrategia(perfil, anonimo)` com o perfil da sessão e o `anonimo` do corpo, e entrega a estratégia ao contexto |

```mermaid
classDiagram
    class FeedbackService {
        -estrategia: EstrategiaEnvioFeedback
        +definir_estrategia(estrategia)
        +listar_destinatarios(usuario)
        +enviar(usuario, dados)
    }
    class EstrategiaEnvioFeedback {
        <<abstract>>
        +perfil
        +exige_pontos_melhoria
        +mensagem_destinatario_invalido
        +destinatarios(repositorio, autor_id)*
        +montar(autor_id)*
    }
    class EnvioLiderParaColaborador
    class EnvioColaboradorParaLider
    class EnvioAnonimoParaLider
    class feedback_controller {
        <<cliente>>
        escolher_estrategia(perfil, anonimo)
    }
    FeedbackService o--> EstrategiaEnvioFeedback : usa
    EstrategiaEnvioFeedback <|-- EnvioLiderParaColaborador
    EstrategiaEnvioFeedback <|-- EnvioColaboradorParaLider
    EstrategiaEnvioFeedback <|-- EnvioAnonimoParaLider
    feedback_controller ..> FeedbackService : entrega a estratégia
    feedback_controller ..> EstrategiaEnvioFeedback : cria
```

O que cada estratégia define:

| Estratégia | `perfil` | `destinatarios()` | Pontos de melhoria | `montar()` |
|---|---|---|---|---|
| `EnvioLiderParaColaborador` | publicador | colaboradores ativos da equipe (`listar_colaboradores_da_equipe`) | obrigatórios (1 a 10) | `LIDER_PARA_COLABORADOR`, autor = líder, `anonimo` falso |
| `EnvioColaboradorParaLider` | receptor | o líder ativo da equipe (`listar_lider_do_colaborador`) | opcionais (0 a 10) | `COLABORADOR_PARA_LIDER`, autor = colaborador, `anonimo` falso |
| `EnvioAnonimoParaLider` | receptor | o líder ativo da equipe | opcionais (0 a 10) | `COLABORADOR_PARA_LIDER`, autor **não gravado** (`None`), `anonimo` verdadeiro |

O que continua no contexto, porque vale para todos os tipos: o conteúdo (obrigatório, até 2000 caracteres), o formato dos pontos (lista, até 10, cada um com até 300 caracteres), a gravação em uma transação só e o formato da resposta (`feedback_para_resposta`).

### Envio exposto na API no MVP

O grupo decidiu que o MVP é só o **envio do líder** e o **recebimento do colaborador** ([ADR-006](ADR-006-perfil-da-conta.md): "o colaborador não publica"). Por isso, as três estratégias existem e são testadas, mas a API só expõe a do líder:

| Estratégia | Existe no código | Exposta na API no MVP |
|---|---|---|
| `EnvioLiderParaColaborador` | Sim | **Sim** (`POST /feedbacks` e `GET /feedbacks/destinatarios`) |
| `EnvioColaboradorParaLider` | Sim | **Não**: o receptor recebe `403` |
| `EnvioAnonimoParaLider` | Sim | **Não**: o receptor recebe `403` |

O bloqueio fica no cliente (`feedback_controller.py`), na tupla `PERFIS_COM_ENVIO_NA_API = ("publicador",)`, e vem **antes** de `escolher_estrategia`. Assim o receptor recebe sempre `403` com "Só o publicador pode enviar feedbacks.", como antes do padrão, e nunca um `400` com as regras de um envio que ainda não existe. Para liberar o RF12 e o RF13 depois, basta incluir `"receptor"` na tupla (e criar a tela).

### Regras da escolha (cliente)

- **Publicador:** sempre `EnvioLiderParaColaborador`. Um `anonimo` no corpo é ignorado, como já era antes (RN04 de `envio-de-feedback.md`).
- **Receptor** (quando for liberado na API): `EnvioAnonimoParaLider` só com o booleano `true`. Ausente ou `false` dá `EnvioColaboradorParaLider`. Qualquer outro valor (`"true"`, `1`, `"sim"`) é recusado com `400`, em vez de virar "identificado" sem querer e expor quem queria ficar anônimo.
- **Outro perfil:** `403`. No MVP, o receptor também recebe `403`, antes da escolha (ver "Envio exposto na API no MVP").
- O contexto confere de novo se o perfil da sessão é o da estratégia (`AcessoNegado`), para que um erro no cliente nunca deixe um receptor usar a estratégia do líder.

### Por que Strategy e não State

A escolha do tipo é **externa**: quem decide é a pessoa que envia (o perfil dela e a opção de anonimato). As estratégias não sabem umas das outras e não há transição de uma para outra. No State, o próprio objeto mudaria de comportamento ao mudar de estado interno, o que não acontece aqui.

## Consequências

- **Positivas:**
  - Um tipo novo de feedback é uma classe nova em `estrategias_envio.py` e uma linha em `escolher_estrategia`. O `FeedbackService` não muda (princípio aberto/fechado).
  - Cada estratégia é testada sozinha. O teste `test_trocar_a_estrategia_muda_o_envio_sem_mudar_o_contexto` usa o mesmo `FeedbackService` com duas estratégias.
  - O RF12 e o RF13 já têm a regra de negócio pronta e testada no service (`EnvioColaboradorParaLider` e `EnvioAnonimoParaLider`). Quando o grupo decidir liberá-los, a mudança no back-end é uma linha no controller.
  - O contrato da API não mudou: as mesmas rotas, os mesmos status e as mesmas mensagens de antes do padrão.
  - O anonimato, quando for liberado, fica garantido em três lugares: na estratégia (`autor_id` `None`), no banco (`CHECK autor_conforme_anonimato`) e na resposta (`feedback_para_resposta`, que nunca devolve o autor de um anônimo).
- **Negativas:**
  - Mais um arquivo e mais classes para entender um envio. Quem lê o `enviar` precisa abrir a estratégia para saber, por exemplo, se os pontos são obrigatórios.
  - Há código e testes de duas estratégias que a API ainda não usa. É o preço de deixá-las prontas para depois do MVP.
- **A observar:**
  - Liberar o RF12 e o RF13 depende de o grupo tirar o bloqueio do receptor, de uma tela de envio na home do receptor (pendência 3 da matriz de rastreabilidade) e das dúvidas 4 e 5 da análise dos artefatos (alcance do anonimato e quem vê os feedbacks).
  - O líder também não **lê** feedbacks recebidos: `GET /feedbacks/recebidos` é só do receptor (RN11 de `envio-de-feedback.md`). Quando o líder puder receber, a consulta precisa aceitar o publicador.
  - Feedback anônimo não aparece em nenhuma lista de "enviados", porque o autor não é gravado. É o comportamento esperado pelo RNF04.

## Alternativas consideradas

| Alternativa | Por que não foi escolhida |
|-------------|---------------------------|
| `if`/`elif` por tipo dentro do `FeedbackService.enviar` | É o problema que o padrão resolve: cada tipo novo mexe no mesmo método e obriga a testar de novo os tipos que já funcionavam |
| Um método por tipo no service (`enviar_ao_colaborador`, `enviar_ao_lider`, `enviar_anonimo`) | Evita o `if` dentro do método, mas repete a validação e a gravação em cada um, e o controller continuaria escolhendo o método com `if` |
| Uma rota por tipo (`POST /feedbacks/lider`, `POST /feedbacks/anonimo`) | Muda o contrato que a tela da #52 já usa e espalha a mesma regra por várias rotas |
| State | A escolha é feita por quem envia, não por uma mudança de estado interno do feedback (ver "Por que Strategy e não State") |

## Referências

- GAMMA, E.; HELM, R.; JOHNSON, R.; VLISSIDES, J. *Padrões de Projeto: soluções reutilizáveis de software orientado a objetos*. Porto Alegre: Bookman, 2000.
- REFACTORING.GURU. *Strategy*. Disponível em: https://refactoring.guru/pt-br/design-patterns/strategy. Acesso em: nov. 2026.
- ANTHROPIC. *Claude Code* (Claude Opus 5.5). Usado para implementar as estratégias, os testes e este ADR a partir da apresentação do grupo. Acesso em: 9 dez. 2026.
