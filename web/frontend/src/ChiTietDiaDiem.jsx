// TRANG CHI TIET DIA DIEM (tham khao TripAdvisor / Google Maps): anh, gio, gia, nguon + muc tin cay, danh gia sao va
// nhan xet cua nguoi dung, yeu thich, "nguoi den day cung di", dia diem gan day. Mo tu bat ky dau qua moChiTiet(ma).
import { createContext, useCallback, useContext, useEffect, useState } from "react";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { dd } from "./api.js";
import { giaVe, tien } from "./dinh_dang.js";
import { BoAnh } from "./thanh_phan.jsx";
import { HopThoai, useTaiKhoan } from "./tai_khoan.jsx";
import { tt as _t } from "./giao_dien.jsx";
import { phat } from "./su_kien.js";
import { doc as docTo, useGiong } from "./CauGiaoTiep.jsx";
import { BT, boBieuTuong, bt } from "./bieu_tuong.jsx";

// 🔊 NGHE GIOI THIEU (25/11/2026; nhu app thuyet minh / audio guide): doc doan gioi thieu bang giong cua trinh duyet (uu tien
// giong tren may); bai Wikipedia tieng Anh -> giong tieng Anh. May khong co giong phu hop -> an nut.
function NutNghe({ chu, ngon_ngu }) {
  const giong = useGiong(ngon_ngu);
  const [dang, datDang] = useState(false);
  useEffect(() => () => {
    try {
      window.speechSynthesis?.cancel();
    } catch {
      /* bo qua */
    }
  }, []);
  if (!giong) return null;
  return (
    <button className="nut nut-nho nut-mem" aria-pressed={dang} onClick={() => {
      if (dang) {
        window.speechSynthesis.cancel();
        datDang(false);
        return;
      }
      datDang(true);
      docTo(chu, giong, () => datDang(false));
    }}>{bt(dang ? `⏹️ ${_t("Dừng đọc")}` : `🔊 ${_t("Nghe giới thiệu")}`)}</button>
  );
}

const NguCanh = createContext(null);
export const useChiTiet = () => useContext(NguCanh);

export function SaoNho({ tb, so }) {
  if (!so) return <span className="nho">{_t("Chưa có đánh giá")}</span>;
  return (
    <span className="sao-nho" title={`${tb} / 5 từ ${so} đánh giá`}>
      <span className="sao-vang">★</span> <b>{Number(tb).toFixed(1)}</b> <span className="nho">({so})</span>
    </span>
  );
}

function ChonSao({ gia_tri, onChon }) {
  const [tro, datTro] = useState(0);
  return (
    <div className="chon-sao" role="radiogroup" aria-label={_t("Chấm sao")} onMouseLeave={() => datTro(0)}>
      {[1, 2, 3, 4, 5].map((s) => (
        <button key={s} type="button" role="radio" aria-checked={gia_tri === s} className={s <= (tro || gia_tri) ? "sang" : ""}
                onMouseEnter={() => datTro(s)} onClick={() => onChon(s)} title={`${s} sao`}>★</button>
      ))}
    </div>
  );
}

function TheNho({ x, onMo }) {
  return (
    <button className="the-nho" onClick={() => onMo(x.ma)}>
      <span aria-hidden="true"><BT e={x.bieu_tuong} /></span>
      <span>
        <b>{x.ten}</b>
        <span className="nho">{x.nhom}{x.km != null ? `, ${String(x.km).replace(".", ",")} km` : ""}</span>
      </span>
    </button>
  );
}

