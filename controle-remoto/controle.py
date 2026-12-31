#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Controle remoto do Repertório BlueVox (v2.15.0)

Roda no PC que mostra a página do BlueVox (Linux com X11, como o Linux Mint MATE).
O celular abre http://IP-DO-PC:8080 no navegador e vira um controle de TV:
direcional com CIMA, OK e BAIXO, letra menor e maior nos lados,
mais os botões SAIR e AUTO ROLAGEM, uma barra para arrastar e pular na letra
e, do outro lado, micro botões de metrônomo, VS e baquetas (o som sai do PC).
No topo, dois botões pequenos deixam a auto rolagem mais devagar ou mais rápida.
Cada toque vira uma tecla na página, com o xdotool, igual ao KDE Connect.

Só estas 12 teclas podem ser apertadas. Nada que o celular mandar vira outro comando.
A barra manda só um número de 0 a 100, que vira as teclas P e 3 dígitos (P047 = 47%).
O app Android "Controle BlueVox" acha este PC sozinho na rede (v2.15.0): pergunta
na porta UDP 50808 e, se a rede não deixar, procura quem responde em /ping na porta 8080.
Usa só o Python 3 que já vem no sistema. Passo a passo em CONTROLE-REMOTO.md.
"""
import json
import shutil
import socket
import re
import subprocess
import sys
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from socketserver import ThreadingMixIn
from urllib.parse import parse_qs

VERSAO = "2.15.0"
PORTA = 8080
PORTA_BUSCA = 50808  # o app pergunta "BLUEVOX?" nesta porta UDP e este PC responde

# botão do celular -> tecla do xdotool (lista fechada)
TECLAS = {
    "cima": "Up",
    "baixo": "Down",
    "enter": "Return",
    "sair": "h",
    "rolagem": "space",
    "menor": "d",  # letra menor (D de diminuir; v2.11.4 trocou o − do teclado numérico)
    "maior": "a",  # letra maior (A de aumentar; v2.11.4 trocou o + do teclado numérico)
    "metronomo": "m",  # v2.13.0: metrônomo no BPM da música
    "vs": "v",         # v2.13.0: toca ou para o VS
    "baquetas": "b",   # v2.13.0: contagem de 4 baquetas no BPM da música
    "devagar": "l",    # v2.13.2: auto rolagem mais devagar (L de lento)
    "rapido": "r",     # v2.13.2: auto rolagem mais rápida (R de rápido)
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
#micro { position: absolute; border-radius: 22px; background: #111827; box-shadow: 0 0 0 3px #1f2937 inset; }
.mini { border-radius: 16px; box-shadow: 0 3px 0 rgba(0,0,0,.55), 0 0 0 2px #0b1220; }
.mini svg { width: 66%; height: 66%; margin: 17% auto 0; }
#metronomo { background: #0891b2; }
#vs { background: #16a34a; }
#baquetas { background: #db2777; }
#devagar, #rapido { background: #d97706; }
.vel { border-radius: 14px; box-shadow: 0 3px 0 rgba(0,0,0,.55), 0 0 0 2px #0b1220; }
.vel svg { width: 70%; height: 80%; margin: 4% auto 0; }
#barra { position: absolute; border-radius: 22px; background: #111827;
  box-shadow: 0 0 0 3px #1f2937 inset; }
#trilho { position: absolute; left: 50%; width: 6px; margin-left: -3px; top: 34px; bottom: 34px;
  background: #374151; border-radius: 3px; }
#pino { position: absolute; left: 6%; width: 88%; border-radius: 16px; background: #7c3aed;
  box-shadow: 0 4px 0 #4c1d95; color: #fff; font-weight: bold; text-align: center; }
#barra.arrastando #pino { background: #a78bfa; }
.ponta { position: absolute; left: 0; right: 0; text-align: center; color: #8b95a7; font-size: 12px;
  font-weight: bold; letter-spacing: 1px; }
#ponta-ini { top: 10px; }
#ponta-fim { bottom: 10px; }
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
<button class="b vel" id="devagar" data-k="devagar" aria-label="Rolagem mais devagar">
  <svg viewBox="0 0 32 20" fill="none" stroke="#ffffff" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round">
    <path d="M4 17 A12 12 0 0 1 28 17"/>
    <path d="M16 17 L8 9"/>
    <circle cx="16" cy="17" r="1.8" fill="#ffffff"/>
  </svg>
</button>
<button class="b vel" id="rapido" data-k="rapido" aria-label="Rolagem mais rapida">
  <svg viewBox="0 0 32 20" fill="none" stroke="#ffffff" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round">
    <path d="M4 17 A12 12 0 0 1 28 17"/>
    <path d="M16 17 L24 9"/>
    <circle cx="16" cy="17" r="1.8" fill="#ffffff"/>
  </svg>
</button>
<div id="micro"></div>
<button class="b mini" id="metronomo" data-k="metronomo" aria-label="Metronomo">
  <svg viewBox="0 0 24 24" fill="none" stroke="#ffffff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
    <path d="M9 3 H15 L19 21 H5 Z"/>
    <path d="M12 17 L17 6"/>
    <path d="M7 16 H17"/>
  </svg>
</button>
<button class="b mini" id="vs" data-k="vs" aria-label="VS">
  <svg viewBox="0 0 24 24" fill="none" stroke="#ffffff" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
    <path d="M4 16 V12 C4 7.6 7.6 4 12 4 C16.4 4 20 7.6 20 12 V16"/>
    <path d="M4 14 H7 V20 H5 C4.4 20 4 19.6 4 19 Z"/>
    <path d="M20 14 H17 V20 H19 C19.6 20 20 19.6 20 19 Z"/>
  </svg>
</button>
<button class="b mini" id="baquetas" data-k="baquetas" aria-label="Baquetas">
  <svg viewBox="0 0 24 24" fill="none" stroke="#ffffff" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
    <path d="M5 5 L19 20"/>
    <path d="M19 5 L5 20"/>
    <circle cx="4.5" cy="4.5" r="1.6" fill="#ffffff"/>
    <circle cx="19.5" cy="4.5" r="1.6" fill="#ffffff"/>
  </svg>
</button>
<div id="barra" aria-label="Arraste para pular na letra">
  <div class="ponta" id="ponta-ini">IN&Iacute;CIO</div>
  <div id="trilho"></div>
  <div id="pino">0%</div>
  <div class="ponta" id="ponta-fim">FIM</div>
</div>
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
    var m = 8;
    var bw = Math.max(54, Math.round(L * 0.17));       // barra na direita
    var sw = Math.min(72, Math.max(46, Math.round(L * 0.14))); // micro botoes na esquerda
    var area = L - bw - sw - 4 * m;                     // espaco do direcional e dos botoes
    var cx = 2 * m + sw + area / 2;
    // dois botoes pequenos no topo: rolagem mais devagar e mais rapida
    var hv = Math.max(36, Math.min(48, Math.round(A * 0.06)));
    var wv = Math.min(84, Math.round(area * 0.42));
    px(document.getElementById('devagar'), cx - 6 - wv, 40, wv, hv);
    px(document.getElementById('rapido'), cx + 6, 40, wv, hv);
    var base = 40 + hv + 10;
    var r = Math.min(area * 0.33, A * 0.17);
    var d = Math.min(area * 0.98, A * 0.56, A - base - r - 64);
    var topo = base + Math.max(0, (A * 0.62 - d - base) / 2);
    px(document.getElementById('dpad'), cx - d / 2, topo, d, d);
    document.getElementById('ok').style.fontSize = Math.round(d * 0.12) + 'px';
    var y = topo + d + Math.max(16, (A - topo - d - r - 34) / 2);
    var xs = cx - r - area * 0.06, xr = cx + area * 0.06;
    px(document.getElementById('sair'), xs, y, r, r);
    px(document.getElementById('rolagem'), xr, y, r, r);
    px(document.getElementById('leg-sair'), xs - 20, y + r + 8, r + 40, 20);
    px(document.getElementById('leg-rolagem'), xr - 20, y + r + 8, r + 40, 20);
    var barraTopo = 40, barraFim = Math.min(A - m, y + r + 30);
    px(barra, L - bw - m, barraTopo, bw, barraFim - barraTopo);
    // micro botoes: metronomo, VS e baquetas, um embaixo do outro
    var alt = barraFim - barraTopo;
    px(document.getElementById('micro'), m, barraTopo, sw, alt);
    var s = Math.min(sw - 8, Math.round((alt - 16) / 3.6));
    var folga = (alt - 3 * s) / 4;
    var ids = ['metronomo', 'vs', 'baquetas'];
    for (var j = 0; j < 3; j++) px(document.getElementById(ids[j]), m + (sw - s) / 2, barraTopo + folga + j * (s + folga), s, s);
    alturaPino = Math.round(Math.max(40, bw * 0.75));
    pino.style.height = alturaPino + 'px';
    pino.style.lineHeight = alturaPino + 'px';
    pino.style.fontSize = Math.round(Math.max(13, bw * 0.26)) + 'px';
    poePino(posicao);
  }

  // ----- barra: arraste para pular na letra (0 = inicio, 100 = fim) -----
  var barra = document.getElementById('barra');
  var pino = document.getElementById('pino');
  var alturaPino = 50, posicao = 0, enviada = -1, ultimoEnvio = 0, esperaEnvio = null;
  var MARGEM = 34; // espaco do INICIO e do FIM
  function poePino(p) {
    var curso = barra.offsetHeight - 2 * MARGEM - alturaPino;
    if (curso < 0) curso = 0;
    pino.style.top = Math.round(MARGEM + curso * p / 100) + 'px';
    pino.innerHTML = p + '%';
  }
  function posicaoDoDedo(yTela) {
    var caixa = barra.getBoundingClientRect();
    var curso = caixa.height - 2 * MARGEM - alturaPino;
    if (curso <= 0) return 0;
    var p = Math.round((yTela - caixa.top - MARGEM - alturaPino / 2) / curso * 100);
    return p < 0 ? 0 : (p > 100 ? 100 : p);
  }
  function enviarPosicao(p) {
    if (p === enviada) return;
    enviada = p; ultimoEnvio = new Date().getTime();
    var xhr = new XMLHttpRequest();
    xhr.open('POST', '/posicao', true);
    xhr.setRequestHeader('Content-Type', 'application/x-www-form-urlencoded');
    xhr.timeout = 3000;
    xhr.onreadystatechange = function () {
      if (xhr.readyState !== 4) return;
      ponto.className = xhr.status === 200 ? '' : 'erro';
    };
    xhr.send('p=' + p);
  }
  // Enquanto arrasta, manda no maximo 4 vezes por segundo; ao soltar, manda o ponto final
  function moveBarra(yTela) {
    posicao = posicaoDoDedo(yTela);
    poePino(posicao);
    var agora = new Date().getTime();
    clearTimeout(esperaEnvio);
    if (agora - ultimoEnvio >= 250) enviarPosicao(posicao);
    else esperaEnvio = setTimeout(function () { enviarPosicao(posicao); }, 250 - (agora - ultimoEnvio));
  }
  function soltaBarra() {
    clearTimeout(esperaEnvio);
    barra.className = '';
    enviarPosicao(posicao);
  }
  function dedoY(e) {
    var t = (e.touches && e.touches.length) ? e.touches[0] : (e.changedTouches && e.changedTouches.length ? e.changedTouches[0] : e);
    return t.clientY;
  }
  var mouseApertado = false;
  barra.addEventListener('touchstart', function (e) { e.preventDefault(); barra.className = 'arrastando'; enviada = -1; moveBarra(dedoY(e)); }, false);
  barra.addEventListener('touchmove', function (e) { e.preventDefault(); moveBarra(dedoY(e)); }, false);
  barra.addEventListener('touchend', function (e) { e.preventDefault(); soltaBarra(); }, false);
  barra.addEventListener('touchcancel', function () { soltaBarra(); }, false);
  barra.addEventListener('mousedown', function (e) { e.preventDefault(); mouseApertado = true; barra.className = 'arrastando'; enviada = -1; moveBarra(e.clientY); }, false);
  document.addEventListener('mousemove', function (e) { if (mouseApertado) moveBarra(e.clientY); }, false);
  document.addEventListener('mouseup', function () { if (mouseApertado) { mouseApertado = false; soltaBarra(); } }, false);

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
    var k = el.getAttribute('data-k');
    if (k === 'sair') { posicao = 0; enviada = -1; poePino(0); } // a proxima musica comeca no inicio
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


TRAVA = threading.Lock()  # um toque de cada vez, para as teclas não se misturarem


def apertar(*teclas):
    try:
        with TRAVA:
            subprocess.run(["xdotool", "key"] + list(teclas), check=True, timeout=3)
        return True
    except (OSError, subprocess.SubprocessError) as e:
        print("Não consegui apertar a tecla %s: %s" % (" ".join(teclas), e), flush=True)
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
        elif caminho == "/ping":
            # o app Android usa para achar este PC na rede
            self.responder(200, json.dumps(apresentacao(self.server.server_address[1])), "application/json")
        elif caminho == "/manifest.json":
            self.responder(200, json.dumps(MANIFEST), "application/manifest+json")
        else:
            self.responder(404, "não encontrado", "text/plain; charset=utf-8")

    def ler_campo(self, campo):
        try:
            tamanho = min(int(self.headers.get("Content-Length") or 0), 100)
        except ValueError:
            tamanho = 0
        corpo = self.rfile.read(tamanho).decode("utf-8", "ignore")
        return (parse_qs(corpo).get(campo) or [""])[0]

    def do_POST(self):
        caminho = self.path.split("?", 1)[0]
        if caminho == "/posicao":
            valor = self.ler_campo("p")
            if not re.match(r"^[0-9]{1,3}$", valor) or int(valor) > 100:
                self.responder(400, "posição inválida", "text/plain; charset=utf-8")
                return
            digitos = "%03d" % int(valor)
            if apertar("p", digitos[0], digitos[1], digitos[2]):
                print("BARRA  ->  %d%% da letra" % int(valor), flush=True)
                self.responder(200, "ok", "text/plain; charset=utf-8")
            else:
                self.responder(500, "erro", "text/plain; charset=utf-8")
            return
        if caminho != "/tecla":
            self.responder(404, "não encontrado", "text/plain; charset=utf-8")
            return
        nome = self.ler_campo("k")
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


def apresentacao(porta):
    """Quem é este PC, para o app mostrar na lista."""
    return {"app": "bluevox-controle", "nome": socket.gethostname(), "porta": porta, "versao": VERSAO}


def responder_buscas(porta_http):
    """Responde ao app Android que procura o controle na rede (só lê "BLUEVOX?" e responde quem é)."""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        sock.bind(("0.0.0.0", PORTA_BUSCA))
    except OSError as e:
        print("Aviso: o app não vai achar este PC pela porta %d (%s), mas acha pela busca na porta %d." % (PORTA_BUSCA, e, porta_http), flush=True)
        return
    resposta = json.dumps(apresentacao(porta_http)).encode("utf-8")
    while True:
        try:
            dados, origem = sock.recvfrom(64)
            if dados.strip() == b"BLUEVOX?":
                sock.sendto(resposta, origem)
        except OSError:
            pass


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
    threading.Thread(target=responder_buscas, args=(porta,), daemon=True).start()
    print("Controle remoto BlueVox %s ligado." % VERSAO, flush=True)
    print("No celular (mesma Wi-Fi), abra o app Controle BlueVox ou o endereço:  http://%s:%d" % (ip_da_rede(), porta), flush=True)
    print("Deixe a página do BlueVox na frente na tela. Para desligar: Ctrl+C", flush=True)
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        print("\nControle desligado.")


if __name__ == "__main__":
    main()
