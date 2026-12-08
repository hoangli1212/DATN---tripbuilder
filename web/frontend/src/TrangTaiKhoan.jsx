// TRANG TAI KHOAN: lich da luu (xem / mo lai de sua tiep / doi ten / xoa), bao loi da gui, ho so, bao mat, du lieu.
import { lazy, Suspense, useCallback, useEffect, useState } from "react";
import LichTrinh from "./LichTrinh.jsx";
import { api, tk } from "./api.js";
import { giaVe, homNayISO, ngayVN, tien } from "./dinh_dang.js";
import { HopThoai, OMatKhau, kiemMatKhau, useTaiKhoan } from "./tai_khoan.jsx";
import ChuyenDi from "./ChuyenDi.jsx";
import { SaoNho, useChiTiet } from "./ChiTietDiaDiem.jsx";
import { Anh, anhRong, BiaChuyen } from "./thanh_phan.jsx";
import { tt as _t } from "./giao_dien.jsx";
import { choMoChuyen, lichChu, phat } from "./su_kien.js";
import NhacChuyenDi from "./NhacChuyenDi.jsx";
import NhapDiem from "./NhapDiem.jsx";
import { BT, bt } from "./bieu_tuong.jsx";

const HanhTrinh = lazy(() => import("./HanhTrinh.jsx"));      // ban do Leaflet + thong ke: chi tai khi mo muc nay

const TRANG_THAI_BAO = { cho: ["Đang chờ", "chip-xu"], da_sua: ["Đã sửa", "chip-hop"], bo_qua: ["Không sửa", "chip-tt"] };
const LOAI_BAO = { gia: "Giá vé", gio: "Giờ mở cửa", vi_tri: "Vị trí", khong_ton_tai: "Không tồn tại", khac: "Khác" };

export function thoiGian(t) {
  if (!t) return "–";
  const d = new Date(t);
  return d.toLocaleString("vi-VN", { day: "2-digit", month: "2-digit", year: "numeric", hour: "2-digit", minute: "2-digit" });
}

// ---------------------------------------------------------------- du bao doi so voi luc lap (muc 7)
function DuBaoDoi({ id, onLapLai, ban }) {
  const [d, datD] = useState(null);
  useEffect(() => {
    tk.duBaoLich(id).then(datD).catch(() => datD(null));
  }, [id]);
  if (!d?.doi?.length) return null;
  return (
    <div className="hop-tt canh">
      <b>{bt(_t("🌦️ Dự báo thời tiết đã thay đổi so với lúc lập lịch"))}</b>
      <ul className="ds-du-bao">
        {d.doi.map((x) => (
          <li key={x.i_ngay}>
            <b>Ngày {x.i_ngay + 1} ({ngayVN(x.ngay)}, {x.ten_vung})</b>: {x.ly_do.join("; ")}
            {x.mo_ta ? ` – ${x.mo_ta}` : ""}
            {x.diem_ngoai_troi.length > 0 && <span className="nho">, điểm ngoài trời: {x.diem_ngoai_troi.join(", ")}</span>}
          </li>
        ))}
      </ul>
      {d.co_the_lap_lai && d.doi.some((x) => x.nen_lap_lai) && (
        <button className="nut nut-chinh nut-nho" disabled={ban} onClick={onLapLai}>{bt(_t("🔄 Lập lại theo dự báo mới"))}</button>
      )}
      <span className="nho"> {_t("Giữ nguyên tuyến, số ngày, ngân sách và các điểm bạn đã chọn; bạn xem rồi mới lưu.")}</span>
    </div>
  );
}

// ---------------------------------------------------------------- binh chon cua ban dong hanh (link chia se)
function TomTatBinhChon({ id }) {
  const [d, datD] = useState(null);
  useEffect(() => {
    tk.binhChonLich(id).then(datD).catch(() => datD(null));
  }, [id]);
  if (!d?.so_nguoi) return null;
  const ds = Object.entries(d.diem).sort((a, b) => (b[1].xuong - b[1].len) - (a[1].xuong - a[1].len));
  const khong = ds.filter(([, v]) => v.xuong > v.len);
  return (
    <div className="hop-tt">
      <b><BT e="🗳" /> {d.so_nguoi} bạn đồng hành đã bình chọn qua link chia sẻ</b>
      {khong.length > 0 && (
        <p>{_t("Nhiều người")} <b>{_t("không thích")}</b>: {khong.map(([t, v], i) => <span key={t}>{i ? "; " : ""}{t} (<BT e="👎" /> {v.khong.join(", ")})</span>)} – cân nhắc
          “Mở để sửa tiếp” rồi bỏ / đổi điểm này.</p>
      )}
      <details className="nho">
        <summary>{_t("Chi tiết từng điểm")}</summary>
        <ul>{ds.map(([t, v]) => (
          <li key={t}>{t}: {v.len ? <><BT e="👍" /> {v.thich.join(", ")}</> : ""}{v.len && v.xuong ? ", " : ""}{v.xuong ? <><BT e="👎" /> {v.khong.join(", ")}</> : ""}</li>
        ))}</ul>
      </details>
    </div>
  );
}

