/* ==========================================================================
   Validação no navegador (login e cadastro de usuários), com as MESMAS regras do back-end
   (src/backend/services/). Assim a tela não deixa passar algo que o
   servidor recusaria, e as mensagens são as mesmas dos dois lados.
   ========================================================================== */

export const FORMATO_EMAIL = /^[^@\s]+@[^@\s]+\.[^@\s]+$/;

/**
 * @param {{ email: string, senha: string }} dados  e-mail já sem espaços nas pontas
 * @returns {{ campo: 'email'|'senha', mensagem: string } | null}
 */
export function validarLogin({ email, senha }) {
  if (!email) return { campo: 'email', mensagem: 'Preencha e-mail e senha.' };
  if (!senha.trim()) return { campo: 'senha', mensagem: 'Preencha e-mail e senha.' };
  if (!FORMATO_EMAIL.test(email)) return { campo: 'email', mensagem: 'E-mail inválido.' };
  return null;
}

/* ---------- cadastro de usuários (issue #78, contrato da #77) ---------- */

/** Limites do back-end para criar contas (#77). */
export const LIMITES_CADASTRO = {
  nome: 120,
  email: 254,
  senhaMinimo: 8,
  senhaMaximo: 128,
  equipe: 120,
};

/**
 * Valida o cadastro de um líder ou de um colaborador, com as MESMAS regras do back-end,
 * mais a confirmação da senha (que só existe na tela).
 *
 * @param {{ nome: string, email: string, senha: string, confirmacao: string, equipe?: string }} dados
 *        nome, e-mail e equipe já sem espaços nas pontas; equipe só no cadastro de líder
 * @returns {Array<{ campo: 'nome'|'email'|'equipe'|'senha'|'confirmacao', mensagem: string }>}
 *          vazio quando está tudo certo; na ordem dos campos da tela
 */
export function validarCadastro({ nome, email, senha, confirmacao, equipe }) {
  const L = LIMITES_CADASTRO;
  const erros = [];

  if (!nome) erros.push({ campo: 'nome', mensagem: 'Preencha o nome.' });
  else if (nome.length > L.nome) erros.push({ campo: 'nome', mensagem: `O nome pode ter no máximo ${L.nome} caracteres.` });

  if (!email) erros.push({ campo: 'email', mensagem: 'Preencha o e-mail.' });
  else if (email.length > L.email) erros.push({ campo: 'email', mensagem: `O e-mail pode ter no máximo ${L.email} caracteres.` });
  else if (!FORMATO_EMAIL.test(email)) erros.push({ campo: 'email', mensagem: 'E-mail inválido.' });

  if (equipe !== undefined) {
    if (!equipe) erros.push({ campo: 'equipe', mensagem: 'Preencha o nome da equipe.' });
    else if (equipe.length > L.equipe) erros.push({ campo: 'equipe', mensagem: `O nome da equipe pode ter no máximo ${L.equipe} caracteres.` });
  }

  if (senha.length < L.senhaMinimo) erros.push({ campo: 'senha', mensagem: `A senha precisa ter pelo menos ${L.senhaMinimo} caracteres.` });
  else if (senha.length > L.senhaMaximo) erros.push({ campo: 'senha', mensagem: `A senha pode ter no máximo ${L.senhaMaximo} caracteres.` });

  if (!confirmacao) erros.push({ campo: 'confirmacao', mensagem: 'Repita a senha para confirmar.' });
  else if (confirmacao !== senha) erros.push({ campo: 'confirmacao', mensagem: 'As senhas não conferem.' });

  return erros;
}
