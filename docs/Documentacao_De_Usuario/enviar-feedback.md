# Como enviar um feedback

Guia para o **líder** (perfil publicador) enviar um feedback a alguém da equipe e registrar os pontos de melhoria combinados. Issue #52 · requisitos RF03 e RF04.

> Os prints foram feitos com dados de exemplo. Os nomes e textos na sua tela serão os da sua equipe.

## Onde fica

Entre no FeedBerry pelo **Acesso do publicador**. Na sua home, você chega à tela de envio por qualquer um destes caminhos:

- o botão **Enviar feedback**, na saudação ("Olá, {seu nome}!");
- o item **Enviar** ✍️ do menu (na lateral; no celular, na barra de baixo);
- o botão **Enviar o primeiro**, quando você ainda não enviou nenhum feedback.

Se a sua sessão tiver expirado, o FeedBerry leva você para o login. Depois de entrar, é só abrir a tela de novo.

![Tela de envio de feedback](imagens/enviar-feedback/1-formulario.png)

## Passo a passo

1. Em **Colaborador**, escolha quem vai receber o feedback. A lista mostra só as pessoas da sua equipe.
2. Em **Mensagem**, escreva o feedback: o que a pessoa fez bem e o que pode melhorar. O contador no canto (ex.: `142/2000`) mostra quantos caracteres você já usou.
3. Em **Pontos de melhoria**, escreva o primeiro ponto em **Ponto 1**.
   - Para registrar mais um, clique em **+ Adicionar ponto** (até 10 pontos).
   - Para tirar um ponto, clique em **Remover** ao lado dele. Quando sobra só um ponto, o botão Remover some, porque todo feedback precisa de pelo menos um.
4. Clique em **Enviar**. Enquanto o FeedBerry envia, o botão mostra **Enviando...** e fica desativado, para o feedback não ser enviado duas vezes.
5. Pronto: você volta para a home com o aviso **"Feedback enviado para {nome}."**, e o feedback aparece em **Enviados recentemente**.

Mudou de ideia? Clique em **Cancelar** para voltar para a home sem enviar nada. O que foi digitado não fica salvo.

![Formulário preenchido](imagens/enviar-feedback/2-formulario-preenchido.png)

![De volta à home, com o aviso de envio e o feedback em Enviados recentemente](imagens/enviar-feedback/5-feedback-enviado.png)

## O que é um ponto de melhoria

Um **ponto de melhoria** é algo concreto que a pessoa vai trabalhar a partir do feedback. Cada ponto vira um item que você e a pessoa podem acompanhar depois (ele começa **em aberto**).

Dicas para escrever um bom ponto:

- comece com um verbo e diga o que fazer: "Descrever os pull requests", "Avisar mudanças de prazo com antecedência";
- um assunto por ponto: se forem duas coisas, use dois pontos;
- seja curto: cada ponto tem até **300 caracteres**.

Na home, o card do feedback mostra quantos pontos ele tem (ex.: "2 pontos de melhoria"), e o resumo mostra quantos **pontos de melhoria em aberto** existem nos feedbacks que você enviou.

## Limites

| Campo | Regra |
| --- | --- |
| Colaborador | Obrigatório. Só aparecem pessoas da sua equipe. |
| Mensagem | Obrigatória, de 1 a 2000 caracteres. |
| Pontos de melhoria | De 1 a 10 pontos, cada um com 1 a 300 caracteres. |

Espaços no começo e no fim dos textos são ignorados: uma mensagem só com espaços conta como vazia.

## Mensagens de erro e o que fazer

### Erros no formulário

Aparecem em vermelho, logo abaixo do campo, e o cursor vai sozinho para o primeiro campo com problema. Quando você corrige o campo, a mensagem dele some.

![Mensagens de erro junto dos campos](imagens/enviar-feedback/3-erros-de-validacao.png)

| Mensagem | O que fazer |
| --- | --- |
| Escolha o colaborador que vai receber o feedback. | Selecione uma pessoa na lista **Colaborador**. |
| Escreva a mensagem do feedback. | Preencha o campo **Mensagem**. |
| A mensagem pode ter no máximo 2000 caracteres. | Encurte a mensagem até o contador mostrar 2000 ou menos. |
| Descreva o ponto de melhoria ou remova-o. | Escreva o ponto que ficou em branco ou clique em **Remover** ao lado dele. |
| Cada ponto pode ter no máximo 300 caracteres. | Encurte o ponto ou divida-o em dois. |

### Erros do servidor

Aparecem em vermelho, acima do botão **Enviar**. **Nada do que você digitou se perde**: corrija e clique em **Enviar** de novo.

![Mensagem do servidor acima do botão Enviar](imagens/enviar-feedback/4-erro-do-servidor.png)

| Situação | Mensagem (exemplo) | O que fazer |
| --- | --- | --- |
| O servidor recusou os dados (ex.: o colaborador não está mais na sua equipe) | A mensagem explica o motivo, por exemplo "Escolha um colaborador da sua equipe." | Siga o que a mensagem diz. Se a pessoa saiu da equipe, recarregue a página para atualizar a lista. |
| Você não tem permissão para enviar | Este perfil não pode enviar feedbacks. | Confirme que entrou pelo **Acesso do publicador** com a sua conta de líder. |
| Sem internet ou servidor fora do ar | Não foi possível conectar ao FeedBerry. Verifique sua conexão. | Confira a conexão e clique em **Enviar** de novo. |
| Falha inesperada | Não foi possível concluir agora. Tente novamente em instantes. | Espere um pouco e tente de novo. Se continuar, avise quem cuida do FeedBerry. |
| Sessão expirada | Sua sessão expirou. Entre novamente. (na tela de login) | Entre de novo. O feedback que estava sendo escrito **não** fica salvo: será preciso escrevê-lo outra vez. |

### Outras situações

| Situação | O que aparece | O que fazer |
| --- | --- | --- |
| Você ainda não tem ninguém na equipe | "Você ainda não tem colaboradores na sua equipe", no lugar do formulário | Peça para incluírem pessoas na sua equipe. Use **Voltar para o painel** para sair. |
| A lista de colaboradores não carregou | "Não foi possível carregar os colaboradores" e o motivo | Recarregue a página. Se continuar, verifique a conexão. |

![Tela sem colaboradores na equipe](imagens/enviar-feedback/6-sem-colaboradores.png)

## Acessibilidade, tema e celular

- Dá para preencher tudo só com o teclado: **Tab** passa pelos campos e botões, e **Enter** em um campo de ponto de melhoria envia o formulário.
- Os leitores de tela anunciam o nome de cada campo, as regras dos pontos de melhoria e as mensagens de erro.
- A tela funciona nos temas claro e escuro (botão **🌙 Tema noturno** / **☀️ Tema claro** no alto) e no celular.

![Tela de envio no tema escuro](imagens/enviar-feedback/7-tema-escuro.png)

![Tela de envio no celular](imagens/enviar-feedback/8-celular.png)

## O que ainda não existe

- Salvar rascunho, ou um aviso ao sair com o formulário preenchido.
- Ver todos os feedbacks enviados (o link **Ver todos** ainda mostra "Tela em construção").
- Mudar o status de um ponto de melhoria.
- Feedback do colaborador para o líder e feedback anônimo.