// ---------------------------------------------------------------- lich da luu
// nhan thoi gian that cua chuyen (01/12/2026): con N ngay / dang di / da di - tinh tu ngay_bd + so_ngay theo gio may
function trangThaiChuyen(x) {
  if (!x.ngay_bd) return null;
  const bd = new Date(`${x.ngay_bd}T00:00:00`);
  const hn = new Date(new Date().toDateString());
  const con = Math.round((bd - hn) / 86400000);
  if (Number.isNaN(con)) return null;
  if (con > 1) return `Còn ${con} ngày nữa`;
  if (con === 1) return "Đi ngày mai";
  if (con <= 0 && -con < (x.so_ngay || 1)) return "Đang đi";
  return "Đã đi";
}

// 👥 CUNG SUA (04/12/2026): dang sua 1 lich -> hoi phien ban moi nhat moi 20 giay (chi khi tab dang hien); nguoi khac
// vua luu -> dai bao ai luu, luc nao, doi gi + nut tai ban moi (khong cho den luc bam Luu moi biet xung dot)
function BaoBanMoi({ id, phien_ban, onTai }) {
  const [moi, datMoi] = useState(null);
  useEffect(() => {
    if (phien_ban == null) return undefined;
    datMoi(null);
    let dung = false;
    const hoi = async () => {
      if (document.hidden || dung) return;
      try {
        const r = await tk.phienBanLich(id);
        if (!dung && r.phien_ban > phien_ban) datMoi(r.lich_su?.[0] || { ten_nd: "", tom_tat: "" });
      } catch {
        /* mat mang / het phien: bo qua, lan sau hoi lai */
      }
    };
    const h = setInterval(hoi, 20_000);
    document.addEventListener("visibilitychange", hoi);
    return () => {
      dung = true;
      clearInterval(h);
      document.removeEventListener("visibilitychange", hoi);
    };
  }, [id, phien_ban]);
  if (!moi) return null;
  const gio = moi.t ? `${String(moi.t).slice(11, 16)}` : "";
  return (
    <div className="hop-tt canh ban-moi" role="status">
      <BT e="👥" /> {moi.ten_nd || _t("Người cùng sửa")} {_t("vừa lưu lịch này")}{gio ? ` ${_t("lúc")} ${gio}` : ""}
      {moi.tom_tat ? ` (${moi.tom_tat})` : ""}. {_t("Tải bản mới để sửa tiếp trên bản đó; thay đổi chưa lưu của bạn sẽ mất.")}{" "}
      <button className="nut nut-nho nut-chinh" onClick={onTai}>{_t("Tải bản mới")}</button>
    </div>
  );
}

