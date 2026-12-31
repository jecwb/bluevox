# Histórico de versões - Repertório BlueVox

A versão que está no ar aparece no rodapé da página. O commit de cada versão está indicado abaixo, para criar a tag com o mesmo número no GitHub.

## v2.16.0 - 31/12/2026

### Novo
- **Instalador para Raspberry Pi** (controle-remoto/instalar-raspberry.sh): com um comando, deixa o Raspberry igual ao PC da TV, com a página em tela cheia e o controle do celular que o app acha sozinho.
  - Instala o xdotool, o Chromium e o resto, baixa o controle.py e o iniciar.sh, põe o atalho na área de trabalho e, se você quiser, abre tudo sozinho ao ligar.
  - Troca a área de trabalho de Wayland para X11 se precisar (o controle aperta teclas com o xdotool, que só funciona na X11), deixa a tela sem apagar e gira o monitor se ele ficar em pé.
  - Se o Raspberry já abria o BlueVox pelo passo 6 antigo, guarda aquele arquivo e usa o novo, para não abrir duas vezes.
- RASPBERRY.md: seção "Estúdio completo" com o passo a passo.
- iniciar.sh: quando abre sozinho ao ligar (sem terminal), não minimiza outra janela.

## v2.15.0 - 31/12/2026 (commit ed8dd14)

### Novo
- **App Android "Controle BlueVox"** (app/controle-bluevox.apk): procura o PC da TV na Wi-Fi, mostra numa lista (nome do PC e endereço, o último usado primeiro) e, com um toque, abre o controle em tela cheia com a tela sempre acesa. O botão voltar leva para a lista. Também dá para digitar o endereço.
  - Acha o PC de dois jeitos ao mesmo tempo: pergunta por broadcast na porta UDP 50808 e procura quem responde /ping na porta 8080 na rede local.
  - Funciona do Android 4.1 em diante. Código em app-android/, montado com build.sh, sem Android Studio.
- **controle.py**: responde ao app (porta UDP 50808, só à pergunta "BLUEVOX?") e ganhou o endereço /ping, que diz o nome do PC e a versão.
- CONTROLE-REMOTO.md: como instalar e usar o app, e a porta 50808 no firewall.

## v2.14.2 - 30/12/2026 (commit 787e38d)

### Repertório
- **DEPOIS DA TORMETA**: cifra em Gm na letra que estava no repertório, com o acorde antes da palavra, refrão marcado, intro, solo e final como linhas de acordes, e "Tom: Gm" nas notas. A letra ficou como estava; só entrou a última linha "Vamos navegar!" depois do REFRÃO, que estava na cifra.
- Olho Animal: a letra foi colada pela banda direto no GitHub.

## v2.14.1 - 30/12/2026 (commit b56a251)

### Repertório
- **Nova música: OLHO ANIMAL** (Tom G), com os acordes de cada parte (verso, refrão marcado, base do solo e final) e a estrutura nas notas. A letra não está no arquivo, porque a música é publicada pela Patrulha do Espaço e este repositório é público: ela entra pelo Editar, no aparelho. Ainda sem BPM.

## v2.14.0 - 28/12/2026 (commit cf22aaa)

### Novo
- **Pedal USB de 3 (como o Fs23-p) no PC da TV**, junto com o controle do celular. Programado para as teclas Q, W e E, da esquerda para a direita:
  - **Esquerdo (Q):** na lista sobe a escolha, na música rola a letra para cima.
  - **Meio (W):** na lista abre a música marcada, na música volta para a lista.
  - **Direito (E):** na lista desce a escolha, na música rola a letra para baixo, sem trocar de música no fim.
  - Com a auto rolagem ligada, os pedais pulam a letra e ela continua dali.
- Em Cores e ajustes, a lista do Ensinar ganhou **↩️ Entrar e sair**, para pedal que manda outras teclas.
- CONTROLE-REMOTO.md, passo 5: como programar o pedal (footswitch no Linux, se o modelo for compatível, ou o programa do Windows) ou ensinar a página.

## v2.13.2 - 27/12/2026 (commit 3ca4cb4)

### Novo
- **Velocidade da auto rolagem no controle do celular**: dois botões pequenos no topo, com um velocímetro (agulha para a esquerda = mais devagar, para a direita = mais rápido). Cada toque muda 10%, de 50% a 300%, guardado no aparelho, e a TV mostra a velocidade.
  - Com a rolagem ligada, muda na hora. Desligada (ou na lista), só ajusta e mostra, para a próxima vez.
