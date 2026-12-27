#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Controle remoto do Repertório BlueVox (v2.11.4)

Roda no PC que mostra a página do BlueVox (Linux com X11, como o Linux Mint MATE).
O celular abre http://IP-DO-PC:8080 no navegador e vira um controle de TV:
direcional com CIMA, OK e BAIXO, letra menor e maior nos lados,
mais os botões SAIR e AUTO ROLAGEM.
Cada toque vira uma tecla na página, com o xdotool, igual ao KDE Connect.

Só estas 7 teclas podem ser apertadas. Nada que o celular mandar vira outro comando.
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

VERSAO = "2.11.4"
PORTA = 8080

# botão do celular -> tecla do xdotool (lista fechada)
TECLAS = {
    "cima": "Up",
    "baixo": "Down",
    "enter": "Return",
    "sair": "h",
    "rolagem": "space",
    "menor": "d",  # letra menor (D de diminuir; v2.11.4 trocou o − do teclado numérico)
    "maior": "a",  # letra maior (A de aumentar; v2.11.4 trocou o + do teclado numérico)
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
html, body { margin: 0; padding: 0; height: 100%; background: #05070a; color: #fff;
  font-family: Arial, Helvetica, sans-serif; overflow: hidden;
  -webkit-user-select: none; user-select: none; -webkit-tap-highlight-color: rgba(0,0,0,0);
  -webkit-touch-callout: none; touch-action: manipulation; }
#topo { position: absolute; left: 0; right: 0; top: 0; text-align: center; font-size: 15px;
  color: #8b95a7; padding-top: 10px; letter-spacing: 1px; }
#topo b { color: #e8ecf1; }
#ponto { display: inline-block; width: 10px; height: 10px; border-radius: 50%; background: #22c55e;
  margin-left: 6px; vertical-align: middle; }
#ponto.erro { background: #ef4444; }
#dpad { position: absolute; border-radius: 50%; background: #111827;
  box-shadow: 0 0 0 3px #1f2937, 0 10px 30px rgba(0,0,0,.8); }
.b { position: absolute; border: 0; padding: 0; margin: 0; background: transparent; color: #fff;
  -webkit-appearance: none; cursor: pointer; outline: none; }
.b svg { display: block; width: 100%; height: 100%; pointer-events: none; }
#cima, #baixo { left: 29%; width: 42%; height: 28%; border-radius: 40px; }
#cima { top: 2%; }
#baixo { bottom: 2%; }
#cima svg, #baixo svg { width: 60%; height: 70%; margin: 0 auto; margin-top: 8%; }
#menor, #maior { top: 29%; width: 27%; height: 42%; border-radius: 40px; }
#menor { left: 2%; }
#maior { right: 2%; }
#menor svg, #maior svg { width: 80%; height: 60%; margin: 0 auto; }
#ok { left: 31%; top: 31%; width: 38%; height: 38%; border-radius: 50%; background: #2563eb;
  box-shadow: 0 4px 0 #1e3a8a, 0 0 0 4px #0b1220; font-weight: bold; font-family: Arial, Helvetica, sans-serif; }
