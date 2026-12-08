import { lazy, Suspense, useEffect, useRef, useState } from "react";
import { phat } from "./su_kien.js";
import { MAU_NHOM, nhomKhoan, phanTuChiPhi, ThanhPhanDoan } from "./bieu_do_nhe.jsx";
import { closestCenter, DndContext, KeyboardSensor, MouseSensor, pointerWithin, TouchSensor, useDroppable, useSensor,
  useSensors } from "@dnd-kit/core";
import { SortableContext, sortableKeyboardCoordinates, useSortable } from "@dnd-kit/sortable";
import { CSS } from "@dnd-kit/utilities";

const BieuDoCot = lazy(() => import("./BieuDo.jsx"));            // Recharts: chi tai khi mo muc chi phi
const LichTuan = lazy(() => import("./LichTuan.jsx"));          // FullCalendar: chi tai khi bat "Dạng lịch tuần"
const BanDoChuyen = lazy(() => import("./BanDoChuyen.jsx"));    // ban do ca chuyen: chi tai khi bat
import BanDo from "./BanDo.jsx";
import { api, dd as apiDiaDiem, tk } from "./api.js";
import { doc as docTo, useGiong } from "./CauGiaoTiep.jsx";
import { congNgay, giaVe, ngayVN, tien } from "./dinh_dang.js";
import { BiaChuyen, Chip, Sao, TheDiaDiem } from "./thanh_phan.jsx";
import { HopThoai, useTaiKhoan } from "./tai_khoan.jsx";
import { useChiTiet } from "./ChiTietDiaDiem.jsx";
import { tt as _t } from "./giao_dien.jsx";
import { NgoaiTe, QuyDoiTien } from "./QuyDoiTien.jsx";
import ThangNenDi from "./ThangNenDi.jsx";
import { moTimVe } from "./TimVe.jsx";
import { chayHuongDan } from "./huong_dan_nhanh.js";
import { BT, boBieuTuong, bt } from "./bieu_tuong.jsx";

const LOAI_BAO = [["gia", "Giá vé sai"], ["gio", "Giờ mở cửa sai"], ["vi_tri", "Vị trí trên bản đồ sai"],
  ["khong_ton_tai", "Không còn / không tồn tại"], ["khac", "Khác"]];

function HopBaoLoi({ x, vung, onDong, bao }) {
  const [loai, datLoai] = useState("gia");
  const [nd, datNd] = useState("");
  const [loi, datLoi] = useState("");
  async function gui(e) {
    e.preventDefault();
    try {
      await tk.baoLoi({ vung, ten: x.ten, ma: x.ma, loai, noi_dung: nd });
      bao && bao("Cảm ơn bạn! Quản trị viên sẽ kiểm tra và sửa dữ liệu.");
      onDong();
    } catch (e2) {
      datLoi(e2.message);
    }
  }
  return (
    <HopThoai tieu_de={`Báo sai: ${x.ten}`} onDong={onDong}>
      <form className="bieu-mau-doc" onSubmit={gui}>
        <fieldset className="chon-loai">
          <legend className="nho">{_t("Thông tin nào chưa đúng?")}</legend>
          {LOAI_BAO.map(([k, t]) => (
            <label key={k}>
              <input type="radio" name="loai_bao" checked={loai === k} onChange={() => datLoai(k)} /> {t}
            </label>
          ))}
        </fieldset>
        <label className="o-nhap">
          <span>Thông tin đúng bạn biết {["gia", "gio", "khac"].includes(loai) ? "(bắt buộc)" : "(không bắt buộc)"}</span>
          <textarea rows={3} maxLength={1000} value={nd} onChange={(e) => datNd(e.target.value)}
                    placeholder={loai === "gia" ? "vd Vé người lớn 150.000 đ (bảng giá tại cổng, 11/2026)" :
                      loai === "gio" ? "vd Mở 7:00–17:30, nghỉ thứ Hai" : "Mô tả ngắn, có nguồn càng tốt"} />
        </label>
        <p className="nho">Hiện tại: vé {x.gia_ve ? tien(x.gia_ve) : "miễn phí"}{x.gio_mo ? ` · ${x.gio_mo}` : ""}.</p>
        {loi && <p className="loi-chu" role="alert">{loi}</p>}
        <button className="nut nut-chinh day-du">{_t("Gửi báo lỗi")}</button>
      </form>
    </HopThoai>
  );
}

const XE = { taxi: "🚕", "xe máy": "🛵", "xe riêng": "🚗" };

function DongDiChuyen({ x }) {
  if (!x.km || !["dia_danh", "ket_thuc", "gui_do"].includes(x.loai_nut)) return null;
  if (XE[x.phuong_tien]) {
    return (
      <div className="chan chan-xe">
        <BT e={XE[x.phuong_tien]} /> ~{x.km.toFixed(1).replace(".", ",")} km {_t("bằng")} {x.phuong_tien}, {_t("khoảng")} {tien(x.tien_xe)}
        {x.don_xa && <span className="nho"> {_t("(điểm xa, nên hẹn tài xế trước)")}</span>}
      </div>
    );
  }
  return <div className="chan chan-xe"><BT e="🚶" /> {_t("Đi bộ")} {Math.round(x.km * 1000)} m</div>;
}

function KhoangTrong({ x }) {
  if (!x.tu_do_truoc) return null;
  const [bd, phut] = x.tu_do_truoc;
  const gio = Number(bd.slice(0, 2));
  const goi_y = gio >= 11 && gio < 14 ? "nghỉ trưa, tránh nắng" : gio < 18 ? "nghỉ ngơi, cà phê" : "dạo tự do, ăn vặt";
  return (
    <div className="chan">
      <BT e="⏸" /> Từ {bd}: tự do khoảng {Math.floor(phut / 60)} giờ {String(phut % 60).padStart(2, "0")} phút – {goi_y}
      {(x.goi_y_lap || []).map((g, i) => (
        <div key={i} className="nho">
          {bt(_t("💡 Có thể ghé"))} <b>{g.ten}</b> ({g.nhom.toLowerCase()}) ~{g.km} km, khoảng {g.phut} phút
        </div>
      ))}
    </div>
  );
}

function BuaAn({ x }) {
  return (
    <div className="muc-an">
      <div className="muc-an-dau">
        <span className="gio">{x.trong_khu ? "trưa" : `${x.gio}–${x.roi}`}</span>
        <span><BT e="🍜" /> <b>{x.ten}</b></span>
        <span className="nho">dự tính {tien(x.du_tinh)}</span>
      </div>
      {/* GIAO DIEN GON (23/11/2026): chi hien quan goi y chinh; quan thay the gom vao 1 dong thu gon */}
      {(x.quan || []).slice(0, 1).map((q, j) => (
        <div key={j} className="quan">
          <BT e="👉" /> {_t("Gợi ý")}: <b>{q.ten}</b> ({q.mon}), {q.dia_chi}, {_t("cách")} ~{String(q.km).replace(".", ",")} km, {q.gia}
          <div className="nho"><BT e="🕘" /> {q.gio_mo}. {q.ghi_nhan}</div>
        </div>
      ))}
      {(x.quan || []).length > 1 && (
        <details className="quan-khac nho">
          <summary>{_t("Quán khác")}</summary>
          {x.quan.slice(1, 3).map((q, j) => (
            <div key={j} className="quan">
              <b>{q.ten}</b> – {q.mon} · {q.dia_chi} (~{q.km} km) · {q.gia}
              <div className="nho"><BT e="🕘" /> {q.gio_mo}. {q.ghi_nhan}</div>
            </div>
          ))}
        </details>
      )}
    </div>
  );
}

// GOI Y KEO THA: chi hien den khi nguoi dung bam "Đã hiểu" (nho tren trinh duyet) - truoc: dong chu dai o moi ngay
function GoiYKeo() {
  const KHOA = "tb_da_hieu_keo";
  const [an, datAn] = useState(() => {
    try {
      return localStorage.getItem(KHOA) === "1";
    } catch {
      return false;
    }
  });
  if (an) return null;
  return (
    <p className="nho goi-y-keo">
      {bt(_t("↕️ Giữ ⠿ rồi kéo để đổi thứ tự hoặc thả lên tab ngày khác; giờ, đường đi, chi phí tự tính lại."))}{" "}
      <button className="nut-chu" onClick={() => {
        try {
          localStorage.setItem(KHOA, "1");
        } catch {
          /* che do rieng tu */
        }
        datAn(true);
      }}>{_t("Đã hiểu")}</button>
    </p>
  );
}

// anh dai dien nho cua diem trong lich -> bam mo trang chi tiet (bo suu tap anh + gioi thieu)
function AnhNho({ x, onMo }) {
  const [loi, datLoi] = useState(false);
  return (
    <button type="button" className={`dd-anh${!x.anh || loi ? " trong" : ""}`} onClick={onMo}
            title={x.anh?.minh_hoa ? `${_t("Ảnh minh họa")}: ${_t("chụp")} ${x.anh.chup}, ${_t("không phải ảnh nơi này")}`
              : _t("Xem ảnh, giới thiệu và đánh giá")} aria-label={`${_t("Xem chi tiết")} ${x.ten}`}>
      {x.anh && !loi ? <img src={x.anh.url} alt="" loading="lazy" onError={() => datLoi(true)} /> : <BT e={x.bieu_tuong} />}
      <span className="dd-anh-nhan">{x.anh?.minh_hoa && !loi ? _t("Ảnh minh họa") : x.so_anh > 1 ? <><BT e="📷" /> {x.so_anh}</> : _t("Chi tiết")}</span>
    </button>
  );
}

// KEO THA (22/11/2026; dnd-kit – github.com/clauderic/dnd-kit, MIT): giu tay ⠿ roi keo len diem khac (chiem cho diem do)
// hoac len tab "Ngay ..." (chuyen sang cuoi ngay do). Chuot, CHAM GIU tren dien thoai, ban phim (Space + mui ten). O
// "↕️ Chuyen" van giu cho cach chon chinh xac. keo = {vt, so, ngay_khac, coThe, lenh}
// 💬 hoi tro ly gia ve 1 diem -> tro ly goi tra_gia_web (gia moi nhat tren web, khong dung gia tham khao)
export const hoiGia = (ten, ten_vung) => phat("tro-ly:hoi", {
  cau: `Giá vé ${ten}${ten_vung ? ` (${ten_vung})` : ""} mới nhất trên web là bao nhiêu?` });
// 🎭 diem bieu dien: hoi tro ly LICH DIEN ngay do + khung gio da xep (cong cu lich_dien tra web)
export const hoiLichDien = (ten, ten_vung, ngay, gio, roi) => phat("tro-ly:hoi", {
  cau: `${ten}${ten_vung ? ` (${ten_vung})` : ""} có suất diễn ${ngay ? `ngày ${ngayVN(ngay)}` : "trong tháng này"} không, `
    + `diễn lúc mấy giờ?${gio ? ` Lịch của tôi đang xếp ${gio}${roi ? `–${roi}` : ""}.` : ""}` });

