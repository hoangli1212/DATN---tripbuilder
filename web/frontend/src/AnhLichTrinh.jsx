// ANH LICH TRINH + MA QR (22/11/2026): html-to-image (github.com/bubkoo/html-to-image, MIT) chup mot THE TOM TAT lich
// (chi chu – khong anh ngoai de tranh loi CORS) thanh PNG de gui Zalo / Facebook; dien thoai -> bang chia se cua may
// (Web Share), may tinh -> tai ve. qrcode.react (github.com/zpao/qrcode.react, ISC) ve ma QR link chia se.
// Nap rieng (import dong) khi nguoi dung bam.
import { flushSync } from "react-dom";
import { createRoot } from "react-dom/client";
import { useRef } from "react";
import { toPng } from "html-to-image";
import { QRCodeSVG } from "qrcode.react";
import { ngayVN, tien } from "./dinh_dang.js";
import { tt as _t } from "./giao_dien.jsx";
import { BT, bt } from "./bieu_tuong.jsx";

const MAU = { nen: "#eceff1", mat: "#ffffff", chu: "#1d252c", phu: "#55616b", vien: "#cfd6db", chinh: "#0a4c99" };

function TheAnh({ lich, link }) {
  const ten = lich.tuyen.map((t) => t.ten).join(" → ");
  return (
    <div style={{ width: 760, padding: 32, background: MAU.nen, color: MAU.chu, boxSizing: "border-box",
      fontFamily: "system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif", lineHeight: 1.45 }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline", gap: 12 }}>
        <span style={{ fontWeight: 700, color: MAU.chinh }}><BT e="🧭" /> Đi đâu đây</span>
        <span style={{ fontSize: 13, color: MAU.phu }}>{_t("Lịch trình du lịch")}</span>
      </div>
      <h1 style={{ fontSize: 30, margin: "10px 0 4px" }}>{ten}</h1>
      <div style={{ fontSize: 15, color: MAU.phu }}>
        {lich.so_ngay} {_t("ngày")} {lich.so_dem} {_t("đêm")}, {lich.so_nguoi} {_t("người")}, {_t("từ")} {ngayVN(lich.ngay_bat_dau)}
      </div>
      <div style={{ display: "grid", gap: 10, marginTop: 18 }}>
        {lich.ngay.map((n) => {
          const dd = n.muc.filter((m) => m.loai_nut === "dia_danh");
          return (
            <div key={n.so} style={{ background: MAU.mat, border: `1px solid ${MAU.vien}`, borderRadius: 12, padding: "10px 14px" }}>
              <div style={{ fontWeight: 700, marginBottom: 4 }}>
                {_t("Ngày")} {n.so} <span style={{ fontWeight: 400, color: MAU.phu }}>· {n.thu}{n.ten_vung && lich.tuyen.length > 1 ? ` · ${n.ten_vung}` : ""}</span>
              </div>
              {dd.length ? dd.map((m) => (
                <div key={m.ma} style={{ fontSize: 15 }}>
                  <span style={{ color: MAU.chinh, fontVariantNumeric: "tabular-nums", fontWeight: 600 }}>{m.gio}</span>{"  "}
                  <BT e={m.bieu_tuong} /> {m.ten}
                </div>
              )) : <div style={{ fontSize: 15, color: MAU.phu }}>{n.di_chuyen ? <><BT e="🚌" /> {n.di_chuyen.tu} → {n.di_chuyen.den}</> : _t("Ngày tự do")}</div>}
            </div>
          );
        })}
      </div>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-end", gap: 16, marginTop: 18 }}>
        <div style={{ fontSize: 15 }}>
          <div>{_t("Dự kiến chi")}: <b>{tien(lich.tong)}</b></div>
          <div style={{ color: MAU.phu }}>{_t("Ngân sách")}: {tien(lich.ngan_sach)} · {_t("giá tham khảo, kiểm tra lại trước khi đi")}</div>
        </div>
        <div style={{ textAlign: "center", fontSize: 12, color: MAU.phu }}>
          <QRCodeSVG value={link} size={104} level="M" bgColor={MAU.nen} fgColor={MAU.chu} />
          <div>{link.includes("/chia-se/") ? _t("Quét để xem lịch đầy đủ") : _t("Lập lịch của bạn")}</div>
        </div>
      </div>
    </div>
  );
}

async function luuAnh(url, ten_tep, tieu_de) {
  const blob = await (await fetch(url)).blob();
  const tep = new File([blob], ten_tep, { type: "image/png" });
  if (navigator.canShare?.({ files: [tep] })) {
    try {
      await navigator.share({ files: [tep], title: tieu_de });
      return "chia_se";
    } catch (e) {
      if (e?.name === "AbortError") return "huy";
    }
  }
  const a = document.createElement("a");
  a.href = url;
  a.download = ten_tep;
  document.body.appendChild(a);
  a.click();
  a.remove();
  return "tai";
}

// -> "chia_se" | "tai" | "huy"
export async function xuatAnhLichTrinh(lich, link) {
  const o = document.createElement("div");
  o.style.cssText = "position:fixed;left:-12000px;top:0;pointer-events:none;";
  document.body.appendChild(o);
  const goc = createRoot(o);
  try {
    flushSync(() => goc.render(<TheAnh lich={lich} link={link || window.location.origin} />));
    const url = await toPng(o.firstChild, { pixelRatio: 2, skipFonts: true, backgroundColor: MAU.nen });
    const ten = lich.tuyen.map((t) => t.ten).join("-").normalize("NFD").replace(/[̀-ͯ]/g, "")
      .replace(/đ/g, "d").replace(/Đ/g, "D").replace(/[^A-Za-z0-9-]+/g, "-").toLowerCase();
    return await luuAnh(url, `lich-trinh-${ten || "chuyen-di"}.png`, lich.tuyen.map((t) => t.ten).join(" → "));
  } finally {
    goc.unmount();
    o.remove();
  }
}

// ma QR link chia se + nut tai anh QR
export function MaQR({ link, ghi_chu }) {
  const ref = useRef(null);
  async function tai() {
    if (!ref.current) return;
    const url = await toPng(ref.current, { pixelRatio: 3, skipFonts: true, backgroundColor: "#ffffff" });
    await luuAnh(url, "ma-qr-lich-trinh.png", _t("Mã QR lịch trình"));
  }
  return (
    <div className="ma-qr">
      <div ref={ref} className="ma-qr-hinh">
        <QRCodeSVG value={link} size={148} level="M" marginSize={2} title={_t("Mã QR link lịch trình")} />
      </div>
      <div className="ma-qr-chu">
        <span className="nho">{ghi_chu || _t("Quét bằng camera điện thoại để mở lịch trình.")}</span>
        <button type="button" className="nut nut-nho nut-vien" onClick={tai}>{bt(_t("⬇️ Tải mã QR"))}</button>
      </div>
    </div>
  );
}