function LichDaLuu({ bao, onDen }) {
  const { nd } = useTaiKhoan();
  const [ds, datDs] = useState(null);
  const [dang_mo, datDangMo] = useState(null);       // {id, ten, lich, sua: bool}
  const [ban, datBan] = useState(false);
  const [doi_ten, datDoiTen] = useState(null);

  const tai = useCallback(() => tk.dsLich().then((r) => datDs(r.ds)).catch((e) => bao(e.message, "loi")), [bao]);
  useEffect(() => {
    tai();
  }, [tai]);
  useEffect(() => {                                  // the "San sang" o trang chinh -> mo thang chuyen + muc can lam
    if (!ds || !choMoChuyen.id) return;
    const x = ds.find((l) => l.id === choMoChuyen.id);
    const muc = choMoChuyen.muc;
    choMoChuyen.id = choMoChuyen.muc = null;
    if (x) xem(x, muc);
  }, [ds]);                                          // eslint-disable-line react-hooks/exhaustive-deps
  // lich da luu dang MO DE SUA = lich dang xem cua phien -> tro ly AI sua / hoan tac thi cap nhat o day (22/11/2026)
  useEffect(() => {
    const cap_nhat = (e) => {
      if (lichChu.ten !== "tai_khoan" || !e.detail?.lich) return;
      datDangMo((x) => (x && x.sua ? { ...x, lich: e.detail.lich } : x));
    };
    window.addEventListener("tro-ly:lich-cap-nhat", cap_nhat);
    return () => {
      window.removeEventListener("tro-ly:lich-cap-nhat", cap_nhat);
      if (lichChu.ten === "tai_khoan") lichChu.ten = null;
    };
  }, []);
  useEffect(() => {
    if (dang_mo?.sua) lichChu.ten = "tai_khoan";
    else if (lichChu.ten === "tai_khoan") lichChu.ten = null;
  }, [dang_mo?.sua, dang_mo?.id]);
  const [canh_db, datCanhDb] = useState({});         // id lich -> so ngay du bao doi
  useEffect(() => {
    tk.canhBaoDuBao().then((r) => datCanhDb(Object.fromEntries(r.ds.map((x) => [x.id, x.doi.length])))).catch(() => {});
  }, [ds]);
  async function lapLaiDuBao() {
    datBan(true);
    try {
      const r = await tk.lapLaiDuBao(dang_mo.id);
      datDangMo((x) => ({ ...x, lich: r.lich, sua: true }));
      bao(r.ngay_doi.length ? `Đã lập lại – ngày ${r.ngay_doi.join(", ")} thay đổi. Bấm “Cập nhật lịch đã lưu” để giữ.`
        : "Đã lập lại theo dự báo mới – các điểm không đổi (lịch hiện tại vẫn hợp).");
    } catch (e) {
      bao(e.message, "loi");
    } finally {
      datBan(false);
    }
  }

  async function xem(x, muc = null) {
    try {
      const r = await tk.xemLich(x.id);
      datDangMo({ id: x.id, ten: x.ten, lich: r.lich, sua: false, muc });
    } catch (e) {
      bao(e.message, "loi");
    }
  }
  async function moSua(x) {
    datBan(true);
    try {
      const r = await tk.moLich(x.id);
      datDangMo({ id: x.id, ten: x.ten, lich: r.lich, sua: true, phien_ban: r.thong_tin?.phien_ban ?? null,
                  vai_tro: r.thong_tin?.vai_tro });
      bao("Đã mở lại lịch – bạn có thể đổi điểm, xuất lịch, rồi bấm “Cập nhật lịch đã lưu”");
    } catch (e) {
      bao(e.message, "loi");
    } finally {
      datBan(false);
    }
  }
  async function roiKhoi(x) {                       // thanh vien cung sua tu roi lich cua nguoi khac
    if (!window.confirm(`Rời khỏi lịch “${x.ten}”? Bạn sẽ không xem / sửa được nữa trừ khi được mời lại.`)) return;
    try {
      await tk.xoaThanhVienSua(x.id, nd?.id);
      if (dang_mo?.id === x.id) datDangMo(null);
      bao("Đã rời khỏi lịch");
      tai();
    } catch (e) {
      bao(e.message, "loi");
    }
  }
  async function xoa(x) {
    if (!window.confirm(`Xóa lịch “${x.ten}”? Không khôi phục được.`)) return;
    try {
      await tk.xoaLich(x.id);
      if (dang_mo?.id === x.id) datDangMo(null);
      bao("Đã xóa lịch");
      tai();
    } catch (e) {
      bao(e.message, "loi");
    }
  }
  async function hanhDong(loai, ma, i_ngay, them = {}) {
    datBan(true);
    try {
      const r = await api.hanhDong({ loai, ma, i_ngay, so_thich: [], ...them });
      if (r.lich) datDangMo((x) => ({ ...x, lich: r.lich }));
      if (r.thong_bao) bao(r.thong_bao);
      return r;
    } catch (e) {
      bao(e.message, "loi");
    } finally {
      datBan(false);
    }
  }
  async function chot(sao) {
    try {
      const r = await api.chot(sao);
      datDangMo((x) => ({ ...x, lich: { ...x.lich, da_chot: true, sao: r.sao } }));
    } catch (e) {
      bao(e.message, "loi");
    }
  }
  async function lapLai(i_ngay, gio, da_xong, ly_do) {
    datBan(true);
    try {
      const r = await api.lapLaiHomNay({ i_ngay, gio, da_xong, ly_do });
      datDangMo((x) => ({ ...x, lich: r }));
      bao("Đã lập lại phần còn lại của hôm nay");
    } catch (e) {
      bao(e.message, "loi");
    } finally {
      datBan(false);
    }
  }

  if (dang_mo) {
    return (
      <div>
        <div className="hang-nut dau-lich">
          <button className="nut nut-vien nut-nho" onClick={() => (datDangMo(null), tai())}>{_t("← Danh sách lịch")}</button>
          <b>{dang_mo.ten}</b>
          {!dang_mo.sua && (
            <button className="nut nut-chinh nut-nho" disabled={ban} onClick={() => moSua(dang_mo)}>
              {bt(_t("✏️ Mở để sửa tiếp"))}
            </button>
          )}
        </div>
        {!dang_mo.sua && (
          <div className="hop-tt nho">
            {_t("Đây là bản đã lưu (chỉ xem). Bấm “Mở để sửa tiếp” để đổi điểm, xuất lịch điện thoại hoặc dùng chế độ đang đi.")}
          </div>
        )}
        {ban && <div className="dai-cho">{_t("Đang xử lý…")}</div>}
        {dang_mo.sua && <BaoBanMoi id={dang_mo.id} phien_ban={dang_mo.phien_ban} onTai={() => moSua(dang_mo)} />}
        <DuBaoDoi key={dang_mo.id + (dang_mo.sua ? "s" : "")} id={dang_mo.id} onLapLai={lapLaiDuBao} ban={ban} />
        <TomTatBinhChon id={dang_mo.id} />
        <ChuyenDi id={dang_mo.id} bao={bao} muc_dau={dang_mo.muc} lich={dang_mo.lich} phan_lich={dang_mo.sua ? (
          <LichTrinh lich={dang_mo.lich} ban={ban} onHanhDong={hanhDong} onChot={chot} onLapLai={lapLai} bao={bao}
                     onLamMoi={() => datDangMo(null)} onGhep={() => bao("Ghép thêm vùng: hãy lập lịch mới ở tab Khám phá")}
                     id_luu={dang_mo.id} phien_ban={dang_mo.phien_ban} onTaiBanMoi={() => moSua(dang_mo)}
                     onDaLuu={(id, pb) => (id !== dang_mo.id ? (datDangMo(null), tai())
                       : datDangMo((x) => ({ ...x, phien_ban: pb ?? x.phien_ban })))}
                     onDoiLich={(l) => datDangMo((x) => ({ ...x, lich: l }))} />
        ) : (
          <XemChiDoc lich={dang_mo.lich} />
        )} />
      </div>
    );
  }
  if (!ds) return <div className="the khung-cho" style={{ height: 160 }} />;
  if (!ds.length) {
    return (
      <div className="hop-trong">
        <p>{_t("Bạn chưa lưu lịch nào.")}</p>
        <p className="nho">{bt(_t("Lập lịch ở tab “Khám phá & lập lịch” hoặc “Lập lịch bằng một câu”, rồi bấm “💾 Lưu vào tài khoản”."))}</p>
        {onDen && <button className="nut nut-chinh" onClick={() => onDen("tro_ly")}>{bt(_t("✨ Lên kế hoạch chuyến mới"))}</button>}
      </div>
    );
  }
  return (
    <>
      <NhacChuyenDi bao={bao} />
      <div className="luoi luoi-3">
        {ds.map((x) => (
          <article key={x.id} className="the the-lich-luu">
            <div className="tll-anh">
              <Anh anh={x.anh ? { ...x.anh, url: anhRong(x.anh.url, 720) } : null} bieu_tuong="🧭" ten={x.tuyen} cao={150} />
              {trangThaiChuyen(x) && <span className="tll-nhan">{trangThaiChuyen(x)}</span>}
            </div>
            <div className="the-than">
              <h3>{x.ten}</h3>
              <p className="nho">{x.tuyen}</p>
              <p className="nho">
                {x.so_ngay} ngày, {x.so_nguoi} người, đi {ngayVN(x.ngay_bd)}
              </p>
              <p>
                <b>{tien(x.tong)}</b> <span className="nho">/ ngân sách {tien(x.ngan_sach)}</span>
              </p>
              <p className="nho">Cập nhật {thoiGian(x.t_sua)}</p>
              {x.chung ? (
                <p className="nho"><BT e="👥" /> {_t("Cùng sửa với")} {x.ten_chu || _t("chủ lịch")}</p>
              ) : x.so_thanh_vien > 0 ? (
                <p className="nho"><BT e="👥" /> {x.so_thanh_vien} {_t("người cùng sửa")}</p>
              ) : null}
              {canh_db[x.id] > 0 && (
                <p><span className="chip chip-xu"><BT e="🌦" /> Dự báo đổi {canh_db[x.id]} ngày – mở “Xem” để kiểm tra</span></p>
              )}
              <div className="dd-nut">
                <button className="nut nut-nho nut-chinh" onClick={() => xem(x)}>Xem</button>
                <button className="nut nut-nho nut-mem" disabled={ban} onClick={() => moSua(x)}>{bt(_t("✏️ Sửa tiếp"))}</button>
                {x.chung ? (
                  <button className="nut nut-nho nut-trong" onClick={() => roiKhoi(x)}>{_t("Rời khỏi")}</button>
                ) : (
                  <>
                    <button className="nut nut-nho nut-mem" onClick={() => datDoiTen({ ...x })}>{_t("Đổi tên")}</button>
                    <button className="nut nut-nho nut-trong" onClick={() => xoa(x)}>{bt(_t("🗑️ Xóa"))}</button>
                  </>
                )}
              </div>
            </div>
          </article>
        ))}
      </div>
      {doi_ten && (
        <HopThoai tieu_de="Đổi tên lịch" onDong={() => datDoiTen(null)}>
          <form className="bieu-mau-doc" onSubmit={async (e) => {
            e.preventDefault();
            try {
              await tk.doiTenLich(doi_ten.id, doi_ten.ten);
              datDoiTen(null);
              tai();
            } catch (e2) {
              bao(e2.message, "loi");
            }
          }}>
            <label className="o-nhap">
              <span>{_t("Tên mới")}</span>
              <input value={doi_ten.ten} maxLength={80} autoFocus onChange={(e) => datDoiTen({ ...doi_ten, ten: e.target.value })} />
            </label>
            <button className="nut nut-chinh day-du">{_t("Lưu")}</button>
          </form>
        </HopThoai>
      )}
    </>
  );
}