function DiaDanh({ x, ban, i_ngay, onHanhDong, dang_di, chon_xong, onXong, vung, ten_vung, ngay, bao, keo }) {
  const [mo, datMo] = useState(false);
  const menu = useRef(null);
  const lam = (f) => {
    if (menu.current) menu.current.open = false;
    f();
  };
  const [bao_loi, datBaoLoi] = useState(false);
  const tai_khoan = useTaiKhoan();
  const ct = useChiTiet();
  const k_ = keo && !ban && !dang_di ? keo : null;
  const { attributes, listeners, setNodeRef, setActivatorNodeRef, transform, isDragging, isOver } =
    useSortable({ id: `dd:${x.ma}`, disabled: !k_, data: { i_ngay } });
  return (
    <article ref={setNodeRef}
             className={`dia-danh ${x.da_xong || chon_xong ? "da-xong" : ""}${isOver && !isDragging ? " keo-tren" : ""}${isDragging ? " dang-keo" : ""}`}
             style={transform ? { transform: CSS.Translate.toString(transform), zIndex: isDragging ? 5 : undefined } : undefined}>
      <div className="dd-gio">
        {k_ && (
          <button type="button" className="tay-keo" ref={setActivatorNodeRef} {...attributes} {...listeners}
                  aria-label={`${_t("Kéo để đổi thứ tự hoặc chuyển ngày")}: ${x.ten}`}
                  title={_t("Giữ và kéo để đổi thứ tự / thả lên tab ngày khác")}><BT e="⠿" /></button>
        )}
        <span className="gio lon">{x.gio}</span>
        <span className="nho">đến {x.roi}</span>
      </div>
      <div className="dd-than">
        {x.da_xong && <span className="chip chip-hop">{bt(_t("✅ Đã đi"))}</span>}
        {dang_di && !x.da_xong && (
          <label className="o-xong">
            <input type="checkbox" checked={!!chon_xong} onChange={() => onXong(x.ma)} /> {_t("Đã đi điểm này")}
          </label>
        )}
        <div className="dd-dau">
          <span className="so-thu-tu">{x.so}</span>
          <div className="dd-dau-chu">
            <h4>{x.ten}
            </h4>
            <p className="nho">
              {x.nhom}<span className="du-kien"><BT e="⏱" /> <span className="sr">{_t("tham quan")} </span>~{Math.round(x.tham_quan)} {_t("phút")}</span>
            </p>
            {x.tom_tat && <p className="dd-tom-tat">{x.tom_tat}</p>}
          </div>
          <AnhNho x={x} onMo={() => ct?.moChiTiet(x.ma)} />
        </div>
        <div className="chips">
          <Chip chu={`🎟️ ${x.gia_ve ? giaVe(x.gia_ve, x) : "Miễn phí"}`} loai="tt" />
          {x.ghi_chu_gia && <Chip chu={`📅 ${x.ghi_chu_gia}`} loai="tt" />}
          {x.gio_mo && <Chip chu={`🕘 ${x.gio_mo}`} loai="tt" />}
          {x.bieu_dien && <Chip chu={_t("🎭 Theo suất diễn – giờ trong lịch là giờ mở cửa ước lượng")} loai="xu" />}
          {(x.khop || []).map((k) => (
            <Chip key={k} chu={`✓ ${k}`} loai="hop" />
          ))}
        </div>
        {x.gom?.length > 0 && <p className="nho"><BT e="🧭" /> Gồm: {x.gom.join(", ")}</p>}
        {/* (04/12/2026) gio den trung khung doan tour hay den -> goi y khung vang hon (gio_tour.py) */}
        {x.gio_tour?.luc_den === "dong" && (
          <p className="nho gio-tour">
            <BT e="👥" /> {_t("Giờ đoàn tour hay đến")} ({_t("theo")} {x.gio_tour.n} {_t("lịch trình tour")}
            {x.gio_tour.muc === "it" ? `, ${_t("ít dữ liệu")}` : ""})
            {x.gio_tour.goi_y_khung?.length ? `. ${_t("Vắng hơn")}: ${x.gio_tour.goi_y_khung.join(", ")}` : ""}.
          </p>
        )}
        {/* (04/12/2026) xe lan: chi hien khi OSM co the wheelchair (phan suy tu bac thang da o dong leo bac) */}
        {x.xe_lan?.nguon === "osm" && (
          <p className="nho xe-lan">
            <BT e="♿" /> {_t("Xe lăn")}: {_t({ yes: "đi được", limited: "đi được một phần", no: "khó đi" }[x.xe_lan.muc] || "")}{" "}
            (<a href={x.xe_lan.osm} target="_blank" rel="noopener noreferrer">OpenStreetMap</a>).
          </p>
        )}
        {/* (03/12/2026) diem phai leo bac / doc (data_vn/toan_quoc/doc_bac.csv, co nguon) */}
        {x.doc_bac && (
          <p className="nho doc-bac">
            <BT e="⛰" /> {x.doc_bac.muc === "nhieu" ? _t("Phải leo nhiều") : _t("Có leo bậc")}: {x.doc_bac.ghi_chu}
            {x.doc_bac.ho_tro ? `; ${_t("có")} ${x.doc_bac.ho_tro}` : ""}.{" "}
            <a href={x.doc_bac.nguon} target="_blank" rel="noopener noreferrer">{_t("nguồn")}</a>
          </p>
        )}
        {/* CA PHE NOI TIENG GAN DIEM (02/12/2026): chi goi y, khong xep vao lich */}
        {x.ca_phe && (
          <p className="nho ca-phe-gan">
            <BT e="☕" /> {_t("Cà phê gần đây")}: <b>{x.ca_phe.ten}</b>
            {x.ca_phe.mon && x.ca_phe.mon !== "cà phê" ? ` (${x.ca_phe.mon})` : ""}{x.ca_phe.dia_chi ? `, ${x.ca_phe.dia_chi}` : ""},
            {" "}{_t("cách")} ~{String(x.ca_phe.km).replace(".", ",")} km
            <span className="du-kien"><BT e="💰" /> {x.ca_phe.gia}</span>
            <span className="du-kien"><BT e="🕘" /> {x.ca_phe.gio_mo}</span>
            {x.ca_phe.ghi_nhan === "OpenStreetMap" && <span className="du-kien">{_t("OpenStreetMap, chưa rà soát")}</span>}
          </p>
        )}
        <div className="dd-nut">
          {/* 💬 HOI GIA (tro ly tra web gia ve moi nhat) + Chi tiet; thao tac sua lich gom vao menu ⋯ cho gon */}
          {dang_di && <ThuyetMinh x={x} />}
          <button className="nut nut-nho nut-mem" onClick={() => hoiGia(x.ten, ten_vung)} title={_t("Hỏi trợ lý giá vé mới nhất trên web")}>
            <BT e="💬" /> {_t("Hỏi giá")}
          </button>
          {x.bieu_dien && (
            <button className="nut nut-nho nut-mem" onClick={() => hoiLichDien(x.ten, ten_vung, ngay, x.gio, x.roi)}
                    title={_t("Hỏi trợ lý suất diễn ngày này và so với giờ trong lịch")}><BT e="🎭" /> {_t("Lịch diễn")}</button>
          )}
          <button className="nut nut-nho nut-trong" onClick={() => datMo(!mo)} aria-expanded={mo}>
            {mo ? _t("Thu gọn") : _t("Chi tiết")}
          </button>
          {onHanhDong && !dang_di && (
            <details className="dd-them" ref={menu}>
              <summary className="nut nut-nho nut-trong" aria-label={_t("Thao tác khác với điểm này")} title={_t("Thao tác khác")}>⋯</summary>
              <div className="menu-xo" role="menu">
                <button role="menuitem" disabled={ban} onClick={() => lam(() => onHanhDong("giu", x.ma, i_ngay))}><BT e="👍" /> {_t("Giữ điểm này")}</button>
                <button role="menuitem" disabled={ban} onClick={() => lam(() => onHanhDong("bo", x.ma, i_ngay))}><BT e="👎" /> {_t("Bỏ điểm này")}</button>
                <button role="menuitem" disabled={ban} onClick={() => lam(() => onHanhDong("doi", x.ma, i_ngay))}><BT e="🔁" /> {_t("Đổi điểm khác")}</button>
                {k_ && k_.vt > 0 && <button role="menuitem" onClick={() => lam(() => k_.lenh(x.ma, i_ngay, "len"))}>{_t("↑ Lên trước 1 điểm")}</button>}
                {k_ && k_.vt < k_.so - 1 && <button role="menuitem" onClick={() => lam(() => k_.lenh(x.ma, i_ngay, "xuong"))}>{_t("↓ Xuống sau 1 điểm")}</button>}
                {k_ && k_.ngay_khac.map((d) => (
                  <button key={d} role="menuitem" onClick={() => lam(() => k_.lenh(x.ma, i_ngay, `ngay:${d}`))}>{_t("→ Sang ngày")} {d + 1}</button>
                ))}
              </div>
            </details>
          )}
        </div>
        {mo && (
          <div className="dd-chi-tiet nho">
            {(x.ly_do || []).length > 0 && <p><BT e="💡" /> <b>{_t("Vì sao có điểm này:")}</b> {x.ly_do.join(" · ")}</p>}
            {x.ghi_chu && <p>{x.ghi_chu}</p>}
            {x.ai && (
              <p>
                <BT e="🤖" /> <b>{_t("AI chọn điểm này vì:")}</b> xếp hạng {x.ai.hang}/{x.ai.so_ung_vien} theo điểm thưởng của bộ lập lịch
                {x.ai.phan_vi_mo_hinh != null && ` · mô hình hành vi: cao hơn ${Math.round(x.ai.phan_vi_mo_hinh * 100)}% điểm trong vùng`}
                {` · mức nổi tiếng ${x.ai.noi_tieng} (${x.ai.noi_tieng_nguon})`}
                {x.ai.khop_cau != null && ` · khớp câu bạn nhập ${x.ai.khop_cau.toFixed(2)}`}
                {x.ai.ca_nhan !== 1 && ` · hệ số cá nhân hóa ×${x.ai.ca_nhan}`}
                {x.ai.so_thich && ", đúng sở thích bạn chọn"}.
              </p>
            )}
            <p>
              Mức tin cậy (giá, giờ, vị trí): {x.tin_cay}
              {x.nguon ? `. Nguồn: ${x.nguon}` : ""}. Hãy kiểm tra lại trước khi đi.
            </p>
            {ct && (
              <button className="nut nut-nho nut-vien" onClick={() => ct.moChiTiet(x.ma)}>
                {bt(_t("📄 Trang địa điểm & đánh giá"))}
              </button>
            )}{" "}
            {tai_khoan && (
              <button className="nut nut-nho nut-vien" onClick={() => tai_khoan.canDangNhap(
                "Đăng nhập để gửi báo lỗi – quản trị viên sẽ phản hồi trong trang Tài khoản của bạn.",
                () => datBaoLoi(true))}>
                {bt(_t("⚠️ Báo sai thông tin"))}
              </button>
            )}
          </div>
        )}
        {bao_loi && <HopBaoLoi x={x} vung={vung} bao={bao} onDong={() => datBaoLoi(false)} />}
      </div>
    </article>
  );
}

// BIA CHUYEN DI (01/12/2026, web/DESIGN.md "Lịch trình"): anh vung (cung anh the vung o Kham pha) + ten vung chu serif
// tren anh; anh loi / lich cu chua co anh -> dau lich chu nhu truoc. Diem nhan DUY NHAT cua trang lich trinh.
function BiaLich({ lich, anh }) {
  const ten = lich.tuyen.map((t) => t.ten).join(" → ");
  const meta = `${lich.so_ngay} ngày ${lich.so_dem} đêm, ${lich.so_nguoi} người, bắt đầu ${ngayVN(lich.ngay_bat_dau)}`;
  return (
    <BiaChuyen anh={anh} ten={ten} meta={meta}>
      <div>
        <p className="nho">{_t("Lịch trình của bạn")}</p>
        <h2>{ten}</h2>
        <p className="nho">{meta}</p>
      </div>
    </BiaChuyen>
  );
}

function ThoiTiet({ tt }) {
  if (!tt) return null;
  const dieu = [];
  if (tt.muc_mua >= 0.25) dieu.push("ưu tiên điểm trong nhà");
  if (tt.nang_nong) dieu.push("tránh điểm ngoài trời 11:00–14:00");
  if (tt.bien_dong) dieu.push("không xếp đảo / đi thuyền ra biển");
  return (
    <div className={`hop-tt ${dieu.length ? "canh" : ""}`}>
      <b>{bt(_t("🌦️ Dự báo:"))}</b> {bt(tt.mo_ta)}, {Math.round(tt.tmin)}–{Math.round(tt.tmax)} °C, mưa {Math.round(tt.mua_mm)} mm
      (khả năng {Math.round(tt.p_mua * 100)}%), gió {Math.round(tt.gio)} km/h
      {tt.song != null && `, sóng ${tt.song.toFixed(1).replace(".", ",")} m`}
      {dieu.length > 0 && <div className="nho">Lịch đã điều chỉnh: {dieu.join("; ")}</div>}
      {tt.muc_mua == null && tt.truoc != null && (
        <div className="nho">Còn {tt.truoc} ngày – dự báo mưa xa chưa đủ tin cậy nên lịch xếp theo khí hậu trung bình;
          bấm cập nhật dự báo gần ngày đi.</div>
      )}
      {tt.bien_dong_xa && <div className="nho">{bt(_t("⚠ Dự báo xa có thể biển động – kiểm tra lại 1–3 ngày trước khi ra đảo."))}</div>}
    </div>
  );
}

// cac diem KHAC dung yen khi keo (danh sach xen bua an / di chuyen -> doi cho truc tiep se chong len nhau); diem dang tro
// toi sang len (keo-tren) = "tha vao day: chiem cho diem nay"
const khongDoiCho = () => null;
const vaCham = (a) => {
  const p = pointerWithin(a);
  return p.length ? p : closestCenter(a);
};

function TabNgay({ i, x, dang_mo, onChon, phu, tha_duoc }) {
  const { setNodeRef, isOver } = useDroppable({ id: `tab:${i}`, disabled: !tha_duoc });
  return (
    <button ref={setNodeRef} role="tab" aria-selected={dang_mo}
            className={(dang_mo ? "dang-mo" : "") + (isOver && tha_duoc ? " keo-tren" : "")} onClick={onChon}>
      <b>Ngày {x.so}</b>
      <span>{phu}</span>
    </button>
  );
}

