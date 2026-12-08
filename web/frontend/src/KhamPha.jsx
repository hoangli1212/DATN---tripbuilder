import { useEffect, useMemo, useRef, useState } from "react";
import LichTrinh from "./LichTrinh.jsx";
import { api } from "./api.js";
import { thangCuaNgay, tien, trieu } from "./dinh_dang.js";
import { BiaVung, Chips, Ke, KhungCho, TheDiaDiem, TheVung } from "./thanh_phan.jsx";
import { tt as _t } from "./giao_dien.jsx";
import { khoiPhucLich, lichChu, phat } from "./su_kien.js";
import { useChiTiet } from "./ChiTietDiaDiem.jsx";
import ThangNenDi from "./ThangNenDi.jsx";
import { docGanDay, themGanDay, xoaGanDay } from "./gan_day.js";
import { moSoSanhVung } from "./SoSanhVung.jsx";
import { BT, bt } from "./bieu_tuong.jsx";

const BUOC = ["Nơi đi", "Điểm muốn ghé", "Thông tin chuyến đi", "Lịch trình"];

function ThanhBuoc({ buoc, duoc, onDen }) {
  return (
    <ol className="thanh-buoc">
      {BUOC.map((ten, i) => {
        const so = i + 1;
        return (
          <li key={ten} className={so === buoc ? "hien-tai" : so < buoc ? "xong" : ""}>
            <button disabled={!duoc[so]} onClick={() => onDen(so)}>
              <span className="so">{so < buoc ? "✓" : so}</span>
              <span className="ten">{ten}</span>
            </button>
          </li>
        );
      })}
    </ol>
  );
}

// TIM VA THEM NOI BAT KY (A3): tim theo ten trong moi dia diem cua vung, ke ca noi chua co trong goi y (danh muc mo rong
// tu Overture / Wikidata) -> chon = diem bat buoc trong lich
function TimDiem({ vung, ten_vung, da_chon, onChon, bao }) {
  const [q, datQ] = useState("");
  const [kq, datKq] = useState(null);
  async function tim(e) {
    e.preventDefault();
    if (q.trim().length < 2) return;
    try {
      datKq(await api.timDiem(vung, q.trim()));
    } catch (er) {
      bao(er.message, "loi");
    }
  }
  return (
    <section className="ke tim-diem">
      <form className="o-tim" onSubmit={tim}>
        <input value={q} onChange={(e) => datQ(e.target.value)} aria-label={`Tìm nơi ở ${ten_vung}`}
               placeholder={`Biết tên nơi muốn đến ở ${ten_vung}? Gõ để tìm, kể cả nơi chưa có trong gợi ý…`} />
        <button className="nut nut-chinh" type="submit">{bt(_t("🔎 Tìm"))}</button>
      </form>
      {kq && kq.length === 0 && <p className="nho">Không tìm thấy “{q}” ở {ten_vung}. Thử tên ngắn hơn hoặc không dấu.</p>}
      {kq && kq.filter((d) => d.khong_xep).map((d) => (
        <p key={d.ma} className="hop-tt nho"><BT e="⛔" /> <b>{d.ten}</b> – không xếp vào lịch: {d.khong_xep}</p>
      ))}
      {kq && kq.some((d) => !d.khong_xep) && (
        <div className="luoi luoi-4">
          {kq.filter((d) => !d.khong_xep).map((d) => (
            <TheDiaDiem key={d.ma} d={d} da_chon={da_chon.some((x) => x.ma === d.ma)} onChon={onChon} />
          ))}
        </div>
      )}
    </section>
  );
}

