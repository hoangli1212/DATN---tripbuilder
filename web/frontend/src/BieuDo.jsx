// BIEU DO COT (Recharts – https://github.com/recharts/recharts, MIT; 22/11/2026): so sanh so tien theo ngay - MOT mau
// (mot chuoi -> khong can chu giai, tieu de goi ten), cot <= 24px bo 4px dau cot, luoi ngang mo, truc chu mo; di chuot /
// cham vao cot -> hop goi y (so tien truoc, nhan sau); co nut "Xem dạng bảng" (goi y khong bao gio la cach duy nhat de
// doc so). Nap rieng (React.lazy) -> Recharts chi tai khi mo muc co bieu do.
import { useState } from "react";
import { Bar, BarChart, CartesianGrid, ReferenceLine, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { tien } from "./dinh_dang.js";
import { tt as _t } from "./giao_dien.jsx";

const gon = (v) => (v >= 1e6 ? `${(v / 1e6).toLocaleString("vi-VN", { maximumFractionDigits: 1 })} tr`
  : v >= 1e3 ? `${Math.round(v / 1e3)}k` : String(Math.round(v)));

function HopGoiY({ active, payload, label, mau }) {
  if (!active || !payload?.length) return null;
  return (
    <div className="bd-goi-y">
      <b>{tien(payload[0].value)}</b>
      <span><i className="bd-khoa" style={{ background: mau }} />{label}</span>
    </div>
  );
}

// ds: [{nhan, gia_tri}]; tham_chieu: so (duong ngang net dut, vd du kien trung binh / ngay)
export default function BieuDoCot({ ds, ten, mau = "var(--chinh)", tham_chieu = 0, nhan_tham_chieu = "", cao = 190 }) {
  const [bang, datBang] = useState(false);
  const giam = typeof window !== "undefined" && window.matchMedia?.("(prefers-reduced-motion: reduce)").matches;
  return (
    <figure className="bd-khung">
      <figcaption className="bd-dau">
        <b>{ten}</b>
        <button type="button" className="nut-chu nho" onClick={() => datBang(!bang)} aria-pressed={bang}>
          {bang ? _t("Xem biểu đồ") : _t("Xem dạng bảng")}
        </button>
      </figcaption>
      {bang ? (
        <table className="bang bang-gon">
          <tbody>
            {ds.map((x) => (
              <tr key={x.nhan}><td>{x.nhan}</td><td className="phai">{tien(x.gia_tri)}</td></tr>
            ))}
            {tham_chieu > 0 && <tr><td className="nho">{nhan_tham_chieu}</td><td className="phai nho">{tien(tham_chieu)}</td></tr>}
          </tbody>
        </table>
      ) : (
        <div className="bd-ve" style={{ height: cao }}>
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={ds} margin={{ top: 14, right: 8, bottom: 0, left: 0 }} accessibilityLayer>
              <CartesianGrid vertical={false} stroke="var(--bd-luoi)" />
              <XAxis dataKey="nhan" tickLine={false} axisLine={{ stroke: "var(--bd-truc)" }} interval="preserveStartEnd"
                     tick={{ fill: "var(--chu-phu)", fontSize: 12 }} />
              <YAxis tickFormatter={gon} width={46} tickLine={false} axisLine={false}
                     tick={{ fill: "var(--chu-phu)", fontSize: 12 }} />
              <Tooltip cursor={{ fill: "var(--bd-con-tro)" }} content={<HopGoiY mau={mau} />} />
              {tham_chieu > 0 && (
                <ReferenceLine y={tham_chieu} stroke="var(--chu-phu)" strokeDasharray="4 4" ifOverflow="extendDomain"
                               label={{ value: nhan_tham_chieu, position: "insideTopRight", fill: "var(--chu-phu)", fontSize: 12 }} />
              )}
              <Bar dataKey="gia_tri" name={ten} fill={mau} maxBarSize={24} radius={[4, 4, 0, 0]} isAnimationActive={!giam} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      )}
    </figure>
  );
}
