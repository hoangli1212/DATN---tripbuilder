import { useEffect, useRef, useState } from "react";
import KhamPha from "./KhamPha.jsx";
import TrangChu from "./TrangChu.jsx";
import SoSanh from "./SoSanh.jsx";
import AiTongQuan from "./AiTongQuan.jsx";
import TrangTaiKhoan from "./TrangTaiKhoan.jsx";
import QuanTri from "./QuanTri.jsx";
import { DieuKhoan, HuongDan, QuyenRiengTu } from "./TrangThongTin.jsx";
import { MenuTaiKhoan, TaiKhoanProvider, TrangDatLaiMatKhau, useTaiKhoan } from "./tai_khoan.jsx";
import { ChiTietProvider } from "./ChiTietDiaDiem.jsx";
import TrangChiaSe from "./TrangChiaSe.jsx";
import TrangCungSua from "./TrangCungSua.jsx";
import TroLyAI, { HoiThoaiProvider } from "./TroLyAI.jsx";
import { api, tk } from "./api.js";
import { ngayVN } from "./dinh_dang.js";
import { LogoBien, useThongBao } from "./thanh_phan.jsx";
import { CaiTroNang, NgonNguProvider, NutCheDo, NutNgonNgu, useNgonNgu } from "./giao_dien.jsx";
import { chayHuongDan } from "./huong_dan_nhanh.js";
import { GanToiHost, moGanToi } from "./GanToi.jsx";
import { CauGiaoTiepHost, moCauGiaoTiep } from "./CauGiaoTiep.jsx";
import { moTimNhanh, TimNhanhHost } from "./TimNhanh.jsx";
import { moSoSanhVung, SoSanhVungHost } from "./SoSanhVung.jsx";
import { moTimVe, TimVeHost } from "./TimVe.jsx";
import { choMoChuyen } from "./su_kien.js";
import { BT, bt } from "./bieu_tuong.jsx";

// DUONG DAN cho tung trang (sua 13/11/2026: truoc chi doi trang trong bo nho -> nut Quay lai / tai lai trang mat cho dang
// xem). Backend (va vite dev) tra index.html cho moi duong dan.
// 20/11/2026 (don gian hoa): trang chinh "/" = o nhap gop lap lich bang mot cau + tro ly AI; Kham pha chuyen sang
// /kham-pha; /mot-cau (link cu) -> trang chinh.
const DUONG = {
  tro_ly: "/", kham_pha: "/kham-pha", so_sanh: "/so-sanh", ai: "/ai", tai_khoan: "/tai-khoan", quan_tri: "/quan-tri",
  huong_dan: "/huong-dan", quyen_rieng_tu: "/quyen-rieng-tu", dieu_khoan: "/dieu-khoan",
};
const MUC_TK = ["lich", "hanh_trinh", "yeu_thich", "bao_loi", "ho_so"];

function docDuong(p) {
  let m = p.match(/^\/dat-lai-mat-khau\/([A-Za-z0-9_-]{20,100})$/);
  if (m) return { the: "dat_lai", token: m[1] };
  m = p.match(/^\/chia-se\/([A-Za-z0-9_-]{8,40})$/);
  if (m) return { the: "chia_se", ma: m[1] };
  m = p.match(/^\/cung-sua\/([A-Za-z0-9_-]{8,40})$/);
  if (m) return { the: "cung_sua", ma: m[1] };
  m = p.match(/^\/tai-khoan(?:\/([a-z_]+))?\/?$/);
  if (m) return { the: "tai_khoan", muc: MUC_TK.includes(m[1]) ? m[1] : "lich" };
  if (/^\/mot-cau\/?$/.test(p)) return { the: "tro_ly" };
  const the = Object.keys(DUONG).find((k) => DUONG[k] === (p.replace(/\/+$/, "") || "/"));
  return { the: the || "tro_ly" };
}

function KhoiDong({ loi }) {
  const { t } = useNgonNgu();
  return (
    <div className="khoi-dong">
      <div className="la-ban" aria-hidden="true"><BT e="🧭" /></div>
      <h2>{loi ? t("Chưa kết nối được máy chủ") : t("Đang chuẩn bị gợi ý cho bạn…")}</h2>
      <p className="nho">
        {loi || t("Lần đầu mở, máy chủ cần khoảng nửa phút để nạp mô hình gợi ý và bộ lập lịch.")}
      </p>
    </div>
  );
}

