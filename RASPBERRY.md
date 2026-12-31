# Pedal com Raspberry Pi 3 e monitor

Passo a passo para deixar um Raspberry Pi 3 ligado num monitor, abrindo o Repertório BlueVox em tela cheia sozinho, com um pedal USB.

Na primeira vez você vai precisar de teclado e mouse ligados no Raspberry. Depois de pronto, só o pedal basta.

## Estúdio completo: letras na TV + controle do celular (v2.16.0)

Para um Raspberry igual ao PC da TV: a página em tela cheia e o controle do celular (o app **Controle BlueVox** acha o Raspberry sozinho na Wi-Fi). Faça o passo 1 abaixo e depois:

1. Ligue teclado e mouse no Raspberry e conecte na internet (Wi-Fi ou cabo), na mesma rede do celular.
2. Abra o **Terminal** e cole:
```
wget -O instalar.sh https://raw.githubusercontent.com/jecwb/bluevox/main/controle-remoto/instalar-raspberry.sh
sh instalar.sh
```
3. Responda às perguntas:
   - Se ele avisar que a área de trabalho usa **Wayland**, responda **s**. O Raspberry troca para X11 e reinicia. Abra o Terminal e rode `sh instalar.sh` de novo. O controle precisa da X11 para apertar as teclas na página.
   - **Monitor em pé?** Enter para não, **s** para sim.
   - **Abrir sozinho ao ligar?** Enter para sim.
4. Reinicie: `sudo reboot`. A página abre em tela cheia e o controle liga sozinho.
5. Na primeira vez, digite a senha da banda e faça o **Update do Repertório**, com teclado e mouse. Se quiser o show sem internet, toque também em **Preparar para o show**.
6. No celular, abra o app **Controle BlueVox** e toque no nome do Raspberry (normalmente `raspberrypi`).

O instalador também põe o atalho **BlueVox (TV e controle)** na área de trabalho e deixa a tela sem apagar. Para atualizar o BlueVox depois, rode `sh instalar.sh` de novo. Se o Raspberry já estava abrindo o BlueVox do jeito antigo (passo 6), o instalador guarda esse arquivo com o nome `bluevox.desktop.antigo` e passa a usar o novo, para não abrir duas vezes. A placa de botões e o pedal continuam funcionando junto (passos 7 e 8).

## 1. Instalar o sistema

1. No computador, baixe o **Raspberry Pi Imager** em raspberrypi.com/software.
2. Escolha o aparelho **Raspberry Pi 3** e o sistema **Raspberry Pi OS (32-bit)**, a versão com área de trabalho (não a "Lite").
3. Grave num cartão microSD de 16 GB ou mais. No Imager, dá para já deixar o Wi-Fi, o usuário e a senha configurados.
4. Coloque o cartão no Raspberry, ligue o monitor no HDMI e ligue a fonte. Use uma fonte boa de 5 V e 2,5 A: fonte fraca deixa o Pi 3 lento e com o raio amarelo na tela.

## 2. Preparar a página (só na primeira vez)

1. Abra o navegador Chromium e entre em https://jecwb.github.io/bluevox/
2. Digite a senha da banda. Ela fica guardada nesse navegador.
3. Toque em **Preparar para o show** para baixar os VS no Raspberry.
4. Monte o setlist ou carregue o setlist da banda.
5. Em **🎨 Cores e ajustes > Pedal USB**, aperte o pedal uma vez. Se aparecer "Controle encontrado", está tudo certo. Se quiser, toque em **Ensinar** em cada função e aperte o pedal que vai fazer aquilo.

## 3. Som do VS

A saída de fone do Raspberry tem chiado. Use uma destas:

- **HDMI:** se o monitor tem caixa de som ou saída de áudio.
- **Placa de som USB:** uma placa simples já resolve, e dá para ligar na mesa de som.

Para escolher, clique com o botão direito no ícone de som, no canto de cima da tela, e escolha a saída (HDMI ou o nome da placa USB). Faça isso antes do passo 6, porque depois a barra some.

## 4. Tela sem apagar

Abra o Terminal e rode:

```
sudo raspi-config nonint do_blanking 1
```

(Ou pelo menu: **Preferências > Raspberry Pi Configuration > Display > Screen Blanking** desligado.)

## 5. Monitor em pé (vertical)

A página percebe sozinha o monitor em pé (desde a v2.9.0). A letra ocupa a largura toda, fica bem maior e o aviso dos botões aparece grande no alto. No celular nada muda.

Desde o fim de 2024, o Raspberry Pi OS usa Wayland (labwc) em todos os modelos, o Pi 3 também. Pelo menu fica assim:

