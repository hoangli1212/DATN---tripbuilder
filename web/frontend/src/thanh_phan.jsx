import { lazy, Suspense, useCallback, useEffect, useState } from "react";
import { giaVe, tien } from "./dinh_dang.js";
import { useChiTiet } from "./ChiTietDiaDiem.jsx";
import { tt as _t } from "./giao_dien.jsx";
import { BT, boBieuTuong, bt } from "./bieu_tuong.jsx";

// ---------------------------------------------------------------- nhan ly do goi y (mau theo loai)
export function Chip({ chu, loai = "tt" }) {
  return <span className={`chip chip-${loai}`}>{bt(chu)}</span>;
}

export function Chips({ ds = [], toi_da = 4 }) {
  if (!ds.length) return null;
  return (
    <div className="chips">
      {ds.slice(0, toi_da).map((c, i) => (
        <Chip key={i} chu={c.chu} loai={c.loai} />
      ))}
    </div>
  );
}

// ---------------------------------------------------------------- anh (Wikimedia Commons), thieu anh -> nen mau + bieu tuong
// anh Commons (Special:FilePath?width=480) -> ban rong hon cho khung lon
export const anhRong = (u, w) => (!u ? u : /[?&]width=\d+/.test(u) ? u.replace(/([?&]width=)\d+/, `$1${w}`) : `${u}${u.includes("?") ? "&" : "?"}width=${w}`);
// tac gia Commons co the chua cu phap wiki "[//commons... User:Ten Ten]" -> chi lay ten
export const tacGia = (s) => String(s || "").replace(/\[\/\/\S+\s+([^\]]+)\]/g, "$1").replace(/<[^>]+>/g, "").trim() || "Wikimedia Commons";
// ANH MINH HOA (07/12/2026): diem khong co anh that -> may chu gui anh that cua diem cung loai, cung vung (minh_hoa, chup)
export const chuMinhHoa = (a) => `${_t("Ảnh minh họa")}: ${_t("chụp")} ${a.chup}, ${_t("không phải ảnh nơi này")}`;
export function Anh({ anh, bieu_tuong = "📍", ten, cao = 150 }) {
  const [loi, datLoi] = useState(false);
  if (!anh || loi) {
    return (
      <div className="anh anh-trong" style={{ height: cao }} aria-hidden="true">
        <BT e={bieu_tuong} />
      </div>
    );
  }
  return (
    <div className="anh" style={{ height: cao }}>
      <img src={anh.url} alt={anh.minh_hoa ? chuMinhHoa(anh) : ten} loading="lazy" onError={() => datLoi(true)} />
      {anh.minh_hoa && <span className="anh-minh-hoa" title={chuMinhHoa(anh)}>{_t("Ảnh minh họa")}</span>}
      <a className="anh-nguon" href={anh.trang} target="_blank" rel="noreferrer" title={`${anh.tac_gia}, ${anh.giay_phep}`}>
        ©
      </a>
    </div>
  );
}

// ---------------------------------------------------------------- bo suu tap anh (trang chi tiet dia diem)
// ds: [{url, nho?, trang, tac_gia, giay_phep}] - anh loi tai thi tu bo qua; ← / → de chuyen anh khi dang chon khung anh.
const HopAnh = lazy(() => import("./HopAnh.jsx"));       // xem anh toan man hinh (nap khi bam)

