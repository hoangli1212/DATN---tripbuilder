// 📥 NHAP DIEM TU GOOGLE MY MAPS / GPX (24/11/2026; TREK, AdventureLog nhap GPX / KML): chon tep KML / KMZ / GPX (vd danh
// sach "Muon di" xuat tu Google My Maps) -> may chu doc trong bo nho (khong luu tep), ghep voi danh muc app theo vi tri
// (<= 300 m) / ten -> chon diem roi "Luu vao Yeu thich" (sau do "Lap lich tu cac diem nay").
import { useState } from "react";
import { api, tk } from "./api.js";
import { HopThoai } from "./tai_khoan.jsx";
import { useChiTiet } from "./ChiTietDiaDiem.jsx";
import { tt as _t } from "./giao_dien.jsx";
import { BT, bt } from "./bieu_tuong.jsx";

export default function NhapDiem({ bao, onXong }) {
  const ct = useChiTiet();
  const [kq, datKq] = useState(null);
  const [chon, datChon] = useState(new Set());
  const [ban, datBan] = useState(false);
  async function chonTep(e) {
    const tep = e.target.files?.[0];
    e.target.value = "";
    if (!tep) return;
    datBan(true);
    try {
      const r = await api.nhapDiem(tep);
      datKq(r);
      datChon(new Set(r.khop.map((x) => x.ma)));
    } catch (e2) {
      bao(e2.message, "loi");
    } finally {
      datBan(false);
    }
  }
  async function luu() {
    datBan(true);
    try {
      const r = await tk.yeuThichNhieu([...chon]);
      bao(`${_t("Đã lưu")} ${r.da_luu} ${_t("điểm vào Yêu thích")}`);
      datKq(null);
      onXong && onXong();
    } catch (e) {
      bao(e.message, "loi");
    } finally {
      datBan(false);
    }
  }
  const dao = (ma) => datChon((s) => {
    const t = new Set(s);
    if (t.has(ma)) t.delete(ma);
    else t.add(ma);
    return t;
  });
  return (
    <>
      <label className="nut nut-nho nut-vien nhap-tep" title={_t("Google My Maps: ⋮ → Xuất sang KML/KMZ; ứng dụng bản đồ khác: xuất GPX")}>
        {ban ? _t("Đang đọc tệp…") : bt(`📥 ${_t("Nhập từ Google My Maps / GPX")}`)}
        <input type="file" accept=".kml,.kmz,.gpx,application/gpx+xml,application/vnd.google-earth.kml+xml" onChange={chonTep} hidden />
      </label>
      {kq && (
        <HopThoai tieu_de={_t("Điểm đọc được từ tệp")} onDong={() => datKq(null)} rong={620}>
          <p className="nho">
            {kq.so_diem} {_t("điểm trong tệp")} · {kq.khop.length} {_t("khớp với danh mục của app")}
            {kq.khong_khop.length ? ` · ${kq.khong_khop.length} ${_t("chưa có trong app")}` : ""}. {_t("Tệp không được lưu lại.")}
          </p>
          {kq.khop.length > 0 && (
            <ul className="nhap-ds">
              {kq.khop.map((x) => (
                <li key={x.ma}>
                  <label>
                    <input type="checkbox" checked={chon.has(x.ma)} onChange={() => dao(x.ma)} />{" "}
                    {x.bieu_tuong} <b>{x.ten}</b> <span className="nho">({x.ten_vung})</span>
                  </label>
                  <span className="nho">
                    {_t("trong tệp")}: “{x.ten_tep || "–"}”{x.cach_m != null ? ` · ${_t("cách")} ${x.cach_m} m` : ""}{" "}
                    <button className="ten-link" onClick={() => ct.moChiTiet(x.ma)}><BT e="ℹ" /> {_t("Chi tiết")}</button>
                  </span>
                </li>
              ))}
            </ul>
          )}
          {kq.khong_khop.length > 0 && (
            <details className="nho">
              <summary>{_t("Điểm chưa có trong app")} ({kq.khong_khop.length})</summary>
              <ul>{kq.khong_khop.map((x, i) => <li key={i}>{x.ten || "–"} ({x.lat}, {x.lon})</li>)}</ul>
            </details>
          )}
          <button className="nut nut-chinh day-du" disabled={ban || !chon.size} onClick={luu}>
            <BT e="❤" /> {_t("Lưu")} {chon.size} {_t("điểm vào Yêu thích")}
          </button>
        </HopThoai>
      )}
    </>
  );
}
