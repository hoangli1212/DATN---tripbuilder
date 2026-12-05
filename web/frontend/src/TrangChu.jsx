// TRANG CHINH (20/11/2026 - don gian hoa giao dien): MOT o nhap duy nhat gop "Lap lich bang mot cau" + tro ly AI.
// Nguoi dung ke chuyen di hoac hoi bat cu dieu gi -> tro ly tra loi kem the goi y; khi tro ly lap lich, lich day du (sua
// duoc, luu, xuat) hien ngay ben duoi (MotCau o che do nhung). Tro ly AI loi / chua co key -> tu lap lich bang bo hieu
// cau cua app. Nguoi muon tu chon thi sang tab Kham pha.
// (22/11/2026) them: the HOM NAY (dang trong chuyen di: diem tiep theo, chi duong, thoi tiet) va LICH MAU bam la co.
import { useEffect, useState } from "react";
import { useQuery } from "@tanstack/react-query";
import MotCau from "./MotCau.jsx";
import { CAU_HOI_MAU, DanhSachTin, ONhap, useHoiThoai } from "./TroLyAI.jsx";
import { tt as _t, tenThang } from "./giao_dien.jsx";
import { api, tk } from "./api.js";
import { homNayISO, ngayVN, tien, trieu } from "./dinh_dang.js";
import { Anh, Chips } from "./thanh_phan.jsx";
import { useTaiKhoan } from "./tai_khoan.jsx";
import { choMoChuyen, lichChu, phat } from "./su_kien.js";
import { GuiViTri, moGanToi } from "./GanToi.jsx";
import DiDauGan from "./DiDauGan.jsx";
import { docGanDay, themGanDay, xoaGanDay } from "./gan_day.js";
import { BT, boBieuTuong, bt } from "./bieu_tuong.jsx";
import { thayNha, useNhaAI } from "./nha_ai.js";

const phut = (hhmm) => {
  const m = /^(\d{1,2}):(\d{2})/.exec(String(hhmm || ""));
  return m ? Number(m[1]) * 60 + Number(m[2]) : null;
};