// DIEM DUNG DOC DUONG (22/11/2026; Roadtrippers): <= 4 diem ghe tren chang duong bo giua 2 vung / di tu nha / ve nha.
// May chu uoc theo DUONG THANG noi 2 vung (chua co hinh duong bo that) -> ghi ro, kem link ban do de tu kiem tra.
function DungChan({ d }) {
  const ct = useChiTiet();
  if (!d?.ds?.length) return null;
  return (
    <details className="dung-chan">
      <summary><BT e="🛣" /> {_t("Điểm dừng dọc đường")} {d.tu} → {d.den} ({d.ds.length})</summary>
      <p className="nho">
        {_t("Ước theo đường thẳng giữa hai vùng (chưa theo đường bộ thật) – dành cho khi đi xe riêng / tự lái; xe khách thường không dừng theo ý. Xem bản đồ trước khi ghé.")}
      </p>
      <ol className="dc-ds">
        {d.ds.map((x) => (
          <li key={x.ma}>
            <button className="ten-link" onClick={() => ct.moChiTiet(x.ma)}><BT e={x.bieu_tuong} /> {x.ten}</button>
            <span className="nho">
              {" "}· {_t("cách")} {d.tu} ~{x.cach_km} km · {_t("lệch")} ~{String(x.lech_km).replace(".", ",")} km
              {x.phut ? ` · ~${x.phut} ${_t("phút tham quan")}` : ""}{x.gio_mo ? ` · ${x.gio_mo}` : ""}
            </span>{" "}
            <a className="nho" href={x.ban_do} target="_blank" rel="noopener noreferrer"><BT e="🗺" /> {_t("Bản đồ")}</a>
          </li>
        ))}
      </ol>
    </details>
  );
}

// ☔ KE HOACH B KHI MUA (23/11/2026): ngay co diem ngoai troi -> <= 3 diem trong nha (bao tang, cho) gan lich, mo cua hom do
function PhuongAnMua({ d, i, ban, onHanhDong }) {
  const ct = useChiTiet();
  if (!d?.ds?.length) return null;
  return (
    <details className="pa-mua">
      <summary><BT e="☔" /> {_t("Nếu trời mưa")}: {d.ds.length} {_t("điểm trong nhà gần lịch hôm nay")}</summary>
      <p className="nho">{_t("Điểm ngoài trời hôm nay")}: {d.ngoai_troi.join(", ")}</p>
      <ul className="pa-mua-ds">
        {d.ds.map((x) => (
          <li key={x.ma}>
            <button className="ten-link" onClick={() => ct.moChiTiet(x.ma)}><BT e={x.bieu_tuong} /> {x.ten}</button>
            <span className="nho"> · ~{String(x.km).replace(".", ",")} km{x.gio_mo ? ` · ${x.gio_mo}` : ""} · {x.gia ? `~${tien(x.gia)}` : _t("miễn phí")}</span>
            {onHanhDong && (
              <button className="nut nut-nho nut-vien" disabled={ban} onClick={() => onHanhDong("them", x.ma, i)}><BT e="➕" /> {_t("Thêm vào lịch")}</button>
            )}
          </li>
        ))}
      </ul>
      <p className="nho">{bt(_t("Đang đi và trời mưa thật? Bấm “🧭 Tôi đang đi chuyến này” → “Trời mưa” để app lập lại phần còn lại của hôm nay."))}</p>
    </details>
  );
}

// 🌅 binh minh / hoang hon / gio vang (NOAA, tinh tai may chu - mat_troi.py)
function MatTroi({ m }) {
  if (!m) return null;
  return (
    <p className="nho mat-troi" title={`${_t("Ban ngày")}: ${m.ban_ngay}`}>
      <BT e="🌅" /> {_t("Bình minh")} {m.moc} · <BT e="🌇" /> {_t("Hoàng hôn")} {m.lan} · <BT e="📷" /> {_t("Giờ vàng")} {m.gio_vang_sang}, {m.gio_vang_chieu}
    </p>
  );
}

// 🌱 DAU CHAN CARBON (23/11/2026, carbon.py): he so DESNZ 2022 qua Our World in Data - uoc luong tham khao
function DauChanCarbon({ c }) {
  if (!c) return null;
  const xa = c.phan.find((p) => p.ma === "di_lai_xa")?.kg || 0;
  const vung = c.phan.find((p) => p.ma === "trong_vung")?.kg || 0;
  const tong = Math.max(xa + vung, 0.001);
  const kg = (x) => `${Number(x).toLocaleString("vi-VN", { maximumFractionDigits: x < 10 ? 1 : 0 })} kg`;
  return (
    <div className="carbon">
      <b><BT e="🌱" /> {_t("Dấu chân carbon ước tính")}: {kg(c.tong_kg)} CO₂e</b>{" "}
      <span className="nho">(~{kg(c.moi_nguoi_kg)}/{_t("người")})</span>
      {c.tong_kg > 0 && (
        <div className="carbon-thanh" role="img" aria-label={`${_t("Đi lại giữa các vùng")} ${kg(xa)}, ${_t("đi lại trong vùng")} ${kg(vung)}`}>
          {xa > 0 && <span className="cb-xa" style={{ width: `${(xa / tong) * 100}%` }} />}
          {vung > 0 && <span className="cb-vung" style={{ width: `${(vung / tong) * 100}%` }} />}
        </div>
      )}
      <p className="nho">
        <span className="cham-mau cb-xa" /> {_t("Đi lại giữa các vùng / từ nhà")}: {kg(xa)};{" "}
        <span className="cham-mau cb-vung" /> {_t("Đi lại trong vùng")}: {kg(vung)}
      </p>
      {c.goi_y?.map((g) => (
        <p key={g.tu + g.den} className="nho">
          <BT e="💡" /> {g.tu} → {g.den}: {_t("đi xe khách thay máy bay giảm")} ~{g.giam_phan_tram}% ({kg(g.kg_may_bay)} → {kg(g.kg_xe_khach)}),
          {" "}{_t("nhưng thêm khoảng")} {String(g.them_gio).replace(".", ",")} {_t("giờ")}.
        </p>
      ))}
      {/* (03/12/2026) chang 1-2 km dang di xe -> co the di bo */}
      {c.di_bo?.length > 0 && (
        <details className="carbon-di-bo">
          <summary className="nho">
            <BT e="🚶" /> {_t("Có thể đi bộ")} {c.di_bo.length} {_t("chặng ngắn (1–2 km)")}, {_t("tiết kiệm")}{" "}
            {tien(c.di_bo.reduce((s, d) => s + d.tien, 0))} {_t("và")} {kg(c.di_bo.reduce((s, d) => s + d.kg, 0))} CO₂e
          </summary>
          <ul className="nho">
            {c.di_bo.map((d) => (
              <li key={`${d.ngay}-${d.den}`}>
                {_t("Ngày")} {d.ngay}: {d.tu} → {d.den}, {String(d.km).replace(".", ",")} km, {_t("đi bộ khoảng")} {d.phut} {_t("phút")}
                {d.tien > 0 ? `, ${_t("đỡ")} ${tien(d.tien)} ${_t("tiền xe")}` : ""}.
              </li>
            ))}
          </ul>
        </details>
      )}
      <p className="nho">
        {_t("Ước lượng theo hệ số quốc tế (máy bay gồm tác động ở độ cao); xe, tỷ lệ lấp đầy ở Việt Nam có thể khác.")}{" "}
        <a href={c.nguon.url} target="_blank" rel="noopener noreferrer">{c.nguon.ten}</a>
      </p>
    </div>
  );
}

// 📍 TU NHAN DIEM DA TOI (25/11/2026): che do "dang di", nguoi dung BAT -> trinh duyet theo doi vi tri (watchPosition, CHI
// tren may, khong gui may chu); vao trong 120 m mot diem chua danh dau -> hoi "Đánh dấu đã đến?"
const kmGiua = (a, b, c, d) => {
  const r = Math.PI / 180;
  const x = Math.sin(((c - a) * r) / 2) ** 2 + Math.cos(a * r) * Math.cos(c * r) * Math.sin(((d - b) * r) / 2) ** 2;
  return 2 * 6371 * Math.asin(Math.sqrt(x));
};

// 🔊 THUYET MINH TAI DIEM (03/12/2026): che do "dang di" - nghe gioi thieu cua diem (tom_tat trong lich; thieu thi lay
// gioi thieu Wikipedia cua trang chi tiet), doc bang giong cua trinh duyet. tu_doc: doc ngay khi tu nhan da toi diem
// (nguoi dung da bam bat -> trinh duyet cho phat am thanh).
async function layThuyetMinh(x) {
  if (x.tom_tat) return `${x.ten}. ${x.tom_tat}`;
  try {
    const r = await apiDiaDiem.chiTiet(x.ma);
    if (r?.gioi_thieu?.noi_dung) return `${x.ten}. ${r.gioi_thieu.noi_dung}`;
  } catch {
    /* mat mang -> khong doc */
  }
  return "";
}

function ThuyetMinh({ x, tu_doc = false }) {
  const giong = useGiong("vi");
  const [dang, datDang] = useState(false);
  const [khong_co, datKhongCo] = useState(false);
  const nghe = async () => {
    if (dang) {
      window.speechSynthesis?.cancel();
      datDang(false);
      return;
    }
    const chu = await layThuyetMinh(x);
    if (!chu) {
      datKhongCo(true);
      return;
    }
    datDang(true);
    docTo(chu, giong, () => datDang(false));
  };
  useEffect(() => {
    if (tu_doc && giong) nghe();
  }, [tu_doc, giong, x.ma]); // eslint-disable-line react-hooks/exhaustive-deps
  useEffect(() => () => {
    try {
      window.speechSynthesis?.cancel();
    } catch {
      /* bo qua */
    }
  }, []);
  if (!giong) return null;                    // may khong co giong tieng Viet -> an nut (nhu trang chi tiet)
  if (khong_co) return <span className="nho">{_t("Chưa có bài thuyết minh cho điểm này")}</span>;
  return (
    <button className="nut nut-nho nut-mem tm-nghe" aria-pressed={dang} onClick={nghe}>
      {bt(dang ? `⏹️ ${_t("Dừng đọc")}` : `🔊 ${_t("Nghe thuyết minh")}`)}
    </button>
  );
}

function TuNhanDiem({ dd, xong, onXong }) {
  const [bat, datBat] = useState(false);
  const [tu_doc, datTuDoc] = useState(false);
  const [gan, datGan] = useState(null);
  const [bo, datBo] = useState(() => new Set());
  const [loi, datLoi] = useState("");
  useEffect(() => {
    if (!bat || !navigator.geolocation) return undefined;
    const id = navigator.geolocation.watchPosition((p) => {
      const { latitude: la, longitude: lo } = p.coords;
      const x = dd.filter((m) => m.lat != null && !xong.has(m.ma) && !bo.has(m.ma))
        .map((m) => [m, kmGiua(la, lo, m.lat, m.lon)]).sort((a, b) => a[1] - b[1])[0];
      datGan(x && x[1] <= 0.12 ? x[0] : null);
    }, (e) => {
      datLoi(e.code === 1 ? _t("Bạn chưa cho phép truy cập vị trí.") : _t("Không lấy được vị trí."));
      datBat(false);
    }, { enableHighAccuracy: true, maximumAge: 30000, timeout: 20000 });
    return () => navigator.geolocation.clearWatch(id);
  }, [bat, dd, xong, bo]);
  return (
    <div className="tu-nhan">
      <label className="nho">
        <input type="checkbox" checked={bat} onChange={(e) => (datBat(e.target.checked), datLoi(""), datGan(null))} />{" "}
        <BT e="📍" /> {_t("Tự nhận ra khi tôi tới một điểm (vị trí chỉ dùng trên máy này)")}
      </label>
      {loi && <span className="nho loi-chu"> {loi}</span>}
      {bat && (
        <label className="nho">
          {" "}<input type="checkbox" checked={tu_doc} onChange={(e) => datTuDoc(e.target.checked)} />{" "}
          {_t("Tự đọc thuyết minh khi tới nơi")}
        </label>
      )}
      {gan && (
        <div className="hop-tt tn-hoi" role="alert">
          <BT e="📍" /> {_t("Bạn đang ở")} <b>{gan.ten}</b> – {_t("đánh dấu đã đến?")}{" "}
          <ThuyetMinh x={gan} tu_doc={tu_doc} />{" "}
          <button className="nut nut-nho nut-chinh" onClick={() => (onXong(gan.ma), datGan(null))}>✓ {_t("Đã đến")}</button>{" "}
          <button className="nut nut-nho nut-trong" onClick={() => (datBo((s) => new Set(s).add(gan.ma)), datGan(null))}>{_t("Bỏ qua")}</button>
        </div>
      )}
    </div>
  );
}