// thong bao CHUNG cua quan tri (khong gan vung) - dong duoc, nho theo trinh duyet
function ThongBaoChung() {
  const [ds, datDs] = useState([]);
  const [da_dong, datDaDong] = useState(() => {
    try {
      return JSON.parse(localStorage.getItem("tb_da_dong") || "[]");
    } catch {
      return [];
    }
  });
  useEffect(() => {
    api.thongBao().then((r) => datDs(r.ds)).catch(() => {});
  }, []);
  const dong = (id) => {
    const moi = [...da_dong, id].slice(-50);
    datDaDong(moi);
    try {
      localStorage.setItem("tb_da_dong", JSON.stringify(moi));
    } catch {
      /* che do rieng tu */
    }
  };
  const hien = ds.filter((x) => !da_dong.includes(x.id));
  if (!hien.length) return null;
  return (
    <div className="bang-thong-bao">
      {hien.map((x) => (
        <div key={x.id} className={`hop-tt ${x.muc === "canh_bao" ? "canh" : ""} tb-dong`} role="status">
          <span>
            <BT e={x.muc === "canh_bao" ? "⚠" : "📢"} /> {x.ten_vung ? <b>{x.ten_vung}: </b> : null}{x.noi_dung}
          </span>
          <button className="nut nut-nho nut-trong" onClick={() => dong(x.id)} aria-label="Đóng thông báo / Close"><BT e="✕" /></button>
        </div>
      ))}
    </div>
  );
}

// ✅ SAN SANG CHO CHUYEN DI (22/11/2026; TripIt / PackPoint): viec can lam truoc khi di tinh tu du lieu nguoi dung da nhap
// (dat cho o / ve chang xa, hanh ly, chia se) + du bao cac ngay dau. Bam 1 viec -> mo thang chuyen di o dung muc.
const NHAN_VIEC = { ngay: "Chọn ngày đi", cho_o: "Đặt chỗ ở", di_lai: "Đặt vé đi lại", hanh_ly: "Soạn hành lý",
  chia_se: "Chia sẻ lịch cho bạn đồng hành" };

function SanSang({ id, onDen }) {
  const { t } = useNgonNgu();
  const [s, datS] = useState(null);
  useEffect(() => {
    tk.sanSang(id).then(datS).catch(() => datS(null));
  }, [id]);
  if (!s) return null;
  const mo = (muc) => {
    choMoChuyen.id = id;
    choMoChuyen.muc = muc === "lich" ? null : muc;
    onDen("tai_khoan", "lich");
  };
  const phu = (v) => (v.tong ? ` ${v.so}/${v.tong}` : v.so_chang ? ` (${v.so_chang} ${t("chặng xa")})` : "");
  return (
    <div className="san-sang">
      <div className="ss-dau">
        <b><BT e="✅" /> {t("Sẵn sàng")} {s.xong}/{s.tong}</b>
        <span className="ss-thanh" role="progressbar" aria-valuemin={0} aria-valuemax={s.tong} aria-valuenow={s.xong}
              aria-label={t("Sẵn sàng cho chuyến đi")}>
          <span style={{ width: `${(s.xong / Math.max(1, s.tong)) * 100}%` }} />
        </span>
      </div>
      <ul className="ss-viec">
        {s.viec.map((v) => (
          <li key={v.ma} className={v.xong ? "xong" : ""}>
            <span aria-hidden="true"><BT e={v.xong ? "☑" : "☐"} /></span>{" "}
            {v.xong ? <span>{t(NHAN_VIEC[v.ma] || v.ten)}{phu(v)}</span>
              : <button className="ten-link" onClick={() => mo(v.muc)}>{t(NHAN_VIEC[v.ma] || v.ten)}{phu(v)}</button>}
            {v.tuy_chon && <span className="nho"> ({t("tùy chọn")})</span>}
          </li>
        ))}
      </ul>
      {s.du_bao?.length > 0 && (
        <div className="ss-du-bao nho">
          {s.du_bao.map((x) => (
            <span key={x.ngay}>
              {ngayVN(x.ngay).slice(0, 5)} {x.ten_vung}: {x.mo_ta} {Math.round(x.tmin ?? x.tmax)}–{Math.round(x.tmax)}°C
              {x.p_mua != null ? `, ${t("mưa")} ${Math.round(x.p_mua * 100)}%` : ""}
            </span>
          ))}
        </div>
      )}
    </div>
  );
}

