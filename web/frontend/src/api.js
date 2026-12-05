// Goi backend FastAPI. Moi trinh duyet co mot ma phien ngau nhien (localStorage) gui kem header X-Phien de may chu
// giu ho so so thich va lich trinh dang xem cua rieng nguoi do.
function maPhien() {
  try {
    let m = localStorage.getItem("ma_phien");
    if (!m) {
      m = (crypto.randomUUID ? crypto.randomUUID() : String(Math.random()).slice(2)).replace(/-/g, "").slice(0, 16);
      localStorage.setItem("ma_phien", m);
    }
    return m;
  } catch {
    return "khach";
  }
}

export const PHIEN = maPhien();

async function goi(duong, du_lieu, phuong_thuc) {
  const r = await fetch("/api/" + duong, {
    method: phuong_thuc || (du_lieu === undefined ? "GET" : "POST"),
    headers: { "Content-Type": "application/json", "X-Phien": PHIEN },
    credentials: "same-origin",                     // cookie dang nhap (HttpOnly) do may chu dat
    body: du_lieu === undefined ? undefined : JSON.stringify(du_lieu),
  });
  if (r.headers.get("X-Ngoai-Tuyen")) window.dispatchEvent(new Event("ngoai-tuyen"));   // ban luu cua service worker
  if (!r.ok) {
    let chi_tiet = "";
    try {
      chi_tiet = (await r.json()).detail;
    } catch {
      /* khong co noi dung */
    }
    const loi = new Error(typeof chi_tiet === "string" && chi_tiet ? chi_tiet : `Lỗi máy chủ (${r.status})`);
    loi.ma = r.status;
    throw loi;
  }
  const kq = await r.json();
  // lich dang xem vua doi (lap / sua / hoan tac / keo tha / tro ly / mo lich da luu) -> the "Hom nay" lam moi
  if (DOI_LICH.test(duong)) setTimeout(() => window.dispatchEvent(new Event("lich:doi")), 0);
  return kq;
}
// TRO LY TRA LOI DAN (22/11/2026): POST /api/chat_dong -> doc luong Server-Sent Events (sse-starlette dung "\r\n");
// moi su kien JSON -> onSuKien; tra ve su kien "xong" (ket qua da loc nhu /api/chat). Loi HTTP -> Error co .ma
// signal (02/12/2026): AbortController cua nut "Dung" - ngat ket noi -> may chu dung vong lap, khong goi them mo hinh
export async function chatDong(du_lieu, onSuKien, signal) {
  const r = await fetch("/api/chat_dong", {
    method: "POST",
    headers: { "Content-Type": "application/json", "X-Phien": PHIEN, Accept: "text/event-stream" },
    credentials: "same-origin",
    body: JSON.stringify(du_lieu),
    signal,
  });
  if (!r.ok || !r.body || !(r.headers.get("content-type") || "").includes("text/event-stream")) {
    let chi_tiet = "";
    try {
      chi_tiet = (await r.json()).detail;
    } catch {
      /* khong co noi dung */
    }
    const loi = new Error(typeof chi_tiet === "string" && chi_tiet ? chi_tiet : `Lỗi máy chủ (${r.status})`);
    loi.ma = r.status;
    throw loi;
  }
  const doc = r.body.pipeThrough(new TextDecoderStream()).getReader();
  let dem = "";
  let xong = null;
  for (;;) {
    const { done, value } = await doc.read();
    if (done) break;
    dem = (dem + value).replace(/\r\n/g, "\n");
    let i;
    while ((i = dem.indexOf("\n\n")) >= 0) {
      const khoi = dem.slice(0, i);
      dem = dem.slice(i + 2);
      const du = khoi.split("\n").filter((d) => d.startsWith("data:")).map((d) => d.slice(5).replace(/^ /, "")).join("\n");
      if (!du) continue;                              // dong ": ping" giu ket noi
      let e;
      try {
        e = JSON.parse(du);
      } catch {
        continue;
      }
      if (e.loai === "xong") xong = e;
      else onSuKien?.(e);
    }
  }
  if (!xong) throw Object.assign(new Error("Mất kết nối khi trợ lý đang trả lời"), { ma: 0 });
  setTimeout(() => window.dispatchEvent(new Event("lich:doi")), 0);   // tro ly co the da sua / lap lich
  return xong;
}

