#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Controle remoto do Repertório BlueVox (v2.11.0)

Roda no PC que mostra a página do BlueVox (Linux com X11, como o Linux Mint MATE).
O celular abre http://IP-DO-PC:8080 no navegador e ganha 5 botões grandes.
Cada toque vira uma tecla na página, com o xdotool, igual ao KDE Connect.

Só estas 5 teclas podem ser apertadas. Nada que o celular mandar vira outro comando.
Usa só o Python 3 que já vem no sistema. Passo a passo em CONTROLE-REMOTO.md.
"""
import json
import shutil
import socket
import subprocess
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from socketserver import ThreadingMixIn
from urllib.parse import parse_qs

VERSAO = "2.11.0"
PORTA = 8080

# botão do celular -> tecla do xdotool (lista fechada)
TECLAS = {
    "cima": "Up",
    "baixo": "Down",
    "enter": "Return",
    "sair": "h",
    "rolagem": "space",
}

PAGINA = r"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=1, user-scalable=no">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="theme-color" content="#000000">
<link rel="manifest" href="/manifest.json">
<title>Controle BlueVox</title>
<style>
html, body { margin: 0; padding: 0; height: 100%; background: #000; color: #fff;
  font-family: Arial, Helvetica, sans-serif; overflow: hidden;
  -webkit-user-select: none; user-select: none; -webkit-tap-highlight-color: rgba(0,0,0,0);
  -webkit-touch-callout: none; touch-action: manipulation; }
#topo { height: 8%; line-height: 1.2; text-align: center; font-size: 16px; color: #8b95a7; padding-top: 6px; box-sizing: border-box; }
#topo b { color: #fff; }
#estado { font-weight: bold; }
table { width: 100%; height: 92%; border-collapse: separate; border-spacing: 8px; table-layout: fixed; }
td { padding: 0; }
.b { display: block; width: 100%; height: 100%; border: 0; border-radius: 18px; color: #fff;
  font-weight: bold; font-size: 30px; line-height: 1.15; text-align: center; padding: 0;
  font-family: Arial, Helvetica, sans-serif; -webkit-appearance: none; cursor: pointer; }
.cima, .baixo { background: #1d4ed8; }
.enter { background: #15803d; font-size: 36px; }
.sair { background: #b91c1c; font-size: 26px; }
.rolagem { background: #b45309; font-size: 22px; }
.seta { display: block; font-size: 44px; line-height: 1; }
.b.toque { -webkit-filter: brightness(1.6); filter: brightness(1.6); -webkit-transform: scale(0.96); transform: scale(0.96); }
.b.ok { box-shadow: 0 0 0 6px #fff inset; }
.b.erro { box-shadow: 0 0 0 6px #ff3b3b inset; }
</style>
</head>
<body>
<div id="topo"><b>BlueVox</b> &middot; <span id="estado">pronto</span></div>
<table>
  <tr style="height:30%">
    <td></td>
    <td><button class="b cima" data-k="cima"><span class="seta">&#9650;</span>CIMA</button></td>
    <td></td>
  </tr>
  <tr style="height:40%">
    <td><button class="b sair" data-k="sair">SAIR</button></td>
    <td><button class="b enter" data-k="enter">ENTER</button></td>
    <td><button class="b rolagem" data-k="rolagem">AUTO<br>ROLAGEM</button></td>
  </tr>
  <tr style="height:30%">
    <td></td>
    <td><button class="b baixo" data-k="baixo">BAIXO<span class="seta">&#9660;</span></button></td>
    <td></td>
  </tr>
</table>
<script>
(function () {
  var estado = document.getElementById('estado');
  var ultimoToque = 0;
  function marca(el, classe) {
    el.className = el.className.replace(/ (ok|erro)/g, '') + ' ' + classe;
    setTimeout(function () { el.className = el.className.replace(/ (ok|erro)/g, ''); }, 350);
  }
  function enviar(el) {
    var k = el.getAttribute('data-k');
    var xhr = new XMLHttpRequest();
    xhr.open('POST', '/tecla', true);
    xhr.setRequestHeader('Content-Type', 'application/x-www-form-urlencoded');
    xhr.timeout = 3000;
    xhr.onreadystatechange = function () {
      if (xhr.readyState !== 4) return;
      if (xhr.status === 200) { marca(el, 'ok'); estado.innerHTML = 'pronto'; estado.style.color = '#fff'; }
      else { marca(el, 'erro'); estado.innerHTML = 'sem resposta do PC'; estado.style.color = '#ff6b6b'; }
    };
    xhr.send('k=' + encodeURIComponent(k));
  }
  function aperta(el) {
    var agora = new Date().getTime();
    if (agora - ultimoToque < 250) return; // toque e clique do mesmo dedo contam uma vez
    ultimoToque = agora;
    if (navigator.vibrate) { try { navigator.vibrate(30); } catch (e) {} }
    enviar(el);
  }
  function liga(el) {
    el.addEventListener('touchstart', function (e) {
      e.preventDefault();
      el.className += ' toque';
      aperta(el);
    }, false);
    el.addEventListener('touchend', function (e) {
      e.preventDefault();
      el.className = el.className.replace(/ toque/g, '');
    }, false);
    el.addEventListener('click', function (e) { e.preventDefault(); aperta(el); }, false);
  }
  var botoes = document.getElementsByTagName('button');
  for (var i = 0; i < botoes.length; i++) liga(botoes[i]);
  document.addEventListener('gesturestart', function (e) { e.preventDefault(); }, false);
})();
</script>
</body>
</html>
"""

