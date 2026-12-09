# ADR-010: Singleton no gerenciador da conexão com o banco

- **Status:** Proposto
- **Data:** 2026-12-08
- **Quem decidiu:** Fernando (gerente de projetos), na issue de origem
- **Origem:** [#62](https://github.com/morangotangos-team/feedberry/issues/62)
- **Relacionados:** [ADR-007](ADR-007-orm-e-banco-de-dados.md) (ORM e banco), [ADR-008](ADR-008-camadas-do-backend-em-pastas.md) (camadas do back-end)

> A issue #62 sugeria o número ADR-009, mas ele já estava em uso pela [sessão por cookie assinado](ADR-009-sessao-por-cookie-assinado.md). Por isso este ADR é o 010.

## Contexto

Desde o [ADR-007](ADR-007-orm-e-banco-de-dados.md), o gerenciador do banco era criado em `src/backend/extensions.py` como uma variável de módulo (`db = SQLAlchemy(...)`). Cada parte do código a importava direto (`from extensions import db`) ou usava `db.session` como sessão padrão (`UsuarioRepository`, `seeds.py`).

Na prática já havia uma instância só, porque o Python carrega um módulo uma vez. Mas isso não estava explícito: nada impedia alguém de criar um segundo `SQLAlchemy()`, por exemplo em um repositório novo das issues [#50](https://github.com/morangotangos-team/feedberry/issues/50) e [#51](https://github.com/morangotangos-team/feedberry/issues/51). Os modelos registrados em uma instância não apareceriam na outra, e as migrações deixariam de enxergar as tabelas.

Ao mesmo tempo, nem tudo do banco pode ser único. Os testes criam um app novo, com um banco `sqlite://` em memória, em cada teste. E o Flask atende várias requisições ao mesmo tempo, cada uma com a sua transação.

## Decisão

O gerenciador do banco segue o padrão de projeto **Singleton**: a classe `ConexaoBanco`, em `src/backend/extensions.py`, tem uma única instância na aplicação inteira e um único ponto de acesso.

- `ConexaoBanco.obter()` devolve sempre a mesma instância. `ConexaoBanco()` também devolve a mesma instância (o `__new__` reaproveita a que já existe).
- A criação é protegida por um `threading.Lock`, com verificação dupla, para que duas threads não criem duas instâncias ao mesmo tempo.
- A instância tem os atributos `db` (o `SQLAlchemy` com a `CONVENCAO_DE_NOMES`), `migrate` (o `Migrate`) e `sessao` (atalho para `db.session`).
- `iniciar(app)` liga o banco e as migrações a um app (`db.init_app` e `migrate.init_app`). Pode ser chamado para vários apps, o que os testes precisam.
- `db` e `migrate` continuam existindo em `extensions.py`, mas como **apelidos** para `ConexaoBanco.obter().db` e `ConexaoBanco.obter().migrate`. Eles apontam para a mesma instância, então os 6 modelos (`db.Model`) e o `migrations/env.py` não mudaram.
- O *listener* que liga o `PRAGMA foreign_keys=ON` no SQLite continua igual.

### O que é e o que não é instância única

| Deve ser instância única | **Não** deve ser instância única |
|---|---|
| O gerenciador do banco (`SQLAlchemy` com a convenção de nomes e o *listener* do `PRAGMA foreign_keys`) | A **sessão** (`Session`): continua sendo uma por requisição ou thread (`scoped_session` do Flask-SQLAlchemy) |
| O ponto de acesso usado por repositórios, *seed* e testes | A **conexão** do banco: continua vindo do *pool* do *engine* |
| | O *engine* e a URL do banco: continuam sendo criados por app no `iniciar`. Se ficassem fixos no Singleton, os testes, que criam um app novo com `sqlite://` em cada teste, passariam a dividir o mesmo banco |

> ⚠️ Compartilhar uma sessão ou uma conexão entre requisições é um erro clássico ao aplicar Singleton em banco. Com o Flask atendendo várias requisições ao mesmo tempo, isso misturaria as transações de usuários diferentes.

### Regras para o código

- Só existe **um** `SQLAlchemy()` no código, em `extensions.py`. O teste `test_codigo_cria_um_unico_sqlalchemy` falha se aparecer outro.
- Nenhum repositório, serviço ou *seed* cria a própria conexão. A sessão padrão é `ConexaoBanco.obter().sessao`, e o construtor continua aceitando uma sessão por parâmetro, para os testes:

```python
from extensions import ConexaoBanco

class FeedbackRepository:
    def __init__(self, sessao=None):
        self.sessao = sessao if sessao is not None else ConexaoBanco.obter().sessao
```

- O Singleton vale só para o gerenciador do banco. Serviços e repositórios continuam sendo criados normalmente.

## Consequências

- **Positivas:**
  - A regra "um gerenciador só" fica escrita no código e testada, e não depende de alguém lembrar dela.
  - Os repositórios novos têm um jeito certo de pegar a sessão, igual ao do `UsuarioRepository`.
  - Os modelos, as migrações e o esquema do banco não mudaram (`flask db migrate` não gera migração nova).
- **Negativas:**
  - Há dois jeitos de chegar à mesma instância: `ConexaoBanco.obter()` e os apelidos `db` e `migrate`. Quem lê o código precisa saber que são a mesma coisa (por isso o comentário em `extensions.py`).
  - Um Singleton é um estado global: um teste que troque a instância precisa devolver a original no fim (o teste das threads usa o `monkeypatch` para isso).
- **A observar:**
  - Se alguém guardar `db.session()` (a sessão de verdade) em um atributo de classe ou de módulo, a sessão passa a ser dividida entre requisições. Guarde o `scoped_session` (`ConexaoBanco.obter().sessao`) ou receba a sessão por parâmetro.
  - Se o projeto crescer e precisar de vários bancos ao mesmo tempo, rever esta decisão.

## Alternativas consideradas

| Alternativa | Por que não foi escolhida |
|-------------|---------------------------|
| Manter só a variável de módulo (`db = SQLAlchemy(...)`) | Já é um Singleton implícito do Python, mas sem a regra explícita: nada no código ou nos testes impede um segundo `SQLAlchemy()` |
| Injeção de dependência pura (um *container* que entrega o banco para cada classe) | Mais flexível, mas o projeto é pequeno para um *container*. Os repositórios já aceitam a sessão por parâmetro, que é a parte da injeção que os testes usam |
| *Factory* de sessão (uma função que cria uma sessão nova a cada chamada) | Resolve a criação da sessão, mas não a do gerenciador, que é o que precisava ser único. O Flask-SQLAlchemy já entrega uma sessão por requisição com o `scoped_session` |
