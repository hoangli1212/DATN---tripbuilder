// BAN DO NGOAI TUYEN (22/11/2026): tep PMTiles theo vung (xu_ly/tao_ban_do_ngoai_tuyen.py - ban do vector OpenStreetMap
// cat tu ban dung Protomaps) -> nguoi dung bam "Tai" -> luu CA TEP vao Cache Storage cua trinh duyet -> mat song: ve ban
// do tu tep da luu bang protomaps-leaflet (github.com/protomaps/protomaps-leaflet, BSD-3) + pmtiles (FileSource).
// Khong tai hang loat o ban do OSM (chinh sach tile.openstreetmap.org) - tep nay do may chu cua app phuc vu.
import { api } from "./api.js";

const KHO = "ban-do-ngoai-tuyen-v1";
const duong = (vung) => `/ban_do_ngoai_tuyen/${vung}.pmtiles`;
let _dm = null;

// {vung: {vung, ten, khung, kich_thuoc, ngay_tao, url, nguon}}
export const danhMuc = () => (_dm ||= api.banDoNgoaiTuyen()
  .then((r) => Object.fromEntries((r.ds || []).map((x) => [x.vung, x])))
  .catch(() => ({})));

export async function daLuu(vung) {
  try {
    return !!(await (await caches.open(KHO)).match(duong(vung)));
  } catch {
    return false;                                 // khong co Cache Storage (che do rieng tu / http)
  }
}

// tai ca tep (khong Range) -> Cache Storage; tien_do(0..1)
export async function taiVe(x, tien_do) {
  const r = await fetch(duong(x.vung), { cache: "no-store" });
  if (!r.ok) throw new Error(`Không tải được bản đồ (HTTP ${r.status})`);
  const tong = Number(r.headers.get("content-length")) || x.kich_thuoc || 1;
  const doc = r.body.getReader();
  const phan = [];
  let da = 0;
  for (;;) {
    const { done, value } = await doc.read();
    if (done) break;
    phan.push(value);
    da += value.length;
    tien_do?.(Math.min(1, da / tong));
  }
  const blob = new Blob(phan, { type: "application/octet-stream" });
  await (await caches.open(KHO)).put(duong(x.vung), new Response(blob, {
    headers: { "Content-Type": "application/octet-stream", "Content-Length": String(blob.size) } }));
  return blob.size;
}

export async function xoaBanDo(vung) {
  try {
    await (await caches.open(KHO)).delete(duong(vung));
  } catch {
    /* bo qua */
  }
}

// -> lop Leaflet ve tu tep DA LUU (null neu chua luu)
export async function lopNgoaiTuyen(vung) {
  const r = await (await caches.open(KHO)).match(duong(vung));
  if (!r) return null;
  const blob = await r.blob();
  const [{ PMTiles, FileSource }, { leafletLayer }] = await Promise.all([import("pmtiles"), import("protomaps-leaflet")]);
  const pm = new PMTiles(new FileSource(new File([blob], `${vung}.pmtiles`)));
  return leafletLayer({ url: pm, flavor: "light", lang: "vi", maxDataZoom: 14, maxZoom: 18,
    attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> · Protomaps' });
}
