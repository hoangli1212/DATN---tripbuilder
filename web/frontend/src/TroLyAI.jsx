// TRO LY AI (20/11/2026): goi /api/chat (backend tro_ly_ai.py - mo hinh ngon ngu goi cac chuc nang san co cua app lam
// cong cu). Lich su chat luu trong sessionStorage (mat khi dong tab), gui kem toi da 8 tin cuoi cho may chu.
// 02/12/2026: DA DANG NHAP -> luu them o localStorage theo tai khoan (giu khi dong tab, 30 ngay; dang xuat la xoa tren may
// nay); nut "Dung" ngat luong tra loi (may chu khong goi them mo hinh); nut Huu ich / Chua dung (may chu chi dem).
// Ban 2: duoi moi cau tra loi hien THE GOI Y lay tu chinh ket qua cong cu (vung, dia diem, chi phi, thoi tiet, lich).
// Ban 3 (don gian hoa giao dien): MOT cuoc tro chuyen dung chung (HoiThoaiProvider) cho o nhap o TRANG CHINH (gop "lap lich
// bang mot cau" + chatbot) va khung chat noi o cac trang khac. Khi tro ly lap lich -> lich day du hien ngay duoi trang
// chinh (MotCau nghe su kien "tro-ly:mo-lich"); tro ly AI loi / chua co key -> lap lich bang bo hieu cau cua app (khong
// can AI ben ngoai).
import { createContext, useCallback, useContext, useEffect, useRef, useState } from "react";
import { api, chatDong, guiGhiAm } from "./api.js";

// may chu co bat nhan dang giong noi PhoWhisper (ASR_BAT) khong - hoi 1 lan
let _asr = null;
const asrMayChu = () => (_asr ||= api.giongNoiBat().then((r) => !!r.bat).catch(() => false));
import { tt as _t } from "./giao_dien.jsx";
import { Anh, Chips } from "./thanh_phan.jsx";
import { useChiTiet } from "./ChiTietDiaDiem.jsx";
import { giaVe, ngayVN, tien, trieu } from "./dinh_dang.js";
import { lichChu, phat } from "./su_kien.js";
import { BT, boBieuTuong, bt } from "./bieu_tuong.jsx";
import { useTaiKhoan } from "./tai_khoan.jsx";
import { thayNha, useNhaAI } from "./nha_ai.js";

const KHOA = "tro_ly_ai_lich_su";                        // sessionStorage: moi tab
const khoaNd = (id) => `${KHOA}:${id}`;                   // localStorage: theo tai khoan da dang nhap
const GIU_NGAY = 30;
const LICH_SU_GUI = 8;                                    // khop LICH_SU_TOI_DA cua may chu
export const TEN_CONG_CU = {
  tim_diem_den: "tìm điểm đến", thong_tin_dia_diem: "giá & giờ mở cửa", chi_tiet_dia_diem: "giá & giờ mở cửa",
  chi_phi_vung: "chi phí khách sạn / ăn uống", thoi_tiet: "thời tiết", lap_lich: "lập lịch",
  tra_gia_web: "giá trên web", lich_dang_xem: "lịch đang xem", sua_lich: "sửa lịch", hoan_tac: "hoàn tác",
  luu_lich: "lưu lịch", tim_web: "tìm trên web", lich_dien: "lịch diễn", thang_nen_di: "tháng nên đi", di_dau_gan: "đi đâu gần nhà",
  le_hoi: "lễ hội", qua_dac_san: "quà đặc sản", quanh_dia_diem: "quanh địa điểm",
};
export const CAU_HOI_MAU = [
  ["🏖️", "Tháng 12 nên đi biển ở đâu?"],
  ["🎟️", "Giá vé Đại Nội Huế bao nhiêu?"],
  ["🏨", "Khách sạn 3 sao ở Đà Lạt khoảng bao nhiêu tiền?"],
  ["🌤️", "Thời tiết Sa Pa bây giờ thế nào?"],
  ["🗓️", "Lập lịch Hội An 2 ngày 2 người 5 triệu"],
];
// cau HOI (gia, thoi tiet...) -> khong tu lap lich du phong khi tro ly AI loi
const LA_CAU_HOI = /\?|bao nhiêu|bao nhieu|mấy giờ|may gio|thời tiết|thoi tiet|giá vé|gia ve|là gì|có gì|nên đi đâu|nen di dau/i;

function docLichSu(id_nd = null) {
  try {
    if (id_nd) {
      const x = JSON.parse(localStorage.getItem(khoaNd(id_nd)) || "null");
      return x && Array.isArray(x.ds) && Date.now() - (x.t || 0) < GIU_NGAY * 864e5 ? x.ds : [];
    }
    return JSON.parse(sessionStorage.getItem(KHOA) || "[]");
  } catch {
    return [];
  }
}

// bo tin dang viet + ket qua lich day du (lon) khi luu - bam the se lap lai
const gonDeLuu = (ds) => ds.filter((m) => !m.id_tam).slice(-30)
  .map((m) => (m.the ? { ...m, the: m.the.map(({ ket_qua, ...t }) => t) } : m));

// ------------------------------------------------------------------ cuoc tro chuyen dung chung
const NguCanh = createContext(null);
export const useHoiThoai = () => useContext(NguCanh);