function NoiDung({ ma, onMo, onDong, bao, onThem }) {
  const { nd, canDangNhap } = useTaiKhoan();
  const [sao, datSao] = useState(0);
  const [nx, datNx] = useState("");
  const [sua, datSua] = useState(false);
  const qc = useQueryClient();
  const khoa = ["chi_tiet_diem", ma, nd?.id ?? 0];
  const { data: x, error } = useQuery({ queryKey: khoa, queryFn: () => dd.chiTiet(ma), staleTime: 5 * 60 * 1000 });
  const datX = (f) => qc.setQueryData(khoa, (cu) => (typeof f === "function" ? f(cu) : f));
  const cua_toi = x?.danh_gia?.cua_toi;
  useEffect(() => {
    datSao(cua_toi?.sao || 0);
    datNx(cua_toi?.noi_dung || "");
  }, [cua_toi?.sao, cua_toi?.noi_dung]);
  useEffect(() => {
    if (error) {
      bao(error.message, "loi");
      onDong();
    }
  }, [error]);                                       // eslint-disable-line react-hooks/exhaustive-deps
  if (!x) return <div className="the khung-cho" style={{ height: 320 }} />;
  const dg = x.danh_gia;
  const tong = Math.max(1, dg.so);

  async function guiDanhGia(e) {
    e.preventDefault();
    if (!sao) return bao("Hãy chọn số sao", "loi");
    try {
      const r = await dd.danhGia(ma, sao, nx);
      datX({ ...x, danh_gia: r });
      datSua(false);
      bao("Cảm ơn bạn đã đánh giá!");
    } catch (e2) {
      bao(e2.message, "loi");
    }
  }
  async function yeuThich() {
    canDangNhap("Đăng nhập để lưu địa điểm yêu thích.", async () => {
      try {
        const r = await dd.yeuThich(ma, !dg.yeu_thich);
        datX((y) => ({ ...y, danh_gia: { ...y.danh_gia, yeu_thich: r.yeu_thich } }));
        bao(r.yeu_thich ? "Đã thêm vào Yêu thích" : "Đã bỏ khỏi Yêu thích");
      } catch (e) {
        bao(e.message, "loi");
      }
    });
  }
  const dang_viet = nd && (!dg.cua_toi || sua);
  return (
    <div className="ct-dd">
      <div className="ct-anh">
        <BoAnh ds={x.anh_ds?.length ? x.anh_ds : x.anh ? [x.anh] : []} bieu_tuong={x.bieu_tuong} ten={x.ten} cao={280} />
      </div>
      <div className="ct-dau">
        <div>
          <h2 className="ct-ten">{x.ten}</h2>
          <p className="nho"><BT e={x.bieu_tuong} /> {x.nhom}, {x.ten_vung}</p>
          <SaoNho tb={dg.tb} so={dg.so} />
        </div>
        <div className="dd-nut">
          <button className={`nut nut-nho ${dg.yeu_thich ? "nut-chinh" : "nut-vien"}`} onClick={yeuThich} aria-pressed={!!dg.yeu_thich}>
            {bt(dg.yeu_thich ? _t("❤️ Đã lưu") : _t("🤍 Yêu thích"))}
          </button>
          <a className="nut nut-nho nut-vien" href={x.ban_do} target="_blank" rel="noreferrer">{bt(_t("🗺️ Chỉ đường"))}</a>
          <button className="nut nut-nho nut-mem" onClick={() => (onDong(), phat("tro-ly:hoi", {
            cau: `Giá vé ${x.ten} (${x.ten_vung}) mới nhất trên web là bao nhiêu? Giờ mở cửa hiện nay?` }))}><BT e="💬" /> {_t("Hỏi giá mới nhất")}</button>
          {x.bieu_dien && (
            <button className="nut nut-nho nut-mem" onClick={() => (onDong(), phat("tro-ly:hoi", {
              cau: `${x.ten} (${x.ten_vung}) có suất diễn trong tháng này không, diễn lúc mấy giờ?` }))}><BT e="🎭" /> {_t("Hỏi lịch diễn")}</button>
          )}
          {onThem && x.trang_thai !== "loai_bo" && (
            <button className="nut nut-nho nut-mem" onClick={() => (onThem(x), onDong())}>{bt(_t("➕ Thêm vào lịch"))}</button>
          )}
        </div>
      </div>
      {x.trang_thai === "loai_bo" && <div className="hop-tt canh nho">{_t("Địa điểm này đã bị loại khỏi gợi ý (dữ liệu chưa đúng hoặc đã đóng cửa).")}</div>}
      {x.chua_xac_minh && <div className="hop-tt canh nho">{bt(_t("⚠️ Vị trí chưa xác minh được trên Wikidata / OpenStreetMap – hãy kiểm tra trước khi đi."))}</div>}
      {x.gioi_thieu && (
        <section className="ct-gioi-thieu">
          <div className="hang-nut ct-gt-dau">
            <h3>{boBieuTuong(_t("📖 Giới thiệu"))}</h3>
            <NutNghe chu={`${x.ten}. ${x.gioi_thieu.noi_dung}`} ngon_ngu={x.gioi_thieu.ngon_ngu === "en" ? "en" : "vi"} />
          </div>
          <p>{x.gioi_thieu.noi_dung}</p>
          {x.gioi_thieu.nguon_ds ? (
            <p className="nho">
              {_t("Tổng hợp từ")}{" "}
              {x.gioi_thieu.nguon_ds.map((n, i) => (
                <span key={n.url}>{i ? ", " : ""}<a href={n.url} target="_blank" rel="noopener noreferrer">{n.ten}</a></span>
              ))}
              {x.gioi_thieu.ngay_tra ? ` (${_t("tra cứu")} ${x.gioi_thieu.ngay_tra})` : ""}
            </p>
          ) : (
            <p className="nho">
              {_t("Theo")} <a href={x.gioi_thieu.url} target="_blank" rel="noopener noreferrer">
                {x.gioi_thieu.nguon || "Wikipedia"}{x.gioi_thieu.ngon_ngu === "en" ? ` (${_t("tiếng Anh")})` : ""} – “{x.gioi_thieu.tieu_de}”</a>
              , {x.gioi_thieu.giay_phep}
            </p>
          )}
        </section>
      )}
      <dl className="ct-tt">
        <div><dt>{bt(_t("🎟️ Vé"))}</dt><dd>{x.gia ? (x.gia_don_vi ? `Thuê ${giaVe(x.gia, x)}` : `${tien(x.gia)}/người lớn`) : "Miễn phí / không bán vé"}
          {x.gia_tre ? `, trẻ em ${tien(x.gia_tre)}` : ""}{x.gia_qt ? `, khách quốc tế ${tien(x.gia_qt)}` : ""}
          {x.gia_trang_thai && <span className={"nho ct-gia-tt" + (x.gia_uoc_luong ? " canh-chu" : "")}>
            {" "}({x.gia_trang_thai})</span>}</dd></div>
        <div><dt>{bt(_t("🕘 Giờ mở cửa"))}</dt><dd>{x.mo && x.dong ? `${x.mo} – ${x.dong}` : "Chưa rõ"}
          {x.nghi_trua ? " (nghỉ trưa)" : ""}{x.nghi?.length ? `, nghỉ ${x.nghi.join(", ")}` : ""}</dd></div>
        <div><dt>{bt(_t("⏱️ Thời gian tham quan"))}</dt><dd>khoảng {Math.round(x.phut || 0)} phút</dd></div>
        <div><dt>{bt(_t("🔎 Mức tin cậy"))}</dt><dd className="nho">{x.tin_cay || "–"}{x.uoc_luong ? " – số ước lượng, hãy kiểm tra lại" : ""}</dd></div>
      </dl>
      {x.ghi_chu && <p className="ct-luu-y"><BT e="💡" /> {x.ghi_chu}</p>}
      {x.doc_bac && (
        <p className="ct-luu-y doc-bac"><BT e="⛰" /> {x.doc_bac.muc === "nhieu" ? _t("Phải leo nhiều") : _t("Có leo bậc")}:{" "}
          {x.doc_bac.ghi_chu}{x.doc_bac.ho_tro ? `; ${_t("có")} ${x.doc_bac.ho_tro}` : ""}.{" "}
          <a href={x.doc_bac.nguon} target="_blank" rel="noopener noreferrer">{_t("nguồn")}</a></p>
      )}
      {x.nguon && <p className="nho ct-nguon">Nguồn: {x.nguon}</p>}
      <XeLan x={x.xe_lan} />
      <GioTour g={x.gio_tour} />

      <section className="ct-muc">
        <h3>{_t("Đánh giá của du khách")}</h3>
        <div className="ct-dg">
          <div className="ct-dg-tong">
            <b>{dg.tb != null ? Number(dg.tb).toFixed(1) : "–"}</b>
            <span className="sao-vang">{"★".repeat(Math.round(dg.tb || 0))}<span className="sao-xam">{"★".repeat(5 - Math.round(dg.tb || 0))}</span></span>
            <span className="nho">{dg.so} đánh giá</span>
          </div>
          <div className="ct-dg-phan-bo">
            {Object.entries(dg.phan_bo).sort((a, b) => b[0] - a[0]).map(([s, n]) => (
              <div key={s} className="thanh-dong">
                <span className="nho">{s} ★</span>
                <div className="thanh-nen"><div style={{ width: `${(n / tong) * 100}%`, background: "var(--vang)" }} /></div>
                <span className="nho">{n}</span>
              </div>
            ))}
          </div>
        </div>
        {!nd ? (
          <button className="nut nut-vien nut-nho" onClick={() => canDangNhap("Đăng nhập để viết đánh giá.", () => {})}>
            {bt(_t("✍️ Viết đánh giá"))}
          </button>
        ) : dang_viet ? (
          <form className="bieu-mau-doc ct-viet" onSubmit={guiDanhGia}>
            <ChonSao gia_tri={sao} onChon={datSao} />
            <label className="o-nhap">
              <span>{_t("Nhận xét (không bắt buộc)")}</span>
              <textarea rows={3} maxLength={2000} value={nx} onChange={(e) => datNx(e.target.value)}
                        placeholder={_t("Trải nghiệm của bạn: nên đi giờ nào, có đông không, mẹo cho người đi sau…")} />
            </label>
            <div className="dd-nut">
              <button className="nut nut-nho nut-chinh">{_t("Gửi đánh giá")}</button>
              {sua && <button type="button" className="nut nut-nho nut-trong" onClick={() => setTimeout(() => datSua(false))}>{_t("Hủy")}</button>}
            </div>
          </form>
        ) : (
          <div className="dd-nut">
            <span className="nho">Bạn đã đánh giá {dg.cua_toi.sao} ★{dg.cua_toi.an ? " (đang bị ẩn bởi quản trị viên)" : ""}</span>
            <button className="nut nut-nho nut-mem" onClick={() => datSua(true)}>{_t("Sửa")}</button>
            <button className="nut nut-nho nut-trong" onClick={async () => {
              const r = await dd.xoaDanhGia(ma);
              datX({ ...x, danh_gia: r });
              datSao(0);
              datNx("");
            }}>{_t("Xóa")}</button>
          </div>
        )}
        <ul className="ct-ds-dg">
          {dg.ds.map((r) => (
            <li key={r.id}>
              <div><b>{r.ten_nd}</b> <span className="sao-vang">{"★".repeat(r.sao)}</span>
                <span className="nho">, {new Date(r.t).toLocaleDateString("vi-VN")}</span></div>
              {r.noi_dung && <p>{r.noi_dung}</p>}
            </li>
          ))}
        </ul>
      </section>
      {x.lien_quan?.length > 0 && (
        <section className="ct-muc">
          <h3>{boBieuTuong(_t("👥 Người đến đây cũng đi"))}</h3>
          <div className="luoi-the-nho">{x.lien_quan.map((y) => <TheNho key={y.ma} x={y} onMo={onMo} />)}</div>
        </section>
      )}
      {x.gan_day?.length > 0 && (
        <section className="ct-muc">
          <h3>{boBieuTuong(_t("📍 Gần đây (≤ 3 km)"))}</h3>
          <div className="luoi-the-nho">{x.gan_day.map((y) => <TheNho key={y.ma} x={y} onMo={onMo} />)}</div>
        </section>
      )}
      {/* QUAN AN / CA PHE NOI TIENG GAN DIEM (02/12/2026): Michelin, bao, cong du lich - moi quan co nguon */}
      {x.quan_gan?.length > 0 && (
        <section className="ct-muc">
          <h3>{_t("Quán ăn nổi tiếng gần đây (≤ 1,5 km)")}</h3>
          <ul className="ct-ds-dg">{x.quan_gan.map((q) => <QuanGan key={q.ten} q={q} />)}</ul>
        </section>
      )}
      {x.ca_phe_gan?.length > 0 && (
        <section className="ct-muc">
          <h3>{_t("Cà phê gần đây (≤ 1,5 km)")}</h3>
          <ul className="ct-ds-dg">{x.ca_phe_gan.map((q) => <QuanGan key={q.ten} q={q} />)}</ul>
        </section>
      )}
    </div>
  );
}