// NHAN DANG GIONG NOI TREN MAY CHU (PhoWhisper, 22/11/2026): gui doan ghi am (Blob) -> chu tieng Viet
export async function guiGhiAm(blob) {
  const r = await fetch("/api/giong_noi", {
    method: "POST", headers: { "Content-Type": blob.type || "audio/webm", "X-Phien": PHIEN }, credentials: "same-origin", body: blob,
  });
  if (!r.ok) {
    let chi_tiet = "";
    try {
      chi_tiet = (await r.json()).detail;
    } catch {
      /* khong co noi dung */
    }
    throw Object.assign(new Error(typeof chi_tiet === "string" && chi_tiet ? chi_tiet : `Lỗi máy chủ (${r.status})`), { ma: r.status });
  }
  return (await r.json()).chu || "";
}

// GUI TEP THO (24/11/2026): GPX / KML / KMZ, .ics -> may chu doc trong bo nho, khong luu tep
async function guiTep(duong, tep) {
  const r = await fetch("/api/" + duong, {
    method: "POST", headers: { "Content-Type": "application/octet-stream", "X-Phien": PHIEN }, credentials: "same-origin", body: tep,
  });
  if (!r.ok) {
    let chi_tiet = "";
    try {
      chi_tiet = (await r.json()).detail;
    } catch {
      /* khong co noi dung */
    }
    throw Object.assign(new Error(typeof chi_tiet === "string" && chi_tiet ? chi_tiet : `Lỗi máy chủ (${r.status})`), { ma: r.status });
  }
  return r.json();
}

const DOI_LICH = /^(mot_cau|lap_lich|hanh_dong|hoan_tac|sap_xep|lap_lai_hom_nay|sua_bang_cau|chat|tk\/lich\/\d+\/(mo|lap_lai_du_bao)|tk\/yeu_thich\/lap_lich)$/;

