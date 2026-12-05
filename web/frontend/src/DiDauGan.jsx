// 🚗 DI DAU GAN NHA / CUOI TUAN NAY (23/11/2026; Google Flights / Kayak "Explore"): chon noi o (vung cua app hoac 34 tinh /
// thanh), so ngay, so nguoi, ngan sach (tuy chon) -> vung trong vai gio duong, uoc tinh ca chuyen (di lai khu hoi + o + an
// + ve), danh gia thoi tiet thang di (+ du bao that neu sat ngay). Bam "Lập lịch" -> lich day du o trang chinh (cau co
// "tu <noi di>" -> tinh chang di + ve). Noi o chon gan nhat nho tren trinh duyet nay (localStorage), khong gui di dau khac.
import { useEffect, useState } from "react";
import { api } from "./api.js";
import { ngayVN, trieu } from "./dinh_dang.js";
import { tt as _t } from "./giao_dien.jsx";
import { phat } from "./su_kien.js";
import { Anh } from "./thanh_phan.jsx";
import { nhanLyDo } from "./ThangNenDi.jsx";
import { BT, bt } from "./bieu_tuong.jsx";

const KHOA = "tb_di_dau_gan";
const MUC = { hop: ["✅", "Thời tiết hợp", "chip-hop"], luu_y: ["⚠️", "Lưu ý thời tiết", "chip-xu"],
  khong_hop: ["⛔", "Không hợp tháng này", "chip-mua"], chua_ro: ["❔", "Chưa rõ thời tiết", "chip-tt"] };

const doc = () => {
  try {
    return JSON.parse(localStorage.getItem(KHOA) || "null") || {};
  } catch {
    return {};
  }
};

