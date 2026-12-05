// 🗳️ BINH CHON NGAY DI (24/11/2026; WhenAvailable, Wanderlog polls): CHU LICH de xuat <= 6 ngay di (tab Chia se); BAN DONG
// HANH mo link chia se, nhap ten, bam ✅ di duoc / ❌ khong cho tung ngay (khong can tai khoan). Ngay nhieu nguoi di duoc
// nhat duoc danh dau ⭐. Ten nguoi binh chon chi chu lich va nguoi co link thay.
import { useEffect, useState } from "react";
import { dd, tk } from "./api.js";
import { ngayVN } from "./dinh_dang.js";
import { tt as _t } from "./giao_dien.jsx";
import { BT } from "./bieu_tuong.jsx";

const THU = ["CN", "T2", "T3", "T4", "T5", "T6", "T7"];
const nhanNgay = (iso) => `${THU[new Date(`${iso}T00:00:00`).getDay()]} ${ngayVN(iso)}`;

function KetQua({ ds }) {
  return (
    <ul className="bcn-ds">
      {ds.map((x) => (
        <li key={x.ngay} className={x.nhieu_nhat ? "nhieu-nhat" : ""}>
          <b>{x.nhieu_nhat ? "⭐ " : ""}{nhanNgay(x.ngay)}</b>
          <span className="nho"><BT e="✅" /> {x.so_co}{x.co.length ? ` (${x.co.join(", ")})` : ""}{x.khong.length ? <> · <BT e="❌" /> {x.khong.join(", ")}</> : ""}</span>
        </li>
      ))}
    </ul>
  );
}

// chu lich: dat / sua cac ngay de xuat + xem ket qua
export function DeXuatNgay({ id, bao }) {
  const [ds, datDs] = useState(null);
  const [moi, datMoi] = useState("");
  useEffect(() => {
    tk.ngayDeXuat(id).then((r) => datDs(r.ds)).catch(() => datDs([]));
  }, [id]);
  async function luu(ngay) {
    try {
      datDs((await tk.datNgayDeXuat(id, ngay)).ds);
    } catch (e) {
      bao(e.message, "loi");
    }
  }
  if (!ds) return null;
  const hn = new Date();
  const min = `${hn.getFullYear()}-${String(hn.getMonth() + 1).padStart(2, "0")}-${String(hn.getDate()).padStart(2, "0")}`;
  return (
    <section className="bcn">
      <h4>{_t("Hỏi nhóm chọn ngày đi")}</h4>
      <p className="nho">{_t("Đề xuất tối đa 6 ngày bắt đầu – bạn đồng hành mở link chia sẻ, nhập tên và chọn ngày đi được.")}</p>
      <div className="hang-nut">
        <input className="o-nhap" type="date" min={min} value={moi} onChange={(e) => datMoi(e.target.value)} aria-label={_t("Ngày đề xuất")} />
        <button className="nut nut-nho nut-chinh" disabled={!moi || ds.length >= 6 || ds.some((x) => x.ngay === moi)}
                onClick={() => (luu([...ds.map((x) => x.ngay), moi]), datMoi(""))}><BT e="➕" /> {_t("Thêm ngày")}</button>
      </div>
      {ds.length > 0 && (
        <>
          <KetQua ds={ds} />
          <div className="dd-nut">
            {ds.map((x) => (
              <button key={x.ngay} className="nut nut-nho nut-trong" onClick={() => luu(ds.filter((y) => y.ngay !== x.ngay).map((y) => y.ngay))}>
                <BT e="✕" /> {nhanNgay(x.ngay)}
              </button>
            ))}
          </div>
        </>
      )}
    </section>
  );
}

// ban dong hanh (trang /chia-se/<ma>): bam di duoc / khong
export function BauNgay({ ma, ds, ten, ma_khach, onDoi, bao }) {
  if (!ds?.length) return null;
  async function bau(ngay, co) {
    const t = (ten || "").trim();
    if (!t) return bao(_t("Nhập tên của bạn ở ô phía trên để bình chọn"), "loi");
    try {
      onDoi((await dd.binhChonNgay(ma, { ma_khach, ten: t, ngay, co })).ds, t);
    } catch (e) {
      bao(e.message, "loi");
    }
    return undefined;
  }
  return (
    <section className="hop-tt bcn bcn-khach">
      <b><BT e="🗳" /> {_t("Bạn đi được ngày nào?")}</b>
      <ul className="bcn-ds">
        {ds.map((x) => (
          <li key={x.ngay} className={x.nhieu_nhat ? "nhieu-nhat" : ""}>
            <b>{x.nhieu_nhat ? "⭐ " : ""}{nhanNgay(x.ngay)}</b>
            <span className="dd-nut">
              <button className={`nut nut-nho ${x.cua_toi === 1 ? "nut-chinh" : "nut-vien"}`} aria-pressed={x.cua_toi === 1}
                      onClick={() => bau(x.ngay, x.cua_toi === 1 ? -1 : 1)}><BT e="✅" /> {_t("Đi được")} ({x.so_co})</button>
              <button className={`nut nut-nho ${x.cua_toi === 0 ? "nut-chinh" : "nut-vien"}`} aria-pressed={x.cua_toi === 0}
                      onClick={() => bau(x.ngay, x.cua_toi === 0 ? -1 : 0)}><BT e="❌" /> {_t("Không")}</button>
            </span>
          </li>
        ))}
      </ul>
    </section>
  );
}
