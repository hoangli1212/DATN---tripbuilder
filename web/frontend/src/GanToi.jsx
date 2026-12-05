// 📍 GAN TOI (22/11/2026; Wanderlog "Nearby", Google Maps "Explore nearby"): diem tham quan / quan an / cho o quanh VI TRI
// HIEN TAI, trang thai mo cua luc nay (gio theo du lieu cua app), uoc phut di bo, chi duong Google Maps (chi diem den).
// RIENG TU: trinh duyet hoi quyen vi tri MOI LAN bam; toa do gui may chu bang POST (khong nam trong URL), may chu KHONG
// luu, KHONG ghi nhat ky.
// 🆘 GUI VI TRI CUA TOI: lay vi tri -> link Google Maps -> chia se (Web Share API) / chep / tin nhan SMS; chi chay trong
// trinh duyet (khong gui may chu). Dung o: hop Gan toi, the Hom nay, muc so khan cap cua chuyen di.
import { useEffect, useState } from "react";
import { api } from "./api.js";
import { tien } from "./dinh_dang.js";
import { HopThoai } from "./tai_khoan.jsx";
import { useChiTiet } from "./ChiTietDiaDiem.jsx";
import { tt as _t } from "./giao_dien.jsx";
import { phat } from "./su_kien.js";
import { BT, bt } from "./bieu_tuong.jsx";

export const moGanToi = () => phat("gan-toi:mo", {});

const LOI_VI_TRI = {
  1: "Bạn chưa cho phép truy cập vị trí – bật quyền vị trí cho trang này trong cài đặt trình duyệt rồi thử lại.",
  2: "Không xác định được vị trí (thử ra chỗ thoáng hoặc bật GPS / Wi-Fi).",
  3: "Hết thời gian chờ định vị – thử lại.",
};

export function layViTri() {
  return new Promise((ok, loi) => {
    if (!navigator.geolocation) return loi(new Error(_t("Trình duyệt này không hỗ trợ định vị.")));
    navigator.geolocation.getCurrentPosition(
      (p) => ok({ lat: p.coords.latitude, lon: p.coords.longitude, acc: p.coords.accuracy || 0 }),
      (e) => loi(new Error(_t(LOI_VI_TRI[e.code] || "Không lấy được vị trí."))),
      { enableHighAccuracy: true, timeout: 15000, maximumAge: 60000 },
    );
    return undefined;
  });
}

const gioPhut = (d = new Date()) => `${String(d.getHours()).padStart(2, "0")}:${String(d.getMinutes()).padStart(2, "0")}`;

// ---------------------------------------------------------------- 🆘 gui vi tri cua toi
// (03/12/2026) KHOI KHAN CAP: benh vien / nha thuoc / cong an gan vi tri hien tai (OSM, /api/gan_toi loai thiet_yeu).
// Vi tri chi gui di khi bam, khong luu.
const KIEU_KHAN_CAP = ["y_te", "nha_thuoc", "cong_an"];
export function ThietYeuKhanCap() {
  const [ds, datDs] = useState(null);
  const [ban, datBan] = useState(false);
  const [loi, datLoi] = useState("");
  async function tim() {
    datBan(true);
    datLoi("");
    try {
      const v = await layViTri();
      const r = await api.ganToi(v.lat, v.lon, "thiet_yeu", 5);
      const kq = [];
      for (const k of KIEU_KHAN_CAP) kq.push(...(r.thiet_yeu || []).filter((x) => x.kieu === k).slice(0, 2));
      datDs(kq);
    } catch (e) {
      datLoi(e.message);
    } finally {
      datBan(false);
    }
  }
  return (
    <div className="khan-cap-ti">
      <button className="nut nut-nho nut-vien" disabled={ban} onClick={tim}>
        <BT e="🏥" /> {ban ? _t("Đang tìm…") : _t("Bệnh viện, nhà thuốc gần tôi")}
      </button>
      {loi && <p className="loi-chu" role="alert">{loi}</p>}
      {ds && (ds.length ? (
        <ul className="gt-ds">
          {ds.map((x) => (
            <li key={`${x.kieu}-${x.lat}-${x.lon}`} className="gt-dong">
              <div className="gt-ten">
                <a href={x.chi_duong} target="_blank" rel="noopener noreferrer">{x.ten}</a>
                <span className="nho gt-km">{String(x.km).replace(".", ",")} km</span>
              </div>
              <div className="gt-phu nho">{_t(x.kieu_ten)}{x.dia_chi ? `, ${x.dia_chi}` : ""}</div>
            </li>
          ))}
        </ul>
      ) : <p className="nho">{_t("Không có dữ liệu bệnh viện, nhà thuốc trong 5 km quanh bạn. Gọi 115 nếu cần cấp cứu.")}</p>)}
    </div>
  );
}