function PhieuDiem({ x, ten, onBau }) {
  if (!x && !onBau) return null;
  const v = x || { len: 0, xuong: 0, thich: [], khong: [], cua_toi: 0 };
  if (!onBau) {
    return (
      <span className="phieu" title={[v.thich.length ? `${_t("Thích")}: ${v.thich.join(", ")}` : "", v.khong.length ? `${_t("Không thích")}: ${v.khong.join(", ")}` : ""].filter(Boolean).join(" · ")}>
        {v.len > 0 && <span className="chip chip-hop"><BT e="👍" /> {v.len}</span>} {v.xuong > 0 && <span className="chip chip-mua"><BT e="👎" /> {v.xuong}</span>}
      </span>
    );
  }
  return (
    <span className="phieu">
      <button className={"nut-phieu" + (v.cua_toi === 1 ? " chon" : "")} aria-pressed={v.cua_toi === 1}
              onClick={() => onBau(ten, v.cua_toi === 1 ? 0 : 1)} title={v.thich.join(", ")}><BT e="👍" /> {v.len || ""}</button>
      <button className={"nut-phieu" + (v.cua_toi === -1 ? " chon khong" : "")} aria-pressed={v.cua_toi === -1}
              onClick={() => onBau(ten, v.cua_toi === -1 ? 0 : -1)} title={v.khong.join(", ")}><BT e="👎" /> {v.xuong || ""}</button>
    </span>
  );
}