// (04/12/2026) TIEP CAN XE LAN: the wheelchair OSM, hoac suy tu bang leo bac (ghi ro), hoac "chua co du lieu";
// nha ve sinh cho xe lan gan nhat (<= 1 km, OSM)
const XE_LAN_CHU = { yes: "Xe lăn đi được", limited: "Xe lăn đi được một phần", no: "Xe lăn khó đi",
  kho: "Khó cho xe lăn: nhiều bậc thang / dốc", vua_kho: "Có bậc thang / dốc, xe lăn cần người hỗ trợ" };
function XeLan({ x }) {
  return (
    <p className="ct-luu-y xe-lan"><BT e="♿" />{" "}
      {x?.muc ? <>{_t(XE_LAN_CHU[x.muc])} ({x.nguon === "osm"
        ? <a href={x.osm} target="_blank" rel="noopener noreferrer">OpenStreetMap</a> : _t("suy từ thông tin leo bậc")}).</>
        : <>{_t("Chưa có dữ liệu xe lăn cho điểm này – nên gọi trước hỏi lối vào.")}</>}
      {x?.ve_sinh && <>{" "}{_t("Nhà vệ sinh cho xe lăn gần nhất")}:{" "}
        <a href={x.ve_sinh.chi_duong} target="_blank" rel="noopener noreferrer">{x.ve_sinh.ten || _t("Nhà vệ sinh")}</a>
        {" "}(~{String(x.ve_sinh.km).replace(".", ",")} km).</>}
    </p>
  );
}