function Ngay({ n, ngay_bd, ban, onHanhDong, dang_di, xong, onXong, vung, bao, keo, phuong_tien, hang_ks }) {
  const dd = n.muc.filter((x) => x.loai_nut === "dia_danh");
  const vt = new Map(dd.map((x, j) => [x.ma, j]));
  return (
    <div className="ngay">
      <div className="ngay-trai">
        <div className="ngay-dau">
          <h3>{_t("Ngày")} {n.so}{n.thu ? `, ${n.thu.toLowerCase()}` : ""}{ngay_bd ? ` ${ngayVN(congNgay(ngay_bd, n.so - 1)).slice(0, 5)}` : ""}</h3>
          <p className="nho">
            {n.so_diem ? `${n.so_diem} ${_t("điểm tham quan")}` : _t("Ngày tự do")}
            {n.chi_phi ? `, ${_t("vé + đi lại")} ${tien(n.chi_phi)}` : ""}{n.ten_vung ? `, ${n.ten_vung}` : ""}
          </p>
        </div>
        {n.loi && <div className="hop-tt canh">{n.loi}</div>}
        {n.di_chuyen && (
          <div className="hop-tt">
            <BT e={/máy bay/.test(n.di_chuyen.phuong_tien || "") ? "✈" : "🚌"} /> <b>
              {n.di_chuyen.tu} → {n.di_chuyen.den}
            </b>{" "}
            bằng {n.di_chuyen.phuong_tien}: {n.di_chuyen.gio_di} → {n.di_chuyen.gio_den} (~{n.di_chuyen.km} km,{" "}
            {tien(n.di_chuyen.tien)} cả nhóm).{" "}
            {n.di_chuyen.co_nguon ? <span className="chip chip-hop">{bt(_t("📄 giá có nguồn"))}</span>
              : <span className="chip chip-tt">{_t("ước lượng")}</span>} {n.di_chuyen.ghi_chu}
            {n.di_chuyen.lua_chon?.length > 1 && (
              <details className="nho">
                <summary>Các chuyến khác ({n.di_chuyen.lua_chon.length})</summary>
                <ul>
                  {n.di_chuyen.lua_chon.map((c) => (
                    <li key={c.id}><BT e={{ may_bay: "✈", tau_hoa: "🚆", xe_khach: "🚌", tau_thuy: "⛴" }[c.phuong_tien]} />{" "}
                      {c.hang || ""} {c.gio_di ? `khởi hành ${c.gio_di}` : ""} · {Math.round(c.thoi_luong / 6) / 10} giờ ·{" "}
                      {tien(c.gia)}/người{c.ngay_chay ? ` · chạy ${c.ngay_chay.replaceAll(";", ", ")}` : ""} · nguồn: {c.nguon}</li>
                  ))}
                </ul>
              </details>
            )}
            <DungChan d={n.dung_chan} />
          </div>
        )}
        {n.ve_nha && (
          <div className="hop-tt">
            <BT e="🏠" /> <b>{_t("Về")} {n.ve_nha.den}</b> {_t("bằng")} {n.ve_nha.phuong_tien}: {_t("rời")} {n.ve_nha.tu} {n.ve_nha.gio_di}
            {" "}→ {_t("tới nơi khoảng")} {n.ve_nha.gio_den} (~{n.ve_nha.km} km, {tien(n.ve_nha.tien)} {_t("cả nhóm")}).{" "}
            {n.ve_nha.co_nguon ? <span className="chip chip-hop">{bt(_t("📄 giá có nguồn"))}</span>
              : <span className="chip chip-tt">{_t("ước lượng")}</span>} {_t("Lịch hôm nay kết thúc kịp giờ đi.")}
            <DungChan d={n.dung_chan_ve} />
          </div>
        )}
        {n.lap_lai && (
          <div className="hop-tt">
            {bt(_t("🔄 Đã lập lại phần còn lại lúc"))} <b>{n.lap_lai.gio}</b> (
            {{ tre: "đang trễ giờ", mua: "trời mưa – tránh điểm ngoài trời", met: "hơi mệt – đi thong thả hơn" }[n.lap_lai.ly_do]}).
          </div>
        )}
        <ThoiTiet tt={n.thoi_tiet} />
        {dang_di && onXong && <TuNhanDiem dd={dd} xong={xong} onXong={onXong} />}
        {/* GIAO DIEN GON: gio mat troi + phuong an mua gom vao 1 dong thu gon (truoc: 2 khoi luon hien) */}
        {(n.mat_troi || n.phuong_an_mua?.ds?.length > 0) && (
          <details className="ngay-phu nho">
            <summary>{n.phuong_an_mua?.ds?.length > 0 ? <span className="tom-muc"><BT e="☔" /> {_t("Nếu trời mưa")}</span> : ""}<span className="tom-muc"><BT e="🌅" /> {_t("Giờ mặt trời")}</span></summary>
            <MatTroi m={n.mat_troi} />
            <PhuongAnMua d={n.phuong_an_mua} i={n.so - 1} ban={ban} onHanhDong={dang_di ? null : onHanhDong} />
          </details>
        )}
        {!n.so_diem && !n.di_chuyen && (
          <div className="hop-tt">{_t("Ngày tự do: nghỉ ngơi, mua sắm, ăn uống quanh khách sạn.")}</div>
        )}
        {keo && !dang_di && dd.length > 0 && <GoiYKeo />}
        <SortableContext items={dd.map((x) => `dd:${x.ma}`)} strategy={khongDoiCho}>
        <div className="dong-thoi-gian">
          {n.muc.map((x, i) => (
            <div key={i}>
              <KhoangTrong x={x} />
              <DongDiChuyen x={x} />
              {x.loai_nut === "dia_danh" ? (
                <DiaDanh x={x} ban={ban} i_ngay={n.so - 1} onHanhDong={onHanhDong} dang_di={dang_di} ten_vung={n.ten_vung}
                         ngay={ngay_bd ? congNgay(ngay_bd, n.so - 1) : null}
                         chon_xong={xong?.has(x.ma)} onXong={onXong} vung={n.vung || vung} bao={bao}
                         keo={keo && { ...keo, vt: vt.get(x.ma), so: dd.length }} />
              ) : x.loai_nut === "an" ? (
                <BuaAn x={x} />
              ) : (
                <div className="muc-phu">
                  <span className="gio">{x.gio}</span>
                  <span>
                    <BT e={x.loai_nut === "gui_do" ? "🧳" : /Sân bay/.test(x.ten) ? "✈" : /Ga /.test(x.ten) ? "🚆" : "🏨"} />{" "}
                    <b>{x.loai_nut === "xuat_phat" ? `Rời ${x.ten}` : x.ten}</b>
                  </span>
                </div>
              )}
            </div>
          ))}
        </div>
        </SortableContext>
        <p className="nho">
          {_t("Chi trong ngày (vé + đi lại):")} <b>{tien(n.chi_phi)}</b>
        </p>
        {/* (03/12/2026) benh vien + nha thuoc gan nhat quanh cac diem cua ngay (OpenStreetMap) */}
        {n.thiet_yeu?.length > 0 && (
          <p className="nho ngay-thiet-yeu">
            <BT e="🏥" /> {_t("Gần các điểm hôm nay:")}{" "}
            {n.thiet_yeu.map((t, j) => (
              <span key={t.kieu}>
                {j > 0 && "; "}
                {!t.ten.toLowerCase().startsWith(t.kieu_ten.split(",")[0].toLowerCase()) && <>{_t(t.kieu_ten)} </>}
                <a href={t.chi_duong} target="_blank" rel="noopener noreferrer">{t.ten}</a>
                {" "}(~{String(t.km).replace(".", ",")} km)
              </span>
            ))}.
          </p>
        )}
      </div>
      <div className="ngay-phai">
        {dd.length > 0 && <BanDo muc={n.muc} phuong_tien={phuong_tien} vung={n.vung || vung} hang_ks={hang_ks} />}
        {n.ban_do && (
          <a className="nut nut-vien nut-nho day-du" href={n.ban_do} target="_blank" rel="noreferrer">
            {bt(_t("🗺️ Mở đường đi ngày này trên Google Maps"))}
          </a>
        )}
      </div>
    </div>
  );
}

// VUNG IT DIEM (A4): tong diem tham quan cua tuyen it hon ~3 diem x so ngay -> de xuat ghep vung lan can
function GoiYGhep({ g, ban, onGhep }) {
  if (!g || !g.vung?.length) return null;
  return (
    <div className="hop-tt canh goi-y-ghep">
      <b><BT e="📍" /> {g.ngay_thua ? `Lịch có ${g.ngay_thua} ngày gần như trống` : `Nơi này có ít điểm tham quan cho ${g.can / 3} ngày`}</b>
      {" "}(khoảng {g.so_diem} điểm đi được). Bạn có thể ghép thêm một nơi gần đó – du khách thường đi tiếp:
      <div className="chips">
        {g.vung.map((v) => (
          <button key={v.ma} className="nut nut-nho nut-vien" disabled={ban || !onGhep} onClick={() => onGhep(v.ma)}>
            <BT e="➕" /> {v.ten} · ~{v.km} km · {v.so_diem} điểm{v.cung_den ? ` · ${v.cung_den} du khách đến cả 2 nơi` : ""}
          </button>
        ))}
      </div>
    </div>
  );
}

// "AI DA GIUP GI?": lap lai cung chuyen KHONG dung AI (chi do noi tieng + luat) va so sanh
function AiGiupGi({ bao }) {
  const [r, datR] = useState(null);
  const [dang, datDang] = useState(false);
  async function chay() {
    datDang(true);
    try {
      datR(await api.aiGiupGi());
    } catch (e) {
      bao(e.message, "loi");
    } finally {
      datDang(false);
    }
  }
  const dong = (ten, a, b, tot) => (
    <tr key={ten}>
      <td>{ten}</td>
      <td className={tot === "a" ? "hon" : ""}>{a}</td>
      <td className={tot === "b" ? "hon" : ""}>{b}</td>
    </tr>
  );
  const so_sanh = (a, b, nho_tot) => (a === b ? "" : (a < b) === nho_tot ? "a" : "b");
  return (
    <details className="ai-giai-thich" onToggle={(e) => e.target.open && !r && !dang && chay()}>
      <summary>{bt(_t("🤖 AI đã giúp gì cho lịch này?"))}</summary>
      {dang && <p className="nho">{_t("Đang lập lại cùng chuyến đi nhưng không dùng AI để so sánh…")}</p>}
      {r && (
        <>
          <p className="nho">So với cách không dùng AI: {r.cach_khong_ai}.</p>
          <table className="bang-ai">
            <thead><tr><th /><th>{bt(_t("🤖 Có AI (lịch của bạn)"))}</th><th>{_t("Không AI")}</th></tr></thead>
            <tbody>
              {dong("Km đi lại / ngày", r.co_ai.km_ngay, r.khong_ai.km_ngay, so_sanh(r.co_ai.km_ngay, r.khong_ai.km_ngay, true))}
              {dong("Điểm tham quan / ngày", r.co_ai.diem_ngay, r.khong_ai.diem_ngay, "")}
              {r.co_ai.co_so_thich && dong("Điểm đúng sở thích", r.co_ai.hop_so_thich, r.khong_ai.hop_so_thich,
                so_sanh(r.co_ai.hop_so_thich, r.khong_ai.hop_so_thich, false))}
              {dong("Ngày gần như trống", r.co_ai.ngay_thua, r.khong_ai.ngay_thua,
                so_sanh(r.co_ai.ngay_thua, r.khong_ai.ngay_thua, true))}
              {dong("Tổng chi", tien(r.co_ai.tong), tien(r.khong_ai.tong), "")}
            </tbody>
          </table>
          {r.nhan_xet.map((x) => <p key={x} className="nho">• {x}</p>)}
          {(r.chi_co_ai.length > 0 || r.chi_khong_ai.length > 0) && (
            <p className="nho">
              {_t("Chỉ lịch có AI chọn:")} <b>{r.chi_co_ai.join(", ") || "—"}</b>. Chỉ lịch không AI chọn:{" "}
              <b>{r.chi_khong_ai.join(", ") || "—"}</b>.
            </p>
          )}
        </>
      )}
    </details>
  );
}