// ---------------------------------------------------------------- HOM NAY: lich (dang xem / da luu) co ngay hom nay
function HomNay({ onDen, bao }) {
  const tai_khoan = useTaiKhoan();
  const nd = tai_khoan?.nd;
  const [bay_gio, datBayGio] = useState(() => new Date());
  const hom_nay = homNayISO(bay_gio);
  // TanStack Query: lam moi moi 10 phut, khi quay lai tab, khi lich doi (truy_van.js); tai khoan doi -> khoa moi
  const { data: x } = useQuery({
    queryKey: ["hom_nay", hom_nay, nd?.id ?? 0],
    queryFn: () => api.homNay(hom_nay).then((r) => (r.co ? r : null)),
    refetchInterval: 10 * 60 * 1000,
    refetchOnWindowFocus: true,
  });
  const { data: tt = null } = useQuery({
    queryKey: ["thoi_tiet", x?.vung],
    queryFn: () => api.thoiTiet(x.vung),
    enabled: !!x?.vung,
    staleTime: 30 * 60 * 1000,
  });
  useEffect(() => {
    const hien = () => document.visibilityState === "visible" && datBayGio(new Date());
    const id = setInterval(() => datBayGio(new Date()), 60 * 1000);
    document.addEventListener("visibilitychange", hien);
    return () => {
      clearInterval(id);
      document.removeEventListener("visibilitychange", hien);
    };
  }, []);
  const { data: ct } = useQuery({                     // 💸 da chi hom nay (lich da luu, da dang nhap) - TravelSpend
    queryKey: ["chi_tieu_hom_nay", x?.id_lich, hom_nay],
    queryFn: () => tk.chiTieu(x.id_lich),
    enabled: !!nd && x?.nguon === "da_luu" && !!x?.id_lich,
    staleTime: 5 * 60 * 1000,
  });
  if (!x) return null;
  const chi_hn = ct?.theo_ngay?.find((d) => d.ngay === x.ngay);
  const bn = bay_gio.getHours() * 60 + bay_gio.getMinutes();
  const diem = x.muc.filter((m) => m.loai_nut === "dia_danh" || m.loai_nut === "an");
  const i_dang = diem.findIndex((m) => phut(m.gio) != null && phut(m.gio) <= bn && bn < (phut(m.roi) ?? phut(m.gio) + 60));
  const i_tiep = diem.findIndex((m) => phut(m.gio) != null && phut(m.gio) > bn);
  const dang = i_dang >= 0 ? diem[i_dang] : null;
  const tiep = i_tiep >= 0 ? diem[i_tiep] : null;
  const muc_tieu = dang || tiep;
  // chi duong toi muc dau tien CO TOA DO (bua an -> quan goi y); bua an khong co quan -> diem tham quan tiep theo
  const toa = (m) => (m?.lat != null ? [m.lat, m.lon, m.ten] : m?.quan?.lat != null ? [m.quan.lat, m.quan.lon, m.quan.ten] : null);
  const dich = [dang, ...diem.slice(Math.max(i_tiep, 0))].map(toa).find(Boolean);
  const chi_duong = dich && (dang || tiep)
    ? `https://www.google.com/maps/dir/?api=1&destination=${dich[0]},${dich[1]}&travelmode=driving` : null;
  const ten_muc = (m) => (m.loai_nut === "an" ? `🍜 ${m.ten}${m.quan ? ` – ${m.quan.ten}` : ""}` : `${m.bieu_tuong || "📍"} ${m.ten}`);
  const mo = () => {
    if (x.nguon === "da_luu") return onDen("tai_khoan", "lich");
    if (lichChu.ten === "kham_pha") return onDen("kham_pha");
    return onDen("mot_cau");
  };
  return (
    <section className="hom-nay" aria-label={_t("Lịch hôm nay")}>
      <div className="hom-nay-dau">
        <div>
          <span className="nho">{_t("Hôm nay")} · {ngayVN(x.ngay)} · {_t("ngày")} {x.ngay_thu}/{x.so_ngay}</span>
          <h2>{x.ten_vung || x.ten}</h2>
          {x.ten && x.ten !== x.ten_vung && <span className="nho">{x.ten}</span>}
        </div>
        {tt && (
          <div className="hom-nay-tt" title="WeatherAPI.com">
            <b>{tt.nhiet != null ? `${Math.round(tt.nhiet)}°` : ""}</b>
            <span className="nho">{bt(tt.mo_ta)}{tt.dang_mua ? ` · ${_t("đang mưa")}` : tt.sap_mua ? ` · ${_t("mưa từ")} ${tt.sap_mua}` : ""}</span>
          </div>
        )}
      </div>
      {muc_tieu ? (
        <div className="hom-nay-tiep">
          {dang && (
            <>
              <span className="nho">{_t("Bây giờ")} · {dang.gio}{dang.roi ? `–${dang.roi}` : ""}</span>
              <b>{bt(ten_muc(dang))}</b>
              {dang.quan?.dia_chi && <span className="nho"><BT e="📍" /> {dang.quan.dia_chi}{dang.quan.mon ? ` · ${dang.quan.mon}` : ""}</span>}
            </>
          )}
          {tiep && (
            <span className={dang ? "nho" : ""}>
              {dang ? `${_t("Tiếp theo")} ${tiep.gio}: ` : ""}
              {!dang && <span className="nho">{_t("Tiếp theo")} · {tiep.gio}{tiep.roi ? `–${tiep.roi}` : ""}<br /></span>}
              {dang ? bt(ten_muc(tiep)) : <b>{bt(ten_muc(tiep))}</b>}
            </span>
          )}
          <div className="hang-nut">
            {chi_duong && (
              <a className="nut nut-nho nut-chinh" href={chi_duong} target="_blank" rel="noopener noreferrer">
                <BT e="🧭" /> {_t("Chỉ đường tới")} {dich[2]}
              </a>
            )}
            <button className="nut nut-nho nut-vien" onClick={mo}><BT e="🗓" /> {_t("Mở lịch hôm nay")}</button>
            <button className="nut nut-nho nut-vien" onClick={moGanToi}><BT e="📍" /> {_t("Gần tôi")}</button>
          </div>
        </div>
      ) : (
        <div className="hom-nay-tiep">
          <b><BT e="🎉" /> {_t("Đã xong các điểm của hôm nay")}</b>
          {x.ve_nha && <span className="nho"><BT e="🏠" /> {_t("Về")} {x.ve_nha.den} {x.ve_nha.gio_di}</span>}
          <div className="hang-nut">
            <button className="nut nut-nho nut-vien" onClick={mo}><BT e="🗓" /> {_t("Xem lịch")}</button>
          </div>
        </div>
      )}
      <ol className="hom-nay-ds">
        {diem.map((m, i) => (
          <li key={i} className={i === i_dang ? "dang" : (phut(m.roi) ?? phut(m.gio)) != null && (phut(m.roi) ?? phut(m.gio)) <= bn ? "qua" : ""}>
            <span className="gio">{m.gio}</span> <BT e={m.loai_nut === "an" ? "🍜" : m.bieu_tuong || "📍"} /> {m.ten}
          </li>
        ))}
      </ol>
      <p className="nho">
        {bt(_t("Trễ giờ, trời mưa hay hơi mệt? Mở lịch → “🧭 Tôi đang đi chuyến này” để lập lại phần còn lại của hôm nay."))}
      </p>
      {chi_hn && (
        <p className={`nho chi-hom-nay ${chi_hn.con < 0 ? "canh-chu" : ""}`}>
          <BT e="💸" /> {_t("Hôm nay đã chi")} <b>{tien(chi_hn.thuc_te)}</b> / {_t("dự kiến")} {tien(chi_hn.du_kien)}
          {chi_hn.con < 0 ? <> – <BT e="⚠" /> {_t("vượt")} {tien(-chi_hn.con)}</> : ""}{" "}
          <button className="ten-link" onClick={() => {
            choMoChuyen.id = x.id_lich;
            choMoChuyen.muc = "chi_tieu";
            onDen("tai_khoan", "lich");
          }}><BT e="➕" /> {_t("Ghi khoản chi")}</button>
        </p>
      )}
      <GuiViTri bao={bao} />
    </section>
  );
}

