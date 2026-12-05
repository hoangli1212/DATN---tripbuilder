// TRANG QUAN TRI (chi vai tro admin): tong quan, nguoi dung, bao loi dia diem, sua du lieu dia diem, nhat ky thao tac.
import { Suspense, lazy, useCallback, useEffect, useRef, useState } from "react";
import L from "leaflet";
import { qt } from "./api.js";
import { tien } from "./dinh_dang.js";
import { HopThoai, useTaiKhoan } from "./tai_khoan.jsx";
import { thoiGian } from "./TrangTaiKhoan.jsx";
import { BT, boBieuTuong, bt } from "./bieu_tuong.jsx";
import { TEN_CONG_CU } from "./TroLyAI.jsx";

const HanhViKhachHang = lazy(() => import("./QuanTriHanhVi.jsx"));   // Recharts: chi tai khi mo the

const LOAI_BAO = { gia: "Giá vé", gio: "Giờ mở cửa", vi_tri: "Vị trí", khong_ton_tai: "Không tồn tại", khac: "Khác" };
const TT_BAO = { cho: ["Đang chờ", "chip-xu"], da_sua: ["Đã sửa", "chip-hop"], bo_qua: ["Bỏ qua", "chip-tt"] };
const TT_DD = { hien: ["Đang dùng", "chip-hop"], an: ["Ẩn khỏi lịch tự xếp", "chip-xu"], loai_bo: ["Loại khỏi gợi ý", "chip-mua"] };
const TEN_TRUONG = { gia_ve: "Giá vé", mo_dong: "Giờ mở cửa", phut: "Thời lượng", an: "Ẩn khỏi lịch tự xếp",
  loai_bo: "Loại khỏi gợi ý", hien_lai: "Hiện lại" };
const HANH_DONG = { sua_nguoi_dung: "Sửa người dùng", dat_lai_mat_khau: "Đặt lại mật khẩu", xoa_nguoi_dung: "Xóa người dùng",
  xu_ly_bao_loi: "Xử lý báo lỗi", an_danh_gia: "Ẩn đánh giá", hien_danh_gia: "Hiện đánh giá", xoa_danh_gia: "Xóa đánh giá", sua_dia_diem: "Sửa địa điểm", huy_sua_dia_diem: "Hủy sửa địa điểm", them_gia_mua: "Thêm giá theo mùa", huy_gia_mua: "Hủy giá theo mùa", them_thong_bao: "Đăng thông báo", go_thong_bao: "Gỡ thông báo", sua_chi_phi: "Sửa chi phí vùng", huy_sua_chi_phi: "Hủy sửa chi phí vùng", xuat_du_lieu: "Xuất dữ liệu",
  them_dia_diem: "Thêm địa điểm", go_dia_diem: "Gỡ địa điểm đã thêm", nap_lai_du_lieu: "Nạp lại dữ liệu",
  bo_qua_nghi_van: "Đánh dấu không phải lỗi", sao_luu: "Sao lưu", tai_sao_luu: "Tải bản sao lưu", khoi_phuc: "Khôi phục sao lưu",
  them_chuyen_lien_vung: "Thêm chuyến liên vùng", go_chuyen_lien_vung: "Gỡ chuyến liên vùng" };

const LOAI_NGAY = { tat_ca: "Mọi ngày", ngay_thuong: "Ngày thường (T2–T6)", cuoi_tuan: "Cuối tuần (T7, CN)",
  le: "Ngày lễ, Tết" };
const TT_GIA = { chua_co_nguon: ["Chưa có nguồn (ước lượng)", "chip-mua"], qua_han: ["Quá hạn kiểm tra", "chip-xu"],
  con_han: ["Còn hạn", "chip-hop"], khong_ban_ve: ["Không bán vé", "chip-tt"] };
const ngayVN = (s) => (s ? `${s.slice(8, 10)}/${s.slice(5, 7)}/${s.slice(0, 4)}` : "–");
const homNay = () => {
  const d = new Date();
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
};

// ---------------------------------------------------------------- gia ve theo mua / ngay (trong hop sua dia diem)
function GiaTheoMua({ vung, ten, bao, onXong }) {
  const nam = new Date().getFullYear();
  const trong = { tu_ngay: `${nam}-01-01`, den_ngay: `${nam}-12-31`, loai_ngay: "tat_ca", gia: "", gia_tre: "", gia_qt: "",
    nguon: "", ghi_chu: "", ngay_kiem_tra: homNay() };
  const [ds, datDs] = useState(null);
  const [f, datF] = useState(trong);
  const [ban, datBan] = useState(false);
  const tai = useCallback(() => qt.giaMua({ vung, ten }).then((r) => datDs(r.ds)).catch((e) => bao(e.message, "loi")),
    [vung, ten, bao]);
  useEffect(() => {
    tai();
  }, [tai]);
  const o = (k) => ({ value: f[k], onChange: (e) => datF({ ...f, [k]: e.target.value }) });
  async function them(e) {
    e.preventDefault();
    datBan(true);
    try {
      const so = (x) => (x === "" ? null : +x);
      await qt.themGiaMua({ vung, ten, ...f, gia: +f.gia, gia_tre: so(f.gia_tre), gia_qt: so(f.gia_qt) });
      bao("Đã thêm giá – lịch lập sau dùng giá này cho ngày đi trong khoảng");
      datF({ ...trong, nguon: f.nguon });
      await tai();
      onXong && onXong();
    } catch (e2) {
      bao(e2.message, "loi");
    } finally {
      datBan(false);
    }
  }
  async function huy(id) {
    try {
      await qt.huyGiaMua(id);
      bao("Đã hủy dòng giá");
      await tai();
      onXong && onXong();
    } catch (e) {
      bao(e.message, "loi");
    }
  }
  const hn = homNay();
  return (
    <div>
      <h4>Giá theo mùa / ngày lễ / cuối tuần</h4>
      <p className="nho">
        Áp theo <b>ngày đi thật</b> của chuyến (người dùng chọn ngày bắt đầu). Nhiều dòng cùng khớp → ưu tiên khoảng ngày ngắn
        hơn (đợt lễ, cao điểm nhập riêng), rồi ngày lễ, rồi cuối tuần / ngày thường. Ngày không khớp dòng nào → giá vé cơ bản ở trên. Ngày lễ = 1/1, Tết
        (30 tháng Chạp – mùng 5), Giỗ Tổ 10/3 âm lịch, 30/4, 1/5, 1–2/9; ngày nghỉ bù theo năm thì nhập bằng khoảng ngày.
      </p>
      {ds && ds.length > 0 && (
        <ul className="ds-sua">
          {ds.map((g) => (
            <li key={g.id}>
              <b>{ngayVN(g.tu_ngay)} – {ngayVN(g.den_ngay)}</b> · {LOAI_NGAY[g.loai_ngay]}: {tien(g.gia)}
              {g.gia_tre != null ? ` · trẻ em ${tien(g.gia_tre)}` : ""}{g.gia_qt != null ? ` · quốc tế ${tien(g.gia_qt)}` : ""}
              {g.den_ngay < hn && <span className="chip chip-xu"> đã hết hạn</span>}
              <span className="nho"> · nguồn: {g.nguon} · kiểm tra {ngayVN(g.ngay_kiem_tra)} · {g.email_qt}</span>
              <button className="nut nut-nho nut-trong" onClick={() => huy(g.id)}>Hủy</button>
            </li>
          ))}
        </ul>
      )}
      <form className="luoi-sua" onSubmit={them}>
        <label className="o-nhap"><span>Từ ngày</span><input type="date" required {...o("tu_ngay")} /></label>
        <label className="o-nhap"><span>Đến ngày</span><input type="date" required {...o("den_ngay")} /></label>
        <label className="o-nhap"><span>Loại ngày</span>
          <select {...o("loai_ngay")}>{Object.entries(LOAI_NGAY).map(([k, t]) => <option key={k} value={k}>{t}</option>)}</select>
        </label>
        <label className="o-nhap"><span>Giá người lớn (đ)</span><input type="number" min={0} step={1000} required {...o("gia")} /></label>
        <label className="o-nhap"><span>Giá trẻ em (đ, trống = như người lớn)</span><input type="number" min={0} step={1000} {...o("gia_tre")} /></label>
        <label className="o-nhap"><span>Giá khách quốc tế (đ, trống = như trên)</span><input type="number" min={0} step={1000} {...o("gia_qt")} /></label>
        <label className="o-nhap"><span>Nguồn (bắt buộc)</span><input required minLength={4} maxLength={500} placeholder="URL bảng giá, ảnh bảng giá tại cổng…" {...o("nguon")} /></label>
        <label className="o-nhap"><span>Ngày kiểm tra nguồn</span><input type="date" required {...o("ngay_kiem_tra")} /></label>
        <label className="o-nhap"><span>Ghi chú</span><input maxLength={300} {...o("ghi_chu")} /></label>
        <div><button className="nut nut-nho nut-chinh" disabled={ban}>Thêm dòng giá</button></div>
      </form>
    </div>
  );
}

// ---------------------------------------------------------------- gia ve can kiem tra lai
function GiaVe({ bao, ds_vung, vung_ten }) {
  const [loc, datLoc] = useState({ vung: "", trang_thai: "uoc_luong_co_gia", han_ngay: 180, trang: 1 });
  const [d, datD] = useState(null);
  const [sua, datSua] = useState(null);
  const tai = useCallback(() => qt.giaCanKiemTra(loc).then(datD).catch((e) => bao(e.message, "loi")), [loc, bao]);
  useEffect(() => {
    tai();
  }, [tai]);
  const dem = d?.dem || {};
  return (
    <div>
      <p className="nho">
        Danh sách chỉ <b>đánh dấu</b> giá cần xem lại – không tự sửa. Ngày kiểm tra lấy từ nguồn đã ghi (tra web, đối chiếu
        trang chính thức), chỉnh sửa của quản trị viên và bảng giá theo mùa. Kiểm tra trang nguồn có đổi giá:
        <code> python xu_ly/kiem_tra_gia_cu.py --tai-lai</code>.
      </p>
      <div className="luoi-so">
        {[["uoc_luong_co_gia", "Giá ước lượng > 0 đ (ưu tiên)"], ["chua_co_nguon", "Giá chưa có nguồn (cả 0 đ)"], ["qua_han", `Quá ${loc.han_ngay} ngày chưa kiểm tra`],
          ["gia_mua_het_han", "Giá theo mùa đã hết hạn"], ["con_han", "Còn hạn"]].map(([k, t]) => (
          <button key={k} className="o-so-nut" onClick={() => datLoc({ ...loc, trang_thai: k, trang: 1 })}>
            <OSo nhan={t} so={dem[k] ?? 0} nhan_manh={loc.trang_thai === k} />
          </button>
        ))}
      </div>
      <div className="thanh-loc">
        <select value={loc.vung} onChange={(e) => datLoc({ ...loc, vung: e.target.value, trang: 1 })} aria-label="Vùng">
          <option value="">Mọi vùng</option>
          {ds_vung.map((v) => <option key={v.ma} value={v.ma}>{v.ten}</option>)}
        </select>
        <select value={loc.han_ngay} onChange={(e) => datLoc({ ...loc, han_ngay: +e.target.value, trang: 1 })} aria-label="Hạn">
          {[90, 180, 365].map((n) => <option key={n} value={n}>Hạn kiểm tra {n} ngày</option>)}
        </select>
      </div>
      {!d ? <div className="the khung-cho" style={{ height: 200 }} /> : (
        <>
          <div className="bang-cuon">
            <table className="bang">
              <thead>
                <tr><th>Địa điểm</th><th>Vùng</th><th>Giá hiện tại</th><th>Kiểm tra gần nhất</th><th>Trạng thái</th><th></th></tr>
              </thead>
              <tbody>
                {d.ds.map((x) => (
                  <tr key={x.ma}>
                    <td><b>{x.ten}</b><br /><span className="nho">{x.nhom} · {x.pho_bien} lượt tour / ảnh</span></td>
                    <td className="nho">{vung_ten[x.vung] || x.vung}</td>
                    <td>{x.gia_ve ? tien(x.gia_ve) : "0 đ"}{x.gia_mua > 0 && <><br /><span className="nho">{x.gia_mua} dòng theo mùa</span></>}</td>
                    <td className="nho">{x.ngay_kiem_tra ? `${ngayVN(x.ngay_kiem_tra)} (${x.so_ngay} ngày)` : "–"}</td>
                    <td>
                      <span className={`chip ${TT_GIA[x.trang_thai][1]}`}>{TT_GIA[x.trang_thai][0]}</span>
                      {x.gia_mua_het_han && <><br /><span className="chip chip-xu">Giá theo mùa hết hạn</span></>}
                    </td>
                    <td><button className="nut nut-nho nut-mem" onClick={() => datSua(x)}>Sửa giá</button></td>
                  </tr>
                ))}
                {!d.ds.length && <tr><td colSpan={6} className="nho">Không có địa điểm nào.</td></tr>}
              </tbody>
            </table>
          </div>
          <PhanTrang {...d} onDoi={(t) => datLoc({ ...loc, trang: t })} />
        </>
      )}
      {sua && <HopSuaDiaDiem vung={sua.vung} ten={sua.ten} bao={bao} onDong={() => (datSua(null), tai())} />}
    </div>
  );
}

