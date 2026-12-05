// THU NGHIEM SO SANH MU: may chu lap 2 lich cho cung yeu cau bang 2 cach khac nhau (thu tu ngau nhien, khong cho biet
// cach nao). Nguoi dung cham sao tung lich va chon lich muon di hon -> /api/so_sanh/chon (chi luu khi da dong y).
import { useState } from "react";
import { api } from "./api.js";
import { tien, trieu } from "./dinh_dang.js";
import KhaoSat from "./KhaoSat.jsx";
import { Anh, Sao } from "./thanh_phan.jsx";
import { BT, bt } from "./bieu_tuong.jsx";

const ngauNhien = (ds) => ds[Math.floor(Math.random() * ds.length)];
const TOI_THIEU_CHAM = 3;
const KIEU = [
  ["mo_hinh", "🧭 Hai cách lập lịch", "cùng yêu cầu, hai cách chọn điểm khác nhau"],
  ["ca_nhan", "✨ Theo gu của bạn", "bạn cho biết thích / không thích vài nơi trước"],
];

function TheCham({ d, gia_tri, onCham }) {
  return (
    <div className={`the ss-the-cham ${gia_tri === 1 ? "ss-cham-thich" : gia_tri === -1 ? "ss-cham-che" : ""}`}>
      <Anh anh={d.anh} bieu_tuong={d.bieu_tuong} ten={d.ten} cao={96} />
      <div className="the-than">
        <h4>{d.ten}
        </h4>
        <p className="nho">{d.nhom}</p>
        <div className="ss-cham-nut" role="radiogroup" aria-label={`Bạn thấy ${d.ten} thế nào`}>
          <button role="radio" aria-checked={gia_tri === 1} className={`nut nut-nho ${gia_tri === 1 ? "nut-chinh" : "nut-mem"}`}
                  onClick={() => onCham(gia_tri === 1 ? 0 : 1)}>
            <BT e="👍" /> Thích
          </button>
          <button role="radio" aria-checked={gia_tri === -1}
                  className={`nut nut-nho ${gia_tri === -1 ? "nut-chinh" : "nut-mem"}`}
                  onClick={() => onCham(gia_tri === -1 ? 0 : -1)}>
            <BT e="👎" /> Không
          </button>
        </div>
      </div>
    </div>
  );
}

function LichGon({ l, i, sao, onSao, dang_chon }) {
  const so_diem = l.loi ? 0 : l.ngay.reduce((s, n) => s + n.muc.length, 0);
  return (
    <section className={`the ss-cot ${dang_chon ? "ss-dang-chon" : ""}`} aria-label={`Lịch ${i + 1}`}>
      <div className="ss-dau">
        <h3>Lịch {i + 1}</h3>
        {!l.loi && (
          <span className="nho">
            {so_diem} điểm · tổng {tien(l.tong)}
          </span>
        )}
      </div>
      {l.loi ? (
        <div className="hop-tt canh">{l.loi}</div>
      ) : (
        l.ngay.map((n) => (
          <div key={n.so} className="ss-ngay">
            <div className="ss-ngay-dau">
              <b>
                Ngày {n.so} · {n.thu}
              </b>
              <span className="nho">
                {n.muc.length} điểm · ~{n.km} km di chuyển
              </span>
            </div>
            {n.loi && <p className="nho">{n.loi}</p>}
            <ol className="ss-ds">
              {n.muc.map((x, j) => (
                <li key={j}>
                  <span className="gio">{x.gio}</span>
                  <span>
                    <BT e={x.bieu_tuong} /> <b>{x.ten}</b>
                    <span className="nho">
                      {" "}
                      · {x.nhom}
                      {x.tham_quan ? ` · ~${Math.round(x.tham_quan)} phút` : ""}
                      {x.gia_ve ? ` · vé ${tien(x.gia_ve)}` : ""}
                    </span>
                  </span>
                </li>
              ))}
              {n.muc.length === 0 && <li className="nho">Ngày tự do / di chuyển</li>}
            </ol>
          </div>
        ))
      )}
      <div className="ss-cham">
        <span>Bạn chấm lịch {i + 1}:</span>
        <Sao gia_tri={sao} onChon={onSao} />
      </div>
    </section>
  );
}

