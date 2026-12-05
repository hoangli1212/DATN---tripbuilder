// Ngu canh TAI KHOAN dung chung: nguoi dung dang dang nhap, hop dang nhap / dang ky (mo tu bat ky dau, vd khi bam
// "Luu vao tai khoan" luc chua dang nhap) va hop bat buoc doi mat khau tam (sau khi quan tri vien dat lai).
import { createContext, useCallback, useContext, useEffect, useRef, useState } from "react";
import { tk } from "./api.js";
import { tt as _t } from "./giao_dien.jsx";
import { BT, boBieuTuong, bt } from "./bieu_tuong.jsx";

const NguCanh = createContext(null);

export function useTaiKhoan() {
  return useContext(NguCanh);
}

export function kiemMatKhau(mk) {
  if (mk.length < 8) return "Mật khẩu cần ít nhất 8 ký tự";
  if (!/[A-Za-zÀ-ỹ]/.test(mk) || !/\d/.test(mk)) return "Mật khẩu cần có cả chữ và số";
  return null;
}

export function OMatKhau({ value, onChange, nhan = "Mật khẩu", tu_dong = "current-password", tu_focus }) {
  const [hien, datHien] = useState(false);
  return (
    <label className="o-nhap">
      <span>{nhan}</span>
      <div className="o-mk">
        <input type={hien ? "text" : "password"} value={value} onChange={(e) => onChange(e.target.value)} required
               autoComplete={tu_dong} maxLength={128} autoFocus={tu_focus} />
        <button type="button" className="nut-trong nut-nho" onClick={() => datHien(!hien)}
                aria-label={hien ? "Ẩn mật khẩu" : "Hiện mật khẩu"}>
          <BT e={hien ? "🙈" : "👁"} />
        </button>
      </div>
    </label>
  );
}

// HOP THOAI (01/12/2026, web/DESIGN.md "Hộp thoại"): tieu de DINH tren cung khi cuon (nut dong luon trong tam tay); dien
// thoai -> tam truot tu duoi len. lop: bien the ("tim" = o tim nhanh dat cao, khong nhay khi ket qua hien them).
export function HopThoai({ tieu_de, onDong, children, rong = 420, lop = "" }) {
  const ref = useRef(null);
  useEffect(() => {
    const phim = (e) => e.key === "Escape" && onDong && onDong();
    window.addEventListener("keydown", phim);
    return () => window.removeEventListener("keydown", phim);
  }, [onDong]);
  return (
    <div className={"man-che" + (lop ? ` man-che-${lop}` : "")}
         onMouseDown={(e) => e.target === e.currentTarget && onDong && onDong()}>
      <div className={"hop-thoai" + (lop ? ` hop-${lop}` : "")} role="dialog" aria-modal="true"
           aria-label={boBieuTuong(tieu_de)} style={{ maxWidth: rong }} ref={ref}>
        <div className="hop-thoai-dau">
          <h2>{boBieuTuong(tieu_de)}</h2>
          {onDong && (
            <button className="nut-dong" onClick={onDong} aria-label={_t("Đóng")}>
              <BT e="✕" />
            </button>
          )}
        </div>
        <div className="hop-thoai-than">{children}</div>
      </div>
    </div>
  );
}