1. Coloque o monitor em pé.
2. Abra o menu do Raspberry (a framboesa no canto de cima) e entre em **Preferências > Screen Configuration**. No sistema mais novo (Trixie), o caminho é **Preferências > Control Centre > Screens**.
3. Clique com o botão direito no retângulo do monitor (aparece como HDMI-A-1) e escolha **Orientation**.
4. Marque **Left** ou **Right**, conforme o lado do monitor que ficou para cima.
5. Clique em **Apply** e depois em **OK** para manter.
6. Reinicie (`sudo reboot`) e confira se a tela continua em pé.

Se depois de reiniciar a tela voltar deitada, deixe o próprio arquivo que abre a página girar a tela. Ele gira toda vez, antes de abrir o Chromium, tanto no Wayland quanto no modo antigo (X11):

1. Faça o passo 6. Se você já tinha feito antes de 26/12/2026, rode os comandos dele de novo, porque o arquivo ganhou a parte do giro.
2. No Terminal, rode:

```
sed -i 's/^GIRO=.*/GIRO=90/' ~/bluevox.sh
```

3. Reinicie (`sudo reboot`). Se a letra ficar de cabeça para baixo, rode o mesmo comando trocando 90 por 270 e reinicie de novo.

Para o arquivo não mexer mais na tela, use `GIRO=0` no mesmo comando. Pode usar o menu e o arquivo juntos: o giro não soma, porque 90 é sempre a mesma posição.

## 6. Abrir em tela cheia ao ligar

No Terminal, rode estes comandos (pode copiar e colar tudo de uma vez):

```
cat > ~/bluevox.sh <<'FIM'
#!/bin/sh
sleep 8
# Monitor em pé (passo 5): 90 ou 270. Com 0, a tela fica como estiver.
GIRO=0
if [ "$GIRO" != "0" ]; then
  if [ "$XDG_SESSION_TYPE" = "wayland" ]; then
    SAIDA=$(wlr-randr | awk '/^[A-Za-z]/{print $1; exit}')
    wlr-randr --output "$SAIDA" --transform "$GIRO"
  else
    if [ "$GIRO" = "90" ]; then R=left; else R=right; fi
    SAIDA=$(xrandr | awk '/ connected/{print $1; exit}')
    xrandr --output "$SAIDA" --rotate "$R"
  fi
  sleep 1
fi
NAV=$(command -v chromium-browser || command -v chromium)
exec "$NAV" --kiosk --noerrdialogs --disable-infobars --no-first-run \
  --disable-session-crashed-bubble --autoplay-policy=no-user-gesture-required \
  https://jecwb.github.io/bluevox/
FIM
chmod +x ~/bluevox.sh
mkdir -p ~/.config/autostart
cat > ~/.config/autostart/bluevox.desktop <<FIM
[Desktop Entry]
Type=Application
Name=BlueVox
Exec=$HOME/bluevox.sh
FIM
```

Reinicie (`sudo reboot`). A página abre sozinha em tela cheia.

- Para sair da tela cheia: **Alt + F4** com o teclado.
- Para voltar ao normal (sem abrir sozinho): apague o arquivo `~/.config/autostart/bluevox.desktop`.
- A opção `--autoplay-policy=no-user-gesture-required` deixa o VS tocar quando você usa só o pedal, sem tocar na tela.

## 7. O pedal

- Use pedais de pé do tipo **momentâneo** (só fica apertado enquanto o pé está em cima), também chamados de footswitch NA ou "normalmente aberto". Pedal com trava não serve.
- Cada pedal tem dois fios: um vai no pino do botão na placa e o outro no terra (GND), no lugar onde iria um botão de fliperama.
- Padrão da página para 6 botões (desde a v2.8.0):
  1. Rola a letra para baixo.
  2. Rola a letra para cima.
  3. Próxima música do setlist.
  4. Música anterior.
  5. Tamanho da letra: cada toque troca entre pequena, média e grande, e o aparelho guarda a escolha.
  6. Volta para a lista do setlist.
- Na lista, o 1 e o 2 escolhem a música (ela fica marcada) e o 3 abre.
- A cada toque, o nome do que o botão fez aparece no alto da tela por cerca de 1 segundo.
- O número de cada botão depende de onde o fio entrou na placa. Se a ordem não bater, use **Ensinar** em Cores e ajustes > Pedal USB.
- Quem usa só 2 pedais pode ensinar as funções antigas, em "Outras funções": avançar (no fim da letra, mais um toque passa para a próxima), voltar e ligar ou desligar o scroll.

## 8. Conferir se a placa é controle ou teclado

No Terminal:

```
ls /dev/input/by-id/
```

- Nome terminando em **-joystick** ou **-event-joystick**: a placa é vista como controle de videogame. A página entende pelo Pedal USB.
- Nome terminando em **-event-kbd**: a placa é vista como teclado. Também funciona: ou ela já manda Page Down, Page Up ou as setas (que a página entende), ou você usa **Ensinar** e aperta o pedal para a página aprender a tecla.

Se não aparecer nada da placa, teste outra porta USB e confira com `lsusb` se o Raspberry enxerga ela.