// "VI SAO KHONG CO ...?": tim mot noi trong vung, AI tra loi ly do that cua bo lap lich
function ViSao({ tuyen, ban, bao, onThem }) {
  const [vung, datVung] = useState(tuyen[0]?.ma);
  const [q, datQ] = useState("");
  const [ds, datDs] = useState(null);
  const [tl, datTl] = useState(null);
  async function tim(e) {
    e.preventDefault();
    if (q.trim().length < 2) return;
    datTl(null);
    try {
      datDs(await api.timDiem(vung, q.trim()));
    } catch (er) {
      bao(er.message, "loi");
    }
  }
  async function hoi(ma) {
    try {
      datTl(await api.viSao(ma));
    } catch (er) {
      bao(er.message, "loi");
    }
  }
  return (
    <details className="ai-giai-thich">
      <summary>{bt(_t("❓ Vì sao lịch không có nơi tôi muốn?"))}</summary>
      <form className="o-tim" onSubmit={tim}>
        {tuyen.length > 1 && (
          <select value={vung} onChange={(e) => datVung(e.target.value)} aria-label={_t("Nơi đến")}>
            {tuyen.map((t) => <option key={t.ma} value={t.ma}>{t.ten}</option>)}
          </select>
        )}
        <input value={q} onChange={(e) => datQ(e.target.value)} placeholder={_t("Gõ tên nơi, vd: Bà Nà, chợ đêm…")}
               aria-label={_t("Tên nơi muốn hỏi")} />
        <button className="nut nut-nho nut-chinh" type="submit">{_t("Hỏi")}</button>
      </form>
      {ds && !tl && (
        <div className="chips">
          {ds.length === 0 && <span className="nho">{_t("Không tìm thấy nơi này.")}</span>}
          {ds.map((d) => <button key={d.ma} className="vien-tron" onClick={() => hoi(d.ma)}>{d.ten}</button>)}
        </div>
      )}
      {tl && (
        <div className="hop-tt">
          <b>{tl.ten}</b>
          <ul className="nho">{tl.ly_do.map((x) => <li key={x}>{x}</li>)}</ul>
          {tl.them_duoc && (
            <button className="nut nut-nho nut-vien" disabled={ban} onClick={() => onThem(tl.ma)}>
              <BT e="➕" /> Vẫn thêm {tl.ten} vào lịch
            </button>
          )}
        </div>
      )}
    </details>
  );
}

// CHE DO TRONG CHUYEN: danh dau diem da di, roi lap lai phan con lai hom nay tu vi tri + gio hien tai
function DangDi({ n, ban, xong, onLapLai, vung }) {
  const bay_gio = () => new Date().toTimeString().slice(0, 5);
  const [gio, datGio] = useState(bay_gio);
  const [tt, datTt] = useState(null);
  useEffect(() => {
    if (!vung) return undefined;
    let huy = false;
    const tai = () => api.thoiTiet(vung).then((x) => !huy && datTt(x)).catch(() => {});
    tai();
    const id = setInterval(tai, 15 * 60 * 1000);           // so lieu 'hien tai' cap nhat moi 15 phut
    return () => { huy = true; clearInterval(id); };
  }, [vung]);
  const mua = tt && (tt.dang_mua || tt.sap_mua);
  return (
    <div className="hop-tt dang-di">
      <b><BT e="🧭" /> Đang đi ngày {n.so}.</b> Đánh dấu ✓ những nơi đã đi ở dưới ({xong.size} nơi), rồi chọn tình huống – ứng dụng lập
      lại phần còn lại của hôm nay từ chỗ bạn đang đứng, vẫn trong ngân sách, đúng giờ mở cửa và về khách sạn.
      {tt && (
        <div className={`nho tt-hien-tai ${mua ? "canh" : ""}`}>
          <BT e="🌡" /> Bây giờ ở {tt.vung}: {bt(tt.mo_ta)}, {Math.round(tt.nhiet)} °C (cảm giác {Math.round(tt.cam_giac)} °C)
          {tt.mua_mm > 0 ? `, mưa ${String(tt.mua_mm).replace(".", ",")} mm` : ""}, gió {Math.round(tt.gio)} km/h
          {tt.cu != null && ` (số liệu ${tt.cu} phút trước)`}
          {tt.dang_mua && <b> {bt(_t("– đang mưa: bấm “🌧️ Trời mưa” để chuyển sang điểm trong nhà."))}</b>}
          {!tt.dang_mua && tt.sap_mua && <b> – dự báo mưa từ khoảng {tt.sap_mua}.</b>}
        </div>
      )}
      <div className="hang-nut dau-lich">
        <label className="nho">
          {bt(_t("🕒 Bây giờ là"))} <input type="time" value={gio} onChange={(e) => datGio(e.target.value)} />
        </label>
        <button className="nut nut-nho nut-vien" disabled={ban} onClick={() => onLapLai(gio, "tre")}>{bt(_t("⏰ Tôi đang trễ"))}</button>
        <button className="nut nut-nho nut-vien" disabled={ban} onClick={() => onLapLai(gio, "mua")}>{bt(_t("🌧️ Trời mưa"))}</button>
        <button className="nut nut-nho nut-vien" disabled={ban} onClick={() => onLapLai(gio, "met")}>{bt(_t("😮‍💨 Hơi mệt"))}</button>
      </div>
    </div>
  );
}

function NutLuu({ lich, id_luu, phien_ban, onDaLuu, onTaiBanMoi, bao }) {
  const tai_khoan = useTaiKhoan();
  const [hop, datHop] = useState(false);
  const [ten, datTen] = useState("");
  const [ban, datBan] = useState(false);
  const [xung_dot, datXungDot] = useState("");     // CUNG SUA: nguoi khac da luu xen vao (409)
  if (!tai_khoan) return null;
  const ten_mac_dinh = `${lich.tuyen.map((t) => t.ten).join(" → ")} – ${lich.so_ngay} ngày`;
  async function luu(e, ghi_de) {
    e && e.preventDefault();
    datBan(true);
    try {
      const r = await tk.luuLich({ ten: ghi_de ? "" : ten || ten_mac_dinh, id: ghi_de ? id_luu : null,
        phien_ban: ghi_de && phien_ban != null ? phien_ban : null });
      bao && bao(ghi_de ? "Đã cập nhật lịch đã lưu" : "Đã lưu vào tài khoản – xem ở mục Lịch đã lưu");
      onDaLuu && onDaLuu(r.id, r.phien_ban);
      datHop(false);
    } catch (e2) {
      if (ghi_de && e2.ma === 409) datXungDot(e2.message);
      else bao && bao(e2.message, "loi");
    } finally {
      datBan(false);
    }
  }
  const mo = () => tai_khoan.canDangNhap("Đăng nhập để lưu lịch trình và mở lại trên mọi thiết bị.", () => {
    datTen(ten_mac_dinh);
    datHop(true);
  });
  return (
    <>
      {id_luu ? (
        <>
          <button className="nut nut-vien" disabled={ban} onClick={() => luu(null, true)}>{bt(_t("💾 Cập nhật lịch đã lưu"))}</button>
          <button className="nut nut-trong nut-nho" onClick={mo}>{_t("Lưu thành lịch mới")}</button>
        </>
      ) : (
        <button className="nut nut-vien" onClick={mo}>{bt(_t("💾 Lưu vào tài khoản"))}</button>
      )}
      {xung_dot && (
        <HopThoai tieu_de="Lịch vừa được người khác sửa" onDong={() => datXungDot("")}>
          <p>{xung_dot}</p>
          <div className="dd-nut">
            {onTaiBanMoi && (
              <button className="nut nut-chinh" onClick={() => (datXungDot(""), onTaiBanMoi())}>{_t("Mở bản mới nhất")}</button>
            )}
            <button className="nut nut-vien" onClick={() => (datXungDot(""), mo())}>{_t("Lưu thành lịch mới")}</button>
          </div>
        </HopThoai>
      )}
      {hop && (
        <HopThoai tieu_de="Lưu lịch trình" onDong={() => datHop(false)}>
          <form className="bieu-mau-doc" onSubmit={(e) => luu(e, false)}>
            <label className="o-nhap">
              <span>{_t("Tên lịch")}</span>
              <input value={ten} onChange={(e) => datTen(e.target.value)} maxLength={80} autoFocus />
            </label>
            <button className="nut nut-chinh day-du" disabled={ban}>{ban ? "Đang lưu…" : "Lưu"}</button>
          </form>
        </HopThoai>
      )}
    </>
  );
}

// GOI Y CHO O CU THE (22/11/2026): moi khu nguoi dung ngu (dem 1, 2...) -> vai cho o gan do (Overture Maps, chua co gia
// / hang sao); khach san co gia tham khao (du lieu cu, chi vai vung) van giu
function ChoO({ ds_vung }) {
  const [mo, datMo] = useState(false);
  const so = ds_vung.reduce((t, k) => t + (k.cho_o || []).reduce((u, g) => u + g.ds.length, 0) + k.ds.length, 0);
  const nguon = ds_vung.find((k) => k.nguon_cho_o)?.nguon_cho_o;
  return (
    <section className="hop-chi-phi hop-cho-o">
      <button className="dau-gap" onClick={() => datMo(!mo)} aria-expanded={mo}>
        {bt(_t("🏨 Gợi ý chỗ ở"))} {so > 0 && <span className="nho">({so} {_t("nơi gần khu bạn ngủ")})</span>}
        <span>{mo ? "▲" : "▼"}</span>
      </button>
      {mo && (
        <div>
          {ds_vung.map((k) => (
            <div key={k.ten_vung} className="khach-san">
              <h4>{k.ten_vung} – {_t("giá phòng/đêm")} ≤ {tien(k.gia_toi_da)}{" "}
                <span className="nho">({k.hang || ""}{k.hang ? ", " : ""}{_t("mức app dùng để tính ngân sách – ước lượng")})</span>
              </h4>
              {(k.cho_o || []).map((g) => (
                <div key={g.khu} className="cho-o-khu">
                  <p className="cho-o-dau">
                    <BT e="📍" /> <b>{_t("Gần khu")} {g.khu}</b> <span className="nho">· {_t("đêm")} {g.dem.join(", ")}</span>
                  </p>
                  {g.ds.length === 0 ? <p className="nho">{_t("Chưa có dữ liệu chỗ ở quanh khu này.")}</p> : (
                    <ul className="ds-cho-o">
                      {g.ds.map((c) => (
                        <li key={c.ten + c.km}>
                          <a href={c.ban_do} target="_blank" rel="noopener noreferrer" title={_t("Mở trên Google Maps")}>
                            <b>{c.ten}</b>
                          </a>
                          <span className="nho">
                            {" "}· {c.loai} · {c.hang}{c.dung_hang ? "" : ` (${_t("khác hạng bạn chọn")})`} · ~{c.km} km
                            {c.dia_chi ? ` · ${c.dia_chi}` : ""}
                          </span>
                          {c.website && (
                            <> · <a className="nho" href={c.website} target="_blank" rel="noopener noreferrer nofollow">{_t("trang web")}</a></>
                          )}
                        </li>
                      ))}
                    </ul>
                  )}
                </div>
              ))}
              {k.ds.length > 0 && (
                <>
                  {/* danh sach CO GIA (du lieu cu) hoac CHUA CO GIA (TripAdvisor, may chu chi giu cai gan khu ngu) */}
                  <p className="nho cho-o-dau">
                    {k.ds.some((s) => s.gia) ? _t("Khách sạn có giá tham khảo (dữ liệu cũ, kiểm tra lại):")
                      : _t("Được đánh giá cao trên TripAdvisor, gần khu bạn ngủ (chưa có giá):")}
                  </p>
                  <ul className="ds-cho-o">
                    {k.ds.map((s) => (
                      <li key={s.ten}>
                        <a href={`https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(`${s.ten}, ${s.khu || k.ten_vung}`)}`}
                           target="_blank" rel="noopener noreferrer" title={_t("Mở trên Google Maps")}>
                          <b>{s.ten}</b>
                        </a>
                        <span className="nho">
                          {s.sao > 0 ? ` · ${s.sao} sao` : ""}{s.khu ? ` · ${s.khu}` : ""}
                          {s.diem ? ` · ${s.diem.toFixed(1)}/10` : ""}{s.gia ? ` · ${tien(s.gia)}` : ""}
                        </span>
                      </li>
                    ))}
                  </ul>
                </>
              )}
              {k.ds.length === 0 && !(k.cho_o || []).some((g) => g.ds.length) && (
                <p className="nho">{(k.cho_o || []).length ? _t("Chưa có dữ liệu chỗ ở cho vùng này.")
                  : _t("Không ngủ đêm ở vùng này – không cần chỗ ở.")}</p>
              )}
            </div>
          ))}
          {nguon && (
            <p className="nho">
              {_t("Tên, vị trí chỗ ở")}: {nguon}. {_t("Ứng dụng chưa có giá, hạng sao, đánh giá của từng chỗ – hạng (bình dân / tầm trung / cao cấp) chỉ đoán theo tên. Xem giá và đánh giá trên trang đặt phòng trước khi đặt.")}
            </p>
          )}
        </div>
      )}
    </section>
  );
}

