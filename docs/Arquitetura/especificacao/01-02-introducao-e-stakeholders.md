# 1. Introdução e 2. Identificação dos stakeholders

Seções 1 e 2 do documento da Parte III (Arquitetura e Desenho Detalhado). Apresentam o documento e o **FeedBerry**, identificam quem tem interesse no sistema e o que cada um espera dele, e ligam cada preocupação aos requisitos.

| | |
|---|---|
| **Issue** | [#44](https://github.com/morangotangos-team/feedberry/issues/44) |
| **Autora** | Paula Silvério de Castro |
| **Revisor** | Matheus |
| **Base** | Branch `develop` em 2026-12-10, com o cadastro de contas (PRs [#80](https://github.com/morangotangos-team/feedberry/pull/80) e [#81](https://github.com/morangotangos-team/feedberry/pull/81), [ADR-012](../ADRs/ADR-012-administrador-fixo-e-cadastro-de-contas.md)) |
| **Fontes** | [Documento Visão](../../Artefatos_Requisitos/visao/Documento%20Visao%20e%20Casos%20de%20Uso.md) · [Análise dos artefatos](../../Artefatos_Requisitos/analise/Analise%20dos%20artefatos.md) · [Síntese das entrevistas e questionários](../../Artefatos_Requisitos/sintese/Sintese%20das%20entrevistas%20e%20questionarios.md) · [Requisitos funcionais](../../Artefatos_Requisitos/requisitos/Requisitos%20funcionais.md) · [Requisitos não funcionais](../../Artefatos_Requisitos/requisitos/Requisitos%20nao%20funcionais.md) · [Pesquisa documental (LGPD e ISO 25010)](../../Artefatos_Requisitos/pesquisa-documental/Pesquisa%20documental%20(LGPD%20e%20ISO%2025010).md) · [ADRs](../ADRs/README.md) |
| **Última atualização** | 2026-12-10 |

> ⚠️ Os requisitos e as preocupações continuam como **proposta**: ainda não foram validados com o cliente.

## 1. Introdução

### 1.1 Visão geral do documento

Este documento descreve a **arquitetura e o desenho detalhado** do FeedBerry, a Parte III do trabalho da disciplina de Arquitetura de Software (PUC Goiás). Ele parte dos artefatos de requisitos da Parte II (questionários, entrevistas, Documento Visão, casos de uso e requisitos) e mostra como o sistema foi organizado para atendê-los.

**A quem se destina:**

| Leitor | O que procura no documento |
|--------|----------------------------|
| Professora da disciplina (avaliadora) | Se a arquitetura atende ao enunciado e se é consistente, rastreável e navegável |
| Equipe Morangotangos | Uma referência única para implementar, revisar e manter o sistema |
| Quem for manter ou estender o FeedBerry | Por que cada decisão foi tomada (ADRs) e onde cada parte está no código |
| Cliente (líderes, colaboradores e RH da empresa) | O que o sistema faz, para quem, e quais pontos ainda dependem de validação |

**O que cobre:** a descrição segue o **modelo C4** (BROWN, 2018), adaptado no Anexo I do enunciado, que apresenta a arquitetura em quatro níveis de zoom: contexto (nível 1), pacotes (nível 2), componentes (nível 3) e código (nível 4). Antes dos níveis, o documento identifica os stakeholders (Seção 2), os requisitos não funcionais com o racional dos mecanismos que os atendem (Seção 3) e o ambiente operacional web (Seção 4). A noção de stakeholder e de preocupação (*concern*) segue a ISO/IEC/IEEE 42010 (ISO/IEC/IEEE, 2022).

**O que não cobre:** a validação dos requisitos com o cliente, o plano de testes de aceitação e a implantação em produção. As funcionalidades fora do MVP (ver 1.2) aparecem nos modelos marcadas como **«proposto»**.

### 1.2 Objetivo do sistema

O FeedBerry é um **sistema web de gestão de feedbacks** entre líderes e colaboradores, inspirado no Aba+. O Documento Visão resume o problema assim:

| | |
|---|---|
| **Problema** | Falta de registro centralizado dos feedbacks, acompanhamento que se perde depois da conversa e ausência de um canal seguro para feedback anônimo |
| **Quem é afetado** | **Líderes**, que não têm como embasar promoções e retenção, e **colaboradores**, que não têm clareza sobre as próprias metas de desenvolvimento |
| **Impacto** | Baixo engajamento, falhas de comunicação e desenvolvimento estagnado |
| **Solução** | Um sistema web que centraliza o histórico de feedbacks, liga os pontos de melhoria a um acompanhamento contínuo e garante o anonimato quando ele for escolhido, em conformidade com a LGPD |

As entrevistas e os questionários confirmam o problema: hoje os líderes registram feedbacks em planilha, papel ou só na memória (Q1-G, E1-6), não existe histórico único por colaborador (E1-8) e 3 de 5 colaboradores não conseguem consultar feedbacks antigos (Q2-H).

**Escopo do MVP.** O grupo decidiu que o MVP cobre o ciclo básico do feedback ([ADR-006](../ADRs/ADR-006-perfil-da-conta.md), [ADR-012](../ADRs/ADR-012-administrador-fixo-e-cadastro-de-contas.md)):

| Perfil no login | Quem é | O que faz no MVP |
|-----------------|--------|------------------|
| `publicador` | Líder | Envia feedback com pontos de melhoria a um colaborador da equipe, consulta os que enviou e cadastra os colaboradores da equipe |
| `receptor` | Colaborador | Recebe e lê os feedbacks, com os pontos de melhoria |
| `admin` | Administrador fixo, criado na instalação | Cadastra os líderes, cada um com a sua equipe |

Metas de desenvolvimento, retornos agendados e lembretes, relatórios e o feedback do colaborador ao líder (identificado ou anônimo) fazem parte do sistema completo, mas ficam **fora do MVP**.

### 1.3 Estrutura do documento

| Seção | Conteúdo | Arquivo |
|-------|----------|---------|
| 1. Introdução | Visão geral, objetivo do sistema e este roteiro | [01-02-introducao-e-stakeholders.md](#1-introdução) |
| 2. Identificação dos stakeholders | Quem tem interesse no sistema, o que cada um espera e a ligação com os requisitos | [01-02-introducao-e-stakeholders.md](#2-identificação-dos-stakeholders-e-suas-preocupações) |
| 3. Requisitos não funcionais | RNF pela ISO/IEC 25010 e racional dos mecanismos de arquitetura | [03-requisitos-nao-funcionais.md](03-requisitos-nao-funcionais.md) |
| 4. Ambiente operacional web | Navegador, servidor, HTTP, sessão e formas de invocação | [04-ambiente-operacional-web.md](04-ambiente-operacional-web.md) |
| 5.1 Nível 1: contexto | Fronteira e atores, diagrama de implantação, processos de negócio e casos de uso | [05.1-nivel-1-contexto.md](05.1-nivel-1-contexto.md) |
| 5.2 Nível 2: pacotes | Diagrama de pacotes e regras de dependência | [05.2-05.3-pacotes-e-componentes.md](05.2-05.3-pacotes-e-componentes.md) |
| 5.3 Nível 3: componentes | Componentes por pacote, esquema conceitual do banco e sequência entre componentes | [05.2-05.3-pacotes-e-componentes.md](05.2-05.3-pacotes-e-componentes.md) |
| 5.4 Nível 4: código | Esquema operacional do banco, diagramas de classes, sequência de operação e contratos | [05.4-nivel-4-codigo.md](05.4-nivel-4-codigo.md) |
| Referências | Lista completa das referências citadas | Em cada seção e no documento único |
| Apêndices | Registros de reuniões e comunicações do grupo e prompts de IA | No documento único |

As decisões de arquitetura citadas ao longo do documento estão nos [ADRs](../ADRs/README.md) (ADR-001 a ADR-012).

## 2. Identificação dos stakeholders e suas preocupações

### 2.1 Stakeholders

A ISO/IEC/IEEE 42010 chama de stakeholder qualquer pessoa, grupo ou organização com interesse no sistema. A tabela separa os **atores**, que usam o FeedBerry, das **partes interessadas**, que não usam o sistema, mas são afetadas por ele ou o influenciam.

| ID | Stakeholder | Categoria | Classificação (ISO/IEC/IEEE 42010) | Fonte |
|----|-------------|-----------|-----------------------------------|-------|
| S1 | **Colaborador** | Ator | Usuário | Q2, E2 |
| S2 | **Líder / Gestor** | Ator | Usuário | Q1, E1 |
| S3 | **Administrador do FeedBerry** | Ator | Usuário e operador | DE ([ADR-012](../ADRs/ADR-012-administrador-fixo-e-cadastro-de-contas.md)) |
| S4 | **Serviço de notificação (e-mail)** «proposto» | Ator (sistema externo, a confirmar) | Sistema com que o FeedBerry interage | Análise dos artefatos (seção 3) |
| S5 | **RH / empresa contratante** | Parte interessada | Adquirente e proprietário | Documento Visão (promoções e retenção) |
| S6 | **Titulares dos dados e encarregado de dados (LGPD)** | Parte interessada | Afetado pelo sistema (titulares) e responsável pelo tratamento dos dados (encarregado) | Pesquisa documental (BRASIL, 2018) |
| S7 | **Equipe de desenvolvimento (Morangotangos)** | Parte interessada | Desenvolvedor e mantenedor | DE |
| S8 | **Fornecedores de componentes** (Flask, Werkzeug, SQLAlchemy, Alembic; Google Fonts) | Parte interessada | Fornecedor | DE (`requirements.txt`, Seção 5.1.1) |
| S9 | **Professora da disciplina** | Parte interessada acadêmica | Avaliadora | Enunciado da Parte III |

**Observações:**

- O líder também é colaborador no diagrama de casos de uso (generalização), mas no MVP cada conta entra com um perfil só ([ADR-006](../ADRs/ADR-006-perfil-da-conta.md)).
- O administrador (S3) nasceu da dúvida 2 da análise ("quem cria as contas?"). O grupo decidiu que não há cadastro livre: existe um administrador fixo, criado na instalação, que cadastra os líderes, e cada líder cadastra os colaboradores da sua equipe ([ADR-012](../ADRs/ADR-012-administrador-fixo-e-cadastro-de-contas.md)). Na empresa, esse papel tende a ficar com o RH ou a TI, o que liga S3 a S5.
- Os titulares dos dados (S6) são os próprios líderes e colaboradores vistos pela LGPD: o FeedBerry trata dados pessoais deles (nome, e-mail, avaliações). O encarregado de dados é quem responde por esse tratamento na empresa contratante.

### 2.2 Preocupações de cada stakeholder

Cada preocupação tem um ID (P01 a P27) e a fonte de onde veio. Os códigos de fonte são os da [análise dos artefatos](../../Artefatos_Requisitos/analise/Analise%20dos%20artefatos.md): **Q1-x** e **Q2-x** (formulários de líderes e colaboradores, coluna x), **E1-n** e **E2-n** (entrevistas com o líder e com o colaborador, pergunta n), **FL** (fluxograma de login), **DE** (decisão da equipe), **VIS** (Documento Visão) e **LGPD** (pesquisa documental).

| ID | Stakeholder | Preocupação | Fonte |
|----|-------------|-------------|-------|
| P01 | S1 Colaborador | Consultar os feedbacks que recebeu, inclusive os antigos, em um só lugar | Q2-H (3 de 5 não conseguem) · E2-6, E2-11 |
| P02 | S1 Colaborador | Entender com clareza o que precisa melhorar | Q2-G · E2-8, E2-10, E2-11 |
| P03 | S1 Colaborador | Acompanhar as próprias metas e saber se está evoluindo | Q2-I, Q2-L · E2-7, E2-11 · VIS |
| P04 | S1 Colaborador | Dar feedback ao líder, com a opção de não se identificar, e ter certeza de que o anonimato é real | Q2-J, Q2-K (2), Q2-L · E2-12 · VIS |
| P05 | S1 Colaborador | Saber quem vê os seus feedbacks e não se sentir vigiado | Q2-L (privacidade) · E2-13 |
| P06 | S1 Colaborador | Ver o quão perto está de uma promoção | Q2-M |
| P07 | S1 Colaborador | Registrar as próprias observações sobre o que recebeu | E2-11 |
| P08 | S2 Líder | Registrar um feedback de forma rápida e simples, sem que o registro vire trabalho extra | Q1-J · E1-11, E1-13 |
| P09 | S2 Líder | Ter o histórico de cada colaborador centralizado, para lembrar o que foi dito e embasar promoções e retenção | Q1-H, Q1-K (4 de 4) · E1-6, E1-8 · VIS |
| P10 | S2 Líder | Não esquecer de retomar o que foi combinado | Q1-H, Q1-L · E1-7, E1-10 |
| P11 | S2 Líder | Acompanhar a evolução de cada pessoa da equipe e dos pontos de melhoria | Q1-I, Q1-M · E1-7, E1-12 |
| P12 | S2 Líder | Definir metas de desenvolvimento para cada colaborador | Q1-K (2) · E1-11, E1-12 |
| P13 | S2 Líder | Gerar relatórios a partir do acompanhamento | Q1-K (1) |
| P14 | S2 Líder | Evitar que o feedback seja recebido como algo pessoal | Q1-L |
| P15 | S2 Líder | Cadastrar os colaboradores da própria equipe, sem depender de outra pessoa | DE (ADR-012) |
| P16 | S3 Administrador | Controlar quem entra no sistema: sem cadastro livre, cada conta criada por alguém responsável e dentro de uma equipe | DE (ADR-012) · análise, dúvida 2 |
| P17 | S3 Administrador | Ter uma conta de administração que não possa ser alterada nem duplicada | DE (ADR-012) |
| P18 | S4 Serviço de notificação | Receber do FeedBerry os lembretes em um formato e por um canal definidos | Análise (seção 3, dúvida 6) |
| P19 | S5 RH / empresa | Ter dados confiáveis sobre a evolução das pessoas para decidir promoções e retenção | VIS |
| P20 | S5 RH / empresa | Que o sistema seja de fato usado (engajamento), e não abandonado | VIS (impacto) · E1-13 |
| P21 | S5 RH / empresa · S6 Titulares | Tratar dados pessoais e avaliações em conformidade com a LGPD | VIS · LGPD |
| P22 | S6 Titulares | Ter as credenciais e os dados pessoais protegidos, sem expor quem tem conta | LGPD · DE (#9) |
| P23 | S6 Titulares | Ter atendidos os direitos do titular (acesso, correção, eliminação) sem perder o histórico de que a empresa precisa | LGPD |
| P24 | S7 Equipe | Código fácil de entender, testar e mudar por qualquer integrante | DE (ADR-003, ADR-008) |
| P25 | S7 Equipe | Poder trocar o banco (SQLite → PostgreSQL), funcionar em computador e celular, ser acessível e responder rápido com o histórico crescendo | DE (#6, #13, #15, #38) |
| P26 | S8 Fornecedores | Uso dos componentes dentro das licenças e dos termos de uso, com versões fixadas | DE (`requirements.txt`) |
| P27 | S9 Professora | Documentação conforme o enunciado: rastreável, consistente, navegável e com autoria e revisão identificadas | Enunciado da Parte III |

### 2.3 Matriz stakeholder × preocupação × requisito

Os requisitos são os da Parte II: **RF01 a RF14** ([requisitos funcionais](../../Artefatos_Requisitos/requisitos/Requisitos%20funcionais.md)) e **RNF01 a RNF10** ([Seção 3](03-requisitos-nao-funcionais.md); RNF09 e RNF10 foram acrescentados lá). Quando nenhuma preocupação leva a requisito, a linha diz **sem requisito** e o motivo.

| Preocupação | S1 | S2 | S3 | S4 | S5 | S6 | S7 | S8 | S9 | Requisitos |
|-------------|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|------------|
| P01 Consultar feedbacks e histórico | ● | | | | | | | | | RF09, RF10 |
| P02 Clareza do que melhorar | ● | | | | | | | | | RF04 |
| P03 Acompanhar metas e evolução | ● | | | | | | | | | RF05, RF11 |
| P04 Feedback ao líder com anonimato real | ● | | | | | | | | | RF12, RF13, RNF04 |
| P05 Quem vê os feedbacks, sem vigilância | ● | | | | | ● | | | | RNF04 (só o anonimato). **Sem requisito** para a visibilidade: depende da dúvida 5 da análise |
| P06 Distância de uma promoção | ● | | | | ● | | | | | **Sem requisito**: fora do escopo até a dúvida 7 da análise ser respondida |
| P07 Registrar as próprias observações | ● | | | | | | | | | **Sem requisito**: apareceu só em E2-11; sugestão para a validação com o cliente |
| P08 Registro rápido e simples | | ● | | | ● | | | | | RF03, RNF01 |
| P09 Histórico centralizado | | ● | | | ● | | | | | RF10, RNF07, RNF09 |
| P10 Não esquecer de retomar | | ● | | ● | | | | | | RF06, RF14 |
| P11 Acompanhar a evolução da equipe | | ● | | | ● | | | | | RF04, RF07 |
| P12 Definir metas | | ● | | | | | | | | RF05 |
| P13 Relatórios | | ● | | | ● | | | | | RF08 |
| P14 Feedback recebido como pessoal | | ● | | | | | | | | **Sem requisito**: é questão de cultura e de como o feedback é escrito, não de software. Os pontos de melhoria (RF04) ajudam a manter o foco no trabalho |
| P15 Cadastrar a própria equipe | | ● | | | | | | | | RF02 |
| P16 Controle de quem entra | | | ● | | ● | ● | | | | RF01, RF02, RNF03 |
| P17 Administração inalterável | | | ● | | | | | | | RF02 (regra do ADR-012) |
| P18 Canal dos lembretes definido | | ● | | ● | | | | | | RF14 (canal em aberto, dúvida 6 da análise) |
| P19 Dados para promoção e retenção | | ● | | | ● | | | | | RF07, RF08, RF10 |
| P20 Uso de fato (engajamento) | ● | ● | | | ● | | | | | RNF01, RNF05, RNF06 |
| P21 Conformidade com a LGPD | | | | | ● | ● | | | | RNF02, RNF04, RNF07 |
| P22 Proteção de credenciais e dados | ● | ● | ● | | | ● | | | | RNF02, RNF03 |
| P23 Direitos do titular | | | | | ● | ● | | | | **Sem requisito**: não há fluxo para pedidos do titular. Há tensão com o RNF07 (o histórico não é apagado), a resolver com o encarregado de dados |
| P24 Manutenibilidade | | | | | | | ● | | ● | RNF10 |
| P25 Portabilidade, responsividade, acessibilidade e desempenho | | | | | | | ● | | | RNF05, RNF06, RNF08, RNF09 |
| P26 Licenças e versões dos componentes | | | | | | | ● | ● | | **Sem requisito**: decisão da equipe (versões fixadas no `requirements.txt`) |
| P27 Documentação conforme o enunciado | | | | | | | ● | | ● | **Sem requisito de produto**: atendido pela [matriz de rastreabilidade](../../Artefatos_Requisitos/rastreabilidade/Matriz%20de%20rastreabilidade.md), pelos ADRs e pela tabela de autoria do documento único |

**Leitura da matriz:**

- Todo requisito funcional aparece em pelo menos uma preocupação. RF01 e RF02, que vinham só do fluxograma de login, ganharam o administrador (S3) e o RH (S5) como interessados com o ADR-012.
- O colaborador (S1) e o líder (S2) concentram as preocupações, o que confirma o MVP: o envio pelo líder (RF03, RF04) e o recebimento pelo colaborador (RF09, RF10).
- Seis preocupações ficam **sem requisito**, uma delas só em parte (P05, P06, P07, P14, P23 e P26). P06, P07 e P23 são sugestões para levar à validação com o cliente; P14 e P26 não pedem software.

## Referências

ANTHROPIC. **Claude** (modelo Claude Opus 5.5). Assistente de inteligência artificial. Disponível em: https://claude.ai. Acesso em: 10 dez. 2026. Usado para cruzar o Documento Visão, a análise dos artefatos, a síntese das entrevistas e os requisitos e para redigir a primeira versão destas seções, depois revisada pela autora. Pedido feito: "Faz os outros 3 (26, 44 e 47)", com o escopo e os critérios de aceite da issue #44.

BRASIL. Lei nº 13.709, de 14 de agosto de 2018. Lei Geral de Proteção de Dados Pessoais (LGPD). **Diário Oficial da União**, Brasília, DF, 15 ago. 2018.

BROWN, Simon. **The C4 model for visualising software architecture**. 2018. Disponível em: https://c4model.com. Acesso em: 10 dez. 2026.

INTERNATIONAL ORGANIZATION FOR STANDARDIZATION; INTERNATIONAL ELECTROTECHNICAL COMMISSION; INSTITUTE OF ELECTRICAL AND ELECTRONICS ENGINEERS. **ISO/IEC/IEEE 42010:2022**: Software, systems and enterprise — Architecture description. Genebra: ISO, 2022.

LARMAN, Craig. **Utilizando UML e padrões**: uma introdução à análise e ao projeto orientados a objetos e ao desenvolvimento iterativo. 3. ed. Porto Alegre: Bookman, 2007. Cap. 7: Outros requisitos (Documento Visão).

## Histórico

| Data | Autor(a) | Alteração |
|------|----------|-----------|
| 2026-12-10 | Paula Silvério de Castro | Criação das seções 1 e 2 da Parte III (issue #44). Revisão: Matheus |