function PhanTrang({ tong, trang, moi_trang, onDoi }) {
  const so = Math.max(1, Math.ceil(tong / moi_trang));
  if (so <= 1) return null;
  return (
    <div className="phan-trang">
      <button className="nut nut-nho nut-vien" disabled={trang <= 1} onClick={() => onDoi(trang - 1)}>‹ Trước</button>
      <span className="nho">Trang {trang}/{so} · {tong} dòng</span>
      <button className="nut nut-nho nut-vien" disabled={trang >= so} onClick={() => onDoi(trang + 1)}>Sau ›</button>
    </div>
  );
}

function OSo({ nhan, so, phu, nhan_manh }) {
  return (
    <div className={`o-so ${nhan_manh ? "o-so-nhan" : ""}`}>
      <span className="nho">{nhan}</span>
      <b>{so ?? "–"}</b>
      {phu && <span className="nho">{phu}</span>}
    </div>
  );
}

// ---------------------------------------------------------------- tro ly AI (02/12/2026, tro_ly_so_lieu.py)
// token THAT Groq tra ve (chi luot goi tu may chu nay), bo nho cau tra loi, danh gia huu ich / chua dung
const soVN = (x) => (x ?? 0).toLocaleString("vi-VN");

function ThanhSo({ ds, max }) {
  return (
    <div className="thanh-ngang">
      {ds.map((x) => (
        <div key={x.nhan} className="thanh-dong">
          <span className="nho">{x.nhan}</span>
          <div className="thanh-nen"><div style={{ width: `${Math.min(100, (x.so / Math.max(1, max)) * 100)}%` }} /></div>
          <b>{soVN(x.so)}</b>
        </div>
      ))}
    </div>
  );
}

function TroLyQt({ t }) {
  if (!t) return null;
  if (t.loi) return <p className="loi-chu">{t.loi}</p>;
  const dg = t.danh_gia;
  const hn = t.hom_nay;
  const ngay = t.theo_ngay.map((x) => ({ nhan: x.ngay.slice(8, 10) + "/" + x.ngay.slice(5, 7), so: x.token }));
  return (
    <>
      <h3 className="qt-nhom">Trợ lý AI ({t.co_khoa
        ? (t.nha_cung_cap || []).map((x) => `${x.ten}, ${x.mo_hinh}${x.vai === "du_phong" ? " (dự phòng)" : ""}`).join("; ") || "đã cấu hình"
        : "chưa cấu hình TRO_LY_KEY"})</h3>
      <div className="luoi-so">
        <OSo nhan="Token 24 giờ qua" so={soVN(t.dung_24h)} nhan_manh={t.ty_le_24h >= 0.8}
             phu={`${Math.round(t.ty_le_24h * 100)}% hạn mức ${soVN(t.han_muc_ngay)} · còn ~${soVN(t.con_lai_24h)}`
               + (t.uoc_24h ? ` · ${t.uoc_24h} lượt ước lượng` : "")} />
        <OSo nhan="Câu hỏi hôm nay" so={soVN(hn.cau + hn.bo_nho)}
             phu={`${hn.bo_nho} trả lời từ bộ nhớ · ${hn.goi} lượt gọi mô hình`} />
        <OSo nhan="Token trung bình mỗi câu (7 ngày)" so={t.tb_token_moi_cau != null ? soVN(t.tb_token_moi_cau) : "–"}
             phu={t.tb_cong_cu_moi_luot != null ? `gửi ${String(t.tb_cong_cu_moi_luot).replace(".", ",")} / ${Object.keys(TEN_CONG_CU).length} công cụ mỗi lượt` : "chưa có lượt gọi"} />
        <OSo nhan="Trả lời từ bộ nhớ (7 ngày)" so={soVN(t.bo_nho.tra_7_ngay)}
             phu={`tiết kiệm ~${soVN(t.bo_nho.tiet_kiem_7_ngay)} token · đang giữ ${t.bo_nho.so_muc} câu`} />
        <OSo nhan="Đánh giá hữu ích (30 ngày)" so={dg.so ? `${Math.round(dg.ty_le_tot * 100)}%` : "–"}
             phu={dg.so ? `${dg.tot} hữu ích · ${dg.chua_tot} chưa đúng` : "chưa có lượt đánh giá"} />
        {t.phan_hoi && <OSo nhan="Phản hồi chờ xử lý" so={soVN(t.phan_hoi.cho)} nhan_manh={t.phan_hoi.cho > 0}
             phu={`bộ hồi quy ${t.phan_hoi.bo_quy} câu`} />}
      </div>
      <div className="luoi luoi-hv">
        <div className="the the-than">
          <h4>Token đã dùng theo ngày</h4>
          <ThanhSo ds={ngay} max={Math.max(t.han_muc_ngay, ...ngay.map((x) => x.so))} />
          <p className="nho">Thanh đầy = hạn mức {soVN(t.han_muc_ngay)} token. Hạn mức đặt bằng TRO_LY_HAN_MUC_NGAY (Groq tính theo cửa sổ trượt 24 giờ);
            số ở đây chỉ gồm lượt gọi từ máy chủ này.</p>
        </div>
        <div className="the the-than">
          <h4>Lý do “chưa đúng”</h4>
          {dg.ly_do.length ? <ThanhSo ds={dg.ly_do} max={Math.max(...dg.ly_do.map((x) => x.so))} />
            : <p className="nho">Chưa có lượt chọn lý do.</p>}
          {dg.cong_cu.length > 0 && (
            <p className="nho">Hữu ích theo công cụ: {dg.cong_cu.slice(0, 6).map((x) => `${x.ten === "khong_cong_cu"
              ? "không dùng công cụ" : TEN_CONG_CU[x.ten] || x.ten} ${x.tot}/${x.tot + x.chua_tot}`).join(" · ")}.</p>
          )}
        </div>
      </div>
    </>
  );
}

// ---------------------------------------------------------------- phan hoi tro ly AI (04/12/2026, tro_ly_phan_hoi.py)
// mau 👎 nguoi dung TU CHON gui -> quan tri dua vao bo cau hoi hoi quy (danh_gia_tro_ly.py chay lai) hoac bo qua
const LY_DO_TL = { sai_thong_tin: "Sai thông tin", khong_dung_y: "Không đúng ý", thieu: "Thiếu thông tin", khac: "Lý do khác" };

function MauPhanHoi({ x, ds_cc, onXong, bao }) {
  const [can, datCan] = useState(() => x.cong_cu.slice(0, 1));
  const [cam, datCam] = useState("");
  const [ghi, datGhi] = useState("");
  const [mo, datMo] = useState(false);
  async function lam(hanh_dong) {
    try {
      await qt.xuLyPhanHoiTroLy(x.id, { hanh_dong, cong_cu_can: can, ghi_chu: ghi,
        khong_duoc_chua: cam.split("\n").map((s) => s.trim()).filter(Boolean) });
      bao(hanh_dong === "quy" ? "Đã thêm vào bộ câu hỏi hồi quy" : "Đã bỏ qua phản hồi");
      onXong();
    } catch (e) {
      bao(e.message, "loi");
    }
  }
  return (
    <div className="the the-than tl-ph">
      <p className="nho">{thoiGian(x.ngay)}{x.ly_do ? `, ${LY_DO_TL[x.ly_do] || x.ly_do}` : ""}
        {x.cong_cu.length ? `, công cụ đã dùng: ${x.cong_cu.map((c) => TEN_CONG_CU[c] || c).join(", ")}` : ", không dùng công cụ"}</p>
      <p><b>Câu hỏi:</b> {x.cau}</p>
      <details><summary className="nho">Câu trả lời của trợ lý</summary><pre className="tl-ph-tl">{x.tra_loi}</pre></details>
      {x.trang_thai !== "cho" ? (
        <p className="nho">{x.trang_thai === "quy" ? `Đã đưa vào bộ hồi quy (${x.ma_quy})` : "Đã bỏ qua"}</p>
      ) : !mo ? (
        <div className="dd-nut">
          <button className="nut nut-nho nut-chinh" onClick={() => datMo(true)}>Đưa vào bộ hồi quy</button>
          <button className="nut nut-nho nut-mem" onClick={() => lam("bo_qua")}>Bỏ qua</button>
        </div>
      ) : (
        <div className="tl-ph-form">
          <fieldset>
            <legend className="nho">Công cụ bắt buộc phải gọi</legend>
            <div className="tl-ph-cc">
              {ds_cc.map((c) => (
                <label key={c} className="nho">
                  <input type="checkbox" checked={can.includes(c)}
                         onChange={(e) => datCan(e.target.checked ? [...can, c] : can.filter((y) => y !== c))} />
                  {TEN_CONG_CU[c] || c}
                </label>
              ))}
            </div>
          </fieldset>
          <label className="nho">Cụm không được xuất hiện trong câu trả lời (mỗi dòng một cụm, vd “Mộc Châu (Thanh Hóa)”)
            <textarea rows={2} value={cam} onChange={(e) => datCam(e.target.value)} />
          </label>
          <label className="nho">Ghi chú lỗi
            <input value={ghi} maxLength={300} onChange={(e) => datGhi(e.target.value)} />
          </label>
          <div className="dd-nut">
            <button className="nut nut-nho nut-chinh" onClick={() => lam("quy")}>Lưu vào bộ hồi quy</button>
            <button className="nut nut-nho nut-trong" onClick={() => datMo(false)}>Hủy</button>
          </div>
        </div>
      )}
    </div>
  );
}

