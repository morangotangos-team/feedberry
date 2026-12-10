/* ==========================================================================
   Comportamento dos formulários de cadastro de usuários (issue #78), igual no
   cadastro de líder (admin/) e no de colaborador (publicador/):
   - valida no navegador com as MESMAS regras do back-end (utils/validacao.js),
     mostra cada erro junto do campo e leva o foco ao primeiro campo com erro;
   - evita envio duplo (botão desativado com "Cadastrando...");
   - em erro da API, mostra a mensagem na área role="alert" e limpa só a senha e
     a confirmação; o resto do que foi digitado continua no formulário;
   - mostra/oculta a senha com o mesmo botão do login.
   O HTML do formulário fica na página (em um <template>, com method="post"). O que
   muda de uma página para a outra vai por parâmetro: o componente não testa o perfil.
   A senha nunca é guardada nem registrada: ela só vai para a função `cadastrar`.
   ========================================================================== */
import { validarCadastro } from '../../utils/validacao.js';
import { ativarMostrarSenha, ocultarSenhas } from '../../utils/mostrar-senha.js';

/** Campos que a API não devolve e que são limpos depois de um erro ou de um cadastro. */
const CAMPOS_DE_SENHA = ['senha', 'confirmacao'];

function areaDeErro(form, campo) {
  return form.querySelector(`[data-erro-campo="${campo}"]`);
}

function limparErros(form) {
  form.querySelectorAll('[data-erro-campo]').forEach((p) => { p.textContent = ''; });
  form.querySelectorAll('[aria-invalid]').forEach((el) => el.removeAttribute('aria-invalid'));
  form.querySelector('[data-erro-api]').textContent = '';
}

/** Mostra cada erro junto do campo e leva o foco ao primeiro (os erros já vêm na ordem da tela). */
function mostrarErros(form, erros) {
  erros.forEach(({ campo, mensagem }) => {
    form.elements[campo].setAttribute('aria-invalid', 'true');
    const area = areaDeErro(form, campo);
    if (area && !area.textContent) area.textContent = mensagem;
  });
  form.elements[erros[0].campo].focus();
}

function limparSenhas(form) {
  CAMPOS_DE_SENHA.forEach((campo) => { form.elements[campo].value = ''; });
  ocultarSenhas(form);
}

/** Lê o formulário. Nome, e-mail e equipe sem espaços nas pontas; a senha vai como foi digitada. */
function lerFormulario(form) {
  const dados = {
    nome: form.elements.nome.value.trim(),
    email: form.elements.email.value.trim(),
    senha: form.elements.senha.value,
    confirmacao: form.elements.confirmacao.value,
  };
  if (form.elements.equipe) dados.equipe = form.elements.equipe.value.trim();
  return dados;
}

/**
 * Liga um formulário de cadastro.
 *
 * Marcação esperada dentro do <form>: campos com name nome, email, [equipe], senha e
 * confirmacao; um <p data-erro-campo="..."> para cada um; <p role="alert" data-erro-api>;
 * e o botão <button type="submit" data-cadastrar>.
 *
 * @param {HTMLFormElement} form
 * @param {object} opcoes
 * @param {(dados: { nome: string, email: string, senha: string, equipe?: string }) => Promise<object>} opcoes.cadastrar
 *        chama o serviço (ex.: cadastrarLider); rejeita com ErroDeApi
 * @param {(usuario: object, dados: { nome: string }) => void} opcoes.aoCadastrar
 *        o que fazer depois do 201 (voltar para a home, atualizar a lista...)
 * @returns {{ limpar: () => void }}  limpar(): esvazia o formulário, libera o botão e põe o foco no primeiro campo
 */
export function ativarFormularioCadastro(form, { cadastrar, aoCadastrar }) {
  const botao = form.querySelector('[data-cadastrar]');
  const textoDoBotao = botao.textContent;
  let enviando = false;

  ativarMostrarSenha(form);

  // Ao corrigir um campo, o erro dele some (os outros continuam até o próximo envio).
  form.addEventListener('input', (evento) => {
    const campo = evento.target;
    if (campo.getAttribute('aria-invalid') !== 'true') return;
    campo.removeAttribute('aria-invalid');
    const area = areaDeErro(form, campo.name);
    if (area) area.textContent = '';
  });

  form.addEventListener('submit', async (evento) => {
    evento.preventDefault();
    if (enviando) return; // vários cliques: só uma requisição
    limparErros(form);

    const { confirmacao, ...dados } = lerFormulario(form);
    const erros = validarCadastro({ ...dados, confirmacao });
    if (erros.length) {
      mostrarErros(form, erros);
      return;
    }

    enviando = true;
    botao.disabled = true;
    botao.textContent = 'Cadastrando...';
    let usuario;
    try {
      usuario = await cadastrar(dados);
    } catch (erro) {
      if (erro.status === 401) return; // a API já levou para o login (servicos/api.js)
      // 400 e 409 trazem a mensagem do back-end; as outras falhas, a mensagem de servicos/api.js.
      const areaApi = form.querySelector('[data-erro-api]');
      areaApi.textContent = erro.message;
      limparSenhas(form);
      liberarBotao();
      areaApi.focus(); // o botão ficou desativado e perdeu o foco: o teclado continua daqui
      return;
    }
    // Depois do 201 o botão continua desativado: quem volta para a home sai da página,
    // e quem continua nela chama limpar(), que libera o botão para o próximo cadastro.
    aoCadastrar(usuario ?? {}, { nome: dados.nome });
  });

  function liberarBotao() {
    enviando = false;
    botao.disabled = false;
    botao.textContent = textoDoBotao;
  }

  return {
    limpar() {
      liberarBotao();
      form.reset();
      limparErros(form);
      ocultarSenhas(form);
      form.elements.nome.focus();
    },
  };
}
