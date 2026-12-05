// PHAN TICH HANH VI KHACH HANG (27/11/2026) - the "Hành vi khách hàng" cua trang quan tri (/api/qt/hanh_vi). Nap rieng
// (React.lazy trong QuanTri.jsx) -> Recharts chi tai khi mo the nay. So lieu GOP tu nhat ky an danh cua phien da dong y
// ghi; cau tim chi hien khi >= 2 phien cung go. Bieu do: moi bieu do mot chuoi, mot mau (tieu de goi ten chuoi),
// co "Xem dạng bảng"; ban do nhiet gio x thu dung mot sac do (nhat -> dam) + cau tom tat gio cao diem.
import { useEffect, useState } from "react";
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { qt } from "./api.js";
import { TEN_CONG_CU } from "./TroLyAI.jsx";
import { BT } from "./bieu_tuong.jsx";

const KHOANG = [[7, "7 ngày"], [30, "30 ngày"], [90, "90 ngày"], [0, "Toàn bộ"]];
const THU = ["T2", "T3", "T4", "T5", "T6", "T7", "CN"];
const pt = (x) => (x == null ? "–" : `${Math.round(x * 100)} %`);
const so = (x) => (x == null ? "–" : Number(x).toLocaleString("vi-VN"));

// so voi ky truoc: so luong -> % thay doi; ty le -> diem phan tram. Mui ten + chu (khong chi dung mau).
function bienDoi(hien, truoc, kieu) {
  if (hien == null || truoc == null) return null;
  if (kieu === "ty_le") {
    const d = Math.round((hien - truoc) * 100);
    return d === 0 ? "= như kỳ trước" : `${d > 0 ? "▲" : "▼"} ${Math.abs(d)} điểm % so với kỳ trước`;
  }
  if (!truoc) return hien ? "▲ mới (kỳ trước 0)" : null;
  const d = Math.round(((hien - truoc) / truoc) * 100);
  return d === 0 ? "= như kỳ trước" : `${d > 0 ? "▲" : "▼"} ${Math.abs(d)} % so với kỳ trước (${so(truoc)})`;
}

function OSo({ nhan, gia_tri, phu, bien }) {
  return (
    <div className="o-so">
      <span className="nho">{nhan}</span>
      <b>{gia_tri ?? "–"}</b>
      {phu && <span className="nho">{phu}</span>}
      {bien && <span className="nho o-so-bien">{bien}</span>}
    </div>
  );
}

const TEN_THE = { chi_phi: "Chi phí vùng", dia_diem: "Địa điểm", chat_luong: "Chất lượng", thong_bao: "Thông báo" };
const BIEU_TUONG_ND = { canh: ["⚠️", "Cần chú ý"], tot: ["✅", "Tích cực"], tt: ["ℹ️", "Thông tin"] };

function NhanDinh({ ds, onDen }) {
  return (
    <div className="the the-than nhan-dinh">
      <h4>Nhận định tự động</h4>
      {ds.length ? (
        <ul className="nd-ds">
          {ds.map((x) => (
            <li key={x.chu} className={`nd-${x.muc}`}>
              <span aria-label={BIEU_TUONG_ND[x.muc][1]} title={BIEU_TUONG_ND[x.muc][1]}><BT e={BIEU_TUONG_ND[x.muc][0]} /></span>
              <span>{x.chu}</span>
              {x.den && onDen && (
                <button type="button" className="nut nut-nho nut-vien" onClick={() => onDen(x.den)}>
                  Mở thẻ {TEN_THE[x.den] || x.den} →
                </button>
              )}
            </li>
          ))}
        </ul>
      ) : <p className="nho">Chưa đủ dữ liệu để rút ra nhận định (mỗi nhận định cần ít nhất 5 phiên / lượt).</p>}
    </div>
  );
}

function ThanhNgang({ ds, rong_nhan = 150 }) {
  if (!ds?.length) return <p className="nho">Chưa có dữ liệu.</p>;
  const max = Math.max(1, ...ds.map((x) => x.so));
  const tong = ds.reduce((s, x) => s + x.so, 0);
  return (
    <div className="thanh-ngang">
      {ds.map((x) => (
        <div key={x.nhan} className="thanh-dong" style={{ gridTemplateColumns: `${rong_nhan}px 1fr 76px` }}>
          <span className="nho">{x.nhan}</span>
          <div className="thanh-nen"><div style={{ width: `${(x.so / max) * 100}%` }} /></div>
          <b>{x.so}<span className="nho"> · {pt(tong ? x.so / tong : null)}</span></b>
        </div>
      ))}
    </div>
  );
}

