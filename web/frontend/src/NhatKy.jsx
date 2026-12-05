// 📝 NHAT KY CHUYEN DI (22/11/2026; Polarsteps / Day One): ghi chu theo NGAY (0 = ghi chu chung) va (tuy chon) theo DIEM
// trong ngay, kem cam xuc; tai ve Markdown de giu / dang lai. Luu trong tai khoan (chi chu lich doc / ghi), xoa chuyen ->
// xoa nhat ky, co trong tep "Tai du lieu cua toi".
import { lazy, Suspense, useCallback, useEffect, useState } from "react";
import { tk } from "./api.js";
import { congNgay, ngayVN } from "./dinh_dang.js";
import { tt as _t } from "./giao_dien.jsx";
import { BT, bt } from "./bieu_tuong.jsx";

const HopAnh = lazy(() => import("./HopAnh.jsx"));
const SoKyNiem = lazy(() => import("./SoKyNiem.jsx"));

// 📸 anh cua 1 ghi chu (25/11/2026; Polarsteps): may chu ma hoa lai JPEG va BO EXIF / GPS truoc khi luu; chi chu lich xem
function AnhGhiChu({ id, x, toi_da, onDoi, bao }) {
  const [xem, datXem] = useState(null);
  const [dang, datDang] = useState("");
  async function chonAnh(e) {
    const tep = [...(e.target.files || [])].slice(0, Math.max(0, toi_da - (x.anh?.length || 0)));
    e.target.value = "";
    let r = null;
    for (let i = 0; i < tep.length; i += 1) {
      datDang(`${_t("Đang tải ảnh")} ${i + 1}/${tep.length}…`);
      try {
        r = await tk.themAnh(id, x.id, tep[i]);
      } catch (e2) {
        bao(e2.message, "loi");
        break;
      }
    }
    datDang("");
    if (r) onDoi(r.ds);
  }
  async function xoa(a) {
    if (!window.confirm(_t("Xóa ảnh này?"))) return;
    try {
      await tk.xoaAnh(a.id);
      onDoi((await tk.ghiChu(id)).ds);
    } catch (e) {
      bao(e.message, "loi");
    }
  }
  return (
    <div className="nk-anh">
      {(x.anh || []).map((a, i) => (
        <span key={a.id} className="nk-anh-o">
          <button className="nk-anh-nut" onClick={() => datXem(i)} aria-label={`${_t("Xem ảnh")} ${i + 1}`}>
            <img src={tk.linkAnh(a.id)} alt={`${x.ten_dd || _t("Ảnh nhật ký")} ${i + 1}`} loading="lazy" />
          </button>
          <button className="nk-anh-xoa" onClick={() => xoa(a)} aria-label={_t("Xóa ảnh")} title={_t("Xóa ảnh")}><BT e="✕" /></button>
        </span>
      ))}
      {(x.anh?.length || 0) < toi_da && (
        <label className="nk-anh-them" title={_t("Ảnh được bỏ thông tin vị trí (GPS) và máy chụp trước khi lưu")}>
          <BT e="📷" /> <span className="nho">{dang || _t("Thêm ảnh")}</span>
          <input type="file" accept="image/jpeg,image/png,image/webp" multiple onChange={chonAnh} hidden />
        </label>
      )}
      {xem != null && (
        <Suspense fallback={null}>
          <HopAnh ds={x.anh.map((a) => ({ url: tk.linkAnh(a.id), mo_ta: x.noi_dung.slice(0, 140) }))} i={xem}
                  ten={x.ten_dd || _t("Nhật ký")} onDong={() => datXem(null)} />
        </Suspense>
      )}
    </div>
  );
}

const CAM_XUC = [["", "Không chọn"], ["😍", "Tuyệt vời"], ["😊", "Vui"], ["😐", "Bình thường"], ["😕", "Hơi tiếc"], ["😫", "Mệt"]];

const luc = (t) => {
  if (!t) return "";
  const d = new Date(t);
  if (Number.isNaN(d.getTime())) return "";
  return d.toLocaleString("vi-VN", { day: "2-digit", month: "2-digit", hour: "2-digit", minute: "2-digit" });
};

