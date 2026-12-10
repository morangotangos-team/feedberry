/* ==========================================================================
   Tela de ENVIO DE FEEDBACK do publicador (issue #52, RF03 e RF04).
   - confere a sessão antes de mostrar a tela (como as homes, issue #43);
   - carrega os colaboradores da equipe (GET /feedbacks/destinatarios);
   - valida no navegador com as MESMAS regras do back-end (#50);
   - envia (POST /feedbacks) e volta para a home com o aviso de sucesso.
   Regra: este arquivo importa apenas de ../componentes, ../servicos e ../utils.
   Nunca da pasta de outro perfil.
   ========================================================================== */
import { layoutHome, ativarLayoutHome, atualizarConteudo } from '../componentes/layout-home/layout-home.js';
import { estadoVazio } from '../componentes/estado-vazio/estado-vazio.js';
import { escaparHtml } from '../utils/escapar-html.js';
import { obterUsuarioLogado } from '../servicos/auth.js';
import { listarDestinatarios, enviarFeedback } from '../servicos/feedback.js';

const PERFIL = 'publicador';
/* Caminhos a partir de publicador/enviar-feedback.html. */
const LOGIN = '../index.html';
const HOME = 'home.html';
const HOME_DE_CADA_PERFIL = { publicador: HOME, receptor: '../receptor/home.html', admin: '../admin/home.html' };

/* Aviso que a home mostra depois do envio (lido e apagado por home.js). */
const CHAVE_AVISO = 'fb-aviso-home';

/* Limites do back-end (#50). */
const LIMITES = {
  conteudo: 2000,
  pontoMelhoria: 300,
  minPontos: 1,
  maxPontos: 10,
};

/* Telas deste perfil. href "#" = tela que será criada em outra issue. */
const ROTAS = {
  painel: HOME,
  enviar: 'enviar-feedback.html',
  enviados: '#',
  retornos: '#',
  melhorias: '#',
  equipe: 'cadastrar-colaborador.html', // issue #78
};

const ITENS_MENU = [
  { id: 'painel',    rotulo: 'Painel',    icone: '🏡', href: ROTAS.painel },
  { id: 'enviar',    rotulo: 'Enviar',    icone: '✍️', href: ROTAS.enviar },
  { id: 'enviados',  rotulo: 'Enviados',  icone: '🚀', href: ROTAS.enviados },
  { id: 'retornos',  rotulo: 'Retornos',  icone: '⏰', href: ROTAS.retornos },
  { id: 'melhorias', rotulo: 'Melhorias', icone: '🌱', href: ROTAS.melhorias },
  { id: 'equipe',    rotulo: 'Equipe',    icone: '👥', href: ROTAS.equipe },
];

const raiz = document.getElementById('raiz');

/* ---------- validação (mesmas regras do back-end) ---------- */
/**
 * @param {{ destinatarioId: string, conteudo: string, pontosMelhoria: string[] }} dados  textos já sem espaços nas pontas
 * @returns {Array<{ campo: string, indice?: number, mensagem: string }>}  vazio quando está tudo certo
 */
function validarFeedback({ destinatarioId, conteudo, pontosMelhoria }) {
  const erros = [];
  if (!destinatarioId) erros.push({ campo: 'destinatario', mensagem: 'Escolha o colaborador que vai receber o feedback.' });

  if (!conteudo) erros.push({ campo: 'conteudo', mensagem: 'Escreva a mensagem do feedback.' });
  else if (conteudo.length > LIMITES.conteudo) erros.push({ campo: 'conteudo', mensagem: `A mensagem pode ter no máximo ${LIMITES.conteudo} caracteres.` });

  if (pontosMelhoria.length < LIMITES.minPontos) erros.push({ campo: 'ponto', indice: 0, mensagem: 'Registre pelo menos 1 ponto de melhoria.' });
  if (pontosMelhoria.length > LIMITES.maxPontos) erros.push({ campo: 'ponto', indice: LIMITES.maxPontos, mensagem: `Registre no máximo ${LIMITES.maxPontos} pontos de melhoria.` });
  pontosMelhoria.forEach((texto, indice) => {
    if (!texto) erros.push({ campo: 'ponto', indice, mensagem: 'Descreva o ponto de melhoria ou remova-o.' });
    else if (texto.length > LIMITES.pontoMelhoria) erros.push({ campo: 'ponto', indice, mensagem: `Cada ponto pode ter no máximo ${LIMITES.pontoMelhoria} caracteres.` });
  });
  return erros;
}

