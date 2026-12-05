// TRANG LICH DUOC CHIA SE (/chia-se/<ma>): chi xem, khong can dang nhap; dang nhap de chep vao tai khoan cua minh.
import { lazy, Suspense, useEffect, useState } from "react";
import { dd } from "./api.js";
import { XemChiDoc, thoiGian } from "./TrangTaiKhoan.jsx";
import { useTaiKhoan } from "./tai_khoan.jsx";
import { tt as _t } from "./giao_dien.jsx";
import { BauNgay } from "./BinhChonNgay.jsx";
import { BT, bt } from "./bieu_tuong.jsx";

const MaQR = lazy(() => import("./AnhLichTrinh.jsx").then((m) => ({ default: m.MaQR })));

function doc(k) {
  try {
    return localStorage.getItem(k) || "";
  } catch {
    return "";
  }
}
function ghi(k, v) {
  try {
    localStorage.setItem(k, v);
  } catch {
    /* che do rieng tu */
  }
}
// ma ngau nhien cua trinh duyet nay (1 phieu / nguoi / diem) - khong phai dinh danh ca nhan
function maKhach() {
  let m = doc("ma_khach");
  if (!/^[A-Za-z0-9_-]{16,40}$/.test(m)) {
    m = Array.from(crypto.getRandomValues(new Uint8Array(16)), (b) => b.toString(16).padStart(2, "0")).join("");
    ghi("ma_khach", m);
  }
  return m;
}

export default function TrangChiaSe({ ma, bao, onDen }) {
  const { canDangNhap } = useTaiKhoan();
  const [d, datD] = useState(null);
  const [loi, datLoi] = useState("");
  const [ten, datTen] = useState(() => doc("ten_binh_chon"));
  useEffect(() => {
    dd.xemChiaSe(ma, maKhach()).then(datD).catch((e) => datLoi(e.message));
  }, [ma]);
  async function bau(ten_dd, phieu) {
    const t = ten.trim();
    if (!t) {
      bao("Nhập tên của bạn ở ô phía trên để bình chọn", "loi");
      return;
    }
    ghi("ten_binh_chon", t);
    try {
      const bc = await dd.binhChon(ma, { ma_khach: maKhach(), ten: t, ten_dd, phieu });
      datD((x) => ({ ...x, binh_chon: bc }));
    } catch (e) {
      bao(e.message, "loi");
    }
  }
  if (loi) {
    return (
      <div className="hop-trong">
        <h2>{_t("Không mở được lịch trình")}</h2>
        <p className="nho">{loi}</p>
        <a className="nut nut-chinh" href="/">{_t("Về trang chủ")}</a>
      </div>
    );
  }
  if (!d) return <div className="the khung-cho" style={{ height: 300 }} />;
  const chep = () => canDangNhap("Đăng nhập để chép lịch trình này vào tài khoản của bạn.", async () => {
    try {
      await dd.saoChep(ma);
      bao("Đã chép vào “Chuyến đi của tôi”");
      onDen("tai_khoan", "lich");
    } catch (e) {
      bao(e.message, "loi");
    }
  });
  return (
    <div className="trang-chia-se">
      <div className="dau-buoc">
        <div>
          <p className="nho"><BT e="🔗" /> Lịch trình được chia sẻ{d.nguoi_chia_se ? ` bởi ${d.nguoi_chia_se}` : ""} · cập nhật {thoiGian(d.t_sua)}</p>
          <h1>{d.ten}</h1>
        </div>
        <div className="dd-nut">
          <button className="nut nut-chinh" onClick={chep}>{bt(_t("📥 Chép vào tài khoản của tôi"))}</button>
          <button className="nut nut-vien" onClick={async () => {
            try {
              const { xuatAnhLichTrinh } = await import("./AnhLichTrinh.jsx");
              await xuatAnhLichTrinh(d.lich, window.location.href);
            } catch (e) {
              bao?.(e.message, "loi");
            }
          }}>{bt(_t("🖼️ Ảnh lịch trình"))}</button>
          <a className="nut nut-vien" href="/">{_t("Tự lập lịch của bạn")}</a>
        </div>
      </div>
      <div className="hop-tt binh-chon-dau">
        <BT e="🗳" /> <b>{_t("Đi cùng nhóm?")}</b> Bấm <BT e="👍" /> / <BT e="👎" /> cho từng điểm để người lập lịch biết cả nhóm thích gì.{" "}
        <label>{_t("Tên của bạn:")} <input value={ten} maxLength={40} onChange={(e) => datTen(e.target.value)}
                                     placeholder="vd Lan" style={{ width: 140 }} /></label>
        {d.binh_chon?.so_nguoi > 0 && <span className="nho"> · {d.binh_chon.so_nguoi} người đã bình chọn</span>}
      </div>
      <BauNgay ma={ma} ds={d.ngay_de_xuat} ten={ten} ma_khach={maKhach()} bao={bao}
               onDoi={(ds, t) => (ghi("ten_binh_chon", t), datD((x) => ({ ...x, ngay_de_xuat: ds })))} />
      <XemChiDoc lich={d.lich} binh_chon={d.binh_chon} onBau={bau} />
      <details className="qr-chia-se">
        <summary><BT e="📱" /> {_t("Mở lịch này trên điện thoại (mã QR)")}</summary>
        <Suspense fallback={null}><MaQR link={window.location.href} /></Suspense>
      </details>
      <p className="nho chu-thich">{_t("Giá vé, giờ mở cửa và chi phí là số tại thời điểm lập lịch – hãy kiểm tra lại trước khi đi.")}</p>
    </div>
  );
}