export function GuiViTri({ bao, nho = true }) {
  const [vt, datVt] = useState(null);                 // {lat, lon, acc, luc}
  const [ban, datBan] = useState(false);
  const [loi, datLoi] = useState("");
  const link = vt ? `https://maps.google.com/?q=${vt.lat.toFixed(6)},${vt.lon.toFixed(6)}` : "";
  const chu = vt ? `${_t("Vị trí của tôi lúc")} ${vt.luc} (${_t("sai số")} ~${Math.max(5, Math.round(vt.acc))} m): ${link}` : "";
  async function lay() {
    datBan(true);
    datLoi("");
    try {
      const v = await layViTri();
      datVt({ ...v, luc: gioPhut() });
    } catch (e) {
      datLoi(e.message);
    } finally {
      datBan(false);
    }
  }
  async function chiaSe() {
    try {
      await navigator.share({ title: _t("Vị trí của tôi"), text: chu });
    } catch (e) {
      if (e?.name !== "AbortError") chep();
    }
  }
  async function chep() {
    try {
      await navigator.clipboard.writeText(chu);
      bao && bao(_t("Đã chép vị trí – dán vào tin nhắn gửi người thân hoặc cứu hộ"));
    } catch {
      bao && bao(_t("Không chép tự động được – hãy bôi đen đường dẫn bên dưới để chép"), "loi");
    }
  }
  return (
    <div className="gui-vi-tri">
      {!vt ? (
        <button className={`nut ${nho ? "nut-nho" : ""} nut-vien gvt-nut`} onClick={lay} disabled={ban}>
          {ban ? _t("Đang lấy vị trí…") : <><BT e="🚨" /> {_t("Gửi vị trí của tôi")}</>}
        </button>
      ) : (
        <div className="gvt-hop" role="group" aria-label={_t("Gửi vị trí của tôi")}>
          <span className="nho"><BT e="📍" /> {_t("Vị trí lúc")} {vt.luc}, {_t("sai số")} ~{Math.max(5, Math.round(vt.acc))} m</span>
          <input className="o-nhap gvt-link" readOnly value={link} onFocus={(e) => e.target.select()}
                 aria-label={_t("Đường dẫn vị trí")} />
          <div className="hang-nut">
            {typeof navigator.share === "function" && (
              <button className="nut nut-nho nut-chinh" onClick={chiaSe}><BT e="📤" /> {_t("Chia sẻ")}</button>
            )}
            <button className="nut nut-nho nut-vien" onClick={chep}><BT e="📋" /> {_t("Chép")}</button>
            <a className="nut nut-nho nut-vien" href={`sms:?&body=${encodeURIComponent(chu)}`}><BT e="💬" /> SMS</a>
            <a className="nut nut-nho nut-trong" href={link} target="_blank" rel="noopener noreferrer"><BT e="🗺" /> {_t("Xem")}</a>
            <button className="nut nut-nho nut-trong" onClick={lay} disabled={ban} aria-label={_t("Cập nhật vị trí")}
                    title={_t("Cập nhật vị trí")}><BT e="🔄" /></button>
          </div>
          <span className="nho">
            {_t("Vị trí chỉ nằm trên máy bạn – app không gửi đi đâu. Khẩn cấp: gọi")}{" "}
            <a href="tel:113">113</a>, <a href="tel:114">114</a>, <a href="tel:115">115</a>
          </span>
        </div>
      )}
      {loi && <p className="nho loi-chu" role="alert">{loi}</p>}
    </div>
  );
}

