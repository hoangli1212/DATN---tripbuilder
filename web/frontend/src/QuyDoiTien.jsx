// 💱 QUY DOI TIEN TE (22/11/2026): ty gia THAM KHAO tu may chu (/api/ty_gia - ExchangeRate-API ban mo, may chu luu dem 12
// gio; trinh duyet giu 12 gio qua TanStack Query). Che do tieng Anh: hien "≈ US$..." canh tong tien; o quy doi 2 chieu
// VND <-> ngoai te trong muc chi phi / so chi tieu. Dieu khoan nguon yeu cau ghi "Rates By Exchange Rate API" kem link.
import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { api } from "./api.js";
import { tt as _t, useNgonNgu } from "./giao_dien.jsx";
import { BT } from "./bieu_tuong.jsx";

const KHOA_TIEN = "tb_ngoai_te";
const docTien = () => {
  try {
    return localStorage.getItem(KHOA_TIEN) || "USD";
  } catch {
    return "USD";
  }
};
const ghiTien = (m) => {
  try {
    localStorage.setItem(KHOA_TIEN, m);
  } catch {
    /* che do rieng tu */
  }
};

export function useTyGia(bat = true) {
  return useQuery({
    queryKey: ["ty_gia"],
    queryFn: () => api.tyGia(),
    enabled: bat,
    staleTime: 12 * 60 * 60 * 1000,
    gcTime: 24 * 60 * 60 * 1000,
    retry: false,
  });
}

export function dinhDangNgoaiTe(so, ma, nn = "vi") {
  const le = ["JPY", "KRW"].includes(ma) ? 0 : so >= 100 ? 0 : 2;
  try {
    return new Intl.NumberFormat({ en: "en-US", ko: "ko-KR", zh: "zh-CN" }[nn] || "vi-VN", {
      style: "currency", currency: ma, maximumFractionDigits: le, minimumFractionDigits: 0,
    }).format(so);
  } catch {
    return `${so.toFixed(le)} ${ma}`;
  }
}

// "≈ US$255" canh so tien VND - chi hien o giao dien tieng Anh (khach quoc te)
export function NgoaiTe({ vnd }) {
  const { nn } = useNgonNgu();
  const { data } = useTyGia(nn !== "vi");
  if (nn === "vi" || !data?.co || !vnd) return null;
  // (04/12/2026) giao dien Han / Trung: mac dinh won / nhan dan te (neu nguoi dung chua tu chon ngoai te khac)
  const mac_dinh = { ko: "KRW", zh: "CNY" }[nn] || "USD";
  const chon = (() => { try { return localStorage.getItem(KHOA_TIEN); } catch { return null; } })();
  const ma = data.ty_gia[chon || mac_dinh] ? (chon || mac_dinh) : "USD";
  return (
    <span className="ngoai-te nho" title={`${_t("Tỷ giá tham khảo")}: ${data.nguon.ten}`}>
      ≈ {dinhDangNgoaiTe(vnd * data.ty_gia[ma], ma, nn)}
    </span>
  );
}

const soVND = (s) => Number(String(s).replace(/[^\d]/g, "")) || 0;

export function QuyDoiTien({ goi_y = 0 }) {
  const { nn } = useNgonNgu();
  const { data, isLoading } = useTyGia(true);
  const [ma, datMa] = useState(docTien);
  const [vnd, datVnd] = useState(() => Math.round(goi_y || 1_000_000));
  const [nt, datNt] = useState(null);                  // so ngoai te nguoi dung dang go (null = tinh tu VND)
  if (isLoading) return <div className="khung-cho" style={{ height: 70 }} />;
  if (!data?.co) return <p className="nho"><BT e="💱" /> {_t("Chưa tải được tỷ giá – thử lại sau.")}</p>;
  const ty = data.ty_gia[ma] || data.ty_gia.USD;
  const ma_ = data.ty_gia[ma] ? ma : "USD";
  const gia_tri_nt = nt != null ? nt : Math.round(vnd * ty * 100) / 100;
  return (
    <div className="quy-doi">
      <div className="qd-hang">
        <label>
          <span className="nho">VND</span>
          <input className="o-nhap" inputMode="numeric" value={vnd.toLocaleString("vi-VN")}
                 onChange={(e) => (datVnd(soVND(e.target.value)), datNt(null))} aria-label={_t("Số tiền VND")} />
        </label>
        <span aria-hidden="true"><BT e="⇄" /></span>
        <label>
          <select className="o-nhap" value={ma_} onChange={(e) => (datMa(e.target.value), ghiTien(e.target.value), datNt(null))}
                  aria-label={_t("Ngoại tệ")}>
            {data.tien.map((x) => <option key={x.ma} value={x.ma}>{x.ma} – {_t(x.ten)}</option>)}
          </select>
          <input className="o-nhap" inputMode="decimal" value={gia_tri_nt}
                 onChange={(e) => {
                   const v = Number(String(e.target.value).replace(",", ".")) || 0;
                   datNt(e.target.value);
                   datVnd(Math.round(v / ty));
                 }} aria-label={_t("Số tiền ngoại tệ")} />
        </label>
      </div>
      <p className="nho">
        = <b>{dinhDangNgoaiTe(vnd * ty, ma_, nn)}</b> · 1 {ma_} ≈ {Math.round(1 / ty).toLocaleString("vi-VN")} đ ·{" "}
        {_t("Tỷ giá tham khảo, không phải giá mua bán của ngân hàng")}
        {data.cu ? ` (${_t("bản lưu cũ")})` : ""} ·{" "}
        <a href={data.nguon.url} target="_blank" rel="noopener noreferrer">{data.nguon.ten}</a>
      </p>
    </div>
  );
}