export function XemChiDoc({ lich, binh_chon, onBau }) {
  if (lich.loi) return <div className="hop-loi">{lich.loi}</div>;
  return (
    <div className="lich-chi-doc">
      <div className={"lich-tom-tat" + ((lich.tuyen || []).some((t) => t.anh) ? " co-bia" : "")}>
        <BiaChuyen anh={(lich.tuyen || []).find((t) => t.anh)?.anh} ten={lich.tuyen.map((t) => t.ten).join(" → ")}
                   meta={`${lich.so_ngay} ngày ${lich.so_dem} đêm, ${lich.so_nguoi} người, bắt đầu ${ngayVN(lich.ngay_bat_dau)}`}>
          <div>
            <h2>{lich.tuyen.map((t) => t.ten).join(" → ")}</h2>
            <p className="nho">
              {lich.so_ngay} ngày {lich.so_dem} đêm, {lich.so_nguoi} người, bắt đầu {ngayVN(lich.ngay_bat_dau)}
            </p>
          </div>
        </BiaChuyen>
        <div className="the-so">
          <div><span className="nho">{_t("Ngân sách")}</span><b>{tien(lich.ngan_sach)}</b></div>
          <div><span className="nho">{_t("Dự kiến chi")}</span><b>{tien(lich.tong)}</b></div>
        </div>
      </div>
      {lich.ngay.map((n) => (
        <section key={n.so} className="ngay-chi-doc">
          <h3>
            Ngày {n.so}, {String(n.thu || "").toLowerCase()}
            {n.ten_vung ? `, ${n.ten_vung}` : ""}
          </h3>
          <ol>
            {n.muc.filter((x) => x.loai_nut === "dia_danh" || x.loai_nut === "an").map((x, i) => (
              <li key={i}>
                <span className="gio">{x.gio}</span> <BT e={x.loai_nut === "an" ? "🍽" : x.bieu_tuong} /> {x.ten}
                {x.loai_nut === "dia_danh" && x.gia_ve > 0 && <span className="nho du-kien"><BT e="🎟" /> vé {tien(x.gia_ve)}</span>}
                {x.loai_nut === "dia_danh" && (binh_chon || onBau) && (
                  <PhieuDiem x={binh_chon?.diem?.[x.ten]} ten={x.ten} onBau={onBau} />
                )}
              </li>
            ))}
          </ol>
        </section>
      ))}
    </div>
  );
}

