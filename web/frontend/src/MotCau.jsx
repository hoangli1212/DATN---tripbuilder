import { useEffect, useRef, useState } from "react";
import LichTrinh from "./LichTrinh.jsx";
import { api } from "./api.js";
import { homNayISO, ngayVN, tien, trieu } from "./dinh_dang.js";
import { Chip } from "./thanh_phan.jsx";
import { tt as _t } from "./giao_dien.jsx";
import { docLanTruoc, khoiPhucLich, lichChu, luuLanTruoc, xoaLanTruoc } from "./su_kien.js";
import { BT, bt } from "./bieu_tuong.jsx";

// O GO DIA CHI NOI DI (Photon tu chay, 22/11/2026): goi y khi dang go -> "toa_do:lat,lon|nhan" -> may chu quy ve vung gan nhat
function ODiaChi({ onChon }) {
  const [q, datQ] = useState("");
  const [ds, datDs] = useState([]);
  useEffect(() => {
    if (q.trim().length < 3) {
      datDs([]);
      return undefined;
    }
    const h = setTimeout(() => api.diaChi(q).then((r) => datDs(r.ds || [])).catch(() => datDs([])), 300);
    return () => clearTimeout(h);
  }, [q]);
  return (
    <div className="o-dia-chi">
      <input value={q} onChange={(e) => datQ(e.target.value)} placeholder={_t("hoặc gõ địa chỉ / tên nơi ở…")}
             aria-label={_t("Gõ địa chỉ nơi xuất phát")} maxLength={120} />
      {ds.length > 0 && (
        <ul role="listbox">
          {ds.map((d) => (
            <li key={`${d.lat},${d.lon}`}>
              <button type="button" onClick={() => (onChon(`toa_do:${d.lat},${d.lon}|${d.nhan}`), datQ(d.nhan), datDs([]))}>
                <BT e="📍" /> {d.nhan}
              </button>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}

// SUA KET QUA HIEU CAU tai cho (bo hieu cau doan dung so thich ~63 % tren bo cau doc lap): nguoi dung chinh diem den,
// so ngay, so nguoi, ngan sach, so thich (bam xoay vong: trong -> thich -> khong thich), nhip -> lap lai theo ban da sua.
function SuaHieu({ h, ch, ban, onLap, ngay_bd }) {
  const tu = () => ({
    tuyen: h.tuyen || [], so_ngay: h.so_ngay || "", so_nguoi: h.so_nguoi || 1,
    ngan_sach: h.ngan_sach_tong ? h.ngan_sach_tong / 1e6 : "", so_thich: h.so_thich, khong_thich: h.khong_thich,
    nhip: h.nhip, it_di_chuyen: !!h.it_di_chuyen, noi_di: h.noi_di?.ma || "", hang_ks: h.hang_ks?.ma || "3sao",
  });
  const [x, datX] = useState(tu);
  const [ngay, datNgay] = useState(ngay_bd);
  useEffect(() => datNgay(ngay_bd), [ngay_bd]);
  useEffect(() => datX(tu()), [h]); // eslint-disable-line react-hooks/exhaustive-deps
  const ten = Object.fromEntries(ch.vung.map((v) => [v.ma, v.ten]));
  const trangThai = (t) => (x.so_thich.includes(t) ? 1 : x.khong_thich.includes(t) ? -1 : 0);
  const xoay = (t) => {
    const s = trangThai(t);
    datX({
      ...x,
      so_thich: s === 0 ? [...x.so_thich, t] : x.so_thich.filter((y) => y !== t),
      khong_thich: s === 1 ? [...x.khong_thich, t] : x.khong_thich.filter((y) => y !== t),
    });
  };
  const du = x.tuyen.length > 0 && Number(x.so_ngay) > 0 && Number(x.ngan_sach) > 0;
  return (
    <div className="sua-hieu">
      <div className="bieu-mau">
        <label>
          {bt(_t("📍 Điểm đến (theo thứ tự)"))}
          <div className="chips">
            {x.tuyen.map((v) => (
              <button key={v} className="vien-tron dang-chon" title={_t("Bỏ nơi này")}
                      onClick={() => datX({ ...x, tuyen: x.tuyen.filter((y) => y !== v) })}>
                {ten[v] || v} <BT e="✕" />
              </button>
            ))}
            <select value="" aria-label={_t("Thêm điểm đến")} onChange={(e) => e.target.value &&
                    datX({ ...x, tuyen: [...x.tuyen, e.target.value] })}>
              <option value="">{_t("+ thêm nơi…")}</option>
              {ch.vung.filter((v) => !x.tuyen.includes(v.ma)).map((v) => (
                <option key={v.ma} value={v.ma}>{v.ten}</option>
              ))}
            </select>
          </div>
        </label>
        <label>
          {bt(_t("📅 Ngày bắt đầu"))}
          <input type="date" value={ngay} onChange={(e) => datNgay(e.target.value)} />
        </label>
        <label>
          {bt(_t("🗓️ Số ngày"))}
          <input type="number" min={1} max={14} value={x.so_ngay} onChange={(e) => datX({ ...x, so_ngay: e.target.value })} />
        </label>
        <label>
          {bt(_t("👥 Số người"))}
          <input type="number" min={1} max={10} value={x.so_nguoi} onChange={(e) => datX({ ...x, so_nguoi: e.target.value })} />
        </label>
        <label>
          {bt(_t("💰 Ngân sách cả nhóm (triệu đ)"))}
          <input type="number" min={0.5} step={0.5} value={x.ngan_sach}
                 onChange={(e) => datX({ ...x, ngan_sach: e.target.value })} />
        </label>
      </div>
      <div className="bo-loc-chu-de sua-thich">
        <span className="nhan">{_t("Sở thích")} <span className="nho">{_t("(bấm: ✓ thích → ✗ không thích → bỏ)")}</span></span>
        {ch.nhom_so_thich.map((t) => {
          const s = trangThai(t);
          return (
            <button key={t} className={`vien-tron ${s === 1 ? "dang-chon" : s === -1 ? "khong-thich" : ""}`}
                    aria-label={`${t}: ${s === 1 ? "thích" : s === -1 ? "không thích" : "không chọn"}`} onClick={() => xoay(t)}>
              {s === 1 ? "✓ " : s === -1 ? "✗ " : ""}{t}
            </button>
          );
        })}
      </div>
      <div className="bo-loc-chu-de">
        <span className="nhan">{bt(_t("🚶 Nhịp đi"))}</span>
        {ch.nhip.map((n) => (
          <button key={n} className={`vien-tron ${x.nhip === n ? "dang-chon" : ""}`} aria-pressed={x.nhip === n}
                  onClick={() => datX({ ...x, nhip: n })}>
            {n}
          </button>
        ))}
        <button className={`vien-tron ${x.it_di_chuyen ? "dang-chon" : ""}`} aria-pressed={x.it_di_chuyen}
                title={_t("Gom các điểm gần nhau vào cùng ngày – ít đi lại, ít ngược đường; mỗi ngày có thể ít điểm hơn")}
                onClick={() => datX({ ...x, it_di_chuyen: !x.it_di_chuyen })}>
          {bt(_t("🧭 Ít di chuyển"))}
        </button>
      </div>
      <label className="o-nhap o-noi-di">
        <span>{bt(_t("🛫 Đi từ (tính vé đi + về vào ngân sách)"))}</span>
        <select value={x.noi_di} onChange={(e) => datX({ ...x, noi_di: e.target.value })}>
          <option value="">{_t("Không tính")}</option>
          <optgroup label={_t("Vùng du lịch")}>
            {ch.vung.filter((v) => !x.tuyen.includes(v.ma)).map((v) => <option key={v.ma} value={v.ma}>{v.ten}</option>)}
          </optgroup>
          {ch.tinh_thanh?.length > 0 && (
            <optgroup label={_t("Tỉnh / thành phố (34, từ 1/7/2025)")}>
              {ch.tinh_thanh.map((v) => <option key={v.ma} value={v.ma}>{v.ten}</option>)}
            </optgroup>
          )}
          {String(x.noi_di).startsWith("toa_do:") && <option value={x.noi_di}>{String(x.noi_di).split("|")[1]}</option>}
        </select>
        {ch.tim_dia_chi && <ODiaChi onChon={(v) => datX({ ...x, noi_di: v })} />}
      </label>
      <label className="o-nhap o-noi-di">
        <span>{bt(_t("🏨 Chỗ ở"))}</span>
        <select value={x.hang_ks} onChange={(e) => datX({ ...x, hang_ks: e.target.value })}>
          {(ch.hang_ks || []).map((k) => <option key={k.ma} value={k.ma}>{_t(k.ten)}</option>)}
        </select>
      </label>
      <button className="nut nut-chinh" disabled={ban || !du} onClick={() => onLap({
        tuyen: x.tuyen, so_ngay: Number(x.so_ngay), so_nguoi: Number(x.so_nguoi),
        ngan_sach_tong: Number(x.ngan_sach) * 1e6, so_thich: x.so_thich, khong_thich: x.khong_thich, nhip: x.nhip,
        it_di_chuyen: x.it_di_chuyen, noi_di: x.noi_di, hang_ks: x.hang_ks,
      }, ngay)}>
        {du ? bt("✨ Lập lịch theo thông tin này") : "Cần điểm đến, số ngày và ngân sách"}
      </button>
    </div>
  );
}

// Lap lich bang MOT CAU: mo hinh hieu cau (hoc may) tach diem den, so ngay, so nguoi, ngan sach, so thich ...
// TIEN TRINH LAP LICH (23/11/2026): may chu tra ket qua 1 lan (~10-20 s) -> hien cac buoc theo THOI GIAN DA CHO (uoc
// luong, khong phai tien do that cua may chu) de nguoi dung biet app dang lam gi, khong tuong bi treo
const BUOC_LAP = [[0, "Hiểu câu của bạn"], [2, "Chọn điểm hợp sở thích"], [6, "Xếp giờ và đường đi"],
  [11, "Tính chi phí trong ngân sách"]];

function TienTrinhLap() {
  const [giay, datGiay] = useState(0);
  useEffect(() => {
    const t0 = Date.now();
    const h = setInterval(() => datGiay((Date.now() - t0) / 1000), 500);
    return () => clearInterval(h);
  }, []);
  const dang = BUOC_LAP.filter(([moc]) => giay >= moc).length - 1;
  return (
    <section className="tien-trinh-lap" role="status" aria-live="polite">
      <b><BT e="⏳" /> {_t("Đang lập lịch…")} <span className="nho">{Math.floor(giay)} {_t("giây")}</span></b>
      <ol>
        {BUOC_LAP.map(([, ten], i) => (
          <li key={ten} className={i < dang ? "xong" : i === dang ? "dang" : ""}>
            {i < dang ? "✓" : i === dang ? "●" : "○"} {_t(ten)}
          </li>
        ))}
      </ol>
      <p className="nho">{_t("Thường mất 10–20 giây.")}</p>
    </section>
  );
}

export default function MotCau({ ch, bao, nhung = false, onDen }) {
  const [cau, datCau] = useState("");
  const [ngay_bd, datNgayBd] = useState(ch.ngay_mac_dinh);
  const [kq, datKq] = useState(null);
  const [ban, datBan] = useState(false);
  const [mo_sua, datMoSua] = useState(false);
  const [khoi_phuc, datKhoiPhuc] = useState(null);      // nguon lich vua hien lai sau khi tai lai trang
  const [lan_truoc, datLanTruoc] = useState(null);      // yeu cau lan truoc (trinh duyet nay) khi phien da mat
  const [o_kham_pha, datOKhamPha] = useState(null);     // lich dang xem lap o Kham pha (hien lai ben do) -> nut "Mo"
  const kq_ref = useRef(null);
  kq_ref.current = kq;
  // GIAO DIEN GON (23/11/2026): huong dan phan lich KHONG tu bat nua (che lich ngay luc nguoi dung muon doc) - mo bang
  // "❓ Hướng dẫn" trong menu "⋯ Xem thêm" cua lich

  // GIU LICH KHI TAI LAI TRANG (22/11/2026): lich dang xem cua phien (ca cac chinh sua) hien lai ngay; may chu khoi dong
  // lai (mat phien) -> nut "Lap lai lich lan truoc" tu cau da luu trong trinh duyet
  useEffect(() => {
    let huy = false;
    khoiPhucLich().then((r) => {
      if (huy || kq_ref.current) return;
      if (r?.co && r.lich && !r.lich.loi) {
        if (r.nguon === "kham_pha") return datOKhamPha(r.lich);   // trang Kham pha tu hien lai lich cua no
        lichChu.ten = lichChu.ten || "mot_cau";
        datKq({ hieu: r.hieu || null, lich: r.lich });
        datKhoiPhuc(r.nguon || "mot_cau");
        if (r.cau) datCau(r.cau);
        if (r.ngay_bd) datNgayBd(r.ngay_bd);
      } else if (!r?.co) {
        datLanTruoc(docLanTruoc());
      }
    });
    return () => {
      huy = true;
    };
  }, []);

  function daCoLich(c, ngay, extra = {}) {
    lichChu.ten = "mot_cau";
    datKhoiPhuc(null);
    datLanTruoc(null);
    luuLanTruoc({ cau: c, ngay_bd: ngay, ...extra });
  }

  function lapLanTruoc() {
    const x = lan_truoc;
    if (!x) return;
    const ngay = x.ngay_bd && x.ngay_bd >= homNayISO() ? x.ngay_bd : ch.ngay_mac_dinh;
    datCau(x.cau);
    datNgayBd(ngay);
    chay(x.moi_nguoi ?? null, x.cau, x.sua || null, ngay);
  }

  async function chay(moi_nguoi = null, c = cau, sua = null, ngay = ngay_bd) {
    if (!c.trim()) return;
    datBan(true);
    try {
      const r = await api.motCau({ cau: c, ngay_bd: ngay, moi_nguoi, sua });
      datKq(r);
      if (r.lich) daCoLich(c, r.hieu?.ngay_bd || ngay, { moi_nguoi, sua });
      if (r.hieu?.ngay_bd && r.hieu.ngay_bd !== ngay_bd) datNgayBd(r.hieu.ngay_bd);   // cau noi thang / ngay di
      datMoSua(r.hieu?.thieu?.length > 0);            // con thieu thong tin -> mo san bo sua thay vi bat viet lai cau
    } catch (e) {
      bao(e.message, "loi");
    } finally {
      datBan(false);
    }
  }

  // the lich trong TRO LY AI ("Mo lich day du") -> hien dung lich da lap (cung phien); sau khi tai lai trang (khong con
  // ket qua) -> lap lai tu cau + ngay
  const tl_ref = useRef(null);
  tl_ref.current = async ({ cau: c, ngay_bd: n, ket_qua }) => {
    if (!c) return;
    datCau(c);
    if (n) datNgayBd(n);
    const cuon = () => setTimeout(() => document.getElementById("lich-chinh")?.scrollIntoView({ behavior: "smooth" }), 150);
    if (ket_qua?.lich) {
      datKq(ket_qua);
      datMoSua(false);
      daCoLich(c, n || ngay_bd);
      cuon();
      return;
    }
    datBan(true);
    try {
      const r = await api.motCau({ cau: c, ngay_bd: n || ngay_bd, moi_nguoi: null, sua: null });
      datKq(r);
      if (r.lich) daCoLich(c, n || ngay_bd);
      datMoSua(r.hieu?.thieu?.length > 0);
      cuon();
    } catch (e) {
      bao(e.message, "loi");
    } finally {
      datBan(false);
    }
  };
  useEffect(() => {
    const f = (e) => tl_ref.current?.(e.detail || {});
    const xoa = () => {                                                 // "Bat dau lai" o trang chinh
      datKq(null), datCau(""), datMoSua(false), datKhoiPhuc(null), datLanTruoc(null);
      xoaLanTruoc();
      if (lichChu.ten === "mot_cau") lichChu.ten = null;
    };
    // tro ly vua SUA / HOAN TAC lich dang xem (chat) -> cap nhat neu lich do dang hien o day (hoac chua trang nao hien)
    const cap_nhat = (e) => {
      const d = e.detail || {};
      if (!d.lich || (lichChu.ten && lichChu.ten !== "mot_cau")) return;
      lichChu.ten = "mot_cau";
      datKq((x) => ({ ...(x || {}), hieu: d.hieu || x?.hieu || null, lich: d.lich }));
      if (d.cau) datCau((c0) => c0 || d.cau);
    };
    window.addEventListener("tro-ly:mo-lich", f);
    window.addEventListener("tro-ly:xoa", xoa);
    window.addEventListener("tro-ly:lich-cap-nhat", cap_nhat);
    return () => {
      window.removeEventListener("tro-ly:mo-lich", f);
      window.removeEventListener("tro-ly:xoa", xoa);
      window.removeEventListener("tro-ly:lich-cap-nhat", cap_nhat);
    };
  }, []);

  async function lapLaiHomNay(i_ngay, gio, da_xong, ly_do) {
    datBan(true);
    try {
      const r = await api.lapLaiHomNay({ i_ngay, gio, da_xong, ly_do });
      datKq((x) => ({ ...x, lich: r }));
      bao("Đã lập lại phần còn lại của hôm nay");
    } catch (e) {
      bao(e.message, "loi");
    } finally {
      datBan(false);
    }
  }

  async function hanhDong(loai, ma, i_ngay, them = {}) {
    datBan(true);
    try {
      const r = await api.hanhDong({ loai, ma, i_ngay, so_thich: [], ...them });
      if (r.lich) datKq((x) => ({ ...x, lich: r.lich }));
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
      datKq((x) => ({ ...x, lich: { ...x.lich, da_chot: true, sao: r.sao } }));
      bao(sao ? `Cảm ơn bạn đã chấm ${sao} sao!` : "Đã lưu lịch trình bạn chọn");
    } catch (e) {
      bao(e.message, "loi");
    }
  }

  const h = kq?.hieu;
  return (
    <div className="buoc">
      {o_kham_pha && !kq && !ban && onDen && (
        <div className="hop-tt lan-truoc">
          <span><BT e="🔁" /> {_t("Lịch bạn đang xem ở Khám phá")}: <b>{(o_kham_pha.tuyen || []).map((t) => t.ten).join(" → ")}</b>
            {o_kham_pha.so_ngay ? ` – ${o_kham_pha.so_ngay} ${_t("ngày")}` : ""}</span>
          <span className="hang-nut">
            <button className="nut nut-nho nut-chinh" onClick={() => onDen("kham_pha")}>{_t("Mở")}</button>
            <button className="nut nut-nho nut-trong" aria-label={_t("Bỏ qua")} onClick={() => datOKhamPha(null)}><BT e="✕" /></button>
          </span>
        </div>
      )}
      {lan_truoc && !kq && !ban && (
        <div className="hop-tt lan-truoc">
          <span><BT e="🔁" /> {_t("Lịch lần trước")}: “{lan_truoc.cau}”</span>
          <span className="hang-nut">
            <button className="nut nut-nho nut-chinh" onClick={lapLanTruoc}>{_t("Lập lại")}</button>
            <button className="nut nut-nho nut-trong" aria-label={_t("Bỏ qua")}
                    onClick={() => (xoaLanTruoc(), datLanTruoc(null))}><BT e="✕" /></button>
          </span>
        </div>
      )}
      {!nhung && <section className="hero hero-nho">
        <h1>{_t("Kể chuyến đi bằng một câu")}</h1>
        <p>Có dấu hay không dấu đều được – ứng dụng hiểu điểm đến, số ngày, số người, ngân sách, sở thích và điểm muốn
          hoặc không muốn ghé.</p>
        <div className="goi-y-nhanh">
          {ch.cau_mau.map((c) => (
            <button key={c.nhan} className="vien-tron" onClick={() => (datCau(c.cau), chay(null, c.cau))}>
              {c.nhan}
            </button>
          ))}
        </div>
        <textarea value={cau} onChange={(e) => datCau(e.target.value)} rows={3} aria-label={_t("Yêu cầu chuyến đi")}
                  placeholder={_t("vd: Tôi muốn đi Đà Nẵng 4 ngày 3 đêm, 8 triệu cho 1 người, thích biển, ẩm thực và chùa cổ")} />
        <div className="hang-nut">
          <label className="nho">
            {bt(_t("📅 Ngày bắt đầu"))} <input type="date" value={ngay_bd} onChange={(e) => datNgayBd(e.target.value)} />
          </label>
          <button className="nut nut-chinh nut-lon" disabled={ban || !cau.trim()} onClick={() => chay()}>
            {ban ? "Đang hiểu câu và lập lịch…" : bt("✨ Hiểu câu và lập lịch")}
          </button>
        </div>
      </section>}

      {ban && <TienTrinhLap />}
      {h && (
        <section className="hop-hieu">
          {/* GIAO DIEN GON (23/11/2026): 1 dong tom tat + nut sua; nhan chi tiet, chon "tong / moi nguoi", giai thich AI
              vao muc thu gon (truoc: ~12 nhan + 3 khoi luon hien truoc lich) */}
          <div className="hieu-gon">
            <span><BT e="✅" /> {_t("Ứng dụng hiểu là:")} <b>{[h.diem_den.join(" → ") || "?",
              `${h.so_ngay ?? "?"} ngày ${h.so_dem ?? "?"} đêm`, `${h.so_nguoi} người`,
              h.ngan_sach_tong ? `${tien(h.ngan_sach_tong)} cả nhóm` : null].filter(Boolean).join(", ")}</b></span>
            {!mo_sua && (
              <button className="nut nut-nho nut-vien" onClick={() => datMoSua(true)}>
                {bt(_t("✏️ Hiểu chưa đúng? Sửa lại"))}
              </button>
            )}
          </div>
          <details className="hieu-chi-tiet nho">
          <summary>{_t("Xem chi tiết cách hiểu câu")}</summary>
          <div className="chips">
            <Chip chu={`📍 ${h.diem_den.join(" → ") || "?"}`} loai="tim" />
            <Chip chu={`🗓️ ${h.so_ngay ?? "?"} ngày ${h.so_dem ?? "?"} đêm`} loai="tt" />
            <Chip chu={`📅 từ ${ngayVN(kq?.lich?.ngay_bat_dau || ngay_bd)}`} loai="tt" />
            <Chip chu={`👥 ${h.so_nguoi} người`} loai="tt" />
            <Chip chu={`💰 ${h.ngan_sach_tong ? tien(h.ngan_sach_tong) + " cả nhóm" : "?"}`} loai="xu" />
            {h.so_thich.map((t) => (
              <Chip key={t} loai="hop" chu={`✓ ${t}` + (h.so_thich_ai?.tin_cay?.[t] != null
                ? ` · ${Math.round(h.so_thich_ai.tin_cay[t] * 100)}%` : "")} />
            ))}
            {h.khong_thich.map((t) => <Chip key={t} chu={`✗ ${t}`} loai="mua" />)}
            <Chip chu={`🚶 nhịp ${h.nhip.toLowerCase()}`} loai="tt" />
            {h.noi_di && <Chip chu={`🛫 từ ${h.noi_di.ten} (tính đi + về)`} loai="tt" />}
            {h.hang_ks && <Chip chu={`🏨 ${h.hang_ks.ten}`} loai="tt" />}
            {h.it_di_chuyen && <Chip chu="🧭 ít di chuyển" loai="tt" />}
            {h.phuong_tien && <Chip chu={`🛵 ${h.phuong_tien}`} loai="tt" />}
            {h.phai_ghe.length > 0 && <Chip chu={`📌 phải ghé: ${h.phai_ghe.join(", ")}`} loai="nguoi" />}
            {h.tranh.length > 0 && <Chip chu={`🚫 tránh: ${h.tranh.join(", ")}`} loai="mua" />}
          </div>
          {h.ngan_sach && h.so_nguoi > 1 && (
            <div className="chon-ns">
              <span className="nho">Số tiền {tien(h.ngan_sach)} trong câu là:</span>
              <button className={`vien-tron ${!h.moi_nguoi ? "dang-chon" : ""}`} onClick={() => chay(false)}>
                {_t("Tổng cả nhóm")}
              </button>
              <button className={`vien-tron ${h.moi_nguoi ? "dang-chon" : ""}`} onClick={() => chay(true)}>
                {_t("Mỗi người")}
              </button>
            </div>
          )}
          {h.so_thich_ai && (
            <details className="ai-giai-thich">
              <summary>{bt(_t("🔍 Vì sao AI hiểu như vậy"))}</summary>
              <p className="nho">
                {_t("Loại câu:")} <b>{h.so_thich_ai.loai_cau}</b>
                {h.so_thich_ai.thu_tuc && " · câu có hỏi thủ tục (giá, bao gồm, đăng ký…) nên AI thận trọng hơn khi đoán sở thích"}
              </p>
              <ul className="nho">
                {Object.entries(h.so_thich_ai.bang_chung).map(([g, ds]) => (
                  <li key={g}>
                    <b>{h.khong_thich.includes(g) ? "✗ " : "✓ "}{g}</b>
                    {h.so_thich_ai.tin_cay[g] != null ? ` (tin cậy ${Math.round(h.so_thich_ai.tin_cay[g] * 100)}%)`
                      : h.so_thich.includes(g) ? " (theo mô hình học máy)" : ""}: {ds.join("; ")}
                  </li>
                ))}
                {Object.keys(h.so_thich_ai.bang_chung).length === 0 && <li>{_t("Không thấy dấu hiệu sở thích nào trong câu.")}</li>}
              </ul>
              {h.khop_nhat?.length > 0 && (
                <p className="nho">
                  Địa điểm có mô tả khớp nhất với câu của bạn: {h.khop_nhat.map((x) => `${x.ten} (${x.diem})`).join(" · ")}
                </p>
              )}
            </details>
          )}
          </details>
          {h.khong_ho_tro?.length > 0 && <p className="hop-tt canh">Chưa hỗ trợ: {h.khong_ho_tro.join(", ")}.</p>}
          {h.ghi_chu?.length > 0 && h.ghi_chu.map((g) => <p key={g} className="hop-tt nho"><BT e="ℹ" /> {g}</p>)}
          {h.thieu?.length > 0 && <p className="hop-tt canh">Cần bổ sung: {h.thieu.join(" ")} – điền ngay bên dưới.</p>}
          {h.muc_goi_y?.length > 0 && (
            // CAU CHUA NEU TIEN (01/12/2026): 3 muc chi tieu goi y (nhu Kham pha buoc 3) - bam la lap lich ngay
            <div className="muc-chi-tieu" role="group" aria-label={_t("Chọn nhanh mức chi tiêu")}>
              <span className="nho">{bt(_t("💡 Câu chưa nêu ngân sách – chọn nhanh một mức để lập lịch ngay (đã tính đủ ở, ăn, vé và đi lại):"))}</span>
              <div className="muc-chi-tieu-ds">
                {h.muc_goi_y.map((m) => (
                  <button key={m.ma} type="button" className="muc-the" disabled={ban}
                          onClick={() => chay(null, cau, {
                            tuyen: h.tuyen, so_ngay: h.so_ngay, so_nguoi: h.so_nguoi, so_thich: h.so_thich,
                            khong_thich: h.khong_thich, nhip: h.nhip, it_di_chuyen: !!h.it_di_chuyen,
                            noi_di: h.noi_di?.ma || null, ngan_sach_tong: m.ngan_sach, hang_ks: m.hang, muc_an: m.an,
                            muc: m.ma })}>
                    <b>{_t(m.ten)}</b>
                    <span className="muc-tien">{trieu(m.ngan_sach)}</span>
                    <span className="nho">{m.mo_ta}</span>
                  </button>
                ))}
              </div>
            </div>
          )}
          {h.goi_y_noi?.length > 0 && (
            <div className="goi-y-nhanh">
              <span className="nho">Gợi ý nơi hợp tháng {Number(ngay_bd.slice(5, 7))} với câu của bạn:</span>
              {h.goi_y_noi.map((g) => (
                <button key={g.ma} className="vien-tron" title={g.ly_do.join("; ")} disabled={ban}
                        onClick={() => chay(null, cau, {
                          tuyen: [g.ma], so_ngay: h.so_ngay, so_nguoi: h.so_nguoi, ngan_sach_tong: h.ngan_sach_tong,
                          so_thich: h.so_thich, khong_thich: h.khong_thich, nhip: h.nhip })}>
                  <BT e="📍" /> {g.ten}{g.ly_do.length > 0 ? ` – ${g.ly_do[0]}` : ""}
                </button>
              ))}
            </div>
          )}
          {mo_sua && <SuaHieu h={h} ch={ch} ban={ban} ngay_bd={ngay_bd}
                               onLap={(sua, ngay) => (datNgayBd(ngay), chay(null, cau, sua, ngay))} />}
        </section>
      )}
      {khoi_phuc && kq?.lich && (
        <p className="hop-tt nho">
          <BT e="🔁" /> {khoi_phuc === "da_luu" ? _t("Đã mở lại lịch đã lưu bạn đang xem trước khi tải lại trang.")
            : _t("Đã mở lại lịch bạn đang xem trước khi tải lại trang (giữ cả các chỉnh sửa).")}
        </p>
      )}
      {kq?.lich && <LichTrinh lich={kq.lich} ban={ban} onHanhDong={hanhDong} onChot={chot}
                                 onSuaNhanh={h ? (g) => chay(null, cau, {
                                   tuyen: h.tuyen, so_ngay: h.so_ngay, so_nguoi: h.so_nguoi, ngan_sach_tong: h.ngan_sach_tong,
                                   so_thich: h.so_thich, khong_thich: h.khong_thich, nhip: h.nhip,
                                   it_di_chuyen: !!h.it_di_chuyen, noi_di: h.noi_di?.ma || null, hang_ks: h.hang_ks?.ma || null,
                                   ...(g.kieu === "ngan_sach" ? { ngan_sach_tong: g.ngan_sach }
                                     : g.kieu === "hang" ? { hang_ks: g.hang, muc_an: g.an } : { so_ngay: g.so_ngay }),
                                   sua_nhanh: g.kieu }) : undefined}
                                 onDoiLich={(l) => datKq((x) => ({ ...x, lich: l }))}
                                 onLamMoi={h ? () => datMoSua(true) : undefined}
                                 onGhep={h ? (ma) => chay(null, cau, {
                                   tuyen: [...(h.tuyen || []), ma], so_ngay: h.so_ngay, so_nguoi: h.so_nguoi,
                                   ngan_sach_tong: h.ngan_sach_tong, so_thich: h.so_thich, khong_thich: h.khong_thich,
                                   nhip: h.nhip }) : undefined} onLapLai={lapLaiHomNay} bao={bao} />}
    </div>
  );
}
