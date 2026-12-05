// HUONG DAN NHANH (driver.js – https://github.com/kamranahmedse/driver.js, MIT; 22/11/2026): lan dau vao trang chinh /
// lan dau thay lich -> chi lan luot cac cho quan trong. Moi loai chi tu hien 1 lan (localStorage); xem lai o menu
// "⋯ Thêm → Hướng dẫn nhanh". driver.js nap khi can (import dong) -> khong lam nang lan tai trang dau.
import { createElement } from "react";
import { flushSync } from "react-dom";
import { createRoot } from "react-dom/client";
import { tt as _t } from "./giao_dien.jsx";
import { BT } from "./bieu_tuong.jsx";

const KHOA = { trang_chu: "tb_hd_trang_chu", lich: "tb_hd_lich" };

// [bo chon, tieu de, mo ta] - buoc nao khong co phan tu (vd chua co lich mau) thi bo qua
const BUOC = {
  // GIAO DIEN GON (23/11/2026): trang chinh 3 buoc (tu hien 1 lan); phan lich KHONG tu bat nua - chi chay khi bam
  // "❓ Hướng dẫn" trong menu "⋯ Xem thêm" cua lich (truoc: 7 buoc tu bat dung luc nguoi dung muon doc lich)
  trang_chu: [
    [".tc-hop .tro-ly-nhap", "Kể chuyến đi bằng một câu",          // ca khung nhap: o chu + nut mic + nut gui
      "Gõ nơi muốn đến, số ngày, số người, ngân sách và sở thích – vd “Đà Nẵng 3 ngày 2 người 6 triệu, thích biển” – rồi bấm ➤ (hoặc 🎤 để nói). Hỏi giá vé, thời tiết, nên đi đâu cũng được."],
    [".lich-mau", "Hoặc bấm một lịch mẫu",
      "Chuyến đi hợp thời tiết tháng này, đã tính đủ ở, ăn, vé, đi lại – bấm là có lịch đầy đủ để sửa tiếp."],
    [".the-chinh", "Khám phá & Chuyến đi của tôi",
      "Khám phá: tự chọn từng điểm theo mùa, sở thích. Chuyến đi của tôi: lịch đã lưu, chi tiêu, hành lý, đặt chỗ."],
  ],
  lich: [
    ["#lich-chinh .lich-tom-tat", "Lịch trong ngân sách",
      "Ngân sách, dự kiến chi và tiền còn dư – ứng dụng luôn giữ lại một khoản dự phòng."],
    ["#lich-chinh .the-ngay", "Xem từng ngày", "Bấm để chuyển ngày; mỗi ngày có giờ đến, giờ đi, đường đi và chi phí."],
    ["#lich-chinh .dia-danh", "Từng điểm",
      "💬 Hỏi giá vé mới nhất, Chi tiết để xem ảnh và giờ mở cửa; ⋯ để giữ, bỏ, đổi hoặc chuyển ngày. Kéo ⠿ để đổi thứ tự. Sửa nhầm thì bấm ↩️ Hoàn tác."],
    ["#lich-chinh .lich-cong-cu", "Chỉnh bằng một câu",
      "Gõ “bỏ chợ Đông Ba, thêm một điểm biển ngày 2” hoặc hỏi vì sao ứng dụng chọn điểm này."],
    ["#lich-chinh .hop-cuoi", "Lưu, tải về, in", "Lưu vào tài khoản để mở lại trên điện thoại, thêm vào lịch điện thoại hoặc in mang theo."],
  ],
};

const da_xem = (loai) => {
  try {
    return localStorage.getItem(KHOA[loai]) === "1";
  } catch {
    return true;                       // che do rieng tu / khong luu duoc -> khong tu bat lai moi lan
  }
};

const danh_dau = (loai) => {
  try {
    localStorage.setItem(KHOA[loai], "1");
  } catch {
    /* bo qua */
  }
};

// 01/12/2026 (web/DESIGN.md "Hướng dẫn nhanh"): driver.js nhan HTML -> emoji trong loi huong dan doi thanh DUNG bieu tuong
// SVG ma app dang hien (ve BT vao mot nut tam roi lay HTML; khong them thu vien). Chu duoc thoat HTML truoc.
const BT_TRONG_CHU = ["↩️", "➤", "🎤", "💬", "⠿"];
const _svg = {};
function svgCua(e) {
  if (!_svg[e]) {
    const o = document.createElement("span");
    const r = createRoot(o);
    flushSync(() => r.render(createElement(BT, { e })));
    _svg[e] = o.innerHTML;
    r.unmount();
  }
  return _svg[e];
}
const thoat = (s) => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
const coBieuTuong = (s) => BT_TRONG_CHU.reduce((x, e) => x.split(thoat(e)).join(`<span class="hd-bt">${svgCua(e)}</span>`), thoat(s));

// tien trinh = MOT TUYEN: cac chang noi net dut (cung hinh anh "Tu mot cau toi chuyen di"); chu "2/3" giu cho trinh doc
function veTuyen(p, { config, state }) {
  const n = config.steps?.length || 0;
  const i = state.activeIndex ?? 0;
  p.wrapper.querySelector(".hd-tuyen")?.remove();
  if (!p.progress || n < 2) return;
  const t = document.createElement("span");
  t.className = "hd-tuyen";
  t.setAttribute("aria-hidden", "true");
  for (let k = 0; k < n; k++) {
    const c = document.createElement("i");
    if (k < i) c.className = "qua";
    else if (k === i) c.className = "dang";
    t.appendChild(c);
  }
  p.progress.classList.add("sr");
  p.progress.parentNode.insertBefore(t, p.progress);
}

const hien = (el) => !!el && el.getClientRects().length > 0 && getComputedStyle(el).visibility !== "hidden";

let dang_chay = null;

// loai: "trang_chu" | "lich"; ep = true -> chay lai du da xem (menu Thêm)
export async function chayHuongDan(loai, { ep = false } = {}) {
  if (dang_chay || !BUOC[loai] || (!ep && da_xem(loai))) return false;
  const buoc = BUOC[loai]
    .map(([sel, tieu_de, mo_ta]) => [document.querySelector(sel), tieu_de, mo_ta])
    .filter(([el]) => hien(el))
    .map(([el, tieu_de, mo_ta]) => ({ element: el, popover: { title: _t(tieu_de), description: coBieuTuong(_t(mo_ta)) } }));
  if (buoc.length < 2) return false;  // trang chua du phan tu (dang tai) -> de lan sau
  danh_dau(loai);
  const [{ driver }] = await Promise.all([import("driver.js"), import("driver.js/dist/driver.css")]);
  const giam = window.matchMedia?.("(prefers-reduced-motion: reduce)").matches;
  dang_chay = driver({
    steps: buoc,
    showProgress: true,
    progressText: "{{current}}/{{total}}",
    nextBtnText: _t("Tiếp"),
    prevBtnText: _t("Trước"),
    doneBtnText: _t("Xong"),
    closeBtnLabel: _t("Đóng"),
    animate: !giam,
    smoothScroll: !giam,
    allowClose: true,
    overlayColor: "#0f1518",
    overlayOpacity: 0.55,
    stagePadding: 6,
    stageRadius: 12,
    popoverClass: "hd-nhanh",
    onPopoverRender: veTuyen,
    onDestroyed: () => {
      dang_chay = null;
    },
  });
  dang_chay.drive();
  return true;
}

export const daXemHuongDan = da_xem;
