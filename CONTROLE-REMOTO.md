# Controle remoto pelo celular

O celular vira um controle de TV: um direcional redondo com a seta para cima, o **OK** no meio, a seta para baixo e, nos lados, **A−** (letra menor) e **A+** (letra maior), e embaixo dois botões redondos, **SAIR** (vermelho) e **AUTO ROLAGEM** (laranja). Não precisa instalar nada no celular, só abrir uma página no navegador.

Um programinha em Python fica rodando no PC que mostra a página do BlueVox. Cada toque no celular chega pela Wi-Fi e o programa aperta a tecla certa na página, com o xdotool, igual ao KDE Connect.

Funciona em Linux com X11, como o Linux Mint MATE. O celular e o PC precisam estar na mesma rede Wi-Fi.

## O que cada botão faz

- **Seta para cima e seta para baixo:** na lista, escolhem a música. Na música, rolam a letra. Com a auto rolagem ligada, a seta para cima acelera e a de baixo freia.
- **A− e A+ (nos lados do OK):** letra menor e maior, um passo por toque, de 60% a 210%. O aparelho da TV guarda o tamanho.
- **Barra roxa à direita:** arraste o dedo para pular para qualquer ponto da letra, do INÍCIO (em cima) ao FIM (embaixo). Serve para quando o vocalista se perde. O número no pino mostra a porcentagem. Funciona também com a auto rolagem ligada: a letra pula e a rolagem continua dali. Ela mostra o último ponto escolhido, não acompanha a letra sozinha, e volta para o início quando você toca em SAIR.
- **Dois botões pequenos no topo (velocímetro, laranja):** o da esquerda deixa a auto rolagem mais devagar e o da direita mais rápida, de 10 em 10% (50% a 300%). Com a rolagem desligada, só ajusta e mostra a velocidade na TV.
- **Micro botões à esquerda (só símbolos), com a música aberta. O som sai do PC da TV:**
  - **Metrônomo (azul):** liga e desliga no BPM da música.
  - **Fone (verde):** toca o VS, com a contagem de 5 de sempre; de novo para. Se a música não tiver VS, a TV avisa "VS não disponível".
  - **Baquetas (rosa):** 4 batidas de baqueta no BPM da música, para a banda entrar junto. Tocar de novo durante a contagem cancela.
  - Se a música não tiver BPM, a TV avisa e nada toca.
- **OK:** abre a música marcada. Na música, com a auto rolagem ligada, pausa a letra, e OK de novo continua.
- **SAIR (porta com seta, vermelho):** volta para a lista.
- **AUTO ROLAGEM (linhas com seta para baixo, laranja):** liga e desliga a rolagem no ritmo da música.

A bolinha ao lado de BLUEVOX, no alto, fica verde quando o PC respondeu e vermelha quando não respondeu.

Num **Raspberry Pi**, há um instalador que faz tudo isso sozinho: veja "Estúdio completo" no RASPBERRY.md.

## 1. Baixar e ligar (no PC)

Abra o Terminal e cole:

```
sudo apt install -y xdotool python3
mkdir -p ~/bluevox-controle
wget -O ~/bluevox-controle/controle.py https://raw.githubusercontent.com/jecwb/bluevox/main/controle-remoto/controle.py
python3 ~/bluevox-controle/controle.py
```

O terminal mostra o endereço para o celular, por exemplo `http://192.168.0.10:8080`. Deixe essa janela aberta e a página do BlueVox na frente na tela. Para desligar o controle: **Ctrl+C**.

Para atualizar o programa depois: feche o programa (Ctrl+C), rode de novo a linha do `wget`, ligue o programa outra vez e recarregue a página no celular.

## 1b. Atalho que abre tudo (TV em tela cheia e controle)

O `iniciar.sh` abre a página das letras em tela cheia e liga o controle. Se já estiverem abertos, fecha os dois e abre de novo. Ele usa o Chrome ou o Chromium se tiver, senão o Firefox, sempre numa janela só da TV (as outras janelas do navegador continuam como estão).

