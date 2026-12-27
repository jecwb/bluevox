const VERSION = 'bluevox-v2.11.5'; // mesma versão do rodapé e do CHANGELOG.md
// Os VS ficam num cache próprio, que não é apagado quando a versão muda
const CACHE_VS = 'bluevox-vs';
const CACHE_SHELL = 'bluevox-shell'; // cópia feita pelo botão "Preparar para o show"
const MANTER = [VERSION, CACHE_VS, CACHE_SHELL];
const SHELL = ['./', 'index.html', 'senha.js', 'manifest.json', 'icon-192.png', 'icon-512.png', 'repertorio.xml'];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(VERSION).then(c => c.addAll(SHELL)).then(() => self.skipWaiting()));
});

self.addEventListener('activate', e => {
  e.waitUntil(
    caches.keys()
      .then(keys => Promise.all(keys.filter(k => !MANTER.includes(k)).map(k => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

// Áudio (VS): cache-first, com suporte a Range (necessário para tocar/seek offline)
async function audio(req) {
  const cache = await caches.open(CACHE_VS);
  // "Preparar para o show" pede a versão nova do arquivo (cache: 'reload')
  if (req.cache === 'reload') {
    try {
      const net = await fetch(req.url, { cache: 'reload' });
      if (net.ok) await cache.put(req.url, net.clone());
      if (net.ok || net.status === 404) return net;
    } catch (e) { /* sem internet: usa o que já está guardado */ }
  }
  let res = await cache.match(req.url);
  if (!res) {
    // VS guardado pela versão anterior do app: passa para o cache próprio
    const antigo = await caches.match(req.url);
    if (antigo) { await cache.put(req.url, antigo.clone()); res = antigo; }
  }
  if (!res) {
    const net = await fetch(req.url);
    if (net.ok) cache.put(req.url, net.clone());
    res = net;
  }
  const range = req.headers.get('range');
  if (!range || res.status === 206) return res;
  const buf = await res.arrayBuffer();
  const [, a, b] = /bytes=(\d*)-(\d*)/.exec(range);
  const start = a ? +a : 0, end = b ? +b : buf.byteLength - 1;
  return new Response(buf.slice(start, end + 1), {
    status: 206,
    headers: {
      'Content-Type': res.headers.get('Content-Type') || 'audio/mpeg',
      'Content-Range': `bytes ${start}-${end}/${buf.byteLength}`,
      'Content-Length': end - start + 1
    }
  });
}

// Demais arquivos: rede primeiro (sempre pega a versão nova), cache como reserva offline
self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET' || new URL(req.url).origin !== location.origin) return;
  if (/\.mp3$/i.test(req.url)) return e.respondWith(audio(req));
  e.respondWith(
    fetch(req)
      .then(res => { const copy = res.clone(); caches.open(VERSION).then(c => c.put(req, copy)); return res; })
      .catch(() => caches.match(req).then(r => r || caches.match('index.html')))
  );
});
