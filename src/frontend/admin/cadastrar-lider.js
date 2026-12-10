/* ==========================================================================
   Tela de CADASTRO DE LÍDER do administrador (issue #78, RF02, ADR-012).
   - confere a sessão antes de mostrar a tela (como as homes, issue #43);
   - valida no navegador com as MESMAS regras do back-end (#77);
   - envia (POST /usuarios/lideres) e volta para a home com "Conta de {nome} criada.".
   O comportamento do formulário vem do componente formulario-cadastro.
   Regra: este arquivo importa apenas de ../componentes, ../servicos e ../utils.
   Nunca da pasta de outro perfil.
   ========================================================================== */
import { layoutHome, ativarLayoutHome, atualizarConteudo } from '../componentes/layout-home/layout-home.js';
import { ativarFormularioCadastro } from '../componentes/formulario-cadastro/formulario-cadastro.js';
import { obterUsuarioLogado } from '../servicos/auth.js';
import { cadastrarLider } from '../servicos/usuarios.js';

const PERFIL = 'admin';
/* Caminhos a partir de admin/cadastrar-lider.html. */
const LOGIN = '../index.html';
const HOME = 'home.html';
const HOME_DE_CADA_PERFIL = { admin: HOME, publicador: '../publicador/home.html', receptor: '../receptor/home.html' };

/* Aviso que a home mostra depois do cadastro (lido e apagado por home.js). Só o texto do aviso:
   nada do formulário, e muito menos a senha, vai para o armazenamento do navegador. */
const CHAVE_AVISO = 'fb-aviso-home';

const ITENS_MENU = [
  { id: 'painel',          rotulo: 'Painel',          icone: '🏡', href: HOME },
  { id: 'cadastrar-lider', rotulo: 'Cadastrar líder', icone: '🧑‍💼', href: 'cadastrar-lider.html' },
];

const raiz = document.getElementById('raiz');

function guardarAvisoParaHome(texto) {
  try {
    sessionStorage.setItem(CHAVE_AVISO, texto);
  } catch {
    /* armazenamento bloqueado: a home abre sem o aviso */
  }
}

function montarTela(logado) {
  const usuario = { nome: logado.nome, papel: 'Administrador' };
  raiz.innerHTML = layoutHome({ usuario, itensMenu: ITENS_MENU, paginaAtual: 'cadastrar-lider', homeHref: HOME });
  ativarLayoutHome(raiz);

  atualizarConteudo(raiz, '');
  const fragmento = document.getElementById('modelo-formulario').content.cloneNode(true);
  const form = fragmento.querySelector('form');
  raiz.querySelector('[data-conteudo]').append(fragmento);

  ativarFormularioCadastro(form, {
    cadastrar: cadastrarLider,
    aoCadastrar: (criado, dados) => {
      guardarAvisoParaHome(`Conta de ${criado.nome ?? dados.nome} criada.`);
      location.replace(HOME); // replace: o Voltar do navegador não reabre o formulário já enviado
    },
  });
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