function PhanHoiTroLy({ bao }) {
  const [tt, datTt] = useState("cho");
  const [d, datD] = useState(null);
  const tai = useCallback(() => qt.phanHoiTroLy(tt).then(datD).catch((e) => bao(e.message, "loi")), [tt, bao]);
  useEffect(() => {
    tai();
  }, [tai]);
  async function boQuy(ma) {
    if (!window.confirm(`Bỏ câu ${ma} khỏi bộ hồi quy?`)) return;
    try {
      await qt.boCauQuy(ma);
      bao("Đã bỏ câu hỏi khỏi bộ hồi quy");
      tai();
    } catch (e) {
      bao(e.message, "loi");
    }
  }
  return (
    <div>
      <p className="nho">Câu hỏi và câu trả lời người dùng tự chọn gửi khi bấm “Chưa đúng”. Câu có tên, số điện thoại hay email
        không được lưu. Đưa vào bộ hồi quy để lần đánh giá sau (danh_gia_tro_ly.py) kiểm lại lỗi này.</p>
      <div className="thanh-loc">
        <select value={tt} onChange={(e) => datTt(e.target.value)} aria-label="Trạng thái">
          <option value="cho">Chờ xử lý{d ? ` (${d.thong_ke.cho})` : ""}</option>
          <option value="quy">Đã đưa vào hồi quy</option>
          <option value="bo_qua">Đã bỏ qua</option>
          <option value="">Tất cả</option>
        </select>
      </div>
      {!d ? <div className="the khung-cho" style={{ height: 200 }} /> : (
        <>
          <div className="luoi-the-ph">
            {d.mau.map((x) => <MauPhanHoi key={x.id} x={x} ds_cc={d.cong_cu} onXong={tai} bao={bao} />)}
            {!d.mau.length && <p className="nho">Chưa có phản hồi nào ở trạng thái này.</p>}
          </div>
          <h3 className="qt-nhom">Bộ câu hỏi hồi quy ({d.bo_quy.length} câu)</h3>
          <div className="bang-cuon">
            <table className="bang">
              <thead><tr><th>Mã</th><th>Câu hỏi</th><th>Công cụ bắt buộc</th><th>Không được xuất hiện</th><th>Nguồn</th><th></th></tr></thead>
              <tbody>
                {d.bo_quy.map((q) => (
                  <tr key={q.ma}>
                    <td className="nho">{q.ma}</td>
                    <td>{q.cau}{q.ghi_chu && <><br /><span className="nho">{q.ghi_chu}</span></>}</td>
                    <td className="nho">{(q.cong_cu_can || []).map((n) => n.map((c) => TEN_CONG_CU[c] || c).join(" hoặc ")).join("; ") || "–"}</td>
                    <td className="nho">{(q.khong_duoc_chua || []).join("; ") || "–"}</td>
                    <td className="nho">{q.nguon === "phan_hoi" ? "phản hồi người dùng" : "mẫu ban đầu"}</td>
                    <td><button className="nut nut-nho nut-trong" onClick={() => boQuy(q.ma)} aria-label={`Bỏ câu ${q.ma}`}><BT e="🗑" /></button></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </>
      )}
    </div>
  );
}

// ---------------------------------------------------------------- tong quan
function TongQuan({ bao, onDen }) {
  const [d, datD] = useState(null);
  useEffect(() => {
    qt.tongQuan().then(datD).catch((e) => bao(e.message, "loi"));
  }, [bao]);
  if (!d) return <div className="the khung-cho" style={{ height: 240 }} />;
  const a = d.tai_khoan;
  const h = d.hanh_vi || {};
  const ss = h.so_sanh?.mo_hinh || {};
  const max_sk = Math.max(1, ...(h.su_kien_theo_loai || []).map((x) => x.so));
  return (
    <div className="qt-tong-quan">
      <h3 className="qt-nhom">Tài khoản</h3>
      <div className="luoi-so">
        <OSo nhan="Người dùng" so={a.nguoi_dung} phu={`${a.quan_tri} quản trị · ${a.bi_khoa} bị khóa`} />
        <OSo nhan="Đăng ký mới 7 ngày" so={a.moi_7_ngay} />
        <OSo nhan="Đăng nhập 7 ngày" so={a.dang_nhap_7_ngay} />
        <OSo nhan="Lịch đã lưu" so={a.lich_luu} />
      </div>
      <h3 className="qt-nhom">Tiện ích chuyến đi</h3>
      <div className="luoi-so">
        <button className="o-so-nut" onClick={() => onDen("danh_gia")}>
          <OSo nhan="Đánh giá địa điểm" so={d.tien_ich.danh_gia} phu={`${d.tien_ich.danh_gia_an} đang ẩn`} />
        </button>
        <OSo nhan="Lượt yêu thích" so={d.tien_ich.yeu_thich} />
        <OSo nhan="Lịch đang chia sẻ" so={d.tien_ich.lich_chia_se} />
        <OSo nhan="Khoản chi / đặt chỗ đã ghi" so={d.tien_ich.chi_tieu} phu={`${d.tien_ich.dat_cho} đặt chỗ`} />
      </div>
      <h3 className="qt-nhom">Chất lượng dữ liệu</h3>
      <div className="luoi-so">
        <button className="o-so-nut" onClick={() => onDen("bao_loi")}>
          <OSo nhan="Báo lỗi đang chờ" so={a.bao_loi_cho} phu={`trên ${a.bao_loi_tong} báo lỗi`} nhan_manh={a.bao_loi_cho > 0} />
        </button>
        <button className="o-so-nut" onClick={() => onDen("dia_diem")}>
          <OSo nhan="Chỉnh sửa địa điểm đang hiệu lực" so={a.sua_dia_diem} />
        </button>
        <button className="o-so-nut" onClick={() => onDen("gia_ve")}>
          <OSo nhan="Dòng giá theo mùa đang hiệu lực" so={a.gia_mua} />
        </button>
        <button className="o-so-nut" onClick={() => onDen("them_dd")}>
          <OSo nhan="Địa điểm quản trị viên đã thêm" so={a.dia_diem_them ?? 0} />
        </button>
        <OSo nhan="Địa điểm trong danh mục" so={d.may_chu.so_dia_diem} phu={`${d.may_chu.so_vung ?? "–"} vùng`} />
        <OSo nhan="Phiên đang mở trên máy chủ" so={d.may_chu.so_phien} />
      </div>
      <TroLyQt t={d.tro_ly} />
      <h3 className="qt-nhom">Thử nghiệm ẩn danh (người dùng tích ô đồng ý)</h3>
      {h.loi ? (
        <p className="loi-chu">{h.loi}</p>
      ) : (
        <>
          <div className="luoi-so">
            <OSo nhan="Phiên" so={h.phien} phu={`${h.phien_dong_y} đồng ý ghi`} />
            <OSo nhan="Lịch đã tạo" so={h.lich_tao} />
            <OSo nhan="Phiếu khảo sát" so={h.khao_sat} phu={h.sus_tb != null ? `SUS TB ${h.sus_tb}` : "chưa có"} />
            <OSo nhan="So sánh mù (đầy đủ vs chỉ phổ biến)" so={ss.so_lan ?? 0}
                 phu={ss.so_lan ? `thắng ${ss.thang} · thua ${ss.thua} · hòa ${ss.hoa} · p = ${ss.p_kiem_dinh_dau}` : "chưa có lượt"} />
          </div>
          {h.su_kien_theo_loai?.length > 0 && (
            <div className="the the-than">
              <h4>Sự kiện theo loại ({h.su_kien} sự kiện)</h4>
              <div className="thanh-ngang">
                {h.su_kien_theo_loai.map((x) => (
                  <div key={x.loai} className="thanh-dong">
                    <span className="nho" title={x.loai}>{TEN_SU_KIEN[x.loai] || x.loai}</span>
                    <div className="thanh-nen"><div style={{ width: `${(x.so / max_sk) * 100}%` }} /></div>
                    <b>{x.so}</b>
                  </div>
                ))}
              </div>
            </div>
          )}
        </>
      )}
      {a.tuyen_luu_nhieu?.length > 0 && (
        <div className="the the-than">
          <h4>Tuyến được lưu nhiều nhất</h4>
          <ol className="nho">
            {a.tuyen_luu_nhieu.map((x) => <li key={x.tuyen}>{x.tuyen} – {x.so} lịch</li>)}
          </ol>
        </div>
      )}
      <div className="the the-than">
        <h4>Xuất dữ liệu (CSV)</h4>
        <div className="xuat">
          <a className="nut nut-vien nut-nho" href={qt.linkXuat("nguoi_dung")}><BT e="👥" /> Người dùng (không có mật khẩu)</a>
          <a className="nut nut-vien nut-nho" href={qt.linkXuat("bao_loi")}><BT e="⚠" /> Báo lỗi</a>
          <a className="nut nut-vien nut-nho" href={qt.linkXuat("khao_sat")}><BT e="📋" /> Khảo sát (ẩn danh)</a>
        </div>
        <p className="nho">Mỗi lần xuất được ghi vào nhật ký quản trị.</p>
      </div>
    </div>
  );
}

// ---------------------------------------------------------------- nguoi dung
function NguoiDung({ bao }) {
  const { nd: toi } = useTaiKhoan();
  const [loc, datLoc] = useState({ q: "", vai_tro: "", trang: 1 });
  const [o_tim, datOTim] = useState("");
  const [d, datD] = useState(null);
  const [mk_tam, datMkTam] = useState(null);
  const tai = useCallback(() => qt.nguoiDung(loc).then(datD).catch((e) => bao(e.message, "loi")), [loc, bao]);
  useEffect(() => {
    tai();
  }, [tai]);
  async function lam(viec, thanh_cong) {
    try {
      const r = await viec();
      if (thanh_cong) bao(thanh_cong);
      tai();
      return r;
    } catch (e) {
      bao(e.message, "loi");
      return null;
    }
  }
  return (
    <div>
      <form className="thanh-loc" onSubmit={(e) => (e.preventDefault(), datLoc({ ...loc, q: o_tim, trang: 1 }))}>
        <input type="search" placeholder="Tìm email hoặc tên…" value={o_tim} onChange={(e) => datOTim(e.target.value)} />
        <select value={loc.vai_tro} onChange={(e) => datLoc({ ...loc, vai_tro: e.target.value, trang: 1 })}>
          <option value="">Tất cả</option>
          <option value="user">Người dùng</option>
          <option value="admin">Quản trị viên</option>
          <option value="khoa">Bị khóa</option>
        </select>
        <button className="nut nut-nho nut-chinh">Tìm</button>
      </form>
      {!d ? <div className="the khung-cho" style={{ height: 200 }} /> : (
        <>
          <div className="bang-cuon">
            <table className="bang">
              <thead>
                <tr><th>Người dùng</th><th>Vai trò</th><th>Trạng thái</th><th>Lịch</th><th>Báo lỗi</th><th>Tạo</th>
                  <th>Đăng nhập gần nhất</th><th></th></tr>
              </thead>
              <tbody>
                {d.ds.map((u) => {
                  const la_toi = u.id === toi.id;
                  return (
                    <tr key={u.id}>
                      <td><b>{u.ten}</b>{la_toi && <span className="nho"> (bạn)</span>}<br /><span className="nho">{u.email}</span></td>
                      <td>{u.vai_tro === "admin" ? <span className="chip chip-tim">Quản trị</span> : "Người dùng"}</td>
                      <td>
                        {u.khoa ? <span className="chip chip-mua">Bị khóa</span> : <span className="chip chip-hop">Hoạt động</span>}
                        {u.phai_doi_mk && <><br /><span className="nho">chờ đổi mật khẩu tạm</span></>}
                      </td>
                      <td>{u.so_lich}</td>
                      <td>{u.so_bao}</td>
                      <td className="nho">{thoiGian(u.t_tao)}</td>
                      <td className="nho">{thoiGian(u.t_dang_nhap)}</td>
                      <td>
                        <div className="dd-nut">
                          <button className="nut nut-nho nut-mem" disabled={la_toi}
                                  onClick={() => lam(() => qt.suaNguoiDung(u.id, { vai_tro: u.vai_tro === "admin" ? "user" : "admin" }),
                                    u.vai_tro === "admin" ? "Đã bỏ quyền quản trị" : "Đã cấp quyền quản trị")}>
                            {u.vai_tro === "admin" ? "Bỏ quyền QT" : "Cấp quyền QT"}
                          </button>
                          <button className="nut nut-nho nut-mem" disabled={la_toi}
                                  onClick={() => lam(() => qt.suaNguoiDung(u.id, { khoa: !u.khoa }), u.khoa ? "Đã mở khóa" : "Đã khóa – người dùng bị đăng xuất")}>
                            {u.khoa ? "Mở khóa" : "Khóa"}
                          </button>
                          <button className="nut nut-nho nut-mem" onClick={async () => {
                            if (!window.confirm(`Đặt lại mật khẩu cho ${u.email}? Người dùng sẽ bị đăng xuất.`)) return;
                            const r = await lam(() => qt.datLaiMatKhau(u.id));
                            if (r) datMkTam({ email: u.email, mk: r.mat_khau_tam });
                          }}>Đặt lại MK</button>
                          <button className="nut nut-nho nut-trong" disabled={la_toi} onClick={() => {
                            if (window.confirm(`Xóa vĩnh viễn ${u.email} cùng lịch đã lưu?`)) lam(() => qt.xoaNguoiDung(u.id), "Đã xóa người dùng");
                          }}><BT e="🗑" /></button>
                        </div>
                      </td>
                    </tr>
                  );
                })}
                {!d.ds.length && <tr><td colSpan={8} className="nho">Không có người dùng phù hợp.</td></tr>}
              </tbody>
            </table>
          </div>
          <PhanTrang {...d} onDoi={(t) => datLoc({ ...loc, trang: t })} />
        </>
      )}
      {mk_tam && (
        <HopThoai tieu_de="Mật khẩu tạm" onDong={() => datMkTam(null)}>
          <p>Mật khẩu tạm cho <b>{mk_tam.email}</b> (chỉ hiện một lần):</p>
          <p className="mk-tam"><code>{mk_tam.mk}</code></p>
          <button className="nut nut-vien nut-nho" onClick={() => navigator.clipboard?.writeText(mk_tam.mk).then(() => bao("Đã chép"))}>
            <BT e="📋" /> Chép
          </button>
          <p className="nho">Gửi cho người dùng qua kênh an toàn. Khi đăng nhập bằng mật khẩu này, họ phải đặt mật khẩu mới.</p>
        </HopThoai>
      )}
    </div>
  );
}

// ---------------------------------------------------------------- hop sua dia diem (dung chung cho bao loi + dia diem)
function HopSuaDiaDiem({ vung, ten, id_bao, goi_y, onDong, onXong, bao }) {
  const [x, datX] = useState(null);
  const [gia, datGia] = useState("");
  const [gio, datGio] = useState("");
  const [phut, datPhut] = useState("");
  const [ly_do, datLyDo] = useState(goi_y || "");
  const [ban, datBan] = useState(false);
  const tai = useCallback(async () => {
    try {
      const r = await qt.diaDiem({ vung, q: ten });
      const d = r.ds.find((y) => y.ten === ten);
      if (!d) throw new Error("Không tìm thấy địa điểm trong danh mục hiện tại");
      datX(d);
      datGia(String(Math.round(d.gia_ve || 0)));
      datGio(d.mo && d.dong ? `${d.mo}-${d.dong}` : "");
      datPhut(String(Math.round(d.phut || 0)));
    } catch (e) {
      bao(e.message, "loi");
      onDong();
    }
  }, [vung, ten, bao, onDong]);
  useEffect(() => {
    tai();
  }, [tai]);
  async function sua(truong, gia_tri = "") {
    datBan(true);
    try {
      await qt.suaDiaDiem({ vung, ten, truong, gia_tri, ly_do, id_bao: id_bao || null });
      bao(`Đã sửa ${TEN_TRUONG[truong].toLowerCase()} – áp dụng ngay cho lịch lập sau`);
      await tai();
      onXong && onXong();
    } catch (e) {
      bao(e.message, "loi");
    } finally {
      datBan(false);
    }
  }
  async function huy(id) {
    try {
      await qt.huySua(id);
      bao("Đã hủy chỉnh sửa");
      await tai();
      onXong && onXong();
    } catch (e) {
      bao(e.message, "loi");
    }
  }
  return (
    <HopThoai tieu_de={`Sửa: ${ten}`} onDong={onDong} rong={620}>
      {!x ? <div className="the khung-cho" style={{ height: 200 }} /> : (
        <div className="bieu-mau-doc">
          <p className="nho">
            {x.nhom} · <span className={`chip ${TT_DD[x.trang_thai][1]}`}>{TT_DD[x.trang_thai][0]}</span>
            {x.ly_do_loai ? ` – ${x.ly_do_loai}` : ""}
          </p>
          <p className="nho">Độ tin cậy: {x.tin_cay || "–"}{x.nguon ? ` · Nguồn: ${x.nguon}` : ""}</p>
          {x.lat != null && (
            <a className="nho" href={`https://www.openstreetmap.org/?mlat=${x.lat}&mlon=${x.lon}#map=17/${x.lat}/${x.lon}`}
               target="_blank" rel="noreferrer"><BT e="🗺" /> Xem vị trí trên OpenStreetMap</a>
          )}
          <label className="o-nhap">
            <span>Lý do / nguồn (ghi vào nhãn tin cậy và nhật ký)</span>
            <input value={ly_do} onChange={(e) => datLyDo(e.target.value)} maxLength={300}
                   placeholder="vd bảng giá tại cổng 11/2026, website chính thức …" />
          </label>
          <div className="luoi-sua">
            <label className="o-nhap">
              <span>Giá vé người lớn (đ) – hiện {tien(x.gia_ve || 0)}</span>
              <div className="o-mk">
                <input type="number" min={0} step={1000} value={gia} onChange={(e) => datGia(e.target.value)} />
                <button className="nut nut-nho nut-chinh" disabled={ban} onClick={() => sua("gia_ve", gia)}>Lưu</button>
              </div>
            </label>
            <label className="o-nhap">
              <span>Giờ mở cửa (vd 07:30-17:00)</span>
              <div className="o-mk">
                <input value={gio} onChange={(e) => datGio(e.target.value)} placeholder="07:30-17:00" />
                <button className="nut nut-nho nut-chinh" disabled={ban} onClick={() => sua("mo_dong", gio)}>Lưu</button>
              </div>
            </label>
            <label className="o-nhap">
              <span>Thời lượng tham quan (phút)</span>
              <div className="o-mk">
                <input type="number" min={10} max={600} value={phut} onChange={(e) => datPhut(e.target.value)} />
                <button className="nut nut-nho nut-chinh" disabled={ban} onClick={() => sua("phut", phut)}>Lưu</button>
              </div>
            </label>
          </div>
          <div className="dd-nut">
            {x.trang_thai === "hien" ? (
              <>
                <button className="nut nut-nho nut-vien" disabled={ban} onClick={() => sua("an")}>
                  Ẩn khỏi lịch tự xếp (vẫn tìm / thêm tay được)
                </button>
                <button className="nut nut-nho nut-nguy" disabled={ban} onClick={() => {
                  if (window.confirm("Loại địa điểm này khỏi mọi gợi ý?")) sua("loai_bo");
                }}>Loại khỏi gợi ý</button>
              </>
            ) : (
              <button className="nut nut-nho nut-chinh" disabled={ban} onClick={() => sua("hien_lai")}>Hiện lại</button>
            )}
          </div>
          {x.trang_thai !== "hien" && !x.sua.some((s) => ["an", "loai_bo"].includes(s.truong)) && (
            <p className="nho">
              Địa điểm này bị ẩn / loại bởi quy trình rà soát dữ liệu tự động. “Hiện lại” sẽ ghi đè quyết định đó (có ghi
              nhật ký, hủy được) – chỉ làm khi đã kiểm tra vị trí và thông tin địa điểm.
            </p>
          )}
          <GiaTheoMua vung={vung} ten={ten} bao={bao} onXong={onXong} />
          {x.sua.length > 0 && (
            <div>
              <h4>Chỉnh sửa đang hiệu lực</h4>
              <ul className="ds-sua">
                {x.sua.map((s) => (
                  <li key={s.id}>
                    <b>{TEN_TRUONG[s.truong]}</b>{s.gia_tri ? `: ${s.truong === "gia_ve" ? tien(+s.gia_tri) : s.gia_tri}` : ""}
                    <span className="nho"> · {s.email_qt} · {thoiGian(s.t)}{s.ly_do ? ` · ${s.ly_do}` : ""}</span>
                    <button className="nut nut-nho nut-trong" onClick={() => huy(s.id)}>Hủy</button>
                  </li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}
    </HopThoai>
  );
}

// ---------------------------------------------------------------- bao loi
function BaoLoi({ bao, vung_ten }) {
  const [loc, datLoc] = useState({ trang_thai: "cho", trang: 1 });
  const [d, datD] = useState(null);
  const [sua, datSua] = useState(null);
  const [xu_ly, datXuLy] = useState(null);
  const tai = useCallback(() => qt.baoLoi(loc).then(datD).catch((e) => bao(e.message, "loi")), [loc, bao]);
  useEffect(() => {
    tai();
  }, [tai]);
  return (
    <div>
      <div className="the-con" role="tablist">
        {[["cho", "Đang chờ"], ["da_sua", "Đã sửa"], ["bo_qua", "Bỏ qua"], ["", "Tất cả"]].map(([k, t]) => (
          <button key={k} role="tab" aria-selected={loc.trang_thai === k} className={loc.trang_thai === k ? "dang-mo" : ""}
                  onClick={() => datLoc({ trang_thai: k, trang: 1 })}>{t}</button>
        ))}
      </div>
      {!d ? <div className="the khung-cho" style={{ height: 200 }} /> : (
        <>
          <div className="bang-cuon">
            <table className="bang">
              <thead>
                <tr><th>Gửi lúc</th><th>Địa điểm</th><th>Loại</th><th>Nội dung</th><th>Người gửi</th><th>Trạng thái</th><th></th></tr>
              </thead>
              <tbody>
                {d.ds.map((x) => (
                  <tr key={x.id}>
                    <td className="nho">{thoiGian(x.t)}</td>
                    <td><b>{x.ten}</b><br /><span className="nho">{vung_ten[x.vung] || x.vung}</span>
                      {x.trang_thai === "cho" && x.so_trung > 1 && <><br /><span className="chip chip-xu">{x.so_trung} báo cáo cùng lỗi</span></>}
                    </td>
                    <td>{LOAI_BAO[x.loai]}</td>
                    <td>{x.noi_dung || <span className="nho">–</span>}</td>
                    <td className="nho">{x.email || "(đã xóa tài khoản)"}</td>
                    <td>
                      <span className={`chip ${TT_BAO[x.trang_thai][1]}`}>{TT_BAO[x.trang_thai][0]}</span>
                      {x.phan_hoi && <><br /><span className="nho">{x.phan_hoi}</span></>}
                    </td>
                    <td>
                      <div className="dd-nut">
                        <button className="nut nut-nho nut-chinh" onClick={() => datSua(x)}>Sửa dữ liệu</button>
                        {x.trang_thai === "cho" && (
                          <>
                            <button className="nut nut-nho nut-mem" onClick={() => datXuLy({ ...x, moi: "da_sua", phan_hoi: "Đã cập nhật, cảm ơn bạn!" })}>Đã sửa</button>
                            <button className="nut nut-nho nut-trong" onClick={() => datXuLy({ ...x, moi: "bo_qua", phan_hoi: "" })}>Bỏ qua</button>
                          </>
                        )}
                        {x.trang_thai !== "cho" && (
                          <button className="nut nut-nho nut-trong" onClick={() => qt.xuLyBao(x.id, { trang_thai: "cho" }).then(tai)}>Mở lại</button>
                        )}
                      </div>
                    </td>
                  </tr>
                ))}
                {!d.ds.length && <tr><td colSpan={7} className="nho">Không có báo lỗi.</td></tr>}
              </tbody>
            </table>
          </div>
          <PhanTrang {...d} onDoi={(t) => datLoc({ ...loc, trang: t })} />
        </>
      )}
      {sua && (
        <HopSuaDiaDiem vung={sua.vung} ten={sua.ten} id_bao={sua.trang_thai === "cho" ? sua.id : null} bao={bao}
                       goi_y={`theo báo lỗi #${sua.id}: ${sua.noi_dung || LOAI_BAO[sua.loai]}`.slice(0, 300)}
                       onDong={() => (datSua(null), tai())} />
      )}
      {xu_ly && (
        <HopThoai tieu_de={xu_ly.moi === "da_sua" ? "Đánh dấu đã sửa" : "Bỏ qua báo lỗi"} onDong={() => datXuLy(null)}>
          <form className="bieu-mau-doc" onSubmit={async (e) => {
            e.preventDefault();
            try {
              await qt.xuLyBao(xu_ly.id, { trang_thai: xu_ly.moi, phan_hoi: xu_ly.phan_hoi });
              datXuLy(null);
              bao("Đã cập nhật báo lỗi");
              tai();
            } catch (e2) {
              bao(e2.message, "loi");
            }
          }}>
            <label className="o-nhap">
              <span>Phản hồi cho người gửi (hiện trong trang Tài khoản của họ)</span>
              <textarea rows={3} maxLength={1000} value={xu_ly.phan_hoi} onChange={(e) => datXuLy({ ...xu_ly, phan_hoi: e.target.value })}
                        placeholder={xu_ly.moi === "bo_qua" ? "vd Giá trên website chính thức vẫn là 200.000 đ" : ""} />
            </label>
            <button className="nut nut-chinh day-du">Lưu</button>
          </form>
        </HopThoai>
      )}
    </div>
  );
}

// ---------------------------------------------------------------- dia diem
function DiaDiem({ bao, ds_vung }) {
  const [loc, datLoc] = useState({ vung: "", q: "", chi: "", trang: 1 });
  const [o_tim, datOTim] = useState("");
  const [d, datD] = useState(null);
  const [sua, datSua] = useState(null);
  useEffect(() => {
    if (!loc.vung && ds_vung.length) datLoc((l) => ({ ...l, vung: ds_vung[0].ma }));
  }, [ds_vung, loc.vung]);
  const tai = useCallback(() => {
    if (!loc.vung) return;
    qt.diaDiem(loc).then(datD).catch((e) => bao(e.message, "loi"));
  }, [loc, bao]);
  useEffect(() => {
    tai();
  }, [tai]);
  return (
    <div>
      <form className="thanh-loc" onSubmit={(e) => (e.preventDefault(), datLoc({ ...loc, q: o_tim, trang: 1 }))}>
        <select value={loc.vung} onChange={(e) => datLoc({ ...loc, vung: e.target.value, trang: 1 })} aria-label="Vùng">
          {ds_vung.map((v) => <option key={v.ma} value={v.ma}>{v.ten} ({v.so_diem})</option>)}
        </select>
        <input type="search" placeholder="Tìm tên địa điểm (gõ không dấu được)…" value={o_tim} onChange={(e) => datOTim(e.target.value)} />
        <select value={loc.chi} onChange={(e) => datLoc({ ...loc, chi: e.target.value, trang: 1 })} aria-label="Lọc">
          <option value="">Mọi trạng thái</option>
          <option value="hien">Đang dùng</option>
          <option value="an">Ẩn khỏi lịch tự xếp</option>
          <option value="loai_bo">Loại khỏi gợi ý</option>
          <option value="uoc_luong">Còn ước lượng (giá / giờ / thời lượng)</option>
        </select>
        <button className="nut nut-nho nut-chinh">Tìm</button>
      </form>
      {!d ? <div className="the khung-cho" style={{ height: 200 }} /> : (
        <>
          <div className="bang-cuon">
            <table className="bang">
              <thead>
                <tr><th>Địa điểm</th><th>Giá vé</th><th>Giờ</th><th>Phút</th><th>Trạng thái</th><th>Tin cậy</th><th></th></tr>
              </thead>
              <tbody>
                {d.ds.map((x) => (
                  <tr key={x.ma}>
                    <td><b>{x.ten}</b><br /><span className="nho">{x.nhom}</span></td>
                    <td>{x.gia_ve ? tien(x.gia_ve) : "Miễn phí"}</td>
                    <td className="nho">{x.mo && x.dong ? `${x.mo}–${x.dong}` : "–"}</td>
                    <td>{Math.round(x.phut || 0)}</td>
                    <td>
                      <span className={`chip ${TT_DD[x.trang_thai][1]}`}>{TT_DD[x.trang_thai][0]}</span>
                      {x.sua.length > 0 && <><br /><span className="nho"><BT e="✏" /> {x.sua.length} chỉnh sửa QT</span></>}
                    </td>
                    <td className="nho"><div className="o-tin-cay" title={x.tin_cay}>{x.tin_cay}</div></td>
                    <td><button className="nut nut-nho nut-mem" onClick={() => datSua(x)}>Sửa</button></td>
                  </tr>
                ))}
                {!d.ds.length && <tr><td colSpan={7} className="nho">Không có địa điểm phù hợp.</td></tr>}
              </tbody>
            </table>
          </div>
          <PhanTrang {...d} onDoi={(t) => datLoc({ ...loc, trang: t })} />
        </>
      )}
      {sua && <HopSuaDiaDiem vung={loc.vung} ten={sua.ten} bao={bao} onDong={() => (datSua(null), tai())} />}
    </div>
  );
}

// ---------------------------------------------------------------- kiem duyet danh gia
function DanhGia({ bao, vung_ten }) {
  const [loc, datLoc] = useState({ an: "", q: "", trang: 1 });
  const [o_tim, datOTim] = useState("");
  const [d, datD] = useState(null);
  const tai = useCallback(() => qt.danhGia(loc).then(datD).catch((e) => bao(e.message, "loi")), [loc, bao]);
  useEffect(() => {
    tai();
  }, [tai]);
  async function lam(viec, tb) {
    try {
      await viec();
      bao(tb);
      tai();
    } catch (e) {
      bao(e.message, "loi");
    }
  }
  return (
    <div>
      <form className="thanh-loc" onSubmit={(e) => (e.preventDefault(), datLoc({ ...loc, q: o_tim, trang: 1 }))}>
        <input type="search" placeholder="Tìm theo địa điểm hoặc nội dung…" value={o_tim} onChange={(e) => datOTim(e.target.value)} />
        <select value={loc.an} onChange={(e) => datLoc({ ...loc, an: e.target.value, trang: 1 })} aria-label="Trạng thái">
          <option value="">Tất cả</option>
          <option value="0">Đang hiện</option>
          <option value="1">Đã ẩn</option>
        </select>
        <button className="nut nut-nho nut-chinh">Tìm</button>
      </form>
      {!d ? <div className="the khung-cho" style={{ height: 200 }} /> : (
        <>
          <div className="bang-cuon">
            <table className="bang">
              <thead><tr><th>Lúc</th><th>Địa điểm</th><th>Sao</th><th>Nhận xét</th><th>Người viết</th><th>Trạng thái</th><th></th></tr></thead>
              <tbody>
                {d.ds.map((x) => (
                  <tr key={x.id}>
                    <td className="nho">{thoiGian(x.t)}</td>
                    <td><b>{x.ten}</b><br /><span className="nho">{vung_ten[x.vung] || x.vung}</span></td>
                    <td className="sao-vang">{"★".repeat(x.sao)}</td>
                    <td>{x.noi_dung || <span className="nho">–</span>}</td>
                    <td className="nho">{x.ten_nd}<br />{x.email}</td>
                    <td>{x.an ? <span className="chip chip-mua">Đã ẩn</span> : <span className="chip chip-hop">Đang hiện</span>}</td>
                    <td><div className="dd-nut">
                      <button className="nut nut-nho nut-mem" onClick={() => lam(() => qt.anDanhGia(x.id, !x.an), x.an ? "Đã hiện lại" : "Đã ẩn đánh giá")}>
                        {x.an ? "Hiện" : "Ẩn"}
                      </button>
                      <button className="nut nut-nho nut-trong" onClick={() => window.confirm("Xóa vĩnh viễn đánh giá này?")
                        && lam(() => qt.xoaDanhGia(x.id), "Đã xóa đánh giá")}><BT e="🗑" /></button>
                    </div></td>
                  </tr>
                ))}
                {!d.ds.length && <tr><td colSpan={7} className="nho">Chưa có đánh giá.</td></tr>}
              </tbody>
            </table>
          </div>
          <PhanTrang {...d} onDoi={(t) => datLoc({ ...loc, trang: t })} />
        </>
      )}
    </div>
  );
}

// ---------------------------------------------------------------- nhat ky
function NhatKy({ bao }) {
  const [trang, datTrang] = useState(1);
  const [d, datD] = useState(null);
  useEffect(() => {
    qt.nhatKy(trang).then(datD).catch((e) => bao(e.message, "loi"));
  }, [trang, bao]);
  if (!d) return <div className="the khung-cho" style={{ height: 200 }} />;
  return (
    <>
      <div className="bang-cuon">
        <table className="bang">
          <thead><tr><th>Lúc</th><th>Quản trị viên</th><th>Thao tác</th><th>Đối tượng</th><th>Chi tiết</th></tr></thead>
          <tbody>
            {d.ds.map((x) => (
              <tr key={x.id}>
                <td className="nho">{thoiGian(x.t)}</td>
                <td className="nho">{x.email || "(đã xóa)"}</td>
                <td>{HANH_DONG[x.hanh_dong] || x.hanh_dong}</td>
                <td>{x.doi_tuong}</td>
                <td className="nho">{x.chi_tiet ? Object.entries(JSON.parse(x.chi_tiet)).map(([k, v]) => `${k}: ${v}`).join(" · ") : ""}</td>
              </tr>
            ))}
            {!d.ds.length && <tr><td colSpan={5} className="nho">Chưa có thao tác nào.</td></tr>}
          </tbody>
        </table>
      </div>
      <PhanTrang {...d} onDoi={datTrang} />
    </>
  );
}

// ---------------------------------------------------------------- thong bao cho nguoi dung
function ThongBaoQT({ bao, ds_vung, vung_ten }) {
  const hn = new Date().toISOString().slice(0, 10);
  const sau = (n) => new Date(Date.now() + n * 86400000).toISOString().slice(0, 10);
  const trong = { noi_dung: "", muc: "thong_tin", vung: "", tu_ngay: hn, den_ngay: sau(7) };
  const [f, datF] = useState(trong);
  const [ds, datDs] = useState(null);
  const [ban, datBan] = useState(false);
  const tai = useCallback(() => qt.thongBao().then((r) => datDs(r.ds)).catch((e) => bao(e.message, "loi")), [bao]);
  useEffect(() => {
    tai();
  }, [tai]);
  const o = (k) => ({ value: f[k], onChange: (e) => datF({ ...f, [k]: e.target.value }) });
  async function dang(e) {
    e.preventDefault();
    datBan(true);
    try {
      await qt.themThongBao({ ...f, vung: f.vung || null });
      bao("Đã đăng thông báo");
      datF(trong);
      await tai();
    } catch (e2) {
      bao(e2.message, "loi");
    } finally {
      datBan(false);
    }
  }
  const dang_hien = (x) => x.con_hieu_luc && x.tu_ngay <= hn && x.den_ngay >= hn;
  return (
    <div>
      <p className="nho">
        Thông báo <b>chung</b> hiện ở đầu mọi trang (người dùng đóng được); thông báo <b>theo vùng</b> hiện trong lịch trình
        có vùng đó – dùng cho bão / mưa lũ, điểm tạm đóng cửa, lễ hội, thay đổi giá.
      </p>
      <form className="the bieu-mau-doc" onSubmit={dang}>
        <label className="o-nhap">
          <span>Nội dung (5–500 ký tự)</span>
          <textarea rows={3} required minLength={5} maxLength={500} {...o("noi_dung")}
                    placeholder="vd Bão số 9 dự kiến đổ bộ 15–17/11: tàu ra Cù Lao Chàm, Lý Sơn tạm dừng." />
        </label>
        <div className="luoi-sua">
          <label className="o-nhap"><span>Mức</span>
            <select {...o("muc")}><option value="thong_tin">Thông tin</option><option value="canh_bao">Cảnh báo</option></select>
          </label>
          <label className="o-nhap"><span>Vùng (trống = chung)</span>
            <select {...o("vung")}>
              <option value="">Mọi người dùng</option>
              {ds_vung.map((v) => <option key={v.ma} value={v.ma}>{v.ten}</option>)}
            </select>
          </label>
          <label className="o-nhap"><span>Hiện từ ngày</span><input type="date" required {...o("tu_ngay")} /></label>
          <label className="o-nhap"><span>Đến ngày</span><input type="date" required {...o("den_ngay")} /></label>
        </div>
        <div><button className="nut nut-chinh nut-nho" disabled={ban}>Đăng thông báo</button></div>
      </form>
      {!ds ? <div className="the khung-cho" style={{ height: 120 }} /> : (
        <div className="bang-cuon">
          <table className="bang">
            <thead><tr><th>Nội dung</th><th>Vùng</th><th>Hiển thị</th><th>Trạng thái</th><th></th></tr></thead>
            <tbody>
              {ds.map((x) => (
                <tr key={x.id}>
                  <td><BT e={x.muc === "canh_bao" ? "⚠" : "📢"} /> {x.noi_dung}<br /><span className="nho">{x.email_qt} · {thoiGian(x.t)}</span></td>
                  <td className="nho">{x.vung ? vung_ten[x.vung] || x.vung : "Chung"}</td>
                  <td className="nho">{x.tu_ngay} → {x.den_ngay}</td>
                  <td>{!x.con_hieu_luc ? <span className="chip chip-tt">Đã gỡ</span>
                    : dang_hien(x) ? <span className="chip chip-hop">Đang hiện</span>
                    : x.tu_ngay > hn ? <span className="chip chip-xu">Chờ hiện</span> : <span className="chip chip-tt">Hết hạn</span>}</td>
                  <td>{x.con_hieu_luc ? (
                    <button className="nut nut-nho nut-trong" onClick={() => qt.goThongBao(x.id).then(() => (bao("Đã gỡ"), tai())).catch((e) => bao(e.message, "loi"))}>Gỡ</button>
                  ) : null}</td>
                </tr>
              ))}
              {!ds.length && <tr><td colSpan={5} className="nho">Chưa có thông báo.</td></tr>}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}

// ---------------------------------------------------------------- chi phi theo vung
const TEN_CHI_PHI = { ks_tiet_kiem: "Phòng tiết kiệm / đêm", ks_3sao: "Phòng 3 sao / đêm", ks_4_5sao: "Phòng 4–5 sao / đêm",
  an_tiet_kiem: "Ăn tiết kiệm / người / ngày", an_trung_binh: "Ăn trung bình / người / ngày", an_cao: "Ăn cao cấp / người / ngày",
  taxi_mo_cua: "Taxi – giá mở cửa", taxi_moi_km: "Taxi – mỗi km" };

function ChiPhiQT({ bao, ds_vung }) {
  const [vung, datVung] = useState("");
  const [d, datD] = useState(null);
  const [moi, datMoi] = useState({});
  const [ly_do, datLyDo] = useState("");
  const [ban, datBan] = useState(false);
  useEffect(() => {
    if (!vung && ds_vung.length) datVung(ds_vung[0].ma);
  }, [ds_vung, vung]);
  const tai = useCallback(() => {
    if (!vung) return;
    qt.chiPhi(vung).then((r) => (datD(r), datMoi({}))).catch((e) => bao(e.message, "loi"));
  }, [vung, bao]);
  useEffect(() => {
    tai();
  }, [tai]);
  async function luu(truong) {
    datBan(true);
    try {
      await qt.suaChiPhi({ vung, truong, gia_tri: +moi[truong], ly_do });
      bao(`Đã sửa ${TEN_CHI_PHI[truong].toLowerCase()} – áp dụng ngay cho lịch lập sau`);
      tai();
    } catch (e) {
      bao(e.message, "loi");
    } finally {
      datBan(false);
    }
  }
  return (
    <div>
      <p className="nho">
        Mức giá trung bình theo vùng dùng để tính chi phí khách sạn, ăn uống, taxi trong mọi lịch. Sửa khi có bảng giá
        mới (ghi nguồn); hủy sửa để về giá gốc của dữ liệu.
      </p>
      <div className="thanh-loc">
        <select value={vung} onChange={(e) => datVung(e.target.value)} aria-label="Vùng">
          {ds_vung.map((v) => <option key={v.ma} value={v.ma}>{v.ten}</option>)}
        </select>
        <input value={ly_do} onChange={(e) => datLyDo(e.target.value)} maxLength={300}
               placeholder="Lý do / nguồn giá (bắt buộc), vd bảng giá Grab 11/2026" style={{ flex: 1 }} />
      </div>
      {!d ? <div className="the khung-cho" style={{ height: 160 }} /> : (
        <>
          <div className="bang-cuon">
            <table className="bang">
              <thead><tr><th>Mục</th><th>Đang dùng</th><th>Gốc (dữ liệu)</th><th>Giá mới</th><th></th></tr></thead>
              <tbody>
                {d.gia.map((x) => (
                  <tr key={x.truong}>
                    <td>{TEN_CHI_PHI[x.truong] || x.truong}</td>
                    <td><b>{tien(x.hien)}</b></td>
                    <td className="nho">{x.goc !== x.hien ? tien(x.goc) : "="}</td>
                    <td><input type="number" min={1} step={1000} value={moi[x.truong] ?? ""} style={{ width: 130 }}
                               onChange={(e) => datMoi({ ...moi, [x.truong]: e.target.value })} /></td>
                    <td><button className="nut nut-nho nut-chinh" disabled={ban || !moi[x.truong] || ly_do.trim().length < 4}
                                onClick={() => luu(x.truong)}>Lưu</button></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          {d.nguon && <p className="nho">Nguồn dữ liệu gốc: {d.nguon}</p>}
          {d.sua.length > 0 && (
            <>
              <h4>Chỉnh sửa đang hiệu lực</h4>
              <ul className="ds-sua">
                {d.sua.map((s) => (
                  <li key={s.id}>
                    <b>{TEN_CHI_PHI[s.truong] || s.truong}</b>: {tien(s.gia_tri)}
                    <span className="nho"> (trước {tien(s.gia_tri_cu || 0)}) · {s.email_qt} · {thoiGian(s.t)} · {s.ly_do}</span>
                    <button className="nut nut-nho nut-trong" onClick={() => qt.huyChiPhi(s.id).then(() => (bao("Đã hủy – về giá gốc"), tai())).catch((e) => bao(e.message, "loi"))}>Hủy</button>
                  </li>
                ))}
              </ul>
            </>
          )}
        </>
      )}
    </div>
  );
}

// ---------------------------------------------------------------- them dia diem moi
const MUC_NOI_TIENG = { it: "Ít người biết", vua: "Trung bình", noi_tieng: "Nổi tiếng" };
const THU_NGHI = [["T2", "Thứ 2"], ["T3", "Thứ 3"], ["T4", "Thứ 4"], ["T5", "Thứ 5"], ["T6", "Thứ 6"], ["T7", "Thứ 7"], ["CN", "CN"]];
const TT_MOI = { cho_nap: ["Chờ nạp", "chip-xu"], dang_dung: ["Đang dùng", "chip-hop"], da_go: ["Đã gỡ", "chip-tt"] };

function BanDoChon({ tam, diem, onChon }) {
  const o = useRef(null);
  const bd = useRef(null);
  const ghim = useRef(null);
  const chon = useRef(onChon);
  chon.current = onChon;
  useEffect(() => {
    bd.current = L.map(o.current, { scrollWheelZoom: true });
    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
      maxZoom: 19, attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>',
    }).addTo(bd.current);
    bd.current.on("click", (e) => chon.current(+e.latlng.lat.toFixed(6), +e.latlng.lng.toFixed(6)));
    return () => bd.current.remove();
  }, []);
  useEffect(() => {
    if (tam && bd.current) bd.current.setView([tam.lat, tam.lon], 12);
  }, [tam?.lat, tam?.lon]);
  useEffect(() => {
    const m = bd.current;
    if (!m) return;
    if (ghim.current) m.removeLayer(ghim.current);
    ghim.current = null;
    if (diem) {
      ghim.current = L.circleMarker([diem.lat, diem.lon], { radius: 9, color: "#b91c1c", weight: 3, fillOpacity: 0.5 }).addTo(m);
      if (!m.getBounds().contains([diem.lat, diem.lon])) m.setView([diem.lat, diem.lon], Math.max(m.getZoom(), 14));
    }
  }, [diem?.lat, diem?.lon]);
  return <div ref={o} className="ban-do-chon" aria-label="Bản đồ: bấm để chọn vị trí" />;
}

function ThemDiaDiem({ bao, ds_vung, vung_ten }) {
  const trong = { vung: "", ten: "", nhom: "", lat: "", lon: "", phut: "", mo: "", dong: "", nghi: [], gia_ve: "",
    mo_ta: "", nguon: "", muc_noi_tieng: "vua" };
  const [f, datF] = useState(trong);
  const [d, datD] = useState(null);
  const [gy, datGy] = useState(null);
  const [ban, datBan] = useState(false);
  const tai = useCallback(() => qt.diaDiemMoi().then(datD).catch((e) => bao(e.message, "loi")), [bao]);
  useEffect(() => {
    tai();
  }, [tai]);
  useEffect(() => {
    if (!f.vung && ds_vung.length) datF((x) => ({ ...x, vung: ds_vung[0].ma }));
  }, [ds_vung, f.vung]);
  useEffect(() => {
    if (d && !f.nhom && d.nhom?.length) datF((x) => ({ ...x, nhom: d.nhom[0] }));
  }, [d, f.nhom]);
  const dang_nap = !!d?.nap_lai?.dang_nap;
  useEffect(() => {                                 // dang nap lai -> hoi lai moi 3 giay
    if (!dang_nap) return undefined;
    const t = setInterval(tai, 3000);
    return () => clearInterval(t);
  }, [dang_nap, tai]);
  const co_toa_do = f.lat !== "" && f.lon !== "" && !isNaN(+f.lat) && !isNaN(+f.lon);
  useEffect(() => {                                 // goi y theo loai + diem gan (tre 400 ms khi go toa do)
    if (!f.vung || !f.nhom) return undefined;
    const t = setTimeout(() => {
      qt.goiYDiaDiemMoi({ vung: f.vung, nhom: f.nhom, ...(co_toa_do ? { lat: f.lat, lon: f.lon } : {}) })
        .then(datGy).catch(() => datGy(null));
    }, 400);
    return () => clearTimeout(t);
  }, [f.vung, f.nhom, f.lat, f.lon, co_toa_do]);
  const o = (k) => ({ value: f[k], onChange: (e) => datF({ ...f, [k]: e.target.value }) });
  function dungGoiY() {
    const g = gy?.goi_y;
    if (!g) return;
    datF({ ...f, phut: f.phut || String(g.phut), mo: f.mo || g.mo, dong: f.dong || g.dong });
  }
  function danToaDo(s) {                            // dan "15.8770, 108.3290" tu Google Maps / OSM
    const m = String(s).match(/(-?\d+(?:\.\d+)?)\s*[,;\s]\s*(-?\d+(?:\.\d+)?)/);
    if (m) datF({ ...f, lat: m[1], lon: m[2] });
  }
  async function luu(e) {
    e.preventDefault();
    datBan(true);
    try {
      const r = await qt.themDiaDiemMoi({ ...f, lat: +f.lat, lon: +f.lon, phut: +f.phut, gia_ve: +f.gia_ve });
      bao(`Đã lưu “${f.ten}”` + (r.co_vec ? "" : " (máy chủ hiểu nghĩa câu chưa chạy: dùng vector trung bình cùng loại)")
        + " – bấm “Nạp lại dữ liệu” để đưa vào lịch");
      datF({ ...trong, vung: f.vung, nhom: f.nhom });
      tai();
    } catch (e2) {
      bao(e2.message, "loi");
    } finally {
      datBan(false);
    }
  }
  async function napLai() {
    try {
      await qt.napLai();
      bao("Đang nạp lại dữ liệu (khoảng 1 phút) – người dùng vẫn dùng app bình thường");
      tai();
    } catch (e) {
      bao(e.message, "loi");
    }
  }
  const g = gy?.goi_y;
  const nl = d?.nap_lai || {};
  const can_nap = (d?.cho_nap || 0) + (d?.cho_go || 0);
  return (
    <div>
      <p className="nho">
        Thêm điểm tham quan chưa có trong danh mục. Điểm mới vào lịch <b>sau khi nạp lại dữ liệu</b> (không cần tắt máy chủ).
        Vì chưa có dữ liệu hành trình thật cho điểm này, độ nổi tiếng lấy theo mức bạn chọn (so với các điểm cùng vùng),
        và mô hình gợi ý chỉ học thật về nó ở lần huấn luyện lại sau. Bắt buộc ghi nguồn.
      </p>
      {(can_nap > 0 || dang_nap || nl.loi || nl.xong) && (
        <div className={"the thong-bao-qt " + (nl.loi ? "tb-loi" : "")}>
          {dang_nap ? <span><BT e="⏳" /> Đang nạp lại dữ liệu{nl.bat_dau ? ` (từ ${nl.bat_dau.slice(11, 16)})` : ""}…</span>
            : nl.loi ? <span><BT e="❌" /> Nạp lại lỗi: {nl.loi}</span>
            : can_nap > 0 ? <span>{d.cho_nap > 0 && <><b>{d.cho_nap}</b> điểm chờ nạp. </>}
                {d.cho_go > 0 && <><b>{d.cho_go}</b> điểm đã gỡ (đã ẩn khỏi gợi ý, sẽ xóa hẳn khi nạp lại). </>}</span>
            : <span><BT e="✅" /> Đã nạp lại lúc {nl.xong.slice(11, 16)} ({nl.giay} giây, {nl.so_diem} địa điểm).</span>}
          {!dang_nap && can_nap > 0 && <button className="nut nut-chinh nut-nho" onClick={napLai}><BT e="🔄" /> Nạp lại dữ liệu</button>}
        </div>
      )}
      <form className="the bieu-mau-doc bieu-mau-dd" onSubmit={luu}>
        <div className="luoi-sua">
          <label className="o-nhap"><span>Vùng</span>
            <select {...o("vung")}>{ds_vung.map((v) => <option key={v.ma} value={v.ma}>{v.ten}</option>)}</select>
          </label>
          <label className="o-nhap"><span>Loại</span>
            <select {...o("nhom")}>{(d?.nhom || []).map((n) => <option key={n} value={n}>{n}</option>)}</select>
          </label>
        </div>
        <label className="o-nhap"><span>Tên địa điểm</span>
          <input required minLength={3} maxLength={120} {...o("ten")} placeholder="Tên chính thức, vd Bảo tàng Điêu khắc Chăm" />
        </label>
        <div className="o-nhap">
          <span>Vị trí – bấm trên bản đồ, hoặc dán tọa độ từ Google Maps / OpenStreetMap</span>
          <BanDoChon tam={gy?.tam} diem={co_toa_do ? { lat: +f.lat, lon: +f.lon } : null}
                     onChon={(lat, lon) => datF((x) => ({ ...x, lat: String(lat), lon: String(lon) }))} />
          <div className="luoi-sua">
            <input inputMode="decimal" required placeholder="Vĩ độ (lat)" aria-label="Vĩ độ" {...o("lat")}
                   onPaste={(e) => { const s = e.clipboardData.getData("text"); if (/[,;]/.test(s)) { e.preventDefault(); danToaDo(s); } }} />
            <input inputMode="decimal" required placeholder="Kinh độ (lon)" aria-label="Kinh độ" {...o("lon")} />
          </div>
          {co_toa_do && gy?.km_tam != null && <span className="nho">Cách trung tâm vùng {gy.km_tam} km.</span>}
          {gy?.gan?.length > 0 && (
            <span className="nho canh-bao-chu">
              <BT e="⚠" /> Đã có điểm gần đây: {gy.gan.map((x) => `${x.ten} (${x.m} m)`).join(", ")} – kiểm tra có phải cùng một nơi không.
            </span>
          )}
        </div>
        <div className="luoi-sua">
          <label className="o-nhap"><span>Thời lượng tham quan (phút)</span>
            <input type="number" min={10} max={600} required {...o("phut")} placeholder={g ? String(g.phut) : ""} />
          </label>
          <label className="o-nhap"><span>Mở cửa</span><input type="time" required {...o("mo")} /></label>
          <label className="o-nhap"><span>Đóng cửa</span><input type="time" required {...o("dong")} /></label>
          <label className="o-nhap"><span>Giá vé người lớn (đ, 0 = miễn phí)</span>
            <input type="number" min={0} step={1000} required {...o("gia_ve")} />
          </label>
        </div>
        {g && (
          <p className="nho">
            Gợi ý từ {g.so_diem} điểm “{f.nhom}” trong vùng: {g.phut} phút, {g.mo}–{g.dong}, giá vé trung vị {tien(g.gia_ve)}.{" "}
            <button type="button" className="nut nut-nho nut-trong" onClick={dungGoiY}>Điền thời lượng và giờ gợi ý</button>
          </p>
        )}
        <fieldset className="o-nhap nhom-chon">
          <legend>Ngày nghỉ trong tuần</legend>
          {THU_NGHI.map(([k, t]) => (
            <label key={k} className="chon-nho">
              <input type="checkbox" checked={f.nghi.includes(k)}
                     onChange={(e) => datF({ ...f, nghi: e.target.checked ? [...f.nghi, k] : f.nghi.filter((x) => x !== k) })} /> {t}
            </label>
          ))}
        </fieldset>
        <fieldset className="o-nhap nhom-chon">
          <legend>Mức nổi tiếng (so với các điểm cùng vùng)</legend>
          {Object.entries(MUC_NOI_TIENG).map(([k, t]) => (
            <label key={k} className="chon-nho">
              <input type="radio" name="muc_noi_tieng" checked={f.muc_noi_tieng === k}
                     onChange={() => datF({ ...f, muc_noi_tieng: k })} /> {t}
            </label>
          ))}
        </fieldset>
        <label className="o-nhap"><span>Mô tả ngắn (giúp tìm theo câu, vd “tháp Chăm, tượng đá, phù hợp trẻ em”)</span>
          <textarea rows={2} maxLength={500} {...o("mo_ta")} />
        </label>
        <label className="o-nhap"><span>Nguồn (bắt buộc)</span>
          <input required minLength={4} maxLength={500} {...o("nguon")} placeholder="Trang chính thức / bảng giá tại cổng, ngày xem" />
        </label>
        <div><button className="nut nut-chinh nut-nho" disabled={ban}>Lưu địa điểm</button></div>
      </form>
      {!d ? <div className="the khung-cho" style={{ height: 120 }} /> : (
        <div className="bang-cuon">
          <table className="bang">
            <thead><tr><th>Địa điểm</th><th>Vùng</th><th>Giờ · vé</th><th>Trạng thái</th><th></th></tr></thead>
            <tbody>
              {d.ds.map((x) => (
                <tr key={x.id}>
                  <td><b>{x.ten}</b> <span className="nho">· {x.nhom}</span><br />
                    <span className="nho">{x.email_qt} · {thoiGian(x.t)} · nguồn: {x.nguon}</span></td>
                  <td className="nho">{vung_ten[x.vung] || x.vung}</td>
                  <td className="nho">{x.mo}–{x.dong}{x.nghi ? ` (nghỉ ${x.nghi.replaceAll(";", ", ")})` : ""} · {x.phut} phút<br />{tien(x.gia_ve)}</td>
                  <td><span className={"chip " + TT_MOI[x.trang_thai][1]}>{TT_MOI[x.trang_thai][0]}</span>
                    {x.trang_thai === "dang_dung" && x.vec_nguon === "trung_binh_loai" && (
                      <span className="nho" title="Máy chủ hiểu nghĩa câu chưa chạy lúc nạp – nạp lại khi máy chủ chạy để có vector riêng">
                        {" "}· vector tạm</span>)}</td>
                  <td>{x.con_hieu_luc ? (
                    <button className="nut nut-nho nut-trong" onClick={() => {
                      if (window.confirm(`Gỡ “${x.ten}”? Điểm bị loại khỏi gợi ý ngay.`)) {
                        qt.goDiaDiemMoi(x.id).then(() => (bao("Đã gỡ"), tai())).catch((e) => bao(e.message, "loi"));
                      }
                    }}>Gỡ</button>
                  ) : null}</td>
                </tr>
              ))}
              {!d.ds.length && <tr><td colSpan={5} className="nho">Chưa thêm địa điểm nào.</td></tr>}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}

// ---------------------------------------------------------------- nghi van du lieu (tu kiem tra)
const TEN_LUAT = { luu_tru: "🏨 Lưu trú / bất động sản", kinh_doanh: "🏪 Cơ sở kinh doanh", xa_vung: "📍 Xa vùng",
  trung: "👯 Có thể trùng", gio: "⏰ Giờ / thời lượng" };

function NghiVan({ bao, ds_vung, vung_ten }) {
  const [loc, datLoc] = useState({ vung: "", luat: "", gom_an: false });
  const [d, datD] = useState(null);
  const tai = useCallback(() => qt.nghiVan({ ...loc, gom_an: loc.gom_an ? "true" : "" }).then(datD)
    .catch((e) => bao(e.message, "loi")), [loc, bao]);
  useEffect(() => {
    tai();
  }, [tai]);
  async function loai(x) {
    try {
      await qt.suaDiaDiem({ vung: x.vung, ten: x.ten, truong: "loai_bo", gia_tri: "", ly_do: `tự kiểm tra: ${x.ly_do}` });
      bao(`Đã loại “${x.ten}” khỏi gợi ý`);
      tai();
    } catch (e) {
      bao(e.message, "loi");
    }
  }
  async function boQua(x) {
    try {
      await qt.boQuaNghiVan({ vung: x.vung, ten: x.ten, luat: x.luat });
      bao("Đã đánh dấu không phải lỗi");
      tai();
    } catch (e) {
      bao(e.message, "loi");
    }
  }
  return (
    <div>
      <p className="nho">
        Luật kiểm tra tự động (không phải mô hình) tìm điểm có thể sai: tên giống khách sạn / căn hộ / cửa hàng, tọa độ xa
        bất thường, điểm trùng, thời lượng dài hơn giờ mở cửa. Mỗi dòng là <b>nghi vấn</b> – bạn quyết định loại khỏi gợi
        ý, sửa trong tab Địa điểm, hoặc đánh dấu “không phải lỗi” (không hiện lại).
      </p>
      <div className="thanh-loc">
        <select value={loc.vung} onChange={(e) => datLoc({ ...loc, vung: e.target.value })} aria-label="Vùng">
          <option value="">Mọi vùng</option>
          {ds_vung.map((v) => <option key={v.ma} value={v.ma}>{v.ten}</option>)}
        </select>
        <select value={loc.luat} onChange={(e) => datLoc({ ...loc, luat: e.target.value })} aria-label="Loại nghi vấn">
          <option value="">Mọi loại{d ? ` (${Object.values(d.dem).reduce((a, b) => a + b, 0)})` : ""}</option>
          {Object.entries(TEN_LUAT).map(([k, t]) => <option key={k} value={k}>{boBieuTuong(t)}{d?.dem[k] ? ` (${d.dem[k]})` : ""}</option>)}
        </select>
        <label className="chon-nho"><input type="checkbox" checked={loc.gom_an}
          onChange={(e) => datLoc({ ...loc, gom_an: e.target.checked })} /> Gồm cả điểm đang ẩn</label>
      </div>
      {!d ? <div className="the khung-cho" style={{ height: 160 }} /> : (
        <div className="bang-cuon">
          <table className="bang">
            <thead><tr><th>Địa điểm</th><th>Vùng</th><th>Nghi vấn</th><th></th></tr></thead>
            <tbody>
              {d.ds.map((x) => (
                <tr key={x.ma + x.luat}>
                  <td><b>{x.ten}</b> <span className="nho">· {x.nhom}{x.an ? " · đang ẩn" : ""}</span>
                    <br /><a className="nho" href={`https://www.openstreetmap.org/?mlat=${x.lat}&mlon=${x.lon}#map=17/${x.lat}/${x.lon}`}
                             target="_blank" rel="noreferrer">xem vị trí ↗</a></td>
                  <td className="nho">{vung_ten[x.vung] || x.vung}</td>
                  <td>{bt(TEN_LUAT[x.luat])}<br /><span className="nho">{x.chi_tiet}</span></td>
                  <td style={{ whiteSpace: "nowrap" }}>
                    <button className="nut nut-nho nut-nguy" onClick={() => loai(x)}>Loại khỏi gợi ý</button>{" "}
                    <button className="nut nut-nho nut-trong" onClick={() => boQua(x)}>Không phải lỗi</button>
                  </td>
                </tr>
              ))}
              {!d.ds.length && <tr><td colSpan={4} className="nho">Không còn nghi vấn nào <BT e="✅" /></td></tr>}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}

// ---------------------------------------------------------------- chat luong goi y theo vung
const pt = (x) => (x == null ? "–" : `${Math.round(x * 100)} %`);

function ChatLuong({ bao, onDen }) {
  const [d, datD] = useState(null);
  useEffect(() => {
    qt.chatLuong().then(datD).catch((e) => bao(e.message, "loi"));
  }, [bao]);
  if (!d) return <div className="the khung-cho" style={{ height: 240 }} />;
  const t = d.tong;
  const canRaSoat = d.vung
    .map((v) => ({ ...v, viec_cho: (v.bao_loi || 0) + (v.nghi_van || 0) + (v.gia_can_kiem || 0) }))
    .filter((v) => v.viec_cho > 0 || (v.ty_le_bo != null && v.ty_le_bo >= 0.3))
    .sort((a, b) => b.viec_cho - a.viec_cho || (b.ty_le_bo || 0) - (a.ty_le_bo || 0) || a.ten.localeCompare(b.ten, "vi"));
  return (
    <div>
      <p className="nho">
        Số liệu <b>mô tả</b> từ nhật ký ẩn danh (chỉ phiên đã đồng ý ghi): mỗi điểm AI xếp vào lịch, người dùng giữ, bỏ hay
        đổi. Tỷ lệ bỏ cao → điểm / vùng nên xem lại (giá, giờ, mô tả sai, hoặc gợi ý không hợp). Không có nhóm đối chứng nên
        không dùng để đánh giá mô hình. Tỷ lệ chỉ tính khi điểm / vùng hiện ≥ {d.toi_thieu_hien} lần.
      </p>
      <div className="luoi-so">
        <OSo nhan="Lịch đã tạo (có ghi)" so={t.so_lich} />
        <OSo nhan="Lượt điểm hiện trong lịch" so={t.hien} />
        <OSo nhan="Bỏ / đổi" so={t.bo + t.doi} phu={t.hien ? pt((t.bo + t.doi) / t.hien) + " số lượt hiện" : ""} />
        <OSo nhan="Người dùng tự thêm điểm" so={t.them} />
      </div>
      <h3 className="qt-nhom">Hàng đợi rà soát theo vùng</h3>
      <p className="nho">
        Xếp theo tổng báo lỗi chờ, nghi vấn dữ liệu và giá cần kiểm. Tỷ lệ bỏ / đổi cao là tín hiệu để xem lại, không tự kết luận dữ liệu sai.
      </p>
      <div className="bang-cuon">
        <table className="bang">
          <thead><tr><th>Vùng</th><th className="phai">Việc cần rà soát</th><th className="phai">Báo lỗi chờ</th>
            <th className="phai">Nghi vấn dữ liệu</th><th className="phai">Giá cần kiểm</th><th className="phai">Bỏ / đổi</th>
            <th className="phai">Tỷ lệ bỏ</th></tr></thead>
          <tbody>
            {canRaSoat.map((v) => (
              <tr key={v.ma}>
                <td>{v.ten}</td><td className="phai"><b>{v.viec_cho}</b></td>
                <td className="phai">{v.bao_loi ? <button className="nut-lien-ket" onClick={() => onDen("bao_loi")}>{v.bao_loi}</button> : 0}</td>
                <td className="phai">{v.nghi_van ? <button className="nut-lien-ket" onClick={() => onDen("nghi_van")}>{v.nghi_van}</button> : 0}</td>
                <td className="phai">{v.gia_can_kiem ? <button className="nut-lien-ket" onClick={() => onDen("gia_ve")}>{v.gia_can_kiem}</button> : 0}</td>
                <td className="phai">{v.bo + v.doi}</td>
                <td className="phai">{v.ty_le_bo != null && v.ty_le_bo >= 0.3 ? <b className="canh-chu">{pt(v.ty_le_bo)}</b> : pt(v.ty_le_bo)}</td>
              </tr>
            ))}
            {!canRaSoat.length && <tr><td colSpan={7} className="nho">Chưa có vùng nào có việc cần rà soát.</td></tr>}
          </tbody>
        </table>
      </div>
      <h3 className="qt-nhom">Điểm hay bị bỏ / đổi nhất</h3>
      {d.diem_bi_bo.length ? (
        <div className="bang-cuon">
          <table className="bang">
            <thead><tr><th>Địa điểm</th><th>Vùng</th><th className="phai">Hiện</th><th className="phai">Bỏ</th>
              <th className="phai">Đổi</th><th className="phai">Tỷ lệ</th></tr></thead>
            <tbody>
              {d.diem_bi_bo.map((x) => (
                <tr key={x.vung + x.ten}><td>{x.ten}</td><td className="nho">{x.ten_vung}</td><td className="phai">{x.hien}</td>
                  <td className="phai">{x.bo}</td><td className="phai">{x.doi}</td><td className="phai">{pt(x.ty_le_bo)}</td></tr>
              ))}
            </tbody>
          </table>
        </div>
      ) : <p className="nho">Chưa đủ dữ liệu (cần điểm hiện ≥ {d.toi_thieu_hien} lần và có lượt bỏ / đổi).</p>}
    </div>
  );
}

// ---------------------------------------------------------------- sao luu / khoi phuc
function SaoLuu({ bao }) {
  const [d, datD] = useState(null);
  const [ban, datBan] = useState(false);
  const tai = useCallback(() => qt.dsSaoLuu().then(datD).catch((e) => bao(e.message, "loi")), [bao]);
  useEffect(() => {
    tai();
  }, [tai]);
  async function taoMoi() {
    datBan(true);
    try {
      const r = await qt.saoLuu();
      bao(`Đã sao lưu: ${r.ten}`);
      tai();
    } catch (e) {
      bao(e.message, "loi");
    } finally {
      datBan(false);
    }
  }
  async function khoiPhuc(ten) {
    const x = window.prompt(`KHÔI PHỤC sẽ ghi đè toàn bộ tài khoản, lịch đã lưu, chỉnh sửa dữ liệu… bằng bản “${ten}”.\n`
      + "Bản hiện tại được tự sao lưu trước. Bạn có thể bị đăng xuất nếu phiên đăng nhập không có trong bản cũ.\n\n"
      + "Gõ lại đúng tên bản sao lưu để xác nhận:");
    if (x == null) return;
    datBan(true);
    try {
      const r = await qt.khoiPhuc(ten, x.trim());
      bao(`Đã khôi phục (${r.nguoi_dung} người dùng, ${r.lich} lịch). Bản trước đó: ${r.truoc}. Đang nạp lại dữ liệu…`);
      tai();
    } catch (e) {
      bao(e.message, "loi");
    } finally {
      datBan(false);
    }
  }
  const kb = (n) => (n > 1048576 ? `${(n / 1048576).toFixed(1)} MB` : `${Math.ceil(n / 1024)} KB`);
  return (
    <div>
      <p className="nho">
        Sao lưu CSDL tài khoản (người dùng, lịch đã lưu, đánh giá, chi tiêu, chỉnh sửa dữ liệu, giá theo mùa, địa điểm
        thêm…). Máy chủ tự sao lưu mỗi ngày; giữ {d?.giu ?? 30} bản gần nhất trong <code>ung_dung/du_lieu_app/sao_luu/</code>.
        Nên tải bản quan trọng về máy khác. Tệp có chứa mật khẩu đã băm – giữ kín.
      </p>
      <div><button className="nut nut-chinh nut-nho" disabled={ban} onClick={taoMoi}><BT e="💾" /> Sao lưu ngay</button></div>
      {!d ? <div className="the khung-cho" style={{ height: 120 }} /> : (
        <div className="bang-cuon" style={{ marginTop: 12 }}>
          <table className="bang">
            <thead><tr><th>Bản sao lưu</th><th>Lúc</th><th className="phai">Kích thước</th><th></th></tr></thead>
            <tbody>
              {d.ds.map((x) => (
                <tr key={x.ten}>
                  <td><code>{x.ten}</code></td><td className="nho">{thoiGian(x.t)}</td>
                  <td className="phai nho">{kb(x.kich_thuoc)}</td>
                  <td style={{ whiteSpace: "nowrap" }}>
                    <a className="nut nut-nho nut-trong" href={qt.linkSaoLuu(x.ten)} download><BT e="⬇" /> Tải</a>{" "}
                    <button className="nut nut-nho nut-nguy" disabled={ban} onClick={() => khoiPhuc(x.ten)}>Khôi phục</button>
                  </td>
                </tr>
              ))}
              {!d.ds.length && <tr><td colSpan={4} className="nho">Chưa có bản sao lưu.</td></tr>}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}

// ---------------------------------------------------------------- chuyen lien vung co nguon
const PT_LV = { may_bay: "✈️ Máy bay", tau_hoa: "🚆 Tàu hỏa", xe_khach: "🚌 Xe khách / limousine", tau_thuy: "⛴️ Tàu / phà" };

function LienVung({ bao, ds_vung, vung_ten }) {
  const trong = { tu_vung: "", den_vung: "", phuong_tien: "may_bay", hang: "", gio_di: "", thoi_luong: "", gia: "",
    ngay_chay: [], nguon: "", ngay_kiem_tra: homNay(), hai_chieu: true };
  const [f, datF] = useState(trong);
  const [ds, datDs] = useState(null);
  const [ban, datBan] = useState(false);
  const tai = useCallback(() => qt.lienVung().then((r) => datDs(r.ds)).catch((e) => bao(e.message, "loi")), [bao]);
  useEffect(() => {
    tai();
  }, [tai]);
  useEffect(() => {
    if (!f.tu_vung && ds_vung.length > 1) datF((x) => ({ ...x, tu_vung: ds_vung[0].ma, den_vung: ds_vung[1].ma }));
  }, [ds_vung, f.tu_vung]);
  const o = (k) => ({ value: f[k], onChange: (e) => datF({ ...f, [k]: e.target.value }) });
  async function luu(e) {
    e.preventDefault();
    datBan(true);
    try {
      await qt.themLienVung({ ...f, thoi_luong: +f.thoi_luong, gia: +f.gia });
      bao("Đã lưu – áp dụng ngay cho lịch lập sau");
      datF({ ...trong, tu_vung: f.tu_vung, den_vung: f.den_vung });
      tai();
    } catch (e2) {
      bao(e2.message, "loi");
    } finally {
      datBan(false);
    }
  }
  return (
    <div>
      <p className="nho">
        Khi chưa có chuyến ở đây, chặng nối hai vùng là <b>ước lượng</b> theo quãng đường (~1.100 đ/km/người; máy bay
        ~1,5 triệu). Nhập chuyến thật (giá, thời gian, giờ khởi hành, nguồn) để lịch dùng số liệu có nguồn – ưu tiên cùng
        loại phương tiện với ước lượng, rẻ nhất trước; người dùng thấy cả các lựa chọn khác.
      </p>
      <form className="the bieu-mau-doc bieu-mau-dd" onSubmit={luu}>
        <div className="luoi-sua">
          <label className="o-nhap"><span>Từ vùng</span>
            <select {...o("tu_vung")}>{ds_vung.map((v) => <option key={v.ma} value={v.ma}>{v.ten}</option>)}</select></label>
          <label className="o-nhap"><span>Đến vùng</span>
            <select {...o("den_vung")}>{ds_vung.map((v) => <option key={v.ma} value={v.ma}>{v.ten}</option>)}</select></label>
          <label className="o-nhap"><span>Phương tiện</span>
            <select {...o("phuong_tien")}>{Object.entries(PT_LV).map(([k, t]) => <option key={k} value={k}>{boBieuTuong(t)}</option>)}</select></label>
          <label className="o-nhap"><span>Hãng / nhà xe</span><input maxLength={80} {...o("hang")} /></label>
        </div>
        <div className="luoi-sua">
          <label className="o-nhap"><span>Giờ khởi hành (tùy chọn)</span><input type="time" {...o("gio_di")} /></label>
          <label className="o-nhap"><span>Thời gian trên xe / tàu / máy bay (phút)</span>
            <input type="number" min={10} max={2880} required {...o("thoi_luong")} /></label>
          <label className="o-nhap"><span>Giá / người / chiều (đ)</span>
            <input type="number" min={1000} step={1000} required {...o("gia")} /></label>
          <label className="o-nhap"><span>Ngày kiểm tra</span><input type="date" required {...o("ngay_kiem_tra")} /></label>
        </div>
        <fieldset className="o-nhap nhom-chon">
          <legend>Ngày chạy (để trống = hằng ngày)</legend>
          {THU_NGHI.map(([k, t]) => (
            <label key={k} className="chon-nho">
              <input type="checkbox" checked={f.ngay_chay.includes(k)}
                     onChange={(e) => datF({ ...f, ngay_chay: e.target.checked ? [...f.ngay_chay, k] : f.ngay_chay.filter((x) => x !== k) })} /> {t}
            </label>
          ))}
        </fieldset>
        <label className="o-nhap"><span>Nguồn (bắt buộc)</span>
          <input required minLength={4} maxLength={500} {...o("nguon")} placeholder="vd trang đặt vé của hãng, ngày xem" /></label>
        <label className="chon-nho"><input type="checkbox" checked={f.hai_chieu}
          onChange={(e) => datF({ ...f, hai_chieu: e.target.checked })} /> Thêm cả chiều ngược lại (cùng giá, thời gian)</label>
        <div><button className="nut nut-chinh nut-nho" disabled={ban || f.tu_vung === f.den_vung}>Lưu chuyến</button></div>
      </form>
      {!ds ? <div className="the khung-cho" style={{ height: 120 }} /> : (
        <div className="bang-cuon">
          <table className="bang">
            <thead><tr><th>Chặng</th><th>Phương tiện</th><th className="phai">Giá / người</th><th>Thời gian</th><th>Nguồn</th><th></th></tr></thead>
            <tbody>
              {ds.map((x) => (
                <tr key={x.id}>
                  <td>{vung_ten[x.tu_vung] || x.tu_vung} → {vung_ten[x.den_vung] || x.den_vung}</td>
                  <td>{bt(PT_LV[x.phuong_tien])}{x.hang ? <span className="nho"> · {x.hang}</span> : null}</td>
                  <td className="phai">{tien(x.gia)}</td>
                  <td className="nho">{x.gio_di ? `${x.gio_di} · ` : ""}{x.thoi_luong} phút{x.ngay_chay ? ` · ${x.ngay_chay.replaceAll(";", ", ")}` : ""}</td>
                  <td className="nho">{x.nguon}<br />kiểm tra {ngayVN(x.ngay_kiem_tra)}</td>
                  <td><button className="nut nut-nho nut-trong"
                              onClick={() => qt.goLienVung(x.id).then(() => (bao("Đã gỡ"), tai())).catch((e) => bao(e.message, "loi"))}>Gỡ</button></td>
                </tr>
              ))}
              {!ds.length && <tr><td colSpan={6} className="nho">Chưa có chuyến nào – mọi chặng đang dùng ước lượng.</td></tr>}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}

// ten de doc cho loai su kien trong nhat ky an danh (ma ky thuat van hien khi re chuot)
const TEN_SU_KIEN = {
  hien_lich_trinh: "Điểm hiện trong lịch", hien_kham_pha: "Điểm hiện ở Khám phá", tim_kham_pha: "Tìm nơi đi bằng câu",
  chon_vung_tim: "Chọn vùng từ kết quả tìm", tao_lich: "Tạo lịch", nhap_cau: "Kể chuyến đi bằng một câu",
  hoi_tro_ly: "Hỏi trợ lý AI", giu: "Giữ điểm", bo: "Bỏ điểm", doi: "Đổi điểm", them: "Thêm điểm", chot: "Chốt lịch (mỗi điểm)",
  danh_gia: "Đánh giá lịch", sua_hieu_cau: "Sửa cách app hiểu câu", sua_bang_cau: "Sửa lịch bằng câu", sap_xep: "Kéo thả sắp xếp",
  hoan_tac: "Hoàn tác", luu: "Lưu điểm", bo_luu: "Bỏ lưu điểm", lich_loi: "Không đủ ngân sách", sua_nhanh: "Bấm sửa nhanh",
  chon_muc: "Chọn mức chi tiêu", lap_lai_hom_nay: "Lập lại hôm nay", lap_lai_du_bao: "Lập lại theo dự báo",
  ai_giup_gi: "Xem AI đã giúp gì", so_sanh_hien: "Xem so sánh hai lịch", hien_di_tiep: "Gợi ý “Đi tiếp đâu?”",
  chon_di_tiep: "Chọn gợi ý “Đi tiếp đâu?”",
};

export default function QuanTri({ bao }) {
  const { nd } = useTaiKhoan();
  const [muc, datMuc] = useState("tong_quan");
  const [ds_vung, datDsVung] = useState([]);
  useEffect(() => {
    if (nd?.vai_tro === "admin") qt.vung().then((r) => datDsVung(r.ds)).catch(() => {});
  }, [nd]);
  if (nd?.vai_tro !== "admin") {
    return <div className="hop-trong"><h2>Không có quyền truy cập</h2><p className="nho">Trang này chỉ dành cho quản trị viên.</p></div>;
  }
  const vung_ten = Object.fromEntries(ds_vung.map((v) => [v.ma, v.ten]));
  const TEN_MUC = { tong_quan: "📊 Tổng quan", hanh_vi: "🧭 Hành vi khách hàng", nguoi_dung: "👥 Người dùng", bao_loi: "⚠️ Báo lỗi",
    dia_diem: "📍 Địa điểm", them_dd: "➕ Thêm địa điểm", gia_ve: "💰 Giá vé", chi_phi: "🏨 Chi phí vùng", lien_vung: "🚆 Liên vùng",
    thong_bao: "📢 Thông báo", danh_gia: "💬 Đánh giá", chat_luong: "📈 Chất lượng", nghi_van: "🔍 Nghi vấn dữ liệu",
    sao_luu: "💾 Sao lưu", nhat_ky: "📜 Nhật ký", phan_hoi_ai: "🤖 Phản hồi trợ lý AI" };
  // 01/12/2026 (web/DESIGN.md): 15 muc gom 4 nhom tren THANH BEN (truoc: 15 tab xep 3 hang); dien thoai -> mot hang cuon ngang
  const NHOM_MUC = [["Theo dõi", ["tong_quan", "hanh_vi", "chat_luong", "danh_gia"]],
    ["Người dùng & phản hồi", ["nguoi_dung", "bao_loi", "phan_hoi_ai", "nhat_ky"]],
    ["Dữ liệu du lịch", ["dia_diem", "them_dd", "gia_ve", "chi_phi", "lien_vung", "nghi_van"]],
    ["Vận hành", ["thong_bao", "sao_luu"]]];
  return (
    <div className="trang-qt">
      <div className="dau-buoc">
        <div>
          <h1>Quản trị</h1>
          <p className="nho">Quản lý tài khoản, xử lý báo lỗi và sửa dữ liệu địa điểm (áp dụng ngay, không cần khởi động lại).</p>
        </div>
      </div>
      <div className="qt-khung">
      <nav className="qt-ben" aria-label="Mục quản trị">
        {NHOM_MUC.map(([ten_nhom, ds_k]) => (
          <div key={ten_nhom} className="qt-ben-nhom">
            <span className="qt-ben-ten" id={`qt-nhom-${ds_k[0]}`}>{ten_nhom}</span>
            <div role="tablist" aria-orientation="vertical" aria-labelledby={`qt-nhom-${ds_k[0]}`}>
              {ds_k.map((k) => (
                <button key={k} role="tab" aria-selected={muc === k} className={muc === k ? "dang-mo" : ""} onClick={() => datMuc(k)}>
                  {bt(TEN_MUC[k])}
                </button>
              ))}
            </div>
          </div>
        ))}
      </nav>
      <div className="qt-noi-dung">
      {muc === "tong_quan" && <TongQuan bao={bao} onDen={datMuc} />}
      {muc === "hanh_vi" && (
        <Suspense fallback={<div className="the khung-cho" style={{ height: 320 }} />}><HanhViKhachHang bao={bao} onDen={datMuc} ds_vung={ds_vung} /></Suspense>
      )}
      {muc === "nguoi_dung" && <NguoiDung bao={bao} />}
      {muc === "bao_loi" && <BaoLoi bao={bao} vung_ten={vung_ten} />}
      {muc === "dia_diem" && <DiaDiem bao={bao} ds_vung={ds_vung} />}
      {muc === "them_dd" && <ThemDiaDiem bao={bao} ds_vung={ds_vung} vung_ten={vung_ten} />}
      {muc === "gia_ve" && <GiaVe bao={bao} ds_vung={ds_vung} vung_ten={vung_ten} />}
      {muc === "chi_phi" && <ChiPhiQT bao={bao} ds_vung={ds_vung} />}
      {muc === "thong_bao" && <ThongBaoQT bao={bao} ds_vung={ds_vung} vung_ten={vung_ten} />}
      {muc === "danh_gia" && <DanhGia bao={bao} vung_ten={vung_ten} />}
      {muc === "lien_vung" && <LienVung bao={bao} ds_vung={ds_vung} vung_ten={vung_ten} />}
      {muc === "chat_luong" && <ChatLuong bao={bao} onDen={datMuc} />}
      {muc === "nghi_van" && <NghiVan bao={bao} ds_vung={ds_vung} vung_ten={vung_ten} />}
      {muc === "sao_luu" && <SaoLuu bao={bao} />}
      {muc === "nhat_ky" && <NhatKy bao={bao} />}
      {muc === "phan_hoi_ai" && <PhanHoiTroLy bao={bao} />}
      </div>
      </div>
    </div>
  );
}
