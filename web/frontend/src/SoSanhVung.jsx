// ⚖️ SO SANH 2-3 VUNG CANH NHAU (25/11/2026; Kayak / Google Travel compare): chi phi ngay / nguoi, thoi tiet thang chon,
// cac thang hop, so diem theo nhom, diem noi bat, (tu noi o) thoi gian + tien di lai. O tot nhat moi hang danh dau ⭐ (kem
// chu, khong chi dua vao mau). Mo tu Kham pha hoac menu ⋯ Them.
import { useEffect, useState } from "react";
import { api } from "./api.js";
import { tien, trieu } from "./dinh_dang.js";
import { HopThoai } from "./tai_khoan.jsx";
import { tt as _t, tenThang } from "./giao_dien.jsx";
import { phat } from "./su_kien.js";
import { Anh } from "./thanh_phan.jsx";
import { nhanLyDo } from "./ThangNenDi.jsx";
import { BT, bt } from "./bieu_tuong.jsx";

export const moSoSanhVung = (vung = []) => phat("so-sanh-vung:mo", { vung });
const MUC = { hop: "✅ Hợp", luu_y: "⚠️ Lưu ý", khong_hop: "⛔ Không hợp", chua_ro: "❔ Chưa rõ" };
const DIEM_MUC = { hop: 0, luu_y: 1, chua_ro: 1, khong_hop: 2 };

