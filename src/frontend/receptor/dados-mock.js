/* ==========================================================================
   Dados de exemplo da home do RECEPTOR (issue #15). Nada aqui vem do back-end.
   Desde a issue #53, os feedbacks recebidos e o resumo (total e pontos de melhoria
   em aberto) vêm da API (servicos/feedback.js). Ficaram aqui só metas e lembretes,
   que ainda não têm rota no back-end. Quando tiverem, troque por chamadas de rede
   que devolvam dados NESTE MESMO FORMATO.

   Datas: "AAAA-MM-DD". Aqui usamos dataRelativa(n) só para o exemplo ficar
   sempre "recente" (n negativo = passado, positivo = futuro).
   ========================================================================== */
import { dataRelativa } from '../utils/datas.js';

/** Quem está logado. */
export const usuario = { id: 2, nome: 'Paula', papel: 'Desenvolvedora' };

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

/** Lembretes dos pontos combinados (UC14). */
export const lembretes = [
  { id: 1, titulo: 'Retomar o ponto: compartilhar a tela', subtitulo: 'Combinado com Fernando', data: dataRelativa(2) },
  { id: 2, titulo: 'Revisar a meta de testes automatizados', subtitulo: 'Meta em andamento',     data: dataRelativa(6) },
  { id: 3, titulo: 'Conversa de acompanhamento mensal',      subtitulo: 'Combinado com Fernando', data: dataRelativa(15) },
];
