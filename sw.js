// はなまる先生 学習アプリ：オフライン対応
// 画面はキャッシュを先に使って裏で更新。問題データは通信を先に使い、つながらないときだけキャッシュ。
const VER = "hnm-v8";
const SHELL = ["./", "./index.html", "./manifest.webmanifest", "./owl.webp", "./owl-96.webp", "./owl-face-96.png", "./owl-face.png",
  "./icons/icon-192.png", "./icons/icon-512.png", "./icons/apple-touch-icon.png", "./icons/favicon-32.png"];
self.addEventListener("install", e => e.waitUntil(caches.open(VER).then(c => c.addAll(SHELL)).then(() => self.skipWaiting())));
self.addEventListener("activate", e => e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== VER).map(k => caches.delete(k)))).then(() => self.clients.claim())));
const put = (req, res) => { if (res && res.ok) { const c = res.clone(); caches.open(VER).then(x => x.put(req, c)); } return res; };
self.addEventListener("fetch", e => {
  const req = e.request; if (req.method !== "GET") return;
  const url = new URL(req.url), same = url.origin === location.origin, font = /fonts\.(googleapis|gstatic)\.com$/.test(url.hostname);
  if (!same && !font) return;
  if (same && url.pathname.includes("/audio/")) return; // 音声は途中から読む（Range）ので、ブラウザにそのまま任せる
  if (same && url.pathname.includes("/data/")) {
    e.respondWith(fetch(req, { cache: "no-cache" }).then(r => put(req, r)).catch(() => caches.match(req, { ignoreSearch: true })));
    return;
  }
  e.respondWith(caches.match(req, { ignoreSearch: req.mode === "navigate" }).then(hit => {
    const net = fetch(req).then(r => put(req, r)).catch(() => hit);
    return hit || net;
  }));
});