export default function KhamPha({ ch, bao }) {
  const ct = useChiTiet();
  const [buoc, datBuoc] = useState(1);
  const [cau, datCau] = useState("");
  const [kq_tim, datKqTim] = useState(null);
  const [dang_tim, datDangTim] = useState(false);
  const [so_thich, datSoThich] = useState([]);
  const [thang, datThang] = useState(ch.thang_nay);
  const [kieu, datKieu] = useState("");
  const [ke_vung, datKeVung] = useState(null);
  const [vung, datVung] = useState(null);
  const [da_xem, datDaXem] = useState([]);
  const [da_chon, datDaChon] = useState([]);             // [{ma, ten, ...}]
  const [them_vung, datThemVung] = useState([]);
  const [ke_diem, datKeDiem] = useState(null);
  const [tt, datTt] = useState({ ngay_bd: ch.ngay_mac_dinh, so_ngay: 3, so_nguoi: 2, ngan_sach: 8, hang: "3sao",
                                  an: "trung_binh", phuong_tien: "taxi", it_di_chuyen: false, noi_di: "", muc: "" });
  const [nang_cao, datNangCao] = useState(false);
  const [tim_gan_day, datTimGanDay] = useState(() => docGanDay("tim"));     // chi luu tren may nay
  const [uoc, datUoc] = useState(null);
  const [lich, datLich] = useState(null);
  const [ban, datBan] = useState(false);
  const dau = useRef(null);

  const ten_vung = useMemo(() => Object.fromEntries(ch.vung.map((v) => [v.ma, v.ten])), [ch.vung]);
  const tuyen = useMemo(() => {
    const t = [vung, ...them_vung, ...da_chon.map((d) => d.vung)].filter(Boolean);
    return [...new Set(t)];
  }, [vung, them_vung, da_chon]);

  const den = (n) => {
    datBuoc(n);
    dau.current?.scrollIntoView({ behavior: "smooth", block: "start" });
  };

  // ---------- buoc 1: ke goi y vung (thang, di cung ai, so thich, noi da xem)
  useEffect(() => {
    let huy = false;
    datKeVung(null);
    api.goiYVung({ thang, kieu: kieu || null, so_thich, da_xem })
      .then((r) => !huy && datKeVung(r))
      .catch((e) => !huy && (datKeVung([]), bao(e.message, "loi")));
    return () => {
      huy = true;
    };
  }, [thang, kieu, so_thich, da_xem, bao]);

  // ---------- buoc 2: ke goi y dia diem (doi khi chon them diem)
  useEffect(() => {
    if (!vung || buoc !== 2) return undefined;
    let huy = false;
    api.diaDiemVung({ vung, so_thich, da_chon: da_chon.map((d) => d.ma), them_vung, thang, kieu: kieu || null })
      .then((r) => !huy && datKeDiem(r))
      .catch((e) => bao(e.message, "loi"));
    return () => {
      huy = true;
    };
  }, [vung, buoc, so_thich, da_chon, them_vung, thang, kieu, bao]);

  // ---------- buoc 3: uoc tinh chi phi o + an
  useEffect(() => {
    if (buoc !== 3 || !tuyen.length) return undefined;
    const t = setTimeout(() => {
      api.uocTinh({ tuyen, so_ngay: tt.so_ngay, so_nguoi: tt.so_nguoi, ngan_sach: tt.ngan_sach * 1e6, hang: tt.hang,
                    an: tt.an, noi_di: tt.noi_di || "" }).then(datUoc).catch(() => datUoc(null));
    }, 300);
    return () => clearTimeout(t);
  }, [buoc, tuyen, tt]);

  async function tim(c) {
    const q = (c ?? cau).trim();
    if (!q) return;
    datCau(q);
    datDangTim(true);
    datTimGanDay(themGanDay("tim", q));
    try {
      datKqTim(await api.tim(q, thang));
    } catch (e) {
      bao(e.message, "loi");
    } finally {
      datDangTim(false);
    }
  }

  function chonVung(v) {
    datVung(v.ma);
    datDaXem((x) => [...x.filter((y) => y !== v.ma), v.ma].slice(-5));
    datThemVung((x) => x.filter((y) => y !== v.ma));
    datKeDiem(null);
    den(2);
  }

  // GIU LICH KHI TAI LAI TRANG (22/11/2026): lich dang xem cua phien lap o Kham pha -> hien lai buoc 4 (ca chinh sua)
  const lich_ref = useRef(null);
  lich_ref.current = lich;
  useEffect(() => {
    let huy = false;
    khoiPhucLich().then((r) => {
      if (huy || lich_ref.current || !r?.co || r.nguon !== "kham_pha" || !r.lich || r.lich.loi) return;
      const l = r.lich;
      lichChu.ten = "kham_pha";
      datLich(l);
      if (l.tuyen?.length) {
        datVung(l.tuyen[0].ma);
        datThemVung(l.tuyen.slice(1).map((t) => t.ma));
      }
      datTt((x) => ({ ...x, so_ngay: l.so_ngay || x.so_ngay, so_nguoi: l.so_nguoi || x.so_nguoi,
                      ngan_sach: l.ngan_sach ? l.ngan_sach / 1e6 : x.ngan_sach, ngay_bd: l.ngay_bat_dau || x.ngay_bd }));
      datBuoc(4);
    });
    // tro ly AI vua sua / hoan tac lich dang hien o day
    const cap_nhat = (e) => {
      if (lichChu.ten !== "kham_pha" || !e.detail?.lich) return;
      datLich(e.detail.lich);
      datBuoc(4);
    };
    window.addEventListener("tro-ly:lich-cap-nhat", cap_nhat);
    return () => {
      huy = true;
      window.removeEventListener("tro-ly:lich-cap-nhat", cap_nhat);
    };
  }, []);

  // the vung trong TRO LY AI ("Xem goi y o day") -> mo buoc 2 cua vung do
  const chon_ref = useRef(chonVung);
  chon_ref.current = chonVung;
  useEffect(() => {
    const f = (e) => e.detail?.ma && chon_ref.current({ ma: e.detail.ma });
    window.addEventListener("tro-ly:chon-vung", f);
    return () => window.removeEventListener("tro-ly:chon-vung", f);
  }, []);

  async function chonDiem(d) {
    const co = da_chon.some((x) => x.ma === d.ma);
    datDaChon((x) => (co ? x.filter((y) => y.ma !== d.ma) : [...x, d]));
    if (!co) bao(`Đã chọn ${d.ten} – xem hàng “Vì bạn chọn ${d.ten}” ở trên`);
    api.chonDiem(d.ma, !co).catch(() => {});
  }

  // ghi_de: thong tin chuyen di thay doi boi nut SUA NHANH (khi lich truoc khong du ngan sach); sua_nhanh: kieu nut
  async function lapLich(tuyen_lap = tuyen, ghi_de = null, sua_nhanh = "") {
    const t = ghi_de ? { ...tt, ...ghi_de } : tt;
    if (ghi_de) datTt(t);
    if (t.ngan_sach <= 0) return bao("Hãy nhập ngân sách", "loi");
    datBan(true);
    try {
      const r = await api.lapLich({ tuyen: tuyen_lap, so_ngay: t.so_ngay, so_nguoi: t.so_nguoi, ngan_sach: t.ngan_sach * 1e6,
                                    ngay_bd: t.ngay_bd, so_thich, bat_buoc: da_chon.map((d) => d.ma), hang: t.hang,
                                    an: t.an, phuong_tien: t.phuong_tien, it_di_chuyen: t.it_di_chuyen,
                                    noi_di: t.noi_di || "", muc: t.muc || "", sua_nhanh });
      datLich(r);
      if (!r.loi) lichChu.ten = "kham_pha";
      den(4);
    } catch (e) {
      bao(e.message, "loi");
    } finally {
      datBan(false);
    }
  }

  async function lapLaiHomNay(i_ngay, gio, da_xong, ly_do) {
    datBan(true);
    try {
      const r = await api.lapLaiHomNay({ i_ngay, gio, da_xong, ly_do });
      datLich(r);
      bao("Đã lập lại phần còn lại của hôm nay");
    } catch (e) {
      bao(e.message, "loi");
    } finally {
      datBan(false);
    }
  }

  async function hanhDong(loai, ma, i_ngay, them = {}) {
    datBan(true);
    try {
      const r = await api.hanhDong({ loai, ma, i_ngay, so_thich, ...them });
      if (r.lich) datLich(r.lich);
      if (r.thong_bao) bao(r.thong_bao);
      return r;
    } catch (e) {
      bao(e.message, "loi");
    } finally {
      datBan(false);
    }
  }

  async function chot(sao) {
    try {
      const r = await api.chot(sao);
      datLich((l) => ({ ...l, da_chot: true, sao: r.sao }));
      bao(sao ? `Cảm ơn bạn đã chấm ${sao} sao!` : "Đã lưu lịch trình bạn chọn");
    } catch (e) {
      bao(e.message, "loi");
    }
  }

  const doi_tt = (k) => (e) => {
    const v = e.target.type === "number" ? Number(e.target.value) : e.target.value;
    // tu sua ngan sach / hang khach san / muc an -> khong con la "muc chi tieu chon nhanh"
    datTt((x) => ({ ...x, [k]: v, ...(["ngan_sach", "hang", "an"].includes(k) ? { muc: "" } : {}) }));
  };
  const duoc = { 1: true, 2: !!vung, 3: !!vung || da_chon.length > 0, 4: !!lich };

  return (
    <div ref={dau}>
      <ThanhBuoc buoc={buoc} duoc={duoc} onDen={den} />

      {/* ================================================================ BUOC 1 */}
      {buoc === 1 && (
        <div className="buoc">
          <section className="hero">
            <h1>{_t("Khám phá nơi đi")}</h1>
            <button className="nut nut-nho nut-vien ssv-mo" onClick={() => moSoSanhVung()}><BT e="⚖" /> {_t("So sánh vùng")}</button>
            <p>{_t("Chọn một nơi bên dưới, hoặc gõ điều bạn thích (vd: biển yên tĩnh, săn mây) để tìm nơi hợp.")}</p>
            <form className="o-tim" onSubmit={(e) => (e.preventDefault(), tim())}>
              <input value={cau} onChange={(e) => datCau(e.target.value)} aria-label={_t("Mô tả chuyến đi")}
                     placeholder={_t("vd: tôi muốn đi biển, leo núi săn mây hoặc đi chơi với gia đình")} />
              <button className="nut nut-chinh" disabled={dang_tim}>
                {dang_tim ? "Đang tìm…" : bt("🔎 Tìm")}
              </button>
            </form>
            <div className="goi-y-nhanh">
              {ch.cau_tim.map((c) => (
                <button key={c.nhan} className="vien-tron" onClick={() => tim(c.cau)}>
                  {bt(c.nhan)}
                </button>
              ))}
            </div>
            {tim_gan_day.length > 0 && (
              <div className="gan-day" role="group" aria-label={_t("Bạn đã tìm gần đây")}>
                <span className="nho"><BT e="🕘" /> {_t("Bạn đã tìm:")}</span>
                {tim_gan_day.map((c) => (
                  <button key={c} className="vien-tron gan-day-chip" title={c} onClick={() => tim(c)}>{c}</button>
                ))}
                <button type="button" className="nut-chu nho" onClick={() => datTimGanDay(xoaGanDay("tim"))}
                        title={_t("Chỉ lưu trên trình duyệt này")}>{_t("Xóa lịch sử")}</button>
              </div>
            )}
          </section>

          <details className="bo-loc bo-loc-gap">
            <summary>
              <BT e="⚙" /> {_t("Lọc gợi ý")}
              <span className="nho tom-chon">{_t("tháng")} {thang}{kieu ? `, ${kieu}` : ""}
                {so_thich.length > 0 ? `, ${so_thich.join(", ")}` : ""}</span>
            </summary>
            <div className="bo-loc-chu-de">
              <span className="nhan">{_t("⭐ Bạn thích gì?")}</span>
              {ch.chu_de.map((c) => {
                const co = so_thich.includes(c.ten);
                return (
                  <button key={c.ten} className={`vien-tron ${co ? "dang-chon" : ""}`} aria-pressed={co}
                          onClick={() => datSoThich((x) => (co ? x.filter((y) => y !== c.ten) : [...x, c.ten]))}>
                    <BT e={c.bieu_tuong} /> {c.ten}
                  </button>
                );
              })}
            </div>
            <div className="bo-loc-hang">
              <label>
                {_t("Tháng đi")}
                <select value={thang} onChange={(e) => {
                  const m = Number(e.target.value);
                  datThang(m);
                  if (thangCuaNgay(tt.ngay_bd) !== m) {
                    const nam = new Date().getFullYear() + (m < ch.thang_nay ? 1 : 0);
                    datTt((x) => ({ ...x, ngay_bd: `${nam}-${String(m).padStart(2, "0")}-01` }));
                  }
                }}>
                  {Array.from({ length: 12 }, (_, i) => i + 1).map((m) => (
                    <option key={m} value={m}>
                      Tháng {m}
                      {m === ch.thang_nay ? " (tháng này)" : ""}
                    </option>
                  ))}
                </select>
              </label>
              <label>
                {_t("Đi cùng ai?")}
                <select value={kieu} onChange={(e) => datKieu(e.target.value)}>
                  <option value="">{_t("Ai cũng được")}</option>
                  {ch.kieu.map((k) => (
                    <option key={k}>{k}</option>
                  ))}
                </select>
              </label>
              <label>
                {_t("Hoặc chọn thẳng")}
                <select value="" onChange={(e) => e.target.value && chonVung({ ma: e.target.value })}>
                  <option value="">{_t("Chọn nơi muốn đi…")}</option>
                  {ch.vung.map((v) => (
                    <option key={v.ma} value={v.ma}>
                      {v.ten}
                    </option>
                  ))}
                </select>
              </label>
            </div>
          </details>

          {kq_tim && (
            <Ke tieu_de={`🔎 Hợp với “${kq_tim.cau}”`} cot="luoi-3"
                 phu={"so khớp nghĩa câu bạn gõ với mô tả hàng trăm địa điểm"
                      + (kq_tim.thang ? `; xét khí hậu tháng ${kq_tim.thang} (nơi mưa bão xếp sau)` : "")}>
              {kq_tim.chi_tu_khoa && (
                <p className="hop-tt canh ca-hang">
                  {bt(_t("⚠️ Chưa có mô hình hiểu nghĩa câu – đang so khớp theo từ khóa, kết quả kém chính xác hơn."))}
                </p>
              )}
              {kq_tim.vung.length === 0 && <p className="nho ca-hang">{_t("Chưa tìm thấy nơi phù hợp – thử mô tả khác nhé.")}</p>}
              {kq_tim.vung.map((v, i) => (
                <TheVung key={v.ma} v={v}
                         onChon={(x) => (api.ghiChonTim({ cau: kq_tim.cau, vung: x.ma, hang: i + 1, nguon: "tim" }), chonVung(x))} />
              ))}
              {kq_tim.mua_bao?.length > 0 && (
                <p className="nho ca-hang">
                  <BT e="🌧" /> Cũng rất hợp với yêu cầu của bạn nhưng tháng {kq_tim.thang} là mùa mưa bão nên xếp sau – vẫn đi được
                  nếu bạn chọn ngày khô ráo hoặc đổi sang tháng khác:
                </p>
              )}
              {kq_tim.mua_bao?.map((v) => (
                <TheVung key={"mb-" + v.ma} v={v}
                         onChon={(x) => (api.ghiChonTim({ cau: kq_tim.cau, vung: x.ma, hang: v.hang_khop, nguon: "mua_bao" }), chonVung(x))} />
              ))}
            </Ke>
          )}

          {ke_vung === null ? (
            <KhungCho />
          ) : (
            ke_vung.map((k) => (
              <Ke key={k.khoa} tieu_de={k.tieu_de} phu={k.phu} cot="luoi-3">
                {k.the.map((v) => (
                  <TheVung key={v.ma} v={v} onChon={chonVung} />
                ))}
              </Ke>
            ))
          )}
        </div>
      )}

      {/* ================================================================ BUOC 2 */}
      {buoc === 2 && vung && (
        <div className="buoc">
          <BiaVung anh={ke_diem?.anh_vung} ten={ten_vung[vung]} />
          <div className="dau-buoc">
            <div>
              <h1>Chọn nơi muốn ghé ở {ten_vung[vung]}</h1>
              <p className="nho">
                {_t("Bấm")} <b>{bt(_t("➕ Chọn"))}</b> những nơi bạn chắc chắn muốn đi – lịch sẽ luôn có các điểm này. Không chọn cũng được,
                ứng dụng sẽ tự chọn. Mỗi hàng ghi rõ vì sao được gợi ý.
              </p>
            </div>
            <div className="dd-nut">
              <button className="nut nut-mem" onClick={() => phat("tro-ly:hoi", {
                cau: `Khách sạn, ăn uống ở ${ten_vung[vung]} khoảng bao nhiêu và thời tiết bây giờ thế nào?` })}>
                {bt(_t("✨ Hỏi trợ lý AI"))}
              </button>
              <button className="nut nut-vien" onClick={() => den(1)}>
                {_t("← Đổi nơi khác")}
              </button>
            </div>
          </div>
          <ThangNenDi vung={vung} thang_chon={thang} />
          <TimDiem vung={vung} ten_vung={ten_vung[vung]} da_chon={da_chon} onChon={chonDiem} bao={bao} />
          {ke_diem === null ? (
            <KhungCho so={4} />
          ) : (
            <>
              {ke_diem.ke.map((k) => (
                <Ke key={k.khoa} tieu_de={k.tieu_de} phu={k.phu}>
                  {k.the.map((d) => (
                    <TheDiaDiem key={d.ma} d={d} da_chon={da_chon.some((x) => x.ma === d.ma)} onChon={chonDiem} />
                  ))}
                </Ke>
              ))}
              {ke_diem.di_tiep.length > 0 && (
                <Ke tieu_de={`🧭 Đi thêm nơi khác sau ${ten_vung[vung]}?`}
                    phu="du khách đến đây thường đi tiếp – thêm vào để lập lịch nhiều điểm đến" cot="luoi-3">
                  {ke_diem.di_tiep.map((v) => (
                    <div key={v.ma} className="the the-di-tiep">
                      <h4>{v.ten}</h4>
                      <Chips ds={v.chips} />
                      <button className="nut nut-nho nut-vien" onClick={() => {
                        datThemVung((x) => [...x, v.ma]);
                        bao(`Đã thêm ${v.ten} vào chuyến đi`);
                      }}>
                        {bt(_t("➕ Thêm vào chuyến đi"))}
                      </button>
                    </div>
                  ))}
                </Ke>
              )}
            </>
          )}
          <div className="thanh-duoi">
            <div>
              <b>{_t("Chuyến đi:")}</b> {tuyen.map((v) => ten_vung[v]).join(" → ")}
              {da_chon.length ? (
                <div className="da-chon-anh">
                  {da_chon.map((d) => (
                    <button key={d.ma} type="button" className="da-chon-muc" onClick={() => ct?.moChiTiet(d.ma)}
                            title={d.anh?.minh_hoa ? `${_t("Xem chi tiết")} (${_t("Ảnh minh họa")}: ${_t("chụp")} ${d.anh.chup})` : _t("Xem chi tiết")}>
                      {d.anh?.url ? <img src={d.anh.url} alt="" loading="lazy" onError={(e) => (e.currentTarget.style.visibility = "hidden")} />
                        : <BT e={d.bieu_tuong || "📍"} />}
                      <span>{d.ten}</span>
                    </button>
                  ))}
                </div>
              ) : <div className="nho">{_t("Chưa chọn điểm nào – ứng dụng sẽ tự chọn.")}</div>}
            </div>
            <button className="nut nut-chinh" onClick={() => {
              datTt((x) => ({ ...x, so_ngay: tuyen.length === 1 ? Math.max(x.so_ngay, 1) : Math.min(14, 2 * tuyen.length + 1) }));
              den(3);
            }}>
              {da_chon.length ? "Tiếp tục →" : "Bỏ qua, để app chọn →"}
            </button>
          </div>
        </div>
      )}

      {/* ================================================================ BUOC 3 */}
      {buoc === 3 && (
        <div className="buoc buoc-hep">
          <h1>Chuyến đi {tuyen.map((v) => ten_vung[v]).join(" → ")}</h1>
          {them_vung.length > 0 && (
            <div className="chips">
              {them_vung.map((v) => (
                <button key={v} className="vien-tron" onClick={() => datThemVung((x) => x.filter((y) => y !== v))}>
                  <BT e="✕" /> Bỏ {ten_vung[v]}
                </button>
              ))}
            </div>
          )}
          {so_thich.length > 0 && <p className="xanh">⭐ Lịch sẽ ưu tiên: {so_thich.join(", ")}</p>}
          {da_chon.length > 0 && <p className="nho">Chắc chắn ghé: {da_chon.map((d) => d.ten).join(" · ")}</p>}
          <div className="bieu-mau">
            <label>
              {bt(_t("📅 Ngày bắt đầu"))}
              <input type="date" value={tt.ngay_bd} onChange={doi_tt("ngay_bd")} />
            </label>
            <label>
              {_t("Số ngày")}
              <input type="number" min={tuyen.length} max={14} value={tt.so_ngay} onChange={doi_tt("so_ngay")} />
            </label>
            <label>
              {_t("Số người")}
              <input type="number" min={1} max={10} value={tt.so_nguoi} onChange={doi_tt("so_nguoi")} />
            </label>
            <label>
              {_t("Ngân sách cả nhóm (triệu đ)")}
              <input type="number" min={0.5} max={500} step={0.5} value={tt.ngan_sach} onChange={doi_tt("ngan_sach")} />
            </label>
          </div>
          {uoc?.muc?.length > 0 && (
            <div className="muc-chi-tieu" role="group" aria-label={_t("Chọn nhanh mức chi tiêu")}>
              <span className="nho">{bt(_t("💡 Chưa biết nên chi bao nhiêu? Chọn nhanh một mức – ngân sách đã tính đủ ở, ăn, vé và đi lại:"))}</span>
              <div className="muc-chi-tieu-ds">
                {uoc.muc.map((m) => {
                  const chon = tt.muc === m.ma;
                  return (
                    <button key={m.ma} type="button" className={`muc-the ${chon ? "dang-chon" : ""}`} aria-pressed={chon}
                            onClick={() => datTt((x) => ({ ...x, ngan_sach: m.ngan_sach / 1e6, hang: m.hang, an: m.an, muc: m.ma }))}>
                      <b>{chon ? "✓ " : ""}{_t(m.ten)}</b>
                      <span className="muc-tien">{trieu(m.ngan_sach)}</span>
                      <span className="nho">{m.mo_ta}</span>
                    </button>
                  );
                })}
              </div>
            </div>
          )}
          <label className="o-nhap o-noi-di">
            <span>{bt(_t("🛫 Đi từ (không bắt buộc)"))}</span>
            <select value={tt.noi_di || ""} onChange={doi_tt("noi_di")}>
              <option value="">{_t("Không tính – ngân sách chỉ gồm chi phí tại nơi đến")}</option>
              {ch.vung.filter((v) => !tuyen.includes(v.ma)).map((v) => <option key={v.ma} value={v.ma}>{v.ten}</option>)}
            </select>
          </label>
          <p className="nho">
            {tt.noi_di
              ? _t("Ngân sách gồm cả đi lại khứ hồi (ước lượng theo quãng đường hoặc chuyến có nguồn), ở, ăn, vé, di chuyển tại chỗ. Lịch không bao giờ vượt số này.")
              : _t("Ngân sách gồm ở, ăn, vé, đi lại tại nơi đến (chưa gồm vé máy bay / tàu tới nơi – chọn “Đi từ” để tính). Lịch không bao giờ vượt số này.")}
          </p>
          {uoc && (
            <div className={`hop-tt ${uoc.thap ? "canh" : ""}`}>
              {uoc.di_lai > 0
                ? <>{bt(_t("💰 Ước tính ở + ăn + đi lại khứ hồi: khoảng"))} <b>{tien(uoc.uoc_tinh)}</b> (đi lại ~{tien(uoc.di_lai)})
                    – chưa gồm vé tham quan.</>
                : <>{bt(_t("💰 Ước tính riêng ở + ăn: khoảng"))} <b>{tien(uoc.uoc_tinh)}</b> – chưa gồm vé tham quan và đi lại.</>}
              {uoc.thap && " Ngân sách đang sát hoặc thấp hơn mức này, nên tăng thêm."}
            </div>
          )}
          <label className="tuy-chon-it-di">
            <input type="checkbox" checked={tt.it_di_chuyen}
                   onChange={(e) => datTt({ ...tt, it_di_chuyen: e.target.checked })} />
            <span>
              <BT e="🧭" /> <b>{_t("Đi thong thả, ít di chuyển")}</b>
              <span className="nho"> {_t("– gom các điểm gần nhau vào cùng ngày, ít ngược đường; mỗi ngày có thể ít điểm hơn")}</span>
            </span>
          </label>
          <button className="dau-gap" onClick={() => datNangCao(!nang_cao)} aria-expanded={nang_cao}>
            {bt(_t("🔧 Khách sạn, ăn uống, đi lại"))} <span>{nang_cao ? "▲" : "▼"}</span>
          </button>
          {nang_cao && (
            <div className="bieu-mau">
              <label>
                {bt(_t("🏨 Khách sạn"))}
                <select value={tt.hang} onChange={doi_tt("hang")}>
                  {ch.hang_ks.map((h) => (
                    <option key={h.ma} value={h.ma}>{h.ten}</option>
                  ))}
                </select>
              </label>
              <label>
                {bt(_t("🍜 Ăn uống"))}
                <select value={tt.an} onChange={doi_tt("an")}>
                  {ch.muc_an.map((h) => (
                    <option key={h.ma} value={h.ma}>{h.ten}</option>
                  ))}
                </select>
              </label>
              <label>
                {bt(_t("🚕 Đi lại"))}
                <select value={tt.phuong_tien} onChange={doi_tt("phuong_tien")}>
                  {ch.phuong_tien.map((h) => (
                    <option key={h.ma} value={h.ma}>{h.ten}</option>
                  ))}
                </select>
              </label>
            </div>
          )}
          <div className="hang-nut">
            <button className="nut nut-vien" onClick={() => den(vung ? 2 : 1)}>
              {_t("← Quay lại")}
            </button>
            <button className="nut nut-chinh nut-lon" disabled={ban} onClick={() => lapLich()}>
              {ban ? "Đang tối ưu lịch trình…" : bt(`🗓️ Lập lịch trình · ${trieu(tt.ngan_sach * 1e6)}`)}
            </button>
          </div>
        </div>
      )}

      {/* ================================================================ BUOC 4 */}
      {buoc === 4 && (
        <div className="buoc">
          <div className="hang-nut dau-lich">
            <button className="nut nut-vien nut-nho" onClick={() => den(3)}>{bt(_t("✏️ Sửa ngày / người / ngân sách"))}</button>
            <button className="nut nut-vien nut-nho" onClick={() => den(vung ? 2 : 1)}>{bt(_t("📍 Đổi điểm muốn ghé"))}</button>
            <button className="nut nut-vien nut-nho" onClick={() => {
              datVung(null); datDaChon([]); datThemVung([]); datLich(null); datKqTim(null); den(1);
              if (lichChu.ten === "kham_pha") lichChu.ten = null;
            }}>{bt(_t("🔄 Lên chuyến đi mới"))}</button>
          </div>
          {ban && <div className="dai-cho">{_t("Đang sắp lại lịch trình…")}</div>}
          <LichTrinh lich={lich} ban={ban} onHanhDong={hanhDong} onChot={chot} onLamMoi={() => den(3)}
                     onSuaNhanh={(g) => lapLich(tuyen, g.kieu === "ngan_sach" ? { ngan_sach: g.ngan_sach / 1e6, muc: "" }
                       : g.kieu === "hang" ? { hang: g.hang, an: g.an, muc: "" } : { so_ngay: g.so_ngay }, g.kieu)}
                     onGhep={(ma) => (datThemVung((x) => [...x, ma]), lapLich([...tuyen, ma]))}
                     onLapLai={lapLaiHomNay} bao={bao} onDoiLich={datLich} so_thich={so_thich} />
        </div>
      )}
    </div>
  );
}