export function BoAnh({ ds = [], ten, bieu_tuong = "📍", cao = 280 }) {
  const [loi, datLoi] = useState({});
  const [i, datI] = useState(0);
  const [lon, datLon] = useState(false);
  const tot = ds.filter((a) => a?.url && !loi[a.url]);
  const n = tot.length;
  const j = n ? Math.min(i, n - 1) : 0;
  if (!n) return <Anh anh={null} bieu_tuong={bieu_tuong} ten={ten} cao={Math.round(cao * 0.7)} />;
  const a = tot[j];
  const sang = (d) => datI((x) => (Math.min(x, n - 1) + d + n) % n);
  return (
    <div className="bo-anh" tabIndex={0} aria-roledescription={_t("bộ sưu tập ảnh")} aria-label={`${_t("Ảnh")} ${ten}`}
         onKeyDown={(e) => (e.key === "ArrowLeft" ? sang(-1) : e.key === "ArrowRight" ? sang(1) : null)}>
      <div className="bo-anh-chinh" style={{ height: cao }}>
        <img key={a.url} src={a.url} alt={`${ten} – ${_t("ảnh")} ${j + 1}`} loading="lazy" className="bo-anh-phong-to"
             onClick={() => datLon(true)} onError={() => datLoi((x) => ({ ...x, [a.url]: true }))} />
        <button type="button" className="bo-anh-nut toan" onClick={() => datLon(true)} aria-label={_t("Xem ảnh toàn màn hình")}
                title={_t("Xem ảnh toàn màn hình")}><BT e="⛶" /></button>
        {n > 1 && (
          <>
            <button type="button" className="bo-anh-nut trai" onClick={() => sang(-1)} aria-label={_t("Ảnh trước")}>‹</button>
            <button type="button" className="bo-anh-nut phai" onClick={() => sang(1)} aria-label={_t("Ảnh sau")}>›</button>
            <span className="bo-anh-dem">{j + 1}/{n}</span>
          </>
        )}
      </div>
      {a.minh_hoa && <span className="anh-minh-hoa">{_t("Ảnh minh họa")}</span>}
      <p className="bo-anh-nguon nho">
        {a.minh_hoa && <><b>{chuMinhHoa(a)}.</b>{" "}</>}
        <BT e="📷" /> {a.tac_gia || "Wikimedia Commons"}, {a.giay_phep},{" "}
        <a href={a.trang} target="_blank" rel="noopener noreferrer">{_t("Wikimedia Commons")}</a>
      </p>
      {n > 1 && (
        <div className="bo-anh-nho" role="tablist">
          {tot.map((x, k) => (
            <button key={x.url} type="button" role="tab" aria-selected={k === j} className={k === j ? "dang" : ""}
                    onClick={() => datI(k)} aria-label={`${_t("Ảnh")} ${k + 1}`}>
              <img src={x.nho || x.url} alt="" loading="lazy" onError={() => datLoi((y) => ({ ...y, [x.url]: true }))} />
            </button>
          ))}
        </div>
      )}
      {lon && (
        <Suspense fallback={null}>
          <HopAnh ds={tot} i={j} ten={ten} onDong={(k) => (datLon(false), k != null && datI(k))} />
        </Suspense>
      )}
    </div>
  );
}

// ---------------------------------------------------------------- BIA CHUYEN DI (01/12/2026, web/DESIGN.md): anh vung +
// ten serif + meta tren lop toi dan; dung o lich trinh (LichTrinh) va ban xem lich da luu / chia se (XemChiDoc).
// Khong co anh / anh loi -> children (dau lich dang chu).
export function BiaChuyen({ anh, ten, meta, children }) {
  const [loi, datLoi] = useState(false);
  if (!anh || loi) return children || null;
  return (
    <div className="ltt-bia">
      <img src={anhRong(anh.url, 1600)} alt="" onError={() => datLoi(true)} />
      <div className="ltt-bia-chu">
        <h2>{ten}</h2>
        {meta && <p>{meta}</p>}
      </div>
      <a className="ltt-nguon" href={anh.trang} target="_blank" rel="noreferrer">
        {_t("Ảnh")}: {tacGia(anh.tac_gia)}, {anh.giay_phep}
      </a>
    </div>
  );
}

// ---------------------------------------------------------------- BIA VUNG (01/12/2026, web/DESIGN.md): anh vung + ten serif
// (Kham pha buoc 2); cung anh the vung / bia lich trinh (may chu anh_vung). Anh loi -> khong hien gi.
export function BiaVung({ anh, ten, phu }) {
  const [loi, datLoi] = useState(false);
  if (!anh || loi) return null;
  return (
    <div className="bia-vung">
      <img src={anhRong(anh.url, 1600)} alt="" onError={() => datLoi(true)} />
      <div className="bia-vung-chu">
        <p className="bia-vung-ten">{ten}</p>
        {phu && <p>{phu}</p>}
      </div>
      <a className="ltt-nguon" href={anh.trang} target="_blank" rel="noreferrer">
        {_t("Ảnh")}: {tacGia(anh.tac_gia)}, {anh.giay_phep}
      </a>
    </div>
  );
}

// ---------------------------------------------------------------- the noi den (vung)
export function TheVung({ v, onChon }) {
  return (
    <button className="the the-vung" onClick={() => onChon(v)}>
      <div className="the-vung-anh">
        <Anh anh={v.anh} bieu_tuong="🧭" ten={v.ten} cao={170} />
        {v.dau && <span className="huy-hieu">{bt(_t("🏆 Gợi ý hàng đầu"))}</span>}
        <h3>{v.ten}</h3>
      </div>
      <div className="the-than">
        <Chips ds={v.chips} toi_da={3} />
        {v.noi_bat?.length > 0 && <p className="nho">Nổi bật: {v.noi_bat.join(", ")}</p>}
        <span className="lien-ket">{_t("Chọn nơi này")}</span>
      </div>
    </button>
  );
}

