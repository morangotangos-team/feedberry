<!-- Parte do documento único da Parte III, montado por montar.py. Os links deste arquivo são relativos a docs/Arquitetura/especificacao/, onde fica o documento montado. -->

# Parte III: Arquitetura e Desenho Detalhado do FeedBerry

<!-- sem-numero -->
| | |
|---|---|
| **Instituição** | Pontifícia Universidade Católica de Goiás (PUC Goiás) |
| **Disciplina** | Arquitetura de Software |
| **Professora** | Adriana |
| **Tarefa** | Parte III: Arquitetura e Desenho Detalhado |
| **Grupo** | Morangotangos |
| **Autores** (ordem alfabética) | Aimê · Enzo Guntijo Ghislotti · Fernando Felipe · Matheus Henrique Rodrigues Mendanha · Paula Silvério de Castro |
| **Repositório** | https://github.com/morangotangos-team/feedberry |
| **Data** | Dezembro de 2026 |

## Autoria e revisão

Cada item do documento tem um autor e um revisor diferentes. A autoria e a revisão também aparecem no início de cada seção.

<!-- legenda: Autor(a) e revisor(a) de cada item do documento -->
| Item | Seções | Issue | Autor(a) | Revisor(a) |
|------|--------|-------|----------|------------|
| Introdução e identificação dos stakeholders | 1 e 2 | #44 | Paula Silvério de Castro | Matheus Henrique Rodrigues Mendanha |
| Requisitos não funcionais | 3 | #38 | Paula Silvério de Castro | Fernando Felipe |
| Ambiente operacional web | 4 | #45 | Enzo Guntijo Ghislotti | Paula Silvério de Castro |
| Nível 1: modelos de contexto | 5.1 | #39 | Aimê | Fernando Felipe |
| Níveis 2 e 3: pacotes, componentes, esquema conceitual e sequência | 5.2 e 5.3 | #46 | Matheus Henrique Rodrigues Mendanha | Aimê |
| Nível 4: modelos de código | 5.4 | #40 | Paula Silvério de Castro | Fernando Felipe |
| ADR-009: sessão por cookie assinado (citado nas Seções 3, 4, 5.3 e 5.4) | ADRs | #42 | Fernando Felipe | Paula Silvério de Castro |
| Consolidação do documento único | Todo o documento | #47 | Paula Silvério de Castro | Enzo Guntijo Ghislotti |

Conferência por integrante (ninguém revisa um item de que é autor):

<!-- legenda: Autoria e revisão por integrante -->
| Integrante | Autor(a) de | Revisor(a) de |
|------------|-------------|---------------|
| Aimê | Seção 5.1 | Seções 5.2 e 5.3 |
| Enzo Guntijo Ghislotti | Seção 4 | Consolidação |
| Fernando Felipe | ADR-009 | Seções 3, 5.1 e 5.4 |
| Matheus Henrique Rodrigues Mendanha | Seções 5.2 e 5.3 | Seções 1 e 2 |
| Paula Silvério de Castro | Seções 1, 2, 3 e 5.4; consolidação | Seção 4; ADR-009 |

## Convenções

- **Códigos de fonte** dos requisitos: **Q1-x** e **Q2-x** (formulários de líderes e de colaboradores, coluna x), **E1-n** e **E2-n** (entrevistas com o líder e com o colaborador, pergunta n), **FL** (fluxograma de login), **DE** (decisão da equipe). Os significados completos estão na [análise dos artefatos](../../Artefatos_Requisitos/analise/Analise%20dos%20artefatos.md).
- **«proposto»**: nos diagramas e nas tabelas, marca o que faz parte do sistema completo, mas ainda não existe no código ou fica fora do MVP.
- **Requisitos como proposta**: os requisitos e as prioridades ainda não foram validados com o cliente.
- As decisões de arquitetura são citadas como **ADR-nnn** e estão em [docs/Arquitetura/ADRs](../ADRs/README.md).
- Figuras e tabelas são numeradas em sequência no documento todo e citadas no texto pelo número.