// ---------------------------------------------------------------- yeu thich
// ⭐ LAP LICH TU DANH SACH YEU THICH (22/11/2026; Wanderlog): cac diem yeu thich cua 1 vung -> lich (diem bat buoc) ->
// hien o trang chinh nhu lich lap bang mot cau (sua, luu, xuat nhu thuong)
function HopLapTuYeuThich({ vung, ten_vung, so, onDong, onDen, bao }) {
  const ngay0 = (() => {
    const d = new Date();
    d.setDate(d.getDate() + 7);
    return homNayISO(d);
  })();
  const [so_ngay, datSoNgay] = useState(Math.min(7, Math.max(1, Math.ceil(so / 4))));
  const [so_nguoi, datSoNguoi] = useState(2);
  const [ngay_bd, datNgayBd] = useState(ngay0);
  const [ban, datBan] = useState(false);
  async function lap(e) {
    e.preventDefault();
    datBan(true);
    try {
      const r = await tk.lapTuYeuThich({ vung, so_ngay: Number(so_ngay), so_nguoi: Number(so_nguoi), ngay_bd });
      phat("tro-ly:mo-lich", { cau: r.cau, ngay_bd: r.ngay_bd, ket_qua: { hieu: null, lich: r.lich } });
      onDong();
      onDen && onDen("mot_cau");
      bao(`Đã lập lịch ${r.so_ngay} ngày từ ${r.so_diem} điểm yêu thích – sửa, lưu hoặc xuất như lịch thường`);
    } catch (e2) {
      bao(e2.message, "loi");
    } finally {
      datBan(false);
    }
  }
  return (
    <HopThoai tieu_de={`${_t("Lập lịch từ")} ${so} ${_t("điểm yêu thích")} ở ${ten_vung}`} onDong={onDong}>
      <form className="bieu-mau-doc" onSubmit={lap}>
        <label>{_t("Số ngày")}
          <input className="o-nhap" type="number" min={1} max={10} value={so_ngay} onChange={(e) => datSoNgay(e.target.value)} />
        </label>
        <label>{_t("Số người")}
          <input className="o-nhap" type="number" min={1} max={10} value={so_nguoi} onChange={(e) => datSoNguoi(e.target.value)} />
        </label>
        <label>{_t("Ngày đi")}
          <input className="o-nhap" type="date" min={homNayISO()} value={ngay_bd} onChange={(e) => datNgayBd(e.target.value)} />
        </label>
        <p className="nho">{_t("Mọi điểm yêu thích là điểm bắt buộc; app thêm bữa ăn, sắp giờ hợp lý và tự ước tính ngân sách (khách sạn 3 sao, ăn trung bình) – sửa được sau.")}</p>
        <button className="nut nut-chinh" disabled={ban}>{ban ? _t("Đang lập lịch…") : bt(`🗓️ ${_t("Lập lịch")}`)}</button>
      </form>
    </HopThoai>
  );
}

function YeuThich({ bao, onDen }) {
  const [ds, datDs] = useState(null);
  const [lap, datLap] = useState(null);              // {vung, ten_vung, so}
  const ct = useChiTiet();
  const [lan, datLan] = useState(0);                 // nhap tep xong -> tai lai danh sach
  useEffect(() => {
    tk.yeuThich().then((r) => datDs(r.ds)).catch((e) => bao(e.message, "loi"));
  }, [bao, lan]);
  if (!ds) return <div className="the khung-cho" style={{ height: 160 }} />;
  const nhap = <div className="hang-nut yt-nhap"><NhapDiem bao={bao} onXong={() => datLan((n) => n + 1)} /></div>;
  if (!ds.length) {
    return (
      <div className="hop-trong">
        <p>{_t("Chưa có địa điểm yêu thích.")}</p>
        <p className="nho">{bt(_t("Bấm vào tên một địa điểm để mở trang chi tiết, rồi bấm “🤍 Yêu thích”."))}</p>
        {nhap}
      </div>
    );
  }
  const theo_vung = {};
  ds.forEach((x) => (theo_vung[x.ten_vung] = theo_vung[x.ten_vung] || []).push(x));
  return (
    <>
    {lap && <HopLapTuYeuThich {...lap} onDong={() => datLap(null)} onDen={onDen} bao={bao} />}
    {nhap}
    {Object.entries(theo_vung).map(([v, xs]) => (
    <section key={v} className="ke">
      <div className="ke-dau ke-dau-nut">
        <div><h2>{v}</h2><p className="nho">{xs.length} {_t("địa điểm")}</p></div>
        {xs.some((x) => x.con) && (
          <button className="nut nut-nho nut-chinh"
                  onClick={() => datLap({ vung: xs.find((x) => x.con).vung, ten_vung: v, so: xs.filter((x) => x.con).length })}>
            <BT e="🗓" /> {_t("Lập lịch từ các điểm này")}
          </button>
        )}
      </div>
      <div className="luoi luoi-4">
        {xs.map((x) => (
          <article key={x.vung + x.ten} className="the the-dd">
            {x.con ? (
              <>
                <Anh anh={x.anh} bieu_tuong={x.bieu_tuong} ten={x.ten} cao={120} />
                <div className="the-than">
                  <h4><button className="ten-link" onClick={() => ct.moChiTiet(x.ma)}><BT e={x.bieu_tuong} /> {x.ten}</button></h4>
                  <p className="nho">{x.nhom}<span className="du-kien"><BT e="🎟" /> {x.gia ? (x.gia_don_vi ? `thuê ${giaVe(x.gia, x)}` : `vé ~${tien(x.gia)}`) : "miễn phí"}</span></p>
                  <SaoNho tb={x.danh_gia?.[1]} so={x.danh_gia?.[0]} />
                </div>
              </>
            ) : (
              <div className="the-than"><h4>{x.ten}</h4><p className="nho">{_t("Không còn trong danh mục gợi ý.")}</p></div>
            )}
          </article>
        ))}
      </div>
    </section>
    ))}
    </>
  );
}