/* ---------- pontos de melhoria: adicionar e remover ---------- */
function itemPonto() {
  const li = document.createElement('li');
  li.className = 'ponto';
  li.innerHTML = '<label class="ponto__rotulo"></label><div class="ponto__linha"><input type="text" name="pontos_melhoria" autocomplete="off"><button class="btn ghost sm" type="button" data-acao="remover-ponto">Remover</button></div><p class="campo__erro" data-erro-ponto></p>';
  li.querySelector('input').maxLength = LIMITES.pontoMelhoria;
  return li;
}

/** Renumera rótulos, ids e ligações de acessibilidade; mostra/esconde Remover e Adicionar. */
function atualizarPontos(form) {
  const itens = [...form.querySelectorAll('.ponto')];
  itens.forEach((li, i) => {
    const n = i + 1;
    const input = li.querySelector('input');
    const erro = li.querySelector('[data-erro-ponto]');
    input.id = `campo-ponto-${n}`;
    erro.id = `erro-ponto-${n}`;
    input.setAttribute('aria-describedby', `dica-pontos erro-ponto-${n}`);
    li.querySelector('label').htmlFor = input.id;
    li.querySelector('label').textContent = `Ponto ${n}`;
    const remover = li.querySelector('[data-acao="remover-ponto"]');
    remover.hidden = itens.length === 1; // com 1 ponto só, não dá para remover
    remover.setAttribute('aria-label', `Remover ponto ${n}`);
  });
  form.querySelector('[data-acao="adicionar-ponto"]').hidden = itens.length >= LIMITES.maxPontos;
}

function adicionarPonto(form) {
  const li = itemPonto();
  form.querySelector('[data-pontos]').append(li);
  atualizarPontos(form);
  return li.querySelector('input');
}

function removerPonto(form, li) {
  const proximo = li.nextElementSibling ?? li.previousElementSibling;
  li.remove();
  atualizarPontos(form);
  proximo?.querySelector('input')?.focus(); // o foco não se perde com o botão removido
}

/* ---------- mensagens de erro junto dos campos ---------- */
function limparErros(form) {
  form.querySelectorAll('.campo__erro').forEach((p) => { p.textContent = ''; });
  form.querySelectorAll('[aria-invalid]').forEach((el) => el.removeAttribute('aria-invalid'));
  form.querySelector('[data-erro-api]').textContent = '';
}

function campoDoErro(form, erro) {
  if (erro.campo === 'destinatario') return form.elements.destinatario_id;
  if (erro.campo === 'conteudo') return form.elements.conteudo;
  const inputs = form.querySelectorAll('.ponto input');
  return inputs[Math.min(erro.indice ?? 0, inputs.length - 1)];
}

/** Mostra cada erro junto do campo e leva o foco para o primeiro campo com erro. */
function mostrarErros(form, erros) {
  erros.forEach((erro) => {
    const campo = campoDoErro(form, erro);
    if (!campo) return;
    campo.setAttribute('aria-invalid', 'true');
    const area = erro.campo === 'ponto'
      ? campo.closest('.ponto').querySelector('[data-erro-ponto]')
      : form.querySelector(`[data-erro-campo="${erro.campo}"]`);
    if (area && !area.textContent) area.textContent = erro.mensagem;
  });
  // Ordem da tela: colaborador, mensagem, pontos.
  const primeiro = [...form.querySelectorAll('[aria-invalid="true"]')][0];
  primeiro?.focus();
}

/* ---------- envio ---------- */
function lerFormulario(form) {
  return {
    destinatarioId: form.elements.destinatario_id.value,
    conteudo: form.elements.conteudo.value.trim(),
    pontosMelhoria: [...form.querySelectorAll('.ponto input')].map((i) => i.value.trim()),
  };
}

function guardarAvisoParaHome(texto) {
  try {
    sessionStorage.setItem(CHAVE_AVISO, texto);
  } catch {
    /* armazenamento bloqueado: a home abre sem o aviso */
  }
}

let enviando = false;

async function aoEnviar(evento, form, destinatarios) {
  evento.preventDefault();
  if (enviando) return; // vários cliques: só uma requisição
  limparErros(form);

  const dados = lerFormulario(form);
  const erros = validarFeedback(dados);
  if (erros.length) {
    mostrarErros(form, erros);
    return;
  }

  const botao = form.querySelector('[data-enviar]');
  enviando = true;
  botao.disabled = true;
  botao.textContent = 'Enviando...';
  try {
    await enviarFeedback({
      destinatarioId: Number(dados.destinatarioId),
      conteudo: dados.conteudo,
      pontosMelhoria: dados.pontosMelhoria,
    });
  } catch (erro) {
    // 401 já levou para o login (servicos/api.js). Nos outros, mostra a mensagem
    // do back-end e mantém tudo o que foi digitado.
    if (erro.status !== 401) form.querySelector('[data-erro-api]').textContent = erro.message;
    enviando = false;
    botao.disabled = false;
    botao.textContent = 'Enviar';
    return;
  }

  const nome = destinatarios.find((d) => String(d.id) === dados.destinatarioId)?.nome ?? '';
  guardarAvisoParaHome(`Feedback enviado para ${nome}.`);
  location.replace(HOME); // replace: o Voltar do navegador não reabre o formulário já enviado
}

