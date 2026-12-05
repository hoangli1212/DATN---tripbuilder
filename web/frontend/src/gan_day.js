// LICH SU GAN DAY (01/12/2026): cau ke chuyen di (trang chinh) va cau tim noi di (Kham pha) gan day - CHI luu tren trinh
// duyet nay (localStorage), khong gui may chu; nguoi dung xoa duoc bang mot nut. Moi loai toi da 5 muc, moi nhat truoc,
// bo trung (khong phan biet hoa thuong / khoang trang). Trinh duyet chan luu tru (che do rieng tu...) -> danh sach rong.
const KHOA = { cau: "tb_gan_day_cau", tim: "tb_gan_day_tim" };
export const TOI_DA_GAN_DAY = 5;

export function docGanDay(loai) {
  try {
    const x = JSON.parse(localStorage.getItem(KHOA[loai]) || "[]");
    return Array.isArray(x) ? x.filter((s) => typeof s === "string" && s.trim()).slice(0, TOI_DA_GAN_DAY) : [];
  } catch {
    return [];
  }
}

export function themGanDay(loai, s) {
  const t = String(s || "").trim().replace(/\s+/g, " ");
  if (!t || t.length > 300) return docGanDay(loai);
  const ds = [t, ...docGanDay(loai).filter((x) => x.toLowerCase() !== t.toLowerCase())].slice(0, TOI_DA_GAN_DAY);
  try {
    localStorage.setItem(KHOA[loai], JSON.stringify(ds));
  } catch {
    /* khong luu duoc thi thoi - van tra danh sach cho lan hien nay */
  }
  return ds;
}

export function xoaGanDay(loai) {
  try {
    localStorage.removeItem(KHOA[loai]);
  } catch {
    /* bo qua */
  }
  return [];
}
