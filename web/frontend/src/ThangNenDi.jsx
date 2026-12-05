// 🗓️ THANG NAO NEN DI (23/11/2026; Google Travel "best time to visit"): 12 cot = luong mua trung binh thang (ERA5
// 2015-2024), MAU + BIEU TUONG + CHU = danh gia trang thai (hop / luu y / khong hop - bang mau trang thai co dinh, khong
// dung mau rieng), hang duoi: trua ~°C va ngay le dong khach. Bam / Tab vao cot -> chi tiet thang; co dang bang.
import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { api } from "./api.js";
import { tt as _t, tenThang } from "./giao_dien.jsx";
import { BT } from "./bieu_tuong.jsx";

const MUC = {
  hop: { bt: "✅", chu: "Hợp" },
  luu_y: { bt: "⚠️", chu: "Lưu ý" },
  khong_hop: { bt: "⛔", chu: "Không hợp" },
  chua_ro: { bt: "❔", chu: "Chưa rõ" },
};
const LY_DO = {
  bao: "mùa mưa bão", mua_lon: "nhiều ngày mưa to", mua_rao: "mùa mưa, chủ yếu mưa rào", bien_dong: "biển động",
  bien_lanh: "nước biển lạnh", bien_tot: "hợp tắm biển", nang_nong: "hay nắng nóng", lanh: "trời lạnh",
};

export const nhanLyDo = (x) => (x.ma_ly_do?.length ? x.ma_ly_do.map((m) => _t(LY_DO[m] || m)).join(", ") : _t("khô ráo, dễ chịu"));

function moTaThang(x) {
  const p = [`${tenThang(x.thang)}: ${_t(MUC[x.muc].chu)} – ${nhanLyDo(x)}`];
  if (x.mua_mm != null) p.push(`${_t("mưa TB")} ${x.mua_mm} mm`);
  if (x.tmax != null) p.push(`${_t("trưa")} ~${Math.round(x.tmax)}°C`);
  if (x.le?.length) p.push(`${_t("lễ")}: ${x.le.map((t) => _t(t)).join(", ")}`);
  return p.join(" · ");
}

export default function ThangNenDi({ vung, thang_chon = null, mo = false }) {
  const [chon, datChon] = useState(thang_chon);
  const { data, isLoading, isError } = useQuery({
    queryKey: ["thang_nen_di", vung],
    queryFn: () => api.thangNenDi(vung),
    enabled: !!vung,
    staleTime: 6 * 60 * 60 * 1000,
  });
  return (
    <details className="thang-nen-di" open={mo || undefined}>
      <summary><BT e="🗓" /> {_t("Tháng nào hợp đi")} {data?.ten_vung || ""}?
        {data?.thang_hop?.length > 0 && <span className="nho tom-chon">{_t("hợp nhất")}: {data.thang_hop.map((m) => `T${m}`).join(", ")}</span>}
      </summary>
      {isLoading && <div className="khung-cho" style={{ height: 150 }} />}
      {isError && <p className="nho">{_t("Chưa tải được dữ liệu khí hậu.")}</p>}
      {data && (() => {
        const max_mm = Math.max(1, ...data.thang.map((x) => x.mua_mm || 0));
        const x_chon = data.thang.find((x) => x.thang === chon);
        return (
          <>
            <div className="tnd-bieu-do" role="group" aria-label={_t("Lượng mưa và đánh giá từng tháng")}>
              {data.thang.map((x) => (
                <button key={x.thang} type="button" className={`tnd-cot tnd-${x.muc} ${chon === x.thang ? "dang-chon" : ""}`}
                        onClick={() => datChon(chon === x.thang ? null : x.thang)} aria-pressed={chon === x.thang}
                        title={moTaThang(x)} aria-label={moTaThang(x)}>
                  <span className="tnd-vung-cot" aria-hidden="true">
                    <span className="tnd-thanh" style={{ height: `${Math.max(4, ((x.mua_mm || 0) / max_mm) * 100)}%` }} />
                  </span>
                  <span className="tnd-bt" aria-hidden="true"><BT e={MUC[x.muc].bt} /></span>
                  <b className="tnd-thang">T{x.thang}</b>
                  <span className="nho tnd-do">{x.tmax != null ? `${Math.round(x.tmax)}°` : "–"}</span>
                  <span className="tnd-le" aria-hidden="true">{x.le?.some((t) => /Tết Nguyên Đán|Chiến thắng|Lao động|Quốc khánh/.test(t)) ? <BT e="🎉" /> : ""}</span>
                </button>
              ))}
            </div>
            <p className="nho tnd-chu-giai">
              {Object.entries(MUC).filter(([k]) => k !== "chua_ro" || data.thang.some((x) => x.muc === k)).map(([k, v]) => (
                <span key={k} className="tnd-chu-giai-o"><span className={`tnd-cham tnd-${k}`} aria-hidden="true" /> {v.bt} {_t(v.chu)}</span>
              ))}
              <span> · {_t("Cột cao = mưa nhiều (mm trung bình tháng)")} · °C = {_t("trưa trung bình")} · <BT e="🎉" /> = {_t("lễ dài, đông khách")}</span>
            </p>
            {x_chon && (
              <div className={`hop-tt tnd-chi-tiet ${x_chon.muc === "khong_hop" ? "canh" : ""}`} role="status">
                <b>{MUC[x_chon.muc].bt} {tenThang(x_chon.thang)}: {_t(MUC[x_chon.muc].chu)}</b> – {nhanLyDo(x_chon)}
                {x_chon.mua_mm != null && <> · {_t("mưa TB")} {x_chon.mua_mm} mm, {Math.round((x_chon.p_mua || 0) * 100)}% {_t("số ngày mưa to")}</>}
                {x_chon.tmax != null && <> · {_t("trưa")} ~{Math.round(x_chon.tmax)}°C</>}
                {x_chon.le?.length > 0 && <div className="nho"><BT e="🎉" /> {x_chon.le.map((t) => _t(t)).join(", ")} ({x_chon.nam_le}) – {_t("thường đông khách, giá phòng / vé xe cao hơn; dịp Tết nhiều quán nghỉ.")}</div>}
                {!x_chon.le?.length && x_chon.dong_khach && <div className="nho"><BT e="🏖" /> {_t("Nghỉ hè – thường đông khách gia đình.")}</div>}
              </div>
            )}
            <details className="nho">
              <summary>{_t("Xem dạng bảng")}</summary>
              <table className="bang">
                <thead><tr><th>{_t("Tháng")}</th><th>{_t("Đánh giá")}</th><th className="phai">{_t("Mưa TB (mm)")}</th>
                  <th className="phai">{_t("Trưa (°C)")}</th><th>{_t("Lễ")}</th></tr></thead>
                <tbody>
                  {data.thang.map((x) => (
                    <tr key={x.thang}>
                      <td>{x.thang}</td><td>{MUC[x.muc].bt} {_t(MUC[x.muc].chu)} – {nhanLyDo(x)}</td>
                      <td className="phai">{x.mua_mm ?? "–"}</td><td className="phai">{x.tmax != null ? Math.round(x.tmax) : "–"}</td>
                      <td>{x.le.map((t) => _t(t)).join(", ")}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </details>
            <p className="nho">{_t(data.nguon)}</p>
          </>
        );
      })()}
    </details>
  );
}