- Na página, R (rápido) e L (lento) fazem o mesmo. CIMA e BAIXO com a rolagem ligada continuam mudando a velocidade, como antes.

## v2.13.1 - 27/12/2026 (commit 7b25dac)

### Corrigido
- **Barra roxa com a auto rolagem ligada**: arrastar para voltar ou avançar agora leva a letra para o ponto escolhido e a rolagem continua dali, na mesma velocidade. Antes, a auto rolagem escrevia a posição dela a cada instante e cortava o pulo suave, então a letra quase não saía do lugar.
- Vale também para os botões de rolar do pedal e da placa USB quando a auto rolagem está ligada. Sem a auto rolagem, o pulo continua suave como antes.

## v2.13.0 - 27/12/2026 (commit 72ec4bf)

### Novo
- **Micro botões no controle do celular**, à esquerda do direcional, só com símbolos:
  - **Metrônomo**: liga e desliga no BPM da música aberta.
  - **VS**: toca o VS da música (com a contagem de 5 de sempre) e para.
  - **Baquetas**: contagem de entrada de 4 batidas no BPM da música, com som de baqueta. Tocar de novo cancela.
- Na página, as teclas M (metrônomo), V (VS) e B (baquetas) fazem isso com a música aberta. Na lista, só avisam para abrir uma música.
- Pelo controle, música sem BPM mostra um aviso na tela, sem a janela de alerta que travava a TV em tela cheia.
- Sair da música (H) desliga o metrônomo e corta a contagem das baquetas.

### Ficou de fora
- Tocar a música completa: o repertório só tem o VS de cada música (pasta vs). Para ter esse botão, seria preciso guardar a gravação de cada música no repositório.

## v2.12.0 - 27/12/2026 (commit d485af6)

### Novo
- **Barra para pular na letra, no controle do celular**: uma barra roxa à direita do direcional. Arrastando o dedo, a letra na TV vai para aquele ponto, do início (em cima) ao fim (embaixo), com o aviso "47% da letra". Serve para quando o vocalista se perde.
  - O celular manda só um número de 0 a 100. O controle.py confere o número e aperta P e 3 dígitos (P047 = 47%), sem outros comandos.
  - Enquanto arrasta, manda no máximo 4 vezes por segundo, e ao soltar manda o ponto final.
  - Com a auto rolagem ligada, ela continua do ponto novo.
  - A barra mostra o último ponto escolhido (o PC não conta para o celular onde a letra está) e volta para o início no SAIR.
- Na página, P seguido de 3 dígitos pula para aquela porcentagem da letra. Sem o P, os números não fazem nada.

### Por que por teclas
- Para a barra mostrar onde a letra está, a página teria que conversar direto com o programa do PC, e o Chrome pede permissão para sites falarem com programas do próprio computador. Na TV em tela cheia isso travaria, então a barra usa teclas, como os outros botões.

## v2.11.5 - 27/12/2026 (commit 30cb5dc)

### Mudou
- **iniciar.sh abre a página no monitor da TV**: por padrão no HDMI-1. Lê os monitores do `xrandr --listmonitors`, mostra a lista numerada no terminal e abre a janela na posição e no tamanho daquele monitor antes da tela cheia.
  - Para trocar, mude `MONITOR="HDMI-1"` no começo do script ou passe o nome ou o número no atalho (`iniciar.sh 1`, `iniciar.sh VGA-1`).
  - Se o monitor não existir, abre no principal e avisa no terminal.
  - No Firefox, que abre no principal, o script muda a janela de tela com o wmctrl (se não tiver, avisa como instalar).

## v2.11.4 - 27/12/2026 (commit 455aae1)

### Corrigido
- **A− e A+ do controle do celular agora usam as teclas D e A**, que chegam na página do mesmo jeito que o H do SAIR. A página também aceita + e − do teclado comum e do numérico (pelo código da tecla) e o =.
- No terminal do controle, cada toque mostra a tecla enviada (por exemplo `MAIOR  ->  tecla a`).

### Novo
- **controle-remoto/iniciar.sh**: abre a página das letras em tela cheia na TV e liga o controle. Se já estiverem abertos, fecha os dois e abre de novo.
  - Usa Chrome, Chromium ou Brave se tiver, senão Firefox, sempre num perfil só da TV, para não fechar outras janelas do navegador.
  - Deixa a janela da página na frente (para as teclas chegarem nela) e minimiza o terminal.
- CONTROLE-REMOTO.md explica como trocar o atalho da área de trabalho para o iniciar.sh.

## v2.11.3 - 27/12/2026 (commit 8fa4391)

