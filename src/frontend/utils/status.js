/**
 * Status dos pontos de melhoria: o valor que a API manda e o texto da tela (issue #53).
 * A tradução fica SÓ aqui; quem mostra um status chama textoDoStatus().
 *
 * API (#51)       Tela
 * ABERTO        → "Em aberto"
 * EM_ANDAMENTO  → "Em andamento"
 * CONCLUIDO     → "Concluído"
 */
export const STATUS_PONTO_MELHORIA = {
  ABERTO: 'Em aberto',
  EM_ANDAMENTO: 'Em andamento',
  CONCLUIDO: 'Concluído',
};

/**
 * Texto do status para a tela. Status desconhecido aparece como veio, para não sumir.
 *
 * @param {string} status  'ABERTO' | 'EM_ANDAMENTO' | 'CONCLUIDO'
 * @returns {string}
 */
export function textoDoStatus(status) {
  return STATUS_PONTO_MELHORIA[status] ?? String(status ?? '');
}

/**
 * Nome curto para a classe CSS do selo ("aberto", "em-andamento", "concluido").
 * Status desconhecido devolve "" (selo sem cor própria).
 *
 * @param {string} status
 * @returns {string}
 */
export function classeDoStatus(status) {
  return status in STATUS_PONTO_MELHORIA ? status.toLowerCase().replace('_', '-') : '';
}