// chuyen da luu sap bat dau (<= 30 ngay) -> nhac tren trang dau
function ChuyenSapToi({ onDen }) {
  const { nd } = useTaiKhoan();
  const { t } = useNgonNgu();
  const [x, datX] = useState(null);
  const [db, datDb] = useState([]);                  // lich sap / dang di co du bao xau hoac doi
  useEffect(() => {
    if (!nd) return datDb([]);
    tk.canhBaoDuBao().then((r) => datDb(r.ds)).catch(() => {});
    return undefined;
  }, [nd]);
  useEffect(() => {
    if (!nd) return datX(null);
    tk.dsLich().then((r) => {
      const hn = new Date();
      hn.setHours(0, 0, 0, 0);
      const sap = r.ds
        .filter((l) => l.ngay_bd)
        .map((l) => ({ ...l, con: Math.round((new Date(l.ngay_bd + "T00:00:00") - hn) / 86400000) }))
        .filter((l) => l.con >= 0 && l.con <= 30)
        .sort((a, b) => a.con - b.con);
      datX(sap[0] || null);
    }).catch(() => {});
    return undefined;
  }, [nd]);
  if (!x && !db.length) return null;
  return (
    <>
    {db.map((c) => (
      <div key={"db" + c.id} className="hop-tt canh chuyen-sap-toi">
        <BT e="🌦" /> <b>{c.ten}</b>: {t("dự báo thời tiết thay đổi")} –{" "}
        {c.doi.slice(0, 2).map((d) => `${t("ngày")} ${d.i_ngay + 1} (${d.ten_vung}): ${d.ly_do[0]}`).join("; ")}.{" "}
        <button className="nut nut-nho nut-chinh" onClick={() => onDen("tai_khoan", "lich")}>{t("Xem & lập lại")}</button>
      </div>
    ))}
    {x && (
    <div className="hop-tt chuyen-sap-toi">
      <BT e="✈" /> <b>{x.ten || x.tuyen}</b> {t("bắt đầu")} {ngayVN(x.ngay_bd)} –{" "}
      {x.con === 0 ? <b>{t("hôm nay")}</b> : <>{t("còn")} <b>{x.con} {t("ngày")}</b></>}.
      {x.con <= 7 && " " + t("Mở lịch để cập nhật dự báo thời tiết.")}{" "}
      <button className="nut nut-nho nut-chinh" onClick={() => onDen("tai_khoan", "lich")}>{t("Mở chuyến đi")}</button>
      <SanSang id={x.id} onDen={onDen} />
    </div>
    )}
    </>
  );
}

function MenuThem({ the, onDen, dong_y, datDongY }) {
  const ref = useRef(null);
  const { t } = useNgonNgu();
  const chon = (t) => {
    if (ref.current) ref.current.open = false;
    onDen(t);
  };
  const dang = ["so_sanh", "ai", "huong_dan"].includes(the);
  return (
    <details className="menu-them" ref={ref}>
      <summary className={dang ? "dang-mo" : ""}><BT e="☰" /> <span>{t("Thêm")}</span></summary>
      <div className="menu-xo" role="menu">
        <button role="menuitem" onClick={() => {
          if (ref.current) ref.current.open = false;
          if (the !== "tro_ly") onDen("tro_ly");
          setTimeout(() => chayHuongDan(document.querySelector("#lich-chinh .lich") ? "lich" : "trang_chu", { ep: true }), 450);
        }}><BT e="🧭" /> {t("Hướng dẫn nhanh")}</button>
        <button role="menuitem" onClick={() => {
          if (ref.current) ref.current.open = false;
          moGanToi();
        }}><BT e="📍" /> {t("Gần tôi")}</button>
        <button role="menuitem" onClick={() => {
          if (ref.current) ref.current.open = false;
          moCauGiaoTiep();
        }}><BT e="🗣" /> {t("Câu tiếng Việt thông dụng")}</button>
        <button role="menuitem" onClick={() => {
          if (ref.current) ref.current.open = false;
          moSoSanhVung();
        }}><BT e="⚖" /> {t("So sánh vùng")}</button>
        <button role="menuitem" onClick={() => {
          if (ref.current) ref.current.open = false;
          moTimVe();
        }}><BT e="🎫" /> {t("Tìm vé xe, tàu, máy bay")}</button>
        <button role="menuitem" onClick={() => chon("huong_dan")}><BT e="❓" /> {t("Hướng dẫn")}</button>
        <button role="menuitem" onClick={() => chon("so_sanh")}><BT e="⚖" /> {t("So sánh hai lịch (góp ý giúp cải thiện)")}</button>
        <button role="menuitem" onClick={() => chon("ai")}><BT e="🔬" /> {t("AI hoạt động thế nào")}</button>
        <hr />
        <hr />
        <div className="menu-cai-dat">
          <span className="nho">{t("Cài đặt")}</span>
          <div className="menu-cai-dat-hang"><NutNgonNgu /> <NutCheDo /></div>
          <CaiTroNang />
          <label className="dong-y" title={t("Chỉ ghi thao tác với một mã ngẫu nhiên – không thu tên, email, số điện thoại hay vị trí")}>
            <input type="checkbox" checked={dong_y} onChange={(e) => datDongY(e.target.checked)} />
            <span>{t("Cho phép ghi ẩn danh để cải thiện gợi ý")}</span>
          </label>
        </div>
      </div>
    </details>
  );
}