// (04/12/2026) GIO DOAN TOUR HAY DEN: 8 khung 2 gio (6–22h), chuan hoa khung dong nhat = 1 (gio_tour.py; danh gia
// cheo o results/gio_dong_khach.md). Mot chuoi so -> khong chu giai; cot cao nhat ghi nhan; tooltip tung cot.
function GioTour({ g }) {
  if (!g) return null;
  const cao = g.ty_le.indexOf(Math.max(...g.ty_le));
  const mo_ta = g.khung.map((k, i) => `${k} ${Math.round(g.ty_le[i] * 100)}%`).join(", ");
  return (
    <section className="ct-muc">
      <h3>{_t("Đoàn tour thường đến lúc nào")}</h3>
      <div className="gtour" role="img" aria-label={`${_t("Mức đoàn tour đến theo khung giờ, so với khung đông nhất")}: ${mo_ta}`}>
        {g.ty_le.map((v, i) => (
          <div key={g.khung[i]} className="gtour-o" title={`${g.khung[i]}: ${Math.round(v * 100)}% ${_t("so với khung đông nhất")}`}>
            <span className="gtour-so nho">{i === cao ? _t("đông nhất") : ""}</span>
            <span className={"gtour-cot" + (i === cao ? " cao" : "")} style={{ height: `${Math.max(3, v * 100)}%` }} />
            <span className="gtour-nhan nho">{g.khung[i].replace("h", "")}</span>
          </div>
        ))}
      </div>
      <p className="nho">
        {_t("Theo")} {g.n} {_t("lịch trình tour có ghi giờ")}{g.muc === "it" ? ` (${_t("ít dữ liệu")})` : ""}.{" "}
        {_t("Cột thấp là lúc ít đoàn tour, thường vắng hơn; khách tự túc và ngày lễ không có trong số liệu.")}
      </p>
    </section>
  );
}

