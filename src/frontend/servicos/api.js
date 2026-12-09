/* ==========================================================================
   Única porta de saída para a API do FeedBerry (issue #16).
   Toda chamada HTTP do front-end passa por aqui: monta o JSON, lê a resposta
   com segurança (nem toda resposta de erro vem em JSON) e transforma falhas
   em mensagens que podem ir direto para a tela.
   ========================================================================== */

export class ErroDeApi extends Error {
  /**
   * @param {string} mensagem  texto pronto para mostrar ao usuário
   * @param {number} status    status HTTP (0 quando nem chegou ao servidor)
   */
  constructor(mensagem, status) {
    super(mensagem);
    this.name = 'ErroDeApi';
    this.status = status;
  }
}

const SEM_CONEXAO = 'Não foi possível conectar ao FeedBerry. Verifique sua conexão.';
const GRANDE_DEMAIS = 'Os dados enviados são grandes demais.';
const ERRO_GENERICO = 'Não foi possível concluir agora. Tente novamente em instantes.';
const SESSAO_EXPIRADA = 'Sua sessão expirou. Entre novamente.';

/* Estas rotas tratam o 401 na própria tela: senha errada no login e "sem sessão"
   ao abrir a tela de login. Nas demais, um 401 quer dizer sessão expirada (issue #43). */
const CAMINHOS_SEM_REDIRECIONAMENTO_401 = ['/auth/login', '/auth/me'];

/** Lê o corpo como JSON só quando o servidor disse que é JSON. */
async function lerJson(resposta) {
  const tipo = resposta.headers.get('Content-Type') || '';
  if (!tipo.includes('application/json')) return null;
  try {
    return await resposta.json();
  } catch {
    return null;
  }
}

/**
 * Faz uma requisição à API, na mesma origem da página (ADR-005).
 *
 * Um 401 fora do login e de /auth/me leva para a tela de login com o aviso de sessão expirada.
 *
 * @param {string} caminho  ex.: '/auth/login'
 * @param {{ metodo?: string, corpo?: object }} [opcoes]
 * @returns {Promise<object | null>} o JSON da resposta de sucesso; null quando não há corpo (204)
 * @throws {ErroDeApi}
 */
export async function requisitar(caminho, { metodo = 'GET', corpo } = {}) {
  let resposta;
  try {
    resposta = await fetch(caminho, {
      method: metodo,
      headers: corpo === undefined ? {} : { 'Content-Type': 'application/json' },
      body: corpo === undefined ? undefined : JSON.stringify(corpo),
    });
  } catch {
    throw new ErroDeApi(SEM_CONEXAO, 0);
  }

  if (resposta.status === 204) return null; // ex.: POST /auth/logout não devolve corpo

  if (resposta.status === 401 && !CAMINHOS_SEM_REDIRECIONAMENTO_401.includes(caminho)) {
    location.replace(new URL('../index.html?sessao=expirada', location.href).href);
    throw new ErroDeApi(SESSAO_EXPIRADA, 401);
  }

  const json = await lerJson(resposta);
  if (resposta.ok && json) return json;

  // O back-end devolve "mensagem" pronta para o usuário nos erros que ele trata (400, 401).
  if (json && typeof json.mensagem === 'string') throw new ErroDeApi(json.mensagem, resposta.status);
  if (resposta.status === 413) throw new ErroDeApi(GRANDE_DEMAIS, 413);
  throw new ErroDeApi(ERRO_GENERICO, resposta.status);
}