// GIAO DIEN GON (23/11/2026): loi ky thuat "thieu GROQ_API_KEY" (danh cho quan tri) -> cau de hieu cho nguoi dung; API
// van tra nguyen thong bao ky thuat
const thanThien = (s) => (/GROQ_API_KEY|TRO_LY_KEY|chưa được cấu hình/.test(s || "")
  ? _t("Trợ lý AI đang tạm nghỉ – bạn vẫn lập lịch được bằng một câu như “Huế 2 ngày 2 người 4 triệu”.") : s);

export function HoiThoaiProvider({ children }) {
  const [ds, datDs] = useState(() => docLichSu());
  const [cho, datCho] = useState(null);                  // thoi diem bat dau cho (ms) hoac null
  const [mo, datMo] = useState(false);                   // khung chat noi dang mo
  const ds_ref = useRef(ds);
  ds_ref.current = ds;
  const dang = useRef(false);
  const ctrl = useRef(null);                             // AbortController cua cau dang tra loi
  const nd = useTaiKhoan()?.nd;                          // undefined = dang hoi may chu, null = chua dang nhap
  const id_nd = nd?.id || null;
  const id_truoc = useRef(undefined);

  // dang nhap -> nap hoi thoai da luu cua tai khoan (neu tab nay chua hoi gi); dang xuat -> xoa ban luu tren may nay.
  // Dat TRUOC hieu ung luu ben duoi: doc localStorage truoc khi bi ghi de.
  useEffect(() => {
    if (nd === undefined) return;
    const truoc = id_truoc.current;
    id_truoc.current = id_nd;
    if (truoc && !id_nd) {
      try {
        localStorage.removeItem(khoaNd(truoc));
      } catch {
        /* khong xoa duoc thi thoi */
      }
      datDs([]);
    } else if (id_nd && id_nd !== truoc && !ds_ref.current.length) {
      datDs(docLichSu(id_nd));
    }
  }, [nd, id_nd]);

  useEffect(() => {
    try {
      const gon = gonDeLuu(ds);
      sessionStorage.setItem(KHOA, JSON.stringify(gon));
      if (id_nd) {
        if (gon.length) localStorage.setItem(khoaNd(id_nd), JSON.stringify({ t: Date.now(), ds: gon }));
        else localStorage.removeItem(khoaNd(id_nd));
      }
    } catch {
      /* khong luu duoc thi thoi */
    }
  }, [ds, id_nd]);

  const gui = useCallback(async (noi_dung, { du_phong = false } = {}) => {
    const c = String(noi_dung || "").trim();
    if (!c || dang.current) return;
    dang.current = true;
    const ac = new AbortController();
    ctrl.current = ac;
    const lich_su = ds_ref.current.filter((m) => !m.loi && !m.dung && m.content)
      .map(({ role, content }) => ({ role, content })).slice(-LICH_SU_GUI);
    datDs((x) => [...x, { role: "user", content: c }]);
    datCho(Date.now());
    const lap_du_phong = (ly_do) => {
      datDs((x) => [...x, { role: "assistant", loi: true, content: thanThien(ly_do) + "\n\n" +
        _t("Mình chuyển sang lập lịch bằng bộ hiểu câu của ứng dụng (không cần AI bên ngoài) – kết quả ở bên dưới.") }]);
      phat("tro-ly:mo-lich", { cau: c });
    };
    // TRA LOI DAN TUNG CHU (/api/chat_dong, 22/11/2026): tin tam (id_tam) hien chu dang viet + cong cu dang tra; xong ->
    // thay bang ket qua da loc. May chu cu / mang chan luong -> goi /api/chat nhu truoc.
    const id_tam = Date.now();
    const suaTam = (f) => datDs((x) => {
      const co = x.some((m) => m.id_tam === id_tam);
      const y = co ? x : [...x, { role: "assistant", id_tam, content: "", dang_tra: [] }];
      return y.map((m) => (m.id_tam === id_tam ? f(m) : m));
    });
    const da_dung = () => Object.assign(new Error("dung"), { name: "AbortError" });
    try {
      let r;
      try {
        r = await chatDong({ tin_nhan: c, lich_su }, (e) => {
          if (e.loai === "chu") suaTam((m) => ({ ...m, content: m.content + e.chu }));
          else if (e.loai === "lam_lai") suaTam((m) => ({ ...m, content: "" }));
          else if (e.loai === "cong_cu") suaTam((m) => ({ ...m, dang_tra: [...m.dang_tra, e.ten] }));
        }, ac.signal);
      } catch (e) {
        if (ac.signal.aborted) throw e;                      // nguoi dung bam Dung: khong goi lai /api/chat
        if (e.ma === 429 || e.ma === 422) throw e;          // gioi han / du lieu sai: bao luon, khong goi lai
        datDs((x) => x.filter((m) => m.id_tam !== id_tam));
        r = await api.chat({ tin_nhan: c, lich_su });
      }
      if (ac.signal.aborted) throw da_dung();
      datDs((x) => x.filter((m) => m.id_tam !== id_tam));
      const lich = [...(r.the || [])].reverse().find((t) => t.loai === "lich" && t.ket_qua);
      if (lich?.sua) phat("tro-ly:lich-cap-nhat", { lich: lich.ket_qua.lich, hieu: lich.ket_qua.hieu, cau: lich.cau });
      else if (lich) phat("tro-ly:mo-lich", { cau: lich.cau, ngay_bd: lich.ngay_bd, ket_qua: lich.ket_qua });
      if (r.loi && du_phong && !LA_CAU_HOI.test(c)) lap_du_phong(r.tra_loi);
      else datDs((x) => [...x, { role: "assistant", content: r.loi ? thanThien(r.tra_loi) : r.tra_loi, cong_cu: r.cong_cu || [],
        the: r.the || [], loi: !!r.loi, ...(r.tu_bo_nho ? { tu_bo_nho: r.tu_bo_nho } : {}) }]);
    } catch (e) {
      if (ac.signal.aborted) {                               // DUNG: giu phan da viet, danh dau (khong gui lai lam lich su)
        datDs((x) => {
          const tam = x.find((m) => m.id_tam === id_tam);
          return [...x.filter((m) => m.id_tam !== id_tam), { role: "assistant", content: (tam?.content || "").trim(), dung: true }];
        });
        return;
      }
      datDs((x) => x.filter((m) => m.id_tam !== id_tam));
      if (du_phong && !LA_CAU_HOI.test(c)) lap_du_phong(_t("Không gửi được câu hỏi: ") + e.message);
      else datDs((x) => [...x, { role: "assistant", content: _t("Không gửi được câu hỏi: ") + e.message, loi: true }]);
    } finally {
      dang.current = false;
      ctrl.current = null;
      datCho(null);
    }
  }, []);

  const dung = useCallback(() => ctrl.current?.abort(), []);

  // danh gia 1 cau tra loi (theo vi tri trong ds): chi gui huu ich / chua dung + ly do + ten cong cu da dung.
  // gui_mau (04/12/2026): nguoi dung TU CHON gui kem cau hoi ngay truoc + cau tra loi cho quan tri (bo thong tin ca nhan o may chu)
  const danhGia = useCallback((i, tot, ly_do = null, gui_mau = false) => {
    const m = ds_ref.current[i];
    if (!m || m.role !== "assistant" || m.danh_gia) return;
    datDs((x) => x.map((y, j) => (j === i ? { ...y, danh_gia: tot ? "tot" : "chua_tot" } : y)));
    const d = { tot, ly_do, cong_cu: [...new Set((m.cong_cu || []).map((x) => x.ten))], tu_bo_nho: !!m.tu_bo_nho };
    if (!tot && gui_mau) {
      const hoi = ds_ref.current.slice(0, i).reverse().find((y) => y.role === "user");
      Object.assign(d, { gui_mau: true, cau: (hoi?.content || "").slice(0, 500), tra_loi: (m.content || "").slice(0, 6000) });
    }
    api.chatDanhGia(d).catch(() => {});
  }, []);

  const xoa = useCallback(() => {
    datDs([]);
    phat("tro-ly:xoa", {});
  }, []);

  // trang khac nho tro ly hoi (nut "Hoi tro ly AI" o trang vung / chi tiet dia diem)
  useEffect(() => {
    const f = (e) => {
      datMo(true);
      if (e.detail?.cau) gui(e.detail.cau);
    };
    window.addEventListener("tro-ly:hoi", f);
    return () => window.removeEventListener("tro-ly:hoi", f);
  }, [gui]);

  return <NguCanh.Provider value={{ ds, cho, gui, xoa, mo, datMo, dung, danhGia }}>{children}</NguCanh.Provider>;
}

