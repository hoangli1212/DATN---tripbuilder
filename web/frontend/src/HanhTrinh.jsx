// 📊 HANH TRINH CUA TOI (22/11/2026; AdventureLog / Polarsteps): thong ke tu CAC LICH DA LUU co ngay di da qua (so chuyen,
// ngay, diem, vung x/32, ~km), 3 mien, nhom dia diem hay di, HUY HIEU co tien do, ban do noi da den (Leaflet + OSM).
// App khong biet nguoi dung co di that hay khong -> ghi ro "theo lich da luu"; tuy chon tinh ca lich sap toi.
import { useEffect, useRef, useState } from "react";
import L from "leaflet";
import { tk } from "./api.js";
import { ngayVN } from "./dinh_dang.js";
import { tt as _t } from "./giao_dien.jsx";
import { useChiTiet } from "./ChiTietDiaDiem.jsx";
import { BT, bt } from "./bieu_tuong.jsx";

const mauCss = (ten, mac_dinh) => {
  try {
    return getComputedStyle(document.documentElement).getPropertyValue(ten).trim() || mac_dinh;
  } catch {
    return mac_dinh;
  }
};
const so = (x) => Number(x || 0).toLocaleString("vi-VN");
const TRANG_THAI = { da_di: "đã đi", dang_di: "đang đi", sap_di: "sắp đi", chua_dat_ngay: "chưa đặt ngày" };

function BanDoHanhTrinh({ diem, vung }) {
  const o = useRef(null);
  const ct = useRef(null);
  ct.current = useChiTiet();                         // ref: mo hop chi tiet khong lam ve lai ban do
  useEffect(() => {
    if (!o.current) return undefined;
    const m = L.map(o.current, { scrollWheelZoom: false, attributionControl: true });
    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
      maxZoom: 18, attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>',
    }).addTo(m);
    const mau = mauCss("--chinh", "#0a4c99");
    const nen = mauCss("--mat", "#ffffff");
    const toa = [];
    for (const v of vung) {
      if (v.lat == null) continue;
      L.circleMarker([v.lat, v.lon], { radius: 12, color: mau, weight: 2, fillColor: mau, fillOpacity: 0.12 })
        .bindTooltip(`${v.ten} · ${v.so_chuyen} ${_t("chuyến")} · ${v.so_ngay} ${_t("ngày")}`).addTo(m);
      toa.push([v.lat, v.lon]);
    }
    for (const x of diem) {
      const c = L.circleMarker([x.lat, x.lon], { radius: 5, color: nen, weight: 2, fillColor: mau, fillOpacity: 1 })
        .bindTooltip(x.so_lan > 1 ? `${x.ten} (×${x.so_lan})` : x.ten).addTo(m);
      if (x.ma != null) c.on("click", () => ct.current?.moChiTiet(x.ma));
      toa.push([x.lat, x.lon]);
    }
    if (toa.length) m.fitBounds(L.latLngBounds(toa).pad(0.15), { maxZoom: 11 });
    else m.setView([16.0, 106.5], 5);
    return () => m.remove();
  }, [diem, vung]);
  return <div ref={o} className="ban-do ht-ban-do" role="img" aria-label={_t("Bản đồ nơi đã đến")} />;
}

