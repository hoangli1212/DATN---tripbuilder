// 📖 SO KY NIEM CHUYEN DI (25/11/2026; Polarsteps "Travel Book"): trang in duoc tu lich da luu + nhat ky + anh: bia (tuyen,
// ngay, so lieu), moi ngay: cac diem da ghe theo gio, ghi chu kem cam xuc va anh. "🖨️ In / Lưu PDF" dung hop in cua trinh
// duyet (Luu thanh PDF). Hien bang portal canh #root -> khi in chi in so (CSS @media print an phan con lai).
// 01/12/2026 (web/DESIGN.md "Sổ kỷ niệm"): bia = anh vung (cung anh bia lich trinh, may chu bo sung tuyen[].anh) + ten chuyen
// serif + MOT dong so lieu; moi ngay la mot chuong "Ngày 1, thứ tư 02/12"; diem da ghe = tuyen co gio (nhu dong thoi gian
// lich trinh); ghi chu: cam xuc nam o cot gio. Trang giay LUON sang (ban in), khung quanh theo che do sang / toi.
import { useEffect, useState } from "react";
import { createPortal } from "react-dom";
import { tk } from "./api.js";
import { congNgay, ngayVN } from "./dinh_dang.js";
import { tt as _t } from "./giao_dien.jsx";
import { BT } from "./bieu_tuong.jsx";
import { anhRong, tacGia } from "./thanh_phan.jsx";

function GhiChu({ x }) {
  return (
    <div className="skn-gc">
      <span className="skn-cx">{x.cam_xuc || ""}</span>
      <div>
        {x.ten_dd ? <p className="skn-gc-dd">{x.ten_dd}</p> : null}
        <p>{x.noi_dung}</p>
        {x.anh?.length > 0 && (
          <div className={`skn-anh skn-anh-${Math.min(x.anh.length, 3)}`}>
            {x.anh.map((a) => <img key={a.id} src={tk.linkAnh(a.id)} alt={x.ten_dd || _t("Ảnh nhật ký")} loading="eager" />)}
          </div>
        )}
      </div>
    </div>
  );
}

export default function SoKyNiem({ lich, ds, ten, onDong }) {
  const [anh_loi, datAnhLoi] = useState(false);
  useEffect(() => {
    document.body.classList.add("in-so-ky-niem");
    const phim = (e) => e.key === "Escape" && onDong();
    window.addEventListener("keydown", phim);
    return () => {
      document.body.classList.remove("in-so-ky-niem");
      window.removeEventListener("keydown", phim);
    };
  }, [onDong]);
  const ngay = lich?.ngay || [];
  const theo = {};
  (ds || []).forEach((x) => (theo[x.ngay] = theo[x.ngay] || []).push(x));
  const diem = ngay.flatMap((n) => (n.muc || []).filter((m) => m.loai_nut === "dia_danh"));
  const km = Math.round(ngay.reduce((s, n) => s + (n.muc || []).reduce((t, m) => t + Number(m.km || 0), 0)
    + Number(n.di_chuyen?.km || 0) + Number(n.ve_nha?.km || 0), 0));
  const so_anh = (ds || []).reduce((s, x) => s + (x.anh?.length || 0), 0);
  const ngay_cua = (i) => (lich?.ngay_bat_dau ? ngayVN(congNgay(lich.ngay_bat_dau, i)) : "");
  const ten_tuyen = (lich?.tuyen || []).map((t) => t.ten).join(" – ");
  const bia = (lich?.tuyen || []).find((t) => t.anh?.url)?.anh;
  const co_bia = bia && !anh_loi;
  return createPortal(
    <div className="so-ky-niem" role="dialog" aria-modal="true" aria-label={_t("Sổ kỷ niệm chuyến đi")}>
      <div className="skn-cong-cu">
        <button className="nut nut-chinh" onClick={() => window.print()}><BT e="🖨" /> {_t("In / Lưu PDF")}</button>
        <span className="nho">{_t("Trong hộp in, chọn “Lưu thành PDF” để giữ sổ trên máy.")}</span>
        <button className="nut nut-vien" onClick={onDong}><BT e="✕" /> {_t("Đóng")}</button>
      </div>
      <article className={"skn-trang" + (co_bia ? " co-bia" : "")}>
        <header className="skn-bia">
          {co_bia && (
            <figure className="skn-bia-anh">
              <img src={anhRong(bia.url, 1600)} alt={ten_tuyen} loading="eager" onError={() => datAnhLoi(true)} />
            </figure>
          )}
          <h1>{ten || ten_tuyen || _t("Sổ kỷ niệm chuyến đi")}</h1>
          {ten && ten_tuyen && ten !== ten_tuyen && <p className="skn-tuyen">{ten_tuyen}</p>}
          {lich?.ngay_bat_dau && <p className="skn-tuyen">{ngay_cua(0)} – {ngay_cua(Math.max(0, ngay.length - 1))}</p>}
          <p className="skn-so">
            {ngay.length} {_t("ngày")}, {diem.length} {_t("điểm đã ghé")}, ~{km.toLocaleString("vi-VN")} km
            {", "}{(ds || []).length} {_t("ghi chú")}, {so_anh} {_t("ảnh")}
          </p>
        </header>
        {theo[0]?.length > 0 && (
          <section className="skn-ngay">
            <h2>{_t("Ghi chú chung")}</h2>
            {theo[0].map((x) => <GhiChu key={x.id} x={x} />)}
          </section>
        )}
        {ngay.map((n, i) => {
          const dd = (n.muc || []).filter((m) => m.loai_nut === "dia_danh");
          return (
            <section key={i} className="skn-ngay">
              <h2>
                {_t("Ngày")} {i + 1}{n.thu ? `, ${n.thu.toLowerCase()}` : ""}{ngay_cua(i) ? ` ${ngay_cua(i).slice(0, 5)}` : ""}
              </h2>
              {n.ten_vung && (lich?.tuyen || []).length > 1 && <p className="skn-vung">{n.ten_vung}</p>}
              {dd.length > 0 && (
                <ol className="skn-diem">
                  {dd.map((m, j) => (
                    <li key={j}>
                      <span className="skn-gio">{m.gio}</span>
                      <span className="skn-ten"><BT e={m.bieu_tuong || "📍"} /> {m.ten}</span>
                    </li>
                  ))}
                </ol>
              )}
              {(theo[i + 1] || []).map((x) => <GhiChu key={x.id} x={x} />)}
            </section>
          );
        })}
        <footer className="skn-chan">
          <span>{_t("Tạo bằng “Đi đâu đây” – lập lịch du lịch Việt Nam.")}</span>
          {co_bia && (
            <span>{_t("Ảnh bìa")}: {tacGia(bia.tac_gia)}{bia.giay_phep ? `, ${bia.giay_phep}` : ""}, Wikimedia Commons</span>
          )}
        </footer>
      </article>
    </div>,
    document.body,
  );
}