// ---------------------------------------------------------------- LICH MAU: noi hop thang -> bam la co lich
// (01/12/2026, web/DESIGN.md "Trang chủ"): noi DAU (hop nhat thang nay) len BUU THIEP canh o ke chuyen di; cac noi con lai
// thanh DAI DIEM DEN ben duoi. Cung mot truy van (khoa ["lich_mau", thang]) -> khong goi them API.
function useLichMau(ch) {
  const ngay = ch.ngay_mac_dinh || homNayISO();
  const thang = Number(ngay.slice(5, 7));
  const { data: ds } = useQuery({                     // lich mau doi theo thang -> giu 1 gio
    queryKey: ["lich_mau", thang],
    queryFn: () => api.lichMau(thang).then((r) => r.ds || []),
    staleTime: 60 * 60 * 1000,
  });
  return { ds: ds || [], ngay, thang };
}


// BIEN CHI DAN (02/12/2026, huong B): 3 noi hop nhat thang nay tren mot tam bien quoc lo; so ben phai = ngan sach ca
// chuyen. MOT mui ten "di thang" chung cho ca cot (bien that: nhieu noi cung huong) - khong ve mui ten tuy y (sai thong tin).
function BienChiDan({ ds, ngay, thang }) {
  if (!ds.length) return <div className="bien-chi-dan bcd-cho" aria-hidden="true" />;
  const dau = ds[0];
  return (
    <aside className="bien-chi-dan" aria-label={`${tenThang(thang)} ${_t("hợp đi")}`}>
      <div className="bcd-trong">
        <p className="bcd-dau">{tenThang(thang)} {_t("hợp đi")}, {dau.so_ngay} {_t("ngày cho")} {dau.so_nguoi} {_t("người")}</p>
        <div className="bcd-than">
          <svg className="bcd-mui" viewBox="0 0 24 48" fill="none" stroke="currentColor" strokeWidth="3.2" strokeLinecap="round"
               strokeLinejoin="round" aria-hidden="true" focusable="false"><path d="M12 46V4" /><path d="m3 13 9-9 9 9" /></svg>
          <div className="bcd-ds">
            {ds.map((v) => (
              <button key={v.ma} type="button" className="bcd-dong" title={v.cau}
                      onClick={() => phat("tro-ly:mo-lich", { cau: v.cau, ngay_bd: ngay })}>
                <b>{v.ten}</b>
                <span className="bcd-tien">{trieu(v.ngan_sach)}</span>
              </button>
            ))}
          </div>
        </div>
      </div>
      <p className="nho bcd-chu">{_t("Số bên phải là ngân sách cả chuyến, đã tính ở, ăn, vé và đi lại. Bấm một nơi để lập lịch.")}</p>
    </aside>
  );
}

