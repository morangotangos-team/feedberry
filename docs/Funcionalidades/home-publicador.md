# Home do publicador

Tela inicial de quem **escreve e envia** feedbacks. Issue #15 · **Enviados recentemente** e o **Resumo** com dados reais da API desde a issue #52; os demais blocos ainda usam dados de exemplo.

- **Página:** `src/frontend/publicador/home.html`
- **Arquivos:** `home.js`, `home.css`, `dados-mock.js` (na mesma pasta) e `servicos/feedback.js`
- **Teste:** rodar o Flask (`python app.py` dentro de `src/backend/`), entrar pelo **Acesso do publicador** e abrir `http://127.0.0.1:5000/publicador/home.html`. A página pede sessão (#42, #43).

## O que a tela mostra

| Bloco | O que mostra | Caso de uso | Componente |
| --- | --- | --- | --- |
| Saudação + ação principal | "Olá, {nome}!", o total de feedbacks enviados e o botão **Enviar feedback**, que abre a [tela de envio](../Documentacao_De_Usuario/enviar-feedback.md) (`enviar-feedback.html`) | UC03, UC12 | `saudacao` |
| Resumo | Feedbacks enviados (`resumo.total`), pontos de melhoria em aberto (`resumo.pontos_melhoria_em_aberto`) e retornos agendados (exemplo) | UC04, UC06, UC07 | `card-resumo` |
| Enviados recentemente | Últimos 4 feedbacks enviados, vindos de `GET /feedbacks/enviados?limite=4`, com link "Ver todos" | UC10 | `secao`, `card-feedback` (modo `enviado`) |
| Próximos retornos | Lembretes e retornos agendados, por data, com botão **Agendar retorno** | UC06, UC14 | `secao`, `lista-lembretes` + botão (exclusivo do publicador) |
| Pontos de melhoria em acompanhamento | Pontos registrados nos feedbacks e o status de cada um | UC04, UC07 | `secao`, `card-meta-ponto` |

Quando uma lista está vazia, aparece o **estado vazio** com uma mensagem própria do bloco.

O card de cada feedback enviado mostra **"Para {nome}"**, o início da mensagem, a data relativa ("há 2 dias") e a quantidade de pontos de melhoria ("2 pontos de melhoria"). Ele não mostra mais tipo, competências nem o botão Agradecer, que o banco não guarda (#52).

### Carregamento e erro

- Enquanto a API responde, o bloco **Enviados recentemente** mostra "Carregando feedbacks enviados..." e os números do resumo que vêm da API aparecem como "…".
- Se a chamada falhar, o bloco mostra "Não foi possível carregar os feedbacks enviados" e o motivo (anunciado pelo leitor de tela). Os números da API aparecem como "—". O resto da home (saudação, retornos, pontos de melhoria, menu, tema e Sair) continua funcionando.
- Depois de enviar um feedback, a home abre com o aviso **"Feedback enviado para {nome}."**.

![Home do publicador com os enviados vindos da API](imagens/home-publicador/home-com-dados-reais.png)

![Bloco Enviados recentemente quando a API falha](imagens/home-publicador/home-erro-ao-carregar.png)

## Dados da API (`servicos/feedback.js`)

`listarEnviados({ limite: 4 })` chama `GET /feedbacks/enviados?limite=4` (contrato da #51) e devolve:

| Campo | Formato |
| --- | --- |
| `feedbacks` | `[{ id, destinatario: { id, nome }, conteudo, criado_em, pontos_melhoria: [{ id, descricao, status }] }]` |
| `resumo` | `{ total, pontos_melhoria_em_aberto }` |

## Dados de exemplo (`dados-mock.js`)

| Export | Formato |
| --- | --- |
| `usuario` | `{ id, nome, papel }` (o nome exibido vem da sessão) |
| `retornosAgendados` | `[{ id, titulo, subtitulo?, data }]` |
| `pontosMelhoria` | `[{ id, titulo, subtitulo?, status, prazo? }]` — `status`: `em-aberto`, `em-andamento`, `concluido` ou `atrasado` |

Retornos agendados e o bloco de pontos de melhoria continuam com os dados de exemplo. Para trocar pelo back-end, devolva os mesmos formatos e substitua o import em `home.js`.

## Regras da implementação

- `publicador/` importa só de `componentes/`, `servicos/`, `utils/` e `estilos/`; nada de `receptor/` nem de `admin/`.
- Nenhum componente testa o perfil: o que muda entre as homes vai por parâmetro (`modo: 'enviado'`, itens do menu, textos).
- Cores e fontes vêm de `estilos/tokens.css`.
- Links de telas ainda inexistentes usam `href="#"` e mostram "Tela em construção". O botão **Enviar feedback**, o item **Enviar** do menu e o **Enviar o primeiro** do estado vazio levam para `enviar-feedback.html`. O item **Equipe** 👥 do menu (issue #78) leva para `cadastrar-colaborador.html`, onde o líder cadastra os colaboradores da equipe ([guia](../Documentacao_De_Usuario/cadastrar-usuarios.md)).
- Toda chamada à API passa por `servicos/api.js`; texto vindo da API passa por `escaparHtml`.

## Comportamento

- Tema claro e escuro (botão no alto, escolha lembrada no navegador).
- Layout responsivo: no celular a navegação vira uma barra fixa na parte de baixo.
- **Sair** volta para `index.html` (sem encerrar sessão real).
- **Agendar retorno** mostra um aviso; o fluxo de agendamento (UC06) é de outra issue.

## Fora do escopo

Tela "Ver todos" dos enviados e histórico completo (UC10), retornos e pontos de melhoria com dados reais, mudança de status dos pontos, e relatórios (UC07, UC08).