// ---------------------------------------------------------------- the dia diem
export function TheDiaDiem({ d, da_chon, onChon, nut = "chon" }) {
  const ct = useChiTiet();
  return (
    <div className={`the the-dd ${da_chon ? "dang-chon" : ""}`}>
      <Anh anh={d.anh} bieu_tuong={d.bieu_tuong} ten={d.ten} cao={130} />
      <div className="the-than">
        <h4>
          {ct && d.ma != null ? (
            <button className="ten-link" onClick={() => ct.moChiTiet(d.ma, da_chon ? null : () => onChon(d))}
                    title={_t("Xem chi tiết, đánh giá")}>
              <BT e={d.bieu_tuong} /> {d.ten}
            </button>
          ) : (
            <><BT e={d.bieu_tuong} /> {d.ten}</>
          )}
        </h4>
        <p className="nho">
          {d.nhom}<span className="du-kien"><BT e="🎟" /> {d.gia ? (d.gia_don_vi ? `thuê ${giaVe(d.gia, d)}` : `vé ~${tien(d.gia)}`) : "miễn phí / chưa có giá vé"}</span>
        </p>
        <Chips ds={d.chips} toi_da={3} />
        <button className={`nut nut-nho ${da_chon ? "nut-chinh" : "nut-vien"}`} onClick={() => onChon(d)}>
          {bt(nut === "them" ? "➕ Thêm vào lịch" : da_chon ? "💚 Đã chọn" : "➕ Chọn")}
        </button>
      </div>
    </div>
  );
}

// ---------------------------------------------------------------- ke goi y (mot hang the, kieu YouTube)
// LOGO = TAM BIEN CHI DAN (02/12/2026, huong B "Bien chi duong", web/DESIGN.md "Nhận diện"): bien xanh quoc lo, vien trang
// trong long bien, mui ten + ten app chu hep. Cot cay so van la ky hieu chang duong trong lich trinh.
export function LogoBien() {
  return (
    <span className="logo-bien">
      <span className="logo-bien-trong">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round"
             aria-hidden="true" focusable="false"><path d="M7 17 17 7" /><path d="M9 7h8v8" /></svg>
        Đi đâu đây
      </span>
    </span>
  );
}

// LOGO = COT CAY SO (cot moc tren quoc lo Viet Nam: than trang, dau son do) mang chu Đ. Diem nhan nhan dien DUY NHAT
// cua app (cung hinh voi cot moc tren tuyen lich trinh) - web/DESIGN.md "Nhận diện".
export function LogoCot({ className = "" }) {
  return (
    <svg className={`logo-cot ${className}`} viewBox="0 0 28 36" aria-hidden="true" focusable="false">
      <path d="M3 35V13a11 11 0 0 1 22 0v22z" fill="#fff" stroke="currentColor" strokeWidth="1.8" strokeLinejoin="round" />
      <path d="M3.9 14.6V13a10.1 10.1 0 0 1 20.2 0v1.6z" className="logo-cot-dau" />
      <text x="14" y="30.5" textAnchor="middle" fontSize="13" fontWeight="700" fill="#15232b"
            fontFamily="'Be Vietnam Pro', system-ui, sans-serif">Đ</text>
    </svg>
  );
}

export function Ke({ tieu_de, phu, children, cot = "luoi-4" }) {
  return (
    <section className="ke">
      <div className="ke-dau">
        <h2>{boBieuTuong(tieu_de)}</h2>
        {phu && <p className="nho">{phu}</p>}
      </div>
      <div className={`luoi ${cot}`}>{children}</div>
    </section>
  );
}

export function KhungCho({ so = 3, cao = 260 }) {
  return (
    <div className="luoi luoi-3">
      {Array.from({ length: so }).map((_, i) => (
        <div key={i} className="the khung-cho" style={{ height: cao }} />
      ))}
    </div>
  );
}

// ---------------------------------------------------------------- thong bao nho goc man hinh
export function useThongBao() {
  const [tb, datTb] = useState(null);
  useEffect(() => {
    if (!tb) return undefined;
    const t = setTimeout(() => datTb(null), 4200);
    return () => clearTimeout(t);
  }, [tb]);
  const bao = useCallback((chu, loai = "ok") => datTb({ chu, loai, k: Date.now() }), []);
  const nut = tb ? (
    <div key={tb.k} className={`thong-bao thong-bao-${tb.loai}`} role="status">
      {tb.chu}
    </div>
  ) : null;
  return [bao, nut];
}

export function Sao({ gia_tri, onChon }) {
  return (
    <div className="sao" role="radiogroup" aria-label={_t("Chấm điểm lịch trình")}>
      {[1, 2, 3, 4, 5].map((s) => (
        <button key={s} role="radio" aria-checked={gia_tri === s} className={s <= (gia_tri || 0) ? "sang" : ""}
                onClick={() => onChon(s)} title={`${s} sao`}>
          ★
        </button>
      ))}
    </div>
  );
}
