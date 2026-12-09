/* ==========================================================================
   Dados de exemplo da home do PUBLICADOR (issue #15). Nada aqui vem do back-end.
   Os feedbacks enviados e o resumo já vêm da API (servicos/feedback.js, issue #52).
   Quando a API existir, troque este arquivo por chamadas de rede que devolvam
   dados NESTE MESMO FORMATO — a home.js não precisa mudar.

   Datas: "AAAA-MM-DD". Aqui usamos dataRelativa(n) só para o exemplo ficar
   sempre "recente" (n negativo = passado, positivo = futuro).
   ========================================================================== */
import { dataRelativa } from '../utils/datas.js';

/** Quem está logado. */
export const usuario = { id: 1, nome: 'Fernando', papel: 'Gerente de Projetos' };

/** Retornos agendados e lembretes de acompanhamento (UC06, UC14). */
export const retornosAgendados = [
  { id: 1, titulo: 'Retorno com Enzo',    subtitulo: 'Descrições nos pull requests',        data: dataRelativa(2) },
  { id: 2, titulo: 'Retorno com Samara',  subtitulo: 'Apresentação da solução de testes',   data: dataRelativa(5) },
  { id: 3, titulo: 'Check-in com Matheus', subtitulo: 'Acompanhar o backlog da sprint',     data: dataRelativa(12) },
];

/**
 * Pontos de melhoria registrados nos feedbacks e o status de cada um (UC04, UC07).
 * status: 'em-aberto' | 'em-andamento' | 'concluido' | 'atrasado'
 */
export const pontosMelhoria = [
  { id: 1, titulo: 'Descrever os pull requests',            subtitulo: 'Enzo · feedback de há 4 dias',   status: 'em-andamento', prazo: dataRelativa(10) },
  { id: 2, titulo: 'Compartilhar o progresso nas dailies',  subtitulo: 'Samara · feedback de há 6 dias', status: 'em-aberto',    prazo: dataRelativa(20) },
  { id: 3, titulo: 'Documentar decisões de arquitetura',    subtitulo: 'Aimê · feedback de há 9 dias',   status: 'atrasado',     prazo: dataRelativa(-2) },
  { id: 4, titulo: 'Pedir ajuda mais cedo quando travar',   subtitulo: 'Matheus · feedback de há 12 dias', status: 'concluido',  prazo: dataRelativa(-5) },
];