function HopDangNhap({ ly_do, che_do_dau, onXong, onDong }) {
  const [che_do, datCheDo] = useState(che_do_dau || "dang_nhap");
  const [email, datEmail] = useState("");
  const [ten, datTen] = useState("");
  const [mk, datMk] = useState("");
  const [mk2, datMk2] = useState("");
  const [loi, datLoi] = useState("");
  const [ban, datBan] = useState(false);
  const [email_bat, datEmailBat] = useState(false);
  const [google_bat, datGoogleBat] = useState(false);
  const [da_gui, datDaGui] = useState("");
  useEffect(() => {
    tk.emailBat().then((r) => datEmailBat(r.bat)).catch(() => {});
    tk.googleBat().then((r) => datGoogleBat(r.bat)).catch(() => {});      // Authlib: chi hien khi may chu da cau hinh
  }, []);
  const dk = che_do === "dang_ky";
  const quen = che_do === "quen";

  async function gui(e) {
    e.preventDefault();
    datLoi("");
    if (quen) {
      datBan(true);
      try {
        datDaGui((await tk.quenMatKhau(email)).thong_bao);
      } catch (e2) {
        datLoi(e2.message);
      } finally {
        datBan(false);
      }
      return;
    }
    if (dk) {
      const l = kiemMatKhau(mk);
      if (l) return datLoi(l);
      if (mk !== mk2) return datLoi("Hai lần nhập mật khẩu không khớp");
    }
    datBan(true);
    try {
      const r = dk ? await tk.dangKy({ email, ten, mat_khau: mk }) : await tk.dangNhap({ email, mat_khau: mk });
      onXong(r.nguoi_dung, dk);
    } catch (e2) {
      datLoi(e2.message);
    } finally {
      datBan(false);
    }
  }

  return (
    <HopThoai tieu_de={quen ? "Quên mật khẩu" : dk ? "Tạo tài khoản" : "Đăng nhập"} onDong={onDong} lop="tk">
      {ly_do ? <div className="hop-tt nho">{ly_do}</div>
        : !quen && <p className="hop-gioi-thieu">{_t("Lưu lịch trình vào tài khoản để mở lại trên điện thoại khi đang đi.")}</p>}
      <div className="the-con the-con-rong" role="tablist">
        <button role="tab" aria-selected={!dk} className={!dk ? "dang-mo" : ""} onClick={() => (datCheDo("dang_nhap"), datLoi(""))}>
          {_t("Đăng nhập")}
        </button>
        <button role="tab" aria-selected={dk} className={dk ? "dang-mo" : ""} onClick={() => (datCheDo("dang_ky"), datLoi(""))}>
          {_t("Đăng ký")}
        </button>
      </div>
      {google_bat && !quen && (
        <div className="dn-google">
          <a className="nut nut-vien day-du" href="/api/tk/google">
            <span aria-hidden="true" className="dn-google-g">G</span> {dk ? _t("Đăng ký bằng Google") : _t("Đăng nhập bằng Google")}
          </a>
          <span className="nho dn-hoac">{_t("hoặc dùng email")}</span>
        </div>
      )}
      <form className="bieu-mau-doc" onSubmit={gui}>
        <label className="o-nhap">
          <span>Email</span>
          <input type="email" value={email} onChange={(e) => datEmail(e.target.value)} required autoComplete="email"
                 maxLength={254} autoFocus />
        </label>
        {dk && (
          <label className="o-nhap">
            <span>{_t("Tên hiển thị")}</span>
            <input value={ten} onChange={(e) => datTen(e.target.value)} maxLength={60} autoComplete="nickname"
                   placeholder="vd Minh Anh" />
          </label>
        )}
        {quen && (da_gui ? <div className="hop-tt nho" role="status">{da_gui}</div>
          : <p className="nho">{_t("Nhập email đã đăng ký – ứng dụng gửi liên kết đặt lại mật khẩu (hiệu lực 30 phút).")}</p>)}
        {!quen && <OMatKhau value={mk} onChange={datMk} tu_dong={dk ? "new-password" : "current-password"} />}
        {dk && <OMatKhau value={mk2} onChange={datMk2} nhan="Nhập lại mật khẩu" tu_dong="new-password" />}
        {dk && <p className="nho">{_t("Ít nhất 8 ký tự, có cả chữ và số.")}</p>}
        {loi && <p className="loi-chu" role="alert">{loi}</p>}
        <button className="nut nut-chinh day-du" disabled={ban || (quen && !!da_gui)}>
          {ban ? "Đang xử lý…" : quen ? "Gửi liên kết đặt lại" : dk ? "Tạo tài khoản" : "Đăng nhập"}
        </button>
        {che_do === "dang_nhap" && (email_bat ? (
          <button type="button" className="nut-chu" onClick={() => (datCheDo("quen"), datLoi(""), datDaGui(""))}>
            {_t("Quên mật khẩu?")}
          </button>
        ) : (
          <p className="nho">{_t("Quên mật khẩu? Liên hệ quản trị viên để được cấp mật khẩu tạm.")}</p>
        ))}
        {quen && (
          <button type="button" className="nut-chu" onClick={() => (datCheDo("dang_nhap"), datLoi(""))}>{_t("← Quay lại đăng nhập")}</button>
        )}
        {dk && (
          <p className="nho">
            Tài khoản lưu email, tên, lịch trình bạn lưu và hồ sơ sở thích để gợi ý trên mọi thiết bị. Bạn có thể xóa
            tài khoản cùng toàn bộ dữ liệu này bất cứ lúc nào. Dữ liệu thử nghiệm ẩn danh (ô “Cho phép ghi ẩn danh”)
            vẫn tách riêng, không gắn với email.
          </p>
        )}
      </form>
    </HopThoai>
  );
}