// ---------------------------------------------------------------- 📍 gan toi
const BAN_KINH = [0.5, 1, 2, 5, 10];
const NHOM = [["tham_quan", "🏛️ Tham quan"], ["an_uong", "🍜 Ăn uống"], ["cho_o", "🛏️ Chỗ ở"], ["thiet_yeu", "🏥 Thiết yếu"]];
// TIEN ICH THIET YEU (03/12/2026, OSM): kieu -> [bieu tuong, nhan loc]
const KIEU_TI = { y_te: ["🏥", "Y tế"], nha_thuoc: ["💊", "Nhà thuốc"], atm: ["🏧", "ATM"], xang: ["⛽", "Cây xăng"],
  ve_sinh: ["🚻", "Vệ sinh"], sac_dien: ["🔌", "Sạc xe điện"], cong_an: ["👮", "Công an"] };

function TrangThai({ tt }) {
  if (!tt) return null;
  const lop = { mo: "chip-hop", sap_dong: "chip-xu", nghi_trua: "chip-xu", chua_mo: "chip-tt", da_dong: "chip-mua",
    nghi: "chip-mua", chua_ro: "chip-tt" }[tt.ma] || "chip-tt";
  const dau = { mo: "🟢", sap_dong: "🟠", nghi_trua: "🟠", chua_mo: "⚪", da_dong: "🔴", nghi: "🔴", chua_ro: "⚪" }[tt.ma] || "⚪";
  return <span className={`chip ${lop}`}>{dau} {nhanTrangThai(tt)}{tt.ghi_chu ? `, ${tt.ghi_chu}` : ""}</span>;
}

// nhan trang thai ghep tu ma + gio (may chu tra ve) -> dich duoc sang tieng Anh
function nhanTrangThai({ ma, gio, ly_do }) {
  switch (ma) {
    case "mo": return gio ? `${_t("Đang mở")}, ${_t("đóng lúc")} ${gio}` : _t("Mở cả ngày");
    case "sap_dong": return `${_t("Sắp đóng cửa")}, ${gio}`;
    case "chua_mo": return `${_t("Chưa mở")}, ${_t("mở lúc")} ${gio}`;
    case "da_dong": return _t("Đã đóng cửa") + (gio ? `, ${_t("mai mở")} ${gio}` : "");
    case "nghi": return ly_do === "khong_su_kien" ? _t("Hôm nay không có sự kiện") : _t("Hôm nay nghỉ");
    case "nghi_trua": return `${_t("Nghỉ trưa")}, ${_t("mở lại")} ${gio}`;
    default: return _t("Chưa rõ giờ mở cửa");
  }
}

const khoangCach = (x) => (
  <>
    {x.km < 1 ? `${Math.round(x.km * 1000 / 10) * 10} m` : `${x.km.toFixed(1).replace(".", ",")} km`}
    {x.di_bo_phut ? <span className="du-kien"><BT e="🚶" /> ~{x.di_bo_phut} {_t("phút")}</span> : null}
  </>
);

function DongGanToi({ x, loai, ct }) {
  return (
    <li className="gt-dong">
      <div className="gt-ten">
        {loai === "tham_quan" ? (
          <button className="ten-link" onClick={() => ct.moChiTiet(x.ma)}>{x.ten}</button>
        ) : (
          <b>{x.ten}</b>
        )}
        <span className="nho gt-km">{khoangCach(x)}</span>
      </div>
      <div className="gt-phu nho">
        {loai !== "cho_o" && <TrangThai tt={x.trang_thai} />}
        {loai === "tham_quan" && (x.gia ? <> <BT e="🎟" /> ~{tien(x.gia)}</> : ` ${_t("miễn phí")}`)}
        {loai === "an_uong" && (
          <>
            {x.mon && ` ${x.mon}`}{x.gia && `, ${x.gia}`}
            {x.noi_bat && <span className="chip chip-hop" title={x.nguon}>⭐ {x.ghi_nhan || _t("rà soát tay")}</span>}
          </>
        )}
        {loai === "cho_o" && ` ${_t(x.loai)}${x.hang ? `, ${_t(x.hang)}` : ""}`}
        {loai === "thiet_yeu" && <> <BT e={KIEU_TI[x.kieu]?.[0] || "📍"} /> {_t(x.kieu_ten)}</>}
        {x.dia_chi && <span>, {x.dia_chi}</span>}
      </div>
      <div className="hang-nut">
        <a className="nut nut-nho nut-chinh" href={x.chi_duong} target="_blank" rel="noopener noreferrer"><BT e="🧭" /> {_t("Chỉ đường")}</a>
        {loai === "tham_quan" && <button className="nut nut-nho nut-vien" onClick={() => ct.moChiTiet(x.ma)}><BT e="ℹ" /> {_t("Chi tiết")}</button>}
        {loai === "cho_o" && x.website && <a className="nut nut-nho nut-trong" href={x.website} target="_blank" rel="noopener noreferrer"><BT e="🌐" /> Website</a>}
      </div>
    </li>
  );
}

