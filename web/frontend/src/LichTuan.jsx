// XEM DANG LICH TUAN (FullCalendar – github.com/fullcalendar/fullcalendar, MIT; ban 6.1 mien phi, khong dung plugin tra
// phi; 22/11/2026): moi diem tham quan / bua an la mot o tren luoi gio cua ngay. Chi xem; bam diem -> sang ngay do + mo
// chi tiet. Nap rieng khi bat (FullCalendar ~ vai tram KB).
import FullCalendar from "@fullcalendar/react";
import timeGridPlugin from "@fullcalendar/timegrid";
import viLocale from "@fullcalendar/core/locales/vi";
import { tt as _t } from "./giao_dien.jsx";
import { BT, bt } from "./bieu_tuong.jsx";

function congNgay(iso, n) {
  const d = new Date(`${iso}T00:00:00`);
  d.setDate(d.getDate() + n);
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
}
const hop_le = (g) => /^\d{1,2}:\d{2}$/.test(String(g || ""));
const hai = (g) => String(g).padStart(5, "0");

export default function LichTuan({ lich, onChon }) {
  const hep = typeof window !== "undefined" && window.matchMedia?.("(max-width: 640px)").matches;
  const so_hien = Math.min(lich.ngay.length, hep ? 3 : 7);
  const su = [];
  lich.ngay.forEach((n, i) => {
    const ngay = congNgay(lich.ngay_bat_dau, i);
    n.muc.forEach((m) => {
      if (!(m.loai_nut === "dia_danh" || m.loai_nut === "an") || !hop_le(m.gio)) return;
      const het = hop_le(m.roi) && hai(m.roi) > hai(m.gio) ? hai(m.roi) : null;
      su.push({
        id: `${i}:${m.ma ?? m.ten}:${m.gio}`,
        title: m.ten,
        start: `${ngay}T${hai(m.gio)}`,
        end: het ? `${ngay}T${het}` : undefined,
        classNames: [m.loai_nut === "an" ? "su-an" : "su-diem"],
        extendedProps: { i_ngay: i, ma: m.loai_nut === "dia_danh" ? m.ma : null, bt: m.loai_nut === "an" ? "🍜" : m.bieu_tuong || "📍" },
      });
    });
  });
  return (
    <div className="lich-tuan" aria-label={_t("Lịch trình dạng lịch tuần")}>
      <FullCalendar
        plugins={[timeGridPlugin]}
        locale={viLocale}
        initialView="chuyenDi"
        views={{ chuyenDi: { type: "timeGrid", duration: { days: so_hien } } }}
        initialDate={lich.ngay_bat_dau}
        validRange={{ start: lich.ngay_bat_dau, end: congNgay(lich.ngay_bat_dau, lich.ngay.length) }}
        headerToolbar={lich.ngay.length > so_hien ? { left: "prev", center: "title", right: "next" } : false}
        allDaySlot={false}
        slotMinTime="06:00:00"
        slotMaxTime="23:00:00"
        slotDuration="00:30:00"
        height="auto"
        expandRows
        nowIndicator
        events={su}
        eventClick={({ event }) => onChon?.(event.extendedProps.i_ngay, event.extendedProps.ma)}
        eventTimeFormat={{ hour: "2-digit", minute: "2-digit", hour12: false }}
        eventContent={(a) => (                       // bieu tuong SVG truoc ten (FullCalendar tu in chuoi -> emoji)
          <div className="fc-event-main-frame">
            {a.timeText && <div className="fc-event-time">{a.timeText}</div>}
            <div className="fc-event-title-container">
              <div className="fc-event-title fc-sticky"><BT e={a.event.extendedProps.bt} /> {a.event.title}</div>
            </div>
          </div>
        )}
        slotLabelFormat={{ hour: "2-digit", minute: "2-digit", hour12: false }}
      />
      <p className="nho">{bt(_t("Bấm một điểm để xem ngày đó và chi tiết điểm. Muốn đổi giờ / thứ tự: dùng tay kéo ⠿ trong danh sách ngày."))}</p>
    </div>
  );
}