// BAN IN / LUU PDF: MOI ngay (giao dien chi hien 1 ngay) - chi hien khi in (@media print)
function BanIn({ lich }) {
  return (
    <div className="chi-in">
      <h1>{lich.tuyen.map((t) => t.ten).join(" → ")} – {lich.so_ngay} ngày</h1>
      <p>
        {lich.ngay_bat_dau ? `Từ ${ngayVN(lich.ngay_bat_dau)}, ` : ""}{lich.so_nguoi ? `${lich.so_nguoi} người, ` : ""}
        Tổng dự tính {tien(lich.tong)}{lich.ngan_sach ? ` / ngân sách ${tien(lich.ngan_sach)}` : ""}
      </p>
      {lich.ngay.map((n) => (
        <section key={n.so} className="in-ngay">
          <h2>Ngày {n.so}{lich.ngay_bat_dau ? ` – ${ngayVN(congNgay(lich.ngay_bat_dau, n.so - 1))}` : ""}
            {n.thoi_tiet?.mo_ta ? <> · {bt(n.thoi_tiet.mo_ta)} {Math.round(n.thoi_tiet.tmin)}–{Math.round(n.thoi_tiet.tmax)} °C</> : ""}</h2>
          {n.di_chuyen && <p><BT e="🚌" /> {n.di_chuyen.tu} → {n.di_chuyen.den}: {n.di_chuyen.gio_di}–{n.di_chuyen.gio_den}, {n.di_chuyen.phuong_tien}</p>}
          <table>
            <tbody>
              {n.muc.map((x, i) => (
                <tr key={i}>
                  <td className="in-gio">{x.loai_nut === "an" && x.trong_khu ? "trưa" : x.gio}{x.roi && x.loai_nut !== "xuat_phat" ? `–${x.roi}` : ""}</td>
                  <td>
                    <b>{x.loai_nut === "an" ? <><BT e="🍜" /> {x.ten}</> : x.loai_nut === "xuat_phat" ? `Rời ${x.ten}` : x.ten}</b>
                    {x.loai_nut === "dia_danh" && (
                      <span> · vé {x.gia_ve ? giaVe(x.gia_ve, x) : "miễn phí"}{x.gio_mo ? ` · mở ${x.gio_mo}` : ""}
                        {x.ghi_chu_gia ? ` · ${x.ghi_chu_gia}` : ""}</span>
                    )}
                    {x.loai_nut === "an" && x.quan?.[0] && <span> · gợi ý {x.quan[0].ten} ({x.quan[0].dia_chi})</span>}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
          <p>Chi trong ngày (vé + đi lại): {tien(n.chi_phi)}</p>
        </section>
      ))}
      <p className="nho">{_t("Giá và giờ mở cửa là thông tin tham khảo – kiểm tra lại trước khi đi.")}</p>
    </div>
  );
}

// THONG BAO cua quan tri cho cac vung trong lich (bao, dong cua diem, su kien) + thong bao chung
function ThongBaoVung({ tuyen }) {
  const [ds, datDs] = useState([]);
  useEffect(() => {
    api.thongBao().then((r) => datDs(r.ds)).catch(() => {});
  }, []);
  const ma = new Set(tuyen.map((t) => t.ma));
  const hop = ds.filter((x) => x.vung && ma.has(x.vung));
  if (!hop.length) return null;
  return hop.map((x) => (
    <div key={x.id} className={`hop-tt ${x.muc === "canh_bao" ? "canh" : ""}`}>
      <BT e={x.muc === "canh_bao" ? "⚠" : "📢"} /> <b>{x.ten_vung}:</b> {x.noi_dung}
    </div>
  ));
}

// ---------------------------------------------------------------- chinh lich bang cau (muc 4)
const CAU_SUA_MAU = ["bỏ chợ đêm, thêm Bà Nà Hills", "ngày 2 thong thả hơn", "không đi chùa nữa", "thêm chỗ chụp ảnh"];

function SuaBangCau({ onDoiLich, bao }) {
  const [cau, datCau] = useState("");
  const [hieu, datHieu] = useState(null);
  const [ban, datBan] = useState(false);
  async function xem(e) {
    e?.preventDefault();
    if (!cau.trim()) return;
    datBan(true);
    try {
      datHieu(await api.suaBangCau(cau.trim()));
    } catch (e2) {
      bao(e2.message, "loi");
    } finally {
      datBan(false);
    }
  }
  async function apDung() {
    datBan(true);
    try {
      const r = await api.suaBangCau(cau.trim(), true);
      onDoiLich(r.lich);
      bao(r.ket_qua.join(" · ") || "Đã cập nhật");
      datHieu(null);
      datCau("");
    } catch (e2) {
      bao(e2.message, "loi");
    } finally {
      datBan(false);
    }
  }
  return (
    <form className="the sua-bang-cau" onSubmit={xem}>
      <label htmlFor="o-sua-cau"><b>{bt(_t("✏️ Chỉnh lịch bằng câu"))}</b> <span className="nho">– bỏ / thêm / đổi / giữ điểm, bớt một loại
        điểm, cho một ngày nhẹ hơn</span></label>
      <div className="hang-nut">
        <input id="o-sua-cau" value={cau} maxLength={300} onChange={(e) => (datCau(e.target.value), datHieu(null))}
               placeholder={_t("vd bỏ chợ đêm, thêm Bà Nà Hills, ngày 2 thong thả hơn")} style={{ flex: 1, minWidth: 220 }} />
        <button className="nut nut-vien nut-nho" disabled={ban || !cau.trim()}>{_t("Xem app hiểu")}</button>
      </div>
      {!hieu && (
        <div className="hang-chip">
          {CAU_SUA_MAU.map((c) => (
            <button type="button" key={c} className="chip chip-tt nut-chip" onClick={() => (datCau(c), datHieu(null))}>{c}</button>
          ))}
        </div>
      )}
      {hieu && (
        <div className="hieu-sua">
          {hieu.thao_tac.length > 0 ? (
            <>
              <p className="nho">{_t("App hiểu là:")}</p>
              <ul>{hieu.thao_tac.map((x, i) => <li key={i}>{x.mo_ta}</li>)}</ul>
            </>
          ) : <p className="nho">{_t("Chưa hiểu yêu cầu nào – thử ghi rõ tên điểm và việc cần làm (bỏ / thêm / đổi / giữ).")}</p>}
          {hieu.khong_hieu.length > 0 && (
            <p className="nho canh-chu">Chưa hiểu: “{hieu.khong_hieu.join("”, “")}” – phần này sẽ bỏ qua.</p>
          )}
          {hieu.thao_tac.length > 0 && (
            <button type="button" className="nut nut-chinh nut-nho" disabled={ban} onClick={apDung}>{_t("Áp dụng")}</button>
          )}
        </div>
      )}
    </form>
  );
}

// (07/12/2026) Bam "Thêm vào lịch" ma diem khong vua ngan sach / kin gio -> may chu tra xac_nhan (CHUA doi lich):
// nguoi dung chon xep lai trong ngan sach, ha muc khach san + an, hoac chap nhan vuot; "Giữ lịch cũ" la dong hop.
function HopThemDiem({ xn, ban, onChon, onDong }) {
  const ns = xn.ngan_sach;
  const thay = (s, d) => Object.entries(d).reduce((r, [k, v]) => r.replaceAll(`{${k}}`, v), _t(s));
  const chi_tiet = (p) => [
    thay("Vào ngày {n}", { n: p.ngay }),
    ...(p.doi || []),
    p.bo?.length ? thay("bỏ bớt {ds}", { ds: p.bo.join(", ") }) : null,
    p.them?.length ? thay("thay bằng {ds}", { ds: p.them.join(", ") }) : null,
  ].filter(Boolean).join("; ") + ".";
  const tien_ = xn.van_de === "tien";
  const pa = [
    xn.xep_lai && { k: "xep_lai", nhan: tien_ ? "Xếp lại trong ngân sách" : "Xếp lại, bỏ bớt điểm khác", p: xn.xep_lai },
    xn.ha_muc && { k: "ha_muc", nhan: "Hạ mức khách sạn, ăn uống", p: xn.ha_muc },
    xn.vuot && { k: "vuot", nhan: "Vẫn thêm, chấp nhận vượt ngân sách", p: xn.vuot },
  ].filter(Boolean);
  return (
    <HopThoai tieu_de={thay(tien_ ? "Thêm {ten} sẽ vượt ngân sách" : "Thêm {ten} cần bỏ bớt điểm khác", { ten: xn.ten })}
              onDong={ban ? null : onDong} rong={520} lop="them-diem">
      <p className="htd-mo">
        {tien_
          ? thay("Lịch đang tính {cu} trên ngân sách {ns}; riêng đi lại và vé tới {ten} khoảng {toi}. Chọn cách xếp:",
                 { cu: tien(xn.tong_cu), ns: tien(ns), ten: xn.ten, toi: tien(xn.tien_toi) })
          : _t("Ngân sách vẫn đủ nhưng các ngày đã kín giờ. Chọn cách xếp:")}
      </p>
      <ul className="htd-ds">
        {pa.map(({ k, nhan, p }) => {
          const vuot = p.tong - ns;
          return (
            <li key={k}>
              <button className={"htd-pa" + (k === "vuot" ? " htd-vuot" : "")} disabled={ban} onClick={() => onChon(k)}>
                <span className="htd-nhan">{_t(nhan)}</span>
                <span className="htd-tong">{tien(p.tong)}</span>
                <span className="htd-ct nho">{chi_tiet(p)}</span>
                <span className={"htd-so nho" + (vuot > 0 ? " htd-so-vuot" : "")}>
                  {vuot > 0 ? thay("vượt {x}", { x: tien(vuot) }) : _t("trong ngân sách")}
                </span>
              </button>
            </li>
          );
        })}
      </ul>
      {tien_ && !xn.xep_lai && xn.ly_do_xep_lai && (
        <p className="htd-chu nho">{thay("Không xếp lại được trong ngân sách: {ly}.", { ly: xn.ly_do_xep_lai })}</p>
      )}
      <div className="htd-cuoi">
        {ban && <span className="nho" role="status">{_t("Đang áp dụng…")}</span>}
        <button className="nut nut-vien" disabled={ban} onClick={onDong}>{_t("Giữ lịch cũ")}</button>
      </div>
    </HopThoai>
  );
}

export default function LichTrinh({ lich, ban: ban_ngoai, onHanhDong: onHanhDongGoc, onChot, onLamMoi, onGhep, onLapLai, bao, id_luu, onDaLuu,
                                    phien_ban, onTaiBanMoi,
                                    onDoiLich, so_thich = [], link_chia_se = null, onSuaNhanh }) {
  const [ngay, datNgay] = useState(0);
  const [xem_tuan, datXemTuan] = useState(false);
  const [xem_bd, datXemBd] = useState(false);
  const ct_lich = useChiTiet();
  const [dang_di, datDangDi] = useState(false);
  const [xong, datXong] = useState(() => new Set());
  useEffect(() => datXong(new Set()), [lich]);
  const [mo_cp, datMoCp] = useState(false);
  const [mo_ly, datMoLy] = useState(false);
  const menu_xem = useRef(null);
  const dongMenu = (f) => {
    if (menu_xem.current) menu_xem.current.open = false;
    f();
  };
  const [dang, datDang] = useState("");                 // "hoan_tac" | "sap_xep" khi dang cho may chu
  const [dang_keo, datDangKeo] = useState(null);         // {ma, i_ngay} diem dang keo (dnd-kit)
  const cam_bien = useSensors(
    useSensor(MouseSensor, { activationConstraint: { distance: 6 } }),
    useSensor(TouchSensor, { activationConstraint: { delay: 180, tolerance: 8 } }),   // cham giu ⠿ roi keo
    useSensor(KeyboardSensor, { coordinateGetter: sortableKeyboardCoordinates }),
  );
  const [xac_nhan, datXacNhan] = useState(null);         // phuong an khi them diem vuot ngan sach / kin gio
  useEffect(() => datXacNhan(null), [lich]);
  const ban = ban_ngoai || !!dang;
  const bao_ = bao || (() => {});
  // moi lan goi "them" deu qua day: may chu tra xac_nhan -> mo hop chon phuong an thay vi bao loi / tu vuot
  const [cho_them, datChoThem] = useState(false);       // may chu dang thu cac cach xep (co the ~30 giay)
  const onHanhDong = onHanhDongGoc && (async (loai, ma, i_ngay, them) => {
    const hen = loai === "them" && !them?.chon ? setTimeout(() => datChoThem(true), 1200) : null;
    try {
      const r = await onHanhDongGoc(loai, ma, i_ngay, them);
      if (r?.xac_nhan) datXacNhan({ ...r.xac_nhan, i_ngay });
      return r;
    } finally {
      if (hen) clearTimeout(hen);
      datChoThem(false);
    }
  });
  const chonThem = async (chon) => {
    const x = xac_nhan;
    const r = await onHanhDong("them", x.ma, x.i_ngay, { chon });
    if (!r?.xac_nhan) datXacNhan(null);           // xong, hoac loi (vd phuong an het han) -> dong hop
  };
  if (!lich) return null;
  if (lich.loi) {
    return (
      <div className="hop-loi">
        <h3>{_t("Chưa lập được lịch trong ngân sách này")}</h3>
        <p>{lich.loi}</p>
        {onSuaNhanh && lich.goi_y_sua?.length > 0 ? (
          // SUA NHANH (27/11/2026): moi nut lap lai lich ngay voi mot phuong an DA KIEM vua ngan sach
          <div className="sua-nhanh">
            <b>{_t("Sửa nhanh bằng một lần bấm:")}</b>
            <div className="sua-nhanh-ds">
              {lich.goi_y_sua.map((g) => (
                <button key={g.kieu} className="nut nut-vien sua-nhanh-nut" disabled={ban} onClick={() => onSuaNhanh(g)}>
                  <span><BT e={{ ngan_sach: "💰", hang: "🏨", so_ngay: "📅" }[g.kieu] || "✏"} /> {g.nhan}</span>
                  {g.phu && <span className="nho">{g.phu}</span>}
                </button>
              ))}
            </div>
          </div>
        ) : lich.goi_y?.length > 0 && <p>Các lựa chọn vừa ngân sách: {lich.goi_y.join("; ")}.</p>}
        {onLamMoi && (
          <button className="nut nut-trong" onClick={onLamMoi}>
            {bt(_t("✏️ Sửa ngân sách / số ngày"))}
          </button>
        )}
      </div>
    );
  }
  const n = lich.ngay[Math.min(ngay, lich.ngay.length - 1)];
  const nut_dang_di = onLapLai && (
    <button className={`nut nut-nho ${dang_di ? "nut-chinh" : "nut-vien"}`} onClick={() => datDangDi(!dang_di)}
            aria-pressed={dang_di}>
      <BT e="🧭" /> {dang_di ? "Đang đi – tắt" : "Tôi đang đi chuyến này"}
    </button>
  );
  const ti_le = Math.round((lich.tong / lich.ngan_sach) * 100);

  async function hoanTac() {
    datDang("hoan_tac");
    try {
      const r = await api.hoanTac(so_thich);
      onDoiLich(r.lich);
      bao_(r.thong_bao);
    } catch (e) {
      bao_(e.message, "loi");
    } finally {
      datDang("");
    }
  }
  const dsNgay = () => lich.ngay.map((x) => x.muc.filter((m) => m.loai_nut === "dia_danh").map((m) => m.ma));
  const cungVung = (a, b) => lich.tuyen.length < 2 || lich.ngay[a]?.vung === lich.ngay[b]?.vung;
  async function datLai(ma, tu, den, vt) {
    const a = dsNgay();
    const i = a[tu]?.indexOf(ma);
    if (i == null || i < 0 || !a[den] || !cungVung(tu, den)) return;
    a[tu].splice(i, 1);
    if (vt == null || vt > a[den].length) a[den].push(ma);
    else a[den].splice(Math.max(0, vt), 0, ma);
    if (JSON.stringify(a) === JSON.stringify(dsNgay())) return;
    datDang("sap_xep");
    try {
      const r = await api.sapXep(a, so_thich);
      onDoiLich(r.lich);
      bao_(r.thong_bao);
    } catch (e) {
      bao_(e.message, "loi");
    } finally {
      datDang("");
    }
  }
  const keo = onDoiLich ? {
    ngay_khac: lich.ngay.map((_, j) => j).filter((j) => j !== n.so - 1 && cungVung(n.so - 1, j)),
    coThe: (i_ngay) => !!dang_keo && i_ngay !== dang_keo.i_ngay && cungVung(dang_keo.i_ngay, i_ngay),
    lenh: (ma, i_ngay, l) => {
      const i = dsNgay()[i_ngay].indexOf(ma);
      if (l === "len") datLai(ma, i_ngay, i_ngay, i - 1);
      else if (l === "xuong") datLai(ma, i_ngay, i_ngay, i + 1);
      else if (l.startsWith("ngay:")) datLai(ma, i_ngay, Number(l.slice(5)), null);
    },
  } : null;
  const maCua = (id) => Number(String(id).split(":")[1]);
  function ketThucKeo({ active, over }) {
    const k = dang_keo;
    datDangKeo(null);
    if (!k || !over || !active) return;
    const id = String(over.id);
    if (id.startsWith("tab:")) {
      datLai(k.ma, k.i_ngay, maCua(id), null);
      return;
    }
    if (id.startsWith("dd:")) {
      const den = dsNgay()[k.i_ngay].indexOf(maCua(id));
      if (den >= 0) datLai(k.ma, k.i_ngay, k.i_ngay, den);
    }
  }
  const ten_ma = (id) => lich.ngay.flatMap((x) => x.muc).find((m) => `dd:${m.ma}` === String(id))?.ten || "";
  const thong_bao_keo = {
    onDragStart: ({ active }) => `${_t("Đã cầm")} ${ten_ma(active.id)}.`,
    onDragOver: ({ over }) => (!over ? "" : String(over.id).startsWith("tab:")
      ? `${_t("Thả để chuyển sang ngày")} ${maCua(over.id) + 1}.` : `${_t("Thả để đặt vào chỗ của")} ${ten_ma(over.id)}.`),
    onDragEnd: ({ over }) => (over ? _t("Đã thả – đang sắp lại lịch.") : _t("Đã thả ngoài danh sách – không đổi.")),
    onDragCancel: () => _t("Đã hủy kéo."),
  };
  return (
    <div className="lich">
      <BanIn lich={lich} />
      <GoiYGhep g={lich.goi_y_ghep} ban={ban} onGhep={onGhep} />
      <div className={"lich-tom-tat" + (lich.tuyen.some((t) => t.anh) ? " co-bia" : "")}>
        <BiaLich lich={lich} anh={lich.tuyen.find((t) => t.anh)?.anh} />
        <div className="the-so">
          <div>
            <span className="nho">{_t("Ngân sách")}</span>
            <b>{tien(lich.ngan_sach)}</b>
            <NgoaiTe vnd={lich.ngan_sach} />
          </div>
          <div>
            <span className="nho">{_t("Dự kiến chi")}</span>
            <b>{tien(lich.tong)}</b>
            <NgoaiTe vnd={lich.tong} />
          </div>
          <div>
            {/* vuot ngan sach chi xay ra khi nguoi dung CHU DONG them diem xa / dat (sua lich "them X") */}
            <span className="nho">{lich.con_du < 0 ? _t("Vượt ngân sách") : _t("Còn dư")}</span>
            <b className={lich.con_du < 0 ? "chu-vuot" : "xanh"}>{tien(Math.abs(lich.con_du))}</b>
          </div>
        </div>
        <div className="thanh-ngan-sach" aria-label={`Dùng ${ti_le}% ngân sách`}>
          <div style={{ width: `${Math.min(100, ti_le)}%` }} />
        </div>
        <p className={lich.con_du < 0 ? "dam-bao vuot" : "dam-bao"}>
          {lich.con_du < 0
            ? bt(`⚠️ ${_t("Vượt ngân sách vì bạn chủ động thêm điểm")} ${(lich.vuot_ngan_sach?.diem || []).join(", ")}: ${_t("dự kiến dùng")} ${ti_le}%`)
            : <><BT e="✅" /> Không vượt ngân sách: dự kiến dùng {ti_le}%, đã giữ {tien(lich.du_phong)} dự phòng</>}
          {Object.keys(lich.tranh_an_toan || {}).length > 0 &&
            ` · đã tránh ${Object.keys(lich.tranh_an_toan).length} điểm vì thời tiết / an toàn`}
        </p>
      </div>


      {/* diem ban yeu cau ma khong xep duoc: 1 thong bao + ly do tung ngay (truoc: lap lai o moi ngay) */}
      {lich.khong_xep?.map((x) => (
        <div key={x.ten} className="hop-tt canh khong-xep" role="status">
          <BT e="⚠" /> {_t("Không xếp được")} <b>{x.ten}</b> {_t("vào lịch")}.
          {x.ly_do && <> {_t("Lý do")} – {x.ly_do}.</>}
          <span className="nho"> {_t("Thử: thêm ngày, đổi phương tiện (xe máy / xe riêng), bỏ bớt điểm khác hoặc hỏi trợ lý “thêm")} {x.ten}”.</span>
        </div>
      ))}
      {/* LE HOI & SU KIEN TRONG CHUYEN (03/12/2026, le_hoi.py): le hoi am / duong lich, su kien nam 2026 co nguon */}
      {lich.le_hoi?.length > 0 && (
        <details className="hop-tt hop-le-hoi" open>
          <summary><BT e="🎉" /> {_t("Lễ hội, sự kiện trong chuyến")} ({lich.le_hoi.length})</summary>
          <ul>
            {lich.le_hoi.map((x) => (
              <li key={x.ten}>
                <b>{x.ten}</b>, {x.ngay.join(", ")}{x.am?.length ? ` (${x.am[0]})` : ""}
                {x.dia_diem && !x.toan_quoc ? `, ${x.dia_diem}` : ""}. {x.mo_ta}.
                {x.ghi_chu && <span className="nho"> {x.ghi_chu}.</span>}
                {" "}<a className="nho" href={x.nguon} target="_blank" rel="noopener noreferrer">{_t("xem nguồn")}</a>
                {/* le hoi gan 1 diem app -> xep diem do vao dung ngay le hoi (hanh dong "them" san co) */}
                {x.ma != null && x.xep?.length > 0 && (
                  <div className="le-hoi-xep">
                    {x.xep.map((y) => y.da_co ? (
                      <span key={y.i_ngay} className="nho">{_t("Ngày")} {y.i_ngay + 1} ({y.ngay}) {_t("đã có")} {x.ten_diem}.</span>
                    ) : onHanhDong && (
                      <button key={y.i_ngay} className="nut nut-nho nut-vien" disabled={ban}
                        onClick={() => onHanhDong("them_ngay", x.ma, y.i_ngay)}>
                        <BT e="➕" /> {_t("Xếp")} {x.ten_diem} {_t("vào ngày")} {y.i_ngay + 1} ({y.ngay})
                      </button>
                    ))}
                  </div>
                )}
              </li>
            ))}
          </ul>
        </details>
      )}
      {/* QUA DAC SAN MANG VE (03/12/2026): mon qua + noi mua + gia tham khao theo vung cua chuyen (co nguon) */}
      {lich.qua_dac_san?.length > 0 && (
        <details className="hop-tt hop-qua">
          <summary><BT e="🛍" /> {_t("Quà đặc sản mang về")}</summary>
          {lich.qua_dac_san.map((v) => (
            <div key={v.vung}>
              {lich.qua_dac_san.length > 1 && <b>{v.ten_vung}</b>}
              <ul>
                {v.mon.map((m) => (
                  <li key={m.ten}>
                    <b>{m.ten}</b>: {m.mo_ta}.
                    {m.gia && <> {_t("Giá tham khảo")} {m.gia}.</>}
                    {" "}{_t("Mua ở")} {m.mua_o}.
                    {" "}<a className="nho" href={m.nguon} target="_blank" rel="noopener noreferrer">{_t("xem nguồn")}</a>
                  </li>
                ))}
              </ul>
            </div>
          ))}
          <p className="nho">{_t("Giá lấy từ bài cẩm nang du lịch, có thể đã thay đổi.")}</p>
        </details>
      )}
      {/* GIAO DIEN GON (23/11/2026): MOT muc "Lưu ý cho chuyến đi" thu gon gom canh bao thoi tiet / su kien / di lai,
          thang nen di, muc hop so thich, ghi chu it di chuyen (truoc: 4 khoi rieng truoc khi thay lich) */}
      {(lich.canh_bao?.length > 0 || lich.tuyen?.[0]?.ma) && (
        <details className="hop-tt hop-luu-y" open={mo_ly} onToggle={(e) => datMoLy(e.currentTarget.open)}>
          <summary>
            <span><BT e="ℹ" /> {_t("Lưu ý cho chuyến đi")}{lich.canh_bao?.length > 0 ? ` (${lich.canh_bao.length})` : ""}</span>
            {!mo_ly && lich.canh_bao?.length > 0 && <span className="mot-dong nho">{lich.canh_bao[0]}</span>}
          </summary>
          {lich.canh_bao?.length > 0 && (
            <ul>
              {lich.canh_bao.map((c, i) => (
                <li key={i}>{c}</li>
              ))}
            </ul>
          )}
          {lich.it_di_chuyen && <p className="nho"><BT e="🧭" /> {lich.it_di_chuyen.ly_do}</p>}
          {lich.hop_so_thich && lich.hop_so_thich.tong > 0 && (
            <p className="nho">
              ⭐ {lich.hop_so_thich.so}/{lich.hop_so_thich.tong} điểm hợp sở thích bạn chọn; các điểm còn lại được thêm vì
              hay được đi cùng, gần đường hoặc vừa giờ / ngân sách.
            </p>
          )}
          {lich.tuyen?.[0]?.ma && (
            <ThangNenDi vung={lich.tuyen[0].ma} thang_chon={Number(String(lich.ngay_bat_dau || "").slice(5, 7)) || null} />
          )}
        </details>
      )}

      <DndContext sensors={cam_bien} collisionDetection={vaCham}
                  accessibility={{ announcements: thong_bao_keo, screenReaderInstructions: { draggable:
                    _t("Nhấn Space để cầm điểm, dùng phím mũi tên để chọn chỗ, Space để thả, Esc để hủy.") } }}
                  onDragStart={({ active }) => datDangKeo({ ma: maCua(active.id), i_ngay: active.data.current?.i_ngay ?? n.so - 1 })}
                  onDragCancel={() => datDangKeo(null)} onDragEnd={ketThucKeo}>
      <div className="the-ngay" role="tablist">
        {lich.ngay.map((x, i) => (
          <TabNgay key={i} i={i} x={x} dang_mo={i === ngay} onChon={() => datNgay(i)} tha_duoc={!!keo && keo.coThe(i)}
                   phu={`${x.thu}${lich.tuyen.length > 1 ? ` · ${x.ten_vung}` : ""}`} />
        ))}
      </div>
      <ThongBaoVung tuyen={lich.tuyen} />
      <div className="hang-nut dau-lich">
        {/* GIAO DIEN GON: che do phu (dang di / lich tuan / ban do ca chuyen) vao menu ⋯; che do dang bat thi hien nut tat */}
        {dang_di && nut_dang_di}
        {xem_tuan && <button className="nut nut-nho nut-chinh" onClick={() => datXemTuan(false)} aria-pressed>
          <BT e="📅" /> {_t("Dạng lịch tuần")} <BT e="✕" /></button>}
        {xem_bd && <button className="nut nut-nho nut-chinh" onClick={() => datXemBd(false)} aria-pressed>
          <BT e="🗺" /> {_t("Bản đồ cả chuyến")} <BT e="✕" /></button>}
        {onDoiLich && lich.so_hoan_tac > 0 && (
          <button className="nut nut-nho nut-vien" disabled={ban} onClick={hoanTac}
                  title={lich.hoan_tac ? `${_t("Hoàn tác")}: ${lich.hoan_tac}` : _t("Hoàn tác")}>
            <BT e="↩" /> {_t("Hoàn tác")}{lich.hoan_tac ? <span className="nho"> ({lich.hoan_tac})</span> : null}
          </button>
        )}
        {(
          <details className="dd-them lich-xem-them" ref={menu_xem}>
            <summary className="nut nut-nho nut-vien">⋯ {_t("Xem thêm")}</summary>
            <div className="menu-xo" role="menu">
              {onLapLai && !dang_di && <button role="menuitem" onClick={() => dongMenu(() => datDangDi(true))}>
                <BT e="🧭" /> {_t("Tôi đang đi chuyến này")}</button>}
              {!xem_tuan && <button role="menuitem" onClick={() => dongMenu(() => datXemTuan(true))}>
                <BT e="📅" /> {_t("Dạng lịch tuần")}</button>}
              {!xem_bd && <button role="menuitem" onClick={() => dongMenu(() => datXemBd(true))}>
                <BT e="🗺" /> {_t("Bản đồ cả chuyến")}</button>}
              <button role="menuitem" onClick={() => dongMenu(() => chayHuongDan("lich", { ep: true }))}>
                <BT e="❓" /> {_t("Hướng dẫn dùng lịch")}</button>
            </div>
          </details>
        )}
        {dang &&<span className="nho dang-cho" role="status"><BT e="⏳" /> {dang === "sap_xep" ? _t("Đang sắp lại lịch…") : _t("Đang hoàn tác…")}</span>}
        <details className="lich-cong-cu">
          <summary>{bt(_t("🛠️ Chỉnh lịch & giải thích"))}</summary>
          <div className="lich-cong-cu-than">
            {onDoiLich && <SuaBangCau onDoiLich={onDoiLich} bao={bao} />}
            <AiGiupGi key={`ai-${lich.tong}-${lich.so_dia_danh}`} bao={bao || (() => {})} />
            <ViSao tuyen={lich.tuyen} ban={ban} bao={bao || (() => {})} onThem={(ma) => onHanhDong("them", ma, 0)} />
          </div>
        </details>
      </div>
      {xem_bd && (
        <Suspense fallback={<div className="khung-cho" style={{ height: 320 }} />}>
          <BanDoChuyen lich={lich} />
        </Suspense>
      )}
      {xem_tuan && (
        <Suspense fallback={<div className="khung-cho" style={{ height: 320 }} />}>
          <LichTuan lich={lich} onChon={(i, ma) => {
            datNgay(i);
            if (ma != null) ct_lich?.moChiTiet(ma);
          }} />
        </Suspense>
      )}
      {dang_di && (
        <DangDi n={n} ban={ban} xong={xong} vung={n.vung || lich.tuyen[0]?.ma} onLapLai={(gio, ly_do) => onLapLai(n.so - 1, gio, [...xong], ly_do)} />
      )}
      <Ngay n={n} ngay_bd={lich.ngay_bat_dau} ban={ban} onHanhDong={onHanhDong} dang_di={dang_di} xong={xong}
            vung={lich.tuyen[0]?.ma} bao={bao} keo={keo} phuong_tien={lich.phuong_tien} hang_ks={lich.hang_ks}
            onXong={(ma) => datXong((s) => { const t = new Set(s); t.has(ma) ? t.delete(ma) : t.add(ma); return t; })} />
      </DndContext>

      {(lich.goi_y_them?.length > 0 || lich.goi_y_rieng?.length > 0) && (
        <details className="lich-them-diem">
          <summary>{bt(_t("➕ Thêm điểm vào lịch"))} <span className="nho">
            ({(lich.goi_y_them?.length || 0) + (lich.goi_y_rieng?.length || 0)} {_t("gợi ý")})</span></summary>
      {lich.goi_y_them?.length > 0 && (
        <section className="ke">
          <div className="ke-dau">
            <h2>{boBieuTuong(_t("➕ Gợi ý thêm cho lịch này"))}</h2>
            <p className="nho">người đến các điểm trong lịch của bạn cũng hay ghé những nơi này – app tự sắp lại giờ; nếu
              vượt ngân sách sẽ hỏi bạn chọn cách xếp</p>
          </div>
          <div className="luoi luoi-4">
            {lich.goi_y_them.map((d) => (
              <TheDiaDiem key={d.ma} d={d} nut="them" onChon={() => onHanhDong("them", d.ma, 0)} />
            ))}
          </div>
        </section>
      )}

      {lich.goi_y_rieng?.length > 0 && (
        <section className="hop-rieng">
          <h3>{boBieuTuong(_t("🎯 Gợi ý riêng cho bạn"))}</h3>
          {lich.gu && <p className="nho">App hiểu là bạn {lich.gu}.</p>}
          {lich.goi_y_rieng.map((x) => (
            <div key={x.ma} className="dong-rieng">
              <div>
                <b>{x.ten}</b>
                <span className="nho"> · {x.ly_do} · {x.nhom} · ~{x.phut} phút · {x.tien > 0 ? `vé ~${tien(x.tien)}` : "miễn phí"}</span>
              </div>
              <button className="nut nut-nho nut-vien" disabled={ban} onClick={() => onHanhDong("them", x.ma, 0)}>
                {bt(_t("➕ Thêm"))}
              </button>
            </div>
          ))}
        </section>
      )}
        </details>
      )}

      <section className="hop-chi-phi">
        <button className="dau-gap" onClick={() => datMoCp(!mo_cp)} aria-expanded={mo_cp}>
          {bt(_t("💰 Chi tiết chi phí"))} <span>{mo_cp ? "▲" : "▼"}</span>
        </button>
        {mo_cp && (
          <div>
            <ThanhPhanDoan phan={phanTuChiPhi(lich.chi_phi)} tong={lich.ngan_sach} />
            <p className="nho bd-chu-thich">
              {_t("Thanh trên: các khoản so với ngân sách")} {tien(lich.ngan_sach)} – {_t("màu như ô màu ở từng dòng, phần trống là tiền còn dư.")}
            </p>
            <table className="bang">
              <thead>
                <tr>
                  <th>{_t("Khoản")}</th>
                  <th>{_t("Cách tính")}</th>
                  <th className="phai">{_t("Số tiền")}</th>
                </tr>
              </thead>
              <tbody>
                {lich.chi_phi.map((d) => (
                  <tr key={d.khoan}>
                    <td><span className="cham-mau" style={{ background: MAU_NHOM[nhomKhoan(d.khoan)] }} />{d.khoan}</td>
                    <td className="nho">{d.cach}</td>
                    <td className="phai">{tien(d.tien)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
            {lich.gia_uoc_luong > 0 && (
              <p className="nho">
                {lich.gia_uoc_luong}/{lich.so_dia_danh} điểm chưa có nguồn giá vé được tính mức cao để không thiếu tiền.
              </p>
            )}
            <p className="tv-tu-lich">
              <button className="nut nut-nho nut-vien" onClick={() => moTimVe({
                tu: lich.noi_di || "", den: lich.tuyen?.[0]?.ma || "", ngay: lich.ngay_bat_dau || "", so_nguoi: lich.so_nguoi,
                ngay_ve: lich.noi_di && lich.ngay_bat_dau ? congNgay(lich.ngay_bat_dau, (lich.so_ngay || 1) - 1) : "" })}>
                <BT e="🎫" /> {_t("Tìm vé xe, tàu, máy bay cho chuyến này")}
              </button>
              {lich.noi_di && lich.tuyen?.length > 1 && <span className="nho"> {_t("(chiều về tính từ vùng đầu tiên; đổi điểm đi ở hộp tìm vé nếu cần)")}</span>}
            </p>
            {lich.ngay.length >= 2 && (
              <Suspense fallback={<div className="khung-cho" style={{ height: 190 }} />}>
                <BieuDoCot ten={_t("Vé tham quan + đi lại trong ngày")}
                           ds={lich.ngay.map((n) => ({ nhan: `${_t("Ngày")} ${n.so}`, gia_tri: Math.round(n.chi_phi || 0) }))} />
              </Suspense>
            )}
            <details className="qd-gap">
              <summary><BT e="💱" /> {_t("Quy đổi sang ngoại tệ")}</summary>
              <QuyDoiTien goi_y={lich.tong} />
            </details>
            <DauChanCarbon c={lich.carbon} />
          </div>
        )}
      </section>
      {lich.khach_san?.length > 0 && <ChoO ds_vung={lich.khach_san} />}

      <section className="hop-cuoi">
        <div className="xuat">
          <NutLuu lich={lich} id_luu={id_luu} phien_ban={phien_ban} onDaLuu={onDaLuu} onTaiBanMoi={onTaiBanMoi} bao={bao} />
          <details className="menu-tai">
            <summary className="nut nut-vien">{bt(_t("⬇️ Tải về / In"))}</summary>
            <div className="menu-xo">
              <a href={api.linkXuat("ics")}>{bt(_t("📅 Thêm vào lịch điện thoại"))}</a>
              <a href={api.linkXuat("md")}>{bt(_t("📝 Tải về để chia sẻ"))}</a>
              <a href={api.linkXuat("gpx")} title={_t("Mở bằng Organic Maps, OsmAnd… để dẫn đường khi không có mạng")}>
                {bt(_t("🧭 GPX cho bản đồ ngoại tuyến (Organic Maps, OsmAnd)"))}</a>
              <a href={api.linkXuat("kml")} title={_t("Nhập vào Google My Maps / Google Earth")}>{bt(_t("🌍 KML cho Google My Maps"))}</a>
              <button onClick={() => window.print()}>{bt(_t("🖨️ In / Lưu PDF"))}</button>
              <button onClick={async () => {
                try {
                  const { xuatAnhLichTrinh } = await import("./AnhLichTrinh.jsx");
                  const kq = await xuatAnhLichTrinh(lich, link_chia_se);
                  if (kq === "tai") bao_(_t("Đã tải ảnh lịch trình – gửi qua Zalo / Facebook như ảnh thường."));
                } catch (e) {
                  bao_(e.message || _t("Không tạo được ảnh"), "loi");
                }
              }}>{bt(_t("🖼️ Ảnh lịch trình (gửi Zalo / Facebook)"))}</button>
            </div>
          </details>
        </div>
        {!lich.da_chot ? (
          <button className="nut nut-chinh" onClick={() => onChot(null)}>
            {bt(_t("✅ Tôi chọn lịch trình này"))}
          </button>
        ) : (
          <div className="da-chot">
            <span>{_t("Bạn đã chọn lịch trình này – chấm mấy sao?")}</span>
            <Sao gia_tri={lich.sao} onChon={(s) => onChot(s)} />
          </div>
        )}
      </section>
      <p className="nho chu-thich">
        Giá vé, giờ mở cửa, chi phí ăn ở là thông tin tra cứu hoặc ước lượng (có ghi mức tin cậy) – hãy kiểm tra lại trước
        khi đi.
      </p>
      {xac_nhan && <HopThemDiem xn={xac_nhan} ban={ban} onChon={chonThem} onDong={() => datXacNhan(null)} />}
      {cho_them && !xac_nhan && (
        <HopThoai tieu_de={_t("Đang tìm cách xếp điểm mới")} rong={520} lop="them-diem">
          <p className="htd-cho" role="status">
            {_t("App thử vài cách xếp lại giờ, đi lại và chi phí cho cả chuyến – có thể mất nửa phút.")}
          </p>
        </HopThoai>
      )}
    </div>
  );
}