MANIFEST = {
    "name": "Controle BlueVox",
    "short_name": "BlueVox",
    "start_url": "/",
    "display": "standalone",
    "orientation": "portrait",
    "background_color": "#000000",
    "theme_color": "#000000",
}


def ip_da_rede():
    """IP deste PC na rede local (nada é enviado para fora)."""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("10.255.255.255", 1))
        return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        s.close()


def apertar(tecla):
    try:
        subprocess.run(["xdotool", "key", tecla], check=True, timeout=3)
        return True
    except (OSError, subprocess.SubprocessError) as e:
        print("Não consegui apertar a tecla %s: %s" % (tecla, e), flush=True)
        return False


class Controle(BaseHTTPRequestHandler):
    server_version = "BlueVoxControle/" + VERSAO

    def responder(self, codigo, corpo, tipo):
        dados = corpo.encode("utf-8")
        self.send_response(codigo)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(dados)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(dados)

    def do_GET(self):
        caminho = self.path.split("?", 1)[0]
        if caminho in ("/", "/index.html"):
            self.responder(200, PAGINA, "text/html; charset=utf-8")
        elif caminho == "/manifest.json":
            self.responder(200, json.dumps(MANIFEST), "application/manifest+json")
        else:
            self.responder(404, "não encontrado", "text/plain; charset=utf-8")

    def do_POST(self):
        if self.path.split("?", 1)[0] != "/tecla":
            self.responder(404, "não encontrado", "text/plain; charset=utf-8")
            return
        try:
            tamanho = min(int(self.headers.get("Content-Length") or 0), 100)
        except ValueError:
            tamanho = 0
        corpo = self.rfile.read(tamanho).decode("utf-8", "ignore")
        nome = (parse_qs(corpo).get("k") or [""])[0]
        tecla = TECLAS.get(nome)
        if not tecla:
            self.responder(400, "botão desconhecido", "text/plain; charset=utf-8")
            return
        if apertar(tecla):
            print("%s -> %s" % (nome.upper(), tecla), flush=True)
            self.responder(200, "ok", "text/plain; charset=utf-8")
        else:
            self.responder(500, "erro", "text/plain; charset=utf-8")

    def log_message(self, formato, *args):
        pass  # sem uma linha por pedido no terminal


class Servidor(ThreadingMixIn, HTTPServer):
    daemon_threads = True
    allow_reuse_address = True


def main():
    porta = PORTA
    if len(sys.argv) > 1:
        try:
            porta = int(sys.argv[1])
        except ValueError:
            print("Uso: python3 controle.py [porta]")
            sys.exit(1)
    if not shutil.which("xdotool"):
        print("Falta o xdotool. Instale com: sudo apt install xdotool")
        sys.exit(1)
    try:
        servidor = Servidor(("0.0.0.0", porta), Controle)
    except OSError as e:
        print("Não consegui abrir a porta %d: %s" % (porta, e))
        print("Talvez o controle já esteja rodando. Feche o outro ou use outra porta: python3 controle.py 8081")
        sys.exit(1)
    print("Controle remoto BlueVox %s ligado." % VERSAO, flush=True)
    print("No celular (mesma Wi-Fi), abra:  http://%s:%d" % (ip_da_rede(), porta), flush=True)
    print("Deixe a página do BlueVox na frente na tela. Para desligar: Ctrl+C", flush=True)
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        print("\nControle desligado.")


if __name__ == "__main__":
    main()
