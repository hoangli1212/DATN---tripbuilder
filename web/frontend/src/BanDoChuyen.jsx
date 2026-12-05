// 🗺️ BAN DO CA CHUYEN (23/11/2026; Wanderlog "trip map"): moi diem tham quan cua moi ngay tren 1 ban do. Nhan dien NGAY
// bang SO tren cham (khong dua vao mau - tren ban do chi 3 mau dau cua bang mau phan biet duoc voi nguoi mu mau); chon 1
// ngay -> ngay do noi (mau nhan + duong lien), cac ngay khac mo; duong noi la duong thang (ghi ro, khong phai duong di).
import { useEffect, useRef, useState } from "react";
import L from "leaflet";
import { tt as _t } from "./giao_dien.jsx";
import { useChiTiet } from "./ChiTietDiaDiem.jsx";

const mauCss = (ten, md) => {
  try {
    return getComputedStyle(document.documentElement).getPropertyValue(ten).trim() || md;
  } catch {
    return md;
  }
};

export default function BanDoChuyen({ lich }) {
  const o = useRef(null);
  const ct = useRef(null);
  ct.current = useChiTiet();
  const [chon, datChon] = useState(null);              // null = tat ca ngay
  const ngay = (lich?.ngay || []).map((n) => ({
    so: n.so, ten_vung: n.ten_vung,
    diem: (n.muc || []).filter((m) => m.loai_nut === "dia_danh" && m.lat != null && m.lon != null),
  }));
  useEffect(() => {
    if (!o.current) return undefined;
    const m = L.map(o.current, { scrollWheelZoom: false });
    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
      maxZoom: 18, attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>',
    }).addTo(m);
    const nhan = mauCss("--chinh", "#0a4c99");
    const mo = mauCss("--chu-phu", "#5d6a74");
    const toa = [];
    for (const n of ngay) {
      const noi = chon == null || chon === n.so;
      const diem = n.diem.map((x) => [x.lat, x.lon]);
      if (diem.length > 1) {
        L.polyline(diem, { color: noi ? nhan : mo, weight: noi ? 3 : 2, opacity: noi ? 0.85 : 0.35, dashArray: "6 6" }).addTo(m);
      }
      n.diem.forEach((x, j) => {
        const ic = L.divIcon({ className: `bdc-cham ${noi ? "noi" : "mo"}`, html: `<span>${n.so}</span>`, iconSize: [24, 24] });
        const mk = L.marker([x.lat, x.lon], { icon: ic, zIndexOffset: noi ? 500 : 0, keyboard: true,
          title: `${_t("Ngày")} ${n.so} · ${j + 1}. ${x.ten}` })
          .bindTooltip(`${_t("Ngày")} ${n.so} · ${j + 1}. ${x.ten}`).addTo(m);
        if (x.ma != null) mk.on("click", () => ct.current?.moChiTiet(x.ma));
        if (noi) toa.push([x.lat, x.lon]);
      });
    }
    if (toa.length) m.fitBounds(L.latLngBounds(toa).pad(0.15), { maxZoom: 14 });
    else m.setView([16.0, 106.5], 5);
    return () => m.remove();
  }, [lich, chon]);                                    // eslint-disable-line react-hooks/exhaustive-deps
  const tong = ngay.reduce((s, n) => s + n.diem.length, 0);
  return (
    <section className="ban-do-chuyen">
      <div className="chon-nhanh" role="group" aria-label={_t("Chọn ngày trên bản đồ")}>
        <button className={`vien-tron ${chon == null ? "dang-chon" : ""}`} aria-pressed={chon == null} onClick={() => datChon(null)}>
          {_t("Cả chuyến")} ({tong})
        </button>
        {ngay.map((n) => (
          <button key={n.so} className={`vien-tron ${chon === n.so ? "dang-chon" : ""}`} aria-pressed={chon === n.so}
                  onClick={() => datChon(n.so)} disabled={!n.diem.length}>
            {_t("Ngày")} {n.so}{n.ten_vung && lich.tuyen?.length > 1 ? ` · ${n.ten_vung}` : ""}
          </button>
        ))}
      </div>
      <div ref={o} className="ban-do bdc-ban-do" role="img" aria-label={_t("Bản đồ các điểm của cả chuyến")} />
      <p className="nho">{_t("Số trên chấm = ngày của điểm đó; đường nét đứt nối các điểm theo thứ tự trong ngày (đường thẳng, không phải đường đi thật).")}</p>
    </section>
  );
}