// ------------------------------------------------------------------ hien chu: **dam**, danh sach, bang, tieu de
// Tu viet (khong dung dangerouslySetInnerHTML) -> noi dung mo hinh khong the chen HTML / script.
function Dong({ s }) {
  const phan = String(s).split(/(\*\*[^*]+\*\*)/g);
  return phan.map((p, i) => (p.startsWith("**") && p.endsWith("**") && p.length > 4
    ? <strong key={i}>{p.slice(2, -2)}</strong> : <span key={i}>{p}</span>));
}

function VanBan({ chu }) {
  const dong = String(chu || "").replace(/<br\s*\/?>/gi, "\n").split("\n");
  const khoi = [];
  let i = 0;
  while (i < dong.length) {
    const d = dong[i].trimEnd();
    if (/^\s*\|.*\|\s*$/.test(d)) {                              // bang markdown
      const hang = [];
      while (i < dong.length && /^\s*\|.*\|\s*$/.test(dong[i])) hang.push(dong[i++]);
      const o = hang.filter((h) => !/^\s*\|[\s:|-]+\|\s*$/.test(h))
        .map((h) => h.trim().slice(1, -1).split("|").map((x) => x.trim()));
      khoi.push(
        <div className="tl-bang-cuon" key={khoi.length}>
          <table className="tl-bang">
            <thead><tr>{o[0]?.map((x, j) => <th key={j}><Dong s={x} /></th>)}</tr></thead>
            <tbody>{o.slice(1).map((r, k) => <tr key={k}>{r.map((x, j) => <td key={j}><Dong s={x} /></td>)}</tr>)}</tbody>
          </table>
        </div>,
      );
      continue;
    }
    if (/^\s*([-*•]|\d+[.)])\s+/.test(d)) {                       // danh sach
      const so = /^\s*\d+[.)]/.test(d);
      const muc = [];
      while (i < dong.length && /^\s*([-*•]|\d+[.)])\s+/.test(dong[i])) {
        muc.push(dong[i].replace(/^\s*([-*•]|\d+[.)])\s+/, ""));
        i++;
      }
      const The = so ? "ol" : "ul";
      khoi.push(<The key={khoi.length}>{muc.map((m, j) => <li key={j}><Dong s={m} /></li>)}</The>);
      continue;
    }
    if (/^#{1,4}\s+/.test(d)) khoi.push(<p className="tl-tieu-de" key={khoi.length}><Dong s={d.replace(/^#+\s+/, "")} /></p>);
    else if (/^\s*(---+|\*\*\*+)\s*$/.test(d)) khoi.push(<hr key={khoi.length} />);
    else if (d.trim()) khoi.push(<p key={khoi.length}><Dong s={d} /></p>);
    i++;
  }
  return <div className="tl-van-ban">{khoi}</div>;
}

