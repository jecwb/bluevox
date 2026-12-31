#!/bin/sh
# Instala o BlueVox completo num Raspberry Pi (v2.16.0):
# página das letras em tela cheia + controle remoto do celular (controle.py, que o app Android acha sozinho).
# Rode no Terminal do Raspberry, com a área de trabalho aberta e internet:
#   wget -O instalar.sh https://raw.githubusercontent.com/jecwb/bluevox/main/controle-remoto/instalar-raspberry.sh
#   sh instalar.sh
# Pode rodar de novo quando quiser: ele atualiza os arquivos e mantém o resto.
set -e
BASE="https://raw.githubusercontent.com/jecwb/bluevox/main/controle-remoto"
PASTA="$HOME/bluevox-controle"

pergunta() { # pergunta "texto" padrao(s/n) -> 0 se sim
  printf "%s " "$1"
  read -r r || r=""
  [ -z "$r" ] && r="$2"
  case "$r" in s|S|sim|SIM|y|Y) return 0 ;; *) return 1 ;; esac
}

echo "== BlueVox no Raspberry =="

# 1. O controle aperta teclas com o xdotool, que só funciona na área de trabalho X11
if [ "$XDG_SESSION_TYPE" = "wayland" ] || [ -n "$WAYLAND_DISPLAY" ]; then
  echo
  echo "Esta área de trabalho usa Wayland, e o controle precisa da X11."
  if command -v raspi-config >/dev/null 2>&1 && pergunta "Posso trocar para X11 agora? Depois o Raspberry reinicia e você roda este instalador de novo. (s/n)" s; then
    sudo raspi-config nonint do_wayland W1
    echo "Pronto. Reiniciando em 5 segundos..."
    sleep 5
    sudo reboot
    exit 0
  fi
  echo "Troque pelo menu: sudo raspi-config > Advanced Options > Wayland > X11. Reinicie e rode este instalador de novo."
  exit 1
fi

# 2. Programas
echo
echo "Instalando os programas (pode pedir a senha do Raspberry)..."
sudo apt-get update
sudo apt-get install -y xdotool python3 x11-xserver-utils wget
sudo apt-get install -y wmctrl unclutter || echo "(wmctrl/unclutter não instalaram; o BlueVox funciona sem eles)"
if ! command -v chromium >/dev/null 2>&1 && ! command -v chromium-browser >/dev/null 2>&1; then
  sudo apt-get install -y chromium || sudo apt-get install -y chromium-browser
fi

# 3. Arquivos do BlueVox
echo
echo "Baixando o controle..."
mkdir -p "$PASTA"
wget -q -O "$PASTA/controle.py" "$BASE/controle.py"
wget -q -O "$PASTA/iniciar.sh" "$BASE/iniciar.sh"

GIRO=0
if pergunta "O monitor fica em pé (vertical)? (s/n, Enter = não)" n; then GIRO=90; fi

cat > "$PASTA/raspberry.sh" <<FIM
#!/bin/sh
# Abre o BlueVox no Raspberry: gira a tela se precisar, esconde o mouse e chama o iniciar.sh.
# Monitor em pé: GIRO=90 (ou 270 se ficar de cabeça para baixo). Deitado: GIRO=0.
GIRO=$GIRO
[ "\$1" = "--ao-ligar" ] && sleep 10   # espera a rede e a área de trabalho
if [ "\$GIRO" != "0" ]; then
  if [ "\$GIRO" = "90" ]; then R=left; else R=right; fi
  SAIDA=\$(xrandr | awk '/ connected/{print \$1; exit}')
  [ -n "\$SAIDA" ] && xrandr --output "\$SAIDA" --rotate "\$R"
  sleep 1
fi
command -v unclutter >/dev/null 2>&1 && { pgrep -x unclutter >/dev/null || unclutter -idle 3 >/dev/null 2>&1 & }
exec sh "\$HOME/bluevox-controle/iniciar.sh"
FIM
chmod +x "$PASTA/raspberry.sh"

# 4. Atalho na área de trabalho
DESK=$(xdg-user-dir DESKTOP 2>/dev/null || echo "$HOME/Desktop")
mkdir -p "$DESK"
cat > "$DESK/controle-bluevox.desktop" <<FIM
[Desktop Entry]
Type=Application
Name=BlueVox (TV e controle)
Comment=Abre as letras em tela cheia e liga o controle do celular
Exec=sh $PASTA/raspberry.sh
Icon=input-gaming
Terminal=true
FIM
chmod +x "$DESK/controle-bluevox.desktop"

# 5. Abrir sozinho ao ligar
AUTO="$HOME/.config/autostart/bluevox.desktop"
mkdir -p "$HOME/.config/autostart"
if [ -f "$AUTO" ] && ! grep -q "bluevox-controle/raspberry.sh" "$AUTO"; then
  mv "$AUTO" "$AUTO.antigo"
  echo "O jeito antigo de abrir ao ligar (RASPBERRY.md passo 6) foi guardado em $AUTO.antigo."
fi
if pergunta "Abrir o BlueVox sozinho quando o Raspberry ligar? (s/n, Enter = sim)" s; then
  cat > "$AUTO" <<FIM
[Desktop Entry]
Type=Application
Name=BlueVox
Exec=sh $PASTA/raspberry.sh --ao-ligar
FIM
  AO_LIGAR=sim
else
  rm -f "$AUTO"
  AO_LIGAR=nao
fi

# 6. Tela sem apagar
if command -v raspi-config >/dev/null 2>&1; then
  sudo raspi-config nonint do_blanking 1 || true
fi

IP=$(hostname -I 2>/dev/null | awk '{print $1}')
echo
echo "== Pronto =="
echo "Nome deste Raspberry no app do celular: $(hostname)"
[ -n "$IP" ] && echo "Endereço (para o navegador ou Digitar o endereço): http://$IP:8080"
if [ "$AO_LIGAR" = "sim" ]; then
  echo "Reinicie (sudo reboot): a página abre em tela cheia e o controle liga sozinho."
else
  echo "Para abrir: clique duas vezes em 'BlueVox (TV e controle)' na área de trabalho."
fi
echo "Na primeira vez, digite a senha da banda na página e faça o Update do Repertório (precisa de teclado e mouse)."