function QuanGan({ q }) {
  const nguon = String(q.nguon || "").split(" ; ")[0];
  return (
    <li>
      <div><b>{q.ten}</b>{q.mon && <span className="nho">, {q.mon}</span>}</div>
      <p className="nho">
        {q.dia_chi || null}
        <span className="du-kien"><BT e="📍" /> ~{String(q.km).replace(".", ",")} km</span>
        <span className="du-kien"><BT e="💰" /> {q.gia}</span>
        <span className="du-kien"><BT e="🕘" /> {q.gio_mo}</span>
      </p>
      <p className="nho">
        {q.ghi_nhan === "OpenStreetMap" ? _t("OpenStreetMap, chưa rà soát") : q.ghi_nhan}
        {nguon.startsWith("http") && <>{", "}<a href={nguon} target="_blank" rel="noopener noreferrer">{_t("xem nguồn")}</a></>}
      </p>
    </li>
  );
}

export function ChiTietProvider({ children, bao }) {
  const [mo, datMo] = useState(null);          // {ma, onThem}
  const moChiTiet = useCallback((ma, onThem = null) => datMo({ ma, onThem }), []);
  const dong = useCallback(() => datMo(null), []);
  return (
    <NguCanh.Provider value={{ moChiTiet }}>
      {children}
      {mo && (
        <HopThoai tieu_de="Chi tiết địa điểm" onDong={dong} rong={720}>
          <NoiDung key={mo.ma} ma={mo.ma} onMo={(m) => datMo({ ma: m, onThem: mo.onThem })} onDong={dong} bao={bao}
                   onThem={mo.onThem} />
        </HopThoai>
      )}
    </NguCanh.Provider>
  );
}
