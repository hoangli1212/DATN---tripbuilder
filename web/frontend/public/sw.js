// SERVICE WORKER (PWA): mo app va xem LICH DA LUU khi mat mang (Ha Giang, Con Dao...).
//  - trang (dieu huong): mang truoc, mat mang -> index.html da luu
//  - /assets/* (ten co ma bam): luu truoc
//  - API chi doc cua chuyen di (lich da luu, chi tieu, hanh ly, dat cho, chia se, thoi tiet): mang truoc, luu ban moi
//    nhat; mat mang -> ban da luu + header X-Ngoai-Tuyen
//  - o ban do OSM da xem: luu truoc (toi da TOI_DA_O o) - khong tai truoc hang loat (chinh sach OSM)
//  - dang xuat: trang gui {loai: "xoa_du_lieu"} -> xoa bo nho API (du lieu ca nhan)
//  - ban do ngoai tuyen (ban_do_ngoai_tuyen.js, 22/11/2026): bo nho "ban-do-ngoai-tuyen-*" do TRANG quan ly (nguoi dung
//    bam Tai / Xoa) -> khong xoa khi cap nhat service worker
const PB = "v1";
const KHUNG = `khung-${PB}`;
const API = `api-${PB}`;
const O_BD = `ban-do-${PB}`;
const TOI_DA_O = 400;
const API_LUU = [/^\/api\/tk\/lich(\/\d+(\/(tien_ich|chi_tieu|hanh_ly|dat_cho|binh_chon))?)?$/, /^\/api\/chia_se\/[\w-]+$/,
  /^\/api\/thoi_tiet\//, /^\/api\/khoi_tao$/, /^\/api\/tk\/toi$/];

self.addEventListener("install", (e) => {
  e.waitUntil(caches.open(KHUNG).then((c) => c.addAll(["/", "/manifest.webmanifest", "/icon-192.png"])).then(() => self.skipWaiting()));
});

self.addEventListener("activate", (e) => {
  e.waitUntil(caches.keys().then((ks) => Promise.all(ks.filter((k) => ![KHUNG, API, O_BD].includes(k) && !k.startsWith("ban-do-ngoai-tuyen")).map((k) => caches.delete(k))))
    .then(() => self.clients.claim()));
});

self.addEventListener("message", (e) => {
  if (e.data?.loai === "xoa_du_lieu") e.waitUntil(caches.delete(API));
});

async function mangTruoc(req, ten, danh_dau) {
  const c = await caches.open(ten);
  try {
    const r = await fetch(req);
    if (r.ok) c.put(req, r.clone());
    return r;
  } catch (loi) {
    const r = await c.match(req);
    if (!r) throw loi;
    if (!danh_dau) return r;
    const h = new Headers(r.headers);
    h.set("X-Ngoai-Tuyen", "1");
    return new Response(await r.blob(), { status: r.status, headers: h });
  }
}

async function luuTruoc(req, ten, toi_da) {
  const c = await caches.open(ten);
  const co = await c.match(req);
  if (co) return co;
  const r = await fetch(req);
  if (r.ok || r.type === "opaque") {
    await c.put(req, r.clone());
    if (toi_da) {
      const ks = await c.keys();
      for (const k of ks.slice(0, Math.max(0, ks.length - toi_da))) await c.delete(k);
    }
  }
  return r;
}

// THONG BAO DAY (22/11/2026, web/backend/thong_bao_day.py): may chu gui {tieu_de, noi_dung, url, the} -> hien thong bao;
// bam -> mo / chuyen toi trang cua app
self.addEventListener("push", (e) => {
  let d = {};
  try {
    d = e.data ? e.data.json() : {};
  } catch {
    d = { noi_dung: e.data ? e.data.text() : "" };
  }
  e.waitUntil(self.registration.showNotification(d.tieu_de || "Đi đâu đây", {
    body: d.noi_dung || "", icon: "/icon-192.png", badge: "/icon-192.png", tag: d.the || "tripbuilder", lang: "vi",
    data: { url: d.url || "/" },
  }));
});
self.addEventListener("notificationclick", (e) => {
  e.notification.close();
  const url = new URL(e.notification.data?.url || "/", self.location.origin).href;
  e.waitUntil(self.clients.matchAll({ type: "window", includeUncontrolled: true }).then((ds) => {
    const co = ds.find((c) => c.url.startsWith(self.location.origin));
    if (co) return (co.navigate ? co.navigate(url) : Promise.resolve()).then(() => co.focus());
    return self.clients.openWindow(url);
  }));
});

self.addEventListener("fetch", (e) => {
  const req = e.request;
  if (req.method !== "GET") return;
  const u = new URL(req.url);
  if (req.mode === "navigate") {
    e.respondWith(fetch(req).then((r) => {
      if (r.ok) caches.open(KHUNG).then((c) => c.put("/", r.clone()));
      return r;
    }).catch(() => caches.match("/")));
    return;
  }
  if (u.origin === self.location.origin) {
    if (u.pathname.startsWith("/assets/")) e.respondWith(luuTruoc(req, KHUNG));
    else if (API_LUU.some((m) => m.test(u.pathname))) e.respondWith(mangTruoc(req, API, true));
    return;
  }
  if (/(^|\.)tile\.openstreetmap\.org$/.test(u.hostname)) e.respondWith(luuTruoc(req, O_BD, TOI_DA_O));
});
