/* ==========================================================================
   Tela "Minha equipe" do PUBLICADOR (issue #78, RF02, ADR-012): o líder cadastra
   os colaboradores (receptores) da própria equipe.
   - confere a sessão antes de mostrar a tela (como as homes, issue #43);
   - formulário de cadastro (POST /usuarios/colaboradores), com as MESMAS regras do back-end (#77);
   - ao lado (ou abaixo, no celular), a lista "Minha equipe" (GET /usuarios/colaboradores),
     atualizada depois de cada cadastro, com o aviso "Conta de {nome} criada.".
   O comportamento do formulário vem do componente formulario-cadastro.
   Regra: este arquivo importa apenas de ../componentes, ../servicos e ../utils.
   Nunca da pasta de outro perfil.
   ========================================================================== */
import { layoutHome, ativarLayoutHome, atualizarConteudo } from '../componentes/layout-home/layout-home.js';
import { ativarFormularioCadastro } from '../componentes/formulario-cadastro/formulario-cadastro.js';
import { secao } from '../componentes/secao/secao.js';
import { estadoVazio } from '../componentes/estado-vazio/estado-vazio.js';
import { avatar } from '../componentes/avatar/avatar.js';
import { mostrarToast } from '../componentes/toast/toast.js';
import { escaparHtml } from '../utils/escapar-html.js';
import { plural } from '../utils/plural.js';
import { obterUsuarioLogado } from '../servicos/auth.js';
import { listarColaboradores, cadastrarColaborador } from '../servicos/usuarios.js';

const PERFIL = 'publicador';
/* Caminhos a partir de publicador/cadastrar-colaborador.html. */
const LOGIN = '../index.html';
const HOME = 'home.html';
const HOME_DE_CADA_PERFIL = { publicador: HOME, receptor: '../receptor/home.html', admin: '../admin/home.html' };

/* Telas deste perfil. href "#" = tela que será criada em outra issue. */
const ITENS_MENU = [
  { id: 'painel',    rotulo: 'Painel',    icone: '🏡', href: HOME },
  { id: 'enviar',    rotulo: 'Enviar',    icone: '✍️', href: 'enviar-feedback.html' },
  { id: 'enviados',  rotulo: 'Enviados',  icone: '🚀', href: '#' },
  { id: 'retornos',  rotulo: 'Retornos',  icone: '⏰', href: '#' },
  { id: 'melhorias', rotulo: 'Melhorias', icone: '🌱', href: '#' },
  { id: 'equipe',    rotulo: 'Equipe',    icone: '👥', href: 'cadastrar-colaborador.html' },
];

const raiz = document.getElementById('raiz');

/* Colaboradores da equipe (GET /usuarios/colaboradores). situacao: 'carregando' | 'pronto' | 'erro'. */
let equipe = { situacao: 'carregando', nome: '', colaboradores: [], mensagem: '' };

/* ---------- lista "Minha equipe" ---------- */
function itemColaborador(c) {
  const inativo = c.ativo === false ? '<span class="colaborador__inativo">Inativo</span>' : '';
  return `<li class="colaborador">${avatar({ nome: c.nome, tamanho: 'sm' })}<div class="colaborador__quem"><strong>${escaparHtml(c.nome)}</strong><span>${escaparHtml(c.email)}</span></div>${inativo}</li>`;
}

function conteudoEquipe() {
  if (equipe.situacao === 'carregando') {
    return '<p class="carregando" role="status">Carregando a sua equipe...</p>';
  }
  if (equipe.situacao === 'erro') {
    return `<div role="alert">${estadoVazio({ titulo: 'Não foi possível carregar a sua equipe', texto: equipe.mensagem })}</div>`;
  }
  const total = equipe.colaboradores.length;
  const nome = equipe.nome
    ? `<p class="equipe__nome">Equipe ${escaparHtml(equipe.nome)} · ${total} ${plural(total, 'pessoa', 'pessoas')}</p>`
    : '';
  if (!total) {
    return nome + estadoVazio({
      titulo: 'Ninguém na sua equipe ainda',
      texto: 'Cadastre o primeiro colaborador no formulário. Ele aparece aqui e na lista de quem pode receber os seus feedbacks.',
    });
  }
  const ordenados = [...equipe.colaboradores].sort((a, b) => String(a.nome).localeCompare(String(b.nome), 'pt-BR'));
  return `${nome}<ul class="colaboradores">${ordenados.map(itemColaborador).join('')}</ul>`;
}

function desenharEquipe() {
  raiz.querySelector('[data-equipe]').innerHTML = secao({ titulo: 'Minha equipe', conteudo: conteudoEquipe() });
}

/* Busca a equipe na API. Se falhar, só a lista mostra o erro; o formulário continua. */
async function carregarEquipe() {
  try {
    const resposta = await listarColaboradores();
    equipe = { situacao: 'pronto', nome: resposta.equipe?.nome ?? '', colaboradores: resposta.colaboradores, mensagem: '' };
  } catch (erro) {
    if (erro.status === 401) return; // a API já levou para o login
    equipe = { situacao: 'erro', nome: '', colaboradores: [], mensagem: erro.message };
  }
  desenharEquipe();
}

/* ---------- montagem da tela ---------- */
function montarTela(logado) {
  const usuario = { nome: logado.nome, papel: 'Publicador' };
  raiz.innerHTML = layoutHome({ usuario, itensMenu: ITENS_MENU, paginaAtual: 'equipe', homeHref: HOME });
  ativarLayoutHome(raiz);

  atualizarConteudo(raiz, '<div class="equipe"><div data-formulario></div><div class="equipe__lista" data-equipe></div></div>');
  const fragmento = document.getElementById('modelo-formulario').content.cloneNode(true);
  const form = fragmento.querySelector('form');
  raiz.querySelector('[data-formulario]').append(fragmento);
  desenharEquipe();

  const controle = ativarFormularioCadastro(form, {
    cadastrar: cadastrarColaborador,
    aoCadastrar: (criado, dados) => {
      mostrarToast(`Conta de ${criado.nome ?? dados.nome} criada.`);
      controle.limpar(); // formulário vazio para o próximo cadastro
      carregarEquipe();
    },
  });
  carregarEquipe();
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
