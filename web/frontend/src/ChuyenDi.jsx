// KHONG GIAN CHUYEN DI (lich da luu): lich trinh + so chi tieu & chia tien nhom (Splitwise / Wanderlog), danh sach hanh
// ly goi y (PackPoint), dat cho & ghi chu (TripIt), chia se link chi xem (Wanderlog), so khan cap.
import { lazy, Suspense, useCallback, useEffect, useState } from "react";
import { MAU_NHOM } from "./bieu_do_nhe.jsx";
import { tk } from "./api.js";
import { tien } from "./dinh_dang.js";
import { HopThoai } from "./tai_khoan.jsx";
import { tt as _t } from "./giao_dien.jsx";
import { GuiViTri, ThietYeuKhanCap } from "./GanToi.jsx";
import { QuyDoiTien } from "./QuyDoiTien.jsx";
import NhatKy from "./NhatKy.jsx";
import { DeXuatNgay } from "./BinhChonNgay.jsx";
import { BT, boBieuTuong, bt } from "./bieu_tuong.jsx";

// 📅 1 dat cho -> tep .ics co BAO TRUOC (may bay 3 gio, khach san 2 gio, con lai 1 gio) de them vao lich dien thoai
function icsDatCho(x, ten_loai) {
  const dinh = (s) => (s || "").replace(/[-:]/g, "").slice(0, 13).padEnd(13, "0") + "00";
  const thoat = (s) => String(s || "").replace(/\\/g, "\\\\").replace(/\n/g, "\\n").replace(/([,;])/g, "\\$1");
  const truoc = x.loai === "bay" ? "-PT3H" : x.loai === "khach_san" ? "-PT2H" : "-PT1H";
  const kt = x.ket_thuc || x.bat_dau;
  const dong = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//tripbuilder//dat cho//VI", "BEGIN:VEVENT",
    `UID:dat-cho-${x.id}@tripbuilder`, `DTSTAMP:${new Date().toISOString().replace(/[-:]/g, "").slice(0, 15)}Z`,
    `DTSTART;TZID=Asia/Ho_Chi_Minh:${dinh(x.bat_dau)}`, `DTEND;TZID=Asia/Ho_Chi_Minh:${dinh(kt)}`,
    `SUMMARY:${thoat(`${ten_loai} · ${x.ten}`)}`, x.dia_chi ? `LOCATION:${thoat(x.dia_chi)}` : null,
    `DESCRIPTION:${thoat([x.ma_dat_cho ? `Mã đặt chỗ: ${x.ma_dat_cho}` : "", x.ghi_chu || ""].filter(Boolean).join("\n"))}`,
    "BEGIN:VALARM", "ACTION:DISPLAY", `TRIGGER:${truoc}`, `DESCRIPTION:${thoat(x.ten)}`, "END:VALARM", "END:VEVENT", "END:VCALENDAR"];
  const url = URL.createObjectURL(new Blob([dong.filter(Boolean).join("\r\n")], { type: "text/calendar;charset=utf-8" }));
  const a = Object.assign(document.createElement("a"), { href: url, download: `dat-cho-${x.id}.ics` });
  document.body.appendChild(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

// 📥 NHAP DAT CHO TU TEP .ics (TripIt): may chu doc -> ban nhap; nguoi dung chon muc roi luu nhu them tay
function NhapIcs({ id, loai_dat, onXong, bao }) {
  const [nhap, datNhap] = useState(null);           // [{...ban nhap, chon}]
  const [ban, datBan] = useState(false);
  async function chonTep(e) {
    const tep = e.target.files?.[0];
    e.target.value = "";
    if (!tep) return undefined;
    try {
      const r = await tk.nhapIcs(id, tep);
      if (!r.ds.length) return bao(_t("Tệp không có sự kiện nào"), "loi");
      datNhap(r.ds.map((x) => ({ ...x, chon: true })));
    } catch (e2) {
      bao(e2.message, "loi");
    }
    return undefined;
  }
  async function luu() {
    datBan(true);
    let ds = null;
    try {
      for (const x of nhap.filter((y) => y.chon)) {
        const { chon: _, ...g } = x;
        ds = (await tk.luuDatCho(id, { ...g, so_tien: null })).ds;
      }
      if (ds) onXong(ds);
      bao(_t("Đã thêm đặt chỗ từ tệp lịch"));
      datNhap(null);
    } catch (e) {
      bao(e.message, "loi");
    } finally {
      datBan(false);
    }
  }
  return (
    <>
      <label className="nut nut-nho nut-vien nhap-tep" title={_t("Tệp .ics trong email xác nhận vé / phòng, hoặc xuất từ Google / Outlook Calendar")}>
        <BT e="📥" /> {_t("Nhập từ tệp .ics")}
        <input type="file" accept=".ics,text/calendar" onChange={chonTep} hidden />
      </label>
      {nhap && (
        <HopThoai tieu_de={_t("Đặt chỗ đọc được từ tệp lịch")} onDong={() => datNhap(null)} rong={560}>
          <p className="nho">{_t("Kiểm tra lại loại và giờ trước khi lưu – loại được đoán theo từ khóa.")}</p>
          <ul className="nhap-ds">
            {nhap.map((x, i) => (
              <li key={i}>
                <label>
                  <input type="checkbox" checked={x.chon} onChange={(e) => datNhap(nhap.map((y, j) => (j === i ? { ...y, chon: e.target.checked } : y)))} />{" "}
                  <select value={x.loai} onChange={(e) => datNhap(nhap.map((y, j) => (j === i ? { ...y, loai: e.target.value } : y)))}
                          aria-label={_t("Loại")}>
                    {Object.entries(loai_dat).map(([k, t]) => <option key={k} value={k}>{boBieuTuong(t)}</option>)}
                  </select>{" "}
                  <b>{x.ten}</b>
                </label>
                <span className="nho">{x.bat_dau ? x.bat_dau.replace("T", " ") : _t("không có giờ")}{x.ma_dat_cho ? ` · ${_t("mã")} ${x.ma_dat_cho}` : ""}{x.dia_chi ? ` · ${x.dia_chi}` : ""}</span>
              </li>
            ))}
          </ul>
          <button className="nut nut-chinh day-du" disabled={ban || !nhap.some((x) => x.chon)} onClick={luu}>
            {_t("Lưu")} {nhap.filter((x) => x.chon).length} {_t("mục")}
          </button>
        </HopThoai>
      )}
    </>
  );
}

// ✍️ GHI CHI TIEU BANG MOT CAU (25/11/2026): "bún bò 90k Lan trả" -> xem truoc (may chu doc bang luat) -> Enter de luu
const TEN_HM = { an_uong: "🍜 Ăn uống", luu_tru: "🛏️ Lưu trú", di_chuyen: "🚕 Di chuyển", ve: "🎟️ Vé", mua_sam: "🛍️ Mua sắm", khac: "📦 Khác" };

function GhiNhanh({ id, onLuu, bao }) {
  const [cau, datCau] = useState("");
  const [xem, datXem] = useState(null);
  const [loi, datLoi] = useState("");
  useEffect(() => {
    if (cau.trim().length < 3) {
      datXem(null);
      datLoi("");
      return undefined;
    }
    let huy = false;
    const h = setTimeout(() => {
      tk.chiTieuNhanh(id, cau.trim(), false).then((r) => !huy && (datXem(r.ban_nhap), datLoi("")))
        .catch((e) => !huy && (datXem(null), datLoi(e.message)));
    }, 350);
    return () => {
      huy = true;
      clearTimeout(h);
    };
  }, [cau, id]);
  async function luu(e) {
    e.preventDefault();
    if (!xem) return;
    try {
      const r = await tk.chiTieuNhanh(id, cau.trim(), true);
      onLuu(r.so);
      bao(`${_t("Đã ghi")} ${tien(r.ban_nhap.so_tien)} – ${r.ban_nhap.mo_ta || _t(TEN_HM[r.ban_nhap.hang_muc])}`);
      datCau("");
    } catch (e2) {
      bao(e2.message, "loi");
    }
  }
  return (
    <form className="ghi-nhanh" onSubmit={luu}>
      <label className="o-nhap">
        <span><BT e="✍" /> {_t("Ghi nhanh bằng một câu")}</span>
        <input value={cau} maxLength={200} onChange={(e) => datCau(e.target.value)}
               placeholder={_t("vd: bún bò 2 người 90k Lan trả, khách sạn 1tr2 hôm qua, taxi 120.000")} />
      </label>
      {xem && (
        <p className="nho gn-xem" role="status">
          {bt(_t(TEN_HM[xem.hang_muc]))} · <b>{tien(xem.so_tien)}</b>{xem.doan_don_vi ? ` (${_t("hiểu là nghìn đồng")})` : ""}
          {xem.mo_ta ? ` · ${xem.mo_ta}` : ""} · {xem.nguoi_tra} {_t("trả")} · {_t("chia")} {xem.chia_cho.length} ·{" "}
          {xem.ngay.slice(8, 10)}/{xem.ngay.slice(5, 7)}{" "}
          <button className="nut nut-nho nut-chinh"><BT e="↵" /> {_t("Ghi")}</button>
        </p>
      )}
      {loi && cau.trim().length >= 3 && <p className="nho">{loi}</p>}
    </form>
  );
}

// ⬇️ chi tieu -> CSV (Splitwise "export"): mo duoc bang Excel / Google Sheets (BOM UTF-8)
function xuatCsv(d, id) {
  const o = (v) => `"${String(v ?? "").replace(/"/g, '""')}"`;
  const dong = [["Ngày", "Hạng mục", "Mô tả", "Số tiền (đ)", "Người trả", "Chia cho"].map(o).join(",")];
  for (const x of d.ds) {
    dong.push([x.ngay, d.hang_muc[x.hang_muc] || x.hang_muc, x.mo_ta, Math.round(x.so_tien), x.nguoi_tra,
      (x.chia_cho || []).join("; ")].map(o).join(","));
  }
  const url = URL.createObjectURL(new Blob(["\ufeff" + dong.join("\r\n")], { type: "text/csv;charset=utf-8" }));
  const a = Object.assign(document.createElement("a"), { href: url, download: `chi-tieu-chuyen-di-${id}.csv` });
  document.body.appendChild(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

// 💸 CHI THEO NGAY (TravelSpend): du kien (chi phi rieng cua ngay + phan chia deu khoan chung) so voi da chi
function ChiTheoNgayBang({ d }) {
  if (!d.theo_ngay?.length) return null;
  const hn = new Date();
  const hom_nay = `${hn.getFullYear()}-${String(hn.getMonth() + 1).padStart(2, "0")}-${String(hn.getDate()).padStart(2, "0")}`;
  return (
    <details className="ct-theo-ngay" open={d.theo_ngay.some((x) => x.ngay === hom_nay) || undefined}>
      <summary><BT e="💸" /> {_t("Theo ngày: dự kiến và đã chi")}{d.tb_nguoi_ngay ? ` · ${_t("trung bình")} ${tien(d.tb_nguoi_ngay)}/${_t("người")}/${_t("ngày")}` : ""}</summary>
      <table className="bang">
        <thead><tr><th>{_t("Ngày")}</th><th className="phai">{_t("Dự kiến")}</th><th className="phai">{_t("Đã chi")}</th><th className="phai">{_t("Còn")}</th></tr></thead>
        <tbody>
          {d.theo_ngay.map((x) => (
            <tr key={x.ngay} className={x.ngay === hom_nay ? "hom-nay-dong" : ""}>
              <td>{_t("Ngày")} {x.so} · {x.ngay.slice(8, 10)}/{x.ngay.slice(5, 7)}{x.ngay === hom_nay ? ` (${_t("hôm nay")})` : ""}</td>
              <td className="phai">{tien(x.du_kien)}</td>
              <td className="phai">{x.thuc_te ? tien(x.thuc_te) : "–"}</td>
              <td className={`phai ${x.con < 0 ? "canh-chu" : ""}`}>{x.thuc_te ? <>{x.con < 0 ? <><BT e="⚠" /> </> : ""}{tien(x.con)}</> : "–"}</td>
            </tr>
          ))}
        </tbody>
      </table>
      <p className="nho">{_t("Dự kiến mỗi ngày = vé + đi lại trong ngày theo lịch + phần chia đều tiền ở, ăn, đi lại xa.")}</p>
    </details>
  );
}

// mau hang muc = bang mau bieu do chung (bieu_do_nhe.jsx, da kiem tra mu mau sang / toi) -> cung mau voi lich
const MAU_HM = MAU_NHOM;
const BieuDoCot = lazy(() => import("./BieuDo.jsx"));
const MaQR = lazy(() => import("./AnhLichTrinh.jsx").then((m) => ({ default: m.MaQR })));

// tong chi theo NGAY: moi ngay cua chuyen (ke ca ngay chua chi) + ngay ngoai chuyen co ghi chi
function chiTheoNgay(d) {
  const cong = {};
  for (const x of d.ds) {
    const k = x.ngay ? String(x.ngay).slice(0, 10) : "";
    cong[k] = (cong[k] || 0) + Number(x.so_tien || 0);
  }
  const ngay = [];
  if (d.ngay_bat_dau && d.so_ngay) {
    const t0 = new Date(`${d.ngay_bat_dau}T00:00:00`);
    for (let i = 0; i < d.so_ngay; i++) {
      const t = new Date(t0);
      t.setDate(t0.getDate() + i);
      ngay.push(`${t.getFullYear()}-${String(t.getMonth() + 1).padStart(2, "0")}-${String(t.getDate()).padStart(2, "0")}`);
    }
  }
  const tat = [...new Set([...ngay, ...Object.keys(cong).filter(Boolean)])].sort();
  const ds = tat.map((k) => ({ nhan: k.slice(8, 10) + "/" + k.slice(5, 7), gia_tri: Math.round(cong[k] || 0) }));
  if (cong[""]) ds.push({ nhan: _t("Không ghi ngày"), gia_tri: Math.round(cong[""]) });
  return ds;
}

// ---------------------------------------------------------------- chi tieu
function ChiTieu({ id, bao }) {
  const [d, datD] = useState(null);
  const [hop, datHop] = useState(null);         // khoan dang sua / them
  const [sua_tv, datSuaTv] = useState(null);
  const tai = useCallback(() => tk.chiTieu(id).then(datD).catch((e) => bao(e.message, "loi")), [id, bao]);
  useEffect(() => {
    tai();
  }, [tai]);
  if (!d) return <div className="the khung-cho" style={{ height: 220 }} />;
  const ti_le = d.ngan_sach ? Math.round((d.tong / d.ngan_sach) * 100) : 0;
  const mo_them = () => datHop({ hang_muc: "an_uong", so_tien: "", mo_ta: "", ngay: new Date().toISOString().slice(0, 10),
    nguoi_tra: d.thanh_vien[0], chia_cho: [...d.thanh_vien] });
  async function luu(e) {
    e.preventDefault();
    try {
      const { id: id_ct, ...g } = hop;
      datD(await tk.luuChiTieu(id, { ...g, so_tien: Number(g.so_tien) }, id_ct));
      datHop(null);
    } catch (e2) {
      bao(e2.message, "loi");
    }
  }
  return (
    <div className="ct-khoi">
      <GhiNhanh id={id} onLuu={datD} bao={bao} />
      <div className="luoi-so">
        <div className="o-so"><span className="nho">{_t("Đã chi")}</span><b>{tien(d.tong)}</b>
          <span className="nho">{ti_le}% ngân sách {tien(d.ngan_sach)}</span></div>
        <div className="o-so"><span className="nho">{_t("Dự kiến của lịch")}</span><b>{tien(d.du_kien_tong)}</b>
          <span className="nho">{d.tong > d.du_kien_tong ? `vượt ${tien(d.tong - d.du_kien_tong)}` : `còn ${tien(d.du_kien_tong - d.tong)}`}</span></div>
        <div className="o-so"><span className="nho">{_t("Nhóm")}</span><b>{d.thanh_vien.length} người</b>
          <button className="nut-chu" onClick={() => datSuaTv(d.thanh_vien.join("\n"))}>{_t("Sửa thành viên")}</button></div>
      </div>
      <div className="thanh-ngan-sach-sang" aria-label={`Đã chi ${ti_le}% ngân sách`}>
        <div style={{ width: `${Math.min(100, ti_le)}%`, background: ti_le > 100 ? "#b42318" : "var(--chinh)" }} />
      </div>
      <div className="luoi luoi-2">
        <section className="the the-than">
          <h4>{_t("Theo hạng mục (thực tế / dự kiến)")}</h4>
          {d.theo_hang_muc.filter((x) => x.thuc_te || x.du_kien).map((x) => {
            const max = Math.max(x.thuc_te, x.du_kien, 1);
            return (
              <div key={x.ma} className="hm-dong">
                <span>{x.ten}</span>
                <div className="thanh-nen"><div style={{ width: `${(x.thuc_te / max) * 100}%`, background: MAU_HM[x.ma] }} /></div>
                <span className="nho">{tien(x.thuc_te)}{x.du_kien ? ` / ${tien(x.du_kien)}` : ""}</span>
              </div>
            );
          })}
          {!d.tong && <p className="nho">{_t("Chưa có khoản chi nào.")}</p>}
          {d.tong > 0 && (
            <Suspense fallback={<div className="khung-cho" style={{ height: 190 }} />}>
              <BieuDoCot ten={_t("Đã chi theo ngày")} ds={chiTheoNgay(d)}
                         tham_chieu={d.so_ngay ? Math.round(d.du_kien_tong / d.so_ngay) : 0}
                         nhan_tham_chieu={_t("Dự kiến TB / ngày")} />
            </Suspense>
          )}
        </section>
        <section className="the the-than">
          <h4>{_t("Chia tiền – ai trả ai")}</h4>
          <table className="bang bang-gon">
            <thead><tr><th>{_t("Thành viên")}</th><th>{_t("Đã trả")}</th><th>{_t("Phần phải chịu")}</th><th>{_t("Chênh")}</th></tr></thead>
            <tbody>
              {d.moi_nguoi.map((x) => (
                <tr key={x.ten}><td>{x.ten}</td><td>{tien(x.da_tra)}</td><td>{tien(x.phai_tra)}</td>
                  <td className={x.con >= 0 ? "xanh" : "canh-chu"}>{x.con >= 0 ? "+" : ""}{tien(x.con)}</td></tr>
              ))}
            </tbody>
          </table>
          {d.thanh_toan.length ? (
            <ul className="ds-thanh-toan">
              {d.thanh_toan.map((x, i) => <li key={i}><b>{x.tu}</b> {_t("chuyển cho")} <b>{x.den}</b> {tien(x.so_tien)}</li>)}
            </ul>
          ) : <p className="nho">{d.tong ? bt("Mọi người đã cân bằng ✅") : "Thêm khoản chi để tính."}</p>}
        </section>
      </div>
      <div className="hang-nut dau-lich">
        <h4>{_t("Các khoản chi")}</h4>
        <button className="nut nut-chinh nut-nho" onClick={mo_them}>{bt(_t("➕ Thêm khoản chi"))}</button>
      </div>
      <div className="bang-cuon">
        <table className="bang">
          <thead><tr><th>{_t("Ngày")}</th><th>{_t("Hạng mục")}</th><th>{_t("Mô tả")}</th><th>{_t("Số tiền")}</th><th>{_t("Người trả")}</th><th>Chia cho</th><th></th></tr></thead>
          <tbody>
            {d.ds.map((x) => (
              <tr key={x.id}>
                <td className="nho">{x.ngay ? new Date(x.ngay).toLocaleDateString("vi-VN") : "–"}</td>
                <td><span className="cham-mau" style={{ background: MAU_HM[x.hang_muc] }} /> {d.hang_muc[x.hang_muc]}</td>
                <td>{x.mo_ta || "–"}</td>
                <td><b>{tien(x.so_tien)}</b></td>
                <td>{x.nguoi_tra}</td>
                <td className="nho">{x.chia_cho.length === d.thanh_vien.length ? "Cả nhóm" : x.chia_cho.join(", ")}</td>
                <td><div className="dd-nut">
                  <button className="nut nut-nho nut-mem" onClick={() => datHop({ ...x })}>{_t("Sửa")}</button>
                  <button className="nut nut-nho nut-trong" onClick={async () => datD(await tk.xoaChiTieu(id, x.id))}><BT e="🗑" /></button>
                </div></td>
              </tr>
            ))}
            {!d.ds.length && <tr><td colSpan={7} className="nho">{_t("Ghi lại chi tiêu thực tế trong chuyến để so với dự kiến và chia tiền cho cả nhóm.")}</td></tr>}
          </tbody>
        </table>
      </div>
      {hop && (
        <HopThoai tieu_de={hop.id ? "Sửa khoản chi" : "Thêm khoản chi"} onDong={() => datHop(null)}>
          <form className="bieu-mau-doc" onSubmit={luu}>
            <div className="hai-cot">
              <label className="o-nhap"><span>{_t("Số tiền (đ)")}</span>
                <input type="number" min={1000} step={1000} required autoFocus value={hop.so_tien}
                       onChange={(e) => datHop({ ...hop, so_tien: e.target.value })} /></label>
              <label className="o-nhap"><span>{_t("Ngày")}</span>
                <input type="date" value={hop.ngay || ""} onChange={(e) => datHop({ ...hop, ngay: e.target.value })} /></label>
            </div>
            <label className="o-nhap"><span>{_t("Hạng mục")}</span>
              <select value={hop.hang_muc} onChange={(e) => datHop({ ...hop, hang_muc: e.target.value })}>
                {Object.entries(d.hang_muc).map(([k, t]) => <option key={k} value={k}>{boBieuTuong(t)}</option>)}
              </select></label>
            <label className="o-nhap"><span>{_t("Mô tả")}</span>
              <input maxLength={200} value={hop.mo_ta || ""} placeholder={_t("vd Bún bò bà Tuyết")}
                     onChange={(e) => datHop({ ...hop, mo_ta: e.target.value })} /></label>
            <label className="o-nhap"><span>{_t("Người trả")}</span>
              <select value={hop.nguoi_tra} onChange={(e) => datHop({ ...hop, nguoi_tra: e.target.value })}>
                {d.thanh_vien.map((t) => <option key={t}>{t}</option>)}
              </select></label>
            <fieldset className="chon-loai">
              <legend className="nho">{_t("Chia đều cho")}</legend>
              <div className="hang-chip">
                {d.thanh_vien.map((t) => (
                  <label key={t} className="chip-chon">
                    <input type="checkbox" checked={hop.chia_cho.includes(t)} onChange={(e) => datHop({ ...hop,
                      chia_cho: e.target.checked ? [...hop.chia_cho, t] : hop.chia_cho.filter((y) => y !== t) })} /> {t}
                  </label>
                ))}
              </div>
            </fieldset>
            <button className="nut nut-chinh day-du">{_t("Lưu")}</button>
          </form>
        </HopThoai>
      )}
      {sua_tv != null && (
        <HopThoai tieu_de="Thành viên nhóm" onDong={() => datSuaTv(null)}>
          <form className="bieu-mau-doc" onSubmit={async (e) => {
            e.preventDefault();
            try {
              datD(await tk.datThanhVien(id, sua_tv.split("\n").map((x) => x.trim()).filter(Boolean)));
              datSuaTv(null);
            } catch (e2) {
              bao(e2.message, "loi");
            }
          }}>
            <label className="o-nhap"><span>{_t("Mỗi dòng một tên (tối đa 20)")}</span>
              <textarea rows={6} value={sua_tv} onChange={(e) => datSuaTv(e.target.value)} autoFocus /></label>
            <p className="nho">{_t("Đổi tên thành viên đã có khoản chi sẽ làm khoản đó không còn khớp người trả – hãy sửa lại khoản chi.")}</p>
            <button className="nut nut-chinh day-du">{_t("Lưu")}</button>
          </form>
        </HopThoai>
      )}
      <ChiTheoNgayBang d={d} />
      {d.ds.length > 0 && (
        <button className="nut nut-nho nut-vien" onClick={() => xuatCsv(d, id)}><BT e="⬇" /> {_t("Xuất CSV (Excel / Google Sheets)")}</button>
      )}
      <details className="qd-gap">
        <summary><BT e="💱" /> {_t("Quy đổi sang ngoại tệ")}</summary>
        <QuyDoiTien goi_y={d.tong || d.du_kien_tong} />
      </details>
    </div>
  );
}

// ---------------------------------------------------------------- hanh ly
function HanhLy({ id, bao }) {
  const [ds, datDs] = useState(null);
  const [moi, datMoi] = useState("");
  const tai = useCallback(() => tk.hanhLy(id).then((r) => datDs(r.ds)).catch((e) => bao(e.message, "loi")), [id, bao]);
  useEffect(() => {
    tai();
  }, [tai]);
  if (!ds) return <div className="the khung-cho" style={{ height: 220 }} />;
  const nhom = [...new Set(ds.map((x) => x.nhom))];
  const xong = ds.filter((x) => x.xong).length;
  async function tick(x) {
    datDs(ds.map((y) => (y.id === x.id ? { ...y, xong: x.xong ? 0 : 1 } : y)));
    try {
      await tk.tickHanhLy(id, x.id, !x.xong);
    } catch (e) {
      bao(e.message, "loi");
      tai();
    }
  }
  return (
    <div className="ct-khoi">
      <div className="hang-nut dau-lich">
        <div>
          <b>Đã chuẩn bị {xong}/{ds.length} món</b>
          <div className="thanh-ngan-sach-sang"><div style={{ width: `${ds.length ? (xong / ds.length) * 100 : 0}%` }} /></div>
        </div>
        <button className="nut nut-nho nut-vien" onClick={async () => {
          const r = await tk.goiYHanhLy(id);
          datDs(r.ds);
          bao(r.them ? `Đã thêm ${r.them} món gợi ý` : "Danh sách đã đủ các món gợi ý");
        }}>{bt(_t("✨ Gợi ý lại theo chuyến"))}</button>
      </div>
      <p className="nho">{_t("Gợi ý theo số ngày, vùng biển / núi, khí hậu tháng đi, dự báo trong lịch, trẻ em và phương tiện – hãy chỉnh theo nhu cầu.")}</p>
      <form className="thanh-loc" onSubmit={async (e) => {
        e.preventDefault();
        if (!moi.trim()) return;
        try {
          datDs((await tk.themHanhLy(id, { nhom: "Thêm của tôi", ten: moi })).ds);
          datMoi("");
        } catch (e2) {
          bao(e2.message, "loi");
        }
      }}>
        <input value={moi} onChange={(e) => datMoi(e.target.value)} placeholder={_t("Thêm món đồ…")} maxLength={100} />
        <button className="nut nut-nho nut-chinh">{_t("Thêm")}</button>
      </form>
      <div className="luoi-hanh-ly">
        {nhom.map((n) => (
          <section key={n} className="the the-than">
            <h4>{n}</h4>
            {ds.filter((x) => x.nhom === n).map((x) => (
              <div key={x.id} className={`hl-dong ${x.xong ? "da-xong" : ""}`}>
                <label><input type="checkbox" checked={!!x.xong} onChange={() => tick(x)} /> {x.ten}</label>
                <button className="nut-chu" aria-label={`Xóa ${x.ten}`} onClick={async () => datDs((await tk.xoaHanhLy(id, x.id)).ds)}><BT e="✕" /></button>
              </div>
            ))}
          </section>
        ))}
      </div>
    </div>
  );
}

// ---------------------------------------------------------------- dat cho & ghi chu
function DatCho({ id, loai_dat, bao }) {
  const [ds, datDs] = useState(null);
  const [hop, datHop] = useState(null);
  useEffect(() => {
    tk.datCho(id).then((r) => datDs(r.ds)).catch((e) => bao(e.message, "loi"));
  }, [id, bao]);
  if (!ds) return <div className="the khung-cho" style={{ height: 200 }} />;
  const tg = (s) => (s ? new Date(s).toLocaleString("vi-VN", { day: "2-digit", month: "2-digit", hour: "2-digit", minute: "2-digit" }) : "");
  return (
    <div className="ct-khoi">
      <div className="hang-nut dau-lich">
        <p className="nho">{_t("Lưu vé máy bay, tàu, khách sạn, mã đặt chỗ và ghi chú ở một nơi – xếp theo thời gian.")}</p>
        <div className="dd-nut">
          <NhapIcs id={id} loai_dat={loai_dat} onXong={datDs} bao={bao} />
          <button className="nut nut-chinh nut-nho" onClick={() => datHop({ loai: "bay", ten: "", ma_dat_cho: "", bat_dau: "",
            ket_thuc: "", dia_chi: "", ghi_chu: "", so_tien: "" })}>{bt(_t("➕ Thêm"))}</button>
        </div>
      </div>
      {ds.some((x) => /T\d\d:\d\d/.test(x.bat_dau || "")) && (
        <p className="nho"><BT e="🔔" /> {_t("Đã bật “Nhắc chuyến đi” thì app nhắc trước giờ: chuyến bay 24 giờ (check-in trực tuyến) và 3 giờ; tàu / xe / tour 2 giờ; khách sạn trong ngày nhận phòng.")}</p>
      )}
      {!ds.length && <div className="hop-trong"><p className="nho">{_t("Chưa có đặt chỗ hay ghi chú nào.")}</p></div>}
      <div className="dong-thoi-gian dat-cho">
        {ds.map((x) => (
          <article key={x.id} className="the the-than">
            <div className="hang-nut dau-lich">
              <b>{loai_dat[x.loai]} · {x.ten}</b>
              <div className="dd-nut">
                {/T\d\d:\d\d/.test(x.bat_dau || "") && (
                  <button className="nut nut-nho nut-trong" onClick={() => icsDatCho(x, loai_dat[x.loai])}
                          title={_t("Thêm vào lịch điện thoại (có báo trước)")} aria-label={_t("Thêm vào lịch điện thoại (có báo trước)")}><BT e="📅" /></button>
                )}
                <button className="nut nut-nho nut-mem" onClick={() => datHop({ ...x, so_tien: x.so_tien ?? "" })}>{_t("Sửa")}</button>
                <button className="nut nut-nho nut-trong" onClick={async () => datDs((await tk.xoaDatCho(id, x.id)).ds)}><BT e="🗑" /></button>
              </div>
            </div>
            {(x.bat_dau || x.ket_thuc) && <p className="nho"><BT e="🕘" /> {tg(x.bat_dau)}{x.ket_thuc ? ` → ${tg(x.ket_thuc)}` : ""}</p>}
            {x.ma_dat_cho && <p>{_t("Mã đặt chỗ:")} <code className="ma-dat">{x.ma_dat_cho}</code></p>}
            {x.dia_chi && <p className="nho"><BT e="📍" /> <a href={`https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(x.dia_chi)}`}
                                             target="_blank" rel="noreferrer">{x.dia_chi}</a></p>}
            {x.so_tien != null && <p className="nho"><BT e="💳" /> {tien(x.so_tien)}</p>}
            {x.ghi_chu && <p className="ghi-chu-dc">{x.ghi_chu}</p>}
          </article>
        ))}
      </div>
      {hop && (
        <HopThoai tieu_de={hop.id ? "Sửa" : "Thêm đặt chỗ / ghi chú"} onDong={() => datHop(null)} rong={520}>
          <form className="bieu-mau-doc" onSubmit={async (e) => {
            e.preventDefault();
            try {
              const { id: id_dc, id_lich: _, ...g } = hop;
              datDs((await tk.luuDatCho(id, { ...g, so_tien: g.so_tien === "" ? null : Number(g.so_tien) }, id_dc)).ds);
              datHop(null);
            } catch (e2) {
              bao(e2.message, "loi");
            }
          }}>
            <label className="o-nhap"><span>{_t("Loại")}</span>
              <select value={hop.loai} onChange={(e) => datHop({ ...hop, loai: e.target.value })}>
                {Object.entries(loai_dat).map(([k, t]) => <option key={k} value={k}>{boBieuTuong(t)}</option>)}
              </select></label>
            <label className="o-nhap"><span>{_t("Tên")}</span>
              <input required maxLength={120} autoFocus value={hop.ten} onChange={(e) => datHop({ ...hop, ten: e.target.value })}
                     placeholder={hop.loai === "bay" ? "vd VN1541 Hà Nội → Huế" : hop.loai === "khach_san" ? "vd Khách sạn Sông Hương" : ""} /></label>
            {hop.loai !== "ghi_chu" && (
              <>
                <label className="o-nhap"><span>{_t("Mã đặt chỗ")}</span>
                  <input maxLength={40} value={hop.ma_dat_cho} onChange={(e) => datHop({ ...hop, ma_dat_cho: e.target.value })} /></label>
                <div className="hai-cot">
                  <label className="o-nhap"><span>{hop.loai === "khach_san" ? "Nhận phòng" : "Bắt đầu"}</span>
                    <input type="datetime-local" value={hop.bat_dau} onChange={(e) => datHop({ ...hop, bat_dau: e.target.value })} /></label>
                  <label className="o-nhap"><span>{hop.loai === "khach_san" ? "Trả phòng" : "Kết thúc"}</span>
                    <input type="datetime-local" value={hop.ket_thuc} onChange={(e) => datHop({ ...hop, ket_thuc: e.target.value })} /></label>
                </div>
                <label className="o-nhap"><span>{_t("Địa chỉ")}</span>
                  <input maxLength={200} value={hop.dia_chi} onChange={(e) => datHop({ ...hop, dia_chi: e.target.value })} /></label>
                <label className="o-nhap"><span>{_t("Số tiền (đ, không bắt buộc)")}</span>
                  <input type="number" min={0} step={1000} value={hop.so_tien} onChange={(e) => datHop({ ...hop, so_tien: e.target.value })} /></label>
              </>
            )}
            <label className="o-nhap"><span>{_t("Ghi chú")}</span>
              <textarea rows={3} maxLength={2000} value={hop.ghi_chu} onChange={(e) => datHop({ ...hop, ghi_chu: e.target.value })} /></label>
            <button className="nut nut-chinh day-du">{_t("Lưu")}</button>
          </form>
        </HopThoai>
      )}
    </div>
  );
}

// ---------------------------------------------------------------- chia se
// 👥 CUNG SUA LICH (03/12/2026, tai_khoan.py): chu lich tao link moi -> nguoi da dang nhap mo link thanh nguoi cung sua
// (lich, chi tieu, hanh ly, dat cho, nhat ky); luu de kiem phien ban (khong ghi de im lang); lich su ai luu, doi gi.
const gioNgay = (t) => (t ? `${String(t).slice(11, 16)} ${String(t).slice(8, 10)}/${String(t).slice(5, 7)}` : "");
export function CungSua({ id, bao }) {
  const [tt, datTt] = useState(null);
  const tai = useCallback(() => tk.cungSua(id).then(datTt).catch((e) => bao(e.message, "loi")), [id, bao]);
  useEffect(() => {
    tai();
  }, [tai]);
  if (!tt) return null;
  const chu = tt.vai_tro === "chu";
  const link = tt.ma_moi ? `${window.location.origin}/cung-sua/${tt.ma_moi}` : "";
  async function lam(f, tb) {
    try {
      await f();
      if (tb) bao(tb);
      tai();
    } catch (e) {
      bao(e.message, "loi");
    }
  }
  async function chep() {
    try {
      await navigator.clipboard.writeText(link);
      bao(_t("Đã chép link mời – gửi cho bạn đồng hành"));
    } catch {
      bao(_t("Không chép tự động được – hãy chép link trong ô"), "loi");
    }
  }
  return (
    <div className="ct-khoi buoc-hep">
    <section className="the the-than cung-sua">
      <h4>{_t("Cùng sửa lịch")}</h4>
      <p className="nho">
        {chu
          ? _t("Gửi link mời cho bạn đồng hành. Người mở link (cần đăng nhập) sửa được lịch, chi tiêu, hành lý, đặt chỗ và nhật ký của chuyến. Nếu hai người cùng sửa, app báo cho người lưu sau thay vì ghi đè.")
          : `${_t("Bạn đang cùng sửa lịch của")} ${tt.ten_chu || _t("chủ lịch")}. ${_t("Sửa xong bấm “Cập nhật lịch đã lưu” để mọi người cùng thấy.")}`}
      </p>
      {chu && (link ? (
        <>
          <div className="o-link cs-link">
            <input readOnly value={link} onFocus={(e) => e.target.select()} aria-label={_t("Link mời cùng sửa")} />
            <button className="nut nut-nho nut-chinh" onClick={chep}>{_t("Chép link")}</button>
          </div>
          <div className="dd-nut">
            <a className="nut nut-nho nut-vien" href={`https://zalo.me/share?url=${encodeURIComponent(link)}`} target="_blank" rel="noreferrer">{_t("Gửi qua Zalo")}</a>
            <button className="nut nut-nho nut-mem" onClick={() => lam(() => tk.batCungSua(id, true), _t("Đã đổi link – link cũ không dùng được nữa"))}>
              {_t("Đổi link")}
            </button>
            <button className="nut nut-nho nut-trong" onClick={() => lam(() => tk.tatCungSua(id), _t("Đã tắt link mời – người đã tham gia vẫn sửa được"))}>
              {_t("Tắt link")}
            </button>
          </div>
        </>
      ) : (
        <button className="nut nut-nho nut-chinh" onClick={() => lam(() => tk.batCungSua(id))}>
          <BT e="👥" /> {_t("Tạo link mời cùng sửa")}
        </button>
      ))}
      {tt.thanh_vien.length > 0 && (
        <>
          <h5>{_t("Người cùng sửa")}</h5>
          <ul className="cs-tv">
            {tt.thanh_vien.map((v) => (
              <li key={v.id}>
                <span>{v.ten}</span>
                {chu && (
                  <button className="nut nut-nho nut-trong" onClick={() => window.confirm(`${_t("Xóa")} ${v.ten} ${_t("khỏi lịch?")}`)
                    && lam(() => tk.xoaThanhVienSua(id, v.id), _t("Đã xóa người cùng sửa"))}>{_t("Xóa")}</button>
                )}
              </li>
            ))}
          </ul>
        </>
      )}
      {tt.lich_su.length > 0 && (
        <details className="cs-lich-su">
          <summary>{_t("Lịch sử lưu")} ({tt.lich_su.length})</summary>
          <ul className="nho">
            {tt.lich_su.map((x) => (
              <li key={x.phien_ban}>{gioNgay(x.t)}, {x.ten_nd || _t("không rõ")}: {x.tom_tat}.</li>
            ))}
          </ul>
        </details>
      )}
    </section>
    </div>
  );
}

function ChiaSe({ id, ma, datMa, bao }) {
  const link = ma ? `${window.location.origin}/chia-se/${ma}` : "";
  async function bat(co) {
    try {
      datMa((await tk.chiaSe(id, co)).ma_chia_se);
      bao(co ? "Đã bật link chia sẻ" : "Đã tắt link chia sẻ – link cũ không còn mở được");
    } catch (e) {
      bao(e.message, "loi");
    }
  }
  return (
    <div className="ct-khoi buoc-hep">
      <section className="the the-than">
        <h4>{_t("Chia sẻ lịch trình")}</h4>
        <p className="nho">Ai có link đều xem được lịch trình (chỉ xem) và có thể chép vào tài khoản của họ. Chi tiêu, đặt chỗ,
          hành lý và email của bạn <b>{_t("không")}</b> {_t("được chia sẻ.")}</p>
        {ma ? (
          <>
            <div className="o-mk o-link">
              <input readOnly value={link} onFocus={(e) => e.target.select()} aria-label={_t("Link chia sẻ")} />
              <button className="nut nut-nho nut-chinh" onClick={() => navigator.clipboard?.writeText(link).then(() => bao("Đã chép link"))}>{bt(_t("📋 Chép"))}</button>
            </div>
            <div className="dd-nut">
              <a className="nut nut-nho nut-vien" href={`https://zalo.me/share?url=${encodeURIComponent(link)}`} target="_blank" rel="noreferrer">{_t("Gửi qua Zalo")}</a>
              <a className="nut nut-nho nut-vien" href={`mailto:?subject=${encodeURIComponent("Lịch trình chuyến đi")}&body=${encodeURIComponent(link)}`}>{_t("Gửi email")}</a>
              <button className="nut nut-nho nut-mem" onClick={async () => (datMa((await tk.doiChiaSe(id)).ma_chia_se), bao("Đã tạo link mới – link cũ hết hiệu lực"))}>
                {bt(_t("🔄 Tạo link mới"))}
              </button>
              <button className="nut nut-nho nut-trong" onClick={() => bat(false)}>{_t("Tắt chia sẻ")}</button>
            </div>
            <Suspense fallback={null}>
              <MaQR link={link} ghi_chu={_t("Bạn đồng hành quét mã này để mở lịch và bình chọn từng điểm.")} />
            </Suspense>
            <DeXuatNgay id={id} bao={bao} />
          </>
        ) : (
          <button className="nut nut-chinh" onClick={() => bat(true)}>{bt(_t("🔗 Bật link chia sẻ"))}</button>
        )}
      </section>
    </div>
  );
}

export function KhanCap({ ds, bao }) {
  if (!ds?.length) return null;
  return (
    <aside className="khan-cap">
      <b>{bt(_t("🚨 Số khẩn cấp toàn quốc"))}</b>
      {ds.map((x) => <a key={x.so} href={`tel:${x.so}`}><b>{x.so}</b> {_t(x.ten)}</a>)}
      <GuiViTri bao={bao} />
      <ThietYeuKhanCap />
    </aside>
  );
}

export default function ChuyenDi({ id, phan_lich, bao, muc_dau = null, lich = null }) {
  const [the, datThe] = useState(muc_dau || "lich");
  const [tt, datTt] = useState(null);
  useEffect(() => {
    tk.tienIch(id).then(datTt).catch(() => {});
  }, [id, the]);
  const MUC = [["lich", "🗓️ Lịch trình"], ["chi_tieu", `💰 Chi tiêu${tt?.so_chi_tieu ? ` (${tt.so_chi_tieu})` : ""}`],
    ["hanh_ly", `🎒 Hành lý${tt?.so_hanh_ly ? ` ${tt.hanh_ly_xong}/${tt.so_hanh_ly}` : ""}`],
    ["dat_cho", `🎫 Đặt chỗ & ghi chú${tt?.so_dat_cho ? ` (${tt.so_dat_cho})` : ""}`],
    ["nhat_ky", `📝 ${_t("Nhật ký")}${tt?.so_ghi_chu ? ` (${tt.so_ghi_chu})` : ""}`], ["chia_se", `🔗 Chia sẻ${tt?.ma_chia_se ? " ✓" : ""}`]];
  return (
    <div>
      <div className="the-con the-con-rong" role="tablist">
        {MUC.map(([k, t]) => (
          <button key={k} role="tab" aria-selected={the === k} className={the === k ? "dang-mo" : ""} onClick={() => datThe(k)}>{bt(t)}</button>
        ))}
      </div>
      {the === "lich" && phan_lich}
      {the === "chi_tieu" && <ChiTieu id={id} bao={bao} />}
      {the === "hanh_ly" && <HanhLy id={id} bao={bao} />}
      {the === "dat_cho" && tt && <DatCho id={id} loai_dat={tt.loai_dat} bao={bao} />}
      {the === "chia_se" && tt && (
        <>
          <CungSua id={id} bao={bao} />
          {tt.vai_tro !== "thanh_vien" && <ChiaSe id={id} ma={tt.ma_chia_se} datMa={(m) => datTt({ ...tt, ma_chia_se: m })} bao={bao} />}
        </>
      )}
      {the === "nhat_ky" && <NhatKy id={id} lich={lich} bao={bao} />}
      <KhanCap ds={tt?.khan_cap} bao={bao} />
    </div>
  );
}
