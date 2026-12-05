// SU KIEN GIUA CAC TRANG (20/11/2026): tro ly AI <-> Kham pha / Lap lich bang mot cau / chi tiet dia diem, khong phai keo
// state qua App. Ten su kien: "tro-ly:hoi" {cau}, "tro-ly:chon-vung" {ma}, "tro-ly:mo-lich" {cau, ngay_bd, ket_qua?},
// "tro-ly:lich-cap-nhat" {lich, hieu, cau} (22/11/2026: tro ly vua SUA / HOAN TAC lich dang xem).
import { api } from "./api.js";

export const phat = (ten, chi_tiet) => window.dispatchEvent(new CustomEvent(ten, { detail: chi_tiet }));

// LICH DANG XEM cua phien do trang nao hien ("mot_cau" | "kham_pha" | "tai_khoan"): cac trang deu mo cung luc (an / hien),
// may chu chi giu MOT lich dang xem -> khi tro ly sua lich, chi trang dang hien lich do cap nhat (null -> trang chinh).
export const lichChu = { ten: null };

// MO THANG 1 CHUYEN DI DA LUU o 1 muc (22/11/2026): the "San sang cho chuyen di" o trang chinh dat {id, muc} roi chuyen
// sang /tai-khoan/lich; danh sach lich da luu doc va mo chuyen do (ChuyenDi mo dung muc: dat_cho, hanh_ly...).
export const choMoChuyen = { id: null, muc: null };

// GIU LICH KHI TAI LAI TRANG (22/11/2026): hoi may chu lich dang xem cua phien MOT lan (Trang chinh + Kham pha dung chung)
let _khoi_phuc = null;
export const khoiPhucLich = () => (_khoi_phuc ||= api.lichHienTai().catch(() => ({ co: false })));

// yeu cau lap lich gan nhat (chi luu trong trinh duyet nay) -> may chu khoi dong lai mat phien van "Lap lai lich lan truoc"
const KHOA_LAN_TRUOC = "tb_lich_lan_truoc";
export function luuLanTruoc(d) {
  try {
    localStorage.setItem(KHOA_LAN_TRUOC, JSON.stringify({ ...d, luc: Date.now() }));
  } catch {
    /* trinh duyet chan luu tru -> bo qua */
  }
}
export function docLanTruoc() {
  try {
    const d = JSON.parse(localStorage.getItem(KHOA_LAN_TRUOC) || "null");
    return d && d.cau && Date.now() - (d.luc || 0) < 30 * 86400000 ? d : null;
  } catch {
    return null;
  }
}
export function xoaLanTruoc() {
  try {
    localStorage.removeItem(KHOA_LAN_TRUOC);
  } catch {
    /* bo qua */
  }
}