### Novo
- **Letra maior e menor nos lados do controle do celular**: no direcional, A− à esquerda e A+ à direita (desenhados em SVG, como os outros).
- **Teclas + e − na página** (também as do teclado numérico): mudam a letra um passo por toque, de 60% a 210% (60, 70, 80, 90, 100, 115, 135, 155, 180 e 210%), param nos limites sem dar a volta e ficam guardadas no aparelho. Funcionam na lista e na música, com aviso no alto da tela.
- Na placa USB, "Letra maior" e "Letra menor" aparecem em Outras funções para quem quiser ensinar.

### Mudou
- controle.py aceita duas teclas a mais (+ e − do teclado numérico), sempre de uma lista fechada.
- T e o botão 5 continuam trocando entre pequena, média e grande, e quem já tinha um tamanho guardado continua com ele.

## v2.11.2 - 27/12/2026 (commit 0a0365c)

### Novo
- **OK como pausa da rolagem**: dentro da música, com a auto rolagem ligada, Enter (o OK do controle do celular) pausa a letra. Enter de novo continua do mesmo ponto, na mesma velocidade e sem esperar. O aviso no alto da tela mostra "Pausado" e "Continuando".
  - Pausada, CIMA e BAIXO ainda ajustam a velocidade. AUTO ROLAGEM desliga, e SAIR volta para a lista.
  - Na lista, Enter continua abrindo a música. Sem a rolagem ligada, Enter na música não faz nada.
- Só a página mudou: o programa do controle (controle.py), a placa USB, o pedal e o KDE Connect ficam como estavam.

## v2.11.1 - 27/12/2026 (commit 2b3da87)

### Mudou
- **Controle remoto do celular com cara de controle de TV**: direcional redondo com a seta para cima, o **OK** no meio e a seta para baixo, e embaixo os botões redondos **SAIR** (vermelho, porta com seta) e **AUTO ROLAGEM** (laranja, linhas com seta para baixo).
  - Os ícones são desenhados na própria página (SVG), sem depender dos símbolos do celular.
  - O controle se ajusta ao tamanho da tela, em pé ou deitado. O toque afunda o botão, vibra e pisca branco quando o PC respondeu ou vermelho quando não.
  - A bolinha no alto fica verde com o PC respondendo e vermelha sem resposta.
- As 5 teclas continuam as mesmas (↑, ↓, Enter, H e Espaço).

## v2.11.0 - 27/12/2026 (commit d8afb0c)

### Novo
- **Controle remoto pelo navegador do celular** (`controle-remoto/controle.py`): um programa em Python, só com o que já vem no sistema, roda no PC da TV e mostra no celular 5 botões grandes em cruz: CIMA, BAIXO, ENTER, SAIR e AUTO ROLAGEM.
  - Cada toque aperta a tecla certa na página com o xdotool (↑, ↓, Enter, H e Espaço). Só essas 5 teclas são aceitas.
  - Página feita para celular antigo: botões grandes e coloridos, fundo preto, sem zoom ao tocar, vibra no toque e avisa quando o PC não responde. Dá para salvar na tela inicial.
  - O terminal mostra o endereço para digitar no celular.
- **CONTROLE-REMOTO.md**: passo a passo para baixar, ligar, liberar a porta no firewall, ligar sozinho com o PC e salvar o atalho no celular.

## v2.10.2 - 27/12/2026 (commit 766ee4e)

### Mudou
- **Rolagem no ritmo (♪) mais rápida**: agora a letra inteira passa no tempo estimado da música, em vez de só chegar à última tela. Assim a linha cantada fica no alto da tela e não vai descendo. Na prática, fica de 1,5 a 2 vezes mais rápida que antes, conforme o tamanho da letra.
- **Ligada pelo controle (Espaço no celular, teclado, pedal ou placa), a rolagem começa em 2 segundos.** Pelo botão da tela continua esperando 10.

### Novo
- **Ajuste de velocidade sem tocar na tela**: com a rolagem ligada, ↑ acelera e ↓ freia, de 10 em 10% (de 50% a 300%). O aviso no alto da tela mostra a velocidade, e o aparelho guarda o ajuste para as próximas músicas. Em música sem BPM, ↑ e ↓ mudam o nível de 1 a 7.
- Com a rolagem desligada, ↑ e ↓ voltam a rolar a letra. Page Up e Page Down (pedal Bluetooth) e os botões da placa USB continuam rolando como antes. A rolagem acompanhando o VS não mudou.

## v2.10.1 - 27/12/2026 (commit 2360f38)

