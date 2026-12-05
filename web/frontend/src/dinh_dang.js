// Dinh dang so tien / thoi gian theo kieu Viet Nam
export function tien(x) {
  if (x === null || x === undefined || Number.isNaN(x)) return "—";
  return (Math.round(x / 1000) * 1000).toLocaleString("vi-VN") + " đ";
}

// gia ve / gia thue: diem tinh THEO THUYEN (gia_don_vi = "thuyền", vd thuyen rong song Huong) khong ghi "/người"
export function giaVe(gia, x = {}) {
  if (!gia) return "miễn phí";
  if (x.gia_don_vi === "thuyền") return `${tien(gia)}/thuyền ${x.suc_chua ? `(≤ ${x.suc_chua} khách)` : "(cả nhóm)"}`;
  return `${tien(gia)}/người`;
}

export function trieu(x) {
  if (!x) return "—";
  const t = x / 1e6;
  return (t >= 10 ? t.toFixed(0) : t.toFixed(1).replace(/\.0$/, "")).replace(".", ",") + " triệu";
}

export function ngayVN(iso) {
  if (!iso) return "";
  const [y, m, d] = iso.split("-");
  return `${d}/${m}/${y}`;
}

export function congNgay(iso, n) {
  const [y, m, d] = iso.split("-").map(Number);
  const x = new Date(Date.UTC(y, m - 1, d + n));          // tinh theo UTC de khong lech ngay o mui gio +7
  return x.toISOString().slice(0, 10);
}

export function thangCuaNgay(iso) {
  return Number(iso.slice(5, 7));
}

// ngay HOM NAY theo gio may nguoi dung (khong dung toISOString - lech ngay truoc 7:00 sang o mui gio +7)
export function homNayISO(d = new Date()) {
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
}
