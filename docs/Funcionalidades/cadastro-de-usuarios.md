# Cadastro de usuários

| | |
|---|---|
| **Status** | Em revisão (só o back-end; as telas são a #78) |
| **Perfis** | Admin (administrador) / Publicador (líder) |
| **Issue** | #76 (banco de dados), #77 (API), #78 (telas); decisão em [ADR-012](../Arquitetura/ADRs/ADR-012-administrador-fixo-e-cadastro-de-contas.md) |
| **Última atualização** | 2026-12-10 |

---

## 👤 Para o usuário

> 🚧 Esta parte será escrita com as telas de cadastro e o acesso do administrador, na #78. Por enquanto o cadastro só existe na API.

---

## ⚙️ Funcionamento

### Objetivo

Permitir que as contas sejam criadas pelo próprio FeedBerry, sem depender do `seeds.py`, e sempre dentro de uma equipe. Não há cadastro livre ([ADR-012](../Arquitetura/ADRs/ADR-012-administrador-fixo-e-cadastro-de-contas.md)). As contas são criadas em hierarquia:

```text
administrador (fixo, criado na instalação com flask criar-admin)
  └── líder (publicador), que nasce com a sua equipe
        └── colaborador (receptor), sempre na equipe do líder que o cadastrou
```

| Quem está logado | Perfil | O que pode fazer |
|------------------|--------|------------------|
| Administrador | `admin` | Listar e cadastrar líderes. Não envia nem recebe feedback |
| Líder | `publicador` | Listar e cadastrar os colaboradores da própria equipe |
| Colaborador | `receptor` | Nada no cadastro |

O administrador é criado uma vez só, pelo comando `flask criar-admin` (issue #76; ver [Banco de dados](../Arquitetura/banco-de-dados/README.md)). Nenhuma rota da API cria, altera ou desativa o administrador.

### Como rodar e testar

A partir de `src/backend`, com o banco atualizado (`flask db upgrade`) e o administrador criado (`flask criar-admin`):

```bash
python app.py
python -m pytest tests/test_usuario_cadastro.py   # só os testes do cadastro
python -m pytest                                  # todos os testes
```

O administrador entra pelo `POST /auth/login` com `"perfil": "admin"` (ver [Login](login.md)). A tela de login ainda não tem a aba do administrador (#78).

### Contrato da API

Todas as rotas exigem sessão (`login_obrigatorio`, #42). Sem sessão, respondem `401` com a mesma mensagem do login: `"Sessão expirada. Entre novamente."`.

| Método e rota | Quem usa | Resposta |
|---------------|----------|----------|
| `GET /usuarios/lideres` | Admin | `200` `{"sucesso": true, "lideres": [{"id", "nome", "email", "ativo", "equipe": {"id", "nome"}, "total_colaboradores"}]}`, em ordem alfabética |
| `POST /usuarios/lideres` | Admin | `201` `{"sucesso": true, "usuario": {...}}` · `400` · `401` · `403` · `409` |
| `GET /usuarios/colaboradores` | Publicador | `200` `{"sucesso": true, "equipe": {"id", "nome"}, "colaboradores": [{"id", "nome", "email", "ativo", "criado_em"}]}`, em ordem alfabética |
| `POST /usuarios/colaboradores` | Publicador | `201` `{"sucesso": true, "usuario": {...}}` · `400` · `401` · `403` · `409` |

Em `GET /usuarios/lideres`, `equipe` é `null` para um líder sem equipe, e `total_colaboradores` conta só os colaboradores ativos. Em `GET /usuarios/colaboradores`, a lista traz os colaboradores ativos e desativados da equipe do líder logado.

Corpo do `POST /usuarios/lideres`:

```json
{
  "nome": "Líder de Teste",
  "email": "lider@empresa.com",
  "senha": "senha-inicial-123",
  "equipe": "Time de Produto"
}
```

Corpo do `POST /usuarios/colaboradores` (a equipe é sempre a do líder logado, nunca vem do front):

```json
{
  "nome": "Colaborador de Teste",
  "email": "colaborador@empresa.com",
  "senha": "senha-inicial-123"
}
```

O `usuario` devolvido no `201` (nunca com a senha nem o hash):

```json
{
  "id": 7,
  "nome": "Colaborador de Teste",
  "email": "colaborador@empresa.com",
  "perfil": "receptor",
  "equipe": { "id": 2, "nome": "Time de Produto" },
  "criado_em": "2026-12-09T14:30:00Z"
}
```

`criado_em` vem sempre em UTC, no formato `AAAA-MM-DDTHH:MM:SSZ`.

**Erros:**

| Situação | Status | `mensagem` |
|----------|--------|------------|
| Sem sessão | `401` | `"Sessão expirada. Entre novamente."` |
| Rotas de líderes sem ser admin | `403` | `"Só o administrador pode cadastrar líderes."` |
| Rotas de colaboradores sem ser publicador | `403` | `"Só o líder pode cadastrar colaboradores."` |
| Corpo não é JSON (ou é JSON, mas não um objeto) | `400` | `"Envie os dados do usuário em JSON."` |
| Nome vazio ou com mais de 120 caracteres | `400` | `"Informe o nome (até 120 caracteres)."` |
| E-mail vazio, inválido ou com mais de 254 caracteres | `400` | `"E-mail inválido."` |
| Senha com menos de 8 ou mais de 128 caracteres | `400` | `"A senha deve ter de 8 a 128 caracteres."` |
| Nome da equipe vazio ou com mais de 120 caracteres (só líder) | `400` | `"Informe o nome da equipe (até 120 caracteres)."` |
| E-mail já usado, inclusive por conta desativada | `409` | `"Já existe uma conta com este e-mail."` |
| Nome de equipe já usado (sem diferenciar maiúsculas) | `409` | `"Já existe uma equipe com este nome."` |
| Líder sem equipe tentando listar ou cadastrar | `409` | `"Você ainda não tem uma equipe. Fale com o administrador."` |
| `PUT`, `PATCH` ou `DELETE` | `405` | `"Método não permitido. Use GET, POST."`, com o cabeçalho `Allow: GET, POST` |

O `403` é conferido antes do corpo: quem não tem o perfil recebe `403` mesmo mandando um corpo inválido. Os erros de validação seguem a ordem nome → e-mail → senha → equipe, e só o primeiro é devolvido.

> ℹ️ O `409` de e-mail revela que o e-mail existe. Aqui é aceitável porque só o administrador e os líderes logados chegam nessas rotas (diferente do login, RN04 de [login.md](login.md)).

### Regras de negócio

| # | Regra |
|---|-------|
| RN01 | Não há cadastro livre. Só o perfil `admin` cadastra e lista líderes, e só o perfil `publicador` (papel `LIDER`) cadastra e lista colaboradores. |
| RN02 | O papel da conta nova vem da rota, nunca do corpo: `papel`, `perfil`, `equipe_id`, `ativo` e `criado_por_id` enviados pelo front são ignorados. Nenhuma rota cria administrador. |
| RN03 | O líder é gravado junto com a equipe dele, na mesma transação: ou os dois, ou nada. Se a equipe já existe, o líder também não fica gravado. |
| RN04 | O colaborador entra sempre na equipe liderada pelo usuário logado (`equipe.lider_id`). Um líder sem equipe não lista nem cadastra (`409`). |
| RN05 | `criado_por_id` é o id de quem está logado: o administrador para os líderes, o líder para os colaboradores. |
| RN06 | Nome, e-mail e nome da equipe são gravados sem os espaços das pontas, e o e-mail em minúsculas. A senha não passa por `strip`: os espaços fazem parte dela. |
| RN07 | O e-mail de uma conta desativada não é reaproveitado (`409`). O nome da equipe não se repete, sem diferenciar maiúsculas, inclusive em letras acentuadas ("Ágil" e "ágil" são o mesmo). |
| RN08 | A senha é gravada só como hash scrypt, com `gerar_hash_senha` (RNF02, [ADR-004](../Arquitetura/ADRs/ADR-004-hash-scrypt.md)). Ela nunca aparece em resposta, log ou mensagem de erro. |
| RN09 | O administrador entra com `perfil = "admin"`. Entrar com outro perfil, ou outra conta entrar como `admin`, dá a mesma mensagem genérica do login ("E-mail ou senha inválidos."). |
| RN10 | O administrador não envia nem recebe feedback: as rotas `/feedbacks` respondem `403` para ele. As páginas de `/admin/` só abrem com a sessão do administrador. |

### Arquivos envolvidos

| Arquivo | Responsabilidade |
|---------|------------------|
| `src/backend/controllers/usuario_controller.py` | Controller: blueprint `/usuarios`, com `login_obrigatorio` em todas as rotas; traduz as exceções do service em `400`, `403` e `409` |
| `src/backend/services/usuario_service.py` | Service: quem pode cadastrar quem, validação dos campos, hash da senha e formato da resposta. Exceções próprias `ErroDeValidacao`, `AcessoNegado` e `Conflito` |
| `src/backend/repositories/usuario_repository.py` | Repositório: `email_em_uso`, `equipe_nome_em_uso`, `buscar_equipe_liderada`, `criar_lider_com_equipe`, `criar_colaborador`, `listar_lideres`, `listar_colaboradores_da_equipe`; `PERFIL_POR_PAPEL` com `Papel.ADMIN: "admin"` |
| `src/backend/services/auth_service.py` | `PERFIS_VALIDOS` aceita `"admin"` |
| `src/backend/controllers/sessao.py` | `PASTAS_DOS_PERFIS` com a pasta `admin` |
| `src/backend/app.py` | Registra o `usuario_bp` |
| `src/backend/models/usuario.py`, `models/equipe.py`, `comandos.py` | Papel `ADMIN`, regras do administrador e `flask criar-admin` (issue #76) |
| `src/backend/tests/test_usuario_cadastro.py` | Testes da API: cadastro, acesso, validação, conflitos, login das contas cadastradas e do administrador, e a senha fora das respostas |

### Limitações conhecidas

- Ainda não há telas: o cadastro só existe na API. A aba do administrador no login e as telas de cadastro estão na #78.
- Não dá para editar, desativar, reativar ou trocar de equipe líderes e colaboradores.
- A senha inicial é escolhida por quem cadastra. Não há troca obrigatória da senha no primeiro acesso, "Esqueci minha senha" nem envio da senha por e-mail.
- A conferência de e-mail e de equipe repetidos acontece antes de gravar. Se duas requisições gravarem o mesmo e-mail ao mesmo tempo, o banco recusa a segunda e a resposta continua sendo `409`.
- O bloqueio após 3 tentativas erradas de login (CT06) ainda não existe, também para o administrador.

### Rastreabilidade

| Issue | Requisito | Caso de uso |
|-------|-----------|-------------|
| #76 (banco de dados) | [RF02](../Artefatos_Requisitos/requisitos/Requisitos%20funcionais.md) | UC02 Criar conta |
| #77 (API) | [RF02](../Artefatos_Requisitos/requisitos/Requisitos%20funcionais.md), RNF02 | UC02 Criar conta; UC01 Fazer login (perfil `admin`) |
| #78 (telas) | [RF02](../Artefatos_Requisitos/requisitos/Requisitos%20funcionais.md) | UC02 Criar conta |

### Histórico

| Data | Autor(a) | Alteração |
|------|----------|-----------|
| 2026-12-10 | Paula Silvério de Castro | Criação da parte Funcionamento com a API de cadastro (#77): contrato, regras, arquivos e limitações. A parte Para o usuário fica na #78 |