export default function DiDauGan({ ch, bao }) {
  const nho = doc();
  const [tu, datTu] = useState(nho.tu || "");
  const [so_ngay, datSoNgay] = useState(nho.so_ngay || 2);
  const [so_nguoi, datSoNguoi] = useState(nho.so_nguoi || 2);
  const [ngan_sach, datNganSach] = useState(nho.ngan_sach || "");
  const [kq, datKq] = useState(null);
  const [ban, datBan] = useState(false);
  useEffect(() => {
    try {
      localStorage.setItem(KHOA, JSON.stringify({ tu, so_ngay, so_nguoi, ngan_sach }));
    } catch {
      /* che do rieng tu */
    }
  }, [tu, so_ngay, so_nguoi, ngan_sach]);
  async function tim(e) {
    e?.preventDefault();
    if (!tu) return bao(_t("Hãy chọn nơi bạn đi từ"), "loi");
    datBan(true);
    try {
      datKq(await api.diDauGan({ tu, so_ngay: Number(so_ngay), so_nguoi: Number(so_nguoi),
        ngan_sach: ngan_sach ? Number(String(ngan_sach).replace(",", ".")) * 1e6 : null }));
    } catch (e2) {
      bao(e2.message, "loi");
    } finally {
      datBan(false);
    }
    return undefined;
  }
  const lap = (x) => {
    phat("tro-ly:mo-lich", { cau: x.cau, ngay_bd: kq.ngay_bd });
    setTimeout(() => document.getElementById("lich-chinh")?.scrollIntoView({ behavior: "smooth" }), 200);
  };
  return (
    <details className="di-dau-gan" open={!!kq || undefined}>
      <summary className="ke-dau">
        <h2>{_t("Cuối tuần này đi đâu gần nhà?")}</h2>
        <p className="nho">{_t("Chọn nơi bạn ở – app tìm vùng đi trong vài giờ, ước tính chi phí cả chuyến và thời tiết tháng đi.")}</p>
      </summary>
      <form className="ddg-mau" onSubmit={tim}>
        <label>
          <span className="nho">{_t("Đi từ")}</span>
          <select className="o-nhap" value={tu} onChange={(e) => datTu(e.target.value)} required>
            <option value="">{_t("– chọn –")}</option>
            {ch.tinh_thanh?.length > 0 && (
              <optgroup label={_t("Tỉnh / thành phố (34, từ 1/7/2025)")}>
                {ch.tinh_thanh.map((v) => <option key={v.ma} value={v.ma}>{v.ten}</option>)}
              </optgroup>
            )}
            <optgroup label={_t("Vùng du lịch")}>
              {ch.vung.map((v) => <option key={v.ma} value={v.ma}>{v.ten}</option>)}
            </optgroup>
          </select>
        </label>
        <label>
          <span className="nho">{_t("Số ngày")}</span>
          <select className="o-nhap" value={so_ngay} onChange={(e) => datSoNgay(Number(e.target.value))}>
            {[1, 2, 3, 4].map((n) => <option key={n} value={n}>{n}</option>)}
          </select>
        </label>
        <label>
          <span className="nho">{_t("Số người")}</span>
          <input className="o-nhap" type="number" min={1} max={10} value={so_nguoi} onChange={(e) => datSoNguoi(e.target.value)} />
        </label>
        <label>
          <span className="nho">{_t("Ngân sách (triệu, tùy chọn)")}</span>
          <input className="o-nhap" inputMode="decimal" value={ngan_sach} placeholder="vd 5" onChange={(e) => datNganSach(e.target.value)} />
        </label>
        <button className="nut nut-chinh" disabled={ban}>{ban ? _t("Đang tìm…") : bt(`🔎 ${_t("Tìm")}`)}</button>
      </form>
      {kq && (
        <>
          <p className="nho">
            {_t("Từ")} <b>{kq.ten_di}</b>, {kq.so_ngay} {_t("ngày")}, {kq.so_nguoi} {_t("người")}, {_t("đi")} {ngayVN(kq.ngay_bd)}
            {" "}· {_t("tối đa")} ~{kq.gio_toi_da} {_t("giờ đường")}{kq.ghi_chu ? ` · ${kq.ghi_chu}` : ""}
          </p>
          {!kq.ds.length ? (
            <div className="hop-trong"><p>{_t("Không có vùng nào trong khoảng thời gian đi này – thử thêm ngày.")}</p></div>
          ) : (
            <div className="ddg-luoi">
              {kq.ds.map((x) => (
                <article key={x.ma} className="the ddg-the">
                  <Anh anh={x.anh} bieu_tuong="🧭" ten={x.ten} cao={110} />
                  <div className="the-than">
                    <h3>{x.ten}</h3>
                    <p className="nho"><BT e={/máy bay/.test(x.phuong_tien) ? "✈" : "🚌"} /> {_t(x.phuong_tien)} · ~{String(x.gio).replace(".", ",")} {_t("giờ")} {_t("một chiều")}</p>
                    <p><b>~{trieu(x.tong)}</b> <span className="nho">{_t("cả chuyến")}{x.vuot_ngan_sach ? ` · ${_t("vượt ngân sách")}` : ""}</span></p>
                    <p className="nho">{_t("đi lại")} {trieu(x.di_lai)} · {_t("ở + ăn")} {trieu(x.o_an)} · {_t("vé")} {trieu(x.ve)}</p>
                    <span className={`chip ${MUC[x.muc][2]}`}><BT e={MUC[x.muc][0]} /> {_t(MUC[x.muc][1])}</span>
                    <p className="nho">{nhanLyDo(x)}</p>
                    {x.du_bao && (
                      <p className="nho"><BT e="🌦" /> {_t("Dự báo")} {ngayVN(kq.ngay_bd).slice(0, 5)}: {bt(x.du_bao.mo_ta)} {Math.round(x.du_bao.tmin ?? x.du_bao.tmax)}–{Math.round(x.du_bao.tmax)}°C
                        {x.du_bao.p_mua != null ? `, ${_t("mưa")} ${Math.round(x.du_bao.p_mua * 100)}%` : ""}</p>
                    )}
                    <button className="nut nut-nho nut-chinh" onClick={() => lap(x)}><BT e="🗓" /> {_t("Lập lịch")}</button>
                  </div>
                </article>
              ))}
            </div>
          )}
          <p className="nho">{_t(kq.luu_y)}</p>
        </>
      )}
    </details>
  );
}