// ------------------------------------------------------------------ the goi y
function TheVungNho({ t, onDen }) {
  return (
    <div className="tl-the tl-the-vung">
      <Anh anh={t.anh} bieu_tuong="🧭" ten={t.ten} cao={86} />
      <div className="tl-the-than">
        <b>{t.ten}</b>
        <Chips ds={t.chips} toi_da={2} />
        <button className="nut nut-nho nut-chinh" onClick={() => (onDen("kham_pha"), phat("tro-ly:chon-vung", { ma: t.ma }))}>
          {_t("Xem điểm ở đây")}
        </button>
      </div>
    </div>
  );
}

function TheDiem({ t }) {
  const ct = useChiTiet();
  const { gui, cho } = useHoiThoai();
  const gio = t.mo && t.dong ? `${t.mo}–${t.dong}` : null;
  return (
    <div className="tl-the-diem-goc">
    <button className="tl-the tl-the-diem" onClick={() => ct?.moChiTiet(t.ma)} title={_t("Xem chi tiết, đánh giá")}>
      <Anh anh={t.anh} bieu_tuong={t.bieu_tuong || "📍"} ten={t.ten} cao={64} />
      <div className="tl-the-than">
        <b>{t.ten}</b>
        <span className="nho">{t.ten_vung}{t.nhom ? `, ${t.nhom}` : ""}</span>
        <span className="nho">
          <BT e="🎟" /> {t.gia ? (t.gia_don_vi ? giaVe(t.gia, t) : tien(t.gia)) + (t.uoc_luong ? ` (${_t("ước lượng")})` : "")
            : _t("miễn phí / chưa có giá")}
          {gio && <span className="du-kien"><BT e="🕘" /> {gio}</span>}
        </span>
      </div>
    </button>
    <button className="nut nut-nho nut-mem tl-hoi-gia" disabled={!!cho}
            onClick={() => gui(`Giá vé ${t.ten}${t.ten_vung ? ` (${t.ten_vung})` : ""} mới nhất trên web là bao nhiêu?`)}>
      <BT e="💬" /> {_t("Hỏi giá trên web")}
    </button>
    </div>
  );
}

function TheChiPhi({ t }) {
  const hang = (ten, o) => (
    <tr>
      <th>{ten}</th>
      {Object.values(o).map((x, i) => <td key={i}>{x ? tien(x) : "—"}</td>)}
    </tr>
  );
  return (
    <div className="tl-the tl-the-bang">
      <b><BT e="💰" /> {_t("Chi phí tham khảo ở")} {t.ten}</b>
      <div className="tl-bang-cuon">
      <table className="tl-bang">
        <thead><tr><th /><th>{_t("Tiết kiệm")}</th><th>{_t("Trung bình")}</th><th>{_t("Cao")}</th></tr></thead>
        <tbody>
          {hang(_t("Phòng / đêm"), t.ks)}
          {hang(_t("Ăn / người / ngày"), t.an)}
        </tbody>
      </table>
      </div>
      <span className="nho">{_t("Phòng: tiết kiệm, 3 sao, 4–5 sao. Ước lượng, không phải giá phòng thời gian thực.")}</span>
      {t.cho_o?.length > 0 && (
        <div className="tl-cho-o">
          <span className="nho"><BT e="🏨" /> {_t("Một số chỗ ở gần")} {t.khu || t.ten}:</span>
          <ul>
            {t.cho_o.map((c, i) => (
              <li key={i}>
                <a href={c.ban_do} target="_blank" rel="noopener noreferrer">{c.ten}</a>
                <span className="nho">, {c.hang_nhom}, {c.loai}<span className="du-kien"><BT e="📍" /> ~{c.km} km</span></span>
              </li>
            ))}
          </ul>
          <span className="nho">{_t("Tên & vị trí: Overture Maps – chưa có giá, hạng sao; hạng đoán theo tên.")}</span>
        </div>
      )}
    </div>
  );
}