function HopDoiMatKhauTam({ onXong, onDangXuat }) {
  const [cu, datCu] = useState("");
  const [moi, datMoi] = useState("");
  const [moi2, datMoi2] = useState("");
  const [loi, datLoi] = useState("");
  async function gui(e) {
    e.preventDefault();
    const l = kiemMatKhau(moi);
    if (l) return datLoi(l);
    if (moi !== moi2) return datLoi("Hai lần nhập mật khẩu không khớp");
    try {
      const r = await tk.doiMatKhau(cu, moi);
      onXong(r.nguoi_dung);
    } catch (e2) {
      datLoi(e2.message);
    }
  }
  return (
    <HopThoai tieu_de="Đặt mật khẩu mới">
      <div className="hop-tt nho">{_t("Bạn đang dùng mật khẩu tạm do quản trị viên cấp – hãy đặt mật khẩu mới để tiếp tục.")}</div>
      <form className="bieu-mau-doc" onSubmit={gui}>
        <OMatKhau value={cu} onChange={datCu} nhan="Mật khẩu tạm" tu_focus />
        <OMatKhau value={moi} onChange={datMoi} nhan="Mật khẩu mới" tu_dong="new-password" />
        <OMatKhau value={moi2} onChange={datMoi2} nhan="Nhập lại mật khẩu mới" tu_dong="new-password" />
        {loi && <p className="loi-chu" role="alert">{loi}</p>}
        <button className="nut nut-chinh day-du">{_t("Lưu mật khẩu mới")}</button>
        <button type="button" className="nut nut-trong day-du" onClick={onDangXuat}>
          {_t("Đăng xuất")}
        </button>
      </form>
    </HopThoai>
  );
}

// trang /dat-lai-mat-khau/<token> (link trong email)
export function TrangDatLaiMatKhau({ token, onXong }) {
  const { datNd } = useTaiKhoan();
  const [mk, datMk] = useState("");
  const [mk2, datMk2] = useState("");
  const [loi, datLoi] = useState("");
  async function gui(e) {
    e.preventDefault();
    const l = kiemMatKhau(mk);
    if (l) return datLoi(l);
    if (mk !== mk2) return datLoi("Hai lần nhập mật khẩu không khớp");
    try {
      const r = await tk.datLaiMatKhau(token, mk);
      datNd(r.nguoi_dung);
      onXong(r.nguoi_dung);
    } catch (e2) {
      datLoi(e2.message);
    }
  }
  return (
    <div className="hop-trong buoc-hep">
      <h2>{_t("Đặt mật khẩu mới")}</h2>
      <form className="bieu-mau-doc" onSubmit={gui} style={{ width: "100%", maxWidth: 380, textAlign: "left" }}>
        <OMatKhau value={mk} onChange={datMk} nhan="Mật khẩu mới" tu_dong="new-password" tu_focus />
        <OMatKhau value={mk2} onChange={datMk2} nhan="Nhập lại mật khẩu mới" tu_dong="new-password" />
        <p className="nho">{_t("Ít nhất 8 ký tự, có cả chữ và số. Mọi thiết bị đang đăng nhập sẽ bị đăng xuất.")}</p>
        {loi && <p className="loi-chu" role="alert">{loi}</p>}
        <button className="nut nut-chinh day-du">{_t("Lưu mật khẩu mới")}</button>
      </form>
    </div>
  );
}