// ---------------------------------------------------------------- TU MOT CAU TOI CHUYEN DI: 3 chang (trinh tu that)
const CHANG = [
  ["Kể chuyến đi", "Nơi muốn đến, mấy ngày, mấy người, bao nhiêu tiền – gõ hoặc nói một câu. Thiếu gì app hỏi lại."],
  ["Nhận lịch từng ngày", "Giờ giấc, đường đi, vé, bữa ăn và chỗ ở, cộng lại không vượt ngân sách. Điểm nào không hợp thì đổi riêng điểm đó."],
  ["Đi và chỉnh tại chỗ", "Trời mưa, trễ giờ hay muốn ghé thêm: app gợi ý nơi gần, đang mở cửa, hợp với nơi bạn vừa đi."],
];

function LoTrinhMotCau() {
  return (
    <section className="lo-trinh-mot-cau" aria-labelledby="ltmc-tieu-de">
      <h2 id="ltmc-tieu-de">{_t("Từ một câu tới chuyến đi")}</h2>
      <ol className="ltmc-chang">
        {CHANG.map(([ten, mo_ta], i) => (
          <li key={ten}>
            <span className="ltmc-so" aria-hidden="true">{i + 1}</span>
            <b>{_t(ten)}</b>
            <p>{_t(mo_ta)}</p>
          </li>
        ))}
      </ol>
    </section>
  );
}

function LichMau({ ds, ngay, thang }) {
  if (!ds?.length) return null;
  return (
    <section className="lich-mau">
      <div className="ke-dau">
        <h2>{tenThang(thang)} {_t("hợp đi đâu")}</h2>
        <p className="nho">{_t("Thời tiết tháng này thuận lợi; ngân sách đã tính đủ ở, ăn, vé và đi lại. Bấm để lập lịch rồi sửa tùy ý.")}</p>
      </div>
      <div className="lich-mau-luoi">
        {ds.map((v) => (
          <button key={v.ma} className="the the-lich-mau"
                  onClick={() => phat("tro-ly:mo-lich", { cau: v.cau, ngay_bd: ngay })} title={v.cau}>
            <Anh anh={v.anh} bieu_tuong="🧭" ten={v.ten} cao={110} />
            <div className="the-than">
              <b>{v.ten}</b>
              <span className="nho">{v.so_ngay} {_t("ngày")}, {v.so_nguoi} {_t("người")}, {_t("khoảng")} {trieu(v.ngan_sach)}</span>
              <Chips ds={v.chips} toi_da={2} />
            </div>
          </button>
        ))}
      </div>
    </section>
  );
}

