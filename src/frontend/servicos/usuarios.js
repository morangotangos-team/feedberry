/* ==========================================================================
   Cadastro de usuários no front-end (issue #78). Toda chamada passa por servicos/api.js.
   Não há cadastro livre (ADR-012): o administrador cadastra os líderes, cada um com a
   sua equipe, e cada líder cadastra os colaboradores da própria equipe.
   Contrato com o back-end na issue #77:
   - GET  /usuarios/lideres        -> { sucesso, lideres: [{ id, nome, email, ativo, equipe: { id, nome }, total_colaboradores }] }
   - POST /usuarios/lideres        { nome, email, senha, equipe }
                                   -> 201 { sucesso, usuario } · 400/409 { sucesso: false, mensagem } · 401 · 403
   - GET  /usuarios/colaboradores  -> { sucesso, equipe: { id, nome }, colaboradores: [{ id, nome, email, ativo, criado_em }] }
   - POST /usuarios/colaboradores  { nome, email, senha }
                                   -> 201 { sucesso, usuario } · 400/409 { sucesso: false, mensagem } · 401 · 403
   A senha só existe dentro da requisição: nada aqui guarda, devolve ou registra a senha.
   ========================================================================== */
import { requisitar } from './api.js';

/**
 * Líderes cadastrados, para a home do administrador.
 *
 * @returns {Promise<Array<{ id: number, nome: string, email: string, ativo: boolean,
 *   equipe: { id: number, nome: string } | null, total_colaboradores: number }>>}
 * @throws {import('./api.js').ErroDeApi}
 */
export async function listarLideres() {
  const { lideres } = await requisitar('/usuarios/lideres');
  return lideres ?? [];
}

/**
 * Cria a conta de um líder (perfil publicador) e a equipe dele. Só o administrador.
 *
 * @param {{ nome: string, email: string, senha: string, equipe: string }} dados
 * @returns {Promise<object>} o usuário criado (sem senha)
 * @throws {import('./api.js').ErroDeApi}  400/409 trazem a mensagem do back-end
 */
export async function cadastrarLider({ nome, email, senha, equipe }) {
  const { usuario } = await requisitar('/usuarios/lideres', {
    metodo: 'POST',
    corpo: { nome, email, senha, equipe },
  });
  return usuario;
}

/**
 * Colaboradores da equipe do líder logado, para a lista "Minha equipe".
 *
 * @returns {Promise<{ equipe: { id: number, nome: string } | null,
 *   colaboradores: Array<{ id: number, nome: string, email: string, ativo: boolean, criado_em: string }> }>}
 * @throws {import('./api.js').ErroDeApi}
 */
export async function listarColaboradores() {
  const { equipe, colaboradores } = await requisitar('/usuarios/colaboradores');
  return { equipe: equipe ?? null, colaboradores: colaboradores ?? [] };
}

/**
 * Cria a conta de um colaborador (perfil receptor) na equipe do líder logado.
 *
 * @param {{ nome: string, email: string, senha: string }} dados
 * @returns {Promise<object>} o usuário criado (sem senha)
 * @throws {import('./api.js').ErroDeApi}  400/409 trazem a mensagem do back-end
 */
export async function cadastrarColaborador({ nome, email, senha }) {
  const { usuario } = await requisitar('/usuarios/colaboradores', {
    metodo: 'POST',
    corpo: { nome, email, senha },
  });
  return usuario;
}
