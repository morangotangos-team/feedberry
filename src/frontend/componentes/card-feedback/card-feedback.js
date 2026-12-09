import { escaparHtml } from '../../utils/escapar-html.js';
import { paraData, tempoRelativo } from '../../utils/datas.js';
import { plural } from '../../utils/plural.js';
import { avatar } from '../avatar/avatar.js';
import { estadoVazio } from '../estado-vazio/estado-vazio.js';

/** Quantos cards a home mostra em "recentes" (a issue pede de 3 a 5). */
const LIMITE_PADRAO = 4;

/** Quantos caracteres da mensagem aparecem no card (o "início da mensagem"). */
const TAMANHO_DO_RESUMO = 160;

/** Corta a mensagem no fim de uma palavra e põe "…" quando ela é maior que o card. */
function inicioDaMensagem(texto) {
  const limpo = String(texto ?? '').trim();
  if (limpo.length <= TAMANHO_DO_RESUMO) return limpo;
  const corte = limpo.slice(0, TAMANHO_DO_RESUMO);
  const ultimoEspaco = corte.lastIndexOf(' ');
  return `${(ultimoEspaco > 0 ? corte.slice(0, ultimoEspaco) : corte).trimEnd()}…`;
}

/**
 * Card de um feedback (MVP, issue #52; botão "Ver feedback" na issue #53). Recebe os campos com os nomes da API.
 *
 * @param {object} feedback
 * @param {{ nome: string }|null} [feedback.autor]          quem escreveu
 * @param {{ nome: string }|null} [feedback.destinatario]   quem recebeu
 * @param {string} feedback.conteudo                        a mensagem
 * @param {string} feedback.criado_em                       "AAAA-MM-DD" ou data e hora
 * @param {boolean} [feedback.anonimo]
 * @param {Array} [feedback.pontos_melhoria]                só a quantidade aparece no card
 * @param {{ modo?: 'enviado'|'recebido', verDetalhe?: boolean }} [opcoes]
 *   - modo "enviado": mostra "Para {destinatário}"
 *   - modo "recebido": mostra "De {autor}". Se o feedback for anônimo, mostra "Anônimo"
 *     e NÃO usa nome nem avatar do autor.
 *   - verDetalhe: mostra o botão "Ver feedback" (data-acao="ver-feedback", data-id).
 *     Quem usa o card trata o clique, por exemplo com abrirDetalheFeedback (issue #53).
 * @returns {string} HTML
 */
export function cardFeedback(feedback, { modo = 'recebido', verDetalhe = false } = {}) {
  const recebido = modo === 'recebido';
  const nome = recebido
    ? (feedback.anonimo ? null : feedback.autor?.nome ?? null)
    : feedback.destinatario?.nome ?? null;

  const titulo = recebido
    ? (nome ? `De ${nome}` : 'Anônimo')
    : `Para ${nome ?? ''}`.trim();
  const avisoAnonimo = !recebido && feedback.anonimo
    ? '<span class="card-feedback__anonimo">enviado como anônimo</span>'
    : '';

  const qtdPontos = feedback.pontos_melhoria?.length ?? 0;
  const pontos = `<span class="card-feedback__pontos">${qtdPontos} ${plural(qtdPontos, 'ponto de melhoria', 'pontos de melhoria')}</span>`;

  // aria-label diz de qual feedback é o botão, para o leitor de tela não ler vários "Ver feedback" iguais.
  const deQuem = recebido ? (nome ? `de ${nome}` : 'anônimo') : `para ${nome ?? ''}`.trim();
  const botaoVer = verDetalhe
    ? `<button class="btn ghost sm card-feedback__ver" type="button" data-acao="ver-feedback" data-id="${escaparHtml(feedback.id)}" aria-haspopup="dialog" aria-label="${escaparHtml(`Ver feedback ${deQuem}, ${tempoRelativo(feedback.criado_em)}`)}">Ver feedback</button>`
    : '';

  return `<article class="card-feedback">${avatar({ nome })}<div class="card-feedback__corpo"><header><strong>${escaparHtml(titulo)}</strong>${avisoAnonimo}<time class="card-feedback__quando" datetime="${escaparHtml(feedback.criado_em)}">${tempoRelativo(feedback.criado_em)}</time></header><p>${escaparHtml(inicioDaMensagem(feedback.conteudo))}</p><footer>${pontos}${botaoVer}</footer></div></article>`;
}

/**
 * Lista de cards, do mais novo para o mais antigo, ou o estado vazio.
 *
 * @param {Array} feedbacks  mesmo formato de cardFeedback
 * @param {object} [opcoes]
 * @param {'enviado'|'recebido'} [opcoes.modo]
 * @param {number|null} [opcoes.limite]  quantos mostrar (padrão 4; null = todos)
 * @param {{ titulo: string, texto?: string }} [opcoes.vazio]  mensagem quando não há itens
 * @param {boolean} [opcoes.verDetalhe]  mostra o botão "Ver feedback" em cada card
 * @returns {string} HTML
 */
export function listaFeedbacks(feedbacks, { modo = 'recebido', limite = LIMITE_PADRAO, vazio, verDetalhe = false } = {}) {
  if (!feedbacks.length) {
    return estadoVazio(vazio ?? { titulo: 'Nada por aqui', texto: 'Quando houver feedbacks, eles aparecem aqui.' });
  }
  const ordenados = [...feedbacks].sort((a, b) => paraData(b.criado_em) - paraData(a.criado_em));
  const mostrados = limite === null ? ordenados : ordenados.slice(0, limite);
  return `<div class="lista-feedbacks">${mostrados.map((f) => cardFeedback(f, { modo, verDetalhe })).join('')}</div>`;
}
