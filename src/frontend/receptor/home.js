/* ==========================================================================
   Home do RECEPTOR (issue #15). "Recebidos recentemente" e o resumo vêm da API
   (issue #53); metas e lembretes ainda vêm de dados-mock.js. "Ver feedback" abre
   o detalhe em um <dialog> na própria home (componentes/detalhe-feedback).
   Regra: este arquivo importa apenas de ../componentes, ../servicos, ../utils e do próprio
   dados-mock.js. Nunca da pasta de outro perfil.
   ========================================================================== */
import { layoutHome, ativarLayoutHome, atualizarConteudo } from '../componentes/layout-home/layout-home.js';
import { saudacao } from '../componentes/saudacao/saudacao.js';
import { blocoResumo } from '../componentes/card-resumo/card-resumo.js';
import { secao } from '../componentes/secao/secao.js';
import { listaFeedbacks } from '../componentes/card-feedback/card-feedback.js';
import { abrirDetalheFeedback } from '../componentes/detalhe-feedback/detalhe-feedback.js';
import { estadoVazio } from '../componentes/estado-vazio/estado-vazio.js';
import { listaLembretes } from '../componentes/lista-lembretes/lista-lembretes.js';
import { listaMetasPontos } from '../componentes/card-meta-ponto/card-meta-ponto.js';
import { plural } from '../utils/plural.js';
import { usuario as usuarioExemplo, metas, lembretes } from './dados-mock.js';
import { obterUsuarioLogado } from '../servicos/auth.js';
import { listarRecebidos } from '../servicos/feedback.js';

const PERFIL = 'receptor';
/* Caminhos a partir de receptor/home.html. */
const LOGIN = '../index.html';
const HOME_DE_CADA_PERFIL = { publicador: '../publicador/home.html', receptor: 'home.html' };

/* Quem entrou, confirmado pelo servidor antes de montar a tela (issue #43). */
let usuario = null;

/* Feedbacks recebidos (GET /feedbacks/recebidos, issue #53).
   situacao: 'carregando' | 'pronto' | 'erro'. */
let recebidos = { situacao: 'carregando', feedbacks: [], resumo: null, mensagem: '' };

/* Telas deste perfil. href "#" = tela que será criada em outra issue
   (o clique mostra "Tela em construção"). Troque pelo caminho real quando existir. */
const ROTAS = {
  painel: 'home.html',
  recebidos: '#',
  historico: '#',
  metas: '#',
  lembretes: '#',
};

const ITENS_MENU = [
  { id: 'painel',    rotulo: 'Painel',    icone: '🏡', href: ROTAS.painel },
  { id: 'recebidos', rotulo: 'Recebidos', icone: '💌', href: ROTAS.recebidos },
  { id: 'historico', rotulo: 'Histórico', icone: '🗂️', href: ROTAS.historico },
  { id: 'metas',     rotulo: 'Metas',     icone: '🎯', href: ROTAS.metas },
  { id: 'lembretes', rotulo: 'Lembretes', icone: '🔔', href: ROTAS.lembretes },
];

const raiz = document.getElementById('raiz');

/* Conteúdo do bloco "Recebidos recentemente": carregando, erro, vazio ou a lista. */
function conteudoRecebidos() {
  if (recebidos.situacao === 'carregando') {
    return '<p class="carregando" role="status">Carregando feedbacks recebidos...</p>';
  }
  if (recebidos.situacao === 'erro') {
    return `<div role="alert">${estadoVazio({ titulo: 'Não foi possível carregar os feedbacks recebidos', texto: recebidos.mensagem })}</div>`;
  }
  return listaFeedbacks(recebidos.feedbacks, {
    modo: 'recebido',
    verDetalhe: true,
    vazio: { titulo: 'Você ainda não recebeu feedbacks', texto: 'Quando o seu líder enviar, eles aparecem aqui.' },
  });
}

function montarConteudo() {
  const resumo = recebidos.situacao === 'pronto' ? recebidos.resumo : null;
  const total = resumo?.total ?? 0;
  const metasEmAndamento = metas.filter((m) => m.status === 'em-andamento').length;
  // Sem resposta da API ainda (ou com erro), o resumo mostra "…" ou "—" no lugar do número.
  const semNumero = recebidos.situacao === 'carregando' ? '…' : '—';

  return [
    saudacao({
      nome: usuario.nome,
      texto: resumo
        ? `Você tem ${total} ${plural(total, 'feedback', 'feedbacks')} no seu cesto. Cada semente é um retorno que ajuda você a crescer.`
        : 'Cada semente é um retorno que ajuda você a crescer.',
      acoes: [{ texto: 'Ver histórico', href: ROTAS.historico }],
      sementes: total,
    }),

    blocoResumo([
      { valor: resumo ? total : semNumero, rotulo: 'recebidos' },
      { valor: metasEmAndamento, rotulo: 'metas em andamento' },
      { valor: resumo ? resumo.pontos_melhoria_em_aberto : semNumero, rotulo: 'pontos de melhoria em aberto' },
    ]),

    `<div class="home__colunas">${
      secao({
        titulo: 'Recebidos recentemente',
        link: { texto: 'Ver todos', href: ROTAS.recebidos },
        conteudo: conteudoRecebidos(),
      }) + secao({
        titulo: 'Lembretes',
        link: { texto: 'Ver todos', href: ROTAS.lembretes },
        conteudo: listaLembretes(lembretes, {
          vazio: { titulo: 'Nenhum lembrete', texto: 'Os lembretes dos pontos combinados aparecem aqui.' },
        }),
      })
    }</div>`,

    `<div class="home__linha">${
      secao({
        titulo: 'Minhas metas',
        link: { texto: 'Ver todas', href: ROTAS.metas },
        conteudo: listaMetasPontos(metas, {
          vazio: { titulo: 'Você ainda não tem metas', texto: 'As metas de desenvolvimento combinadas com o seu líder aparecem aqui, com status e prazo.' },
        }),
      })
    }</div>`,
  ].join('');
}

function desenhar() {
  atualizarConteudo(raiz, montarConteudo());
}

/* Busca os recebidos na API. Se falhar, só o bloco mostra o erro; o resto da home continua. */
async function carregarRecebidos() {
  try {
    const { feedbacks, resumo } = await listarRecebidos({ limite: 4 });
    recebidos = { situacao: 'pronto', feedbacks, resumo, mensagem: '' };
  } catch (erro) {
    if (erro.status === 401) return; // a API já levou para o login
    recebidos = { situacao: 'erro', feedbacks: [], resumo: null, mensagem: erro.message };
  }
  desenhar();
}

/* Monta a tela com o nome real de quem entrou. Só roda depois da resposta do servidor. */
function montarTela(logado) {
  usuario = { ...usuarioExemplo, nome: logado.nome, papel: 'Receptor' };
  raiz.innerHTML = layoutHome({ usuario, itensMenu: ITENS_MENU, paginaAtual: 'painel', homeHref: ROTAS.painel });
  desenhar();
  ativarLayoutHome(raiz);
  carregarRecebidos();

  // "Ver feedback": abre o detalhe no modal; ao fechar, o foco volta para este botão.
  raiz.addEventListener('click', (evento) => {
    const botao = evento.target.closest('[data-acao="ver-feedback"]');
    if (!botao) return;
    const feedback = recebidos.feedbacks.find((f) => String(f.id) === botao.dataset.id);
    if (feedback) abrirDetalheFeedback(feedback, { modo: 'recebido', origem: botao });
  });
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
