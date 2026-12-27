#!/bin/sh
# BlueVox na TV (v2.11.4): abre a página das letras em tela cheia e liga o controle remoto do celular.
# Se já estiverem abertos, fecha os dois e abre de novo. Outras janelas do navegador não são fechadas,
# porque a TV usa um perfil só dela (a primeira vez pede a senha da banda e o Update do Repertório).
# Para sair da tela cheia: Alt+F4.

URL="https://jecwb.github.io/bluevox/"
PASTA="$HOME/bluevox-controle"
PERFIL="$HOME/.config/bluevox-tv"
CLASSE="BlueVoxTV"

TERMINAL=$(xdotool getactivewindow 2>/dev/null)

echo "Fechando o BlueVox que estiver aberto..."
pkill -f "bluevox-controle/controle.py" 2>/dev/null
pkill -f "$PERFIL" 2>/dev/null
sleep 2

# Navegador: Chrome ou Chromium se tiver, senão Firefox
NAV=""
for n in google-chrome google-chrome-stable chromium chromium-browser brave-browser; do
  if command -v "$n" >/dev/null 2>&1; then NAV="$n"; break; fi
done

if [ -n "$NAV" ]; then
  echo "Abrindo a página no $NAV em tela cheia..."
  setsid "$NAV" --user-data-dir="$PERFIL" --class="$CLASSE" --kiosk \
    --no-first-run --no-default-browser-check --noerrdialogs --disable-infobars \
    --disable-session-crashed-bubble --disable-translate \
    --autoplay-policy=no-user-gesture-required "$URL" >/dev/null 2>&1 &
elif command -v firefox >/dev/null 2>&1; then
  echo "Abrindo a página no Firefox em tela cheia..."
  mkdir -p "$PERFIL"
  setsid firefox --profile "$PERFIL" --no-remote --class="$CLASSE" --kiosk "$URL" >/dev/null 2>&1 &
else
  echo "Não achei Chrome, Chromium nem Firefox. Instale um deles e tente de novo."
fi

# Espera a janela aparecer e deixa ela na frente, para as teclas do controle chegarem nela
JANELA=""
i=0
while [ $i -lt 30 ]; do
  JANELA=$(xdotool search --onlyvisible --class "$CLASSE" 2>/dev/null | tail -n 1)
  [ -n "$JANELA" ] && break
  i=$((i + 1))
  sleep 1
done
if [ -n "$JANELA" ]; then
  sleep 2
  xdotool windowactivate "$JANELA" 2>/dev/null
  [ -n "$TERMINAL" ] && xdotool windowminimize "$TERMINAL" 2>/dev/null
else
  echo "A janela da página não apareceu. Clique nela uma vez para o controle funcionar."
fi

echo
exec python3 "$PASTA/controle.py"