function SoSanhVung({ ch, vung_dau, onDong, onDen }) {
  // luon du 3 o (mo tu menu: vung_dau = [] -> truoc day chi 2 o, chon "vung thu 3" khong co tac dung)
  const [vung, datVung] = useState(() => [...vung_dau, "", "", ""].slice(0, 3));
  const [thang, datThang] = useState(ch.thang_nay || new Date().getMonth() + 1);
  const [tu, datTu] = useState(() => {
    try {
      return JSON.parse(localStorage.getItem("tb_di_dau_gan") || "{}").tu || "";
    } catch {
      return "";
    }
  });
  const [kq, datKq] = useState(null);
  const [loi, datLoi] = useState("");
  const chon = vung.filter(Boolean);
  useEffect(() => {
    if (new Set(chon).size < 2) {
      datKq(null);
      return undefined;
    }
    let huy = false;
    datLoi("");
    api.soSanhVung([...new Set(chon)], thang, tu).then((r) => !huy && datKq(r)).catch((e) => !huy && datLoi(e.message));
    return () => {
      huy = true;
    };
  }, [vung.join(","), thang, tu]);                       // eslint-disable-line react-hooks/exhaustive-deps
  const tot = (ds, ham, nho = true) => {
    const gt = ds.map(ham).filter((x) => x != null);
    if (!gt.length) return null;
    return nho ? Math.min(...gt) : Math.max(...gt);
  };
  const v = kq?.vung || [];
  const dong = (nhan, ham, the_hien, nho = true) => {
    const t = tot(v, ham, nho);
    return (
      <tr>
        <th scope="row">{_t(nhan)}</th>
        {v.map((x) => {
          const gt = ham(x);
          const nhat = gt != null && gt === t && v.filter((y) => ham(y) === t).length < v.length;
          return <td key={x.ma} className={nhat ? "ss-tot" : ""}>{the_hien(x)}{nhat ? " ⭐" : ""}</td>;
        })}
      </tr>
    );
  };
  return (
    <HopThoai tieu_de={_t("⚖️ So sánh vùng")} onDong={onDong} rong={960} lop="ssv">
      <div className="ssv-chon">
        {[0, 1, 2].map((i) => (
          <select key={i} className="o-nhap" value={vung[i]} aria-label={`${_t("Vùng")} ${i + 1}`}
                  onChange={(e) => datVung(vung.map((x, j) => (j === i ? e.target.value : x)))}>
            <option value="">{i < 2 ? _t("– chọn vùng –") : _t("– (tùy chọn) vùng thứ 3 –")}</option>
            {ch.vung.map((x) => <option key={x.ma} value={x.ma}>{x.ten}</option>)}
          </select>
        ))}
        <select className="o-nhap" value={thang} onChange={(e) => datThang(Number(e.target.value))} aria-label={_t("Tháng đi")}>
          {Array.from({ length: 12 }, (_, i) => <option key={i + 1} value={i + 1}>{tenThang(i + 1)}</option>)}
        </select>
        <select className="o-nhap" value={tu} onChange={(e) => datTu(e.target.value)} aria-label={_t("Đi từ")}>
          <option value="">{_t("Đi từ (tùy chọn)")}</option>
          {ch.tinh_thanh?.map((x) => <option key={x.ma} value={x.ma}>{x.ten}</option>)}
        </select>
      </div>
      {loi && <p className="loi-chu">{loi}</p>}
      {new Set(chon).size < 2 && <p className="nho">{_t("Chọn ít nhất 2 vùng khác nhau để so sánh.")}</p>}
      {v.length >= 2 && (
        <div className="bang-cuon">
          <table className="bang ssv-bang">
            <thead>
              <tr>
                <th />
                {v.map((x) => (
                  <th key={x.ma} scope="col" className="ssv-dau">
                    <Anh anh={x.anh} bieu_tuong="🧭" ten={x.ten} cao={118} />
                    <b>{x.ten}</b>
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {dong(`Thời tiết tháng ${kq.thang}`, (x) => DIEM_MUC[x.muc], (x) => <><span className={`ssv-muc ssv-${x.muc}`}>{bt(_t(MUC[x.muc]))}</span><br /><span className="nho">{nhanLyDo(x)}</span></>)}
              {dong("Mưa TB / trưa", (x) => x.mua_mm, (x) => `${x.mua_mm ?? "–"} mm, ${x.tmax ?? "–"}°C`)}
              {dong("Tháng hợp đi", (x) => x.thang_hop.length, (x) => (x.thang_hop.length ? x.thang_hop.map((m) => `T${m}`).join(", ") : "–"), false)}
              {dong("Chi phí / người / ngày", (x) => x.ngay_nguoi, (x) => tien(x.ngay_nguoi))}
              {dong("Phòng 3 sao / đêm", (x) => x.ks_dem.ba_sao, (x) => tien(x.ks_dem.ba_sao))}
              {kq.tu && dong(`Đi từ ${kq.ten_tu || ""}`, (x) => x.di_tu?.gio ?? 0, (x) => (x.di_tu
                ? <><BT e={/máy bay/.test(x.di_tu.phuong_tien) ? "✈" : "🚌"} /> ~{String(x.di_tu.gio).replace(".", ",")} {_t("giờ")}, {trieu(x.di_tu.tien)}</>
                : _t("ngay tại chỗ")))}
              {dong("Số điểm tham quan", (x) => x.so_diem, (x) => x.so_diem, false)}
              <tr>
                <th scope="row">{_t("Nhiều nhất")}</th>
                {v.map((x) => <td key={x.ma} className="nho">{x.nhom.slice(0, 3).map(([n, so]) => `${_t(n)} (${so})`).join(", ")}</td>)}
              </tr>
              <tr>
                <th scope="row">{_t("Nổi bật")}</th>
                {v.map((x) => <td key={x.ma} className="nho">{x.noi_bat.map((d) => d.ten).join(", ")}</td>)}
              </tr>
              <tr>
                <th scope="row">{_t("Biển / núi")}</th>
                {v.map((x) => (
                  <td key={x.ma}>
                    {x.bien && <span className="bt-chu"><BT e="🏖" /> {_t("biển")}</span>}
                    {x.bien && x.nui && " và "}
                    {x.nui && <span className="bt-chu"><BT e="⛰" /> {_t("núi")}</span>}
                    {!x.bien && !x.nui && "–"}
                  </td>
                ))}
              </tr>
              <tr>
                <th scope="row" />
                {v.map((x) => (
                  <td key={x.ma}>
                    <button className="nut nut-nho nut-chinh" onClick={() => {
                      onDong();
                      onDen("kham_pha");
                      setTimeout(() => phat("tro-ly:chon-vung", { ma: x.ma }), 50);
                    }}>{_t("Chọn vùng này")}</button>
                  </td>
                ))}
              </tr>
            </tbody>
          </table>
        </div>
      )}
      {kq && <p className="nho">⭐ {_t("tốt nhất ở hàng đó")}. {_t(kq.ghi_chu)}</p>}
    </HopThoai>
  );
}

export function SoSanhVungHost({ ch, onDen }) {
  const [mo, datMo] = useState(null);
  useEffect(() => {
    const f = (e) => datMo(e.detail?.vung || []);
    window.addEventListener("so-sanh-vung:mo", f);
    return () => window.removeEventListener("so-sanh-vung:mo", f);
  }, []);
  return mo ? <SoSanhVung ch={ch} vung_dau={mo} onDong={() => datMo(null)} onDen={onDen} /> : null;
}
