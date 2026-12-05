# -*- coding: utf-8 -*-
"""
XUAT LICH TRINH ra ngoai ung dung:
  tao_ics      : file lich iCalendar (.ics, RFC 5545) - nhap vao Google Calendar / Outlook / lich dien thoai
  tao_van_ban  : ban van ban (Markdown) de chia se qua Zalo / email / in
  link_ban_do  : duong di Google Maps cho 1 ngay (URL cong khai maps/dir/?api=1, toi da 9 diem dung giua)
"""
import datetime as dt

from lap_lich_vn import _so_tien


def _ngay(yc, i):
    d0 = dt.date.fromisoformat(yc.ngay_bat_dau) if yc.ngay_bat_dau else dt.date.today()
    return d0 + dt.timedelta(days=i)


def _diem(n):
    return [x for x in n.get("lich", []) if x.get("loai_nut") == "dia_danh"]


def link_ban_do(n):
    ds = [x for x in n.get("lich", []) if x.get("lat") is not None and x.get("lon") is not None]
    if len(ds) < 2:
        return None
    toa = [f"{x['lat']:.6f},{x['lon']:.6f}" for x in ds]
    giua = toa[1:-1][:9]
    url = f"https://www.google.com/maps/dir/?api=1&origin={toa[0]}&destination={toa[-1]}&travelmode=driving"
    return url + ("&waypoints=" + "%7C".join(giua) if giua else "")


def _gia(x, thuyen):
    if not x.get("gia_ve"):
        return "miễn phí"
    return _so_tien(x["gia_ve"]) + ("/thuyền" if x.get("ma") in thuyen else "/người")


def _esc(s):
    return str(s).replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")


def tao_ics(kq, yc, thuyen=()):
    dong = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//TripBuilder VN//do an tot nghiep//VI", "CALSCALE:GREGORIAN",
            "BEGIN:VTIMEZONE", "TZID:Asia/Ho_Chi_Minh", "BEGIN:STANDARD", "DTSTART:19700101T000000",
            "TZOFFSETFROM:+0700", "TZOFFSETTO:+0700", "TZNAME:ICT", "END:STANDARD", "END:VTIMEZONE"]
    tem = dt.datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
    for i, n in enumerate(kq.get("ngay", [])):
        d = _ngay(yc, i)
        for j, x in enumerate(n.get("lich", [])):
            if x.get("loai_nut") not in ("dia_danh", "an") or not x.get("gio") or ":" not in str(x.get("gio")):
                continue
            bd = dt.datetime.combine(d, dt.time(*map(int, x["gio"].split(":"))))
            kt = (dt.datetime.combine(d, dt.time(*map(int, x["roi"].split(":")))) if x.get("roi") and ":" in str(x["roi"])
                  else bd + dt.timedelta(hours=1))
            mo_ta = []
            if x.get("loai_nut") == "dia_danh":
                mo_ta.append(f"Vé: {_gia(x, thuyen)}")
                if x.get("gio_mo"):
                    mo_ta.append(f"Giờ mở cửa: {x['gio_mo']}")
                if x.get("ly_do"):
                    mo_ta.append("Vì sao gợi ý: " + "; ".join(x["ly_do"]))
            elif x.get("quan"):
                q = x["quan"][0]
                mo_ta.append(f"Gợi ý: {q['ten']} – {q['mon']} – {q['dia_chi']} ({q['gia']})")
            dong += ["BEGIN:VEVENT", f"UID:tb-{yc.ngay_bat_dau}-{i}-{j}@tripbuilder", f"DTSTAMP:{tem}",
                     f"DTSTART;TZID=Asia/Ho_Chi_Minh:{bd:%Y%m%dT%H%M%S}",
                     f"DTEND;TZID=Asia/Ho_Chi_Minh:{max(kt, bd + dt.timedelta(minutes=15)):%Y%m%dT%H%M%S}",
                     f"SUMMARY:{_esc(x['ten'])}", f"DESCRIPTION:{_esc(chr(10).join(mo_ta))}"]
            if x.get("lat") is not None:
                dong += [f"GEO:{x['lat']:.6f};{x['lon']:.6f}", f"LOCATION:{_esc(x['ten'])}"]
            dong.append("END:VEVENT")
    dong.append("END:VCALENDAR")
    return "\r\n".join(dong) + "\r\n"


def tao_van_ban(kq, yc, ten_vung=lambda v: v, thuyen=()):
    md = [f"# Lịch trình {yc.so_ngay} ngày {yc.so_dem} đêm – {yc.so_nguoi} người",
          f"Ngân sách {_so_tien(yc.ngan_sach)} · dự tính {_so_tien(kq.get('tong', 0))}", ""]
    for i, n in enumerate(kq.get("ngay", [])):
        tt = n.get("thoi_tiet")
        md.append(f"## Ngày {i + 1} – {_ngay(yc, i):%d/%m/%Y} – {ten_vung(n.get('vung', yc.vung))}"
                  + (f" ({tt['mo_ta']}, {tt['tmin']:.0f}–{tt['tmax']:.0f}°C, mưa {tt['mua_mm']:.0f} mm)" if tt else ""))
        for x in n.get("lich", []):
            if x.get("loai_nut") == "dia_danh":
                md.append(f"- {x['gio']}–{x['roi']} **{x['ten']}** · vé {_gia(x, thuyen)}")
            elif x.get("loai_nut") == "an":
                q = (x.get("quan") or [{}])[0]
                md.append(f"- {x['gio']} {x['ten']}" + (f": {q.get('ten')} – {q.get('mon')} ({q.get('dia_chi')})" if q else ""))
        u = link_ban_do(n)
        if u:
            md.append(f"- Bản đồ đường đi: {u}")
        md.append("")
    md.append("Giá, giờ mở cửa và thời tiết là thông tin tham khảo – hãy kiểm tra lại trước khi đi.")
    return "\n".join(md)