```
wget -O ~/bluevox-controle/iniciar.sh https://raw.githubusercontent.com/jecwb/bluevox/main/controle-remoto/iniciar.sh
chmod +x ~/bluevox-controle/iniciar.sh
DESK=$(xdg-user-dir DESKTOP)
cat > "$DESK/controle-bluevox.desktop" <<FIM
[Desktop Entry]
Type=Application
Name=BlueVox na TV
Comment=Abre as letras em tela cheia e liga o controle do celular
Exec=sh $HOME/bluevox-controle/iniciar.sh
Icon=input-gaming
Terminal=true
FIM
chmod +x "$DESK/controle-bluevox.desktop"
gio set "$DESK/controle-bluevox.desktop" metadata::trusted true
```

- **Na primeira vez**, como a janela da TV é nova, a página pede a senha da banda e você toca em **Update do Repertório**. Use teclado e mouse só nessa vez.
- **Sair da tela cheia:** Alt+F4 fecha a página. Fechar a janela do terminal (que fica minimizada) desliga o controle.
- **Em qual monitor:** a página abre no **HDMI-1**. O terminal mostra a lista de monitores numerada (por exemplo `1: VGA-1` e `2: HDMI-1`). Para trocar, mude a linha `MONITOR="HDMI-1"` no começo do `~/bluevox-controle/iniciar.sh` para o nome ou o número da lista, ou ponha no atalho: `Exec=sh .../iniciar.sh 1`. Se o monitor não existir, abre no principal e avisa.
- **Com Firefox**, para mudar de monitor é preciso o wmctrl: `sudo apt install wmctrl`.

## 2. No celular: app Controle BlueVox

O app procura o PC da TV na Wi-Fi sozinho. Ele mostra o PC numa lista, você toca nele e o controle abre em tela cheia.

**Instalar (uma vez):**
1. No celular, abra no Chrome: https://jecwb.github.io/bluevox/app/controle-bluevox.apk
2. Toque em **Baixar** e depois em **Abrir**.
3. O Android avisa que o app não veio da loja. Toque em **Configurações**, ligue **Permitir desta fonte** e volte para **Instalar**. Se aparecer um aviso do Play Protect, toque em **Instalar assim mesmo** (o app só fala com o PC da TV na sua Wi-Fi).

**Usar:**
1. Ligue o controle no PC da TV pelo atalho.
2. Abra o app **Controle BlueVox** no celular, na mesma Wi-Fi.
3. Toque no nome do PC que aparecer. O último usado aparece primeiro.
4. O botão **voltar** do celular leva de volta para a lista de PCs.

Se o app não achar o PC, toque em **Procurar de novo**. Se ainda assim não achar, use **Digitar o endereço** com o número que o terminal mostra, como `192.168.0.10`.

**Sem o app (pelo navegador):** abra no Chrome o endereço que apareceu no terminal, como `http://192.168.0.10:8080`. Nos 3 pontinhos, **Adicionar à tela inicial** deixa o controle com cara de app. Se a bolinha no alto ficar vermelha, confira se o programa está ligado no PC e se os dois estão na mesma Wi-Fi.

O endereço pode mudar se o roteador der outro número para o PC. O app acha o PC de novo sozinho; no navegador, reserve o IP do PC no roteador (procure por "DHCP" ou "IP fixo").

## 3. Se o celular não abrir a página

O Linux Mint vem com o firewall desligado. Se você ligou o firewall (ufw), libere a porta:

```
sudo ufw allow 8080/tcp
sudo ufw allow 50808/udp
```

A porta 50808 é a que o app usa para achar o PC. Sem ela o app ainda acha, só demora um pouco mais.

## 4. Ligar sozinho quando o PC liga

Cole no Terminal:

```
mkdir -p ~/.config/autostart
cat > ~/.config/autostart/bluevox-controle.desktop <<FIM
[Desktop Entry]
Type=Application
Name=Controle BlueVox
Exec=sh -c "sleep 5; exec python3 $HOME/bluevox-controle/controle.py >> $HOME/bluevox-controle/controle.log 2>&1"
X-MATE-Autostart-enabled=true
FIM
```