/* ---------- montagem da tela ---------- */
function formulario(destinatarios) {
  const fragmento = document.getElementById('modelo-formulario').content.cloneNode(true);
  const form = fragmento.querySelector('form');

  // Nomes vindos da API sempre passam por escaparHtml.
  form.elements.destinatario_id.insertAdjacentHTML('beforeend', destinatarios
    .map((d) => `<option value="${escaparHtml(d.id)}">${escaparHtml(d.nome)}</option>`).join(''));
  adicionarPonto(form);

  const conteudo = form.elements.conteudo;
  const contador = form.querySelector('[data-contador]');
  conteudo.addEventListener('input', () => {
    contador.textContent = `${conteudo.value.length}/${LIMITES.conteudo}`;
  });

  // Ao corrigir um campo, o erro dele some (os outros continuam até o próximo envio).
  const aoCorrigir = (evento) => {
    const campo = evento.target;
    if (campo.getAttribute('aria-invalid') !== 'true') return;
    campo.removeAttribute('aria-invalid');
    const area = campo.closest('.ponto')?.querySelector('[data-erro-ponto]')
      ?? campo.closest('.campo')?.querySelector('[data-erro-campo]');
    if (area) area.textContent = '';
  };
  form.addEventListener('input', aoCorrigir);
  form.addEventListener('change', aoCorrigir);

  form.addEventListener('click', (evento) => {
    if (evento.target.closest('[data-acao="adicionar-ponto"]')) {
      adicionarPonto(form).focus();
      return;
    }
    const remover = evento.target.closest('[data-acao="remover-ponto"]');
    if (remover) removerPonto(form, remover.closest('.ponto'));
  });

  form.addEventListener('submit', (evento) => aoEnviar(evento, form, destinatarios));
  return fragmento;
}

function telaCarregando() {
  return '<p class="envio__carregando" role="status">Carregando colaboradores...</p>';
}

/* Equipe vazia: leva ao cadastro de colaboradores (issue #78). */
function telaSemColaboradores() {
  return `<h1 class="envio__titulo">Enviar feedback</h1>${estadoVazio({
    titulo: 'Você ainda não tem colaboradores na sua equipe',
    texto: 'Cadastre as pessoas da sua equipe para poder enviar feedbacks a elas.',
    acao: { texto: 'Cadastrar colaborador', href: ROTAS.equipe },
  })}`;
}

function telaErro(mensagem) {
  return `<h1 class="envio__titulo">Enviar feedback</h1><div role="alert">${estadoVazio({
    titulo: 'Não foi possível carregar os colaboradores',
    texto: mensagem,
    acao: { texto: 'Voltar para o painel', href: HOME },
  })}</div>`;
}

async function montarTela(logado) {
  const usuario = { nome: logado.nome, papel: 'Publicador' };
  raiz.innerHTML = layoutHome({ usuario, itensMenu: ITENS_MENU, paginaAtual: 'enviar', homeHref: ROTAS.painel, conteudo: telaCarregando() });
  ativarLayoutHome(raiz);

  let destinatarios;
  try {
    destinatarios = await listarDestinatarios();
  } catch (erro) {
    if (erro.status !== 401) atualizarConteudo(raiz, telaErro(erro.message));
    return;
  }

  if (!destinatarios.length) {
    atualizarConteudo(raiz, telaSemColaboradores());
    return;
  }
  atualizarConteudo(raiz, '');
  raiz.querySelector('[data-conteudo]').append(formulario(destinatarios));
}

/* Confere a sessão no servidor antes de mostrar qualquer coisa (issue #43).
   replace (e não assign) para o Voltar do navegador não voltar para cá. */
async function iniciar() {
  let logado;
  try {
    logado = await obterUsuarioLogado();
  } catch {
    location.replace(LOGIN); // sem conexão: não dá para confirmar quem entrou
    return;
  }
  if (!logado) {
    // Sem sessão ao abrir a tela: pode ser quem nunca entrou, então vai ao login sem o aviso de
    // "sessão expirou". O aviso fica para o 401 no meio do uso (servicos/api.js).
    location.replace(LOGIN);
    return;
  }
  if (logado.perfil !== PERFIL) {
    location.replace(HOME_DE_CADA_PERFIL[logado.perfil] ?? LOGIN);
    return;
  }
  montarTela(logado);
}

iniciar();