function GoiY({ active, payload, label, don_vi }) {
  if (!active || !payload?.length) return null;
  return (
    <div className="bd-goi-y">
      <b>{so(payload[0].value)} {don_vi}</b>
      <span>{label}</span>
    </div>
  );
}

// bieu do cot dem theo ngay - mot chuoi
function CotTheoNgay({ ds, khoa, ten, don_vi, mau }) {
  const [bang, datBang] = useState(false);
  const du_lieu = ds.map((x) => ({ nhan: `${x.ngay.slice(8, 10)}/${x.ngay.slice(5, 7)}`, gia_tri: x[khoa] }));
  const cao = Math.max(0, ...du_lieu.map((x) => x.gia_tri));
  return (
    <figure className="bd-khung">
      <figcaption className="bd-dau">
        <b>{ten} <span className="nho">(cao nhất {so(cao)} {don_vi} / ngày)</span></b>
        <button type="button" className="nut-chu nho" onClick={() => datBang(!bang)} aria-pressed={bang}>
          {bang ? "Xem biểu đồ" : "Xem dạng bảng"}
        </button>
      </figcaption>
      {bang ? (
        <div className="bang-cuon" style={{ maxHeight: 220 }}>
          <table className="bang bang-gon">
            <tbody>
              {du_lieu.filter((x) => x.gia_tri > 0).map((x) => (
                <tr key={x.nhan}><td>{x.nhan}</td><td className="phai">{so(x.gia_tri)}</td></tr>
              ))}
            </tbody>
          </table>
        </div>
      ) : (
        <div className="bd-ve" style={{ height: 170 }}>
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={du_lieu} margin={{ top: 10, right: 8, bottom: 0, left: 0 }} accessibilityLayer>
              <CartesianGrid vertical={false} stroke="var(--bd-luoi)" />
              <XAxis dataKey="nhan" tickLine={false} axisLine={{ stroke: "var(--bd-truc)" }} interval="preserveStartEnd"
                     minTickGap={18} tick={{ fill: "var(--chu-phu)", fontSize: 12 }} />
              <YAxis allowDecimals={false} width={34} tickLine={false} axisLine={false}
                     tick={{ fill: "var(--chu-phu)", fontSize: 12 }} />
              <Tooltip cursor={{ fill: "var(--bd-con-tro)" }} content={<GoiY don_vi={don_vi} />} />
              <Bar dataKey="gia_tri" name={ten} fill={mau} maxBarSize={18} radius={[4, 4, 0, 0]} isAnimationActive={false} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      )}
    </figure>
  );
}

function BanDoNhiet({ m, cao_diem }) {
  const max = Math.max(1, ...m.flat());
  const tong = m.flat().reduce((s, x) => s + x, 0);
  return (
    <div className="the the-than">
      <h4>Giờ hoạt động trong tuần <span className="nho">({so(tong)} thao tác)</span></h4>
      <p className="nho">
        {cao_diem.length
          ? "Cao điểm: " + cao_diem.map((c) => `${THU[c.thu]} ${c.gio}h–${c.gio + 1}h (${c.so})`).join(" · ")
          : "Chưa có thao tác trong khoảng này."}
      </p>
      <div className="nhiet" role="img"
           aria-label={`Bản đồ nhiệt số thao tác theo thứ và giờ. ${cao_diem.length ? "Cao điểm " + cao_diem.map((c) => `${THU[c.thu]} ${c.gio} giờ`).join(", ") : ""}`}>
        <span />
        {Array.from({ length: 24 }, (_, g) => <span key={g} className="nhiet-gio">{g % 3 === 0 ? g : ""}</span>)}
        {m.map((hang, t) => [
          <span key={`t${t}`} className="nhiet-thu">{THU[t]}</span>,
          ...hang.map((v, g) => (
            <span key={`${t}-${g}`} className="nhiet-o" title={`${THU[t]} ${g}h–${g + 1}h: ${v} thao tác`}
                  style={{ opacity: v ? 0.15 + 0.85 * (v / max) : 1, background: v ? "var(--chinh)" : "var(--mat-2)" }} />
          )),
        ])}
      </div>
      <div className="nhiet-chu-giai nho" aria-hidden="true">
        <span>ít</span><i style={{ opacity: 0.2 }} /><i style={{ opacity: 0.5 }} /><i style={{ opacity: 0.8 }} /><i /><span>nhiều</span>
      </div>
    </div>
  );
}