// ⚡ DI NGAY VAI GIO (24/11/2026; Google Maps "plan your day", Visit A City): tu cho dang dung, may chu chon tham lam diem
// dang mo cua gan + noi tieng, chen quan an khi toi gio an; chi duong tung chang (Google Maps)
function DiNgay({ vt, bao }) {
  const ct = useChiTiet();
  const [gio, datGio] = useState(3);
  const [che_do, datCheDo] = useState("di_bo");
  const [kh, datKh] = useState(null);
  const [ban, datBan] = useState(false);
  async function lap() {
    datBan(true);
    try {
      datKh(await api.diNgay({ lat: vt.lat, lon: vt.lon, gio, che_do }));
    } catch (e) {
      bao(e.message, "loi");
    } finally {
      datBan(false);
    }
  }
  return (
    <section className="di-ngay">
      <h3 className="gt-muc">{_t("Rảnh vài giờ? Đi ngay từ đây")}</h3>
      <div className="hang-nut">
        {[2, 3, 4, 6].map((g) => (
          <button key={g} className={`vien-tron ${gio === g ? "dang-chon" : ""}`} aria-pressed={gio === g} onClick={() => datGio(g)}>
            {g} {_t("giờ")}
          </button>
        ))}
        <select className="o-nhap" value={che_do} onChange={(e) => datCheDo(e.target.value)} aria-label={_t("Cách đi")}>
          <option value="di_bo">{_t("Đi bộ")}</option>
          <option value="xe">{_t("Taxi / xe")}</option>
        </select>
        <button className="nut nut-nho nut-chinh" onClick={lap} disabled={ban}>{ban ? _t("Đang lập…") : _t("Lập kế hoạch")}</button>
      </div>
      {kh && (kh.muc.length ? (
        <>
          <ol className="dn-ds">
            {kh.muc.map((x, i) => (
              <li key={i} className={x.loai === "an" ? "dn-an" : ""}>
                <span className="gio">{x.gio_den}<span className="nho">{x.gio_roi}</span></span>
                <div className="dn-than">
                  {x.loai === "an" ? (
                    <b className="dn-ten"><BT e="🍜" /> {_t(x.bua === "trưa" ? "Ăn trưa" : "Ăn tối")}: {x.ten}</b>
                  ) : (
                    <button className="ten-link dn-ten" onClick={() => ct.moChiTiet(x.ma)}><BT e={x.bieu_tuong} /> {x.ten}</button>
                  )}
                  <span className="nho">
                    <BT e={x.cach_di === "đi bộ" ? "🚶" : "🚕"} /> {x.phut_di} {_t("phút")}{x.cho_phut ? `, ${_t("chờ mở cửa")} ${x.cho_phut} ${_t("phút")}` : ""}
                    {x.chua_ro_gio ? `, ${_t("chưa rõ giờ mở")}` : ""}
                    <a className="du-kien" href={x.chi_duong} target="_blank" rel="noopener noreferrer">{_t("Chỉ đường")}</a>
                  </span>
                </div>
              </li>
            ))}
          </ol>
          <p className="nho">{kh.bat_dau} → {kh.ket_thuc}, ~{String(kh.tong_km).replace(".", ",")} km, {_t(kh.ghi_chu)}</p>
        </>
      ) : (
        <p className="nho">{_t("Không còn điểm nào mở cửa kịp trong khoảng thời gian này quanh bạn – thử đi bằng xe hoặc thêm giờ.")}</p>
      ))}
    </section>
  );
}

