# Componentes compartilhados

Partes da interface que são **iguais nas duas homes** (publicador e receptor) ou no login.
Cada componente fica em uma pasta própria com:

- `<nome>.js` — função que **recebe os dados e devolve uma string HTML**;
- `<nome>.css` — estilos do componente (cores e fontes vêm de `estilos/tokens.css`).

O CSS de todos os componentes é reunido em `componentes.css`, que as homes carregam.
Ao criar um componente novo, adicione o `.css` dele ali.

## Regras

1. **Igual nos dois perfis → componente.** Não copie um bloco para `publicador/` e `receptor/`.
2. **O que muda vai por parâmetro**, por exemplo `cardFeedback(f, { modo: 'recebido' })`.
   O componente **nunca** testa o perfil (`if (perfil === 'receptor')`).
3. **Exclusivo de um perfil → fica na pasta dele** (ex.: "Próximos retornos", com o botão de agendar, está em `publicador/`).
4. **Texto vindo dos dados sempre passa por `escaparHtml`** (`utils/escapar-html.js`). Os parâmetros `conteudo` aceitam apenas HTML que já saiu de outro componente.
5. `publicador/`, `receptor/` e `admin/` só importam de `componentes/`, `estilos/`, `servicos/` e `utils/`. Nunca um do outro.
6. Ações do usuário são marcadas com `data-acao="..."` (e `data-id`); quem usa o componente trata o clique.

## Lista