export default function SoSanh({ ch, bao, dong_y }) {
  const [tt, datTt] = useState(() => ({
    vung: ch.vung.find((v) => v.ma === "da_nang_hoi_an")?.ma || ch.vung[0].ma,
    so_ngay: 2, so_nguoi: 2, ngan_sach: 10, ngay_bd: ch.ngay_mac_dinh, thich: [],
  }));
  const [ket, datKet] = useState(null);
  const [sao, datSao] = useState([null, null]);
  const [chon, datChon] = useState(null);
  const [ly_do, datLyDo] = useState("");
  const [dang, datDang] = useState(false);
  const [xong, datXong] = useState(null);
  const [kieu, datKieu] = useState("mo_hinh");
  const [mo_ks, setMoKs] = useState(false);       // phieu khao sat cuoi buoi (mo sau it nhat 1 luot)
  const [the, datThe] = useState(null);            // the dia diem de danh dau (thu nghiem ca nhan hoa)
  const [cham, datCham] = useState({});            // ma -> 1 (thich) | -1 (khong thich)

  const so_cham = Object.values(cham).filter((x) => x !== 0).length;
  const boThe = () => (datThe(null), datCham({}));
  const doi = (k) => (e) => {
    if (k === "vung") boThe();
    datTt({ ...tt, [k]: e.target.value });
  };

  async function taiThe() {
    datDang(true);
    try {
      datThe(await api.soSanhTheCham(tt.vung));
      datCham({});
    } catch (e) {
      bao(e.message, "loi");
    } finally {
      datDang(false);
    }
  }
  const batThich = (t) =>
    datTt({ ...tt, thich: tt.thich.includes(t) ? tt.thich.filter((x) => x !== t) : [...tt.thich, t] });

  function kichBanNgauNhien() {
    const so_ngay = ngauNhien([2, 2, 3]);
    const so_nguoi = ngauNhien([1, 2, 2, 3, 4]);
    const chu_de = ch.chu_de.map((c) => c.ten).sort(() => Math.random() - 0.5);
    boThe();
    datTt({
      ...tt, vung: ngauNhien(ch.vung).ma, so_ngay, so_nguoi,
      ngan_sach: Math.round(so_ngay * so_nguoi * (1.5 + Math.random() * 1.5) * 2) / 2,
      thich: chu_de.slice(0, ngauNhien([0, 1, 2])),
    });
  }

  async function lap() {
    datDang(true);
    datXong(null);
    try {
      const r = await api.soSanhTao({
        vung: tt.vung, so_ngay: Number(tt.so_ngay), so_nguoi: Number(tt.so_nguoi),
        ngan_sach: Number(tt.ngan_sach) * 1e6, ngay_bd: tt.ngay_bd, so_thich: tt.thich, kieu,
        thich_ma: kieu === "ca_nhan" ? Object.keys(cham).filter((k) => cham[k] === 1).map(Number) : [],
        che_ma: kieu === "ca_nhan" ? Object.keys(cham).filter((k) => cham[k] === -1).map(Number) : [],
      });
      datKet(r);
      datSao([null, null]);
      datChon(null);
      datLyDo("");
    } catch (e) {
      bao(e.message, "loi");
    } finally {
      datDang(false);
    }
  }

  async function gui() {
    datDang(true);
    try {
      const r = await api.soSanhChon({ ma: ket.ma, chon, diem_1: sao[0], diem_2: sao[1], ly_do });
      datXong(r);
      datKet(null);
      window.scrollTo({ top: 0, behavior: "smooth" });
    } catch (e) {
      bao(e.message, "loi");
    } finally {
      datDang(false);
    }
  }

  const du = ket && sao[0] && sao[1] && chon !== null;
  return (
    <div className="buoc-hep ss">
      <section className="hero hero-nho">
        <h1>So sánh hai lịch trình</h1>
        <p>
          Với cùng một yêu cầu, hệ thống lập <b>hai lịch bằng hai cách khác nhau</b> và hiển thị theo thứ tự ngẫu nhiên.
          Hãy xem cả hai, chấm điểm từng lịch và chọn lịch bạn <b>muốn đi hơn</b>. Mỗi lượt khoảng 2 phút; bạn có thể làm
          nhiều lượt với các yêu cầu khác nhau.
        </p>
        {!dong_y && (
          <div className="hop-tt canh">
            Kết quả chỉ được lưu khi bạn tick <b>“Cho phép ghi ẩn danh”</b> ở đầu trang. Chỉ lưu mã phiên ngẫu nhiên, yêu
            cầu và lựa chọn – không thu tên, email hay vị trí.
          </div>
        )}
      </section>

      {xong && (
        <div className="hop-tt">
          <BT e="✅" /> Cảm ơn bạn! {xong.da_ghi ? "Đã lưu đánh giá" : "Chưa lưu (bạn chưa đồng ý ghi ẩn danh)"} · bạn đã so sánh{" "}
          <b>{xong.so_da_lam}</b> lượt. Để thử nghiệm khách quan, hệ thống không cho biết lịch nào được lập theo cách nào.
          {!mo_ks && (
            <div>
              <button className="nut nut-nho nut-vien ks-mo" onClick={() => setMoKs(true)}>
                <BT e="📝" /> Đã xong các lượt? Làm phiếu khảo sát cuối buổi
              </button>
            </div>
          )}
        </div>
      )}
      {mo_ks && <KhaoSat bao={bao} dong_y={dong_y} />}

      {!ket && (
        <section className="the ss-yeu-cau">
          <div className="the-than">
            <div className="hang-nut dau-lich">
              <h2>Yêu cầu chuyến đi</h2>
              <button className="nut nut-nho nut-vien" onClick={kichBanNgauNhien} disabled={dang}>
                <BT e="🎲" /> Kịch bản ngẫu nhiên
              </button>
            </div>
            <div className="ss-kieu" role="radiogroup" aria-label="Loại so sánh">
              {KIEU.map(([ma, ten, mo_ta]) => (
                <button key={ma} role="radio" aria-checked={kieu === ma}
                        className={`ss-kieu-nut ${kieu === ma ? "dang-chon" : ""}`} onClick={() => datKieu(ma)}>
                  <b>{bt(ten)}</b>
                  <span className="nho">{mo_ta}</span>
                </button>
              ))}
            </div>
            <div className="bieu-mau">
              <label>
                <BT e="📍" /> Đi đâu
                <select value={tt.vung} onChange={doi("vung")}>
                  {ch.vung.map((v) => (
                    <option key={v.ma} value={v.ma}>{v.ten}</option>
                  ))}
                </select>
              </label>
              <label>
                <BT e="📅" /> Ngày bắt đầu
                <input type="date" value={tt.ngay_bd} onChange={doi("ngay_bd")} />
              </label>
              <label>
                Số ngày
                <input type="number" min={1} max={7} value={tt.so_ngay} onChange={doi("so_ngay")} />
              </label>
              <label>
                Số người
                <input type="number" min={1} max={10} value={tt.so_nguoi} onChange={doi("so_nguoi")} />
              </label>
              <label>
                Ngân sách cả nhóm (triệu đ)
                <input type="number" min={0.5} max={500} step={0.5} value={tt.ngan_sach} onChange={doi("ngan_sach")} />
              </label>
            </div>
            <div className="bo-loc-chu-de ss-thich">
              <span className="nhan">⭐ Bạn thích gì?</span>
              {ch.chu_de.map((c) => (
                <button key={c.ten} className={`vien-tron ${tt.thich.includes(c.ten) ? "dang-chon" : ""}`}
                        aria-pressed={tt.thich.includes(c.ten)} onClick={() => batThich(c.ten)}>
                  <BT e={c.bieu_tuong} /> {c.ten}
                </button>
              ))}
            </div>
            <p className="nho">
              {tt.so_ngay} ngày, {tt.so_nguoi} người, {trieu(Number(tt.ngan_sach) * 1e6)}
              {tt.thich.length ? ` · thích ${tt.thich.join(", ").toLowerCase()}` : ""}
            </p>
            {kieu === "ca_nhan" && !the && (
              <button className="nut nut-chinh nut-lon" onClick={taiThe} disabled={dang}>
                {dang ? "Đang tải…" : "Tiếp: cho biết bạn thích nơi nào →"}
              </button>
            )}
            {kieu === "ca_nhan" && the && (
              <div className="ss-buoc-cham">
                <h3>Bạn thấy những nơi này thế nào?</h3>
                <p className="nho">
                  Đánh dấu ít nhất {TOI_THIEU_CHAM} nơi (không cần đánh hết). Hệ thống dùng lựa chọn này để hiểu gu của
                  bạn; một trong hai lịch sẽ dùng nó, lịch còn lại thì không.
                </p>
                <div className="luoi luoi-4">
                  {the.map((d) => (
                    <TheCham key={d.ma} d={d} gia_tri={cham[d.ma] || 0}
                             onCham={(g) => datCham({ ...cham, [d.ma]: g })} />
                  ))}
                </div>
              </div>
            )}
            {(kieu === "mo_hinh" || the) && (
              <button className="nut nut-chinh nut-lon" onClick={lap}
                      disabled={dang || (kieu === "ca_nhan" && so_cham < TOI_THIEU_CHAM)}>
                {dang
                  ? "Đang lập hai lịch… (khoảng 5–10 giây)"
                  : kieu === "ca_nhan" && so_cham < TOI_THIEU_CHAM
                    ? `Đánh dấu thêm ${TOI_THIEU_CHAM - so_cham} nơi nữa`
                    : "Lập hai lịch để so sánh"}
              </button>
            )}
          </div>
        </section>
      )}

      {ket && (
        <>
          <div className="hang-nut dau-lich">
            <h2>
              {ket.ten_vung}, {tt.so_ngay} ngày, {tt.so_nguoi} người, {trieu(Number(tt.ngan_sach) * 1e6)}
            </h2>
            <button className="nut nut-nho nut-trong" onClick={() => datKet(null)} disabled={dang}>
              ← Đổi yêu cầu
            </button>
          </div>
          {ket.giong_het && (
            <div className="hop-tt">Lần này hai cách cho ra cùng một lịch – bạn vẫn có thể chấm điểm và chọn “Như nhau”.</div>
          )}
          <div className="ss-luoi">
            {ket.lich.map((l, i) => (
              <LichGon key={i} l={l} i={i} sao={sao[i]} dang_chon={chon === i + 1}
                       onSao={(s) => datSao(i === 0 ? [s, sao[1]] : [sao[0], s])} />
            ))}
          </div>
          <section className="the ss-chon">
            <div className="the-than">
              <h3>Nếu được chọn một lịch để đi, bạn chọn lịch nào?</h3>
              <div className="ss-nut-chon" role="radiogroup" aria-label="Chọn lịch">
                {[[1, "← Lịch 1"], [0, "🤝 Như nhau"], [2, "Lịch 2 →"]].map(([g, chu]) => (
                  <button key={g} role="radio" aria-checked={chon === g}
                          className={`nut ${chon === g ? "nut-chinh" : "nut-vien"}`} onClick={() => datChon(g)}>
                    {bt(chu)}
                  </button>
                ))}
              </div>
              <label className="ss-ly-do">
                Vì sao? (không bắt buộc)
                <textarea rows={2} maxLength={1000} value={ly_do} onChange={(e) => datLyDo(e.target.value)}
                          placeholder="vd: lịch 2 ít di chuyển hơn, có chợ đêm mình thích…" />
              </label>
              <button className="nut nut-chinh" onClick={gui} disabled={!du || dang}>
                {du ? "Gửi đánh giá" : "Hãy chấm sao cả hai lịch và chọn một lựa chọn"}
              </button>
            </div>
          </section>
        </>
      )}
    </div>
  );
}