export default function HanhTrinh({ bao }) {
  const [tat_ca, datTatCa] = useState(false);
  const [d, datD] = useState(null);
  useEffect(() => {
    datD(null);
    tk.hanhTrinh(tat_ca).then(datD).catch((e) => bao(e.message, "loi"));
  }, [tat_ca, bao]);
  if (!d) return <div className="the khung-cho" style={{ height: 240 }} />;
  const dat = d.huy_hieu.filter((x) => x.dat).length;
  const nhom_max = Math.max(1, ...d.nhom.map((x) => x.so));
  return (
    <div className="hanh-trinh">
      <div className="ht-dau">
        <p className="nho">{_t(d.ghi_chu)}</p>
        <label className="nho">
          <input type="checkbox" checked={tat_ca} onChange={(e) => datTatCa(e.target.checked)} />{" "}
          {_t("Tính cả lịch sắp tới / chưa đặt ngày")}{d.sap_toi ? ` (${d.sap_toi})` : ""}
        </label>
      </div>
      {d.so_chuyen === 0 ? (
        <div className="hop-trong">
          <p>{tat_ca ? _t("Bạn chưa lưu lịch nào.") : _t("Chưa có chuyến nào đã qua ngày đi.")}</p>
          <p className="nho">
            {d.sap_toi && !tat_ca ? _t("Bật “Tính cả lịch sắp tới” để xem trước hành trình của các lịch đã lưu.")
              : bt(_t("Lập lịch rồi bấm “💾 Lưu vào tài khoản” – sau chuyến đi, hành trình và huy hiệu hiện ở đây."))}
          </p>
        </div>
      ) : (
        <>
          <div className="ht-so" role="list">
            {[[d.so_chuyen, "chuyến đi"], [d.so_ngay, "ngày trên đường"], [d.so_diem, "điểm đã ghé"],
              [`${d.so_vung}/${d.tong_vung}`, "vùng du lịch"], [`~${so(d.km)}`, "km (ước lượng)"]].map(([x, t]) => (
              <div key={t} className="ht-o" role="listitem"><b>{x}</b><span className="nho">{_t(t)}</span></div>
            ))}
          </div>
          <section className="ht-mien">
            {d.mien.map((m) => (
              <div key={m.ma} className={`the ht-mien-o ${m.da_den ? "da-den" : ""}`}>
                <b><BT e={m.da_den ? "✅" : "⬜"} /> {_t(m.ten)}</b>
                <span className="nho">{m.vung.length ? m.vung.join(", ") : _t("chưa đến")}</span>
              </div>
            ))}
          </section>
          <BanDoHanhTrinh diem={d.diem} vung={d.vung} />
          {d.nhom.length > 0 && (
            <section className="ht-nhom">
              <h3>{_t("Bạn hay ghé")}</h3>
              <ul>
                {d.nhom.map((x) => (
                  <li key={x.ten}>
                    <span className="ht-nhom-ten">{_t(x.ten)}</span>
                    <span className="ht-thanh" aria-hidden="true"><span style={{ width: `${(x.so / nhom_max) * 100}%` }} /></span>
                    <b>{x.so}</b>
                  </li>
                ))}
              </ul>
            </section>
          )}
        </>
      )}
      <section className="ht-huy-hieu">
        <h3>{_t("Huy hiệu")} <span className="nho">{dat}/{d.huy_hieu.length}</span></h3>
        <div className="ht-hh-luoi">
          {d.huy_hieu.map((x) => (
            <div key={x.ma} className={`ht-hh ${x.dat ? "dat" : ""}`} title={_t(x.mo_ta)}>
              <span className="ht-hh-bt" aria-hidden="true"><BT e={x.bieu_tuong} /></span>
              <b>{_t(x.ten)}</b>
              <span className="nho">{_t(x.mo_ta)}</span>
              <span className="ht-thanh" role="progressbar" aria-valuemin={0} aria-valuemax={x.muc_tieu} aria-valuenow={x.tien_do}
                    aria-label={_t(x.ten)}>
                <span style={{ width: `${(x.tien_do / x.muc_tieu) * 100}%` }} />
              </span>
              <span className="nho">{x.dat ? `✓ ${_t("Đã đạt")}` : `${so(x.tien_do)}/${so(x.muc_tieu)}`}</span>
            </div>
          ))}
        </div>
      </section>
      {d.chuyen.length > 0 && (
        <section className="ht-chuyen">
          <h3>{_t("Các chuyến đã lưu")}</h3>
          <ul>
            {d.chuyen.map((x) => (
              <li key={x.id} className={x.tinh ? "" : "mo"}>
                <b>{x.ten}</b>{" "}
                <span className="nho">
                  {x.vung.join(" – ")}, {x.so_ngay} {_t("ngày")}, {x.ngay_bd ? ngayVN(x.ngay_bd) : "–"}{" "}
                  <span className={`chip ${x.trang_thai === "da_di" ? "chip-hop" : "chip-tt"}`}>{_t(TRANG_THAI[x.trang_thai])}</span>
                </span>
              </li>
            ))}
          </ul>
        </section>
      )}
    </div>
  );
}
