// 🗣️ CAU TIENG VIET THONG DUNG (23/11/2026; nhu so tay cau cua Google Dich / TripLingo) cho KHACH NUOC NGOAI: cau song ngu
// theo tinh huong (chao hoi, an uong, mua sam, di lai, khan cap), 🔊 doc bang giong tieng Viet CO SAN cua trinh duyet / he
// dieu hanh (Web Speech API; may khong co giong vi-VN -> an nut), che do CHU TO de dua nguoi ban / tai xe xem; DOC SO TIEN
// thanh chu ("150.000" -> "một trăm năm mươi nghìn đồng") de nghe / hieu gia. Noi dung co dinh trong app, khong gui di dau.
import { useEffect, useState } from "react";
import { HopThoai } from "./tai_khoan.jsx";
import { tt as _t } from "./giao_dien.jsx";
import { phat } from "./su_kien.js";
import { BT, bt } from "./bieu_tuong.jsx";

export const moCauGiaoTiep = () => phat("cau-giao-tiep:mo", {});

const CHU_SO = ["không", "một", "hai", "ba", "bốn", "năm", "sáu", "bảy", "tám", "chín"];

function docBaSo(n, day_du) {
  const tr = Math.floor(n / 100), ch = Math.floor((n % 100) / 10), dv = n % 10;
  const ra = [];
  if (tr > 0 || day_du) ra.push(CHU_SO[tr], "trăm");
  if (ch === 0) {
    if (dv > 0 && (tr > 0 || day_du)) ra.push("lẻ");
  } else if (ch === 1) ra.push("mười");
  else ra.push(CHU_SO[ch], "mươi");
  if (dv > 0) {
    if (dv === 1 && ch >= 2) ra.push("mốt");
    else if (dv === 5 && ch >= 1) ra.push("lăm");
    else if (dv === 4 && ch >= 2) ra.push("tư");
    else ra.push(CHU_SO[dv]);
  }
  return ra.join(" ");
}

// so nguyen >= 0 -> chu tieng Viet (toi 999.999 ty)
export function docSo(so) {
  let n = Math.floor(Math.abs(Number(so) || 0));
  if (n === 0) return "không";
  const DV = ["", "nghìn", "triệu", "tỷ", "nghìn tỷ"];
  const nhom = [];
  while (n > 0 && nhom.length < DV.length) {
    nhom.push(n % 1000);
    n = Math.floor(n / 1000);
  }
  const ra = [];
  let da_co = false;
  for (let i = nhom.length - 1; i >= 0; i -= 1) {
    if (nhom[i] === 0) continue;
    ra.push(docBaSo(nhom[i], da_co) + (DV[i] ? ` ${DV[i]}` : ""));
    da_co = true;
  }
  return ra.join(" ");
}

export const NHOM_CAU = [
  ["👋 Chào hỏi", [
    ["Xin chào", "Hello"], ["Cảm ơn", "Thank you"], ["Xin lỗi", "Sorry / Excuse me"], ["Vâng / Không", "Yes / No"],
    ["Tạm biệt", "Goodbye"], ["Tôi không hiểu", "I don't understand"], ["Bạn nói tiếng Anh được không?", "Do you speak English?"]]],
  ["🍜 Ăn uống", [
    ["Cho tôi xem thực đơn", "May I see the menu?"], ["Không cay", "Not spicy, please"], ["Tôi ăn chay", "I'm vegetarian"],
    ["Một cà phê sữa đá", "One iced coffee with milk"], ["Không đá", "No ice"], ["Ngon quá!", "Delicious!"],
    ["Tính tiền", "The bill, please"]]],
  ["🛍️ Mua sắm", [
    ["Cái này bao nhiêu tiền?", "How much is this?"], ["Đắt quá", "Too expensive"],
    ["Bớt một chút được không?", "Could you lower the price a little?"], ["Tôi chỉ xem thôi", "I'm just looking"],
    ["Có trả bằng thẻ được không?", "Can I pay by card?"]]],
  ["🚕 Đi lại", [
    ["Cho tôi đến địa chỉ này", "Please take me to this address"], ["Dừng ở đây", "Stop here, please"],
    ["Bao xa?", "How far is it?"], ["Nhà vệ sinh ở đâu?", "Where is the toilet?"], ["Bến xe ở đâu?", "Where is the bus station?"]]],
  ["🆘 Khẩn cấp", [
    ["Cứu tôi với!", "Help!"], ["Gọi cấp cứu giúp tôi (115)", "Please call an ambulance (115)"],
    ["Gọi công an giúp tôi (113)", "Please call the police (113)"], ["Tôi bị lạc", "I'm lost"],
    ["Tôi bị dị ứng", "I'm allergic"], ["Bệnh viện gần nhất ở đâu?", "Where is the nearest hospital?"]]],
];

