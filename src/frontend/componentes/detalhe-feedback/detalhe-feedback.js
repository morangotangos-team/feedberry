import { escaparHtml } from '../../utils/escapar-html.js';
import { dataCompleta } from '../../utils/datas.js';
import { plural } from '../../utils/plural.js';
import { textoDoStatus, classeDoStatus } from '../../utils/status.js';
import { avatar } from '../avatar/avatar.js';

/* ==========================================================================
   Detalhe de um feedback, aberto em um <dialog> modal na própria página (issue #53).
   O componente recebe o feedback por parâmetro e NÃO testa o perfil: o que muda
   entre quem recebeu e quem enviou vai em { modo }, como no card-feedback.

   Acessibilidade (RNF06):
   - showModal() deixa o resto da página inerte: o foco fica dentro do modal;
   - fecha com Esc (nativo do <dialog>), com o botão "Fechar" e clicando fora;
   - ao fechar, o foco volta para quem abriu (o botão "Ver feedback" do card);
   - o título do modal é o nome acessível dele (aria-labelledby).
   ========================================================================== */

const ID_TITULO = 'detalhe-feedback-titulo';

/** O <dialog> é criado uma vez por página e reaproveitado a cada abertura. */
let dialogo = null;
/** Elemento que recebe o foco de volta quando o modal fecha. */
let origemDoFoco = null;

/** "Feedback de Fernando", "Feedback anônimo" ou "Feedback para Paula". */
function deQuem(feedback, modo) {
  if (modo === 'enviado') {
    const nome = feedback.destinatario?.nome ?? null;
    return { nome, titulo: nome ? `Feedback para ${nome}` : 'Feedback enviado' };
  }
  // Anônimo: nunca lê o autor, mesmo que ele tenha vindo nos dados (UC13).
  const nome = feedback.anonimo ? null : feedback.autor?.nome ?? null;
  return { nome, titulo: nome ? `Feedback de ${nome}` : 'Feedback anônimo' };
}

function itemDoPonto(ponto) {
  const classe = classeDoStatus(ponto.status);
  const selo = `<span class="chip detalhe-feedback__status${classe ? ` detalhe-feedback__status--${classe}` : ''}">${escaparHtml(textoDoStatus(ponto.status))}</span>`;
  return `<li class="detalhe-feedback__ponto"><span>${escaparHtml(ponto.descricao)}</span>${selo}</li>`;
}

function listaDePontos(pontos) {
  if (!pontos.length) {
    return '<p class="detalhe-feedback__sem-pontos">Este feedback não tem pontos de melhoria.</p>';
  }
  return `<ul class="detalhe-feedback__pontos">${pontos.map(itemDoPonto).join('')}</ul>`;
}

/**
 * Conteúdo do detalhe: de quem veio, data completa, mensagem inteira e pontos de melhoria.
 *
 * @param {object} feedback  mesmo formato da API (ver card-feedback)
 * @param {{ nome: string }|null} [feedback.autor]
 * @param {{ nome: string }|null} [feedback.destinatario]
 * @param {boolean} [feedback.anonimo]
 * @param {string} feedback.conteudo
 * @param {string} feedback.criado_em
 * @param {Array<{ id: number, descricao: string, status: string }>} [feedback.pontos_melhoria]
 * @param {{ modo?: 'recebido'|'enviado' }} [opcoes]
 *   - "recebido": "Feedback de {autor}"; anônimo mostra "Feedback anônimo", sem nome nem avatar do autor
 *   - "enviado": "Feedback para {destinatário}"
 * @returns {string} HTML
 */
export function detalheFeedback(feedback, { modo = 'recebido' } = {}) {
  const { nome, titulo } = deQuem(feedback, modo);
  const pontos = feedback.pontos_melhoria ?? [];
  const quantidade = `${pontos.length} ${plural(pontos.length, 'ponto', 'pontos')}`;

  return `<div class="detalhe-feedback">`
    + `<header class="detalhe-feedback__topo">${avatar({ nome, tamanho: 'lg' })}`
    + `<div class="detalhe-feedback__quem"><h2 id="${ID_TITULO}">${escaparHtml(titulo)}</h2>`
    + `<p class="detalhe-feedback__data">Enviado em <time datetime="${escaparHtml(feedback.criado_em)}">${escaparHtml(dataCompleta(feedback.criado_em))}</time></p></div>`
    + `<button class="btn ghost sm detalhe-feedback__fechar" type="button" data-acao="fechar-detalhe" autofocus>Fechar</button></header>`
    + `<section class="detalhe-feedback__bloco"><h3>Mensagem</h3><p class="detalhe-feedback__mensagem">${escaparHtml(feedback.conteudo)}</p></section>`
    + `<section class="detalhe-feedback__bloco"><h3>Pontos de melhoria <span class="detalhe-feedback__quantidade">(${quantidade})</span></h3>${listaDePontos(pontos)}</section>`
    + `</div>`;
}

function criarDialogo() {
  const novo = document.createElement('dialog');
  novo.className = 'detalhe-dialogo';
  novo.setAttribute('aria-labelledby', ID_TITULO);

  novo.addEventListener('click', (evento) => {
    // Clique no botão Fechar ou fora da caixa (no fundo escurecido, o alvo é o próprio <dialog>).
    if (evento.target === novo || evento.target.closest('[data-acao="fechar-detalhe"]')) novo.close();
  });

  novo.addEventListener('close', () => {
    const origem = origemDoFoco;
    origemDoFoco = null;
    novo.replaceChildren(); // não deixa o texto do feedback escondido na página
    if (origem?.isConnected) origem.focus();
  });

  document.body.append(novo);
  return novo;
}

/**
 * Abre o detalhe do feedback em um <dialog> modal.
 *
 * @param {object} feedback  mesmo formato de detalheFeedback
 * @param {{ modo?: 'recebido'|'enviado', origem?: HTMLElement }} [opcoes]
 *   origem: quem recebe o foco quando o modal fecha (normalmente o botão "Ver feedback").
 *   Sem origem, usa o elemento que estava com o foco.
 */
export function abrirDetalheFeedback(feedback, { modo = 'recebido', origem = document.activeElement } = {}) {
  dialogo ??= criarDialogo();
  if (dialogo.open) dialogo.close();
  origemDoFoco = origem;
  dialogo.innerHTML = detalheFeedback(feedback, { modo });
  dialogo.showModal();
  dialogo.scrollTop = 0;
}