export const api = {
  trangThai: () => goi("trang_thai"),
  // ban do (22/11/2026): duong di that (OSRM / Valhalla), vung di duoc trong X phut (Valhalla), dich vu dang bat
  duongDi: (toa_do, phuong_tien) => goi("duong_di", { toa_do, phuong_tien }),
  vungDiDuoc: (lat, lon, phut = 15, che_do = "pedestrian") =>
    goi(`vung_di_duoc?lat=${lat}&lon=${lon}&phut=${phut}&che_do=${encodeURIComponent(che_do)}`),
  dichVuBanDo: () => goi("dich_vu_ban_do"),
  banDoNgoaiTuyen: () => goi("ban_do_ngoai_tuyen"),
  diaChi: (q) => goi(`dia_chi?q=${encodeURIComponent(q)}`),
  giongNoiBat: () => goi("giong_noi/bat"),
  // nhac chuyen di qua thong bao day (Web Push)
  dayKhoa: () => goi("day/khoa"),
  dayDangKy: (sub) => goi("day/dang_ky", sub),
  dayHuy: (endpoint) => goi("day/huy", { endpoint }),
  dayThu: () => goi("day/thu", {}),
  choOQuanh: (vung, lat, lon, hang_ks = "3sao") =>
    goi(`cho_o_quanh?vung=${encodeURIComponent(vung)}&lat=${lat}&lon=${lon}&hang_ks=${encodeURIComponent(hang_ks || "3sao")}`),
  khoiTao: () => goi("khoi_tao"),
  dongY: (dong_y) => goi("dong_y", { dong_y }),
  tim: (cau, thang = null) => goi("tim", { cau, thang }),
  ghiChonTim: (d) => goi("ghi/chon_vung_tim", d).catch(() => {}),
  goiYVung: (d) => goi("goi_y_vung", d),
  diaDiemVung: (d) => goi("dia_diem_vung", d),
  chonDiem: (ma, chon) => goi("chon_diem", { ma, chon }),
  uocTinh: (d) => goi("uoc_tinh", d),
  lapLich: (d) => goi("lap_lich", d),
  motCau: (d) => goi("mot_cau", d),
  hanhDong: (d) => goi("hanh_dong", d),
  nhaAI: () => goi("tro_ly/nha_cung_cap"),
  // tim ve xe / tau / may bay (04/12/2026, tim_ve.py) - app khong ban ve
  timVe: (d) => goi("tim_ve?" + q(d)),
  timVeWeb: (tu, den, loai) => goi("tim_ve/web?" + q({ tu, den, loai })),
  timVeMayBay: (di, den, ngay) => goi("tim_ve/may_bay?" + q({ di, den, ngay })),
  timVeTrangThai: () => goi("tim_ve/trang_thai"),
  suaBangCau: (cau, ap_dung = false) => goi("sua_bang_cau", { cau, ap_dung }),
  chot: (sao) => goi("chot", { sao }),
  soSanhTao: (d) => goi("so_sanh/tao", d),
  soSanhChon: (d) => goi("so_sanh/chon", d),
  khaoSatCau: () => goi("khao_sat"),
  aiTongQuan: () => goi("ai_tong_quan"),
  aiGiupGi: () => goi("ai_giup_gi"),
  viSao: (ma) => goi(`vi_sao/${ma}`),
  lapLaiHomNay: (d) => goi("lap_lai_hom_nay", d),
  thoiTiet: (vung) => goi(`thoi_tiet/${encodeURIComponent(vung)}`),
  thongBao: () => goi("thong_bao"),
  timDiem: (vung, q) => goi(`tim_diem?vung=${encodeURIComponent(vung)}&q=${encodeURIComponent(q)}`),
  khaoSat: (d) => goi("khao_sat", d),
  soSanhTheCham: (vung) => goi("so_sanh/the_cham?vung=" + encodeURIComponent(vung)),
  chat: (d) => goi("chat", d),
  // nut Huu ich / Chua dung duoi cau tra loi: may chu chi cong dem (khong luu noi dung, ma phien)
  chatDanhGia: (d) => goi("chat_danh_gia", d),
  // tien ich (22/11/2026): giu lich khi tai lai, hoan tac, keo tha, man hinh Hom nay, lich mau
  lichHienTai: () => goi("lich_hien_tai"),
  hoanTac: (so_thich = []) => goi("hoan_tac", { so_thich }),
  sapXep: (ngay, so_thich = []) => goi("sap_xep", { ngay, so_thich }),
  homNay: (ngay) => goi(`hom_nay?ngay=${encodeURIComponent(ngay)}`),
  lichMau: (thang) => goi(`lich_mau?thang=${thang || 0}`),
  linkXuat: (kieu) => `/api/xuat/${kieu}?phien=${PHIEN}`,
  // 22/11/2026: gan toi (vi tri gui bang POST, khong luu), ty gia tham khao (ExchangeRate-API, luu dem 12 gio)
  ganToi: (lat, lon, loai = "tat_ca", bk = 2) => goi("gan_toi", { lat, lon, loai, bk }),
  tyGia: () => goi("ty_gia"),
  // 23/11/2026: thang nen di (khi hau ERA5 + ngay le), di dau gan nha
  thangNenDi: (vung) => goi(`thang_nen_di?vung=${encodeURIComponent(vung)}`),
  diDauGan: (d) => goi("di_dau_gan", d),
  // 24/11/2026: nhap diem tu GPX / KML / KMZ, di ngay vai gio
  nhapDiem: (tep) => guiTep(`nhap_diem?ten=${encodeURIComponent(tep.name || "")}`, tep),
  diNgay: (d) => goi("di_ngay", d),
  // 01/12/2026: di tiep dau (mo hinh goi y diem tiep theo; vi tri POST, khong luu) + ghi hang goi y duoc chon (khi dong y)
  diTiep: (d) => goi("di_tiep", d),
  // 📷 DAY LA DAU? (03/12/2026): gui anh (multipart) -> diem app khop nhat; anh khong duoc luu tren may chu
  nhanDienAnh: async (tep) => {
    const fd = new FormData();
    fd.append("anh", tep);
    const r = await fetch("/api/nhan_dien_anh", { method: "POST", body: fd, headers: { "X-Phien": PHIEN }, credentials: "same-origin" });
    if (!r.ok) {
      let m = "";
      try {
        m = (await r.json()).detail;
      } catch {
        /* khong phai JSON */
      }
      throw new Error(m || `Lỗi ${r.status}`);
    }
    return r.json();
  },
  ghiChonDiTiep: (d) => goi("ghi/chon_di_tiep", d).catch(() => {}),
  // 25/11/2026: tim nhanh toan app, so sanh vung
  timNhanh: (q) => goi(`tim_nhanh?q=${encodeURIComponent(q)}`),
  soSanhVung: (vung, thang, tu = "") =>
    goi(`so_sanh_vung?vung=${encodeURIComponent(vung.join(","))}&thang=${thang || ""}&tu=${encodeURIComponent(tu)}`),
};