// 🧭 DI TIEP DAU? (01/12/2026): goi y diem KE TIEP bang mo hinh goi y diem tiep theo (mo-dun 1, ban app thien ve du khach
// tu tuc). Lich su = diem dang dung (may chu tu nhan, <= 250 m) + diem bam "Da den" hom nay (CHI luu tren trinh duyet,
// tu xoa sang ngay moi). Bam ten diem / "Chi duong" / "Da den" -> ghi HANG cua goi y (chi khi dong y ghi an danh; khong
// ghi vi tri, khong ghi ten diem) de quan tri do hieu qua mo hinh tren nguoi dung that.
const KHOA_DA_DI = "di_tiep_da_di";
const homNayStr = () => new Date().toLocaleDateString("sv-SE");          // YYYY-MM-DD theo gio may

function docDaDi() {
  try {
    const x = JSON.parse(localStorage.getItem(KHOA_DA_DI) || "null");
    return x && x.ngay === homNayStr() && Array.isArray(x.ds)
      ? x.ds.filter((d) => Number.isInteger(d?.ma) && typeof d?.ten === "string").slice(-30) : [];
  } catch {
    return [];
  }
}

function luuDaDi(ds) {
  try {
    if (ds.length) localStorage.setItem(KHOA_DA_DI, JSON.stringify({ ngay: homNayStr(), ds }));
    else localStorage.removeItem(KHOA_DA_DI);
  } catch {
    /* trinh duyet chan luu tru -> chi giu trong phien nay */
  }
}

function DiTiep({ vt, bao }) {
  const ct = useChiTiet();
  const [che_do, datCheDo] = useState("di_bo");
  const [da_di, datDaDi] = useState(docDaDi);
  const [kq, datKq] = useState(null);
  const [ban, datBan] = useState(false);
  async function goiY(ds = da_di) {
    datBan(true);
    try {
      datKq(await api.diTiep({ lat: vt.lat, lon: vt.lon, da_di: ds.map((x) => x.ma), che_do }));
    } catch (e) {
      bao(e.message, "loi");
    } finally {
      datBan(false);
    }
  }
  const ghi = (x, kieu) => kq?.ma_goi_y && api.ghiChonDiTiep({ ma_goi_y: kq.ma_goi_y, ma: x.ma, kieu });
  function doiDaDi(ds) {
    datDaDi(ds);
    luuDaDi(ds);
  }
  function daDen(x) {
    ghi(x, "da_den");
    const ds = [...da_di.filter((d) => d.ma !== x.ma), { ma: x.ma, ten: x.ten }].slice(-30);
    doiDaDi(ds);
    bao(`✓ ${x.ten}`);
    goiY(ds);
  }
  return (
    <section className="di-tiep" aria-label={_t("Đi tiếp đâu?")}>
      <h3 className="gt-muc">{_t("Đi tiếp đâu?")}</h3>
      <p className="nho">{_t("Gợi ý nơi nên ghé tiếp theo từ chỗ bạn đang đứng, học từ hành trình thật của các du khách đã đi những nơi giống bạn.")}</p>
      {da_di.length > 0 && (
        <div className="gan-day" role="group" aria-label={_t("Hôm nay đã đến")}>
          <span className="nho">✓ {_t("Hôm nay đã đến")}:</span>
          {da_di.map((d) => (
            <button key={d.ma} className="vien-tron gan-day-chip" title={`${_t("Bỏ")} ${d.ten}`}
                    onClick={() => doiDaDi(da_di.filter((y) => y.ma !== d.ma))}>{d.ten} <BT e="✕" /></button>
          ))}
          <button type="button" className="nut-chu nho" onClick={() => doiDaDi([])}>{_t("Xóa")}</button>
        </div>
      )}
      <div className="hang-nut">
        <select className="o-nhap" value={che_do} onChange={(e) => datCheDo(e.target.value)} aria-label={_t("Cách đi")}>
          <option value="di_bo">{_t("Đi bộ")}</option>
          <option value="xe">{_t("Taxi / xe")}</option>
        </select>
        <button className="nut nut-nho nut-chinh" onClick={() => goiY()} disabled={ban}>
          {ban ? _t("Đang tìm…") : _t("Gợi ý điểm tiếp theo")}
        </button>
      </div>
      {kq && (
        <>
          {kq.dang_o && (
            <p className="nho"><BT e="📍" /> {_t("Bạn đang ở")} <b>{kq.dang_o.ten}</b> (~{kq.dang_o.m} m)</p>
          )}
          {kq.ds.length ? (
            <ol className="gt-ds dt-ds">
              {kq.ds.map((x) => (
                <li key={x.ma} className="gt-dong">
                  <div className="gt-ten">
                    <button className="ten-link" onClick={() => { ghi(x, "chi_tiet"); ct.moChiTiet(x.ma); }}>
                      <span className="dt-hang">{x.hang}</span> {x.ten}
                    </button>
                    <span className="nho gt-km">
                      {x.km < 1 ? `${Math.round(x.km * 100) * 10} m` : `${x.km.toFixed(1).replace(".", ",")} km`}
                      <span className="du-kien"><BT e={x.cach_di === "đi bộ" ? "🚶" : "🚕"} /> ~{x.phut_di} {_t("phút")}</span>
                    </span>
                  </div>
                  <div className="gt-phu nho">
                    <TrangThai tt={x.trang_thai} />
                    {x.gia ? <> <BT e="🎟" /> ~{tien(x.gia)}</> : ` ${_t("miễn phí")}`}
                    {`, ${x.gio_den}–${x.gio_roi}`}
                  </div>
                  <div className="nho dt-ly-do"><BT e="💡" /> {_t(x.ly_do)}</div>
                  <div className="hang-nut">
                    <a className="nut nut-nho nut-chinh" href={x.chi_duong} target="_blank" rel="noopener noreferrer"
                       onClick={() => ghi(x, "chi_duong")}><BT e="🧭" /> {_t("Chỉ đường")}</a>
                    <button className="nut nut-nho nut-vien" onClick={() => daDen(x)}><BT e="✅" /> {_t("Đã đến")}</button>
                  </div>
                </li>
              ))}
            </ol>
          ) : (
            <p className="nho">{_t("Không còn nơi nào mở cửa kịp quanh bạn lúc này – thử chọn đi bằng xe.")}</p>
          )}
          <p className="nho">{_t(kq.ghi_chu)}</p>
        </>
      )}
      <p className="nho"><BT e="🔒" /> {_t("“Hôm nay đã đến” chỉ lưu trên máy này và tự xóa sang ngày mới. Nếu bạn đồng ý ghi ẩn danh, app chỉ ghi bạn chọn gợi ý thứ mấy – không ghi vị trí, không ghi tên nơi.")}</p>
    </section>
  );
}

