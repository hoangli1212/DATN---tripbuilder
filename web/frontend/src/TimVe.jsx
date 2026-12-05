// TIM VE XE / TAU / MAY BAY (04/12/2026, web/backend/tim_ve.py): chon diem di, diem den, ngay, so nguoi -> theo tung loai
// phuong tien: san bay / ga gan nhat, gia CO NGUON (quan tri nhap) + uoc luong cua app, nut mo trang dat ve that (dien san neu
// duoc), tra gia tren web (chua kiem chung), gia may bay hien tai (Google Flights qua SerpApi - chi khi may chu bat).
// App KHONG ban ve. Mo tu menu "Thêm" hoac tu bang chi phi cua lich trinh.
import { useEffect, useState } from "react";
import { api } from "./api.js";
import { congNgay, tien } from "./dinh_dang.js";
import { HopThoai } from "./tai_khoan.jsx";
import { tt as _t } from "./giao_dien.jsx";
import { phat } from "./su_kien.js";
import { BT } from "./bieu_tuong.jsx";

export const moTimVe = (d = {}) => phat("tim-ve:mo", d);
const BIEU_TUONG = { may_bay: "✈", tau_hoa: "🚆", xe_khach: "🚌", tau_thuy: "⛴" };
const MUC_GIA = { low: "thấp hơn thường lệ", typical: "như thường lệ", high: "cao hơn thường lệ" };

const homNay = () => {                                  // ngay theo gio MAY (toISOString la UTC: 0-7h sang o VN lech 1 ngay)
  const d = new Date();
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
};
const gioPhut = (p) => (p == null ? "" : p >= 60 ? `${Math.floor(p / 60)} ${_t("giờ")}${p % 60 ? ` ${p % 60} ${_t("phút")}` : ""}`
  : `${p} ${_t("phút")}`);

function doc(k, mac_dinh) {
  try {
    return JSON.parse(localStorage.getItem(k) || "null") || mac_dinh;
  } catch {
    return mac_dinh;
  }
}

function LienKet({ ds }) {
  if (!ds?.length) return null;
  return (
    <div className="tv-lien-ket">
      {ds.map((l) => (
        <a key={l.ten} className="nut nut-nho nut-vien" href={l.url} target="_blank" rel="noopener noreferrer"
           title={l.dien_san ? _t("Mở trang, đã điền sẵn hành trình") : _t("Mở trang, nhập hành trình ở trang đó")}>
          <BT e="🔗" /> {l.ten}{l.dien_san ? "" : <span className="nho"> ({_t("tự nhập hành trình")})</span>}
        </a>
      ))}
    </div>
  );
}

