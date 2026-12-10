# ADR-012: Administrador fixo e cadastro de contas em hierarquia

- **Status:** Proposto
- **Data:** 2026-12-09
- **Quem decidiu:** o grupo, registrado por Fernando na issue de origem
- **Origem:** [#76](https://github.com/morangotangos-team/feedberry/issues/76) (banco), [#77](https://github.com/morangotangos-team/feedberry/issues/77) (API), [#78](https://github.com/morangotangos-team/feedberry/issues/78) (telas); dúvida 2 da [análise dos artefatos](../../Artefatos_Requisitos/analise/Analise%20dos%20artefatos.md)
- **Relacionados:** [ADR-006](ADR-006-perfil-da-conta.md) (perfil da conta), [ADR-007](ADR-007-orm-e-banco-de-dados.md) (ORM e banco), [ADR-010](ADR-010-singleton-na-conexao-com-o-banco.md) (Singleton na conexão)

## Contexto

O RF02 (UC02 Criar conta) estava sem issue na matriz de rastreabilidade. As contas só nasciam pelo `seeds.py`.

O fluxograma de login oferece "Criar conta" quando o e-mail não existe (CT04), mas a análise deixou em aberto **quem cria as contas** (dúvida 2): cadastro livre ou feito por um administrador/RH. Se houvesse administrador, ele entraria como um ator novo.

Três pontos pesavam:

- O FeedBerry só funciona com **equipes**: o feedback do líder vai para os colaboradores da equipe que ele lidera (`equipe.lider_id`). Uma conta solta, sem equipe, não consegue enviar nem receber feedback.
- O login usa uma **mensagem única** para qualquer erro (RNF03). Oferecer "Criar conta" quando o e-mail não existe revelaria quais e-mails estão cadastrados.
- O modelo tinha só os papéis `COLABORADOR` e `LIDER`, e o [dicionário de dados](../banco-de-dados/README.md) já previa um papel novo caso a dúvida 2 terminasse em administrador.

## Decisão

**Não existe cadastro livre. As contas são criadas em hierarquia: administrador → líder → colaborador.**

| Papel | Quem cria | Equipe | Perfil no login (ADR-006) |
|---|---|---|---|
| `ADMIN` | Comando de instalação `flask criar-admin`, uma vez só | Nenhuma | `admin` (entra na #77) |
| `LIDER` | O administrador | Uma equipe nova, criada junto | `publicador` |
| `COLABORADOR` | O líder | A equipe do líder que cadastrou | `receptor` |

1. **Administrador fixo e inalterável.** Existe um só, criado na instalação pelo comando `flask criar-admin` (`src/backend/comandos.py`), que lê `ADMIN_NOME`, `ADMIN_EMAIL` e `ADMIN_SENHA` do ambiente. Nunca é criado pela API nem pelo seed. Depois de criado, não muda nome, e-mail, senha, papel nem `ativo`, e não é apagado.
2. **O administrador cadastra os líderes.** Cada líder nasce com a própria equipe, na mesma transação.
3. **O líder cadastra os colaboradores** da própria equipe.
4. **A tela de login não ganha o link "Criar conta".**
5. **Quem cadastrou fica registrado** em `usuario.criado_por_id`.

### Onde cada regra é garantida

| Regra | Onde |
|---|---|
| No máximo um administrador | Banco: índice único parcial `ux_usuario_admin_unico` em `papel` com `WHERE papel = 'ADMIN'` (igual no SQLite e no PostgreSQL) |
| O administrador não pertence a equipe | Banco: `CHECK ck_usuario_admin_sem_equipe` (`papel <> 'ADMIN' OR equipe_id IS NULL`) |
| O administrador não lidera equipe | Modelo: evento `before_flush` em `models/equipe.py` (`AdministradorSemEquipe`), porque depende do papel guardado em outra tabela |
| O administrador é inalterável, e nenhuma conta vira administrador | Modelo: evento `before_update` em `models/usuario.py` (`AdministradorInalteravel`). O `before_delete` que já existia impede a exclusão |
| E-mail único, mesmo entre contas desativadas | Banco: `UNIQUE` em `usuario.email` (já existia) |
| Quem cadastrou | Banco: `usuario.criado_por_id`, FK para `usuario.id` com `ON DELETE RESTRICT`. Nulo para o administrador e para as contas anteriores (inclusive as do seed) |
| Admin só cadastra líder; líder só cadastra colaborador na própria equipe | Camada de serviço ([#77](https://github.com/morangotangos-team/feedberry/issues/77)) |

## Consequências

- **Positivas:**
  - Toda conta nasce já ligada a uma equipe (o líder com a dele, o colaborador com a do líder), então pode usar o FeedBerry logo no primeiro acesso.
  - Sem cadastro livre, o login não precisa revelar se um e-mail existe: a mensagem única do RNF03 continua valendo.
  - As regras que não dependem de contexto ficam no banco e valem até para quem acessa o banco sem passar pela aplicação.
  - O `criado_por_id` permite saber quem trouxe cada pessoa para o sistema.
- **Negativas:**
  - Alguém precisa rodar o `flask criar-admin` na instalação. Sem ele, ninguém consegue cadastrar líderes.
  - O administrador não pode ser corrigido depois de criado (nem trocar a senha). Corrigir exige mexer no banco à mão.
  - O fluxograma de login (CT04, "Criar conta") fica diferente do sistema e precisa ser atualizado.
  - No SQLite, a migração recria a tabela `usuario`. Ela desliga a checagem de chaves estrangeiras só durante a recriação e confere tudo no fim (`PRAGMA foreign_key_check`).
- **A observar:**
  - Trocar a senha no primeiro acesso, "Esqueci minha senha", editar, desativar ou mudar alguém de equipe ficam fora desta decisão.
  - Mais de um administrador, ou um papel de RH/gestor, exigiria rever o índice único e este ADR.
  - O downgrade da migração é recusado se já existir um administrador, para não apagar essa conta sem aviso.

## Alternativas consideradas

As opções vêm da [#76](https://github.com/morangotangos-team/feedberry/issues/76), que não registra os motivos de cada uma. Os motivos abaixo foram escritos no PR desta issue, a partir do contexto, e precisam ser confirmados pelo grupo na revisão.

| Alternativa | Por que não foi escolhida |
|-------------|---------------------------|
| Cadastro livre só como colaborador | A conta nasceria sem equipe e sem líder, então não conseguiria usar o sistema até alguém ligá-la a uma equipe. O link "Criar conta" no login também revelaria quais e-mails existem (RNF03) |
| Cadastro com código da equipe | Exigiria criar, distribuir e invalidar códigos, e quem tivesse o código entraria sem ninguém conferir |
| Cadastro livre escolhendo o perfil | Qualquer pessoa poderia se declarar líder e passar a enviar feedback para colaboradores |
