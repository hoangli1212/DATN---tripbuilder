// NHAC CHUYEN DI QUA THONG BAO DAY (22/11/2026): trinh duyet dang ky (pushManager.subscribe + khoa VAPID cua may chu) ->
// may chu (thong_bao_day.py: pywebpush + APScheduler) nhac 19:00 hom truoc ngay di va khi du bao chuyen sap di doi - ca khi
// khong mo app. Service worker (public/sw.js) hien thong bao, bam -> mo lich.
import { useEffect, useState } from "react";
import { api } from "./api.js";
import { tt as _t } from "./giao_dien.jsx";
import { BT } from "./bieu_tuong.jsx";

const hoTro = () => typeof window !== "undefined" && "serviceWorker" in navigator && "PushManager" in window
  && "Notification" in window;

function khoaSangByte(b64) {
  const dem = "=".repeat((4 - (b64.length % 4)) % 4);
  const s = atob((b64 + dem).replace(/-/g, "+").replace(/_/g, "/"));
  return Uint8Array.from(s, (c) => c.charCodeAt(0));
}

export default function NhacChuyenDi({ bao }) {
  const [tt, datTt] = useState("dang_xem");             // khong_ho_tro | chua_sw | bi_chan | tat | bat | dang_xem
  const [ban, datBan] = useState(false);
  useEffect(() => {
    (async () => {
      if (!hoTro()) return datTt("khong_ho_tro");
      if (Notification.permission === "denied") return datTt("bi_chan");
      const reg = await navigator.serviceWorker.getRegistration();
      if (!reg) return datTt("chua_sw");
      datTt((await reg.pushManager.getSubscription()) ? "bat" : "tat");
    })().catch(() => datTt("tat"));
  }, []);

  async function bat() {
    datBan(true);
    try {
      const k = await api.dayKhoa();
      if (!k.bat) throw new Error(_t("Máy chủ chưa bật thông báo đẩy."));
      const q = await Notification.requestPermission();
      if (q !== "granted") {
        datTt(q === "denied" ? "bi_chan" : "tat");
        return;
      }
      const reg = await navigator.serviceWorker.ready;
      const sub = await reg.pushManager.subscribe({ userVisibleOnly: true, applicationServerKey: khoaSangByte(k.khoa) });
      await api.dayDangKy(sub.toJSON());
      datTt("bat");
      bao(_t("Đã bật nhắc chuyến đi trên thiết bị này."));
    } catch (e) {
      bao(e.message || _t("Không bật được thông báo"), "loi");
    } finally {
      datBan(false);
    }
  }

  async function tat() {
    datBan(true);
    try {
      const sub = await (await navigator.serviceWorker.ready).pushManager.getSubscription();
      if (sub) {
        await api.dayHuy(sub.endpoint).catch(() => {});
        await sub.unsubscribe();
      }
      datTt("tat");
      bao(_t("Đã tắt nhắc chuyến đi trên thiết bị này."));
    } catch (e) {
      bao(e.message, "loi");
    } finally {
      datBan(false);
    }
  }

  async function thu() {
    try {
      const r = await api.dayThu();
      bao(r.da_gui ? _t("Đã gửi thông báo thử – kiểm tra góc màn hình / thanh thông báo.") : _t("Chưa gửi được – thử tắt rồi bật lại."));
    } catch (e) {
      bao(e.message, "loi");
    }
  }

  const ghi_chu = {
    khong_ho_tro: _t("Trình duyệt này chưa hỗ trợ thông báo đẩy (iPhone / iPad: thêm ứng dụng ra màn hình chính trước, iOS 16.4 trở lên)."),
    chua_sw: _t("Thông báo đẩy cần bản cài đặt của ứng dụng (bản phát triển chưa bật)."),
    bi_chan: _t("Bạn đã chặn thông báo của trang này – mở cài đặt trang trong trình duyệt để cho phép rồi tải lại."),
  }[tt];
  return (
    <section className="hop-tt nhac-chuyen-di" aria-label={_t("Nhắc chuyến đi")}>
      <div>
        <b><BT e="🔔" /> {_t("Nhắc chuyến đi trên thiết bị này")}</b>
        <span className="nho">{_t("19:00 hôm trước ngày đi và khi dự báo thời tiết của chuyến sắp đi đổi – kể cả khi không mở ứng dụng.")}</span>
        {ghi_chu && <span className="nho canh-chu">{ghi_chu}</span>}
      </div>
      <div className="dd-nut">
        {tt === "tat" && <button className="nut nut-nho nut-chinh" onClick={bat} disabled={ban}>{_t("Bật nhắc")}</button>}
        {tt === "bat" && (
          <>
            <button className="nut nut-nho nut-vien" onClick={thu} disabled={ban}>{_t("Gửi thử")}</button>
            <button className="nut nut-nho nut-trong" onClick={tat} disabled={ban}>{_t("Tắt nhắc")}</button>
          </>
        )}
      </div>
    </section>
  );
}
