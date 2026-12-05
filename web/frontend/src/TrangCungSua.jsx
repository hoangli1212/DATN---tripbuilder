// 👥 LINK MOI CUNG SUA LICH (03/12/2026): /cung-sua/<ma>. Can dang nhap -> tham gia (thanh nguoi cung sua) -> mo thang lich
// trong "Lich da luu" (choMoChuyen). Link bi tat / doi -> bao ro, khong lo lich.
import { useEffect, useRef, useState } from "react";
import { tk } from "./api.js";
import { useTaiKhoan } from "./tai_khoan.jsx";
import { tt as _t } from "./giao_dien.jsx";
import { choMoChuyen } from "./su_kien.js";

export default function TrangCungSua({ ma, bao, onDen }) {
  const { nd, moDangNhap } = useTaiKhoan();
  const [loi, datLoi] = useState("");
  const da_goi = useRef(false);
  useEffect(() => {
    if (!nd || da_goi.current) return;
    da_goi.current = true;
    tk.thamGiaCungSua(ma)
      .then((r) => {
        choMoChuyen.id = r.id;
        choMoChuyen.muc = "lich";
        bao(_t("Bạn đã tham gia cùng sửa lịch – lịch nằm trong mục Lịch đã lưu"));
        onDen("tai_khoan", "lich", true);
      })
      .catch((e) => datLoi(e.message));
  }, [nd, ma, bao, onDen]);
  return (
    <div className="the trang-hep">
      <h2>{_t("Lời mời cùng sửa lịch")}</h2>
      {loi ? (
        <>
          <p className="loi-chu" role="alert">{loi}</p>
          <button className="nut nut-vien" onClick={() => onDen("tro_ly")}>{_t("Về trang chính")}</button>
        </>
      ) : !nd ? (
        <>
          <p>{_t("Đăng nhập (hoặc tạo tài khoản) để cùng sửa lịch này với bạn đồng hành.")}</p>
          <button className="nut nut-chinh" onClick={() => moDangNhap(_t("Đăng nhập để cùng sửa lịch được mời."))}>
            {_t("Đăng nhập")}
          </button>
        </>
      ) : (
        <p className="nho">{_t("Đang mở lịch…")}</p>
      )}
    </div>
  );
}