.redondo { border-radius: 50%; box-shadow: 0 4px 0 rgba(0,0,0,.55), 0 0 0 3px #0b1220; }
#sair { background: #dc2626; }
#rolagem { background: #d97706; }
.redondo svg { width: 56%; height: 56%; margin: 22% auto 0; }
.legenda { position: absolute; text-align: center; color: #8b95a7; font-size: 14px; font-weight: bold; letter-spacing: 1px; }
.b.toque { -webkit-transform: scale(0.92); transform: scale(0.92); -webkit-filter: brightness(1.35); filter: brightness(1.35); }
#cima.toque, #baixo.toque, #menor.toque, #maior.toque { background: rgba(255,255,255,.12); }
.b.ok-flash { box-shadow: 0 0 0 5px #ffffff; }
.b.erro-flash { box-shadow: 0 0 0 5px #ef4444; }
</style>
</head>
<body>
<div id="topo"><b>BLUEVOX</b><span id="ponto"></span></div>
<div id="dpad">
  <button class="b" id="cima" data-k="cima" aria-label="Cima">
    <svg viewBox="0 0 24 16"><path d="M12 1 L23 15 L1 15 Z" fill="#ffffff"/></svg>
  </button>
  <button class="b" id="menor" data-k="menor" aria-label="Letra menor">
    <svg viewBox="0 0 32 24"><text x="1" y="19" font-family="Arial, Helvetica, sans-serif" font-size="15" font-weight="bold" fill="#ffffff">A</text><path d="M15 13 H29" stroke="#ffffff" stroke-width="3.2" stroke-linecap="round"/></svg>
  </button>
  <button class="b" id="ok" data-k="enter" aria-label="Enter">OK</button>
  <button class="b" id="maior" data-k="maior" aria-label="Letra maior">
    <svg viewBox="0 0 32 24"><text x="0" y="21" font-family="Arial, Helvetica, sans-serif" font-size="22" font-weight="bold" fill="#ffffff">A</text><path d="M17 12 H30 M23.5 5.5 V18.5" stroke="#ffffff" stroke-width="3.2" stroke-linecap="round"/></svg>
  </button>
  <button class="b" id="baixo" data-k="baixo" aria-label="Baixo">
    <svg viewBox="0 0 24 16"><path d="M12 15 L23 1 L1 1 Z" fill="#ffffff"/></svg>
  </button>
</div>
<button class="b redondo" id="sair" data-k="sair" aria-label="Sair">
  <svg viewBox="0 0 24 24" fill="none" stroke="#ffffff" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round">
    <path d="M10 3 H5 C4 3 3 4 3 5 V19 C3 20 4 21 5 21 H10"/>
    <path d="M16 7 L21 12 L16 17"/>
    <path d="M21 12 H9"/>
  </svg>
</button>
<button class="b redondo" id="rolagem" data-k="rolagem" aria-label="Auto rolagem">
  <svg viewBox="0 0 24 24" fill="none" stroke="#ffffff" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round">
    <path d="M3 5 H13"/>
    <path d="M3 10 H13"/>
    <path d="M3 15 H9"/>
    <path d="M18 4 V20"/>
    <path d="M14 16 L18 20 L22 16"/>
  </svg>
</button>
<div class="legenda" id="leg-sair">SAIR</div>
<div class="legenda" id="leg-rolagem">ROLAGEM</div>
<script>
(function () {
  var ponto = document.getElementById('ponto');
  var ultimoToque = 0;

  function px(el, x, y, w, h) {
    el.style.left = Math.round(x) + 'px'; el.style.top = Math.round(y) + 'px';
    el.style.width = Math.round(w) + 'px'; el.style.height = Math.round(h) + 'px';
  }
  // Monta o controle no tamanho da tela (sem recursos novos de CSS, para celular antigo)
  function montar() {
    var L = window.innerWidth || document.documentElement.clientWidth;
    var A = window.innerHeight || document.documentElement.clientHeight;
    var d = Math.min(L * 0.9, A * 0.56);
    var topo = 40 + Math.max(0, (A * 0.62 - d - 40) / 2);
    px(document.getElementById('dpad'), (L - d) / 2, topo, d, d);
    document.getElementById('ok').style.fontSize = Math.round(d * 0.12) + 'px';
    var r = Math.min(L * 0.3, A * 0.17);
    var y = topo + d + Math.max(16, (A - topo - d - r - 34) / 2);
    var xs = L / 2 - r - L * 0.08, xr = L / 2 + L * 0.08;
    px(document.getElementById('sair'), xs, y, r, r);
    px(document.getElementById('rolagem'), xr, y, r, r);
    px(document.getElementById('leg-sair'), xs - 20, y + r + 8, r + 40, 20);
    px(document.getElementById('leg-rolagem'), xr - 20, y + r + 8, r + 40, 20);
  }

  function tira(el, nome) { el.className = el.className.replace(new RegExp(' ' + nome, 'g'), ''); }
  function pisca(el, classe) {
    tira(el, 'ok-flash'); tira(el, 'erro-flash');
    el.className += ' ' + classe;
    setTimeout(function () { tira(el, classe); }, 300);
  }
  function enviar(el) {
    var xhr = new XMLHttpRequest();
    xhr.open('POST', '/tecla', true);
    xhr.setRequestHeader('Content-Type', 'application/x-www-form-urlencoded');
    xhr.timeout = 3000;
    xhr.onreadystatechange = function () {
      if (xhr.readyState !== 4) return;
      var ok = xhr.status === 200;
      pisca(el, ok ? 'ok-flash' : 'erro-flash');
      ponto.className = ok ? '' : 'erro';
      document.getElementById('topo').title = ok ? 'pronto' : 'sem resposta do PC';
    };
    xhr.send('k=' + encodeURIComponent(el.getAttribute('data-k')));
  }
  function aperta(el) {
    var agora = new Date().getTime();
    if (agora - ultimoToque < 250) return; // toque e clique do mesmo dedo contam uma vez
    ultimoToque = agora;
    if (navigator.vibrate) { try { navigator.vibrate(25); } catch (e) {} }
    enviar(el);
  }
  function liga(el) {
    el.addEventListener('touchstart', function (e) { e.preventDefault(); el.className += ' toque'; aperta(el); }, false);
    el.addEventListener('touchend', function (e) { e.preventDefault(); tira(el, 'toque'); }, false);
    el.addEventListener('touchcancel', function () { tira(el, 'toque'); }, false);
    el.addEventListener('click', function (e) { e.preventDefault(); aperta(el); }, false);
  }
  var botoes = document.getElementsByTagName('button');
  for (var i = 0; i < botoes.length; i++) liga(botoes[i]);
  document.addEventListener('contextmenu', function (e) { e.preventDefault(); }, false);
  document.addEventListener('gesturestart', function (e) { e.preventDefault(); }, false);
  window.addEventListener('resize', montar, false);
  window.addEventListener('orientationchange', function () { setTimeout(montar, 300); }, false);
  montar();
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
            print("%s  ->  tecla %s" % (nome.upper(), tecla), flush=True)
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
