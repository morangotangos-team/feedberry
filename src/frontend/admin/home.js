/* ==========================================================================
   Home do ADMINISTRADOR (issue #78, ADR-012). O administrador não tem feedbacks,
   metas nem lembretes: a home mostra só os líderes cadastrados (GET /usuarios/lideres)
   e leva ao cadastro de um novo líder.
   Regra: este arquivo importa apenas de ../componentes, ../servicos e ../utils.
   Nunca da pasta de outro perfil.
   ========================================================================== */
import { layoutHome, ativarLayoutHome, atualizarConteudo } from '../componentes/layout-home/layout-home.js';
import { saudacao } from '../componentes/saudacao/saudacao.js';
import { blocoResumo } from '../componentes/card-resumo/card-resumo.js';
import { secao } from '../componentes/secao/secao.js';
import { estadoVazio } from '../componentes/estado-vazio/estado-vazio.js';
import { avatar } from '../componentes/avatar/avatar.js';
import { mostrarToast } from '../componentes/toast/toast.js';
import { escaparHtml } from '../utils/escapar-html.js';
import { plural } from '../utils/plural.js';
import { obterUsuarioLogado } from '../servicos/auth.js';
import { listarLideres } from '../servicos/usuarios.js';

const PERFIL = 'admin';
/* Caminhos a partir de admin/home.html. */
const LOGIN = '../index.html';
const HOME_DE_CADA_PERFIL = { admin: 'home.html', publicador: '../publicador/home.html', receptor: '../receptor/home.html' };

/* Aviso deixado pelo cadastro de líder ("Conta de {nome} criada."), mostrado uma vez. */
const CHAVE_AVISO = 'fb-aviso-home';

const ROTAS = {
  painel: 'home.html',
  cadastrarLider: 'cadastrar-lider.html',
};

/* Menu próprio do administrador (issue #78). */
const ITENS_MENU = [
  { id: 'painel',          rotulo: 'Painel',          icone: '🏡', href: ROTAS.painel },
  { id: 'cadastrar-lider', rotulo: 'Cadastrar líder', icone: '🧑‍💼', href: ROTAS.cadastrarLider },
];

const raiz = document.getElementById('raiz');

/* Quem entrou, confirmado pelo servidor antes de montar a tela (issue #43). */
let usuario = null;

/* Líderes (GET /usuarios/lideres). situacao: 'carregando' | 'pronto' | 'erro'. */
let lideres = { situacao: 'carregando', lista: [], mensagem: '' };

/* ---------- bloco "Líderes" ---------- */
function itemLider(lider) {
  const total = Number(lider.total_colaboradores) || 0;
  const inativo = lider.ativo === false ? '<span class="lider__inativo">Inativo</span>' : '';
  return `<li class="lider">${avatar({ nome: lider.nome })}<div class="lider__quem"><strong>${escaparHtml(lider.nome)}</strong>${inativo}<span class="lider__email">${escaparHtml(lider.email)}</span></div><dl class="lider__dados"><div><dt>Equipe</dt><dd>${escaparHtml(lider.equipe?.nome ?? '—')}</dd></div><div><dt>Colaboradores</dt><dd>${total} ${plural(total, 'colaborador', 'colaboradores')}</dd></div></dl></li>`;
}

function conteudoLideres() {
  if (lideres.situacao === 'carregando') {
    return '<p class="carregando" role="status">Carregando líderes...</p>';
  }
  if (lideres.situacao === 'erro') {
    return `<div role="alert">${estadoVazio({ titulo: 'Não foi possível carregar os líderes', texto: lideres.mensagem })}</div>`;
  }
  if (!lideres.lista.length) {
    return estadoVazio({
      titulo: 'Nenhum líder cadastrado ainda',
      texto: 'Cadastre o primeiro líder e a equipe dele. Depois, ele mesmo cadastra os colaboradores.',
      acao: { texto: 'Cadastrar líder', href: ROTAS.cadastrarLider },
    });
  }
  const ordenados = [...lideres.lista].sort((a, b) => String(a.nome).localeCompare(String(b.nome), 'pt-BR'));
  return `<ul class="lideres">${ordenados.map(itemLider).join('')}</ul>`;
}

function montarConteudo() {
  const pronto = lideres.situacao === 'pronto';
  const total = lideres.lista.length;
  const equipes = new Set(lideres.lista.map((l) => l.equipe?.id).filter((id) => id != null)).size;
  const colaboradores = lideres.lista.reduce((soma, l) => soma + (Number(l.total_colaboradores) || 0), 0);
  // Sem resposta da API ainda (ou com erro), o resumo mostra "…" ou "—" no lugar do número.
  const semNumero = lideres.situacao === 'carregando' ? '…' : '—';

  return [
    saudacao({
      nome: usuario.nome,
      texto: pronto && total
        ? `${total} ${plural(total, 'líder cadastrado', 'líderes cadastrados')}. Cada líder cadastra os colaboradores da própria equipe.`
        : 'Cadastre os líderes e as equipes. Cada líder cadastra os colaboradores da própria equipe.',
      acoes: [{ texto: 'Cadastrar líder', href: ROTAS.cadastrarLider }],
      sementes: pronto ? Math.min(total, 12) : 0,
    }),

    blocoResumo([
      { valor: pronto ? total : semNumero, rotulo: plural(total, 'líder', 'líderes') },
      { valor: pronto ? equipes : semNumero, rotulo: plural(equipes, 'equipe', 'equipes') },
      { valor: pronto ? colaboradores : semNumero, rotulo: plural(colaboradores, 'colaborador', 'colaboradores') },
    ]),

    `<div class="home__linha">${secao({ titulo: 'Líderes', conteudo: conteudoLideres() })}</div>`,
  ].join('');
}

function desenhar() {
  atualizarConteudo(raiz, montarConteudo());
}

/* Busca os líderes na API. Se falhar, só o bloco mostra o erro. */
async function carregarLideres() {
  try {
    lideres = { situacao: 'pronto', lista: await listarLideres(), mensagem: '' };
  } catch (erro) {
    if (erro.status === 401) return; // a API já levou para o login
    lideres = { situacao: 'erro', lista: [], mensagem: erro.message };
  }
  desenhar();
}

/* Mostra, uma vez, o aviso deixado pelo cadastro de líder. */
function mostrarAvisoPendente() {
  let aviso = null;
  try {
    aviso = sessionStorage.getItem(CHAVE_AVISO);
    sessionStorage.removeItem(CHAVE_AVISO);
  } catch {
    /* armazenamento bloqueado: segue sem aviso */
  }
  if (aviso) mostrarToast(aviso);
}

/* Monta a tela com o nome real de quem entrou. Só roda depois da resposta do servidor. */
function montarTela(logado) {
  usuario = { nome: logado.nome, papel: 'Administrador' };
  raiz.innerHTML = layoutHome({ usuario, itensMenu: ITENS_MENU, paginaAtual: 'painel', homeHref: ROTAS.painel });
  desenhar();
  ativarLayoutHome(raiz);
  mostrarAvisoPendente();
  carregarLideres();
}

/* Confere a sessão no servidor antes de mostrar qualquer coisa da home (issue #43).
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
    // Sem sessão ao abrir a home: pode ser quem nunca entrou, então vai ao login sem o aviso de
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
