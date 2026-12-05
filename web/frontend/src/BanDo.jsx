// BAN DO MOT NGAY (Leaflet + OpenStreetMap): diem tham quan danh so, khach san / san bay la cham toi.
// 22/11/2026:
//  - DUONG DI THAT (OSRM; xe may + VALHALLA_URL -> Valhalla) qua /api/duong_di thay duong thang; dang tai / loi -> duong
//    net dut + ghi ro "không phải đường đi thật".
//  - nut "Vị trí của tôi" (leaflet.locatecontrol – github.com/domoritz/leaflet-locatecontrol, MIT): vi tri CHI o tren
//    trinh duyet, khong gui may chu.
//  - lop "Chỗ ở quanh khu ngủ" gom nhom (Leaflet.markercluster – github.com/Leaflet/Leaflet.markercluster, MIT), nap khi bam.
//  - "15 phút đi bộ quanh chỗ ngủ" (Valhalla isochrone) – chi hien khi may chu da cau hinh VALHALLA_URL.
//  - BAN DO NGOAI TUYEN (ban_do_ngoai_tuyen.js): vung co tep PMTiles -> "Tải bản đồ ngoại tuyến"; mat song -> tu chuyen.
import { useEffect, useRef, useState } from "react";
import L from "leaflet";
import { locate } from "leaflet.locatecontrol";
import "leaflet.locatecontrol/dist/L.Control.Locate.min.css";
import { api } from "./api.js";
import { tt as _t } from "./giao_dien.jsx";
import { danhMuc, daLuu, lopNgoaiTuyen, taiVe, xoaBanDo } from "./ban_do_ngoai_tuyen.js";
import { BT, bt, SVG_KHACH_SAN } from "./bieu_tuong.jsx";

let _dich_vu = null;                                          // /api/dich_vu_ban_do (hoi 1 lan)
const dichVu = () => (_dich_vu ||= api.dichVuBanDo().catch(() => ({})));

// noi dung popup dung DOM + textContent (ten cho o lay tu du lieu mo -> khong chen HTML)
function hopChoO(c) {
  const d = document.createElement("div");
  const b = document.createElement("b");
  b.textContent = c.ten;
  const p = document.createElement("div");
  p.className = "nho";
  p.textContent = [c.loai, c.hang + (c.dung_hang ? "" : ` (${_t("khác hạng bạn chọn")})`), `~${c.km} km`, c.dia_chi]
    .filter(Boolean).join(" · ");
  d.append(b, p);
  if (/^https:\/\/www\.google\.com\/maps\//.test(c.ban_do || "")) {
    const a = document.createElement("a");
    a.href = c.ban_do;
    a.target = "_blank";
    a.rel = "noopener noreferrer";
    a.textContent = _t("Mở Google Maps xem giá, đánh giá");
    d.append(a);
  }
  return d;
}

