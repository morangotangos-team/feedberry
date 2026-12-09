# Como ver os feedbacks que você recebeu

Guia para o **colaborador** (perfil receptor) ver os feedbacks enviados pelo líder e ler cada um por inteiro, com os pontos de melhoria. Issue #53 · requisito RF09, caso de uso UC09.

> Os prints foram feitos com dados de exemplo. Os nomes e textos na sua tela serão os da sua equipe.

## Onde ficam

Entre no FeedBerry pelo **Acesso do receptor**. A sua home (o **Painel**) mostra:

- no **Resumo**, quantos **feedbacks você recebeu** no total e quantos **pontos de melhoria estão em aberto**;
- no bloco **Recebidos recentemente**, os **4 últimos feedbacks** que chegaram, do mais novo para o mais antigo.

Cada card mostra de quem veio ("De {nome}"), o começo da mensagem, quando chegou ("hoje", "ontem", "há 6 dias"), quantos pontos de melhoria o feedback tem e o botão **Ver feedback**.

Quando o líder envia um feedback novo, ele aparece aqui na próxima vez que você abrir ou recarregar a home.

![Home do colaborador com os feedbacks recebidos](imagens/ver-feedbacks-recebidos/1-recebidos-na-home.png)

## Como abrir um feedback

1. Em **Recebidos recentemente**, clique em **Ver feedback** no card que você quer ler.
2. O feedback abre em uma janela por cima da home, sem trocar de página. Ela mostra:
   - **de quem veio** e a **data completa** em que foi enviado (ex.: "Enviado em 8 de dezembro de 2026, às 08:37");
   - a **mensagem inteira**, com os parágrafos que o líder escreveu;
   - a **lista de pontos de melhoria**, cada um com o seu **status**.
3. Para voltar à home, clique em **Fechar**, aperte **Esc** ou clique fora da janela.

![Detalhe de um feedback, com a mensagem inteira e os pontos de melhoria](imagens/ver-feedbacks-recebidos/2-detalhe-do-feedback.png)

## O que são os pontos de melhoria

Um **ponto de melhoria** é algo concreto que você combinou de trabalhar a partir do feedback, por exemplo "Compartilhar a tela antes das reuniões". Todo feedback do líder vem com pelo menos um ponto.

O card mostra **quantos** pontos o feedback tem ("3 pontos de melhoria"). Para ler cada um, abra o feedback.

### O que significa cada status

| Status | O que quer dizer |
| --- | --- |
| **Em aberto** | O ponto foi registrado e ainda não começou a ser trabalhado. Todo ponto novo começa assim. |
| **Em andamento** | Você já está trabalhando nesse ponto. |
| **Concluído** | O ponto foi resolvido. |

O número **pontos de melhoria em aberto**, no Resumo, conta os pontos de todos os seus feedbacks que ainda não foram concluídos.

> Por enquanto, você só **vê** o status. Mudar o status de um ponto vai ser feito em outra etapa do FeedBerry.

## Feedback anônimo

Se um feedback chegar como **anônimo**, o FeedBerry **não mostra quem enviou**: nem o nome nem a foto/inicial da pessoa, nem no card nem ao abrir o feedback. No lugar aparece **"Anônimo"** (no card) e **"Feedback anônimo"** (ao abrir), com um círculo cinza com "?".

![Feedback anônimo aberto: sem nome nem avatar de quem enviou](imagens/ver-feedbacks-recebidos/3-feedback-anonimo.png)

## Outras situações

| Situação | O que aparece | O que fazer |
| --- | --- | --- |
| Você ainda não recebeu nenhum feedback | "Você ainda não recebeu feedbacks. Quando o seu líder enviar, eles aparecem aqui." | Nada: assim que o líder enviar, o feedback aparece na home. |
| A home ainda está buscando os feedbacks | "Carregando feedbacks recebidos..." e "…" no lugar dos números do Resumo | Espere um instante. |
| Os feedbacks não carregaram (sem internet ou servidor fora do ar) | "Não foi possível carregar os feedbacks recebidos" e o motivo; "—" no lugar dos números do Resumo | Confira a conexão e recarregue a página. O resto da home (metas, lembretes, menu, tema e Sair) continua funcionando. |
| Sessão expirada | Tela de login com "Sua sessão expirou. Entre novamente." | Entre de novo pelo **Acesso do receptor**. |

![Home sem nenhum feedback recebido](imagens/ver-feedbacks-recebidos/4-sem-feedbacks.png)

![Bloco Recebidos recentemente quando os feedbacks não carregam](imagens/ver-feedbacks-recebidos/5-erro-ao-carregar.png)

## Acessibilidade, tema e celular

- Dá para fazer tudo só com o teclado: **Tab** chega ao botão **Ver feedback** de cada card e **Enter** abre o feedback. Com a janela aberta, o **Tab** fica dentro dela; **Esc** fecha e o cursor volta para o mesmo card.
- O leitor de tela anuncia o botão com o nome de quem enviou e a data (ex.: "Ver feedback de Fernando, ontem"), e anuncia a janela pelo título ("Feedback de Fernando" ou "Feedback anônimo").
- Funciona nos temas claro e escuro (botão **🌙 Tema noturno** / **☀️ Tema claro** no alto) e no celular, onde a janela ocupa quase a tela toda e rola por dentro.

![Detalhe do feedback no tema escuro](imagens/ver-feedbacks-recebidos/6-tema-escuro.png)

![Detalhe do feedback no celular](imagens/ver-feedbacks-recebidos/7-celular.png)

## O que ainda não existe

- Ver todos os feedbacks recebidos e o histórico completo (os links **Ver todos** e **Histórico** ainda mostram "Tela em construção").
- Mudar o status de um ponto de melhoria, responder ou agradecer um feedback.
- Marcar um feedback como lido e aviso de feedback novo.
- Metas e lembretes com dados reais (a home ainda mostra exemplos nesses blocos).