Depois de reiniciar, o controle já fica ligado. O endereço do celular fica anotado no arquivo `~/bluevox-controle/controle.log` (para ver: `tail ~/bluevox-controle/controle.log`). Ele também aparece em **Menu > Preferências > Aplicativos de sessão**, onde dá para desligar.

## 5. Pedal USB de 3 (Fs23-p) no PC da TV

O pedal funciona junto com o controle do celular. Os dois só apertam teclas no PC, então dá para usar os dois ao mesmo tempo.

| Pedal | Tecla | Na lista | Na música |
|---|---|---|---|
| Esquerdo | Q | sobe a escolha | rola a letra para cima |
| Meio | W | abre a música marcada | volta para a lista |
| Direito | E | desce a escolha | rola a letra para baixo |

Com a auto rolagem ligada, os pedais pulam a letra e a rolagem continua dali. No fim da letra o pedal direito não troca de música.

### Passo 1: ligar e ver o que ele manda
Ligue o pedal num USB do PC da TV (se o pedestal for longe, use uma extensão USB). Abra o editor de texto e pise em cada pedal.
- Se aparecer **q**, **w** e **e**, está pronto. Pule para o passo 3.
- Se aparecer outra coisa, ou nada, programe o pedal (passo 2) ou ensine a página (passo 2b).

### Passo 2: programar o pedal para Q, W e E
A programação fica gravada no próprio pedal, então basta fazer uma vez.

**No Linux, com o programa footswitch.** Ele funciona com vários pedais desse tipo, mas não tenho certeza de que funciona com esse modelo. Primeiro veja o número do pedal no terminal:
```
lsusb
```
Se aparecer um destes números: `0c45:7403`, `0c45:7404`, `413d:2107`, `1a86:e026` ou `3553:b001`, ele deve funcionar. Cole no terminal:
```
sudo apt install git make gcc libhidapi-dev
git clone https://github.com/rgerganov/footswitch
cd footswitch && make && sudo make install
footswitch -1 -k q -2 -k w -3 -k e
footswitch -r
```
O último comando mostra o que cada pedal ficou mandando. Se aparecer outro número no `lsusb`, ou o footswitch disser que não achou o pedal, use o jeito abaixo.

**No Windows, com o programa que vem com o pedal.** Coloque o pedal 1 (esquerdo) na tecla Q, o pedal 2 (meio) na tecla W e o pedal 3 (direito) na tecla E. Salve e leve o pedal para o PC da TV.

### Passo 2b: ensinar a página (sem programar o pedal)
Se o pedal já manda alguma tecla, a página pode aprender. Na página da TV, abra **Cores e ajustes**, parte do pedal USB, e use **Ensinar**:
- **⬆️ Rolar a letra para cima:** pise no pedal esquerdo.
- **⬇️ Rolar a letra para baixo:** pise no pedal direito.
- **↩️ Entrar e sair:** pise no pedal do meio.

Evite ensinar as setas ↑ e ↓, porque o CIMA e o BAIXO do celular usam essas teclas e passariam a fazer a mesma coisa que o pedal.

### Passo 3: testar
Na lista, pise no direito e no esquerdo para escolher e no meio para abrir. Na música, os pedais da ponta rolam a letra e o do meio volta para a lista.

## Bom saber

- Só as 12 teclas do controle podem ser apertadas (↑, ↓, Enter, H, Espaço, A, D, M, V, B, L e R), mais a barra, que manda só um número de 0 a 100 (vira as teclas P e 3 dígitos, como P047). O programa não aceita outro comando. No terminal aparece cada toque e a tecla enviada, por exemplo `MAIOR  ->  tecla a`.
- Quem estiver na mesma Wi-Fi e souber o endereço também consegue usar o controle. Numa rede de convidados aberta, deixe o programa desligado quando não estiver tocando.
- O KDE Connect pode continuar instalado. Os dois funcionam juntos.
