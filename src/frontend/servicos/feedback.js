/* ==========================================================================
   Feedbacks no front-end (issue #52). Toda chamada passa por servicos/api.js.
   Contrato com o back-end nas issues #50 (envio) e #51 (consulta):
   - GET  /feedbacks/destinatarios      -> { sucesso, destinatarios: [{ id, nome }] }
   - POST /feedbacks                    -> 201 { sucesso, feedback } · 400 { sucesso: false, mensagem }
   - GET  /feedbacks/enviados?limite=N  -> { sucesso, feedbacks: [...], resumo: { total, pontos_melhoria_em_aberto } }
   ========================================================================== */
import { requisitar } from './api.js';

/**
 * Colaboradores da equipe do líder logado, para o formulário de envio.
 *
 * @returns {Promise<Array<{ id: number, nome: string }>>}
 * @throws {import('./api.js').ErroDeApi}
 */
export async function listarDestinatarios() {
  const { destinatarios } = await requisitar('/feedbacks/destinatarios');
  return destinatarios ?? [];
}

/**
 * Envia um feedback do líder para um colaborador, com os pontos de melhoria.
 *
 * @param {{ destinatarioId: number, conteudo: string, pontosMelhoria: string[] }} dados
 * @returns {Promise<object>} o feedback criado
 * @throws {import('./api.js').ErroDeApi}  400 traz a mensagem do back-end
 */
export async function enviarFeedback({ destinatarioId, conteudo, pontosMelhoria }) {
  const { feedback } = await requisitar('/feedbacks', {
    metodo: 'POST',
    corpo: { destinatario_id: destinatarioId, conteudo, pontos_melhoria: pontosMelhoria },
  });
  return feedback;
}

/**
 * Últimos feedbacks enviados pelo líder logado e o resumo para a home.
 *
 * @param {{ limite?: number }} [opcoes]
 * @returns {Promise<{ feedbacks: Array, resumo: { total: number, pontos_melhoria_em_aberto: number } }>}
 * @throws {import('./api.js').ErroDeApi}
 */
export async function listarEnviados({ limite = 4 } = {}) {
  const parametros = new URLSearchParams({ limite: String(limite) });
  const { feedbacks, resumo } = await requisitar(`/feedbacks/enviados?${parametros}`);
  return {
    feedbacks: feedbacks ?? [],
    resumo: resumo ?? { total: 0, pontos_melhoria_em_aberto: 0 },
  };
}
