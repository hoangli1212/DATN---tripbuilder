// PHIEU KHAO SAT cuoi buoi thu nghiem (giong app_vn.py): 10 cau SUS + 4 cau ve goi y + cau mong muon + gop y.
// -> /api/khao_sat (chi luu khi da dong y, 1 lan / phien).
import { useEffect, useState } from "react";
import { api } from "./api.js";
import { BT } from "./bieu_tuong.jsx";

const PHAN_2 = [
  ["hai_long", "Mức hài lòng chung với các lịch trình"],
  ["hop_so_thich", "Mức hợp sở thích của các điểm được gợi ý"],
  ["hop_ngan_sach", "Mức hợp ngân sách đã nhập"],
  ["se_dung", "Khả năng bạn dùng ứng dụng cho một chuyến đi thật"],
];

function Thang({ ten, gia_tri, onChon, trai, phai }) {
  return (
    <div className="ks-thang" role="radiogroup" aria-label={ten}>
      <span className="nho">{trai}</span>
      {[1, 2, 3, 4, 5].map((g) => (
        <button key={g} role="radio" aria-checked={gia_tri === g}
                className={`ks-o ${gia_tri === g ? "dang-chon" : ""}`} onClick={() => onChon(g)}>
          {g}
        </button>
      ))}
      <span className="nho">{phai}</span>
    </div>
  );
}

export default function KhaoSat({ bao, dong_y }) {
  const [cau, datCau] = useState(null);
  const [sus, datSus] = useState(Array(10).fill(null));
  const [p2, datP2] = useState({});
  const [mong_muon, datMongMuon] = useState("");
  const [gop_y, datGopY] = useState("");
  const [dang, datDang] = useState(false);
  const [xong, datXong] = useState(null);

  useEffect(() => {
    api.khaoSatCau().then((x) => datCau(x.sus)).catch((e) => bao(e.message, "loi"));
  }, [bao]);

  const du = sus.every((x) => x) && PHAN_2.every(([k]) => p2[k]);

  async function gui() {
    datDang(true);
    try {
      datXong(await api.khaoSat({ sus, ...p2, cau_mong_muon: mong_muon, gop_y }));
    } catch (e) {
      bao(e.message, "loi");
    } finally {
      datDang(false);
    }
  }

  if (xong) {
    return (
      <div className="hop-tt">
        <BT e="📝" /> Cảm ơn bạn đã hoàn thành phiếu khảo sát!{" "}
        {xong.da_ghi ? "Đã lưu." : "Chưa lưu vì bạn chưa đồng ý ghi ẩn danh."}
      </div>
    );
  }
  if (!cau) return null;
  return (
    <section className="the ks">
      <div className="the-than">
        <h2>Phiếu khảo sát (khoảng 3 phút)</h2>
        {!dong_y && <div className="hop-tt canh">Phiếu chỉ được lưu khi bạn tick “Cho phép ghi ẩn danh” ở đầu trang.</div>}
        <h3>Phần 1 – Mức độ đồng ý với từng câu</h3>
        <ol className="ks-ds">
          {cau.map((c, i) => (
            <li key={i}>
              <p>{c}</p>
              <Thang ten={c} gia_tri={sus[i]} trai="Rất không đồng ý" phai="Rất đồng ý"
                     onChon={(g) => datSus(sus.map((x, j) => (j === i ? g : x)))} />
            </li>
          ))}
        </ol>
        <h3>Phần 2 – Đánh giá gợi ý</h3>
        <ol className="ks-ds">
          {PHAN_2.map(([k, c]) => (
            <li key={k}>
              <p>{c}</p>
              <Thang ten={c} gia_tri={p2[k]} trai="Rất kém" phai="Rất tốt" onChon={(g) => datP2({ ...p2, [k]: g })} />
            </li>
          ))}
        </ol>
        <h3>Phần 3</h3>
        <label className="ss-ly-do">
          Viết 2–3 câu mô tả chuyến đi bạn mong muốn (mỗi câu một dòng), như khi nói với một người bạn
          <textarea rows={3} maxLength={2000} value={mong_muon} onChange={(e) => datMongMuon(e.target.value)}
                    placeholder="vd: Hai vợ chồng đi Huế 3 ngày, khoảng 6 triệu, thích chùa cổ và ăn đặc sản" />
        </label>
        <label className="ss-ly-do">
          Góp ý thêm (không bắt buộc)
          <textarea rows={2} maxLength={2000} value={gop_y} onChange={(e) => datGopY(e.target.value)} />
        </label>
        <button className="nut nut-chinh" onClick={gui} disabled={!du || dang}>
          {du ? "Gửi phiếu khảo sát" : "Hãy trả lời đủ các câu ở phần 1 và 2"}
        </button>
      </div>
    </section>
  );
}
