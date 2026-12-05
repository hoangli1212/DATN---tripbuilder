// CHE DO GIAO DIEN (tu dong / sang / toi) + NGON NGU GIAO DIEN (vi / en).
// Ngon ngu (22/11/2026: i18next + react-i18next – github.com/i18next/react-i18next, MIT): khoa = chuoi tieng Viet goc ->
// t("...") tra ban tieng Anh trong src/locales/en.json neu co, khong thi giu tieng Viet. Chi dich chu CO DINH cua giao
// dien; noi dung do may chu sinh ra (ly do goi y, canh bao thoi tiet, ten dia diem) van la tieng Viet.
// Tim chuoi CHUA DICH: `npx i18next-cli status en` (cau hinh i18next.config.js); them khoa moi: `npx i18next-cli extract`.
import { createContext, useContext, useEffect, useState } from "react";
import i18n from "i18next";
import { initReactI18next } from "react-i18next";
import en from "./locales/en.json";
import ko from "./locales/ko.json";
import zh from "./locales/zh.json";
import { BT } from "./bieu_tuong.jsx";

function doc(k, mac_dinh) {
  try {
    return localStorage.getItem(k) || mac_dinh;
  } catch {
    return mac_dinh;
  }
}
function ghi(k, v) {
  try {
    localStorage.setItem(k, v);
  } catch {
    /* che do rieng tu */
  }
}

// ---------------------------------------------------------------- che do sang / toi
const he_toi = () => window.matchMedia?.("(prefers-color-scheme: dark)").matches;

export function apCheDo(cd) {
  const r = document.documentElement;
  if (cd === "auto") r.removeAttribute("data-theme");
  else r.setAttribute("data-theme", cd);
  r.classList.toggle("toi", cd === "dark" || (cd === "auto" && he_toi()));
}

export function NutCheDo() {
  const { t } = useNgonNgu();
  const [cd, datCd] = useState(() => doc("che_do", "auto"));
  useEffect(() => {
    apCheDo(cd);
    ghi("che_do", cd);
    if (cd !== "auto" || !window.matchMedia) return undefined;
    const m = window.matchMedia("(prefers-color-scheme: dark)");
    const doi = () => apCheDo("auto");
    m.addEventListener?.("change", doi);
    return () => m.removeEventListener?.("change", doi);
  }, [cd]);
  const tiep = { auto: "light", light: "dark", dark: "auto" }[cd];
  const nhan = { auto: t("Giao diện: theo máy"), light: t("Giao diện: sáng"), dark: t("Giao diện: tối") }[cd];
  return (
    <button className="nut-giao-dien" onClick={() => datCd(tiep)} title={nhan} aria-label={nhan}>
      <BT e={{ auto: "🌓", light: "☀", dark: "🌙" }[cd]} />
    </button>
  );
}

// ---------------------------------------------------------------- CO CHU + TUONG PHAN CAO (24/11/2026; tro nang tiep can nhu
// cai dat "Text size" / "Increase contrast" cua dien thoai): co chu doi font-size goc (phan lon kich thuoc dung rem); tuong
// phan cao: chu phu dam hon, vien ro hon, gach chan lien ket. Nho tren trinh duyet nay.
const CO_CHU = ["", "co-chu-1", "co-chu-2"];

export function apTroNang(co, tp) {
  const r = document.documentElement;
  CO_CHU.forEach((c) => c && r.classList.toggle(c, c === CO_CHU[co]));
  r.classList.toggle("tuong-phan", !!tp);
}

export function CaiTroNang() {
  const { t } = useNgonNgu();
  const [co, datCo] = useState(() => Math.min(2, Math.max(0, Number(doc("co_chu", "0")) || 0)));
  const [tp, datTp] = useState(() => doc("tuong_phan", "0") === "1");
  useEffect(() => {
    apTroNang(co, tp);
    ghi("co_chu", String(co));
    ghi("tuong_phan", tp ? "1" : "0");
  }, [co, tp]);
  return (
    <div className="tro-nang">
      <span className="nho">{t("Cỡ chữ")}</span>
      <span className="chon-nhanh" role="group" aria-label={t("Cỡ chữ")}>
        {["A", "A+", "A++"].map((x, i) => (
          <button key={x} className={`vien-tron ${co === i ? "dang-chon" : ""}`} aria-pressed={co === i} onClick={() => datCo(i)}
                  style={{ fontSize: `${0.8 + i * 0.12}rem` }}>{x}</button>
        ))}
      </span>
      <label className="dong-y"><input type="checkbox" checked={tp} onChange={(e) => datTp(e.target.checked)} /> {t("Tương phản cao")}</label>
    </div>
  );
}