export function TaiKhoanProvider({ children, bao }) {
  const [nd, datNd] = useState(undefined);            // undefined = dang hoi may chu; null = chua dang nhap
  const [hop, datHop] = useState(null);               // {ly_do, che_do, sau}
  useEffect(() => {
    tk.toi().then((r) => datNd(r.nguoi_dung)).catch(() => datNd(null));
  }, []);
  const moDangNhap = useCallback((ly_do = "", sau = null, che_do = "dang_nhap") => datHop({ ly_do, sau, che_do }), []);
  const dangXuat = useCallback(async (tat_ca = false) => {
    try {
      await tk.dangXuat(tat_ca);
      navigator.serviceWorker?.controller?.postMessage({ loai: "xoa_du_lieu" });   // xoa lich da luu ngoai tuyen
    } finally {
      datNd(null);
      bao && bao(tat_ca ? "Đã đăng xuất khỏi mọi thiết bị" : "Đã đăng xuất");
    }
  }, [bao]);
  // goi API can dang nhap: chua dang nhap -> mo hop, dang nhap xong tu chay tiep
  const canDangNhap = useCallback((ly_do, viec) => {
    if (nd && !nd.phai_doi_mk) return viec();
    moDangNhap(ly_do, viec);
    return undefined;
  }, [nd, moDangNhap]);
  return (
    <NguCanh.Provider value={{ nd, datNd, moDangNhap, dangXuat, canDangNhap }}>
      {children}
      {hop && (
        <HopDangNhap ly_do={hop.ly_do} che_do_dau={hop.che_do} onDong={() => datHop(null)}
                     onXong={(u, moi) => {
                       datNd(u);
                       const sau = hop.sau;
                       datHop(null);
                       bao && bao(moi ? `Chào mừng ${u.ten}! Tài khoản đã được tạo.` : `Xin chào ${u.ten}!`);
                       if (sau && !u.phai_doi_mk) setTimeout(sau, 0);
                     }} />
      )}
      {nd?.phai_doi_mk && <HopDoiMatKhauTam onXong={(u) => (datNd(u), bao && bao("Đã đổi mật khẩu"))}
                                            onDangXuat={() => dangXuat()} />}
    </NguCanh.Provider>
  );
}

export function MenuTaiKhoan({ onDen }) {
  const { nd, moDangNhap, dangXuat } = useTaiKhoan();
  const [mo, datMo] = useState(false);
  const ref = useRef(null);
  useEffect(() => {
    if (!mo) return undefined;
    const ngoai = (e) => ref.current && !ref.current.contains(e.target) && datMo(false);
    document.addEventListener("mousedown", ngoai);
    return () => document.removeEventListener("mousedown", ngoai);
  }, [mo]);
  if (nd === undefined) return <span className="menu-tk" />;
  if (!nd) {
    return (
      <div className="menu-tk">
        <button className="nut nut-nho nut-vien" onClick={() => moDangNhap()}>
          {_t("Đăng nhập")}
        </button>
        <button className="nut nut-nho nut-chinh" onClick={() => moDangNhap("", null, "dang_ky")}>
          {_t("Đăng ký")}
        </button>
      </div>
    );
  }
  const chu = (nd.ten || nd.email).trim().charAt(0).toUpperCase();
  return (
    <div className="menu-tk" ref={ref}>
      <button className="nut-avatar" onClick={() => datMo(!mo)} aria-haspopup="menu" aria-expanded={mo}
              title={nd.email}>
        <span className="avatar" aria-hidden="true">{chu}</span>
        <span className="ten-tk">{nd.ten}</span>
        {nd.vai_tro === "admin" && <span className="nhan-qt">{_t("Quản trị")}</span>}
      </button>
      {mo && (
        <div className="menu-xo" role="menu">
          <div className="menu-xo-dau">
            <b>{nd.ten}</b>
            <span className="nho">{nd.email}</span>
          </div>
          <button role="menuitem" onClick={() => (datMo(false), onDen("tai_khoan", "lich"))}>{bt(_t("🗂️ Lịch đã lưu"))}</button>
          <button role="menuitem" onClick={() => (datMo(false), onDen("tai_khoan", "ho_so"))}>{bt(_t("👤 Tài khoản của tôi"))}</button>
          {nd.vai_tro === "admin" && (
            <button role="menuitem" onClick={() => (datMo(false), onDen("quan_tri"))}>{bt(_t("🛠️ Trang quản trị"))}</button>
          )}
          <hr />
          <button role="menuitem" onClick={() => (datMo(false), dangXuat())}>{bt(_t("↩️ Đăng xuất"))}</button>
        </div>
      )}
    </div>
  );
}