export function GanToi({ bao, onDong }) {
  const ct = useChiTiet();
  const [vt, datVt] = useState(null);
  const [bk, datBk] = useState(2);
  const [nhom, datNhom] = useState("tham_quan");
  const [kq, datKq] = useState(null);
  const [ban, datBan] = useState(false);
  const [loi, datLoi] = useState("");
  const [chi_mo, datChiMo] = useState(false);
  async function tim(v, b) {
    datBan(true);
    datLoi("");
    try {
      const r = await api.ganToi(v.lat, v.lon, "tat_ca", b);
      datKq(r);
      if (!r[nhom]?.length) {                               // nhom dang xem rong -> chuyen sang nhom co ket qua
        const co = NHOM.find(([k]) => r[k]?.length);
        if (co) datNhom(co[0]);
      }
    } catch (e) {
      datLoi(e.message);
    } finally {
      datBan(false);
    }
  }
  async function batDau() {
    datBan(true);
    datLoi("");
    try {
      const v = await layViTri();
      datVt(v);
      await tim(v, bk);
    } catch (e) {
      datLoi(e.message);
      datBan(false);
    }
  }
  const doiBk = (b) => {
    datBk(b);
    if (vt) tim(vt, b);
  };
  const [kieu, datKieu] = useState("");                  // loc trong nhom "Thiet yeu"
  const ds = (kq?.[nhom] || []).filter((x) => !chi_mo || nhom === "cho_o" || ["mo", "sap_dong"].includes(x.trang_thai?.ma))
    .filter((x) => nhom !== "thiet_yeu" || !kieu || x.kieu === kieu);
  const rong = kq && !kq.tham_quan.length && !kq.an_uong.length && !kq.cho_o.length && !kq.thiet_yeu?.length;
  return (
    <HopThoai tieu_de={_t("📍 Gần tôi")} onDong={onDong} rong={640}>
      {!vt ? (
        <div className="gt-dau">
          <svg className="gt-vong" viewBox="0 0 120 120" aria-hidden="true" focusable="false">
            <circle cx="60" cy="60" r="56" /><circle cx="60" cy="60" r="38" /><circle cx="60" cy="60" r="20" />
            <circle className="gt-vong-tam" cx="60" cy="60" r="7" />
          </svg>
          <div className="gt-dau-chu">
            <p>{_t("Xem điểm tham quan, quán ăn, chỗ ở quanh vị trí hiện tại – đang mở cửa hay không, đi bộ mấy phút, chỉ đường.")}</p>
            <button className="nut nut-chinh" onClick={batDau} disabled={ban}>
              {ban ? _t("Đang lấy vị trí…") : bt(`📍 ${_t("Dùng vị trí hiện tại")}`)}
            </button>
            <p className="nho"><BT e="🔒" /> {_t("Vị trí chỉ dùng để tìm quanh bạn lúc này: không lưu, không ghi nhật ký, không gửi cho bên thứ ba.")}</p>
          </div>
        </div>
      ) : (
        <>
          <div className="gt-dieu-khien">
            <div className="chon-nhanh" role="group" aria-label={_t("Bán kính")}>
              {BAN_KINH.map((b) => (
                <button key={b} className={`vien-tron ${bk === b ? "dang-chon" : ""}`} aria-pressed={bk === b}
                        onClick={() => doiBk(b)} disabled={ban}>{b < 1 ? `${b * 1000} m` : `${b} km`}</button>
              ))}
            </div>
            <label className="nho"><input type="checkbox" checked={chi_mo} onChange={(e) => datChiMo(e.target.checked)} />{" "}
              {_t("Chỉ nơi đang mở")}</label>
            <button className="nut nut-nho nut-trong" onClick={batDau} disabled={ban}><BT e="🔄" /> {_t("Cập nhật vị trí")}</button>
          </div>
          {kq?.vung_gan && (
            <p className="nho gt-o-dau">
              <BT e="📍" /> {kq.vung_gan.km <= 40 ? `${_t("Bạn đang ở khu vực")} ${kq.vung_gan.ten}` : `${_t("Vùng du lịch gần nhất")}: ${kq.vung_gan.ten} (~${Math.round(kq.vung_gan.km)} km)`}
              {", "}{_t("lúc")} {kq.luc}
            </p>
          )}
          <div className="the-con the-con-rong" role="tablist">
            {NHOM.map(([k, t]) => (
              <button key={k} role="tab" aria-selected={nhom === k} className={nhom === k ? "dang-mo" : ""} onClick={() => datNhom(k)}>
                {bt(_t(t))} {kq ? <span className="so-tab">{(kq[k] || []).length}</span> : ""}
              </button>
            ))}
          </div>
          {nhom === "thiet_yeu" && kq?.thiet_yeu?.length > 0 && (
            <div className="chon-nhanh gt-kieu" role="group" aria-label={_t("Loại tiện ích")}>
              <button className={`vien-tron ${!kieu ? "dang-chon" : ""}`} aria-pressed={!kieu} onClick={() => datKieu("")}>{_t("Tất cả")}</button>
              {Object.entries(KIEU_TI).filter(([k]) => kq.thiet_yeu.some((x) => x.kieu === k)).map(([k, [e, t]]) => (
                <button key={k} className={`vien-tron ${kieu === k ? "dang-chon" : ""}`} aria-pressed={kieu === k}
                        onClick={() => datKieu(k)}><BT e={e} /> {_t(t)}</button>
              ))}
            </div>
          )}
          {ban && <div className="dai-cho">{_t("Đang tìm quanh bạn…")}</div>}
          {rong && !ban && (
            <div className="hop-trong">
              <p>{_t("Chưa có dữ liệu trong bán kính này.")}</p>
              {bk < 10 && <button className="nut nut-nho nut-vien" onClick={() => doiBk(10)}>{_t("Mở rộng 10 km")}</button>}
            </div>
          )}
          {!rong && kq && !ban && (
            ds.length ? (
              <ul className="gt-ds">
                {ds.map((x, i) => <DongGanToi key={(x.ma ?? x.ten) + "-" + i} x={x} loai={nhom} ct={ct} />)}
              </ul>
            ) : (
              <p className="nho">{chi_mo ? _t("Không có nơi nào đang mở trong nhóm này.") : _t("Không có kết quả trong nhóm này.")}</p>
            )
          )}
          <p className="nho">
            {_t("Giờ mở cửa theo dữ liệu của app – có thể thay đổi ngày lễ, nên kiểm tra trước khi đi. Nguồn: OpenStreetMap, Overture Maps, Michelin Guide, báo chí.")}
          </p>
        </>
      )}
      {loi && <p className="loi-chu" role="alert">{loi}</p>}
      {vt && <><DiTiep vt={vt} bao={bao} /><DiNgay vt={vt} bao={bao} /></>}
      <DayLaDau />
      <section className="gt-khan">
        <GuiViTri bao={bao} />
      </section>
    </HopThoai>
  );
}