export default function TrangChu({ ch, bao, onDen }) {
  const nha_ai = useNhaAI();
  const { ds, cho, gui, xoa } = useHoiThoai();
  const [gan_day, datGanDay] = useState(() => docGanDay("cau"));       // cau ke gan day - chi luu tren may nay
  const lm = useLichMau(ch);
  const co = ds.length > 0;
  // GIAO DIEN GON (23/11/2026): 3 cau mau (2 lap lich + 1 cau hoi) thay vi 6 - lich mau ben duoi da du goi y
  const mau = [...ch.cau_mau.slice(0, 2).map((c) => ["🗓️", c.cau, c.nhan]), ...CAU_HOI_MAU.slice(0, 1).map(([i, g]) => [i, g, g])];
  return (
    <div className="trang-chu">
      <HomNay onDen={onDen} bao={bao} />
      <div className={"tc-hero" + (co ? " co-tin" : "")}>
      <section className={"tc-hop" + (co ? " co-tin" : "")}>
        {!co ? (
          <div className="tc-chao">
            <h1>{_t("Kể chuyến đi bằng một câu")}</h1>
            <p>{_t("Nơi muốn đến, mấy ngày, mấy người, bao nhiêu tiền – app lập lịch từng ngày vừa ngân sách, rồi đi cùng bạn trên đường. Hỏi giá, thời tiết hay chỗ ở cũng được.")}</p>
          </div>
        ) : (
          <div className="tc-dau">
            <b><BT e="✨" /> {_t("Trợ lý lên kế hoạch")}</b>
            <button className="nut nut-nho nut-trong" onClick={xoa} disabled={!!cho}>{bt(_t("↺ Bắt đầu lại"))}</button>
          </div>
        )}
        {co && (
          <div className="tc-tin" aria-live="polite">
            <DanhSachTin onDen={onDen} du_phong />
          </div>
        )}
        <ONhap lon={!co} du_phong tu_focus={!co} onDaGui={(c) => datGanDay(themGanDay("cau", c))}
               placeholder={co ? _t("Hỏi tiếp hoặc kể chuyến đi khác…")
                 : _t("vd: Đà Nẵng 3 ngày 2 người 6 triệu, thích biển và ẩm thực")} />
        {!co && (
          <div className="tc-mau">
            {mau.map(([i, cau, nhan]) => (
              <button key={cau} className="vien-tron" onClick={() => gui(cau, { du_phong: true })} title={cau}>
                {boBieuTuong(_t(nhan)) !== _t(nhan) ? bt(_t(nhan)) : <><BT e={i} /> {_t(nhan)}</>}
              </button>
            ))}
          </div>
        )}
        {!co && gan_day.length > 0 && (
          <div className="gan-day" role="group" aria-label={_t("Câu bạn đã kể gần đây")}>
            <span className="nho"><BT e="🕘" /> {_t("Gần đây:")}</span>
            {gan_day.map((c) => (
              <button key={c} className="vien-tron gan-day-chip" title={c}
                      onClick={() => (datGanDay(themGanDay("cau", c)), gui(c, { du_phong: true }))}>{c}</button>
            ))}
            <button type="button" className="nut-chu nho" onClick={() => datGanDay(xoaGanDay("cau"))}
                    title={_t("Chỉ lưu trên trình duyệt này")}>{_t("Xóa lịch sử")}</button>
          </div>
        )}
        <p className="tc-luu-y nho">
          {thayNha(_t("Câu bạn nhập được gửi tới mô hình AI bên ngoài (Groq) để hiểu và tra cứu – đừng nhập thông tin cá nhân. Giá chỉ để tham khảo."), nha_ai)}
        </p>
      </section>
      {!co && <BienChiDan ds={lm.ds.slice(0, 3)} ngay={lm.ngay} thang={lm.thang} />}
      </div>

      <div id="lich-chinh">
        <MotCau ch={ch} bao={bao} nhung onDen={onDen} />
      </div>

      {!co && <LichMau ds={lm.ds.slice(3)} ngay={lm.ngay} thang={lm.thang} />}

      {!co && <LoTrinhMotCau />}

      {!co && <DiDauGan ch={ch} bao={bao} />}


    </div>
  );
}