function Pheu({ ds }) {
  return (
    <div className="the the-than">
      <h4>Phễu sử dụng</h4>
      <p className="nho">Mỗi bước là số phiên đã đi tới bước đó; % trong ngoặc là tỷ lệ so với bước ngay trước.</p>
      <div className="pheu">
        {ds.map((b, i) => (
          <div key={b.buoc} className="pheu-dong">
            <span className="pheu-ten"><span className="pheu-so-thu">{i + 1}</span>{b.buoc}</span>
            <div className="thanh-nen"><div style={{ width: `${(b.ty_le_dau ?? 0) * 100}%` }} /></div>
            <b>{so(b.so)} <span className="nho">{b.ty_le_buoc != null ? `(${pt(b.ty_le_buoc)})` : ""}</span></b>
          </div>
        ))}
      </div>
    </div>
  );
}

function DsCau({ tieu_de, ds, nguong, trong }) {
  return (
    <div className="the the-than">
      <h4>{tieu_de}</h4>
      {ds.length ? (
        <ol className="ds-cau">
          {ds.map((x) => <li key={x.cau}><span>“{x.cau}”</span><span className="nho">{x.so_phien} phiên</span></li>)}
        </ol>
      ) : <p className="nho">{trong}</p>}
      <p className="nho">Chỉ hiện câu được ít nhất {nguong} phiên khác nhau gõ (bảo vệ riêng tư).</p>
    </div>
  );
}

export default function HanhViKhachHang({ bao, onDen, ds_vung = [] }) {
  const [ngay, datNgay] = useState(30);
  const [vung, datVung] = useState("");
  const [d, datD] = useState(null);
  useEffect(() => {
    datD(null);
    qt.hanhVi(ngay, vung).then(datD).catch((e) => bao(e.message, "loi"));
  }, [ngay, vung, bao]);
  return (
    <div className="qt-hanh-vi">
      <div className="hang-nut qt-khoang" role="group" aria-label="Khoảng thời gian">
        {KHOANG.map(([n, t]) => (
          <button key={n} className={`nut nut-nho ${ngay === n ? "nut-chinh" : "nut-vien"}`} aria-pressed={ngay === n}
                  onClick={() => datNgay(n)}>{t}</button>
        ))}
        <label className="qt-loc-vung">
          <span className="nho">Vùng</span>
          <select value={vung} onChange={(e) => datVung(e.target.value)} aria-label="Lọc theo vùng">
            <option value="">Tất cả vùng</option>
            {ds_vung.map((v) => <option key={v.ma} value={v.ma}>{v.ten}</option>)}
          </select>
        </label>
        <a className="nut nut-nho nut-vien" href={qt.linkXuatHanhVi(ngay, vung)}><BT e="⬇" /> Tải báo cáo (CSV)</a>
        {d && <span className="nho">Từ {d.khoang.tu?.split("-").reverse().join("/") ?? "–"} đến {d.khoang.den.split("-").reverse().join("/")}
          {d.khoang.ten_vung ? ` · phiên quan tâm ${d.khoang.ten_vung}` : ""}</span>}
      </div>
      <p className="nho">
        Số liệu <b>gộp</b> từ nhật ký ẩn danh, chỉ gồm phiên người dùng đã tích “đồng ý ghi” (rút lại đồng ý → phiên bị bỏ
        khỏi mọi số liệu). Không có tên, email hay vị trí; nội dung câu hỏi trợ lý AI không được ghi.
      </p>
      {!d ? <div className="the khung-cho" style={{ height: 320 }} /> : (
        <NoiDung d={d} onDen={onDen} />
      )}
    </div>
  );
}

// 🤖 MO HINH GOI Y (01/12/2026): ban dang dung (tep cau hinh + ban may chu dang chay - lech -> nhac khoi dong lai), du
// lieu hoc, danh gia ngoai tuyen; bang phan ung cua nguoi dung that THEO PHIEN BAN (ty le bo / doi diem, chot, sao,
// "Di tiep dau?" co chon + MRR thuc te). So sanh truoc / sau, khong phai thu nghiem ngau nhien (ghi ro tren bang).
const NGUONG_PB = 5;
const ngayVn = (s) => (/^\d{4}-\d{2}-\d{2}$/.test(s || "") ? s.split("-").reverse().join("/") : s || "–");
const sx = (x) => (x == null ? "–" : String(x).replace(".", ","));

