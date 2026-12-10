/* ==========================================================================
   Autenticação no front-end (issues #16 e #43).
   A sessão fica no servidor, em cookie HttpOnly (ADR-009): o JavaScript não
   lê a sessão, só pergunta ao servidor quem está logado.
   - login(): envia as credenciais e "lembrar" para POST /auth/login;
   - obterUsuarioLogado(): GET /auth/me; devolve o usuário ou null (401);
   - sair(): POST /auth/logout, que encerra a sessão no servidor.
   Nada da identidade fica no sessionStorage/localStorage. A chave 'fb-usuario'
   das versões antigas só é apagada, em login() e sair().
   ========================================================================== */
import { requisitar } from './api.js';

/** Chave que as versões antigas usavam para guardar a identidade no navegador. */
const CHAVE_ANTIGA = 'fb-usuario';

/** Apaga a identidade guardada por versões antigas. Ignora armazenamento bloqueado. */
function limparIdentidadeAntiga() {
  for (const nome of ['sessionStorage', 'localStorage']) {
    try {
      window[nome].removeItem(CHAVE_ANTIGA);
    } catch {
      /* navegação privada ou armazenamento bloqueado: nada a apagar */
    }
  }
}

/**
 * Entra no sistema. O servidor cria a sessão (cookie) e devolve só a identidade.
 *
 * @param {string} email
 * @param {string} senha
 * @param {'publicador'|'receptor'|'admin'} perfil
 * @param {{ lembrar?: boolean }} [opcoes]  "Manter conectado": a sessão dura além do navegador
 * @returns {Promise<{ nome: string, email: string, perfil: string }>}
 * @throws {import('./api.js').ErroDeApi}  status 401 quando e-mail ou senha não conferem
 */
export async function login(email, senha, perfil, { lembrar = false } = {}) {
  const { usuario } = await requisitar('/auth/login', {
    metodo: 'POST',
    corpo: { email, senha, perfil, lembrar },
  });
  limparIdentidadeAntiga();
  return usuario;
}

/**
 * Pergunta ao servidor quem está logado.
 *
 * @returns {Promise<{ nome: string, email: string, perfil: string } | null>}  null quando não há sessão (401)
 * @throws {import('./api.js').ErroDeApi}  falhas que não sejam 401, como falta de conexão
 */
export async function obterUsuarioLogado() {
  try {
    const { usuario } = await requisitar('/auth/me');
    return usuario;
  } catch (erro) {
    if (erro.status === 401) return null;
    throw erro;
  }
}

/**
 * Encerra a sessão no servidor.
 *
 * @throws {import('./api.js').ErroDeApi}  quando o servidor não confirma (ex.: sem conexão)
 */
export async function sair() {
  await requisitar('/auth/logout', { metodo: 'POST' });
  limparIdentidadeAntiga();
}