export default function App() {
  return (
    <NgonNguProvider>
      <UngDung />
    </NgonNguProvider>
  );
}

function UngDung() {
  const { t } = useNgonNgu();
  const dau = docDuong(window.location.pathname);
  const [ch, datCh] = useState(null);
  const [loi, datLoi] = useState(null);
  const [the, datThe] = useState(dau.the);
  const [muc_tk, datMucTk] = useState(dau.muc || "lich");
  const token_dat_lai = useRef(dau.token || null);
  const ma_chia_se = useRef(dau.ma || null);
  const den = (t, muc, thay = false) => {
    if (t === "mot_cau") {                        // the lich cua tro ly -> trang chinh, cuon toi lich day du
      t = "tro_ly";
      setTimeout(() => document.getElementById("lich-chinh")?.scrollIntoView({ behavior: "smooth" }), 120);
      thay = true;
    }
    const m = t === "tai_khoan" ? (muc || muc_tk) : null;
    const p = t === "tai_khoan" ? `/tai-khoan/${m}` : DUONG[t] || "/";
    if (window.location.pathname !== p) window.history[thay ? "replaceState" : "pushState"](null, "", p);
    datThe(t);
    if (m) datMucTk(m);
    if (!thay) window.scrollTo({ top: 0, behavior: "smooth" });
  };
  useEffect(() => {                                // ket qua dang nhap Google (Authlib chuyen ve /?dang_nhap=...)
    const q = new URLSearchParams(window.location.search).get("dang_nhap");
    if (!q) return;
    bao({ loi: "Đăng nhập bằng Google chưa thành công – hãy thử lại.", chua_xac_minh: "Email Google chưa được xác minh.",
      bi_khoa: "Tài khoản đã bị khóa – liên hệ quản trị viên." }[q] || "Đăng nhập bằng Google chưa thành công.", "loi");
    window.history.replaceState(null, "", window.location.pathname);
  }, []);                                          // eslint-disable-line react-hooks/exhaustive-deps
  useEffect(() => {                                // HUONG DAN NHANH lan dau (driver.js, chi 1 lan)
    if (the !== "tro_ly" || !ch) return undefined;
    const h = setTimeout(() => chayHuongDan("trang_chu"), 900);
    return () => clearTimeout(h);
  }, [the, ch]);
  useEffect(() => {
    const quay_lai = () => {
      const d = docDuong(window.location.pathname);
      if (d.token) token_dat_lai.current = d.token;
      if (d.ma) ma_chia_se.current = d.ma;
      datThe(d.the);
      if (d.muc) datMucTk(d.muc);
    };
    window.addEventListener("popstate", quay_lai);
    return () => window.removeEventListener("popstate", quay_lai);
  }, []);
  useEffect(() => {
    const ten = { tro_ly: "", kham_pha: "Khám phá", so_sanh: "So sánh hai lịch", ai: "AI",
      tai_khoan: "Tài khoản", quan_tri: "Quản trị", huong_dan: "Hướng dẫn", quyen_rieng_tu: "Quyền riêng tư",
      dieu_khoan: "Điều khoản", chia_se: "Lịch được chia sẻ", cung_sua: "Cùng sửa lịch", dat_lai: "Đặt lại mật khẩu" }[the];
    document.title = (ten ? t(ten) + " · " : "") + t("Đi đâu đây – lập lịch du lịch Việt Nam");
  }, [the, t]);
  const [dong_y, datDongY] = useState(() => {
    try {
      return localStorage.getItem("dong_y") === "1";
    } catch {
      return false;
    }
  });
  // hoi dong y ghi an danh MOT LAN (thanh nho duoi dau trang) thay vi o danh dau luon nam tren thanh dau trang
  const [da_hoi, datDaHoiGoc] = useState(() => {
    try {
      return localStorage.getItem("da_hoi_dong_y") === "1" || localStorage.getItem("dong_y") === "1";
    } catch {
      return true;
    }
  });
  const traLoiDongY = (co) => {
    datDongY(co);
    datDaHoiGoc(true);
    try {
      localStorage.setItem("da_hoi_dong_y", "1");
    } catch {
      /* che do rieng tu */
    }
  };
  const [bao, nut_bao] = useThongBao();
  const [ngoai_tuyen, datNgoaiTuyen] = useState(() => !navigator.onLine);
  useEffect(() => {
    const tat = () => datNgoaiTuyen(true);
    const bat = () => datNgoaiTuyen(false);
    window.addEventListener("offline", tat);
    window.addEventListener("ngoai-tuyen", tat);
    window.addEventListener("online", bat);
    return () => {
      window.removeEventListener("offline", tat);
      window.removeEventListener("ngoai-tuyen", tat);
      window.removeEventListener("online", bat);
    };
  }, []);

  // cho den khi backend nap xong mo hinh
  useEffect(() => {
    let huy = false;
    async function thu() {
      try {
        if (!navigator.onLine) {                       // ngoai tuyen: cau hinh da luu (service worker)
          const c = await api.khoiTao();
          if (!huy) datCh(c);
          return;
        }
        const tt = await api.trangThai();
        if (tt.loi) throw new Error(tt.loi);
        if (!tt.san_sang) return setTimeout(thu, 1500);
        const c = await api.khoiTao();
        if (!huy) datCh(c);
      } catch (e) {
        if (!huy) {
          datLoi(t("Hãy chạy backend (web/backend: uvicorn main:app --port 8000) rồi tải lại trang.") + " " + e.message);
          if (!navigator.onLine) {
            const c = await api.khoiTao().catch(() => null);
            if (c && !huy) return datCh(c);
          }
          setTimeout(thu, 3000);
        }
      }
    }
    thu();
    return () => {
      huy = true;
    };
  }, []);

  useEffect(() => {
    if (!ch) return;
    datLoi(null);
    api.dongY(dong_y).catch(() => {});
    try {
      localStorage.setItem("dong_y", dong_y ? "1" : "0");
    } catch {
      /* che do rieng tu */
    }
  }, [dong_y, ch]);

  // [trang, bieu tuong, nhan day du, nhan NGAN cho thanh day tren dien thoai - la mot PHAN cua nhan day du (dieu khien
  // bang giong noi doc dung ten hien tren man hinh)]
  const TAB = [["tro_ly", "✨", "Lên kế hoạch", "Kế hoạch"], ["kham_pha", "🔎", "Khám phá", "Khám phá"],
    ["tai_khoan", "🗂", "Chuyến đi của tôi", "Chuyến đi"]];
  const trang_tinh = ["huong_dan", "quyen_rieng_tu", "dieu_khoan"].includes(the);   // khong can may chu nap xong

  return (
    <TaiKhoanProvider bao={bao}>
    <ChiTietProvider bao={bao}>
    <HoiThoaiProvider>
    <div className="trang">
      <a className="bo-qua" href="#noi-dung">{t("Bỏ qua tới nội dung")}</a>
      <header className="dau-trang">
        <a className="thuong-hieu" href="/" onClick={(e) => (e.preventDefault(), den("tro_ly"))}>
          <LogoBien />
          <span className="sr">{t("Khám phá & lập lịch du lịch Việt Nam")}</span>
        </a>
        <nav className="the-chinh" aria-label={t("Trang chính")}>
          {TAB.map(([k, e, nhan, ngan]) => (
            <a key={k} href={k === "tai_khoan" ? "/tai-khoan/lich" : DUONG[k]} aria-current={the === k ? "page" : undefined}
               className={the === k ? "dang-mo" : ""}
               onClick={(ev) => (ev.preventDefault(), den(k, k === "tai_khoan" ? "lich" : undefined))}>
              <BT e={e} /> <span className="nhan-dai">{t(nhan)}</span><span className="nhan-ngan" aria-hidden="true">{t(ngan)}</span>
            </a>
          ))}
          <MenuThem the={the} onDen={den} dong_y={dong_y} datDongY={traLoiDongY} />
          <button className="nut-tim-nhanh" onClick={moTimNhanh} title={t("Tìm nhanh (/ hoặc Ctrl+K)")} aria-label={t("Tìm nhanh")}>
            <BT e="🔎" /><span className="nhan-ngan" aria-hidden="true">{t("Tìm")}</span>
          </button>
        </nav>
        <MenuTaiKhoan onDen={den} />
      </header>

      <main className="noi-dung" id="noi-dung">
        {ngoai_tuyen && (
          <div className="hop-tt canh" role="status">
            <BT e="📴" /> {t("Đang ngoại tuyến – đang hiện dữ liệu đã lưu trên máy. Lịch đã lưu xem được; lập lịch mới cần mạng.")}
          </div>
        )}
        {!da_hoi && (
          <div className="hop-tt hoi-dong-y" role="region" aria-label={t("Ghi ẩn danh")}>
            <span><BT e="📊" /> {t("Cho phép ghi ẩn danh thao tác (không thu tên, email, vị trí) để cải thiện gợi ý?")}</span>
            <span className="dd-nut">
              <button className="nut nut-nho nut-chinh" onClick={() => traLoiDongY(true)}>{t("Đồng ý")}</button>
              <button className="nut nut-nho nut-trong" onClick={() => traLoiDongY(false)}>{t("Không")}</button>
            </span>
          </div>
        )}
        <ThongBaoChung />
        {the === "dat_lai" && token_dat_lai.current ? (
          <TrangDatLaiMatKhau token={token_dat_lai.current}
                              onXong={(u) => (bao(`Đã đặt mật khẩu mới – xin chào ${u.ten}!`), den("kham_pha"))} />
        ) : the === "chia_se" && ma_chia_se.current ? (
          <TrangChiaSe ma={ma_chia_se.current} bao={bao} onDen={den} />
        ) : the === "cung_sua" && ma_chia_se.current ? (
          <TrangCungSua ma={ma_chia_se.current} bao={bao} onDen={den} />
        ) : trang_tinh ? (
          <>
            {the === "huong_dan" && <HuongDan onDen={den} />}
            {the === "quyen_rieng_tu" && <QuyenRiengTu onDen={den} />}
            {the === "dieu_khoan" && <DieuKhoan onDen={den} />}
          </>
        ) : !ch ? (
          <KhoiDong loi={loi} />
        ) : (
          <>
            {/* GIAO DIEN GON (23/11/2026): bo dai bao "e5 dang khoi dong" - thong tin ky thuat; app tu dung mo hinh rut gon */}
            {the === "tro_ly" && <ChuyenSapToi onDen={den} />}
            <div hidden={the !== "tro_ly"}>
              <TrangChu ch={ch} bao={bao} onDen={den} />
            </div>
            <div hidden={the !== "kham_pha"}>
              <KhamPha ch={ch} bao={bao} />
            </div>
            <div hidden={the !== "so_sanh"}>
              <SoSanh ch={ch} bao={bao} dong_y={dong_y} />
            </div>
            {the === "ai" && <AiTongQuan bao={bao} />}
            {the === "tai_khoan" && <TrangTaiKhoan muc={muc_tk} datMuc={(m) => den("tai_khoan", m, true)} bao={bao} onDen={den} />}
            {the === "quan_tri" && <QuanTri bao={bao} />}
          </>
        )}
      </main>
      <footer className="chan-trang nho">
        <nav className="lien-ket-chan" aria-label={t("Thông tin")}>
          {[["huong_dan", "Hướng dẫn"], ["quyen_rieng_tu", "Quyền riêng tư"], ["dieu_khoan", "Điều khoản"]].map(([k, nhan]) => (
            <a key={k} href={DUONG[k]} onClick={(e) => (e.preventDefault(), den(k))}>{bt(t(nhan))}</a>
          ))}
        </nav>
        <p>{t("Gợi ý học từ hơn 13.000 hành trình thật của tour du lịch và ảnh du khách.")}</p>
        <p>{t("Dữ liệu: ảnh Wikimedia Commons, bản đồ OpenStreetMap, chỗ ở Overture Maps, thời tiết WeatherAPI.com.")}</p>
      </footer>
      {nut_bao}
      {ch && <GanToiHost bao={bao} />}
      <CauGiaoTiepHost />
      {ch && <TimNhanhHost onDen={den} />}
      {ch && <SoSanhVungHost ch={ch} onDen={den} />}
      {ch && <TimVeHost ch={ch} />}
      <TroLyAI onDen={den} an={the === "tro_ly" && !!ch} />
    </div>
    </HoiThoaiProvider>
    </ChiTietProvider>
    </TaiKhoanProvider>
  );
}