// ---------------------------------------------------------------- bao loi da gui
function BaoLoiCuaToi({ bao }) {
  const [ds, datDs] = useState(null);
  useEffect(() => {
    tk.dsBaoLoi().then((r) => datDs(r.ds)).catch((e) => bao(e.message, "loi"));
  }, [bao]);
  if (!ds) return <div className="the khung-cho" style={{ height: 120 }} />;
  if (!ds.length) {
    return (
      <div className="hop-trong">
        <p>{_t("Bạn chưa gửi báo lỗi nào.")}</p>
        <p className="nho">{bt(_t("Trong lịch trình, mở “ℹ️ Chi tiết” của một địa điểm rồi bấm “⚠️ Báo sai thông tin”."))}</p>
      </div>
    );
  }
  return (
    <div className="bang-cuon">
      <table className="bang">
        <thead>
          <tr><th>{_t("Gửi lúc")}</th><th>{_t("Địa điểm")}</th><th>{_t("Loại")}</th><th>{_t("Nội dung")}</th><th>{_t("Trạng thái")}</th><th>{_t("Phản hồi")}</th></tr>
        </thead>
        <tbody>
          {ds.map((x) => (
            <tr key={x.id}>
              <td>{thoiGian(x.t)}</td>
              <td>{x.ten}</td>
              <td>{LOAI_BAO[x.loai]}</td>
              <td>{x.noi_dung}</td>
              <td><span className={`chip ${TRANG_THAI_BAO[x.trang_thai][1]}`}>{TRANG_THAI_BAO[x.trang_thai][0]}</span></td>
              <td className="nho">{x.phan_hoi || "–"}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

// ---------------------------------------------------------------- ho so + bao mat + du lieu
function HoSo({ bao }) {
  const { nd, datNd, dangXuat } = useTaiKhoan();
  const [ten, datTen] = useState(nd.ten);
  const [cu, datCu] = useState("");
  const [moi, datMoi] = useState("");
  const [moi2, datMoi2] = useState("");
  const [loi_mk, datLoiMk] = useState("");
  const [xoa, datXoa] = useState(false);
  const [mk_xoa, datMkXoa] = useState("");
  const [loi_xoa, datLoiXoa] = useState("");

  async function luuTen(e) {
    e.preventDefault();
    try {
      const r = await tk.suaHoSo(ten);
      datNd(r.nguoi_dung);
      bao("Đã lưu tên hiển thị");
    } catch (e2) {
      bao(e2.message, "loi");
    }
  }
  async function doiMk(e) {
    e.preventDefault();
    datLoiMk("");
    const l = kiemMatKhau(moi);
    if (l) return datLoiMk(l);
    if (moi !== moi2) return datLoiMk("Hai lần nhập mật khẩu không khớp");
    try {
      await tk.doiMatKhau(cu, moi);
      datCu(""); datMoi(""); datMoi2("");
      bao("Đã đổi mật khẩu – các thiết bị khác đã được đăng xuất");
    } catch (e2) {
      datLoiMk(e2.message);
    }
  }
  return (
    <div className="luoi luoi-2 tk-luoi">
      <section className="the the-than">
        <h3>{_t("Thông tin")}</h3>
        <form className="bieu-mau-doc" onSubmit={luuTen}>
          <label className="o-nhap">
            <span>Email</span>
            <input value={nd.email} disabled />
          </label>
          <label className="o-nhap">
            <span>{_t("Tên hiển thị")}</span>
            <input value={ten} onChange={(e) => datTen(e.target.value)} maxLength={60} required />
          </label>
          <p className="nho">
            Tạo ngày {thoiGian(nd.t_tao)}, vai trò {nd.vai_tro === "admin" ? "quản trị viên" : "người dùng"}
          </p>
          <button className="nut nut-chinh" disabled={ten.trim() === nd.ten || !ten.trim()}>{_t("Lưu")}</button>
        </form>
      </section>
      <section className="the the-than">
        <h3>{_t("Đổi mật khẩu")}</h3>
        <form className="bieu-mau-doc" onSubmit={doiMk}>
          <OMatKhau value={cu} onChange={datCu} nhan="Mật khẩu hiện tại" />
          <OMatKhau value={moi} onChange={datMoi} nhan="Mật khẩu mới" tu_dong="new-password" />
          <OMatKhau value={moi2} onChange={datMoi2} nhan="Nhập lại mật khẩu mới" tu_dong="new-password" />
          {loi_mk && <p className="loi-chu" role="alert">{loi_mk}</p>}
          <button className="nut nut-chinh">{_t("Đổi mật khẩu")}</button>
        </form>
      </section>
      <section className="the the-than">
        <h3>{_t("Phiên đăng nhập")}</h3>
        <p className="nho">{_t("Đăng xuất khỏi mọi trình duyệt / thiết bị đang đăng nhập tài khoản này (kể cả máy này).")}</p>
        <button className="nut nut-vien" onClick={() => dangXuat(true)}>{_t("Đăng xuất mọi thiết bị")}</button>
      </section>
      <section className="the the-than">
        <h3>{_t("Dữ liệu của bạn")}</h3>
        <p className="nho">
          {_t("Hồ sơ sở thích (học từ các điểm bạn chọn, thích, chốt) giúp gợi ý hợp gu hơn. Xóa để bắt đầu lại từ đầu.")}
        </p>
        <button className="nut nut-vien" onClick={async () => {
          if (!window.confirm("Xóa hồ sơ sở thích đã học?")) return;
          try {
            await tk.xoaHoSoSoThich();
            bao("Đã xóa hồ sơ sở thích");
          } catch (e) {
            bao(e.message, "loi");
          }
        }}>{_t("Xóa hồ sơ sở thích")}</button>
        <hr />
        <p className="nho">Tải toàn bộ dữ liệu gắn với tài khoản (lịch, yêu thích, đánh giá, chi tiêu, hành lý, đặt chỗ, báo
          lỗi) thành một tệp JSON.</p>
        <a className="nut nut-vien" href={tk.linkXuatDuLieu} download>{bt(_t("⬇️ Tải dữ liệu của tôi"))}</a>
        <hr />
        <p className="nho">Xóa tài khoản sẽ xóa vĩnh viễn email, lịch đã lưu, yêu thích, đánh giá, chi tiêu, hành lý, đặt chỗ
          và hồ sơ sở thích. Báo lỗi địa điểm đã gửi được giữ lại nhưng bỏ liên kết với bạn.</p>
        <button className="nut nut-nguy" onClick={() => datXoa(true)}>{_t("Xóa tài khoản")}</button>
      </section>
      {xoa && (
        <HopThoai tieu_de="Xóa tài khoản" onDong={() => datXoa(false)}>
          <form className="bieu-mau-doc" onSubmit={async (e) => {
            e.preventDefault();
            try {
              await tk.xoa(mk_xoa);
              datNd(null);
              bao("Đã xóa tài khoản và toàn bộ dữ liệu");
            } catch (e2) {
              datLoiXoa(e2.message);
            }
          }}>
            <div className="hop-tt canh nho">{_t("Không thể hoàn tác. Nhập mật khẩu để xác nhận.")}</div>
            <OMatKhau value={mk_xoa} onChange={datMkXoa} tu_focus />
            {loi_xoa && <p className="loi-chu" role="alert">{loi_xoa}</p>}
            <button className="nut nut-nguy day-du">{_t("Xóa vĩnh viễn")}</button>
          </form>
        </HopThoai>
      )}
    </div>
  );
}

export default function TrangTaiKhoan({ muc, datMuc, bao, onDen }) {
  const { nd, moDangNhap } = useTaiKhoan();
  if (!nd) {
    return (
      <div className="hop-trong">
        <h2>{_t("Bạn chưa đăng nhập")}</h2>
        <p className="nho">{_t("Đăng nhập để lưu lịch trình, mở lại trên mọi thiết bị và gửi báo lỗi địa điểm.")}</p>
        <button className="nut nut-chinh" onClick={() => moDangNhap()}>{_t("Đăng nhập")}</button>
      </div>
    );
  }
  const MUC = [["lich", "🗂️ Chuyến đi của tôi"], ["hanh_trinh", "📊 Hành trình"], ["yeu_thich", "❤️ Yêu thích"],
    ["bao_loi", "⚠️ Báo lỗi đã gửi"], ["ho_so", "👤 Hồ sơ & bảo mật"]];
  return (
    <div className="trang-tk">
      <div className="dau-buoc">
        <div>
          <h1>Xin chào, {nd.ten}</h1>
          <p className="nho">{nd.email}</p>
        </div>
      </div>
      <div className="the-con the-con-rong" role="tablist">
        {MUC.map(([k, t]) => (
          <button key={k} role="tab" aria-selected={muc === k} className={muc === k ? "dang-mo" : ""} onClick={() => datMuc(k)}>
            {bt(_t(t))}
          </button>
        ))}
      </div>
      {muc === "lich" && <LichDaLuu bao={bao} onDen={onDen} />}
      {muc === "hanh_trinh" && (
        <Suspense fallback={<div className="the khung-cho" style={{ height: 220 }} />}>
          <HanhTrinh bao={bao} />
        </Suspense>
      )}
      {muc === "yeu_thich" && <YeuThich bao={bao} onDen={onDen} />}
      {muc === "bao_loi" && <BaoLoiCuaToi bao={bao} />}
      {muc === "ho_so" && <HoSo key={nd.id} bao={bao} />}
    </div>
  );
}