### Corrigido
- **Sem setlist, a navegação pelo teclado, pelo celular (KDE Connect) e pela placa USB agora funciona na lista geral do repertório**, a da tela inicial:
  - ↓ e ↑ (ou Page Down e Page Up) marcam a música e a lista rola até ela. Enter (ou →) abre.
  - Na música, ↓ e ↑ rolam a letra, → e ← vão para a próxima e a anterior da lista na tela (sem o alerta "Nenhuma música no setlist"), e H volta para a lista com a música marcada.
  - Com a caixa de busca selecionada, ↓, ↑ e Enter saem dela e navegam. Letras digitadas na busca continuam só buscando.
- Com setlist, tudo continua como na v2.10.0.

### Mudou
- A marcação da música escolhida ficou bem mais forte (borda grossa, fundo e nome na cor de destaque), para ver de longe numa TV.

## v2.10.0 - 27/12/2026 (commit 32a81c7)

### Novo
- **Navegação completa pelo teclado**, para controlar a página pelo celular (KDE Connect) ou por qualquer teclado:
  - Na lista: ↓ ou Page Down desce a escolha, ↑ ou Page Up sobe, Enter ou → abre a música escolhida.
  - Na música: **H** volta para a lista (com a música atual marcada) e **T** troca o tamanho da letra (pequena, média, grande).
  - O nome do que cada tecla fez aparece no alto da tela, como nos botões da placa USB.

### Mudou
- As teclas que já existiam na música continuam iguais: ↓ e ↑ (ou Page Down e Page Up) rolam a letra, → e ← trocam de música, Espaço liga o scroll e Esc fecha.
- Com um botão da tela selecionado, o Enter continua apertando o botão. Digitando num campo, as teclas não mexem na lista. Sem setlist, as setas rolam a página como antes.

## v2.9.0 - 26/12/2026 (commit 9beb25f)

### Novo
- **Monitor grande em pé** (como o do Raspberry, 1080 x 1920): a página percebe sozinha.
  - A letra ocupa a largura toda e começa em 36 px (no celular continua 14 px).
  - O botão 5 troca entre pequena, média e grande (29, 36 e 49 px). No modo palco, a letra média fica em 40 px.
  - O aviso dos botões aparece grande no alto da tela, e a lista do setlist fica maior, com a escolhida bem marcada.
  - Se a tela girar com a música aberta, a letra volta ao tamanho certo da nova posição.
- **RASPBERRY.md**: passo 5 novo, para girar a tela pelo menu (Screen Configuration ou Control Centre > Screens) ou pelo arquivo que abre a página (`GIRO=90`), que gira toda vez ao ligar, no Wayland ou no X11.

### Mudou
- Celular, tablet pequeno e monitor deitado ficam como estavam.

## v2.8.0 - 26/12/2026 (commit 5f37554)

### Novo
- **Interface de 6 botões (pedal USB)**, com este padrão:
  1. Rola a letra para baixo.
  2. Rola a letra para cima.
  3. Próxima música do setlist.
  4. Música anterior.
  5. Tamanho da letra: pequena, média e grande, guardado no aparelho.
  6. Volta para a lista do setlist.
- Na lista, o 1 e o 2 escolhem a música (fica marcada) e o 3 abre.
- O nome do que cada toque fez aparece no alto da tela por cerca de 1 segundo.
- Em **Cores e ajustes > Pedal USB**, os 6 aparecem primeiro e as funções antigas ficam em "Outras funções". O **Ensinar** continua trocando qualquer botão.

### Mudou
- Quem estava com o padrão antigo (botão 1 avança, botão 2 volta) passa sozinho para o padrão novo. Quem tinha ensinado botões fica como estava.
- Com 2 pedais e sem botão de "próxima", qualquer toque na lista ainda abre a música, como antes.
- RASPBERRY.md e a ajuda explicam os 6 botões.

## v2.7.0 - 18/12/2026 (commit 782f6eb)

### Novo
- **📤 Enviar repertório para a banda**: grava as músicas do aparelho direto no `repertorio.xml` do GitHub, e a banda recebe no aviso de update.
  - Usa a chave do GitHub da banda, colada uma vez em **Cores e ajustes** e guardada só no aparelho. Sem a chave, o botão explica como colocar.
  - Junta com o que já está na banda: mudanças de pessoas diferentes em músicas diferentes ficam todas. Se a mesma música mudou nos dois lados, pergunta qual vale.
  - Pergunta antes de mandar o setlist do aparelho como setlist da banda.
  - Mostra o resumo (novas, alteradas, apagadas) e só grava depois de confirmar. O nome de quem enviou vai para o histórico do GitHub.
  - Também traz para o aparelho o que os outros enviaram.
  - Logo depois de enviar, não mostra aviso de update falso enquanto o GitHub publica.
