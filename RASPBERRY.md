# Pedal com Raspberry Pi 3 e monitor

Passo a passo para deixar um Raspberry Pi 3 ligado num monitor, abrindo o Repertório BlueVox em tela cheia sozinho, com um pedal USB.

Na primeira vez você vai precisar de teclado e mouse ligados no Raspberry. Depois de pronto, só o pedal basta.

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

Para escolher, clique com o botão direito no ícone de som, no canto de cima da tela, e escolha a saída (HDMI ou o nome da placa USB). Faça isso antes do passo 5, porque depois a barra some.

## 4. Tela sem apagar

Abra o Terminal e rode:

```
sudo raspi-config nonint do_blanking 1
```

(Ou pelo menu: **Preferências > Raspberry Pi Configuration > Display > Screen Blanking** desligado.)

## 5. Abrir em tela cheia ao ligar

No Terminal, rode estes comandos (pode copiar e colar tudo de uma vez):

```
cat > ~/bluevox.sh <<'FIM'
#!/bin/sh
sleep 8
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

## 6. O pedal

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

## 7. Conferir se a placa é controle ou teclado

No Terminal:

```
ls /dev/input/by-id/
```

- Nome terminando em **-joystick** ou **-event-joystick**: a placa é vista como controle de videogame. A página entende pelo Pedal USB.
- Nome terminando em **-event-kbd**: a placa é vista como teclado. Também funciona: ou ela já manda Page Down, Page Up ou as setas (que a página entende), ou você usa **Ensinar** e aperta o pedal para a página aprender a tecla.

Se não aparecer nada da placa, teste outra porta USB e confira com `lsusb` se o Raspberry enxerga ela.