function BangCoNguon({ ds, chieu }) {
  if (!ds?.length) return null;
  return (
    <div className="bang-cuon">
      <table className="bang tv-bang">
        <caption className="nho">{chieu} {_t("(giá có nguồn do quản trị nhập)")}</caption>
        <thead><tr><th>{_t("Hãng / nhà xe")}</th><th>{_t("Giờ đi")}</th><th>{_t("Thời gian")}</th>
          <th className="phai">{_t("Giá / người")}</th><th>{_t("Nguồn")}</th></tr></thead>
        <tbody>
          {ds.map((x, i) => (
            <tr key={i}>
              <td>{x.hang || "–"}{x.ngay_chay && <><br /><span className="nho">{_t("chạy")} {x.ngay_chay}</span></>}</td>
              <td>{x.gio_di || "–"}</td>
              <td>{gioPhut(x.phut) || "–"}</td>
              <td className="phai">{tien(x.gia_nguoi)}</td>
              <td className="nho">{/^https?:/.test(x.nguon)
                ? <a href={x.nguon} target="_blank" rel="noopener noreferrer">{new URL(x.nguon).hostname}</a> : x.nguon}
                {x.ngay_kiem_tra && <>, {_t("kiểm tra")} {x.ngay_kiem_tra}</>}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function GiaWeb({ tu, den, loai }) {
  const [kq, datKq] = useState(null);
  const [cho, datCho] = useState(false);
  const [loi, datLoi] = useState("");
  useEffect(() => {
    datKq(null);
    datLoi("");
  }, [tu, den, loai]);
  const tra = () => {
    datCho(true);
    datLoi("");
    api.timVeWeb(tu, den, loai).then(datKq).catch((e) => datLoi(e.message)).finally(() => datCho(false));
  };
  if (!kq) {
    return (
      <div className="tv-web">
        <button className="nut nut-nho nut-mem" onClick={tra} disabled={cho}>
          <BT e="🌐" /> {cho ? _t("Đang tra trên web…") : _t("Tra giá trên web")}
        </button>
        {loi && <span className="loi-chu nho"> {loi}</span>}
      </div>
    );
  }
  return (
    <div className="tv-web">
      <p className="nho">{_t("Trích từ các trang web, chưa kiểm chứng; giá có thể đã cũ.")} {kq.nguon}, {kq.ngay_tra}.</p>
      {!kq.ket_qua?.length && <p className="nho">{_t("Không tìm thấy trang nào nhắc giá cho chặng này.")}</p>}
      <ul className="tv-web-ds">
        {kq.ket_qua?.map((r) => (
          <li key={r.url}>
            <a href={r.url} target="_blank" rel="noopener noreferrer">{r.tieu_de || r.trang}</a>
            <span className="nho"> {r.trang}{r.ngay_dang ? `, ${r.ngay_dang}` : ""}</span>
            {r.gia?.length > 0 && <div className="tv-web-gia">{_t("Giá nhắc tới:")} {r.gia.map((g) => tien(g.so_tien)).join(", ")}</div>}
          </li>
        ))}
      </ul>
    </div>
  );
}

function GiaMayBay({ di, den, ngay, chieu, so_nguoi }) {
  const [kq, datKq] = useState(null);
  const [cho, datCho] = useState(false);
  const [loi, datLoi] = useState("");
  useEffect(() => {
    datKq(null);
    datLoi("");
  }, [di, den, ngay]);
  const tra = () => {
    datCho(true);
    datLoi("");
    api.timVeMayBay(di, den, ngay).then(datKq).catch((e) => datLoi(e.message)).finally(() => datCho(false));
  };
  if (!kq) {
    return (
      <div className="tv-web">
        <button className="nut nut-nho nut-chinh" onClick={tra} disabled={cho}>
          <BT e="🛫" /> {cho ? _t("Đang lấy giá…") : `${_t("Xem giá máy bay hiện tại")} (${chieu})`}
        </button>
        {loi && <span className="loi-chu nho"> {loi}</span>}
      </div>
    );
  }
  return (
    <div className="tv-may-bay">
      <p className="nho">
        {chieu}: {di} – {den}, {kq.ngay}. {kq.thap_nhat ? <>{_t("Thấp nhất")} <b>{tien(kq.thap_nhat)}</b>/{_t("người")}
          {kq.muc_gia && MUC_GIA[kq.muc_gia] ? `, ${_t(MUC_GIA[kq.muc_gia])}` : ""}. </> : null}
        {kq.nguon}, {_t("lúc")} {kq.luc.replace("T", " ")}.
      </p>
      {!kq.chuyen.length ? <p className="nho">{_t("Không có chuyến bay thẳng hoặc nối chuyến nào cho ngày này.")}</p> : (
        <div className="bang-cuon">
          <table className="bang tv-bang">
            <thead><tr><th>{_t("Hãng")}</th><th>{_t("Giờ bay")}</th><th>{_t("Thời gian")}</th>
              <th className="phai">{_t("Giá / người")}</th>{so_nguoi > 1 && <th className="phai">{so_nguoi} {_t("người")}</th>}</tr></thead>
            <tbody>
              {kq.chuyen.map((c, i) => (
                <tr key={i}>
                  <td>{c.hang}<br /><span className="nho">{c.so_hieu}</span></td>
                  <td>{c.cat_canh} – {c.ha_canh}{c.diem_dung > 0 && <><br /><span className="nho">{c.diem_dung} {_t("điểm dừng")}</span></>}</td>
                  <td>{gioPhut(c.phut)}</td>
                  <td className="phai">{tien(c.gia_nguoi)}</td>
                  {so_nguoi > 1 && <td className="phai">{tien(c.gia_nguoi * so_nguoi)}</td>}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
      <p className="nho">{_t(kq.luu_y)}</p>
    </div>
  );
}

function Nhom({ n, kq }) {
  const ve = !!kq.ngay_ve;
  const dm = n.dau_moi;
  return (
    <section className={"tv-nhom" + (n.co ? "" : " tv-khong")}>
      <h3>{_t(n.ten)}</h3>
      {!n.co ? <p className="nho">{n.ly_do}</p> : (
        <>
          {dm && (
            <p className="tv-dau-moi">
              <BT e={BIEU_TUONG[n.loai]} /> {n.loai === "may_bay" ? `${_t("Sân bay")} ${dm.di.ten} (${dm.di.ma}) → ${dm.den.ten} (${dm.den.ma})`
                : `${_t("Ga")} ${dm.di.ten} → ${_t("ga")} ${dm.den.ten}`}
              <span className="nho"> ({_t("cách trung tâm vùng")} ~{dm.di.km} km {_t("và")} ~{dm.den.km} km)</span>
            </p>
          )}
          {n.ghi_chu?.map((g) => <p key={g} className="nho">{g}</p>)}
          <BangCoNguon ds={n.chuyen_co_nguon} chieu={_t("Chiều đi")} />
          {ve && <BangCoNguon ds={n.chuyen_co_nguon_ve} chieu={_t("Chiều về")} />}
          {n.tra_gia_may_bay && (
            <>
              <GiaMayBay di={dm.di.ma} den={dm.den.ma} ngay={kq.ngay} chieu={_t("chiều đi")} so_nguoi={kq.so_nguoi} />
              {ve && <GiaMayBay di={dm.den.ma} den={dm.di.ma} ngay={kq.ngay_ve} chieu={_t("chiều về")} so_nguoi={kq.so_nguoi} />}
            </>
          )}
          <LienKet ds={n.lien_ket} />
          {ve && n.lien_ket_ve?.length > 0 && <><p className="nho tv-ve">{_t("Chiều về:")}</p><LienKet ds={n.lien_ket_ve} /></>}
          <GiaWeb tu={kq.tu.ma} den={kq.den.ma} loai={n.loai} />
        </>
      )}
    </section>
  );
}

function UocLuong({ x, nhan }) {
  if (!x) return null;
  return (
    <li>
      {nhan}: <b>{x.phuong_tien}</b>{x.km ? `, ~${x.km} km` : ""}{x.phut ? `, ~${gioPhut(x.phut)} ${_t("từ cửa đến cửa")}` : ""},
      {" "}<b>{tien(x.tien_nguoi)}</b>/{_t("người")} ({x.co_nguon ? _t("giá có nguồn") : _t("ước lượng")})
    </li>
  );
}

function TimVe({ ch, dau, onDong }) {
  const nho = doc("tb_tim_ve", {});
  const [tu, datTu] = useState(dau.tu || nho.tu || doc("tb_di_dau_gan", {}).tu || "");
  const [den, datDen] = useState(dau.den || "");
  const [ngay, datNgay] = useState(dau.ngay && dau.ngay >= homNay() ? dau.ngay : congNgay(homNay(), 7));
  const [khu_hoi, datKhuHoi] = useState(!!dau.ngay_ve);
  const [ngay_ve, datNgayVe] = useState(dau.ngay_ve || congNgay(dau.ngay && dau.ngay >= homNay() ? dau.ngay : congNgay(homNay(), 7), 3));
  const [so_nguoi, datSoNguoi] = useState(dau.so_nguoi || nho.so_nguoi || 1);
  const [kq, datKq] = useState(null);
  const [loi, datLoi] = useState("");
  const [cho, datCho] = useState(false);
  const [trang_thai, datTrangThai] = useState(null);
  useEffect(() => {
    api.timVeTrangThai().then(datTrangThai).catch(() => {});
  }, []);
  useEffect(() => {
    if (!tu || !den || tu === den || !ngay) {
      datKq(null);
      datLoi(tu && tu === den ? _t("Điểm đi và điểm đến trùng nhau.") : "");
      return undefined;
    }
    let huy = false;
    datCho(true);
    datLoi("");
    const id = setTimeout(() => {
      try {
        localStorage.setItem("tb_tim_ve", JSON.stringify({ tu, so_nguoi }));
      } catch { /* bo qua */ }
      api.timVe({ tu, den, ngay, so_nguoi, ngay_ve: khu_hoi ? ngay_ve : "" })
        .then((r) => !huy && datKq(r)).catch((e) => !huy && (datKq(null), datLoi(e.message)))
        .finally(() => !huy && datCho(false));
    }, 300);
    return () => {
      huy = true;
      clearTimeout(id);
    };
  }, [tu, den, ngay, khu_hoi, ngay_ve, so_nguoi]);
  const chonVung = (gt, dat, nhan) => (
    <label className="tv-o">
      <span className="nho">{nhan}</span>
      <select className="o-nhap" value={gt} onChange={(e) => dat(e.target.value)} aria-label={nhan}>
        <option value="">{_t("– chọn vùng –")}</option>
        {ch.vung.map((x) => <option key={x.ma} value={x.ma}>{x.ten}</option>)}
      </select>
    </label>
  );
  return (
    <HopThoai tieu_de={_t("Tìm vé xe, tàu, máy bay")} onDong={onDong} rong={900} lop="tv">
      <div className="tv-loc">
        {chonVung(tu, datTu, _t("Đi từ"))}
        <button className="nut nut-nho nut-mem tv-doi" type="button" onClick={() => (datTu(den), datDen(tu))}
                aria-label={_t("Đổi chiều đi và đến")} title={_t("Đổi chiều đi và đến")}><BT e="⇄" /></button>
        {chonVung(den, datDen, _t("Đến"))}
        <label className="tv-o"><span className="nho">{_t("Ngày đi")}</span>
          <input className="o-nhap" type="date" value={ngay} min={homNay()} onChange={(e) => datNgay(e.target.value)} /></label>
        <label className="tv-o tv-khu-hoi"><span className="nho">
          <input type="checkbox" checked={khu_hoi} onChange={(e) => datKhuHoi(e.target.checked)} /> {_t("Khứ hồi, ngày về")}</span>
          <input className="o-nhap" type="date" value={ngay_ve} min={ngay} disabled={!khu_hoi}
                 onChange={(e) => datNgayVe(e.target.value)} aria-label={_t("Ngày về")} /></label>
        <label className="tv-o tv-so"><span className="nho">{_t("Số người")}</span>
          <input className="o-nhap" type="number" min={1} max={20} value={so_nguoi}
                 onChange={(e) => datSoNguoi(Math.max(1, Math.min(20, Number(e.target.value) || 1)))} /></label>
      </div>
      {loi && <p className="loi-chu">{loi}</p>}
      {!tu || !den ? <p className="nho">{_t("Chọn nơi đi và nơi đến để xem các cách đi, giá tham khảo và trang đặt vé.")}</p>
        : cho && !kq ? <div className="khung-cho" style={{ height: 220 }} />
          : kq && (
            <div className={"tv-kq" + (cho ? " dang-tai" : "")}>
              <ul className="tv-uoc">
                <UocLuong x={kq.uoc_luong.di} nhan={`${_t("Ứng dụng ước lượng chiều đi")}`} />
                <UocLuong x={kq.uoc_luong.ve} nhan={`${_t("Chiều về")}`} />
              </ul>
              {kq.nhom.map((n) => <Nhom key={n.loai} n={n} kq={kq} />)}
              <p className="nho tv-luu-y">{_t(kq.luu_y)}
                {trang_thai && !trang_thai.bat && ` ${_t("Giá máy bay hiện tại chưa bật trên máy chủ này.")}`}
                {trang_thai?.bat && ` ${_t("Lượt tra giá máy bay còn trong tháng:")} ${trang_thai.con_lai}.`}</p>
            </div>
          )}
    </HopThoai>
  );
}

export function TimVeHost({ ch }) {
  const [mo, datMo] = useState(null);
  useEffect(() => {
    const f = (e) => datMo(e.detail || {});
    window.addEventListener("tim-ve:mo", f);
    return () => window.removeEventListener("tim-ve:mo", f);
  }, []);
  return mo ? <TimVe ch={ch} dau={mo} onDong={() => datMo(null)} /> : null;
}