// giong doc theo ngon ngu ("vi" | "en"): uu tien giong CHAY TREN MAY (localService); giong truc tuyen (vd "Google tiếng
// Việt" cua Chrome) gui cau len may chu cua hang trinh duyet -> chi dung khi khong co giong tren may (trang Quyen rieng tu)
export function useGiong(ngon_ngu = "vi") {
  const [giong, datGiong] = useState(null);
  useEffect(() => {
    const ss = typeof window !== "undefined" ? window.speechSynthesis : null;
    if (!ss) return undefined;
    const mau = ngon_ngu === "en" ? /^en(-|_|$)/i : /^vi(-|_|$)/i;
    const tim = () => {
      const ds = ss.getVoices().filter((v) => mau.test(v.lang));
      datGiong(ds.find((v) => v.localService) || ds[0] || null);
    };
    tim();
    ss.addEventListener?.("voiceschanged", tim);
    return () => ss.removeEventListener?.("voiceschanged", tim);
  }, [ngon_ngu]);
  return giong;
}
const useGiongViet = () => useGiong("vi");

export function doc(chu, giong, onXong) {
  try {
    const u = new SpeechSynthesisUtterance(chu);
    u.lang = giong?.lang || "vi-VN";
    if (giong) u.voice = giong;
    u.rate = 0.9;
    if (onXong) u.onend = onXong;
    window.speechSynthesis.cancel();
    window.speechSynthesis.speak(u);
  } catch {
    /* trinh duyet khong ho tro */
  }
}

export function CauGiaoTiep({ onDong }) {
  const giong = useGiongViet();
  const [nhom, datNhom] = useState(0);
  const [to, datTo] = useState(null);                  // cau dang phong to
  const [so, datSo] = useState("150000");
  const chu_so = `${docSo(String(so).replace(/[^\d]/g, ""))} đồng`;
  return (
    <HopThoai tieu_de={_t("🗣️ Câu tiếng Việt thông dụng")} onDong={onDong} rong={640}>
      {to ? (
        <div className="cgt-to" role="region" aria-label={_t("Chữ to")}>
          <p className="cgt-to-vi" lang="vi">{to[0]}</p>
          <p className="nho">{to[1]}</p>
          <div className="hang-nut">
            {giong && <button className="nut nut-chinh" onClick={() => doc(to[0], giong)}><BT e="🔊" /> {_t("Đọc")}</button>}
            <button className="nut nut-vien" onClick={() => datTo(null)}>← {_t("Quay lại")}</button>
          </div>
        </div>
      ) : (
        <>
          <div className="the-con" role="tablist">
            {NHOM_CAU.map(([t], i) => (
              <button key={t} role="tab" aria-selected={nhom === i} className={nhom === i ? "dang-mo" : ""} onClick={() => datNhom(i)}>
                {bt(_t(t))}
              </button>
            ))}
          </div>
          <ul className="cgt-ds">
            {NHOM_CAU[nhom][1].map(([vi, en]) => (
              <li key={vi}>
                <div><b lang="vi">{vi}</b><span className="nho">{en}</span></div>
                <span className="dd-nut">
                  {giong && <button className="nut nut-nho nut-trong" onClick={() => doc(vi, giong)} aria-label={`${_t("Đọc")}: ${vi}`}><BT e="🔊" /></button>}
                  <button className="nut nut-nho nut-trong" onClick={() => datTo([vi, en])} aria-label={`${_t("Chữ to")}: ${vi}`}><BT e="🔍" /></button>
                </span>
              </li>
            ))}
          </ul>
          <div className="cgt-so">
            <label>
              <span className="nho"><BT e="💵" /> {_t("Đọc số tiền (VND)")}</span>
              <input className="o-nhap" inputMode="numeric" value={Number(String(so).replace(/[^\d]/g, "") || 0).toLocaleString("vi-VN")}
                     onChange={(e) => datSo(e.target.value.replace(/[^\d]/g, "").slice(0, 13))} aria-label={_t("Số tiền VND")} />
            </label>
            <p lang="vi" className="cgt-so-chu"><b>{chu_so}</b></p>
            {giong && <button className="nut nut-nho nut-vien" onClick={() => doc(chu_so, giong)}><BT e="🔊" /> {_t("Đọc")}</button>}
          </div>
          <p className="nho">
            {giong ? bt(_t("🔊 dùng giọng tiếng Việt có sẵn trên máy bạn."))
              : bt(_t("Máy / trình duyệt này chưa có giọng đọc tiếng Việt – vẫn bấm 🔍 để hiện chữ to đưa người bán xem."))}
          </p>
        </>
      )}
    </HopThoai>
  );
}

export function CauGiaoTiepHost() {
  const [mo, datMo] = useState(false);
  useEffect(() => {
    const f = () => datMo(true);
    window.addEventListener("cau-giao-tiep:mo", f);
    return () => window.removeEventListener("cau-giao-tiep:mo", f);
  }, []);
  return mo ? <CauGiaoTiep onDong={() => datMo(false)} /> : null;
}
