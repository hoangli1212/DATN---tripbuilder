// 🔎 TIM NHANH TOAN APP (25/11/2026; o tim "Ctrl+K" cua Wanderlog, Google Maps, Notion): go ten dia diem / vung o bat ky
// trang nao -> mo chi tiet dia diem hoac buoc chon diem cua vung o Kham pha. Phim tat: "/" hoac Ctrl+K; mui ten len / xuong
// + Enter de chon; Esc dong.
import { useEffect, useRef, useState } from "react";
import { api } from "./api.js";
import { HopThoai } from "./tai_khoan.jsx";
import { useChiTiet } from "./ChiTietDiaDiem.jsx";
import { tt as _t } from "./giao_dien.jsx";
import { phat } from "./su_kien.js";
import { BT } from "./bieu_tuong.jsx";

export const moTimNhanh = () => phat("tim-nhanh:mo", {});

function TimNhanh({ onDong, onDen }) {
  const ct = useChiTiet();
  const [q, datQ] = useState("");
  const [kq, datKq] = useState({ vung: [], dia_diem: [] });
  const [chon, datChon] = useState(0);
  const o = useRef(null);
  useEffect(() => {
    o.current?.focus();
  }, []);
  useEffect(() => {
    if (q.trim().length < 2) {
      datKq({ vung: [], dia_diem: [] });
      return undefined;
    }
    let huy = false;
    const h = setTimeout(() => {
      api.timNhanh(q.trim()).then((r) => !huy && (datKq(r), datChon(0))).catch(() => {});
    }, 200);
    return () => {
      huy = true;
      clearTimeout(h);
    };
  }, [q]);
  const ds = [...kq.vung.map((v) => ({ loai: "vung", ...v })), ...kq.dia_diem.map((d) => ({ loai: "dd", ...d }))];
  const mo = (x) => {
    onDong();
    if (x.loai === "vung") {
      onDen("kham_pha");
      setTimeout(() => phat("tro-ly:chon-vung", { ma: x.ma }), 50);
    } else {
      ct.moChiTiet(x.ma);
    }
  };
  const phim = (e) => {
    if (e.key === "ArrowDown") (e.preventDefault(), datChon((i) => Math.min(ds.length - 1, i + 1)));
    else if (e.key === "ArrowUp") (e.preventDefault(), datChon((i) => Math.max(0, i - 1)));
    else if (e.key === "Enter" && ds[chon]) (e.preventDefault(), mo(ds[chon]));
  };
  return (
    <HopThoai tieu_de={_t("🔎 Tìm nhanh")} onDong={onDong} rong={600} lop="tim">
      <div className="tn-o-khung">
        <BT e="🔎" />
        <input ref={o} className="tn-o" value={q} onChange={(e) => datQ(e.target.value)} onKeyDown={phim}
               placeholder={_t("Tên địa điểm hoặc vùng – vd Đại Nội, Hội An, chợ Bến Thành")} aria-label={_t("Tìm nhanh")}
               role="combobox" aria-expanded={ds.length > 0} aria-controls="tn-ds"
               aria-activedescendant={ds[chon] ? `tn-${chon}` : undefined} />
      </div>
      <ul id="tn-ds" className="tn-ds" role="listbox" aria-label={_t("Kết quả")}>
        {ds.map((x, i) => (
          <li key={x.loai + x.ma} id={`tn-${i}`} role="option" aria-selected={i === chon}
              className={(i === chon ? "dang-chon " : "") + (x.loai === "vung" ? "tn-vung" : "")}
              onMouseEnter={() => datChon(i)} onClick={() => mo(x)}>
            <span className="tn-bt" aria-hidden="true"><BT e={x.loai === "vung" ? "🧭" : x.bieu_tuong} /></span>
            <span className="tn-chu">
              <b>{x.ten}</b>
              <span className="nho">
                {x.loai === "vung" ? _t("vùng du lịch – chọn điểm muốn ghé") : `${_t(x.nhom)}, ${x.ten_vung}`}
              </span>
            </span>
          </li>
        ))}
      </ul>
      {q.trim().length >= 2 && !ds.length && <p className="nho tn-trong">{_t("Không tìm thấy – thử tên ngắn hơn hoặc không dấu.")}</p>}
      <p className="nho tn-meo">{_t("Mẹo: bấm / hoặc Ctrl+K ở bất kỳ trang nào để mở ô tìm; ↑ ↓ để chọn, Enter để mở.")}</p>
    </HopThoai>
  );
}

export function TimNhanhHost({ onDen }) {
  const [mo, datMo] = useState(false);
  useEffect(() => {
    const f = () => datMo(true);
    const phim = (e) => {
      const go = e.target?.closest?.("input, textarea, select, [contenteditable=true]");
      if ((e.key === "k" && (e.ctrlKey || e.metaKey)) || (e.key === "/" && !go && !e.ctrlKey && !e.metaKey && !e.altKey)) {
        e.preventDefault();
        datMo(true);
      }
    };
    window.addEventListener("tim-nhanh:mo", f);
    window.addEventListener("keydown", phim);
    return () => {
      window.removeEventListener("tim-nhanh:mo", f);
      window.removeEventListener("keydown", phim);
    };
  }, []);
  return mo ? <TimNhanh onDong={() => datMo(false)} onDen={onDen} /> : null;
}