// 📷 DAY LA DAU? (03/12/2026, nhan_dien_anh.py): chup / chon anh -> diem khop nhat (toa do GPS trong anh + so hinh voi anh
// Commons cua diem). Anh gui len may chu chi de nhan dien, KHONG luu.
function DayLaDau() {
  const ct = useChiTiet();
  const [kq, datKq] = useState(null);
  const [ban, datBan] = useState(false);
  const [loi, datLoi] = useState("");
  async function chon(e) {
    const tep = e.target.files?.[0];
    e.target.value = "";
    if (!tep) return;
    datBan(true);
    datLoi("");
    datKq(null);
    try {
      datKq(await api.nhanDienAnh(tep));
    } catch (er) {
      datLoi(er.message);
    } finally {
      datBan(false);
    }
  }
  const cach = { gps: _t("theo tọa độ trong ảnh"), anh: _t("theo hình ảnh"), "gps+anh": _t("theo tọa độ và hình ảnh") };
  return (
    <section className="gt-day-la-dau">
      <h3 className="gt-muc">{_t("Đây là đâu?")}</h3>
      <p className="nho">{_t("Chụp hoặc chọn một ảnh, app đoán đó là điểm nào nhờ tọa độ lưu trong ảnh và so với ảnh của các điểm. Ảnh không được lưu lại.")}</p>
      <label className="nut nut-nho nut-vien">
        <BT e="📷" /> {ban ? _t("Đang nhận diện…") : _t("Chụp / chọn ảnh")}
        <input type="file" accept="image/*" capture="environment" hidden onChange={chon} disabled={ban} />
      </label>
      {loi && <p className="loi-chu" role="alert">{loi}</p>}
      {kq && (kq.ung_vien.length ? (
        <>
          <p className="nho">{_t("Kết quả")} {cach[kq.cach] || ""}:</p>
          {kq.cach === "anh" && (
            <p className="nho">{_t("Chỉ đoán theo hình nên có thể nhầm giữa các điểm giống nhau. Hãy đối chiếu trước khi tin.")}</p>
          )}
          <ul className="gt-ds">
            {kq.ung_vien.map((x, i) => (
              <li key={x.ma} className="gt-dong">
                <div className="gt-ten">
                  <button className="ten-link" onClick={() => ct.moChiTiet(x.ma)}>{x.ten}</button>
                  <span className="nho gt-km">{x.ten_vung}</span>
                </div>
                <div className="gt-phu nho">{x.ly_do}</div>
              </li>
            ))}
          </ul>
        </>
      ) : (
        <p className="nho">{kq.cach === "khong"
          ? _t("Ảnh không có tọa độ và chưa có dữ liệu để so hình – hãy thử ảnh chụp bằng điện thoại có bật vị trí.")
          : _t("Chưa nhận ra điểm nào trong app khớp với ảnh này.")}</p>
      ))}
    </section>
  );
}

// gan 1 lan trong App: mo hop "Gan toi" tu bat ky dau (moGanToi())
export function GanToiHost({ bao }) {
  const [mo, datMo] = useState(false);
  useEffect(() => {
    const f = () => datMo(true);
    window.addEventListener("gan-toi:mo", f);
    return () => window.removeEventListener("gan-toi:mo", f);
  }, []);
  return mo ? <GanToi bao={bao} onDong={() => datMo(false)} /> : null;
}