export default function NhatKy({ id, lich, bao }) {
  const [ds, datDs] = useState(null);
  const [anh, datAnh] = useState(lich);
  const [mau, datMau] = useState({ ngay: 1, ten_dd: "", noi_dung: "", cam_xuc: "" });
  const [sua, datSua] = useState(null);                 // id ghi chu dang sua
  const [ban, datBan] = useState(false);
  const [toi_da, datToiDa] = useState(6);
  const [so, datSo] = useState(false);                 // mo so ky niem
  const tai = useCallback(() => tk.ghiChu(id).then((r) => (datDs(r.ds), datToiDa(r.toi_da_anh || 6)))
    .catch((e) => bao(e.message, "loi")), [id, bao]);
  useEffect(() => {
    tai();
  }, [tai]);
  useEffect(() => {
    if (lich) datAnh(lich);
    else tk.xemLich(id).then((r) => datAnh(r.lich)).catch(() => {});
  }, [id, lich]);
  const ngay = anh?.ngay || [];
  const diemNgay = (i) => (ngay[i - 1]?.muc || []).filter((m) => m.loai_nut === "dia_danh").map((m) => m.ten);
  const tenNgay = (i) => (i === 0 ? _t("Ghi chú chung")
    : `${_t("Ngày")} ${i}${anh?.ngay_bat_dau ? `, ${ngayVN(congNgay(anh.ngay_bat_dau, i - 1))}` : ""}`
      + `${ngay[i - 1]?.ten_vung ? `, ${ngay[i - 1].ten_vung}` : ""}`);
  const dat = (k, v) => datMau((m) => ({ ...m, [k]: v }));

  async function luu(e) {
    e.preventDefault();
    if (!mau.noi_dung.trim()) return bao(_t("Hãy viết vài dòng trước khi lưu"), "loi");
    datBan(true);
    try {
      const r = await tk.luuGhiChu(id, { ...mau, ngay: Number(mau.ngay) }, sua);
      datDs(r.ds);
      datMau((m) => ({ ngay: m.ngay, ten_dd: "", noi_dung: "", cam_xuc: "" }));
      datSua(null);
      bao(sua ? _t("Đã sửa ghi chú") : _t("Đã lưu vào nhật ký"));
    } catch (e2) {
      bao(e2.message, "loi");
    } finally {
      datBan(false);
    }
    return undefined;
  }
  async function xoa(x) {
    if (!window.confirm(_t("Xóa ghi chú này?"))) return;
    try {
      datDs((await tk.xoaGhiChu(id, x.id)).ds);
      if (sua === x.id) (datSua(null), datMau((m) => ({ ...m, ten_dd: "", noi_dung: "", cam_xuc: "" })));
    } catch (e) {
      bao(e.message, "loi");
    }
  }
  function taiVe() {
    const nhom = {};
    (ds || []).forEach((x) => (nhom[x.ngay] = nhom[x.ngay] || []).push(x));
    let md = `# ${_t("Nhật ký")}: ${(anh?.tuyen || []).map((t) => t.ten).join(" → ") || _t("chuyến đi")}\n`;
    for (const k of Object.keys(nhom).map(Number).sort((a, b) => a - b)) {
      md += `\n## ${tenNgay(k)}\n\n`;
      for (const x of nhom[k]) {
        md += `- ${x.cam_xuc ? x.cam_xuc + " " : ""}${x.ten_dd ? `**${x.ten_dd}** — ` : ""}${x.noi_dung.replace(/\n/g, "\n  ")}`
          + ` _(${luc(x.t_sua || x.t)})_\n`;
      }
    }
    const url = URL.createObjectURL(new Blob([md], { type: "text/markdown;charset=utf-8" }));
    const a = Object.assign(document.createElement("a"), { href: url, download: `nhat-ky-chuyen-di-${id}.md` });
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  }

  if (!ds) return <div className="the khung-cho" style={{ height: 200 }} />;
  const so_ky_niem = so && (
    <Suspense fallback={null}>
      <SoKyNiem lich={anh} ds={ds} onDong={() => datSo(false)} />
    </Suspense>
  );
  const nhom = {};
  ds.forEach((x) => (nhom[x.ngay] = nhom[x.ngay] || []).push(x));
  const so_ngay = Math.max(ngay.length, 1);
  const diem = mau.ngay > 0 ? diemNgay(Number(mau.ngay)) : [];
  return (
    <div className="nhat-ky">
      {so_ky_niem}
      <form className="nk-mau the" onSubmit={luu}>
        <div className="nk-hang">
          <label>
            <span className="nho">{_t("Ngày")}</span>
            <select className="o-nhap" value={mau.ngay} onChange={(e) => (dat("ngay", Number(e.target.value)), dat("ten_dd", ""))}>
              {Array.from({ length: so_ngay + 1 }, (_, i) => <option key={i} value={i}>{tenNgay(i)}</option>)}
            </select>
          </label>
          <label>
            <span className="nho">{_t("Địa điểm (tùy chọn)")}</span>
            <input className="o-nhap" list={`nk-dd-${id}`} value={mau.ten_dd} maxLength={200}
                   onChange={(e) => dat("ten_dd", e.target.value)} placeholder={diem[0] || ""} />
            <datalist id={`nk-dd-${id}`}>{diem.map((t) => <option key={t} value={t} />)}</datalist>
          </label>
        </div>
        <fieldset className="nk-cam-xuc">
          <legend className="nho">{_t("Cảm xúc")}</legend>
          {CAM_XUC.map(([k, t]) => (
            <button key={k || "khong"} type="button" className={`vien-tron ${mau.cam_xuc === k ? "dang-chon" : ""}`}
                    aria-pressed={mau.cam_xuc === k} title={_t(t)} onClick={() => dat("cam_xuc", k)}>
              {k || "–"}
            </button>
          ))}
        </fieldset>
        <textarea className="o-nhap" rows={3} maxLength={4000} value={mau.noi_dung} onChange={(e) => dat("noi_dung", e.target.value)}
                  placeholder={_t("Hôm nay thế nào? Món ngon, cảnh đẹp, điều cần nhớ cho lần sau…")} aria-label={_t("Nội dung ghi chú")} />
        <div className="hang-nut">
          <button className="nut nut-chinh nut-nho" disabled={ban}>{bt(sua ? _t("💾 Lưu thay đổi") : _t("➕ Thêm vào nhật ký"))}</button>
          {sua && (
            <button type="button" className="nut nut-trong nut-nho"
                    onClick={() => (datSua(null), datMau((m) => ({ ...m, ten_dd: "", noi_dung: "", cam_xuc: "" })))}>
              {_t("Hủy sửa")}
            </button>
          )}
          {ds.length > 0 && (
            <button type="button" className="nut nut-vien nut-nho" onClick={taiVe}><BT e="⬇" /> {_t("Tải nhật ký (.md)")}</button>
          )}
          <button type="button" className="nut nut-vien nut-nho" onClick={() => datSo(true)}><BT e="📖" /> {_t("Sổ kỷ niệm (in / PDF)")}</button>
        </div>
      </form>
      {!ds.length ? (
        <div className="hop-trong">
          <p>{_t("Chưa có ghi chú nào.")}</p>
          <p className="nho">{_t("Ghi lại khoảnh khắc từng ngày – quán ngon, cảnh đẹp, mẹo cho lần sau. Chỉ bạn xem được.")}</p>
        </div>
      ) : (
        Object.keys(nhom).map(Number).sort((a, b) => a - b).map((k) => (
          <section key={k} className="nk-ngay">
            <h3>{tenNgay(k)}</h3>
            <ul>
              {nhom[k].map((x) => (
                <li key={x.id} className={`nk-muc ${sua === x.id ? "dang-sua" : ""}`}>
                  <span className="nk-cx" aria-hidden="true">{x.cam_xuc || <BT e="📝" />}</span>
                  <div>
                    {x.ten_dd && <b>{x.ten_dd}</b>}
                    <p className="nk-nd">{x.noi_dung}</p>
                    <AnhGhiChu id={id} x={x} toi_da={toi_da} onDoi={datDs} bao={bao} />
                    <span className="nho">{luc(x.t)}{x.t_sua ? `, ${_t("đã sửa")} ${luc(x.t_sua)}` : ""}</span>
                  </div>
                  <span className="dd-nut">
                    <button className="nut nut-trong nut-nho" aria-label={_t("Sửa")} title={_t("Sửa")}
                            onClick={() => (datSua(x.id), datMau({ ngay: x.ngay, ten_dd: x.ten_dd || "", noi_dung: x.noi_dung,
                              cam_xuc: x.cam_xuc || "" }))}><BT e="✏" /></button>
                    <button className="nut nut-trong nut-nho" aria-label={_t("Xóa")} title={_t("Xóa")} onClick={() => xoa(x)}><BT e="🗑" /></button>
                  </span>
                </li>
              ))}
            </ul>
          </section>
        ))
      )}
    </div>
  );
}