- **ENVIAR-REPERTORIO.md**: passo a passo para criar a chave e usar o botão.

### Corrigido
- Exportar e enviar escapam corretamente letras com `]]>`.

## v2.6.0 - 17/12/2026 (commit 099e89b)

### Novo
- **Pedal USB**: a página entende controle de videogame e placa USB de botões de fliperama (por exemplo, ligada num Raspberry com pedais de pé).
  - Padrão: botão 1 avança e botão 2 volta, igual ao pedal Bluetooth (rola a letra e, no fim, mais um toque troca de música).
  - Com a lista na tela, o pedal abre a música do setlist, para usar sem tela de toque.
  - Em **Cores e ajustes > Pedal USB**: mostra o controle encontrado e o último botão apertado, e o botão **Ensinar** escolhe qual pedal faz cada coisa (avançar, voltar, próxima direto, anterior direto, scroll). Também aprende teclas, para placas que funcionam como teclado.
  - Ignora a tremida do contato do pedal e não repete quando o pedal fica apertado.
- **RASPBERRY.md**: passo a passo para deixar um Raspberry Pi 3 abrindo a página em tela cheia num monitor.

## v2.5.0 - 16/12/2026 (commit 0d1a94a)

### Novo
- **Editor fácil de letra** ao adicionar ou editar música: não precisa mais digitar `[R]` nem `[|G|]`.
  - Toque numa palavra para colocar o acorde antes dela. Escolha a nota, sustenido ou bemol e o tipo (m, 7, m7, maj7, 5, sus4, sus2, dim, add9), ou digite só o acorde.
  - Os acordes que a música já usa aparecem primeiro, é só tocar.
  - Toque num acorde laranja para trocar ou remover.
  - Botão **R** liga e desliga o refrão da linha, com a cor amarela na hora. No menu ⋯ dá para marcar a estrofe toda.
  - Menu ⋯ da linha: editar o texto (os acordes ficam nas mesmas palavras), acorde no fim da linha, linha nova, espaço entre estrofes, apagar.
  - **↶ Desfazer** volta o último passo.
  - A aba **⌨️ Texto** continua mostrando a letra com as tags, como antes. O app lembra qual aba você usou por último.
- A letra continua salva no mesmo formato do `repertorio.xml`; linhas que você não mexeu ficam exatamente iguais.

## v2.4.0 - 16/12/2026 (commit 353b1c3)
- Pedal Bluetooth: Page Down/↓ rola a letra e, no fim, mais um toque vai para a próxima música. Page Up/↑ faz o mesmo para trás. → e ← continuam trocando de música direto.
- Modo palco (🎤 Palco): letra grande, cifras em destaque e a próxima música no canto, com o recado dela.
- Metrônomo visual: a borda da tela pisca no tempo, mais forte no tempo 1. Em "Cores e ajustes" dá para deixar só o pisca, sem som.
- Rolagem no ritmo (♪): com o VS tocando, a letra chega ao fim junto com a faixa; sem VS, usa uma estimativa pelo BPM.
- Recado entre músicas (💬 no setlist): aparece no setlist, no topo da letra e no modo palco, e vai junto no setlist da banda.
- Corrigido: desligar o scroll nos primeiros 10 segundos não impede mais que ele volte a rolar sozinho.

## v2.3.0 - 16/12/2026 (commit de81d17)
- Metrônomo com som novo: clique curto tipo bloco de madeira, mais agudo no tempo 1 e com som próprio na pré-contagem.
- Afinadores com notas de referência afinadas em A=440 e timbre de corda, que dá para ouvir no alto-falante do celular. Tocar a mesma corda de novo desliga a nota.

## v2.2.0 - 16/12/2026 (commit 44ea275)
- Setlist: corrigido o erro que trocava as músicas depois de adicionar, renomear, importar ou excluir música. Botões ▲▼ para mudar a ordem.
- "Preparar para o show": baixa todos os VS de uma vez para tocar sem internet.
- Setlist da banda: vai junto no "Exportar Backup" / repertorio.xml e é carregado no Update ou em "Carregar Setlist da Banda".
- Metrônomo firme, sem oscilar quando o celular está ocupado.
- Senha simples opcional (senha.js e gerar-senha.html) e aviso para buscadores não mostrarem a página.
- Removidas cópias antigas da página e um arquivo de teste.

## v2.1.0 - 01/12/2026 (commit bd758d7)
- Versão anterior às melhorias. Guardada também na branch backup-2026-12-16.
