/* ==========================================================================
   Home do PUBLICADOR (issue #15). "Enviados recentemente" e o resumo vêm da API
   (issue #52); retornos agendados e pontos de melhoria ainda vêm de dados-mock.js.
   Regra: este arquivo importa apenas de ../componentes, ../servicos, ../utils e do próprio
   dados-mock.js. Nunca da pasta de outro perfil.
   ========================================================================== */
import { layoutHome, ativarLayoutHome, atualizarConteudo } from '../componentes/layout-home/layout-home.js';
import { saudacao } from '../componentes/saudacao/saudacao.js';
import { blocoResumo } from '../componentes/card-resumo/card-resumo.js';
import { secao } from '../componentes/secao/secao.js';
import { listaFeedbacks } from '../componentes/card-feedback/card-feedback.js';
import { estadoVazio } from '../componentes/estado-vazio/estado-vazio.js';
import { listaLembretes } from '../componentes/lista-lembretes/lista-lembretes.js';
import { listaMetasPontos } from '../componentes/card-meta-ponto/card-meta-ponto.js';
import { mostrarToast } from '../componentes/toast/toast.js';
import { plural } from '../utils/plural.js';
import { usuario as usuarioExemplo, retornosAgendados, pontosMelhoria } from './dados-mock.js';
import { obterUsuarioLogado } from '../servicos/auth.js';
import { listarEnviados } from '../servicos/feedback.js';

const PERFIL = 'publicador';
/* Caminhos a partir de publicador/home.html. */
const LOGIN = '../index.html';
const HOME_DE_CADA_PERFIL = { publicador: 'home.html', receptor: '../receptor/home.html', admin: '../admin/home.html' };

/* Aviso deixado pela tela de envio ("Feedback enviado para {nome}."), mostrado uma vez. */
const CHAVE_AVISO = 'fb-aviso-home';

/* Quem entrou, confirmado pelo servidor antes de montar a tela (issue #43). */
let usuario = null;

/* Feedbacks enviados (GET /feedbacks/enviados, issue #52).
   situacao: 'carregando' | 'pronto' | 'erro'. */
let enviados = { situacao: 'carregando', feedbacks: [], resumo: null, mensagem: '' };

/* Telas deste perfil. href "#" = tela que será criada em outra issue
   (o clique mostra "Tela em construção"). Troque pelo caminho real quando existir. */
const ROTAS = {
  painel: 'home.html',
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

/* Bloco exclusivo do publicador: lista de retornos + ação de agendar (UC06, UC14). */
function blocoProximosRetornos() {
  const botaoAgendar = '<div class="retornos__acoes"><button class="btn ghost sm" type="button" data-acao="agendar-retorno">Agendar retorno</button></div>';
  return secao({
    titulo: 'Próximos retornos',
    conteudo: listaLembretes(retornosAgendados, {
      vazio: { titulo: 'Nenhum retorno agendado', texto: 'Agende um retorno para não esquecer de acompanhar o que foi combinado.' },
    }) + botaoAgendar,
  });
}

/* Conteúdo do bloco "Enviados recentemente": carregando, erro, vazio ou a lista. */
function conteudoEnviados() {
  if (enviados.situacao === 'carregando') {
    return '<p class="carregando" role="status">Carregando feedbacks enviados...</p>';
  }
  if (enviados.situacao === 'erro') {
    return `<div role="alert">${estadoVazio({ titulo: 'Não foi possível carregar os feedbacks enviados', texto: enviados.mensagem })}</div>`;
  }
  return listaFeedbacks(enviados.feedbacks, {
    modo: 'enviado',
    vazio: { titulo: 'Você ainda não enviou feedbacks', texto: 'Quando enviar, os últimos aparecem aqui.', acao: { texto: 'Enviar o primeiro', href: ROTAS.enviar } },
  });
}

function montarConteudo() {
  const resumo = enviados.situacao === 'pronto' ? enviados.resumo : null;
  const total = resumo?.total ?? 0;
  // Sem resposta da API ainda (ou com erro), o resumo mostra "…" ou "—" no lugar do número.
  const semNumero = enviados.situacao === 'carregando' ? '…' : '—';

  return [
    saudacao({
      nome: usuario.nome,
      texto: resumo
        ? `Você já enviou ${total} ${plural(total, 'feedback', 'feedbacks')}. Cada semente é um retorno que ajuda alguém do time a crescer.`
        : 'Cada semente é um retorno que ajuda alguém do time a crescer.',
      acoes: [{ texto: 'Enviar feedback', href: ROTAS.enviar }],
      sementes: total,
    }),

    blocoResumo([
      { valor: resumo ? total : semNumero, rotulo: 'enviados' },
      { valor: resumo ? resumo.pontos_melhoria_em_aberto : semNumero, rotulo: 'pontos de melhoria em aberto' },
      { valor: retornosAgendados.length, rotulo: 'retornos agendados' },
    ]),

    `<div class="home__colunas">${
      secao({
        titulo: 'Enviados recentemente',
        link: { texto: 'Ver todos', href: ROTAS.enviados },
        conteudo: conteudoEnviados(),
      }) + blocoProximosRetornos()
    }</div>`,

    `<div class="home__linha">${
      secao({
        titulo: 'Pontos de melhoria em acompanhamento',
        link: { texto: 'Ver todos', href: ROTAS.melhorias },
        conteudo: listaMetasPontos(pontosMelhoria, {
          vazio: { titulo: 'Nenhum ponto em acompanhamento', texto: 'Os pontos registrados nos seus feedbacks aparecem aqui, com o status de cada um.' },
        }),
      })
    }</div>`,
  ].join('');
}

function desenhar() {
  atualizarConteudo(raiz, montarConteudo());
}

/* Busca os enviados na API. Se falhar, só o bloco mostra o erro; o resto da home continua. */
async function carregarEnviados() {
  try {
    const { feedbacks, resumo } = await listarEnviados({ limite: 4 });
    enviados = { situacao: 'pronto', feedbacks, resumo, mensagem: '' };
  } catch (erro) {
    if (erro.status === 401) return; // a API já levou para o login
    enviados = { situacao: 'erro', feedbacks: [], resumo: null, mensagem: erro.message };
  }
  desenhar();
}

/* Mostra, uma vez, o aviso deixado pela tela de envio. */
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
  usuario = { ...usuarioExemplo, nome: logado.nome, papel: 'Publicador' };
  raiz.innerHTML = layoutHome({ usuario, itensMenu: ITENS_MENU, paginaAtual: 'painel', homeHref: ROTAS.painel });
  desenhar();
  ativarLayoutHome(raiz);
  mostrarAvisoPendente();
  carregarEnviados();

  raiz.addEventListener('click', (evento) => {
    if (!evento.target.closest('[data-acao="agendar-retorno"]')) return;
    // TODO(back-end): abrir o fluxo de agendamento (UC06) quando a tela existir.
    mostrarToast('Agendar retorno estará disponível em breve.');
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