const q = (d) => new URLSearchParams(Object.entries(d).filter(([, v]) => v !== "" && v != null)).toString();

// ---------------------------------------------------------------- tai khoan
export const tk = {
  googleBat: () => goi("tk/google/bat"),
  toi: () => goi("tk/toi"),
  emailBat: () => goi("tk/email_bat"),
  quenMatKhau: (email) => goi("tk/quen_mat_khau", { email }),
  datLaiMatKhau: (token, mat_khau_moi) => goi("tk/dat_lai_mat_khau", { token, mat_khau_moi }),
  dangKy: (d) => goi("tk/dang_ky", d),
  dangNhap: (d) => goi("tk/dang_nhap", d),
  dangXuat: (tat_ca = false) => goi(`tk/dang_xuat${tat_ca ? "?tat_ca=true" : ""}`, {}),
  suaHoSo: (ten) => goi("tk/toi", { ten }, "PUT"),
  doiMatKhau: (mat_khau_cu, mat_khau_moi) => goi("tk/doi_mat_khau", { mat_khau_cu, mat_khau_moi }),
  xoa: (mat_khau) => goi("tk/xoa", { mat_khau }),
  xoaHoSoSoThich: () => goi("tk/ho_so_so_thich", undefined, "DELETE"),
  linkXuatDuLieu: "/api/tk/xuat_du_lieu",
  dsLich: () => goi("tk/lich"),
  luuLich: (d) => goi("tk/lich", d),
  xemLich: (id) => goi(`tk/lich/${id}`),
  moLich: (id) => goi(`tk/lich/${id}/mo`, {}),
  duBaoLich: (id) => goi(`tk/lich/${id}/du_bao`),
  canhBaoDuBao: () => goi("tk/canh_bao_du_bao"),
  lapLaiDuBao: (id) => goi(`tk/lich/${id}/lap_lai_du_bao`, {}),
  binhChonLich: (id) => goi(`tk/lich/${id}/binh_chon`),
  doiTenLich: (id, ten) => goi(`tk/lich/${id}`, { ten }, "PATCH"),
  xoaLich: (id) => goi(`tk/lich/${id}`, undefined, "DELETE"),
  // CUNG SUA LICH (03/12/2026)
  cungSua: (id) => goi(`tk/lich/${id}/cung_sua`),
  phienBanLich: (id) => goi(`tk/lich/${id}/cung_sua?gon=true`),
  batCungSua: (id, doi = false) => goi(`tk/lich/${id}/cung_sua${doi ? "?doi=true" : ""}`, {}),
  tatCungSua: (id) => goi(`tk/lich/${id}/cung_sua`, undefined, "DELETE"),
  xoaThanhVienSua: (id, id_tv) => goi(`tk/lich/${id}/cung_sua/${id_tv}`, undefined, "DELETE"),
  thamGiaCungSua: (ma) => goi(`cung_sua/${encodeURIComponent(ma)}`, {}),
  baoLoi: (d) => goi("tk/bao_loi", d),
  dsBaoLoi: () => goi("tk/bao_loi"),
  yeuThich: () => goi("tk/yeu_thich"),
  tienIch: (id) => goi(`tk/lich/${id}/tien_ich`),
  chiaSe: (id, bat) => goi(`tk/lich/${id}/chia_se`, { bat }),
  doiChiaSe: (id) => goi(`tk/lich/${id}/chia_se/doi`, {}),
  chiTieu: (id) => goi(`tk/lich/${id}/chi_tieu`),
  datThanhVien: (id, ds) => goi(`tk/lich/${id}/thanh_vien`, { ds }, "PUT"),
  luuChiTieu: (id, d, id_ct) => goi(`tk/lich/${id}/chi_tieu${id_ct ? "?id=" + id_ct : ""}`, d),
  xoaChiTieu: (id, id_ct) => goi(`tk/lich/${id}/chi_tieu/${id_ct}`, undefined, "DELETE"),
  hanhLy: (id) => goi(`tk/lich/${id}/hanh_ly`),
  goiYHanhLy: (id) => goi(`tk/lich/${id}/hanh_ly/goi_y`, {}),
  themHanhLy: (id, d) => goi(`tk/lich/${id}/hanh_ly`, d),
  tickHanhLy: (id, id_hl, xong) => goi(`tk/lich/${id}/hanh_ly/${id_hl}`, { xong }, "PATCH"),
  xoaHanhLy: (id, id_hl) => goi(`tk/lich/${id}/hanh_ly/${id_hl}`, undefined, "DELETE"),
  datCho: (id) => goi(`tk/lich/${id}/dat_cho`),
  luuDatCho: (id, d, id_dc) => goi(`tk/lich/${id}/dat_cho${id_dc ? "?id=" + id_dc : ""}`, d),
  xoaDatCho: (id, id_dc) => goi(`tk/lich/${id}/dat_cho/${id_dc}`, undefined, "DELETE"),
  // 22/11/2026: nhat ky chuyen di, san sang cho chuyen di, hanh trinh cua toi, lap lich tu yeu thich
  ghiChu: (id) => goi(`tk/lich/${id}/ghi_chu`),
  luuGhiChu: (id, d, id_gc) => goi(`tk/lich/${id}/ghi_chu${id_gc ? "?id=" + id_gc : ""}`, d),
  xoaGhiChu: (id, id_gc) => goi(`tk/lich/${id}/ghi_chu/${id_gc}`, undefined, "DELETE"),
  sanSang: (id) => goi(`tk/lich/${id}/san_sang`),
  hanhTrinh: (tat_ca = false) => goi(`tk/hanh_trinh${tat_ca ? "?tat_ca=true" : ""}`),
  lapTuYeuThich: (d) => goi("tk/yeu_thich/lap_lich", d),
  // 24/11/2026: luu nhieu yeu thich, nhap dat cho tu .ics, binh chon ngay di
  yeuThichNhieu: (ma) => goi("tk/yeu_thich/nhieu", { ma }),
  nhapIcs: (id, tep) => guiTep(`tk/lich/${id}/dat_cho/nhap_ics`, tep),
  ngayDeXuat: (id) => goi(`tk/lich/${id}/ngay_de_xuat`),
  datNgayDeXuat: (id, ds) => goi(`tk/lich/${id}/ngay_de_xuat`, { ds }, "PUT"),
  // 25/11/2026: anh nhat ky (may chu bo EXIF / GPS), ghi chi tieu bang 1 cau
  themAnh: (id, id_gc, tep) => guiTep(`tk/lich/${id}/ghi_chu/${id_gc}/anh`, tep),
  linkAnh: (ma) => `/api/tk/anh_nhat_ky/${ma}`,
  xoaAnh: (ma) => goi(`tk/anh_nhat_ky/${ma}`, undefined, "DELETE"),
  chiTieuNhanh: (id, cau, luu = false) => goi(`tk/lich/${id}/chi_tieu/nhanh`, { cau, luu }),
};

