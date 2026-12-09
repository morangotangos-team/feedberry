# Home do receptor

Tela inicial de quem **recebe** feedbacks. Issue #15 · **Recebidos recentemente** e o **Resumo** com dados reais da API, e o detalhe de cada feedback em um modal, desde a issue #53; metas e lembretes ainda usam dados de exemplo.

- **Página:** `src/frontend/receptor/home.html`
- **Arquivos:** `home.js`, `home.css`, `dados-mock.js` (na mesma pasta), `servicos/feedback.js` e o componente `componentes/detalhe-feedback/`
- **Teste:** rodar o Flask (`python app.py` dentro de `src/backend/`), entrar pelo **Acesso do receptor** e abrir `http://127.0.0.1:5000/receptor/home.html`. A página pede sessão (#42, #43).
- **Guia para o usuário:** [Como ver os feedbacks que você recebeu](../Documentacao_De_Usuario/ver-feedbacks-recebidos.md)

## O que a tela mostra

| Bloco | O que mostra | Caso de uso | Componente |
| --- | --- | --- | --- |
| Saudação | "Olá, {nome}!", o total de feedbacks recebidos e o atalho **Ver histórico** | UC09, UC10 | `saudacao` |
| Resumo | Feedbacks recebidos (`resumo.total`), metas em andamento (exemplo) e pontos de melhoria em aberto (`resumo.pontos_melhoria_em_aberto`) | UC09, UC11 | `card-resumo` |
| Recebidos recentemente | Últimos 4 feedbacks recebidos, vindos de `GET /feedbacks/recebidos?limite=4`, com link "Ver todos" e o botão **Ver feedback** em cada card | UC09 | `secao`, `card-feedback` (modo `recebido`, `verDetalhe: true`) |
| Detalhe do feedback | Modal com de quem veio, data completa, mensagem inteira e pontos de melhoria com o status | UC09 | `detalhe-feedback` |
| Minhas metas | Metas de desenvolvimento com status e prazo (exemplo) | UC05, UC11 | `secao`, `card-meta-ponto` |
| Lembretes | Lembretes dos pontos combinados, por data (exemplo) | UC14 | `secao`, `lista-lembretes` |

O card de cada feedback recebido mostra **"De {nome}"**, o início da mensagem, a data relativa ("há 2 dias"), a quantidade de pontos de melhoria e o botão **Ver feedback**.

**Feedback anônimo (UC13):** o card mostra "Anônimo" e o detalhe mostra "Feedback anônimo", os dois com o avatar neutro ("?"), sem nome nem avatar do autor. O front não lê o autor quando `anonimo` é verdadeiro (a API já manda `autor: null`).

![Home do receptor com os recebidos vindos da API](imagens/home-receptor/home-com-dados-reais.png)

### Detalhe do feedback

**Ver feedback** abre o feedback em um `<dialog>` modal na própria home (sem página nova):

- de quem veio ("Feedback de {nome}" ou "Feedback anônimo") e a data completa ("Enviado em 8 de dezembro de 2026, às 08:37");
- a **mensagem inteira**, com as quebras de linha;
- a **lista de pontos de melhoria**, cada um com o status traduzido em `utils/status.js`: `ABERTO` → "Em aberto", `EM_ANDAMENTO` → "Em andamento", `CONCLUIDO` → "Concluído".

Acessibilidade (RNF06): o botão é um `<button>` (abre com Enter ou Espaço) com `aria-label` que diz de quem é o feedback; o modal abre com `showModal()`, então o resto da página fica inerte e o foco fica dentro dele; o foco começa no botão **Fechar**; fecha com **Esc**, com **Fechar** ou clicando fora; ao fechar, o foco volta para o botão do card. O título é o nome acessível do modal (`aria-labelledby`). Testado com teclado em desktop e celular, nos temas claro e escuro.

![Detalhe do feedback](../Documentacao_De_Usuario/imagens/ver-feedbacks-recebidos/2-detalhe-do-feedback.png)

### Carregamento, vazio e erro

- Enquanto a API responde, o bloco **Recebidos recentemente** mostra "Carregando feedbacks recebidos..." (`role="status"`) e os números do resumo que vêm da API aparecem como "…".
- Sem feedbacks, o bloco mostra o estado vazio: "Você ainda não recebeu feedbacks. Quando o seu líder enviar, eles aparecem aqui."
- Se a chamada falhar, o bloco mostra "Não foi possível carregar os feedbacks recebidos" e o motivo (`role="alert"`, anunciado pelo leitor de tela). Os números da API aparecem como "—". O resto da home (saudação, metas, lembretes, menu, tema e Sair) continua funcionando.
- Um 401 no meio do uso leva para o login com o aviso de sessão expirada (`servicos/api.js`).

![Bloco Recebidos recentemente enquanto carrega](imagens/home-receptor/home-carregando.png)

![Bloco Recebidos recentemente quando a API falha](imagens/home-receptor/home-erro-ao-carregar.png)

## Dados da API (`servicos/feedback.js`)

`listarRecebidos({ limite: 4 })` chama `GET /feedbacks/recebidos?limite=4` (contrato da #51) e devolve:

| Campo | Formato |
| --- | --- |
| `feedbacks` | `[{ id, autor: { id, nome } \| null, anonimo, conteudo, criado_em, pontos_melhoria: [{ id, descricao, status }] }]` — `status`: `ABERTO`, `EM_ANDAMENTO` ou `CONCLUIDO`; anônimo vem com `autor: null` |
| `resumo` | `{ total, pontos_melhoria_em_aberto }` |

## Dados de exemplo (`dados-mock.js`)

| Export | Formato |
| --- | --- |
| `usuario` | `{ id, nome, papel }` (o nome exibido vem da sessão) |
| `metas` | `[{ id, titulo, status, prazo }]` — `status`: `em-aberto`, `em-andamento`, `concluido` ou `atrasado` |
| `lembretes` | `[{ id, titulo, subtitulo?, data }]` |

`feedbacksRecebidos` e `pontosMelhoria` saíram do mock na #53: agora vêm da API. Metas e lembretes continuam com os dados de exemplo. Para trocar pelo back-end, devolva os mesmos formatos e substitua o import em `home.js`.

## Regras da implementação

- `receptor/` importa só de `componentes/`, `servicos/`, `utils/` e `estilos/`; nada de `publicador/`.
- Nenhum componente testa o perfil: o que muda entre as homes vai por parâmetro (`modo: 'recebido'`, `verDetalhe`, itens do menu, textos). O `detalhe-feedback` recebe o feedback por parâmetro, então o publicador pode reaproveitá-lo.
- Toda chamada à API passa por `servicos/api.js`; texto vindo da API passa por `escaparHtml`.
- Cores e fontes vêm de `estilos/tokens.css`.
- Links de telas ainda inexistentes usam `href="#"` e mostram "Tela em construção".

## Comportamento

- Tema claro e escuro (botão no alto, escolha lembrada no navegador).
- Layout responsivo: no celular a navegação vira uma barra fixa na parte de baixo e o modal ocupa quase a tela toda, rolando por dentro.
- **Sair** encerra a sessão no servidor e volta para `index.html` (#43).
- O botão **Agradecer** saiu do card na #52 (o banco não guarda agradecimentos).

## Fora do escopo

Tela "Ver todos" e histórico completo (UC10), mudar o status dos pontos de melhoria, responder ou agradecer o feedback, marcar como lido e aviso de feedback novo, metas e lembretes com dados reais, e relatórios (UC07, UC08).