// ---------------------------------------------------------------- ngon ngu
// (04/12/2026) them tieng Han (ko) + tieng Trung gian the (zh): 1.202 chuoi giao dien, dich tu ban tieng Anh / tieng Viet
const NGON_NGU = ["vi", "en", "ko", "zh"];
const NUT_NGON_NGU = { vi: ["VI", "Chuyển sang tiếng Việt", "Giao diện tiếng Việt"], en: ["EN", "Switch to English", "English interface"],
  ko: ["한", "한국어로 보기", "한국어 화면"], zh: ["中", "切换到中文", "中文界面"] };
const NgonNguCtx = createContext({ nn: "vi", t: (s) => s, datNn: () => {} });

// khoa la cau tieng Viet (co ":" "." ...) -> tat dau phan tach; thieu ban dich (hoac chuoi rong) -> tra lai khoa (tieng Viet)
i18n.use(initReactI18next).init({
  resources: { en: { translation: en }, ko: { translation: ko }, zh: { translation: zh } },
  lng: NGON_NGU.includes(doc("ngon_ngu", "vi")) ? doc("ngon_ngu", "vi") : "vi",
  fallbackLng: false,
  keySeparator: false,
  nsSeparator: false,
  returnNull: false,
  returnEmptyString: false,
  interpolation: { escapeValue: false },              // React tu thoat HTML; "{x}" (1 ngoac) do t() ben duoi tu thay
  initAsync: false,
});
export { i18n };

// dich KHONG can hook (cho chuoi trong moi component): doi ngon ngu -> UngDung (dung context) render lai ca cay con
// (khong component nao dung React.memo) nen moi lan goi tt() deu doc ngon ngu moi
// (04/12/2026) ten thang dung tung ngon ngu: "Tháng 12" / "December" / "12월" / "十二月" (truoc ghep "Tháng" + so -> "월 12")
export function tenThang(n) {
  const nn = i18n.language || "vi";
  if (nn === "vi") return `Tháng ${n}`;
  try {
    return new Intl.DateTimeFormat({ en: "en-US", ko: "ko-KR", zh: "zh-CN" }[nn] || "vi-VN", { month: "long" })
      .format(new Date(2026, Number(n) - 1, 1));
  } catch {
    return `${tt("Tháng")} ${n}`;
  }
}

export function tt(s) {
  return typeof s === "string" && s ? i18n.t(s) : s;
}

export function NgonNguProvider({ children }) {
  const [nn, datNnGoc] = useState(() => (NGON_NGU.includes(doc("ngon_ngu", "vi")) ? doc("ngon_ngu", "vi") : "vi"));
  if (i18n.language !== nn) i18n.changeLanguage(nn);
  const datNn = (x) => {
    i18n.changeLanguage(x);
    datNnGoc(x);
    ghi("ngon_ngu", x);
  };
  useEffect(() => {
    document.documentElement.lang = nn;
  }, [nn]);
  const t = (s, thay) => {
    let r = tt(s);
    if (thay) for (const [k, v] of Object.entries(thay)) r = r.replaceAll(`{${k}}`, v);
    return r;
  };
  return <NgonNguCtx.Provider value={{ nn, t, datNn }}>{children}</NgonNguCtx.Provider>;
}

export const useNgonNgu = () => useContext(NgonNguCtx);

export function NutNgonNgu() {
  const { nn, datNn } = useNgonNgu();
  // 1 nut cho moi ngon ngu KHAC ngon ngu dang dung (nhan + aria-label viet bang chinh ngon ngu dich)
  return (
    <span className="nut-ngon-ngu" role="group" aria-label="Ngôn ngữ / Language">
      {NGON_NGU.filter((x) => x !== nn).map((x) => (
        <button key={x} className="nut-giao-dien" lang={x} onClick={() => datNn(x)} title={NUT_NGON_NGU[x][2]}
                aria-label={NUT_NGON_NGU[x][1]}>
          <b style={{ fontSize: "0.72rem" }}>{NUT_NGON_NGU[x][0]}</b>
        </button>
      ))}
    </span>
  );
}

// ap che do ngay khi nap (tranh nhay mau truoc khi React chay)
apCheDo(doc("che_do", "auto"));
apTroNang(Math.min(2, Math.max(0, Number(doc("co_chu", "0")) || 0)), doc("tuong_phan", "0") === "1");
