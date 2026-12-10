/* ==========================================================================
   Botão de mostrar/ocultar a senha (o "olho" 👁️), usado no login e nos
   formulários de cadastro (issue #78).
   Marcação esperada:
     <input id="campo-senha" type="password" ...>
     <button type="button" data-alternar-senha aria-controls="campo-senha"
             aria-label="Mostrar senha" aria-pressed="false">👁️</button>
   data-rotulo="..." no botão troca a palavra "senha" do rótulo (ex.: "confirmação da senha").
   ========================================================================== */

function aplicar(botao, campo, mostrar) {
  const rotulo = botao.dataset.rotulo || 'senha';
  campo.type = mostrar ? 'text' : 'password';
  botao.setAttribute('aria-label', `${mostrar ? 'Ocultar' : 'Mostrar'} ${rotulo}`);
  botao.setAttribute('aria-pressed', String(mostrar));
  botao.textContent = mostrar ? '🙈' : '👁️';
}

/**
 * Liga todos os botões [data-alternar-senha] dentro de `raiz`.
 * @param {ParentNode} [raiz]
 */
export function ativarMostrarSenha(raiz = document) {
  raiz.querySelectorAll('[data-alternar-senha]').forEach((botao) => {
    botao.addEventListener('click', () => {
      const campo = document.getElementById(botao.getAttribute('aria-controls'));
      aplicar(botao, campo, campo.type === 'password');
    });
  });
}

/**
 * Volta todas as senhas de `raiz` a ficarem ocultas (ex.: depois de limpar o formulário).
 * @param {ParentNode} [raiz]
 */
export function ocultarSenhas(raiz = document) {
  raiz.querySelectorAll('[data-alternar-senha]').forEach((botao) => {
    const campo = document.getElementById(botao.getAttribute('aria-controls'));
    if (campo) aplicar(botao, campo, false);
  });
}
