/* ==========================================================================
   Dados de exemplo da home do RECEPTOR (issue #15). Nada aqui vem do back-end.
   Quando a API existir, troque este arquivo por chamadas de rede que devolvam
   dados NESTE MESMO FORMATO — a home.js não precisa mudar.

   Feedback anônimo (UC13): a API NÃO deve enviar o autor. Por isso o item
   anônimo abaixo tem "anonimo: true" e "autor: null".

   Datas: "AAAA-MM-DD". Aqui usamos dataRelativa(n) só para o exemplo ficar
   sempre "recente" (n negativo = passado, positivo = futuro).
   ========================================================================== */
import { dataRelativa } from '../utils/datas.js';

/** Quem está logado. */
export const usuario = { id: 2, nome: 'Paula', papel: 'Desenvolvedora' };

/**
 * Feedbacks que o usuário recebeu (UC09, UC10), no formato da API (issue #52):
 * conteudo, criado_em, autor, anonimo e pontos_melhoria [{ id, descricao, status }].
 * A home do receptor usa estes dados até a issue #53 ligar a tela à API.
 */
export const feedbacksRecebidos = [
  { id: 1, autor: { nome: 'Fernando' }, conteudo: 'Sua proposta de tela inicial ficou linda e muito clara. Parabéns pelo capricho!', criado_em: dataRelativa(-1), anonimo: false,
    pontos_melhoria: [{ id: 1, descricao: 'Compartilhar a tela antes das reuniões', status: 'EM_ANDAMENTO' }] },
  { id: 2, autor: null, conteudo: 'Que tal fazer uma demonstração rápida do seu protótipo para o time todo? Todo mundo ia aprender com o seu processo.', criado_em: dataRelativa(-2), anonimo: true,
    pontos_melhoria: [{ id: 2, descricao: 'Apresentar o protótipo para o time', status: 'ABERTO' }] },
  { id: 3, autor: { nome: 'Samara' }, conteudo: 'Nas últimas revisões, compartilhar a tela antes da reunião ajudaria a gente a acompanhar melhor o que você mostra.', criado_em: dataRelativa(-4), anonimo: false,
    pontos_melhoria: [{ id: 3, descricao: 'Avisar mudanças de prazo com antecedência', status: 'ABERTO' }, { id: 4, descricao: 'Escrever descrições nos pull requests', status: 'CONCLUIDO' }] },
  { id: 4, autor: { nome: 'Matheus' }, conteudo: 'Valeu por resolver o problema do layout sem precisar de ninguém. Aprendi bastante olhando a sua solução.', criado_em: dataRelativa(-7), anonimo: false,
    pontos_melhoria: [{ id: 5, descricao: 'Documentar a solução do layout', status: 'ABERTO' }] },
  { id: 5, autor: { nome: 'Enzo' }, conteudo: 'Podemos pensar em um mural de conquistas da equipe na página inicial. Combina com o seu estilo!', criado_em: dataRelativa(-10), anonimo: false,
    pontos_melhoria: [{ id: 6, descricao: 'Esboçar o mural de conquistas', status: 'ABERTO' }] },
];

/**
 * Metas de desenvolvimento do usuário (UC05, UC11).
 * status: 'em-aberto' | 'em-andamento' | 'concluido' | 'atrasado'
 */
export const metas = [
  { id: 1, titulo: 'Apresentar a arquitetura da API ao time', status: 'em-andamento', prazo: dataRelativa(14) },
  { id: 2, titulo: 'Cobrir o login com testes automatizados', status: 'em-andamento', prazo: dataRelativa(7) },
  { id: 3, titulo: 'Estudar acessibilidade em formulários',   status: 'em-aberto',    prazo: dataRelativa(30) },
  { id: 4, titulo: 'Concluir o curso de UX writing',          status: 'concluido',    prazo: dataRelativa(-3) },
];

/**
 * Pontos de melhoria combinados com o líder (UC09, UC11). A home só mostra a
 * quantidade em aberto, no resumo.
 */
export const pontosMelhoria = [
  { id: 1, titulo: 'Compartilhar a tela antes das reuniões', status: 'em-andamento' },
  { id: 2, titulo: 'Avisar mudanças de prazo com antecedência', status: 'em-aberto' },
  { id: 3, titulo: 'Escrever descrições nos pull requests', status: 'concluido' },
];

/** Lembretes dos pontos combinados (UC14). */
export const lembretes = [
  { id: 1, titulo: 'Retomar o ponto: compartilhar a tela', subtitulo: 'Combinado com Fernando', data: dataRelativa(2) },
  { id: 2, titulo: 'Revisar a meta de testes automatizados', subtitulo: 'Meta em andamento',     data: dataRelativa(6) },
  { id: 3, titulo: 'Conversa de acompanhamento mensal',      subtitulo: 'Combinado com Fernando', data: dataRelativa(15) },
];