| Componente | O que é | Função principal |
| --- | --- | --- |
| `cabecalho` | Logo, nome do usuário, botões de tema e Sair | `cabecalho({ usuario, href })`, `barraAcoes()`, `marca({ href })`, `ativarCabecalho(raiz, { aoSair })` |
| `menu` | Navegação (itens por parâmetro; barra fixa no celular) | `menu(itens, { atual })` |
| `layout-home` | Estrutura das homes: lateral + conteúdo, tema, Sair e links "em construção" | `layoutHome(...)`, `atualizarConteudo(raiz, html)`, `ativarLayoutHome(raiz, { urlLogin })` |
| `saudacao` | "Olá, {nome}!", texto, botões e morango com sementes | `saudacao({ nome, texto, acoes, sementes })` |
| `secao` | Título de bloco com link opcional ("Ver todos") | `secao({ titulo, link, conteudo })` |
| `card-resumo` | Número grande + rótulo; faixa de resumo | `cardResumo({ valor, rotulo })`, `blocoResumo(itens)` |
| `card-feedback` | Card de feedback do MVP: nome, início da mensagem, data e quantidade de pontos de melhoria; modo enviado ou recebido (anônimo mostra "Anônimo"); botão **Ver feedback** opcional | `cardFeedback(f, { modo, verDetalhe })`, `listaFeedbacks(lista, { modo, limite, vazio, verDetalhe })` |
| `detalhe-feedback` | Detalhe de um feedback em um `<dialog>` modal: de quem veio, data completa, mensagem inteira e pontos de melhoria com o status | `abrirDetalheFeedback(f, { modo, origem })`, `detalheFeedback(f, { modo })` |
| `card-meta-ponto` | Item com título, status e prazo (metas e pontos de melhoria) | `cardMetaPonto(item)`, `listaMetasPontos(itens, { vazio })` |
| `lista-lembretes` | Lembretes por data | `listaLembretes(itens, { vazio })` |
| `formulario-cadastro` | Comportamento dos formulários de cadastro de líder e de colaborador (issue #78): validação com as regras do back-end, erro junto do campo, "Cadastrando..." sem envio duplo, erro da API em `role="alert"` limpando só as senhas, mostrar/ocultar senha | `ativarFormularioCadastro(form, { cadastrar, aoCadastrar })` |
| `estado-vazio` | Mensagem quando a lista não tem itens | `estadoVazio({ titulo, texto, acao })` |
| `avatar` | Círculo com a inicial (cor definida pelo nome; sem nome = neutro com "?") | `avatar({ nome, tamanho })` |
| `berry` | Logo e morango com sementes | `berrySprite()`, `logoBerry()`, `berry(sementes, { classe })` |
| `toast` | Aviso rápido no rodapé | `mostrarToast(texto)` |

Os componentes `layout-home`, `saudacao`, `secao`, `avatar`, `berry` e `toast` não estavam na lista da issue #15: foram criados para que nada de igual fique duplicado entre as duas homes.

## Parâmetros e exemplos

### `cardFeedback(feedback, { modo })`

O card recebe os campos **com os nomes da API** (issue #52) e mostra só o que o banco guarda.

```js
import { cardFeedback } from '../componentes/card-feedback/card-feedback.js';

cardFeedback({
  id: 2,
  autor: null,                      // anônimo: a API não deve enviar o autor
  destinatario: { id: 7, nome: 'Paula' },
  conteudo: 'Que tal fazer uma demonstração do protótipo?',
  criado_em: '2026-11-10T14:30:00', // 'AAAA-MM-DD' ou data e hora
  anonimo: true,
  pontos_melhoria: [{ id: 1, descricao: 'Apresentar o protótipo', status: 'ABERTO' }],
}, { modo: 'recebido' });           // 'enviado' | 'recebido'
```

- `modo: 'enviado'` → "Para {destinatário}" (e "enviado como anônimo" se `anonimo`).
- `modo: 'recebido'` → "De {autor}". Se `anonimo`, mostra **"Anônimo"** com avatar neutro e **não lê** o autor.
- O card mostra o **início da mensagem** (até 160 caracteres, cortando no fim de uma palavra), a **data relativa** ("há 2 dias") e a **quantidade de pontos de melhoria** ("1 ponto de melhoria", "2 pontos de melhoria").
- O card **não** tem tipo (elogio, construtivo, ideia), competências nem botão Agradecer: o banco não guarda essas informações.
- `listaFeedbacks` ordena por `criado_em`, do mais novo para o mais antigo, e mostra 4 por padrão (`limite: null` mostra todos).
- `verDetalhe: true` (issue #53) põe no card o botão **Ver feedback** (`data-acao="ver-feedback"` e `data-id`). O card não abre nada sozinho: quem usa trata o clique, normalmente com `abrirDetalheFeedback`. Sem a opção, o card fica como antes (é o caso da home do publicador).

### `abrirDetalheFeedback(feedback, { modo, origem })`

Abre o feedback em um `<dialog>` modal na própria página, sem trocar de tela (issue #53). Recebe o feedback **com os nomes da API**, o mesmo objeto do card, e **não testa o perfil**: o que muda vai em `modo`, como no card. Por isso o publicador pode reaproveitá-lo depois.

```js
import { abrirDetalheFeedback } from '../componentes/detalhe-feedback/detalhe-feedback.js';

raiz.addEventListener('click', (evento) => {
  const botao = evento.target.closest('[data-acao="ver-feedback"]');
  if (!botao) return;
  const feedback = feedbacks.find((f) => String(f.id) === botao.dataset.id);
  if (feedback) abrirDetalheFeedback(feedback, { modo: 'recebido', origem: botao });
});
```

- `modo: 'recebido'` → título "Feedback de {autor}". Se `anonimo`, mostra **"Feedback anônimo"** com o avatar neutro ("?") e **não lê** o autor.
- `modo: 'enviado'` → título "Feedback para {destinatário}".
- Mostra a **data completa** ("Enviado em 8 de dezembro de 2026, às 11:30"), a **mensagem inteira** (com as quebras de linha) e a **lista de pontos de melhoria** com o status de cada um. O texto do status vem de `utils/status.js`.
- `origem`: quem recebe o foco quando o modal fecha (o botão "Ver feedback"). Sem ela, volta para o elemento que estava com o foco.
- Texto vindo da API passa por `escaparHtml`.

**Acessibilidade (RNF06):** `showModal()` deixa o resto da página inerte, então o foco fica dentro do modal; ele abre com o foco no botão **Fechar**; fecha com **Esc**, com **Fechar** ou clicando fora da caixa; ao fechar, o foco volta para o card. O título do modal é o nome dele para o leitor de tela (`aria-labelledby`). No celular a caixa ocupa quase a tela toda e rola por dentro.

`detalheFeedback(feedback, { modo })` devolve só o HTML do conteúdo, se você precisar dele em outro lugar.

### `cardMetaPonto({ titulo, status, prazo, subtitulo })`

`status`: `'em-aberto' | 'em-andamento' | 'concluido' | 'atrasado'`. `prazo` e `subtitulo` são opcionais.

### `listaLembretes(itens)`

Cada item: `{ id, titulo, subtitulo?, data: 'AAAA-MM-DD' }`. Mostra a data em um selo e "em 2 dias".

### `menu(itens, { atual })`

```js
menu([
  { id: 'painel', rotulo: 'Painel', icone: '🏡', href: 'home.html' },
  { id: 'enviar', rotulo: 'Enviar', icone: '✍️', href: 'enviar-feedback.html' },
  { id: 'enviados', rotulo: 'Enviados', icone: '🚀', href: '#' },   // '#' = tela ainda não existe
], { atual: 'painel' });
```

Links com `href="#"` mostram o aviso "Tela em construção" (tratado pelo `layout-home`). Troque pelo caminho real quando a tela existir.

### `estadoVazio({ titulo, texto, acao })`

`acao` é opcional: `{ texto, href }` mostra um botão. Os componentes de lista já chamam o estado vazio sozinhos; passe a mensagem em `vazio`.

### `ativarFormularioCadastro(form, { cadastrar, aoCadastrar })`

Diferente dos outros componentes, este **não devolve HTML**: o `<form>` fica na própria página, dentro de um `<template>`, com `method="post"` e `autocomplete="new-password"` nas senhas (issue #78). O componente liga o comportamento, igual nas duas telas, e não testa o perfil: o que muda vai por parâmetro.

```js
import { ativarFormularioCadastro } from '../componentes/formulario-cadastro/formulario-cadastro.js';
import { cadastrarColaborador } from '../servicos/usuarios.js';

const controle = ativarFormularioCadastro(form, {
  cadastrar: cadastrarColaborador,           // recebe { nome, email, senha } (+ equipe, se o campo existir)
  aoCadastrar: (usuario, dados) => {          // depois do 201
    mostrarToast(`Conta de ${usuario.nome ?? dados.nome} criada.`);
    controle.limpar();                        // esvazia o formulário e libera o botão
  },
});
```

- Campos esperados (pelo `name`): `nome`, `email`, `equipe` (opcional), `senha` e `confirmacao`, cada um com um `<p data-erro-campo="...">`; a área `<p role="alert" data-erro-api>`; e o botão `<button type="submit" data-cadastrar>`.
- As regras ficam em `utils/validacao.js` (`validarCadastro` e `LIMITES_CADASTRO`), as mesmas do back-end (#77).
- Depois do 201 o botão continua desativado até `limpar()`: quem volta para a home não consegue enviar de novo no meio do caminho.

### `saudacao`, `secao`, `cardResumo`

```js
saudacao({ nome: 'Fernando', texto: '...', acoes: [{ texto: 'Enviar feedback', href: '#' }], sementes: 5 });
secao({ titulo: 'Enviados recentemente', link: { texto: 'Ver todos', href: '#' }, conteudo: listaFeedbacks(...) });
blocoResumo([{ valor: 5, rotulo: 'enviados' }, { valor: 3, rotulo: 'retornos agendados' }]);
```

## Como montar uma home

```js
raiz.innerHTML = layoutHome({ usuario, itensMenu, paginaAtual: 'painel' });
atualizarConteudo(raiz, montarConteudo());   // seus blocos, feitos com os componentes
ativarLayoutHome(raiz);                      // tema, Sair e links "em construção"
```

Veja `publicador/home.js`, `receptor/home.js` e `admin/home.js`.

## Utilitários (`utils/`)

| Arquivo | Para quê |
| --- | --- |
| `escapar-html.js` | `escaparHtml(texto)` evita injeção de HTML |
| `datas.js` | `tempoRelativo` ("há 2 dias"), `formatarData` ("12/11/2026"), `dataCompleta` ("8 de dezembro de 2026, às 11:30"), `partesDoDia`, `dataRelativa` (só para mocks) |
| `status.js` | Único lugar que traduz o status dos pontos de melhoria da API: `textoDoStatus('ABERTO')` → "Em aberto", `EM_ANDAMENTO` → "Em andamento", `CONCLUIDO` → "Concluído"; `classeDoStatus` dá o nome da cor do selo |
| `plural.js` | `plural(n, 'feedback', 'feedbacks')` |
| `validacao.js` | `validarLogin` e, desde a #78, `validarCadastro` e `LIMITES_CADASTRO`, com as mesmas regras do back-end |
| `mostrar-senha.js` | `ativarMostrarSenha(raiz)` liga os botões 👁️ `[data-alternar-senha]`; `ocultarSenhas(raiz)` esconde de novo (login e cadastros, #78) |
| `tema.js` | alternar tema claro/escuro e lembrar a escolha |
| `tema-inicial.js` | script comum, no `<head>`, que aplica o tema antes da página aparecer |
