// TRANG "AI HOAT DONG THE NAO": moi thanh phan AI = bai toan, cach lam, ket qua tren TAP KIEM TRA so voi moc don gian
// (thanh ngang; dong cua AI to dam), han che, tep nguon + so lieu thu nghiem nguoi dung truc tiep (/api/ai_tong_quan).
import { useEffect, useState } from "react";
import { api } from "./api.js";
import { BT } from "./bieu_tuong.jsx";

const so = (v) => (v == null ? "—" : v.toFixed(3).replace(".", ","));

function TheAi({ t }) {
  const max = Math.max(...t.ket_qua.map((k) => k.gia_tri), 1e-9);
  return (
    <section className="the the-ai">
      <div className="the-than">
        <h3>{t.ten}
        </h3>
        <p className="nho"><b>Bài toán:</b> {t.bai_toan}</p>
        <p className="nho"><b>Cách làm:</b> {t.cach}</p>
        <p className="nho"><b>{t.chi_so}</b></p>
        <div className="ai-thanh" role="table" aria-label={t.chi_so}>
          {t.ket_qua.map((k) => (
            <div key={k.ten} className={`ai-dong ${k.ai ? "la-ai" : ""}`} role="row">
              <span role="cell">{k.ai ? <><BT e="🤖" /><span className="sr">AI: </span> </> : ""}{k.ten}</span>
              <span className="ai-cot" role="cell">
                <span className="ai-cot-day" style={{ width: `${(100 * k.gia_tri) / max}%` }} />
              </span>
              <span role="cell" className="ai-so">{so(k.gia_tri)}</span>
            </div>
          ))}
        </div>
        {t.phu?.length > 0 && <ul className="nho">{t.phu.map((p) => <li key={p}>{p}</li>)}</ul>}
        <p className="nho canh-chu"><BT e="⚠" /> {t.han_che}</p>
        <p className="nho">Nguồn số liệu: <code>{t.nguon}</code></p>
      </div>
    </section>
  );
}

function ThuNghiem({ tn }) {
  const dong = (ten, x, a, b) => (
    <li key={ten}>
      <b>{ten}:</b>{" "}
      {!x || !x.so_lan ? "chưa có lượt nào" : (
        <>
          {x.so_lan} lượt / {x.so_phien} người – chọn {a}: <b>{x.thang}</b>, chọn {b}: <b>{x.thua}</b>, như nhau: {x.hoa}
          {" "}(kiểm định dấu p = {String(x.p_kiem_dinh_dau).replace(".", ",")})
        </>
      )}
    </li>
  );
  return (
    <section className="the the-ai">
      <div className="the-than">
        <h3>Thử nghiệm với người dùng (so sánh mù, cập nhật trực tiếp)</h3>
        <ul className="nho">
          {dong("Mô hình hành vi trong lập lịch", tn?.mo_hinh, "lịch có AI", "lịch chỉ theo độ nổi tiếng")}
          {dong("Cá nhân hóa", tn?.ca_nhan, "lịch có hồ sơ", "lịch không hồ sơ")}
        </ul>
        <p className="nho">Người dùng không biết lịch nào có AI; chỉ tính phiên đã đồng ý ghi ẩn danh.</p>
      </div>
    </section>
  );
}

export default function AiTongQuan({ bao }) {
  const [d, datD] = useState(null);
  useEffect(() => {
    api.aiTongQuan().then(datD).catch((e) => bao(e.message, "loi"));
  }, [bao]);
  return (
    <div className="ai-trang">
      <section className="hero hero-nho">
        <h1>AI trong ứng dụng hoạt động thế nào</h1>
        <p>
          Mỗi thẻ là một thành phần AI: nó giải bài toán gì, làm thế nào, và <b>đúng đến đâu trên dữ liệu chưa từng thấy khi
          học</b> – so với các cách đơn giản không dùng AI. Dòng có <BT e="🤖" /> là của AI.
        </p>
        {d?.ghi_chu && <p className="nho">{d.ghi_chu}</p>}
      </section>
      {!d ? <p className="nho">Đang tải…</p> : (
        <div className="luoi luoi-ai">
          {d.the.map((t) => <TheAi key={t.ma} t={t} />)}
          <ThuNghiem tn={d.thu_nghiem} />
        </div>
      )}
      {d?.luat?.length > 0 && (
        <section className="the the-ai" style={{ marginTop: 16 }}>
          <div className="the-than">
            <h3>Chức năng dùng luật – không phải học máy</h3>
            <p className="nho">Để rõ ranh giới: những phần dưới đây là quy tắc viết tay, minh bạch, không học từ dữ liệu.</p>
            <ul className="nho">
              {d.luat.map((x) => <li key={x.ten}><b>{x.ten}:</b> {x.mo_ta} <code>{x.nguon}</code></li>)}
            </ul>
          </div>
        </section>
      )}
    </div>
  );
}
