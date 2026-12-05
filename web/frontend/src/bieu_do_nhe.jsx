// THANH PHAN DOAN (22/11/2026): mot tong (ngan sach) chia thanh cac khoan - thanh mong 8px, khong chu tren thanh; bang /
// danh sach ben canh mang ten + so tien (o mau moi dong thay chu giai). Mau theo KHOAN (khong theo thu hang), bang mau
// da kiem tra mu mau o ca 2 che do (bien --cp-* trong styles.css). Phan con lai cua ngan sach = ranh nen (con du).
import { tien } from "./dinh_dang.js";
import { tt as _t } from "./giao_dien.jsx";

// khoan chi phi cua lich (dich_vu.ket_qua) -> nhom mau (cung quy tac voi so chi tieu: tien_ich_chuyen_di.py)
export function nhomKhoan(ten) {
  const t = String(ten || "");
  if (t.startsWith("Lưu trú")) return "luu_tru";
  if (t.startsWith("Ăn")) return "an_uong";
  if (t.startsWith("Vé")) return "ve";
  if (t.startsWith("Dự phòng")) return "du_phong";
  return "di_chuyen";
}

export const MAU_NHOM = {
  luu_tru: "var(--cp-luu-tru)", an_uong: "var(--cp-an-uong)", ve: "var(--cp-ve)", di_chuyen: "var(--cp-di-chuyen)",
  mua_sam: "var(--cp-mua-sam)", khac: "var(--cp-khac)", du_phong: "var(--cp-du-phong)",
};

export const TEN_NHOM = {
  luu_tru: "Lưu trú", an_uong: "Ăn uống", ve: "Vé tham quan", di_chuyen: "Đi lại", du_phong: "Dự phòng",
};

// phan: [{ma, ten, gia_tri}] theo thu tu co dinh; tong: ngan sach (phan thua = con du)
export function ThanhPhanDoan({ phan, tong }) {
  const co = phan.filter((p) => p.gia_tri > 0);
  const da = co.reduce((s, p) => s + p.gia_tri, 0);
  const con = Math.max(0, (tong || 0) - da);
  const mo_ta = co.map((p) => `${_t(p.ten)} ${tien(p.gia_tri)}`).join(", ") + (con > 0 ? `, ${_t("còn dư")} ${tien(con)}` : "");
  return (
    <div className="bd-phan-doan" role="img" aria-label={mo_ta}>
      {co.map((p) => (
        <span key={p.ma} style={{ flexGrow: p.gia_tri, background: MAU_NHOM[p.ma] }} title={`${_t(p.ten)}: ${tien(p.gia_tri)}`} />
      ))}
      {con > 0 && <span className="bd-con-du" style={{ flexGrow: con }} title={`${_t("Còn dư")}: ${tien(con)}`} />}
    </div>
  );
}

// cac khoan cua lich -> phan theo nhom (cong cac dong cung nhom, vd 4 dong di lai -> 1 doan)
export function phanTuChiPhi(chi_phi) {
  const thu_tu = ["luu_tru", "an_uong", "ve", "di_chuyen", "du_phong"];
  const cong = {};
  for (const d of chi_phi || []) {
    const m = nhomKhoan(d.khoan);
    cong[m] = (cong[m] || 0) + (Number(d.tien) || 0);
  }
  return thu_tu.map((ma) => ({ ma, ten: TEN_NHOM[ma], gia_tri: cong[ma] || 0 }));
}

export function ChuGiaiNhom({ phan }) {
  return (
    <ul className="bd-chu-giai">
      {phan.filter((p) => p.gia_tri > 0).map((p) => (
        <li key={p.ma}><span className="cham-mau" style={{ background: MAU_NHOM[p.ma] }} />{_t(p.ten)}</li>
      ))}
      <li><span className="cham-mau bd-cham-con" />{_t("Còn dư")}</li>
    </ul>
  );
}