function MoHinhGoiY({ m }) {
  const tt = m?.thong_tin || {};
  const ds = m?.theo_phien_ban || [];
  const dang = tt.dang_chay || tt.phien_ban;
  const lech = tt.phien_ban && tt.dang_chay && tt.phien_ban !== tt.dang_chay;
  const dg = tt.danh_gia_C || {};
  return (
    <>
      <h3 className="qt-nhom">Mô hình gợi ý điểm (mô-đun 1 khi dùng thật)</h3>
      <div className="the the-than">
        <h4>Bản đang dùng: {ngayVn(dang)}</h4>
        {lech && (
          <p className="loi-chu" role="alert">
            Tệp mô hình là bản {ngayVn(tt.phien_ban)} nhưng máy chủ vẫn chạy bản {ngayVn(tt.dang_chay)} – khởi động lại máy chủ để dùng bản mới.
          </p>
        )}
        <ul className="nho ds-gon">
          <li>Dùng cho: chọn điểm khi lập lịch và “<BT e="🧭" /> Đi tiếp đâu?”{tt.lai ? `; nút “Đổi” dùng mô hình lai (bản ${ngayVn(tt.lai.phien_ban)})` : ""}.</li>
          {tt.so_hanh_trinh_train != null && (
            <li>
              Học từ {so(tt.so_hanh_trinh_train)} hành trình ({so(tt.so_hanh_trinh_tu_tuc)} của du khách tự túc)
              {tt.du_lieu_them === "them_commons" ? ", gồm ảnh Wikimedia Commons chụp 2004–2014" : ""}
              {tt.trong_so_tu_tuc ? `, ưu tiên tình huống du khách tự túc ×${sx(tt.trong_so_tu_tuc)}` : ""}; {so(tt.so_cay)} cây.
            </li>
          )}
          {dg.NDCG10_tu_tuc != null && (
            <li>Đánh giá ngoại tuyến (tập C, nhóm du khách tự túc): NDCG@10 {sx(dg.NDCG10_tu_tuc)} so với {sx(dg.NDCG10_tu_tuc_goc)} của bản trước.</li>
          )}
          {tt.truoc_do?.ngay && (
            <li>Bản trước: {ngayVn(tt.truoc_do.ngay)} ({so(tt.truoc_do.n_estimators)} cây), sao lưu ở <code>{tt.truoc_do.sao_luu}</code>.</li>
          )}
        </ul>
      </div>
      {ds.length ? (
        <div className="bang-cuon">
          <table className="bang bang-pb">
            <caption className="nho">
              Phản ứng của người dùng thật theo phiên bản – so sánh trước / sau (khác thời điểm, khác người dùng), chưa phải
              thử nghiệm ngẫu nhiên. Dòng mờ: chưa đủ {NGUONG_PB} lịch hoặc {NGUONG_PB} lượt gợi ý.
            </caption>
            <thead>
              <tr><th>Phiên bản</th><th className="phai">Lịch</th><th className="phai">Điểm bị bỏ / đổi</th>
                <th className="phai">Lịch có bỏ / đổi</th><th className="phai">Chốt</th><th className="phai">Sao TB</th>
                <th className="phai">Lượt “Đi tiếp đâu?”</th><th className="phai">Có chọn</th><th className="phai">MRR</th></tr>
            </thead>
            <tbody>
              {ds.map((x) => (
                <tr key={x.phien_ban} className={x.du_du_lieu ? "" : "dong-mo"}>
                  <td>{x.phien_ban === "chua_ghi" ? "Trước khi ghi phiên bản" : `Bản ${ngayVn(x.phien_ban)}`}
                    {x.phien_ban === dang ? " (đang dùng)" : ""}</td>
                  <td className="phai">{so(x.lich)}</td>
                  <td className="phai">{pt(x.ty_le_bo_doi)} <span className="nho">({so(x.bo_doi)}/{so(x.diem)})</span></td>
                  <td className="phai">{pt(x.ty_le_lich_bo_doi)}</td>
                  <td className="phai">{pt(x.ty_le_chot)}</td>
                  <td className="phai">{x.sao_tb != null ? `${sx(x.sao_tb)} ★ (${x.so_danh_gia})` : "–"}</td>
                  <td className="phai">{so(x.goi_y)}</td>
                  <td className="phai">{pt(x.ty_le_chon_goi_y)}</td>
                  <td className="phai">{sx(x.mrr_goi_y)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ) : <p className="nho">Chưa có lịch hay lượt gợi ý nào ghi phiên bản mô hình trong khoảng này.</p>}
    </>
  );
}

function NoiDung({ d, onDen }) {
  const k = d.kpi;
  const kt = d.kpi_truoc;
  const tk = d.tim_kiem;
  const hc = d.hieu_cau;
  const tl = d.tro_ly;
  if (!k.phien) {
    return (
      <>
        <div className="hop-trong"><p>Chưa có phiên nào đồng ý ghi trong khoảng thời gian {d.khoang.ten_vung ? `này cho ${d.khoang.ten_vung}` : "này"}.</p></div>
        <MoHinhGoiY m={d.mo_hinh} />
      </>
    );
  }
  return (
    <>
      <NhanDinh ds={d.nhan_dinh || []} onDen={onDen} />
      <h3 className="qt-nhom">Tổng quan{kt ? ` (so với ${d.khoang.ngay} ngày liền trước)` : ""}</h3>
      <div className="luoi-so">
        <OSo nhan="Phiên hoạt động" gia_tri={so(k.phien)} phu={`${so(k.phien_quay_lai)} quay lại ≥ 2 ngày (${pt(k.ty_le_quay_lai)})`}
             bien={kt && bienDoi(k.phien, kt.phien, "so")} />
        <OSo nhan="Phiên nhận được lịch" gia_tri={so(k.phien_co_lich)} phu={`${pt(k.ty_le_co_lich)} số phiên`}
             bien={kt && bienDoi(k.ty_le_co_lich, kt.ty_le_co_lich, "ty_le")} />
        <OSo nhan="Lịch trình đã tạo" gia_tri={so(k.lich)} phu={k.lich_moi_phien != null ? `${String(k.lich_moi_phien).replace(".", ",")} lịch / phiên có lịch` : ""}
             bien={kt && bienDoi(k.lich, kt.lich, "so")} />
        <OSo nhan="Chỉnh lịch sau khi lập" gia_tri={pt(k.ty_le_tuong_tac)} phu="số phiên có lịch"
             bien={kt && bienDoi(k.ty_le_tuong_tac, kt.ty_le_tuong_tac, "ty_le")} />
        <OSo nhan="Chốt / đánh giá lịch" gia_tri={pt(k.ty_le_chot)}
             phu={k.sao_tb != null ? `${k.so_danh_gia} đánh giá · TB ${String(k.sao_tb).replace(".", ",")} ★` : "chưa có đánh giá"}
             bien={kt && bienDoi(k.ty_le_chot, kt.ty_le_chot, "ty_le")} />
        <OSo nhan="Yêu cầu không lập được" gia_tri={so(k.lich_loi)}
             phu={`${pt(k.ty_le_lich_loi)} số yêu cầu · ${so(d.sua_nhanh.so)} lần bấm sửa nhanh`}
             bien={kt && bienDoi(k.ty_le_lich_loi, kt.ty_le_lich_loi, "ty_le")} />
      </div>
      <Pheu ds={d.pheu} />
      <h3 className="qt-nhom">Xu hướng</h3>
      <div className="luoi luoi-hv">
        <CotTheoNgay ds={d.theo_ngay} khoa="phien" ten="Phiên hoạt động theo ngày" don_vi="phiên" mau="var(--chinh)" />
        <CotTheoNgay ds={d.theo_ngay} khoa="lich" ten="Lịch trình tạo theo ngày" don_vi="lịch" mau="var(--chinh)" />
      </div>
      <BanDoNhiet m={d.gio_thu} cao_diem={d.cao_diem} />

      <h3 className="qt-nhom">Vùng được quan tâm</h3>
      {d.vung.length ? (
        <div className="bang-cuon">
          <table className="bang">
            <thead><tr><th>Vùng</th><th className="phai">Lịch đã tạo</th><th className="phai">Chốt / đánh giá</th>
              <th className="phai">Tỷ lệ chốt</th><th className="phai">Được chọn từ kết quả tìm</th>
              <th className="phai">Không đủ ngân sách</th></tr></thead>
            <tbody>
              {d.vung.map((v) => (
                <tr key={v.ma}><td>{v.ten}</td><td className="phai">{v.lich}</td><td className="phai">{v.chot}</td>
                  <td className="phai">{pt(v.ty_le_chot)}</td><td className="phai">{v.chon_tim}</td>
                  <td className="phai">{v.khong_du_ngan_sach || 0}</td></tr>
              ))}
            </tbody>
          </table>
        </div>
      ) : <p className="nho">Chưa có lịch nào.</p>}

      <h3 className="qt-nhom">Hồ sơ chuyến đi (mỗi yêu cầu lập lịch)</h3>
      <div className="luoi luoi-hv">
        <div className="the the-than"><h4>Số ngày</h4><ThanhNgang ds={d.ho_so.so_ngay} /></div>
        <div className="the the-than"><h4>Số người</h4><ThanhNgang ds={d.ho_so.so_nguoi} /></div>
        <div className="the the-than"><h4>Ngân sách / người / ngày</h4><ThanhNgang ds={d.ho_so.ngan_sach_nguoi_ngay} /></div>
        <div className="the the-than"><h4>Sở thích được chọn</h4><ThanhNgang ds={d.ho_so.so_thich} /></div>
        <div className="the the-than"><h4>Cách lập lịch</h4><ThanhNgang ds={d.ho_so.nguon} rong_nhan={170} /></div>
        <div className="the the-than"><h4>Mức chi tiêu ở trang Khám phá</h4><ThanhNgang ds={d.ho_so.muc_chi_tieu} /></div>
      </div>

      <h3 className="qt-nhom">Tìm nơi đi bằng câu (mô-đun so khớp câu khi dùng thật)</h3>
      <div className="luoi-so">
        <OSo nhan="Lượt tìm" gia_tri={so(tk.so_tim)} />
        <OSo nhan="Có chọn một kết quả" gia_tri={pt(tk.ty_le_chon)} phu={`${so(tk.so_co_chon)} lượt`} />
        <OSo nhan="MRR thực tế" gia_tri={tk.mrr != null ? String(tk.mrr).replace(".", ",") : "–"}
             phu="1 / vị trí kết quả được chọn đầu tiên (0 nếu không chọn)" />
      </div>
      <div className="luoi luoi-hv">
        <div className="the the-than"><h4>Vị trí của kết quả được chọn</h4><ThanhNgang ds={tk.vi_tri} /></div>
        <DsCau tieu_de="Câu tìm phổ biến" ds={tk.cau_pho_bien} nguong={tk.nguong_cau} trong="Chưa có câu nào đủ phổ biến." />
        <DsCau tieu_de="Câu tìm không ai chọn kết quả (nhu cầu chưa đáp ứng)" ds={tk.cau_khong_chon} nguong={tk.nguong_cau}
               trong="Không có – mọi câu tìm phổ biến đều có người chọn kết quả." />
      </div>

      <MoHinhGoiY m={d.mo_hinh} />

      <h3 className="qt-nhom">Hiểu câu và trợ lý AI</h3>
      <div className="luoi-so">
        <OSo nhan="Câu kể chuyến đi" gia_tri={so(hc.so_cau)} phu={`${so(hc.so_sua_bang_cau)} lần chỉnh lịch bằng câu`} />
        <OSo nhan="Người dùng sửa cách app hiểu" gia_tri={pt(hc.ty_le_sua)} phu={`${so(hc.so_sua)} lần`} />
        <OSo nhan="Câu hỏi trợ lý AI" gia_tri={so(tl.so_hoi)} phu={`${so(tl.so_phien)} phiên · ${so(tl.so_loi)} lỗi`} />
        <OSo nhan="Trợ lý trả lời không cần công cụ" gia_tri={so(tl.khong_cong_cu)} />
      </div>
      <div className="luoi luoi-hv">
        <div className="the the-than"><h4>Phần hay bị sửa khi app hiểu câu</h4>
          <ThanhNgang ds={hc.truong} /></div>
        <div className="the the-than"><h4>Công cụ trợ lý AI dùng nhiều nhất</h4>
          <ThanhNgang ds={tl.cong_cu.map((x) => ({ ...x, nhan: TEN_CONG_CU[x.nhan] || x.nhan }))} rong_nhan={190} /></div>
      </div>
      {d.sua_nhanh.theo_loai.length > 0 && (
        <div className="the the-than"><h4>Nút sửa nhanh khi ngân sách không đủ</h4><ThanhNgang ds={d.sua_nhanh.theo_loai} rong_nhan={210} /></div>
      )}
    </>
  );
}