export default function BanDo({ muc, phuong_tien, vung, hang_ks }) {
  const o = useRef(null);
  const bd = useRef(null);
  const lop = useRef(null);                                   // diem + duong cua ngay dang xem
  const lop_them = useRef({});                                // cho o / vung di duoc (bat tat)
  const [duong, datDuong] = useState(null);                   // null = dang tai | {co, km, ...} | {loi}
  const [bat, datBat] = useState({});                         // {cho_o: so, vung: true}
  const [dv, datDv] = useState({});
  const [dang, datDang] = useState(null);
  const nen = useRef(null);                                   // lop o ban do OSM truc tuyen
  const lop_nt = useRef(null);                                // lop ban do ngoai tuyen dang hien
  const [nt, datNt] = useState(null);                         // muc danh muc ban do ngoai tuyen cua vung
  const [nt_luu, datNtLuu] = useState(false);
  const [nt_bat, datNtBat] = useState(false);
  const [nt_tai, datNtTai] = useState(null);                  // tien do tai 0..1

  useEffect(() => {
    if (!o.current) return undefined;
    const m = L.map(o.current, { scrollWheelZoom: false, attributionControl: true });
    nen.current = L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
      maxZoom: 18,
      attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>',
    }).addTo(m);
    lop.current = L.layerGroup().addTo(m);
    locate({
      position: "topleft", flyTo: true, showPopup: false, initialZoomLevel: 15,
      strings: { title: _t("Vị trí của tôi (chỉ hiện trên máy bạn, không gửi đi)") },
      locateOptions: { enableHighAccuracy: true, maxZoom: 16 },
    }).addTo(m);
    bd.current = m;
    dichVu().then(datDv);
    return () => m.remove();
  }, []);

  useEffect(() => {
    const m = bd.current;
    const g = lop.current;
    if (!m || !g) return undefined;
    g.clearLayers();
    Object.values(lop_them.current).forEach((l) => m.removeLayer(l));
    lop_them.current = {};
    datBat({});
    datDuong(null);
    const diem = muc.filter((x) => x.lat != null && x.lon != null);
    if (!diem.length) return undefined;
    const toa_do = diem.map((x) => [x.lat, x.lon]);
    const thang = L.polyline(toa_do, { color: "#0a4c99", weight: 3, opacity: 0.55, dashArray: "6 8" }).addTo(g);
    diem.forEach((x) => {
      const la_dd = x.loai_nut === "dia_danh";
      const icon = L.divIcon({
        className: "",
        html: `<div class="cham ${la_dd ? "cham-dd" : "cham-ks"}">${la_dd ? x.so : SVG_KHACH_SAN}</div>`,
        iconSize: [30, 30],
        iconAnchor: [15, 15],
      });
      L.marker([x.lat, x.lon], { icon }).addTo(g).bindTooltip(`${x.gio ? `${x.gio} ` : ""}${x.ten}`);
    });
    let huy = false;
    // 02/12/2026: KHONG hieu ung thu phong khi doi ngay + huy hen gio khi go ban do. Truoc day: doi ngay / roi trang trong
    // luc ban do dang thu phong hoac trong 50 ms cho invalidateSize -> Leaflet goi vao ban do da go ("_leaflet_pos").
    m.fitBounds(L.latLngBounds(toa_do).pad(0.18), { maxZoom: 15, animate: false });
    const hen = setTimeout(() => { if (!huy && m._mapPane) m.invalidateSize(); }, 50);
    if (toa_do.length >= 2) {
      api.duongDi(toa_do, phuong_tien).then((r) => {
        if (huy) return;
        if (!r?.co) {
          datDuong({ loi: r?.loi || "" });
          return;
        }
        g.removeLayer(thang);
        L.polyline(r.hinh, { color: "#0a4c99", weight: 4, opacity: 0.85 }).addTo(g);
        datDuong(r);
      }).catch(() => !huy && datDuong({ loi: "" }));
    } else datDuong({ loi: "" });
    return () => {
      huy = true;
      clearTimeout(hen);
    };
  }, [muc, phuong_tien]);

  // ---- ban do ngoai tuyen cua vung
  useEffect(() => {
    let huy = false;
    datNt(null);
    datNtLuu(false);
    if (!vung) return undefined;
    danhMuc().then((dm) => !huy && datNt(dm[vung] || null));
    daLuu(vung).then((c) => !huy && datNtLuu(c));
    return () => {
      huy = true;
    };
  }, [vung]);

  async function datNgoaiTuyen(bat_) {
    const m = bd.current;
    if (!m) return;
    if (lop_nt.current) {
      m.removeLayer(lop_nt.current);
      lop_nt.current = null;
    }
    if (bat_) {
      const l = await lopNgoaiTuyen(vung).catch(() => null);
      if (!l) return datNtBat(false);
      if (nen.current) m.removeLayer(nen.current);
      l.addTo(m);
      l.bringToBack?.();
      lop_nt.current = l;
    } else if (nen.current && !m.hasLayer(nen.current)) {
      nen.current.addTo(m).bringToBack();
    }
    datNtBat(bat_);
  }

  useEffect(() => {                                           // mat song + da luu -> tu chuyen sang ban do ngoai tuyen
    if (!nt_luu) return undefined;
    if (!navigator.onLine) datNgoaiTuyen(true);
    const mat = () => datNgoaiTuyen(true);
    window.addEventListener("offline", mat);
    return () => window.removeEventListener("offline", mat);
  }, [nt_luu]);                                               // eslint-disable-line react-hooks/exhaustive-deps

  async function taiNgoaiTuyen() {
    if (!nt) return;
    datNtTai(0);
    try {
      await taiVe(nt, datNtTai);
      datNtLuu(true);
    } catch {
      /* giu nguyen */
    } finally {
      datNtTai(null);
    }
  }

  // diem ngu dem nay = diem ket thuc cua ngay (khu khach san)
  const ket = [...muc].reverse().find((x) => (x.loai_nut === "ket_thuc" || x.loai_nut === "xuat_phat") && x.lat != null);

  function tat(k) {
    if (lop_them.current[k]) bd.current.removeLayer(lop_them.current[k]);
    delete lop_them.current[k];
    datBat((b) => ({ ...b, [k]: undefined }));
  }

  async function batChoO() {
    if (bat.cho_o != null) return tat("cho_o");
    if (!ket || !vung) return;
    datDang("cho_o");
    try {
      const [r] = await Promise.all([api.choOQuanh(vung, ket.lat, ket.lon, hang_ks), import("leaflet.markercluster"),
        import("leaflet.markercluster/dist/MarkerCluster.css"), import("leaflet.markercluster/dist/MarkerCluster.Default.css")]);
      const nhom = L.markerClusterGroup({ showCoverageOnHover: false, maxClusterRadius: 45 });
      (r.ds || []).forEach((c) => {
        const icon = L.divIcon({ className: "", html: `<div class="cham cham-cho-o${c.dung_hang ? "" : " khac-hang"}">${SVG_KHACH_SAN}</div>`,
          iconSize: [24, 24], iconAnchor: [12, 12] });
        nhom.addLayer(L.marker([c.lat, c.lon], { icon }).bindPopup(hopChoO(c)));
      });
      nhom.addTo(bd.current);
      lop_them.current.cho_o = nhom;
      datBat((b) => ({ ...b, cho_o: (r.ds || []).length }));
    } catch {
      /* giu ban do nhu cu */
    } finally {
      datDang(null);
    }
  }

  async function batVung() {
    if (bat.vung) return tat("vung");
    if (!ket) return;
    datDang("vung");
    try {
      const r = await api.vungDiDuoc(ket.lat, ket.lon, 15, "pedestrian");
      if (r?.co) {
        const v = L.polygon(r.vung, { color: "#6250d6", weight: 2, fillOpacity: 0.08 }).addTo(bd.current)
          .bindTooltip(_t("Đi bộ tối đa 15 phút từ chỗ ngủ (ước tính)"));
        lop_them.current.vung = v;
        datBat((b) => ({ ...b, vung: true }));
      }
    } catch {
      /* bo qua */
    } finally {
      datDang(null);
    }
  }

  return (
    <div className="ban-do-khung">
      <div ref={o} className="ban-do" />
      <div className="ban-do-duoi">
        <span className="nho">
          {bt(duong === null ? `⏳ ${_t("Đang tìm đường đi thật…")}`
            : duong.co ? `🛣️ ${_t("Đường đi thật")} ~${String(duong.km).replace(".", ",")} km, ${_t("khoảng")} ${duong.phut} ${_t("phút")} ${duong.che_do || ""} (${String(duong.nguon || "").replace(/ · /g, ", ")})`
              : `┄ ${_t("Đường nét đứt chỉ nối các điểm theo thứ tự, không phải đường đi thật.")}`)}
        </span>
        {ket && vung && (
          <button type="button" className={"nut nut-nho " + (bat.cho_o != null ? "nut-chinh" : "nut-vien")} onClick={batChoO}
                  disabled={dang === "cho_o"} aria-pressed={bat.cho_o != null}>
            <BT e="🏨" /> {_t("Chỗ ở quanh khu ngủ")}{bat.cho_o != null ? ` (${bat.cho_o})` : ""}
          </button>
        )}
        {nt && !nt_luu && (
          <button type="button" className="nut nut-nho nut-vien" onClick={taiNgoaiTuyen} disabled={nt_tai != null}
                  title={_t("Lưu bản đồ vùng này vào máy để xem khi mất sóng")}>
            <BT e="📥" /> {nt_tai != null ? `${_t("Đang tải")} ${Math.round(nt_tai * 100)}%`
              : `${_t("Tải bản đồ ngoại tuyến")} (${(nt.kich_thuoc / 1e6).toFixed(1).replace(".", ",")} MB)`}
          </button>
        )}
        {nt && nt_luu && (
          <>
            <button type="button" className={"nut nut-nho " + (nt_bat ? "nut-chinh" : "nut-vien")} aria-pressed={nt_bat}
                    onClick={() => datNgoaiTuyen(!nt_bat)} title={_t("Bản đồ đã lưu trên máy – dùng được khi mất sóng")}>
              <BT e="🗺" /> {_t("Bản đồ ngoại tuyến")}
            </button>
            <button type="button" className="nut nut-nho nut-trong" title={_t("Xóa bản đồ ngoại tuyến khỏi máy")}
                    aria-label={_t("Xóa bản đồ ngoại tuyến khỏi máy")}
                    onClick={async () => (await datNgoaiTuyen(false), await xoaBanDo(vung), datNtLuu(false))}><BT e="🗑" /></button>
          </>
        )}
        {ket && dv.vung_di_duoc && (
          <button type="button" className={"nut nut-nho " + (bat.vung ? "nut-chinh" : "nut-vien")} onClick={batVung}
                  disabled={dang === "vung"} aria-pressed={!!bat.vung}>
            <BT e="🚶" /> {_t("15 phút đi bộ")}
          </button>
        )}
      </div>
    </div>
  );
}
