// (04/12/2026) TEN NHA CUNG CAP MO HINH AI cua tro ly (/api/tro_ly/nha_cung_cap - cau hinh TRO_LY_URL / TRO_LY_MODEL tren
// may chu, KHONG co khoa) -> cac cau "gui toi mo hinh AI ben ngoai (...)" va trang Quyen rieng tu ghi dung noi nhan du lieu.
import { useEffect, useState } from "react";
import { api } from "./api.js";

const MAC_DINH = { co_khoa: true, chinh: { ten: "Groq", mo_hinh: "openai/gpt-oss-120b" }, du_phong: null };
let da_co = null;
let dang_hoi = null;

export function useNhaAI() {
  const [x, datX] = useState(da_co || MAC_DINH);
  useEffect(() => {
    if (da_co) return undefined;
    let con = true;
    dang_hoi = dang_hoi || api.nhaAI().then((r) => (da_co = r)).catch(() => MAC_DINH);
    dang_hoi.then((r) => con && datX(r));
    return () => {
      con = false;
    };
  }, []);
  return x;
}

// cau da dich (moi ngon ngu deu giu chu "Groq") -> thay bang ten nha cung cap dang dung (+ du phong neu co)
export function thayNha(chu, nha) {
  const ten = (nha?.chinh?.ten || "Groq") + (nha?.du_phong ? ` / ${nha.du_phong.ten}` : "");
  return typeof chu === "string" ? chu.replaceAll("Groq", ten) : chu;
}
