#!/bin/sh
# BlueVox na TV (v2.16.0): abre a página das letras em tela cheia no monitor da TV
# e liga o controle remoto do celular. Se já estiverem abertos, fecha os dois e abre de novo.
# Outras janelas do navegador não são fechadas, porque a TV usa um perfil só dela
# (a primeira vez pede a senha da banda e o Update do Repertório).
# Para sair da tela cheia: Alt+F4.
#
# MONITOR: em qual tela abrir. Pode ser o nome (HDMI-1, VGA-1...) ou o número
# da lista que aparece no terminal (1, 2, 3...). Também dá para passar no atalho:
#   sh iniciar.sh VGA-1     ou     sh iniciar.sh 2
MONITOR="HDMI-1"
[ -n "$1" ] && MONITOR="$1"

URL="https://jecwb.github.io/bluevox/"
PASTA="$HOME/bluevox-controle"
PERFIL="$HOME/.config/bluevox-tv"
CLASSE="BlueVoxTV"

TERMINAL=""
[ -t 0 ] && TERMINAL=$(xdotool getactivewindow 2>/dev/null)   # só esconde o terminal se veio de um

# ----- monitores (xrandr --listmonitors) -----
# cada linha vira: numero nome largura altura x y principal
LISTA=$(xrandr --listmonitors 2>/dev/null | awk '
  /^ *[0-9]+:/ {
    nome = $NF; pri = ($2 ~ /\*/) ? "sim" : "nao";
    split($3, p, /[x+]/); split(p[1], w, "/"); split(p[2], h, "/");
    n++; print n, nome, w[1], h[1], p[3] + 0, p[4] + 0, pri
  }')

echo "Monitores:"
echo "$LISTA" | while read n nome w h x y pri; do
  [ -z "$n" ] && continue
  marca=""; [ "$pri" = "sim" ] && marca=" (principal)"
  echo "  $n: $nome ${w}x${h}$marca"
done

ESCOLHIDO=$(echo "$LISTA" | awk -v m="$MONITOR" '$1 == m || $2 == m { print; exit }')
if [ -z "$ESCOLHIDO" ]; then
  ESCOLHIDO=$(echo "$LISTA" | awk '$7 == "sim" { print; exit }')
  [ -z "$ESCOLHIDO" ] && ESCOLHIDO=$(echo "$LISTA" | head -n 1)
  echo "Não achei o monitor \"$MONITOR\". Vou abrir no principal."
fi
set -- $ESCOLHIDO
MON_NOME="$2"; MON_W="$3"; MON_H="$4"; MON_X="$5"; MON_Y="$6"
[ -n "$MON_NOME" ] && echo "Abrindo na tela $1: $MON_NOME (${MON_W}x${MON_H})"

echo "Fechando o BlueVox que estiver aberto..."
pkill -f "bluevox-controle/controle.py" 2>/dev/null
pkill -f "$PERFIL" 2>/dev/null
sleep 2

# Navegador: Chrome ou Chromium se tiver, senão Firefox
NAV=""
for n in google-chrome google-chrome-stable chromium chromium-browser brave-browser; do
  if command -v "$n" >/dev/null 2>&1; then NAV="$n"; break; fi
done

POSICAO=""
if [ -n "$MON_NOME" ]; then
  POSICAO="--window-position=$MON_X,$MON_Y --window-size=$MON_W,$MON_H"
fi

if [ -n "$NAV" ]; then
  echo "Abrindo a página no $NAV em tela cheia..."
  # shellcheck disable=SC2086
  setsid "$NAV" --user-data-dir="$PERFIL" --class="$CLASSE" $POSICAO --kiosk \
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

# Espera a janela aparecer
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
  # Se a janela não ficou no monitor escolhido (o Firefox abre no principal), muda ela de tela
  if [ -n "$MON_NOME" ]; then
    JX=$(xdotool getwindowgeometry --shell "$JANELA" 2>/dev/null | sed -n 's/^X=//p')
    if [ -n "$JX" ] && { [ "$JX" -lt "$MON_X" ] || [ "$JX" -ge $((MON_X + MON_W)) ]; }; then
      if command -v wmctrl >/dev/null 2>&1; then
        wmctrl -i -r "$JANELA" -b remove,fullscreen
        xdotool windowmove "$JANELA" "$MON_X" "$MON_Y"
        sleep 1
        wmctrl -i -r "$JANELA" -b add,fullscreen
      else
        echo "Para o Firefox abrir no monitor certo, instale o wmctrl: sudo apt install wmctrl"
      fi
    fi
  fi
  xdotool windowactivate "$JANELA" 2>/dev/null
  [ -n "$TERMINAL" ] && xdotool windowminimize "$TERMINAL" 2>/dev/null
else
  echo "A janela da página não apareceu. Clique nela uma vez para o controle funcionar."
fi

echo
exec python3 "$PASTA/controle.py"