// ---------------------------------------------------------------- dia diem + chia se (cong khai)
export const dd = {
  chiTiet: (ma, so_thich = []) => goi(`dia_diem/${ma}?so_thich=${encodeURIComponent(so_thich.join("|"))}`),
  danhGia: (ma, sao, noi_dung) => goi(`dia_diem/${ma}/danh_gia`, { sao, noi_dung }),
  xoaDanhGia: (ma) => goi(`dia_diem/${ma}/danh_gia`, undefined, "DELETE"),
  yeuThich: (ma, co) => goi(`dia_diem/${ma}/yeu_thich`, { co }),
  xemChiaSe: (ma, k = "") => goi(`chia_se/${encodeURIComponent(ma)}?k=${encodeURIComponent(k)}`),
  binhChon: (ma, d) => goi(`chia_se/${encodeURIComponent(ma)}/binh_chon`, d),
  saoChep: (ma) => goi(`chia_se/${encodeURIComponent(ma)}/sao_chep`, {}),
  binhChonNgay: (ma, d) => goi(`chia_se/${encodeURIComponent(ma)}/binh_chon_ngay`, d),
};

// ---------------------------------------------------------------- quan tri
export const qt = {
  tongQuan: () => goi("qt/tong_quan"),
  nguoiDung: (d) => goi("qt/nguoi_dung?" + q(d)),
  suaNguoiDung: (id, d) => goi(`qt/nguoi_dung/${id}`, d, "PATCH"),
  datLaiMatKhau: (id) => goi(`qt/nguoi_dung/${id}/dat_lai_mat_khau`, {}),
  xoaNguoiDung: (id) => goi(`qt/nguoi_dung/${id}`, undefined, "DELETE"),
  baoLoi: (d) => goi("qt/bao_loi?" + q(d)),
  xuLyBao: (id, d) => goi(`qt/bao_loi/${id}`, d, "PATCH"),
  vung: () => goi("qt/vung"),
  diaDiem: (d) => goi("qt/dia_diem?" + q(d)),
  suaDiaDiem: (d) => goi("qt/dia_diem", d),
  huySua: (id) => goi(`qt/dia_diem/sua/${id}`, undefined, "DELETE"),
  giaMua: (d) => goi("qt/gia_mua?" + q(d)),
  themGiaMua: (d) => goi("qt/gia_mua", d),
  huyGiaMua: (id) => goi(`qt/gia_mua/${id}`, undefined, "DELETE"),
  giaCanKiemTra: (d) => goi("qt/gia_can_kiem_tra?" + q(d)),
  thongBao: () => goi("qt/thong_bao"),
  themThongBao: (d) => goi("qt/thong_bao", d),
  goThongBao: (id) => goi(`qt/thong_bao/${id}`, undefined, "DELETE"),
  chiPhi: (vung) => goi("qt/chi_phi?vung=" + encodeURIComponent(vung)),
  suaChiPhi: (d) => goi("qt/chi_phi", d),
  huyChiPhi: (id) => goi(`qt/chi_phi/${id}`, undefined, "DELETE"),
  diaDiemMoi: () => goi("qt/dia_diem_moi"),
  goiYDiaDiemMoi: (d) => goi("qt/dia_diem_moi/goi_y?" + q(d)),
  themDiaDiemMoi: (d) => goi("qt/dia_diem_moi", d),
  goDiaDiemMoi: (id) => goi(`qt/dia_diem_moi/${id}`, undefined, "DELETE"),
  napLai: () => goi("qt/nap_lai", {}),
  lienVung: () => goi("qt/lien_vung"),
  themLienVung: (d) => goi("qt/lien_vung", d),
  goLienVung: (id) => goi(`qt/lien_vung/${id}`, undefined, "DELETE"),
  nghiVan: (d) => goi("qt/nghi_van?" + q(d)),
  boQuaNghiVan: (d) => goi("qt/nghi_van/bo_qua", d),
  chatLuong: () => goi("qt/chat_luong"),
  hanhVi: (ngay, vung = "") => goi(`qt/hanh_vi?ngay=${Number(ngay) || 0}&vung=${encodeURIComponent(vung)}`),
  linkXuatHanhVi: (ngay, vung = "") => `/api/qt/xuat/hanh_vi?ngay=${Number(ngay) || 0}&vung=${encodeURIComponent(vung)}`,
  dsSaoLuu: () => goi("qt/sao_luu"),
  saoLuu: () => goi("qt/sao_luu", {}),
  linkSaoLuu: (ten) => `/api/qt/sao_luu/${encodeURIComponent(ten)}`,
  khoiPhuc: (ten, xac_nhan) => goi(`qt/sao_luu/${encodeURIComponent(ten)}/khoi_phuc`, { xac_nhan }),
  nhatKy: (trang) => goi("qt/nhat_ky?trang=" + trang),
  danhGia: (d) => goi("qt/danh_gia?" + q(d)),
  anDanhGia: (id, an) => goi(`qt/danh_gia/${id}`, { an }, "PATCH"),
  xoaDanhGia: (id) => goi(`qt/danh_gia/${id}`, undefined, "DELETE"),
  linkXuat: (bang) => `/api/qt/xuat/${bang}`,
  phanHoiTroLy: (trang_thai) => goi("qt/tro_ly_phan_hoi?trang_thai=" + encodeURIComponent(trang_thai)),
  xuLyPhanHoiTroLy: (id, d) => goi(`qt/tro_ly_phan_hoi/${id}`, d),
  boCauQuy: (ma) => goi(`qt/bo_cau_hoi_quy/${encodeURIComponent(ma)}`, undefined, "DELETE"),
};
