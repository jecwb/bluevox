# Controle remoto pelo celular

O celular vira um controle com 5 botões grandes: **CIMA**, **BAIXO**, **ENTER**, **SAIR** e **AUTO ROLAGEM**. Não precisa instalar nada no celular, só abrir uma página no navegador.

Um programinha em Python fica rodando no PC que mostra a página do BlueVox. Cada toque no celular chega pela Wi-Fi e o programa aperta a tecla certa na página, com o xdotool, igual ao KDE Connect.

Funciona em Linux com X11, como o Linux Mint MATE. O celular e o PC precisam estar na mesma rede Wi-Fi.

## O que cada botão faz

- **CIMA e BAIXO:** na lista, escolhem a música. Na música, rolam a letra. Com a auto rolagem ligada, CIMA acelera e BAIXO freia.
- **ENTER:** abre a música marcada.
- **SAIR:** volta para a lista.
- **AUTO ROLAGEM:** liga e desliga a rolagem no ritmo da música.

## 1. Baixar e ligar (no PC)

Abra o Terminal e cole:

```
sudo apt install -y xdotool python3
mkdir -p ~/bluevox-controle
wget -O ~/bluevox-controle/controle.py https://raw.githubusercontent.com/jecwb/bluevox/main/controle-remoto/controle.py
python3 ~/bluevox-controle/controle.py
```

O terminal mostra o endereço para o celular, por exemplo `http://192.168.0.10:8080`. Deixe essa janela aberta e a página do BlueVox na frente na tela. Para desligar o controle: **Ctrl+C**.

Para atualizar o programa depois, rode de novo a linha do `wget`.

## 2. No celular

1. Abra o navegador (Chrome) e digite o endereço que apareceu no terminal.
2. Toque nos 3 pontinhos do Chrome e em **Adicionar à tela inicial**. O controle passa a abrir como um app.
3. Se o topo da página mostrar "sem resposta do PC", confira se o programa está ligado no PC e se os dois estão na mesma Wi-Fi.

O endereço pode mudar se o roteador der outro número para o PC. Para não mudar, reserve o IP do PC no roteador (procure por "DHCP" ou "IP fixo" nas configurações do roteador).

## 3. Se o celular não abrir a página

O Linux Mint vem com o firewall desligado. Se você ligou o firewall (ufw), libere a porta:

```
sudo ufw allow 8080/tcp
```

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

## Bom saber

- Só as 5 teclas do controle podem ser apertadas. O programa não aceita outro comando.
- Quem estiver na mesma Wi-Fi e souber o endereço também consegue usar o controle. Numa rede de convidados aberta, deixe o programa desligado quando não estiver tocando.
- O KDE Connect pode continuar instalado. Os dois funcionam juntos.