// ket qua tra gia tren web (tra_web.py, Tavily): chi la DUONG DAN tham khao, chua kiem chung - khong phai gia cua app
function TheWeb({ t }) {
  const ds = (t.ket_qua || []).filter((x) => /^https?:\/\//.test(x.url || ""));
  return (
    <div className="tl-the tl-the-web">
      <b><BT e="🌐" /> {_t("Trên web")}: {t.ten}</b>
      <span className="nho canh-chu">{_t("Thông tin trên web, chưa kiểm chứng – giá chính thức xem tại quầy vé / trang chính thức.")}</span>
      {ds.length ? (
        <ul className="tl-web-ds">
          {ds.map((x, i) => (
            <li key={i}>
              <a href={x.url} target="_blank" rel="noopener noreferrer nofollow">{x.tieu_de || x.trang}</a>
              <span className="nho">
                {" "}({x.trang}{x.chinh_thuc ? `, ${_t("trang chính thức")}` : ""}{x.ngay_dang ? `, ${_t("đăng")} ${ngayVN(x.ngay_dang)}` : ""})
                {x.gia?.length > 0 && <span className="du-kien"><BT e="💵" /> {x.gia.map((g) => tien(g)).join(", ")}</span>}
                {x.gio?.length > 0 && <span className="du-kien"><BT e="🎭" /> {x.gio.join(", ")}</span>}
              </span>
            </li>
          ))}
        </ul>
      ) : <span className="nho">{_t("Không tìm thấy trang nào.")}</span>}
      <span className="nho">{_t("Tra qua")} {/SearXNG/.test(t.nguon || "") ? "SearXNG" : "Tavily"}, {ngayVN(t.ngay_tra)}</span>
    </div>
  );
}

function TheThoiTiet({ t }) {
  return (
    <div className="tl-the tl-the-tt">
      <span className="tl-nhiet">{t.nhiet != null ? `${Math.round(t.nhiet)}°` : "—"}</span>
      <div className="tl-the-than">
        <b>{t.ten}</b>
        <span className="nho">
          {bt(t.mo_ta)}{t.cam_giac != null ? `, ${_t("cảm giác")} ${Math.round(t.cam_giac)}°` : ""}
          {t.gio != null ? `, ${_t("gió")} ${Math.round(t.gio)} km/h` : ""}
        </span>
        <span className="nho">WeatherAPI.com{t.luc ? `, ${_t("đo lúc")} ${String(t.luc).replace("T", " ")}` : ""}</span>
      </div>
    </div>
  );
}

function TheLich({ t, onDen }) {
  const ten = Array.isArray(t.diem_den) ? t.diem_den.join(" – ") : t.diem_den;
  const xem = () => {
    if (t.sua && lichChu.ten === "kham_pha") return onDen("kham_pha");
    if (t.sua && lichChu.ten === "tai_khoan") return onDen("tai_khoan");
    onDen("mot_cau");
    phat("tro-ly:mo-lich", { cau: t.cau, ngay_bd: t.ngay_bd, ket_qua: t.ket_qua });
    return undefined;
  };
  return (
    <div className="tl-the tl-the-lich">
      <span className="tl-bieu-tuong" aria-hidden="true"><BT e={t.sua ? "✏" : "🗓"} /></span>
      <div className="tl-the-than">
        <b>{t.sua ? `${_t("Lịch đã cập nhật")}: ` : ""}{ten || _t("Lịch trình")}, {t.so_ngay} {_t("ngày")}</b>
        <span className="nho">{_t("Bắt đầu")} {ngayVN(t.ngay_bd)}, {_t("ước tính")} {trieu(t.tong)}</span>
        <button className="nut nut-nho nut-chinh" onClick={xem}>
          {_t("Xem lịch đầy đủ ↓")}
        </button>
      </div>
    </div>
  );
}

function TheGoiY({ ds, onDen }) {
  const vung = ds.filter((t) => t.loai === "vung");
  const khac = ds.filter((t) => t.loai !== "vung");
  return (
    <div className="tl-goi-y-the">
      {vung.length > 0 && (
        <div className="tl-cuon-ngang">
          {vung.map((t) => <TheVungNho key={t.ma} t={t} onDen={onDen} />)}
        </div>
      )}
      {khac.map((t) => {
        const k = t.loai + t.ma;
        if (t.loai === "diem") return <TheDiem key={k} t={t} />;
        if (t.loai === "chi_phi") return <TheChiPhi key={k} t={t} />;
        if (t.loai === "thoi_tiet") return <TheThoiTiet key={k} t={t} />;
        if (t.loai === "web") return <TheWeb key={k} t={t} />;
        if (t.loai === "lich") return <TheLich key={k} t={t} onDen={onDen} />;
        return null;
      })}
    </div>
  );
}

// cau hoi tiep theo, suy tu the cua cau tra loi cuoi (khong goi them mo hinh)
function cauTiepTheo(m) {
  const ds = m?.the || [];
  const v = ds.find((t) => t.loai === "vung");
  const d = ds.find((t) => t.loai === "diem");
  const cp = ds.find((t) => t.loai === "chi_phi");
  const tt_ = ds.find((t) => t.loai === "thoi_tiet");
  const ten = v?.ten || cp?.ten || tt_?.ten || d?.ten_vung;
  const ra = [];
  if (ten && !cp) ra.push(`Khách sạn và ăn uống ở ${ten} khoảng bao nhiêu?`);
  if (ten && !tt_) ra.push(`Thời tiết ${ten} bây giờ thế nào?`);
  if (ten && !ds.some((t) => t.loai === "lich")) ra.push(`Lập lịch ${ten} 3 ngày 2 người 6 triệu`);
  return ra.slice(0, 3);
}

// ------------------------------------------------------------------ danh gia cau tra loi (02/12/2026)
const LY_DO = [["sai_thong_tin", "Sai thông tin"], ["khong_dung_y", "Không đúng ý"], ["thieu", "Thiếu thông tin"],
  ["khac", "Lý do khác"]];

function DanhGia({ m, i }) {
  const { danhGia } = useHoiThoai();
  const [hoi, datHoi] = useState(false);
  const [guiMau, datGuiMau] = useState(false);
  if (m.danh_gia) {
    return <div className="tl-danh-gia nho" role="status">{_t("Cảm ơn bạn, đã ghi nhận.")}</div>;
  }
  if (hoi) {
    return (
      <div className="tl-danh-gia" role="group" aria-label={_t("Chưa đúng ở đâu?")}>
        <span className="nho">{_t("Chưa đúng ở đâu?")}</span>
        {LY_DO.map(([k, nhan]) => (
          <button key={k} type="button" className="vien-tron" onClick={() => danhGia(i, false, k, guiMau)}>{_t(nhan)}</button>
        ))}
        <button type="button" className="tl-dg-nut" onClick={() => datHoi(false)} aria-label={_t("Bỏ qua")} title={_t("Bỏ qua")}>
          <BT e="✕" />
        </button>
        <label className="tl-dg-gui nho">
          <input type="checkbox" checked={guiMau} onChange={(e) => datGuiMau(e.target.checked)} />
          {_t("Gửi câu hỏi và câu trả lời này cho quản trị để sửa lỗi (không gửi tên, số điện thoại hay email)")}
        </label>
      </div>
    );
  }
  return (
    <div className="tl-danh-gia">
      <button type="button" className="tl-dg-nut" onClick={() => danhGia(i, true)} aria-label={_t("Câu trả lời hữu ích")}
              title={_t("Hữu ích")}><BT e="👍" /></button>
      <button type="button" className="tl-dg-nut" onClick={() => datHoi(true)} aria-label={_t("Câu trả lời chưa đúng")}
              title={_t("Chưa đúng")}><BT e="👎" /></button>
    </div>
  );
}

// ------------------------------------------------------------------ danh sach tin + o nhap (dung o ca 2 noi)
export function DanhSachTin({ onDen, du_phong = false }) {
  const { ds, cho, gui } = useHoiThoai();
  const [lau, datLau] = useState(false);
  const cuoi = useRef(null);
  useEffect(() => {
    cuoi.current?.scrollIntoView({ block: "nearest", behavior: "smooth" });
  }, [ds, cho]);
  useEffect(() => {
    if (!cho) return datLau(false);
    const t = setTimeout(() => datLau(true), 6000);
    return () => clearTimeout(t);
  }, [cho]);
  const tin_cuoi = [...ds].reverse().find((m) => m.role === "assistant" && !m.loi);
  const tiep = !cho && ds.at(-1)?.role === "assistant" ? cauTiepTheo(tin_cuoi) : [];
  return (
    <>
      {ds.map((m, i) => (
        <div key={i} className={"tro-ly-tin " + (m.role === "user" ? "cua-toi" : "cua-ai") + (m.loi ? " loi" : "")}>
          {m.role === "user" ? <div className="tro-ly-chu">{m.content}</div> : m.id_tam ? (
            <div className="tro-ly-chu tro-ly-dang-viet" aria-live="off">
              {m.content ? <VanBan chu={m.content} /> : null}
              {m.dang_tra?.length > 0 && !m.content && (
                <span className="nho"><BT e="🔎" /> {_t("Đang tra")}: {[...new Set(m.dang_tra.map((t) => _t(TEN_CONG_CU[t] || t)))].join(", ")}…</span>
              )}
              <span className="tro-ly-con-tro" aria-hidden="true" />
            </div>
          ) : (
            <>
              <div className="tro-ly-chu">
                {m.content ? <VanBan chu={m.content} /> : null}
                {m.dung && <p className="tl-da-dung">{_t("Đã dừng theo yêu cầu của bạn.")}</p>}
              </div>
              {m.the?.length > 0 && <TheGoiY ds={m.the} onDen={onDen} />}
              {m.cong_cu?.length > 0 && (
                <div className="tro-ly-cong-cu">
                  <BT e="🔎" /> {m.tu_bo_nho ? `${_t("Đã tra lúc")} ${m.tu_bo_nho}` : _t("Đã tra")}:{" "}
                  {[...new Set(m.cong_cu.map((x) => _t(TEN_CONG_CU[x.ten] || x.ten)))].join(", ")}
                </div>
              )}
              {m.role === "assistant" && !m.loi && !m.dung && m.content && <DanhGia m={m} i={i} />}
            </>
          )}
        </div>
      ))}
      {cho && !ds.some((m) => m.id_tam) && (
        <div className="tro-ly-tin cua-ai">
          <div className="tro-ly-chu tro-ly-dang" role="status">
            <span className="tro-ly-cham" aria-hidden="true"><i /><i /><i /></span>
            {lau ? _t("Đang tra cứu – lập lịch có thể mất 10–15 giây…") : _t("Đang tra cứu…")}
          </div>
        </div>
      )}
      {tiep.length > 0 && (
        <div className="tro-ly-tiep">
          {tiep.map((g) => <button key={g} className="vien-tron" onClick={() => gui(g, { du_phong })}>{g}</button>)}
        </div>
      )}
      <div ref={cuoi} />
    </>
  );
}

// NOI THAY VI GO (22/11/2026): nhan dang giong noi CUA TRINH DUYET (Web Speech API, tieng Viet). Chrome / Edge gui am
// thanh toi may chu nhan dang cua Google / Microsoft (ghi ro o nut + trang Quyen rieng tu); trinh duyet khong ho tro -> an nut.
const NhanDangGiong = typeof window !== "undefined" ? (window.SpeechRecognition || window.webkitSpeechRecognition) : null;

export function ONhap({ lon = false, du_phong = false, tu_focus = false, placeholder, onDaGui }) {
  const { cho, gui, dung } = useHoiThoai();
  const [cau, datCau] = useState("");
  const o = useRef(null);
  const [nghe, datNghe] = useState(false);
  const [loi_nghe, datLoiNghe] = useState("");
  const nd = useRef(null);
  useEffect(() => {
    if (tu_focus) setTimeout(() => o.current?.focus(), 50);
  }, [tu_focus]);
  useEffect(() => () => nd.current?.abort?.(), []);
  const co_dan = () => {
    const t = o.current;
    if (!t) return;
    t.style.height = "auto";
    t.style.height = Math.min(t.scrollHeight, 160) + "px";
  };
  // GHI AM -> MAY CHU (PhoWhisper): chay ca Firefox, am thanh KHONG gui Google / Microsoft; toi da 15 giay
  async function ghiAm() {
    const truoc = cau.trim();
    let luong;
    try {
      luong = await navigator.mediaDevices.getUserMedia({ audio: true });
    } catch {
      datLoiNghe(_t("Chưa được phép dùng micro – bật quyền micro cho trang này"));
      return;
    }
    const kieu = window.MediaRecorder?.isTypeSupported?.("audio/webm;codecs=opus") ? "audio/webm;codecs=opus" : "";
    const rec = new MediaRecorder(luong, kieu ? { mimeType: kieu } : undefined);
    const phan = [];
    rec.ondataavailable = (e) => e.data?.size && phan.push(e.data);
    rec.onstop = async () => {
      luong.getTracks().forEach((t) => t.stop());
      clearTimeout(rec._het);
      datNghe(false);
      datLoiNghe(_t("Đang nhận dạng trên máy chủ…"));
      try {
        const chu = await guiGhiAm(new Blob(phan, { type: rec.mimeType || "audio/webm" }));
        datLoiNghe(chu ? "" : _t("Không nghe thấy gì – bấm 🎤 và nói lại"));
        if (chu) datCau((truoc ? truoc + " " : "") + chu);
        setTimeout(co_dan, 0);
      } catch (e) {
        datLoiNghe(e.message || _t("Không nhận dạng được giọng nói"));
      }
      o.current?.focus();
    };
    nd.current = { stop: () => rec.state !== "inactive" && rec.stop(), abort: () => rec.state !== "inactive" && rec.stop() };
    datLoiNghe("");
    rec.start();
    rec._het = setTimeout(() => rec.state !== "inactive" && rec.stop(), 15000);
    datNghe(true);
  }

  async function batNghe() {
    if (nghe) {
      nd.current?.stop();
      return;
    }
    if (window.MediaRecorder && navigator.mediaDevices?.getUserMedia && await asrMayChu()) {
      ghiAm();
      return;
    }
    let r;
    try {
      r = new NhanDangGiong();
    } catch {
      datLoiNghe(_t("Trình duyệt không hỗ trợ nhập bằng giọng nói"));
      return;
    }
    const truoc = cau.trim();
    r.lang = "vi-VN";
    r.interimResults = true;
    r.continuous = false;
    r.maxAlternatives = 1;
    r.onresult = (e) => {
      let t = "";
      for (let i = 0; i < e.results.length; i++) t += e.results[i][0].transcript;
      datCau((truoc ? truoc + " " : "") + t.trim());
      setTimeout(co_dan, 0);
    };
    r.onerror = (e) => {
      datLoiNghe(e.error === "not-allowed" || e.error === "service-not-allowed"
        ? _t("Chưa được phép dùng micro – bật quyền micro cho trang này")
        : e.error === "no-speech" ? _t("Không nghe thấy gì – bấm 🎤 và nói lại")
          : e.error === "network" ? _t("Mất kết nối tới dịch vụ nhận dạng giọng nói") : _t("Không nhận dạng được giọng nói"));
    };
    r.onend = () => {
      datNghe(false);
      o.current?.focus();
    };
    nd.current = r;
    datLoiNghe("");
    try {
      r.start();
      datNghe(true);
    } catch {
      datNghe(false);
    }
  }
  const gui_ = () => {
    if (!cau.trim() || cho) return;
    if (nghe && nd.current) {                      // gui khi dang nghe: bo ket qua den muon (khong ghi lai vao o trong)
      nd.current.onresult = null;
      nd.current.abort?.();
    }
    gui(cau, { du_phong });
    onDaGui?.(cau);
    datCau("");
    if (o.current) o.current.style.height = "auto";
  };
  return (
    <form className={"tro-ly-nhap" + (lon ? " lon" : "")} onSubmit={(e) => (e.preventDefault(), gui_())}>
      <textarea ref={o} value={cau} rows={lon ? 2 : 1} maxLength={1000} disabled={!!cho}
                onChange={(e) => {
                  datCau(e.target.value);
                  e.target.style.height = "auto";
                  e.target.style.height = Math.min(e.target.scrollHeight, 160) + "px";
                }}
                onKeyDown={(e) => {
                  if (e.key === "Enter" && !e.shiftKey && !e.nativeEvent.isComposing) {
                    e.preventDefault();
                    gui_();
                  }
                }}
                placeholder={boBieuTuong(nghe ? _t("🎤 Đang nghe – hãy nói, vd “Huế 3 ngày 2 người 6 triệu”…")
                  : loi_nghe || placeholder || _t("Hỏi về điểm đến, giá vé, khách sạn…"))}
                aria-label={_t("Câu hỏi cho trợ lý AI")} />
      {NhanDangGiong && (
        <button type="button" className={"tro-ly-mic" + (nghe ? " dang-nghe" : "")} onClick={batNghe} disabled={!!cho}
                aria-pressed={nghe} aria-label={nghe ? _t("Dừng nghe") : _t("Nói thay vì gõ")}
                title={_t("Nói thay vì gõ – trình duyệt chuyển giọng nói thành chữ (Chrome / Edge gửi âm thanh tới dịch vụ nhận dạng của Google / Microsoft). Bạn xem lại rồi mới gửi.")}>
          <BT e={nghe ? "⏹" : "🎤"} />
        </button>
      )}
      {cho ? (
        // DUNG (02/12/2026): ngat luong tra loi - phan da viet giu lai, may chu khong goi them mo hinh
        <button type="button" className="tro-ly-dung" onClick={dung} aria-label={_t("Dừng trả lời")} title={_t("Dừng trả lời")}>
          <BT e="⏹" />
        </button>
      ) : (
        <button type="submit" className="tro-ly-gui" disabled={!cau.trim()} aria-label={_t("Gửi")}><BT e="➤" /></button>
      )}
    </form>
  );
}

// ------------------------------------------------------------------ khung chat NOI (cac trang khac trang chinh)
export default function TroLyAI({ onDen = () => {}, an = false }) {
  const nha_ai = useNhaAI();
  const { ds, cho, xoa, mo, datMo } = useHoiThoai();
  const [to, datTo] = useState(false);
  const di = (trang) => {
    onDen(trang);
    if (trang === "mot_cau" || window.matchMedia?.("(max-width: 640px)").matches) datMo(false);
  };
  if (an) return null;
  if (!mo)
    return (
      <button className="tro-ly-nut" onClick={() => datMo(true)} aria-label={_t("Mở trợ lý AI")}>
        <span className="tro-ly-nut-icon" aria-hidden="true"><BT e="💬" /></span>
        <span className="tro-ly-nut-chu">{_t("Hỏi trợ lý AI")}</span>
      </button>
    );
  return (
    <section className={"tro-ly-khung" + (to ? " to" : "")} aria-label={_t("Trợ lý AI")}>
      <header className="tro-ly-dau">
        <span className="tro-ly-avatar" aria-hidden="true"><BT e="🧭" /></span>
        <div className="tro-ly-tieu-de">
          <strong>{_t("Trợ lý du lịch AI")}</strong>
          <span>{cho ? _t("đang tra dữ liệu…") : _t("Tra giá, thời tiết, gợi ý điểm đến, lập lịch")}</span>
        </div>
        {ds.length > 0 && (
          <button className="tro-ly-phu" onClick={xoa} title={_t("Cuộc trò chuyện mới")}
                  aria-label={_t("Cuộc trò chuyện mới")} disabled={!!cho}><BT e="🗑" /></button>
        )}
        <button className="tro-ly-phu an-dt" onClick={() => datTo((x) => !x)} aria-label={to ? _t("Thu nhỏ") : _t("Phóng to")}
                title={to ? _t("Thu nhỏ") : _t("Phóng to")}><BT e={to ? "⤡" : "⤢"} /></button>
        <button className="tro-ly-phu" onClick={() => datMo(false)} aria-label={_t("Đóng")} title={_t("Đóng")}><BT e="✕" /></button>
      </header>
      <div className="tro-ly-noi-dung" aria-live="polite">
        {ds.length === 0 && <ManChao />}
        <DanhSachTin onDen={di} />
      </div>
      <ONhap tu_focus />
      <p className="tro-ly-luu-y">
        {thayNha(_t("Câu hỏi được gửi tới mô hình AI bên ngoài (Groq) – đừng nhập thông tin cá nhân. Giá chỉ để tham khảo, theo dữ liệu của ứng dụng."), nha_ai)}
      </p>
    </section>
  );
}

function ManChao() {
  const { gui } = useHoiThoai();
  return (
    <div className="tro-ly-chao">
      <div className="tro-ly-chao-dau">
        <b>{_t("Xin chào! Mình là trợ lý du lịch.")}</b>
        <p>{_t("Mình tra trực tiếp dữ liệu của ứng dụng: điểm đến hợp sở thích, giá vé, giờ mở cửa, chi phí khách sạn, thời tiết và lập lịch nhiều ngày.")}</p>
      </div>
      <span className="tro-ly-nhan">{_t("Thử hỏi")}</span>
      <div className="tro-ly-goi-y-luoi">
        {CAU_HOI_MAU.map(([i, g]) => (
          <button key={g} className="tro-ly-goi-y" onClick={() => gui(_t(g))}>
            <BT e={i} /> {_t(g)}
          </button>
        ))}
      </div>
    </div>
  );
}
