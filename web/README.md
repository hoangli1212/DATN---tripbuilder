# Giao diện web mới (ViteJS + FastAPI)

Giao diện thay cho `ung_dung/app_vn.py` (Streamlit). Toàn bộ mô hình, bộ lập lịch và dữ liệu vẫn là của `ung_dung/`;
backend chỉ bọc chúng thành API JSON, frontend React hiển thị.

```
web/
  backend/   main.py (FastAPI, các route /api/...)  ·  dich_vu.py (điều phối: gọi lap_lich_vn, kham_pha, ca_nhan_hoa ...)
  backend/   tro_ly_ai.py (trợ lý AI gọi công cụ – Groq)  ·  ten_hien_thi.py (tên tiếng Việt cho điểm từ nguồn mở)
  frontend/  Vite + React: App.jsx (3 thẻ: Lên kế hoạch / Khám phá / Chuyến đi của tôi), TrangChu.jsx (một ô nhập chung cho
             trợ lý AI + lập lịch bằng một câu), TroLyAI.jsx (hội thoại dùng chung + khung chat nổi), KhamPha.jsx (4 bước),
             MotCau.jsx, LichTrinh.jsx, BanDo.jsx (Leaflet)
```

## Cài đặt (một lần)

```
..\.venv\Scripts\pip.exe install -r ..\requirements.txt      # hoặc chạy cai_dat.bat ở thư mục tripbuilder
cd web\frontend
npm install
```

## Khóa API (thời tiết + trợ lý AI) – tùy chọn

Hai dịch vụ ngoài đọc khóa từ **biến môi trường** (không ghi vào mã / tệp). Thiếu khóa thì ứng dụng vẫn chạy: lịch dùng khí
hậu trung bình nhiều năm thay cho dự báo, trợ lý AI báo "chưa cấu hình" và câu yêu cầu lập lịch ở trang chính đi thẳng bộ
hiểu câu.

| Biến | Dùng cho | Lấy ở đâu (miễn phí) |
|---|---|---|
| `WEATHERAPI_KEY` | Dự báo 3 ngày, sóng, thời tiết hiện tại (`ung_dung/thoi_tiet.py`) | weatherapi.com → Sign up → API key |
| `GROQ_API_KEY` | Trợ lý AI (`web/backend/tro_ly_ai.py`, mô hình `openai/gpt-oss-120b`) | console.groq.com → API Keys |
| `TAVILY_API_KEY` | Trợ lý tra **giá vé mới nhất trên web** (`web/backend/tra_web.py`; 1.000 lượt / tháng miễn phí) | app.tavily.com → API Keys |
| `SERPAPI_KEY` | **Tùy chọn, mặc định tắt.** Hộp "Tìm vé xe, tàu, máy bay": nút "Xem giá máy bay hiện tại" (Google Flights qua SerpApi, `web/backend/tim_ve.py`; 250 lượt / tháng miễn phí) | serpapi.com → Register → Api Key |

Đặt một lần cho tài khoản Windows (mở lại cửa sổ dòng lệnh sau khi đặt):

```
setx WEATHERAPI_KEY "<khóa>"
setx GROQ_API_KEY "<khóa>"
setx TAVILY_API_KEY "<khóa>"
```

Tra giá trên web: máy chủ tự ghép câu tìm "giá vé <tên địa điểm> <vùng> <năm>" (không gửi câu chat), lưu đệm 12 giờ, tối
đa `TRA_WEB_TOI_DA_NGAY` lần / ngày (mặc định 30). Kết quả chỉ để tham khảo, **không** ghi vào dữ liệu ứng dụng.

**Tìm vé xe, tàu, máy bay (04/12/2026).** Menu "Thêm" → "Tìm vé xe, tàu, máy bay", hoặc nút cùng tên ở phần chi phí của
lịch trình. Ứng dụng không bán vé: hộp này nêu sân bay / ga gần nhất mỗi vùng, giá có nguồn do quản trị nhập, giá ước lượng
(cùng số với lịch trình) và đường dẫn sang Google Flights, Skyscanner (điền sẵn sân bay + ngày), trang hãng bay, dsvn.vn,
Vexere, FUTA, Google Maps. Nút "Tra giá trên web" dùng Tavily như trên. Giá máy bay hiện tại chỉ có khi đặt `SERPAPI_KEY`
(`setx SERPAPI_KEY "<khóa>"`, rồi chạy lại `chay_ung_dung.bat`):

| Biến | Ý nghĩa |
|---|---|
| `SERPAPI_TOI_DA_THANG` | trần số lần gọi SerpApi / tháng (mặc định 200, dưới mức 250 của gói miễn phí) |
| `VE_MAY_BAY_CACHE` | tệp lưu đệm giá máy bay 6 giờ + bộ đếm tháng (mặc định `ung_dung/du_lieu_app/ve_may_bay_cache.json`; `""` = chỉ trong bộ nhớ) |

Mỗi lần tra chỉ gửi mã sân bay + ngày, luôn hỏi 1 người lớn, một chiều, hạng phổ thông; giá hiển thị là giá 1 người lúc tra.

**Đổi mô hình / nhà cung cấp của trợ lý (04/12/2026).** Mọi nhà cung cấp có API tương thích OpenAI (Groq, OpenRouter,
Google Gemini qua endpoint `/v1beta/openai/`, Cerebras, Ollama chạy trên máy…) dùng được chỉ bằng biến môi trường:

| Biến | Ý nghĩa |
|---|---|
| `TRO_LY_KEY` | khóa API (tên cũ `GROQ_API_KEY` vẫn nhận) |
| `TRO_LY_MODEL` | tên mô hình (tên cũ `GROQ_MODEL`; mặc định `openai/gpt-oss-120b`) |
| `TRO_LY_URL` | địa chỉ `.../chat/completions` (mặc định của Groq) |
| `TRO_LY_DU_PHONG_URL`, `TRO_LY_DU_PHONG_KEY`, `TRO_LY_DU_PHONG_MODEL` | **tùy chọn, mặc định tắt**: nhà cung cấp dự phòng – nhà chính hết lượt (429), quá tải, lỗi máy chủ (5xx) hoặc mất kết nối thì lượt đó gọi nhà dự phòng. Cần đặt đủ cả 3 biến |
| `TRO_LY_REASONING`, `TRO_LY_REASONING_KHO` | mức suy luận của mô hình gpt-oss: câu dễ `low`, câu khó (so sánh, nhiều vùng, công cụ vừa báo lỗi) `medium` (04/12/2026) |
| `TRO_LY_PHAN_HOI`, `TRO_LY_BO_QUY` | tệp mẫu "Chưa đúng" người dùng tự chọn gửi (mặc định `ung_dung/du_lieu_app/tro_ly_phan_hoi.json`) và bộ câu hỏi hồi quy (mặc định `web/backend/bo_cau_hoi_quy.json`) |
| `TRO_LY_HAN_MUC_NGAY` | hạn mức token / ngày hiện ở trang quản trị |

Ví dụ thêm dự phòng (khóa tự lấy ở trang của nhà cung cấp, không ghi khóa vào mã nguồn):

```
setx TRO_LY_DU_PHONG_URL "https://openrouter.ai/api/v1/chat/completions"
setx TRO_LY_DU_PHONG_MODEL "<tên mô hình>"
setx TRO_LY_DU_PHONG_KEY "<khóa>"
```

Tên nhà cung cấp (lấy từ địa chỉ) tự hiện ở câu cảnh báo dưới ô hỏi đáp, trang Hướng dẫn, trang Quyền riêng tư và mục
"Trợ lý AI" ở trang quản trị (`/api/tro_ly/nha_cung_cap` – chỉ tên và mô hình, không bao giờ trả khóa). Đổi mô hình nên
chạy lại bộ đánh giá `web/backend/danh_gia_tro_ly.py` (chế độ `--that` tốn token thật) để so trước khi dùng hẳn. Gói miễn
phí của Groq giới hạn token theo phút và theo ngày; hết hạn mức ngày (không có dự phòng) thì trợ lý báo số phút cần chờ.

Tiết kiệm token của trợ lý (02/12/2026): `TRO_LY_THONG_KE` (tệp đếm token / đánh giá, mặc định
`ung_dung/du_lieu_app/tro_ly_thong_ke.json`, "" = chỉ trong bộ nhớ), `TRO_LY_HAN_MUC_NGAY` (mặc định 200000, hạn mức hiện
ở trang quản trị), `TRO_LY_BO_NHO=0` (tắt bộ nhớ câu trả lời), `TRO_LY_CHON_CONG_CU=0` (luôn gửi cả 15 công cụ).
Bộ câu hỏi đánh giá cố định: `web/backend/danh_gia_tro_ly.py` (ngoại tuyến, không tốn token; `--that` gọi Groq thật,
tốn token – xem đầu tệp).

**Đi từ nhà / về nhà:** chọn "🛫 Đi từ" (bước 3 Khám phá, chip "Ứng dụng hiểu là") hoặc gõ "từ Hà Nội đi …" →
`lap_tuyen` (`ung_dung/lap_lich_vn.py`) tính chặng đi + về bằng `di_chuyen_lien_tinh` (chuyến có nguồn của quản trị nếu
có, không thì ước lượng theo quãng đường), trừ vào ngân sách, ngày đầu bắt đầu sau khi tới nơi, ngày cuối kết thúc kịp
về trước 22:00. Không chọn nơi đi → lịch y như trước. Kiểm thử: `kiem_thu_noi_di.py`.

**Ảnh và giới thiệu địa điểm:** trang chi tiết có bộ ảnh Wikimedia Commons (tối đa 8 ảnh) và đoạn giới thiệu Wikipedia
(đã lọc bài khớp sai). Điểm có dưới 3 ảnh thì máy chủ tìm thêm trên Commons quanh toạ độ, chỉ nhận ảnh có tên trùng tên
điểm (`web/backend/anh_them.py`, lưu đệm `ung_dung/du_lieu_app/anh_them_cache.json`; tắt bằng `ANH_THEM=0`).

**Tiện ích dùng app (22/11/2026)** – kiểm thử: `kiem_thu_tien_ich.py` (37 phép thử) và phần 10–11 của
`kiem_thu_tro_ly_ai.py`:

- *Giữ lịch khi tải lại*: giao diện gọi `GET /api/lich_hien_tai` khi mở trang (lịch đang xem của phiên, cả các chỉnh sửa,
  kèm câu và phần "hiểu là"); máy chủ khởi động lại thì trình duyệt còn câu lập lịch gần nhất (localStorage) → nút
  "Lập lại".
- *Hoàn tác*: mỗi lần Đổi / Bỏ / Thêm / chỉnh bằng câu / kéo thả / lập lại hôm nay lưu một bản chụp lịch (tối đa 10, trong
  bộ nhớ phiên) → `POST /api/hoan_tac`.
- *Kéo thả*: `POST /api/sap_xep` với `ngay = [[mã điểm theo thứ tự] mỗi ngày]` – cùng tập điểm, chỉ đổi ngày / thứ tự, chỉ
  giữa các ngày cùng vùng. Bộ lập lịch (`YeuCauVN.phan_ngay`) giới hạn mỗi ngày đúng tập được giao và thêm ràng buộc thứ
  tự OR-Tools; thứ tự không kịp giờ mở cửa → giữ ngày, tự sắp thứ tự; vẫn không xếp được → giữ lịch cũ, báo lý do.
- *Chat sửa lịch đang xem*: trợ lý AI có thêm 4 công cụ `lich_dang_xem`, `sua_lich` (gọi lại chỉnh lịch bằng câu),
  `hoan_tac`, `luu_lich` (cần đăng nhập) – lịch cập nhật ở đúng trang đang hiện lịch.
- *Hôm nay*: `GET /api/hom_nay?ngay=YYYY-MM-DD` (ngày của trình duyệt) → ngày tương ứng của lịch đang xem, hoặc lịch đã
  lưu của tài khoản; trang chính hiện điểm đang ở / tiếp theo, chỉ đường Google Maps, thời tiết bây giờ.
- *Nói thay vì gõ*: nút 🎤 dùng Web Speech API của trình duyệt (`vi-VN`); khi máy chủ bật PhoWhisper (`ASR_BAT=1`) thì
  ghi âm (≤ 15 giây) gửi máy chủ của app nhận dạng (`POST /api/giong_noi`, không lưu âm thanh) – chạy được cả Firefox.
- *Lịch mẫu*: `GET /api/lich_mau?thang=` → 6 vùng hợp tháng + câu "<vùng> N ngày 2 người X triệu" (ngân sách = (ở + ăn
  ước tính) × 1,5 + 400.000 đ/ngày, làm tròn lên triệu); bấm → lập bằng bộ hiểu câu của app, không cần trợ lý AI.
- *Gợi ý chỗ ở cụ thể*: `khach_san[].cho_o` trong kết quả lịch = mỗi khu ngủ (đêm 1, 2…) → 4 chỗ ở gần nhất đúng hạng
  (2 km, mở rộng 4 / 8 km), từ `data_vn/toan_quoc/cho_o_overture.csv` (`xu_ly/loc_cho_o_overture.py`, Overture Maps –
  không có giá / hạng sao, hạng đoán theo tên). Hạng phòng nay hiểu từ câu ("khách sạn 4 sao", "ở homestay", "resort"),
  sửa được ở chip "🏨 Chỗ ở". `khach_san[].ds` (danh sách cũ): khách sạn có giá tham khảo (Đà Nẵng) giữ nguyên; khách
  sạn TripAdvisor chưa có giá chỉ hiện khi cách một khu ngủ ≤ 8 km (`goi_y_khach_san(gan=...)` – trước đây lịch Huế gợi
  ý resort Lăng Cô ~60 km); vùng không ngủ đêm nào (đi trong ngày / chỉ đi qua) → không gợi ý khách sạn.

## Công cụ mã nguồn mở thêm vào (22/11/2026)

Mỗi công cụ có kiểm thử trong `web/backend/kiem_thu_cong_cu_moi.py` (CSDL tạm, dịch vụ ngoài GIẢ) và kiểm thử giao diện
thật `web/kiem_thu_giao_dien.py` (Playwright + Edge cài sẵn, tự bật máy chủ tạm cổng 8011).

| Công cụ (giấy phép) | Chức năng trong app | Mã | Bật / cấu hình |
|---|---|---|---|
| slowapi (MIT) | Giới hạn tần suất: trợ lý AI theo phiên + trần chung/ngày (giữ hạn mức Groq), lập / sửa lịch theo phiên, đăng nhập / đăng ký / quên mật khẩu theo IP; lỗi 429 tiếng Việt | `backend/gioi_han.py` | luôn bật; `GIOI_HAN_CHAT`, `GIOI_HAN_CHAT_TOAN_APP`, `GIOI_HAN_LAP`, `GIOI_HAN_DANG_NHAP`… |
| driver.js (MIT) | Hướng dẫn nhanh lần đầu (trang chính, lịch); xem lại ở menu ⋯ Thêm | `frontend/src/huong_dan_nhanh.js` | luôn bật |
| Recharts (MIT) | Biểu đồ vé + đi lại theo ngày, đã chi theo ngày (so dự kiến); thanh phân đoạn chi phí (HTML) | `BieuDo.jsx`, `bieu_do_nhe.jsx` | luôn bật |
| holidays (MIT) | Ngày lễ chính thức + nghỉ bù → giá vé ngày lễ, cảnh báo dịp lễ / Tết | `lap_lich_vn.ngay_le_vn` | luôn bật |
| leaflet-locatecontrol, Leaflet.markercluster (MIT) | Nút vị trí của tôi; lớp "Chỗ ở quanh khu ngủ" gom nhóm (`/api/cho_o_quanh`) | `BanDo.jsx` | luôn bật |
| OSRM (BSD-2) / Valhalla (MIT) | Đường đi thật trên bản đồ (`/api/duong_di`, lưu đệm SQLite); xe máy + "15 phút đi bộ" khi có Valhalla | `backend/duong_di.py` | `OSRM_URL` (mặc định máy chủ công khai, `""` = tắt), `VALHALLA_URL` |
| dnd-kit (MIT) | Kéo thả bằng chuột, chạm giữ trên điện thoại, bàn phím | `LichTrinh.jsx` | luôn bật |
| yet-another-react-lightbox (MIT) | Xem ảnh địa điểm toàn màn hình, ghi tác giả / giấy phép | `HopAnh.jsx` | luôn bật |
| html-to-image (MIT), qrcode.react (ISC) | Ảnh lịch trình gửi Zalo / Facebook, mã QR link chia sẻ | `AnhLichTrinh.jsx` | luôn bật |
| FullCalendar 6 (MIT) | Dạng lịch tuần | `LichTuan.jsx` | luôn bật |
| i18next, react-i18next, i18next-cli (MIT) | Bộ dịch EN (`src/locales/en.json`); `npx i18next-cli status en` tìm chuỗi chưa dịch | `giao_dien.jsx`, `i18next.config.js` | luôn bật |
| TanStack Query (MIT) | Đệm + làm mới: thẻ Hôm nay, thời tiết, lịch mẫu, chi tiết địa điểm | `truy_van.js` | luôn bật |
| protomaps-leaflet, PMTiles (BSD-3) | Bản đồ ngoại tuyến theo vùng (`/ban_do_ngoai_tuyen/<vung>.pmtiles`) | `ban_do_ngoai_tuyen.js`, `xu_ly/tao_ban_do_ngoai_tuyen.py` | tạo tệp: `python xu_ly\tao_ban_do_ngoai_tuyen.py hue ...` (đã tạo Huế) |
| Open-Meteo (dữ liệu CC BY 4.0) | Dự báo dự phòng khi thiếu khóa / lỗi WeatherAPI (giữ lựa chọn "chỉ WeatherAPI" làm mặc định) | `ung_dung/thoi_tiet.py` | `THOI_TIET_DU_PHONG=open_meteo` |
| vietnamadminunits (MIT) | 34 tỉnh / thành từ 1/7/2025 (cả tên cũ) cho "Đi từ" | `xu_ly/tao_tinh_thanh_34.py` → `data_vn/toan_quoc/tinh_thanh_34.csv` | luôn bật |
| sse-starlette (BSD-3) | Trợ lý trả lời dần từng chữ (`/api/chat_dong`) | `main.py`, `tro_ly_ai.py` | luôn bật |
| Pydantic (thay instructor) | Kiểm tham số 11 công cụ của trợ lý, báo lỗi để mô hình tự sửa | `tro_ly_ai.kiem_tham_so` | luôn bật |
| pywebpush (MPL-2.0), APScheduler (MIT) | Nhắc chuyến đi qua thông báo đẩy (19:00 hôm trước; dự báo đổi) | `backend/thong_bao_day.py`, `NhacChuyenDi.jsx`, `public/sw.js` | khóa VAPID tự sinh; `VAPID_LIEN_HE` (liên hệ của người vận hành), `TAT_THONG_BAO_DAY=1` |
| Authlib (BSD-3) | Đăng nhập bằng Google (OpenID Connect) | `main.py`, `tai_khoan.dang_nhap_ngoai` | `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET` (URI chuyển hướng `/api/tk/google/goi_lai`) |
| SearXNG (AGPL), trafilatura (Apache-2.0) | Tra giá web không giới hạn lượt; trích câu có giá | `backend/tra_web.py` | `SEARXNG_URL` (xem `dich_vu_tu_chay/`) |
| underthesea (Apache-2.0) | Nhận ra địa danh app chưa có → nói rõ + gợi ý vùng gần nhất | `dich_vu.dia_danh_la` | luôn bật |
| Photon (Apache-2.0) | Gõ địa chỉ nơi xuất phát có gợi ý | `backend/tim_dia_chi.py` | `PHOTON_URL` (tự chạy) |
| PhoWhisper (BSD-3) + faster-whisper (MIT) | Nhận dạng giọng nói tiếng Việt trên máy chủ (âm thanh không gửi Google / Microsoft) | `backend/nhan_giong_noi.py` | `ASR_BAT=1` (tự tải `diepho/PhoWhisper-base-ct2` ~290 MB lần đầu) |
| Playwright (Apache-2.0) | Kiểm thử giao diện thật | `web/kiem_thu_giao_dien.py` | `python web\kiem_thu_giao_dien.py` |
| sentry-python (MIT) | Báo lỗi tự động (đã ẩn dữ liệu cá nhân) | `backend/giam_sat_loi.py` | `SENTRY_DSN` |

Dịch vụ tự chạy tuỳ chọn (SearXNG, Valhalla, OSRM, Photon): xem `web/dich_vu_tu_chay/README.md`.

## Tính năng tiện lợi thêm (22/11/2026 – tham khảo Wanderlog, Polarsteps, Roadtrippers, TripIt, AdventureLog)

Kiểm thử: `web/backend/kiem_thu_tinh_nang_moi.py` (CSDL tạm, thời tiết / tỷ giá / dịch vụ đẩy GIẢ) và các bước mới trong
`web/kiem_thu_giao_dien.py`.

| Tính năng | Người dùng thấy gì | Mã / API | Ghi chú |
|---|---|---|---|
| 📍 Gần tôi | Điểm tham quan, quán ăn (Michelin / báo chí + OSM), chỗ ở quanh vị trí hiện tại; đang mở / sắp đóng / nghỉ trưa; phút đi bộ; chỉ đường | `backend/gan_toi.py`, `POST /api/gan_toi`, `GanToi.jsx` | vị trí gửi bằng POST, **không lưu, không ghi nhật ký**; giới hạn 30 lần/phút |
| 🆘 Gửi vị trí của tôi | Lấy vị trí → chia sẻ / chép / SMS link Google Maps; số 113–115 | `GanToi.jsx` (`GuiViTri`) | chỉ chạy trong trình duyệt, không gửi máy chủ |
| 🛣️ Điểm dừng dọc đường | Ngày chuyển vùng / đi từ nhà / về nhà bằng đường bộ: ≤ 4 điểm ghé nổi tiếng trong hành lang 12 km | `gan_toi.diem_dung_doc_duong`, `ngay[].dung_chan`, `dung_chan_ve` | ước theo **đường thẳng** giữa hai vùng (ghi rõ); bỏ qua chặng máy bay / tàu |
| ⭐ Lập lịch từ yêu thích | Nút "Lập lịch từ các điểm này" ở từng vùng trong ❤️ Yêu thích → lịch hiện ở trang chính | `dich_vu.lap_tu_yeu_thich`, `POST /api/tk/yeu_thich/lap_lich` | điểm yêu thích = điểm bắt buộc; ~4 điểm/ngày; ngân sách tự ước tính |
| 📝 Nhật ký chuyến đi | Tab "Nhật ký" của chuyến đi: ghi chú theo ngày / điểm, cảm xúc, tải về .md | bảng `ghi_chu_lich`, `/api/tk/lich/{id}/ghi_chu`, `NhatKy.jsx` | chỉ chủ lịch; xóa lịch → xóa nhật ký; có trong "Tải dữ liệu của tôi" |
| 📊 Hành trình của tôi | Tab "Hành trình": số chuyến, ngày, điểm, vùng x/32, ~km, 3 miền, bản đồ nơi đã đến, 8 huy hiệu có tiến độ | `backend/hanh_trinh.py`, `GET /api/tk/hanh_trinh`, `HanhTrinh.jsx` | tính từ lịch đã lưu có ngày đã qua (ghi rõ); tùy chọn tính cả lịch sắp tới |
| 🌅 Bản tin buổi sáng | 06:30 mỗi ngày của chuyến đang đi: các điểm + giờ, chặng xe, dự báo | `thong_bao_day.ban_tin_sang` (APScheduler) | cần bật "Nhắc chuyến đi"; tối đa 1 lần/ngày/chuyến |
| ✅ Sẵn sàng cho chuyến đi | Thẻ chuyến sắp tới: đặt chỗ ở, vé chặng xa, hành lý x/y, chia sẻ + dự báo ngày đầu; bấm để mở đúng mục | `ti.san_sang`, `GET /api/tk/lich/{id}/san_sang` | tính từ dữ liệu người dùng đã nhập, không đoán |
| 💱 Quy đổi tiền tệ | Ô quy đổi VND ⇄ 9 ngoại tệ (chi phí lịch, sổ chi tiêu); giao diện EN hiện "≈ US$" cạnh tổng | `backend/ty_gia.py`, `GET /api/ty_gia`, `QuyDoiTien.jsx` | ExchangeRate-API bản mở (không khóa, ghi nguồn), lưu đệm 12 giờ; `TY_GIA_URL=""` để tắt |

### Đợt 3 (23/11/2026 – tham khảo Google Travel "best time to visit", Google Flights / Kayak Explore, Wanderlog trip map, Google Flights CO₂, Google Dịch phrasebook)

Kiểm thử: `web/backend/kiem_thu_dot3.py` (CSDL tạm, không WeatherAPI) + các bước mới trong `web/kiem_thu_giao_dien.py`.

| Tính năng | Người dùng thấy gì | Mã / API | Ghi chú |
|---|---|---|---|
| 🗓️ Tháng nào hợp đi | 12 cột lượng mưa TB, mỗi tháng ✅ hợp / ⚠️ lưu ý / ⛔ không hợp + lý do, °C trưa, 🎉 lễ dài; bảng số liệu | `backend/thoi_diem_di.py`, `GET /api/thang_nen_di?vung=`, `ThangNenDi.jsx` (Khám phá bước 2, đầu lịch) | khí hậu ERA5 2015–2024 (cùng dữ liệu bộ lập lịch); "không hợp" chỉ khi mưa bão / biển động – cùng cách nhìn đã đánh giá NDCG |
| 🚗 Cuối tuần đi đâu gần nhà | Chọn nơi ở (vùng / 34 tỉnh), số ngày, người, ngân sách → vùng trong vài giờ đường, ước tính cả chuyến, thời tiết tháng đi (+ dự báo khi sát ngày); "Lập lịch" | `thoi_diem_di.di_dau_gan`, `POST /api/di_dau_gan`, `DiDauGan.jsx` (trang chính) | ước lượng: đi lại khứ hồi, ở + ăn, vé 3 điểm nổi tiếng/ngày; chưa gồm taxi trong vùng |
| ☔ Nếu trời mưa | Ngày có điểm ngoài trời: ≤ 3 điểm trong nhà gần lịch, mở cửa hôm đó, nút ➕ thêm | `gan_toi.phuong_an_mua`, `ngay[].phuong_an_mua` | bảo tàng / chợ trong 10 km quanh các điểm của ngày |
| 🌅 Bình minh / hoàng hôn | Mỗi ngày: giờ mặt trời mọc / lặn, giờ vàng chụp ảnh | `backend/mat_troi.py`, `ngay[].mat_troi` | công thức NOAA tính tại chỗ; lệch sunrise-sunset.org < 1 phút |
| 🌱 Dấu chân carbon | Tổng kg CO₂e, mỗi người, phần đi lại xa / trong vùng; gợi ý xe khách thay máy bay (giảm %, thêm giờ) | `backend/carbon.py`, `lich.carbon` | hệ số UK DESNZ 2022 qua Our World in Data (ghi nguồn, nói rõ là ước lượng) |
| 🗺️ Bản đồ cả chuyến | Mọi điểm các ngày trên 1 bản đồ, số trên chấm = ngày, chọn 1 ngày để làm nổi | `BanDoChuyen.jsx` | không dựa vào màu để phân biệt ngày (an toàn mù màu) |
| 🗣️ Câu tiếng Việt thông dụng | 30 câu song ngữ theo tình huống, 🔊 đọc, 🔍 chữ to đưa người bán xem, đọc số tiền thành chữ | `CauGiaoTiep.jsx` (menu ⋯ Thêm) | giọng đọc của trình duyệt, ưu tiên giọng trên máy |
| 🤖 Trợ lý AI: 2 công cụ mới | "Tháng mấy đi Huế đẹp?", "Cuối tuần từ Hà Nội đi đâu?" → trả lời bằng dữ liệu trên | `tro_ly_ai.cc_thang_nen_di`, `cc_di_dau_gan` | kiểm tham số bằng Pydantic như 11 công cụ cũ |

### Đợt 4 (24/11/2026 – học theo AdventureLog, TREK, wanderer trên GitHub; TripIt, TravelSpend, WhenAvailable, Google Maps)

Kiểm thử: `web/backend/kiem_thu_dot4.py` (CSDL tạm, dịch vụ đẩy giả) + các bước mới trong `web/kiem_thu_giao_dien.py`.

| Tính năng | Người dùng thấy gì | Mã / API | Ghi chú |
|---|---|---|---|
| 🧭 Xuất GPX / KML | "⬇️ Tải về" → GPX (Organic Maps, OsmAnd – dẫn đường không mạng), KML (Google My Maps) | `backend/tep_ban_do.py`, `GET /api/xuat/gpx`, `/api/xuat/kml` | mỗi ngày 1 tuyến / thư mục; đường nối là đường thẳng (ghi rõ) |
| 📥 Nhập điểm từ Google My Maps / GPX | ❤️ Yêu thích → chọn tệp KML / KMZ / GPX → điểm khớp danh mục (≤ 300 m hoặc trùng tên) → lưu vào Yêu thích | `tep_ban_do.doc_diem`, `khop`, `POST /api/nhap_diem`, `POST /api/tk/yeu_thich/nhieu`, `NhapDiem.jsx` | đọc bằng **defusedxml** (chặn XML bomb / XXE); ≤ 2 MB, ≤ 500 điểm; tệp không lưu |
| 📥 Nhập đặt chỗ từ .ics | Tab Đặt chỗ → "Nhập từ tệp .ics" (email xác nhận vé / phòng) → bản nháp (loại, giờ VN, mã đặt chỗ) → chọn lưu | `backend/nhap_ics.py`, `POST /api/tk/lich/{id}/dat_cho/nhap_ics` | RFC 5545: nối dòng gấp, bỏ ký tự thoát, UTC → giờ VN; tệp không lưu |
| ⏰ Nhắc giờ đặt chỗ + 📅 thêm vào lịch điện thoại | Thông báo đẩy: chuyến bay 24 giờ (check-in) & 3 giờ trước; tàu / xe / tour 2 giờ; khách sạn trong ngày nhận phòng. Nút 📅 tải .ics có báo trước | `thong_bao_day.quet_dat_cho` (APScheduler 30 phút), `ChuyenDi.jsx` | mỗi mốc 1 lần; quét trễ thì chỉ gửi mốc gần nhất |
| 💸 Chi tiêu theo ngày + CSV | Sổ chi tiêu: dự kiến / đã chi / còn từng ngày, trung bình mỗi người mỗi ngày; thẻ Hôm nay "đã chi / dự kiến"; xuất CSV | `ti.so_chi_tieu` (`theo_ngay`) | dự kiến ngày = chi phí riêng của ngày + phần chia đều khoản chung |
| 🗳️ Bình chọn ngày đi | Chủ lịch đề xuất ≤ 6 ngày (tab Chia sẻ); bạn đồng hành mở link, nhập tên, bấm ✅ / ❌; ⭐ ngày nhiều người đi được nhất | bảng `ngay_de_xuat`, `phieu_ngay`; `/api/tk/lich/{id}/ngay_de_xuat`, `POST /api/chia_se/{ma}/binh_chon_ngay`, `BinhChonNgay.jsx` | không cần tài khoản; xóa lịch → xóa phiếu |
| ⚡ Đi ngay vài giờ | Trong "📍 Gần tôi": 2–6 giờ, đi bộ / xe → lộ trình các điểm đang mở + bữa ăn đúng giờ, chỉ đường từng chặng | `gan_toi.ke_hoach_ngay`, `POST /api/di_ngay` | chọn tham lam (nổi tiếng, gần, mở cửa kịp); vị trí không lưu |
| 🔤 Cỡ chữ & tương phản cao | Menu ⋯ Thêm → Cài đặt: A / A+ / A++, tương phản cao | `giao_dien.CaiTroNang` | nhớ trên trình duyệt |

### Trợ lý AI tra web thay giá tham khảo (23/11/2026)

Theo yêu cầu: trợ lý **lấy giá và thông tin mới trên web**, số của ứng dụng chỉ dùng dự phòng khi web không có (ghi rõ "ước
lượng của ứng dụng"). Kiểm thử: `web/backend/kiem_thu_tro_ly_web.py` (Tavily + mô hình giả).

| Thay đổi | Chi tiết | Mã |
|---|---|---|
| Web là nguồn chính | Hỏi giá vé → `tra_gia_web`; giá phòng, vé xe / tàu / máy bay, giờ mở cửa, lễ hội, quy định → công cụ mới `tim_web`. Trả lời kèm tên trang + ngày đăng, ưu tiên trang chính thức rồi trang mới | `tro_ly_ai.HE_THONG`, `cc_tim_web` |
| Lọc câu tìm | Bỏ email, số điện thoại, dãy số dài (CCCD / tài khoản), đường dẫn trước khi gửi Tavily | `tra_web.lam_sach_cau_tim` |
| Trích số tiền | Mỗi trang kèm các mức giá (200.000 đồng, 100k, 1,2 triệu…) + ngữ cảnh; thẻ "🌐 Trên web" hiện giá từng trang | `tra_web.trich_gia` |
| Trang mới, trang chính thức | Tavily `time_range=year` cho giá / lịch / giờ mở cửa; `.gov.vn` + `TRANG_CHINH_THUC` xếp trước | `tra_web._tim` |
| Lưu đệm xuống đĩa | Giá 72 giờ, thông tin khác 24 giờ, tối đa 400 câu tìm; khởi động lại không tốn lượt Tavily | `TRA_WEB_CACHE` |
| Nhanh hơn | Công cụ chỉ đọc (tra web, thời tiết, chi tiết…) trong cùng một lượt chạy **song song** | `tro_ly_ai._chay_cac_cong_cu` |

Lịch trình vẫn tính ngân sách bằng giá trong dữ liệu (có nguồn, quản trị viên cập nhật) – tra web cho từng điểm của mọi
lịch sẽ vượt hạn mức Tavily miễn phí (1.000 lượt/tháng) và chậm.

### Giao diện gọn + hỏi giá / lịch diễn qua trợ lý (23/11/2026)

| Thay đổi | Người dùng thấy gì | Mã |
|---|---|---|
| Dòng địa điểm gọn | Chỉ còn **💬 Hỏi giá** + **Chi tiết**; Giữ / Bỏ / Đổi / lên–xuống / sang ngày khác gom vào menu **⋯** | `LichTrinh.DiaDanh`, `hoiGia` |
| Hỏi giá từng điểm | Bấm 💬 → mở trợ lý, gửi sẵn câu "Giá vé … mới nhất trên web?" → `tra_gia_web`; thẻ điểm trong chat và trang chi tiết cũng có nút hỏi giá | `TroLyAI.TheDiem`, `ChiTietDiaDiem` |
| 🎭 Điểm biểu diễn | Rạp xiếc, nhà hát, múa rối, show (vd Rạp Xiếc Trung Ương, Nhà hát Lớn, Hoi An Memories) có nhãn "Theo suất diễn – giờ trong lịch là giờ mở cửa ước lượng" + nút **🎭 Lịch diễn**: hỏi trợ lý suất diễn **đúng ngày đi** và so với **khung giờ đã xếp** | `dich_vu.la_bieu_dien` (cờ `bieu_dien`), `hoiLichDien` |
| Công cụ `lich_dien` | Tra web "lịch diễn <tên> <vùng> tháng m/yyyy", trích giờ diễn (19h30, 9h, 20:00…) từng trang, đánh dấu trang có nhắc ngày đi; có khung giờ → suất nằm trong [bắt đầu − 30 phút, kết thúc] = khớp, không có thì nói rõ và khuyên xem trang chính thức. Thẻ 🌐 hiện 🎭 giờ diễn từng trang | `tra_web.lich_dien`, `trich_gio`, `tro_ly_ai.cc_lich_dien` |
| Bớt nút trùng | Bỏ 2 nút quảng bá ở trang chính (đã có ở thanh điều hướng), "Đi đâu gần nhà" thu gọn, menu ⋯ bỏ Quyền riêng tư / Điều khoản (đã có ở chân trang) | `TrangChu`, `DiDauGan`, `App` |
| Lịch hiện trước (khảo sát 23/11: trên điện thoại điểm đầu tiên ở màn hình thứ 5 → thứ 3) | "Ứng dụng hiểu là" còn 1 dòng + "Sửa lại" (nhãn chi tiết thu gọn); MỘT mục "Lưu ý cho chuyến đi" thu gọn gom cảnh báo, tháng nên đi, mức hợp sở thích; "Tôi đang đi chuyến này / Dạng lịch tuần / Bản đồ cả chuyến / Hướng dẫn dùng lịch" vào menu "⋯ Xem thêm"; giờ mặt trời + phương án mưa 1 dòng thu gọn; mỗi bữa 1 quán (+ "Quán khác"); gợi ý kéo thả ẩn sau "Đã hiểu"; điện thoại: danh sách điểm trước bản đồ | `MotCau`, `LichTrinh`, `styles.css` |
| Bớt chen ngang | Hướng dẫn nhanh: trang chính 3 bước (tự hiện 1 lần), phần lịch KHÔNG tự bật (mở từ menu ⋯); bỏ dải "e5 đang khởi động"; hỏi đồng ý ghi ẩn danh = dải nhỏ ở đáy, dưới hộp thoại và nút trợ lý; 3 câu mẫu thay 6; tay kéo ⠿ chỉ hiện khi rê chuột (máy có chuột) | `huong_dan_nhanh.js`, `App`, `TrangChu` |
| Chờ lập lịch rõ ràng | Khung tiến trình 4 bước (hiểu câu → chọn điểm → xếp giờ → chi phí) + số giây; các bước ước theo thời gian chờ (máy chủ trả kết quả một lần) | `MotCau.TienTrinhLap` |
| Thông báo dễ hiểu | Thiếu khóa Groq: người dùng thấy "Trợ lý AI đang tạm nghỉ – bạn vẫn lập lịch được…" (API vẫn trả thông báo kỹ thuật cho quản trị) | `TroLyAI.thanThien` |
| Gợi ý ghép vùng đúng lúc | Chỉ gợi ý ghép vùng lân cận khi vùng THIẾU điểm; vùng đủ điểm mà có ngày ít điểm (do tiền / quãng đường, vd Mỹ Sơn hết mức chi ngày) thì không gợi ý đi thêm vùng xa | `dich_vu.goi_y_ghep` |

| ➕ Thêm điểm xa / đắt | "Thêm Thác Bản Giốc" vào lịch Cao Bằng (86 km, taxi khứ hồi ~2,5 triệu > mức chi 1 ngày): trước báo "không xếp được"; nay lập lại **cho vượt ngân sách đúng bằng tiền tới điểm đó** (túi riêng, các ngày khác không bị cắt), giữ các điểm cũ, báo "Vượt ngân sách ~X" + gợi ý đi rẻ hơn; thẻ ngân sách đổi "Còn dư" → "Vượt ngân sách" (đỏ); ↩️ Hoàn tác về lịch cũ | `YeuCauVN.vuot_ngan_sach`, `tien_toi_diem`, `bao_vuot_ngan_sach` (lap_lich_vn), `dich_vu.hanh_dong` |
| Trợ lý thêm điểm đúng cách | "Thêm X" → gọi ngay `sua_lich`, không tra giá trước; hỏi "sao không có X" → giải thích theo thời gian / quãng đường / ngân sách ngày, không bao giờ nói do thiếu giá web | `tro_ly_ai.HE_THONG` (quy tắc 7) |
| ⚠️ Không xếp được → nói lý do | Thay câu chung "không đủ thời gian hoặc vượt ngân sách ngày" bằng lý do cụ thể từng ngày: tới nơi lúc mấy giờ / không đủ giờ trước giờ đóng cửa; đi về + tham quan không kịp trước giờ kết thúc ngày (ra sân bay); đi lại + vé ~X vượt mức chi còn lại của ngày Y; nghỉ thứ…; thời tiết / an toàn. Lịch có **một** thông báo cho mỗi điểm bạn yêu cầu mà không xếp được (gộp "ngày 1, 2: …") + gợi ý khắc phục; "thêm X" thất bại cũng báo "Lý do: …"; trợ lý nói đúng lý do, kể cả khi ngân sách không đủ chi phí cố định | `BoLapLichVN._ly_do_khong_xep`, `dich_vu.ly_do_khong_xep`, `ket_qua.khong_xep`, `tro_ly_ai.cc_lap_lich` |
| Tra web rỗng | Tavily rỗng với lọc 1 năm / câu có năm → tìm rộng hơn 1 lần (bỏ lọc thời gian + số năm, ghi chú "giá có thể đã cũ"); kết quả rỗng chỉ lưu đệm 1 giờ | `tra_web._tim` |

Lịch diễn lấy từ web nên có thể thiếu / cũ: trợ lý luôn ghi trang + ngày đăng và không tự đoán giờ diễn. Câu tìm chỉ chứa
tên nơi biểu diễn + vùng + tháng (không gửi thông tin cá nhân).

### Đợt 5 (25/11/2026 – học theo Polarsteps (ảnh + Travel Book), Wanderlog / Google Maps (ô tìm nhanh), Kayak (so sánh), app thuyết minh)

Kiểm thử: `web/backend/kiem_thu_dot5.py` (CSDL + thư mục ảnh tạm) + các bước mới trong `web/kiem_thu_giao_dien.py`.

| Tính năng | Người dùng thấy gì | Mã / API | Ghi chú |
|---|---|---|---|
| 🔎 Tìm nhanh toàn app | Nút 🔎 ở đầu trang, phím `/` hoặc Ctrl+K: gõ tên điểm / vùng (không dấu được) → mở chi tiết / chọn vùng; ↑ ↓ Enter | `dich_vu.tim_nhanh`, `GET /api/tim_nhanh`, `TimNhanh.jsx` | bỏ điểm đã bị loại; khớp mờ khi gõ sai nhẹ |
| ⚖️ So sánh vùng | 2–3 vùng cạnh nhau: thời tiết tháng chọn, mùa hợp, chi phí / người / ngày, phòng 3 sao, đi từ nơi ở, số điểm, nổi bật; ⭐ ô tốt nhất mỗi hàng | `thoi_diem_di.so_sanh_vung`, `GET /api/so_sanh_vung`, `SoSanhVung.jsx` | cùng đánh giá tháng với "Tháng nào hợp đi" |
| 📸 Ảnh trong nhật ký | Mỗi ghi chú ≤ 6 ảnh, xem phóng to, xóa | `backend/anh_nhat_ky.py`, `POST …/ghi_chu/{id}/anh`, `GET/DELETE /api/tk/anh_nhat_ky/{ma}` | Pillow mã hóa lại JPEG ≤ 1600 px, **bỏ EXIF / GPS**, chặn ảnh-bom; chỉ chủ lịch xem; xóa ghi chú / lịch / tài khoản → xóa tệp |
| 📖 Sổ kỷ niệm | Nhật ký → "Sổ kỷ niệm": bìa + số liệu, từng ngày (điểm, ghi chú, ảnh) → In / Lưu PDF | `SoKyNiem.jsx` | in bằng hộp in của trình duyệt |
| 🔊 Nghe giới thiệu | Trang chi tiết địa điểm: đọc đoạn giới thiệu (tiếng Anh nếu bài Wikipedia tiếng Anh) | `ChiTietDiaDiem.NutNghe` | giọng của trình duyệt, ưu tiên giọng trên máy |
| 📍 Tự nhận điểm đã tới | Chế độ "Tôi đang đi": bật → tới gần ≤ 120 m một điểm chưa đánh dấu thì hỏi "Đã đến?" | `LichTrinh.TuNhanDiem` | vị trí chỉ dùng trên máy, không gửi máy chủ |
| ✍️ Ghi chi tiêu bằng một câu | "bún bò 2 người 90k Lan trả", "khách sạn 1tr2 hôm qua" → xem trước → Enter lưu | `backend/chi_tieu_nhanh.py`, `POST /api/tk/lich/{id}/chi_tieu/nhanh` | chỉ dùng luật (không gọi AI); số không đơn vị hiểu là nghìn và báo rõ; phân biệt tên "Minh" với "mình" |

### Đợt 6 (27/11/2026 – phân tích hành vi cho quản trị, dùng dễ hơn cho khách)

Kiểm thử: `web/backend/kiem_thu_phan_tich_hanh_vi.py` (66 phép; nhật ký GIẢ LẬP biết trước đáp án + API thật trên CSDL tạm)
và bước 24 của `web/kiem_thu_giao_dien.py`.

| Tính năng | Người dùng thấy gì | Mã / API | Ghi chú |
|---|---|---|---|
| 🧭 Hành vi khách hàng (quản trị) | Thẻ mới trong trang Quản trị, chọn 7 / 30 / 90 ngày / toàn bộ: chỉ số chính (phiên, lịch, tỷ lệ chỉnh lịch, chốt, sao TB, quay lại, yêu cầu không lập được), **phễu sử dụng** 5 bước, phiên và lịch theo ngày, **bản đồ nhiệt giờ × thứ** + giờ cao điểm, vùng (lịch, tỷ lệ chốt, được chọn từ kết quả tìm), **hồ sơ chuyến đi** (số ngày, số người, ngân sách / người / ngày, sở thích, cách lập lịch, mức chi tiêu), **hiệu quả tìm kiếm** (tỷ lệ chọn, vị trí được chọn, MRR thực tế, câu tìm không ai chọn), hiểu câu (tỷ lệ sửa, phần hay bị sửa), trợ lý AI (công cụ hay dùng) | `backend/phan_tich_hanh_vi.py`, `GET /api/qt/hanh_vi?ngay=`, `QuanTriHanhVi.jsx` (nạp riêng) | chỉ phiên **đang** đồng ý ghi; số liệu gộp; câu tìm chỉ hiện khi ≥ 2 phiên cùng gõ; trợ lý AI chỉ ghi tên công cụ, không ghi nội dung câu hỏi |
| 💡 Chọn nhanh mức chi tiêu | Khám phá bước 3: 3 thẻ "Tiết kiệm / Vừa phải / Thoải mái" với số tiền gợi ý; bấm → điền ngân sách + hạng khách sạn + mức ăn | `dich_vu.uoc_tinh` → `muc`, `POST /api/uoc_tinh` | ngân sách = (ở + ăn của mức đó + vé TB vùng × 3 điểm / người / ngày + 400 nghìn đi lại / ngày) / 0,95, làm tròn 0,5 triệu; tự sửa ngân sách → bỏ chọn mức |
| 💡 Nhận định tự động · so với kỳ trước · lọc vùng · tải CSV (quản trị, 01/12/2026) | Đầu thẻ "Hành vi khách hàng": tối đa 7 nhận định bằng lời (⚠️ cần chú ý / ✅ tích cực / ℹ️ thông tin) kèm nút mở đúng thẻ cần xử lý (Chi phí vùng, Địa điểm, Chất lượng, Thông báo); mỗi ô chỉ số ghi ▲ / ▼ so với cùng số ngày liền trước; chọn vùng → chỉ xét phiên quan tâm vùng đó; "Tải báo cáo (CSV)" | `phan_tich_hanh_vi.nhan_dinh / loc_vung / bang_phang`, `GET /api/qt/hanh_vi?ngay=&vung=`, `GET /api/qt/xuat/hanh_vi?ngay=&vung=` | nhận định chỉ đưa ra khi ≥ 5 phiên / lượt (tránh kết luận từ 1–2 lần); lọc vùng chỉ tính vùng người dùng thật sự chọn / nhận lịch (không tính cả danh sách kết quả tìm); tải CSV ghi vào nhật ký quản trị |
| 💡 Mức chi tiêu khi câu chưa nêu tiền (01/12/2026) | Trang chính: "Đà Lạt 3 ngày 2 người" (chưa có ngân sách) → ngay dưới "Ứng dụng hiểu là" có 3 thẻ Tiết kiệm / Vừa phải / Thoải mái → bấm là lập lịch | `hieu.muc_goi_y` (`dich_vu.mot_cau` → `uoc_tinh`, tính cả đi lại liên tỉnh khi có nơi xuất phát), `SuaHieuCau.muc` | bấm được ghi là `chon_muc` (không tính là "sửa cách hiểu") |
| 🕘 Gần đây (01/12/2026) | Trang chính: "Gần đây:" 5 câu kể gần nhất; Khám phá: "Bạn đã tìm:" 5 câu tìm gần nhất; bấm là chạy lại; nút "Xóa lịch sử" | `gan_day.js` | **chỉ lưu trên trình duyệt** (localStorage), không gửi máy chủ; bỏ trùng, mới nhất trước |
| 🛟 Sửa nhanh khi ngân sách không đủ | Thay vì chỉ báo lỗi: nút "Tăng ngân sách lên X triệu", "Giữ X: khách sạn tiết kiệm", "Giữ X: rút còn N ngày" → bấm là lập lại ngay (cả trang Khám phá lẫn lịch lập bằng một câu) | `lap_lich_vn.goi_y_sua_ngan_sach` → `lich.goi_y_sua`; `LapLich.sua_nhanh`, `SuaHieuCau.sua_nhanh / muc_an` | mọi phương án đã kiểm tra vừa ngân sách trước khi hiện; lần bấm được ghi vào nhật ký (phân tích "sửa nhanh") |

### Đợt 7 (01/12/2026 – dùng mô hình gợi ý điểm tiếp theo đúng bài toán của nó + theo dõi mô hình khi dùng thật)

Mô hình gợi ý của app được train lại cho du khách tự túc (`train/huong1_hanh_vi/ban_app_tu_tuc.py`, `results/ghi_chu_han_che.md` mục 98). Kiểm thử: `web/backend/kiem_thu_dot7.py` (48 phép; CSDL tạm, giờ cố định, nhật ký GIẢ LẬP biết trước đáp án) và bước 25 của `web/kiem_thu_giao_dien.py`.

| Tính năng | Người dùng thấy gì | Mã / API | Ghi chú |
|---|---|---|---|
| 🧭 Đi tiếp đâu? | Trong "📍 Gần tôi": "Gợi ý điểm tiếp theo" → 5 nơi nên ghé tiếp từ chỗ đang đứng, mỗi nơi kèm lý do ("12 hành trình đi thẳng từ Văn Miếu tới đây"), đi bộ / xe mấy phút, giờ nên ở, trạng thái mở cửa, chỉ đường; "✓ Đã đến" → thêm vào "Hôm nay đã đến" và gợi ý lại | `gan_toi.di_tiep`, `POST /api/di_tiep`, `GanToi.DiTiep` | app tự nhận nơi đang đứng (≤ 250 m); có lịch sử → xếp bằng **mô hình gợi ý điểm tiếp theo** (bản app, du khách tự túc); chưa biết bạn vừa đi đâu → nổi tiếng + gần (nói rõ). Chỉ nơi hôm nay mở, tới nơi chờ ≤ 30 phút, còn đủ giờ tham quan. Vị trí gửi bằng POST, không lưu; "Hôm nay đã đến" **chỉ lưu trên trình duyệt**, tự xóa sang ngày mới |
| 🎨 Giao diện bớt "kiểu AI" | **Hệ thiết kế `web/DESIGN.md`** (đọc trước khi sửa giao diện): nền giấy bản đồ lạnh thay nền kem; phân cấp bằng đường kẻ mảnh, bỏ vệt gradient và bóng mờ trên mọi thẻ; khối ngân sách thành dải sổ sách (điện thoại: 3 dòng nhãn – số); thẻ lịch mẫu 1 cột ảnh bên trái trên điện thoại; đầu trang điện thoại 2 hàng; chữ trên nền xanh đạt tương phản cả chế độ tối; vùng chọn chữ / vòng focus / thanh cuộn theo màu app | `web/DESIGN.md`, `styles.css` (`:root`, token mới `--tren-chinh`), `main.jsx` | phông Be Vietnam Pro **tự lưu trong app** (`@fontsource/be-vietnam-pro` 5.3.0), không còn gọi Google Fonts → không lộ IP người dùng, PWA ngoại tuyến vẫn đúng phông. Skill `frontend-design` (Anthropic, Apache 2.0) cài ở `.claude/skills/`. Giữ nguyên tên class. |
| 🧩 Biểu tượng SVG thay emoji | Thanh điều hướng, nút, chip thời tiết, tiêu đề mục, dòng thời gian, biểu tượng nhóm địa điểm dùng **một bộ biểu tượng Lucide** cùng nét, theo màu chữ (đúng cả chế độ tối) thay cho emoji nhiều màu | `src/bieu_tuong.jsx` (`BT`, `bt()`, `boBieuTuong()`), `cong_cu/doi_bieu_tuong.cjs` (chuyển hàng loạt bằng cây cú pháp Babel) | `lucide-react` 1.73.0 (ISC). Giữ khóa dịch tiếng Anh (`bt()` tách emoji khỏi chuỗi đã dịch). Emoji là nội dung (cảm xúc nhật ký, ⭐ ô tốt nhất) giữ nguyên; còn emoji trong `title` / placeholder, hướng dẫn nhanh driver.js, ghim bản đồ – xem `web/DESIGN.md` |
| 🗺️ Phong cách du lịch: landing + mọi trang | **Trang chủ thành landing:** tiêu đề serif “Kể chuyến đi bằng một câu” + ô kể chuyến đi; **bưu thiếp** chuyến đi hợp nhất tháng này (ảnh Commons thật, ngân sách + thời tiết thật, “Lập lịch chuyến này”); dải điểm đến “Tháng N hợp đi đâu”; “Từ một câu tới chuyến đi” 3 chặng nối nét đứt như tuyến bản đồ. Tên địa danh và tiêu đề trang dùng phông sách hướng dẫn **Literata**. Trang thông tin thành bài đọc ≤ 68 ký tự / dòng. **Quản trị:** thanh bên 4 nhóm thay 15 tab 3 hàng, ô số liệu thành bảng kẻ mảnh, nhãn sự kiện tiếng Việt. “Chuyến đi của tôi” trống → nút “Lên kế hoạch chuyến mới” | `TrangChu.jsx` (`BuuThiep`, `LoTrinhMotCau`, `useLichMau`), `QuanTri.jsx` (`NHOM_MUC`, `TEN_SU_KIEN`), `styles.css` (mục “PHONG CACH DU LICH”), `web/DESIGN.md` (“Bố cục các trang”) | `@fontsource/literata` 5.3.0 (chỉ độ đậm 600, tự lưu trong app). Không thêm API: bưu thiếp dùng chung truy vấn lịch mẫu. Giữ nguyên tên class / vai trò tab mà kiểm thử dùng |
| 📖 Lịch trình kiểu sách hướng dẫn | **Bìa chuyến đi:** ảnh vùng + tên vùng chữ serif + ngày / người, dải sổ sách ngân sách bên dưới; **tiêu đề từng ngày** “Ngày 1, thứ tư 02/12”; **dòng thời gian thành tuyến đường** – số thứ tự nằm trên tuyến như trên bản đồ, bữa ăn / khách sạn là chấm nhỏ, tên điểm serif, ảnh lớn hơn | `LichTrinh.jsx` (`BiaLich`, `ngay-dau`), `dich_vu.anh_vung` (`tuyen[].anh`), `styles.css` (mục “LICH TRINH phong cach du lich”) | ảnh bìa = ảnh thẻ vùng ở Khám phá (lưu đệm theo vùng); lịch đã lưu trước đây không có ảnh → đầu lịch chữ như cũ; giữ nguyên class / kéo thả |
| 🧭 Khám phá kiểu du lịch | Thanh 4 bước thành **tuyến 4 chặng** nối nét đứt; bước 1 trên nền giấy (tiêu đề serif, “So sánh vùng” góc phải); thẻ vùng không khung, chip thành dòng chữ, bỏ “→”; **bước 2 có bìa vùng** (ảnh + tên serif); tên điểm serif; sửa lỗi biểu tượng tách dòng ở nhãn bước 3 | `KhamPha.jsx`, `thanh_phan.jsx` (`BiaVung`), `bieu_tuong.jsx` (`bt()` → `span.bt-chu`), `dich_vu.dia_diem_vung` → `anh_vung` | cùng ảnh vùng với thẻ vùng và bìa lịch trình (lưu đệm theo vùng) |
| 🧳 Chuyến đi của tôi + các trang còn lại | Thẻ lịch đã lưu có **ảnh vùng** + nhãn “Còn N ngày nữa / Đang đi / Đã đi”; bản xem lịch đã lưu và **trang chia sẻ có bìa** như trang lịch trình; tab tài khoản / chuyến đi thành thanh gạch chân một hàng; số liệu Hành trình thành bảng kẻ mảnh; huy hiệu, biểu tượng nhóm địa điểm, nút xóa ✕ / hiện mật khẩu, đánh dấu dòng AI đổi sang biểu tượng SVG (nút giữ nhãn `aria-label`; dòng AI có chữ ẩn “AI:” cho trình đọc màn hình) | `TrangTaiKhoan.jsx` (`trangThaiChuyen`), `thanh_phan.jsx` (`BiaChuyen`), `main.py` (`_them_anh_tuyen`, `/api/tk/lich` → `anh`) | đo trên trình duyệt: mọi trang chỉ còn ký tự chữ ✓ ⭐ và emoji cảm xúc của nhật ký (nội dung) |
| 🪟 Hộp thoại + khung trợ lý AI | **Mọi hộp thoại:** đầu hộp cố định (nút đóng luôn trong tầm tay khi cuộn), điện thoại thành **tấm trượt từ dưới lên** (Tìm nhanh trượt từ trên xuống, bàn phím không che kết quả), tab gạch chân. **Gần tôi:** vòng bán kính quanh “bạn ở đây”, danh sách kẻ mảnh tên serif, “Đi ngay vài giờ” thành **tuyến có giờ** như lịch trình, “Gửi vị trí” viền đỏ son. **Tìm nhanh:** ô biểu tượng + tên serif. **So sánh vùng:** ảnh + tên serif đầu cột, cột nhãn đứng yên khi cuộn ngang. **Đăng nhập:** nút hiện mật khẩu nằm trong ô. **Trợ lý AI:** bỏ gradient, lời trợ lý đặt thẳng trên nền giấy (không bong bóng), thẻ vùng không khung | `tai_khoan.jsx` (`HopThoai` thêm `lop`), `GanToi.jsx`, `TimNhanh.jsx`, `SoSanhVung.jsx`, `TroLyAI.jsx`, `styles.css` (mục “HOP THOAI + TRO LY AI”), `web/DESIGN.md` | **sửa lỗi:** mở So sánh vùng từ menu (chưa chọn vùng) thì ô “vùng thứ 3” chọn được nhưng không được tính (mảng vùng chỉ có 2 ô) |
| 📖 Sổ kỷ niệm + hướng dẫn nhanh | **Sổ kỷ niệm** thành sổ hành trình in được: bìa ảnh vùng + tên chuyến serif + một dòng số liệu (bỏ nền kem, nhãn viết hoa, hàng số to); mỗi ngày một chương, điểm đã ghé là tuyến có giờ như lịch trình; cảm xúc ở cột giờ; ghi nguồn ảnh bìa. **Hướng dẫn nhanh:** tiến trình là tuyến chấm nối nét đứt, biểu tượng trong lời hướng dẫn là đúng SVG app đang hiện, nút không mũi tên, bước 1 làm sáng cả khung nhập. Nút “Hoàn tác”, “Đăng xuất” đổi ↩️ sang biểu tượng SVG | `SoKyNiem.jsx`, `huong_dan_nhanh.js` (`veTuyen`, `coBieuTuong`), `styles.css`, `web/DESIGN.md` | **sửa lỗi:** quy tắc in lịch trình (`body * { visibility: hidden }`) ẩn cả sổ → “In / Lưu PDF” của Sổ kỷ niệm luôn ra **trang trắng**; nay PDF đủ trang và ảnh |
| ✂️ Hết emoji làm biểu tượng | `bt()` đổi emoji **ở cả giữa câu** (“bấm “💾 Lưu vào tài khoản””), `boBieuTuong()` bỏ emoji ở mọi vị trí cho `title` / `placeholder` / `<option>`; **tay kéo ⠿ thành biểu tượng lưới chấm** (GripVertical); dạng lịch tuần vẽ biểu tượng qua `eventContent`; mô tả thời tiết máy chủ gửi (“☁️ nhiều mây”), nút ✕ có nhãn, ☑/☐ việc chuẩn bị, nút đổi giao diện, tim đặc / tim nét (đã lưu / yêu thích) đổi sang SVG | `bieu_tuong.jsx` (`tach`, 13 biểu tượng mới), `cong_cu/doi_bieu_tuong.cjs` (+ khối Braille, chuỗi ZWJ), 27 tệp `src/` | đo trên trình duyệt 49 màn hình (trang, hộp thoại, menu, tab chuyến đi, Sổ kỷ niệm, 15 mục quản trị): **0 emoji làm biểu tượng**; giữ ký tự chữ (✓ ⭐ → ⋯ ©) và cảm xúc nhật ký |
| 📱 Giao diện điện thoại | **Thanh điều hướng ở đáy** 5 mục (Kế hoạch · Khám phá · Chuyến đi · Thêm · Tìm), “Thêm” là tấm trượt lên; **đầu trang một hàng, không dính** (trước: 2 hàng dính 115px, thanh tab bị cắt “Chuyến đi của t…”, mục Thêm ra ngoài màn hình); **thanh chọn ngày của lịch dính ở đỉnh** khi cuộn; vùng chạm ≥ 40–44px trên màn hình cảm ứng (nút, chip, tab, mục menu, ô đánh dấu 20px, nút ✕); chữ ≥ 12px; bảng “Tháng nên đi” cuộn trong khung | `App.jsx` (nhãn dài / ngắn), `styles.css` (mục “DIEN THOAI”), `web/DESIGN.md` (“Điện thoại”) | đo 21 màn hình ở 390px: không trang nào cuộn ngang; vùng chạm nhỏ giảm (lịch trình 94 → 47, trang chủ 34 → 12, quản trị 41 → 6; phần còn lại là cột tháng của biểu đồ, ô trong nhãn bấm được). **Sửa lỗi có sẵn:** quy tắc `.the-chinh button` (≤ 860px) làm chữ mục menu “Thêm” nhỏ 0.8rem và mất viền nút EN / giao diện |
| 🪧 Nhận diện “cột cây số” + bỏ khung mẫu AI | Soát lại toàn app theo skill `frontend-design` (kho `anthropics/skills`; đã đọc cả `theme-factory`, `canvas-design`, `web-artifacts-builder`, `webapp-testing`). **Logo cột cây số** (thân trắng, đầu son, chữ Đ) thay la bàn chung chung, dùng cho đầu trang, favicon, biểu tượng PWA; **cột mốc nhỏ trên đường tuyến** ở mỗi chặng di chuyển của lịch trình. **Bỏ chuỗi nối “·”** trên mọi trang người dùng và hộp thoại (trước: 32 ở lịch trình, 20 ở Khám phá…) → câu nối dấu phẩy hoặc dữ kiện sau biểu tượng (🎟 giá vé, ⏱ thời lượng, 🚶 phút đi bộ); **bỏ biểu tượng đầu 26 tiêu đề** | `thanh_phan.jsx` (`LogoCot`), `LichTrinh.jsx` (`.chan-xe`), 20+ tệp `src/`, `public/icon-*.png`, `manifest.webmanifest` (bỏ nền kem `#faf7f2`), `web/DESIGN.md` (“Nhận diện”, nguyên tắc 6–7) | đo trên trình duyệt: 0 chuỗi “·” và 0 tiêu đề có biểu tượng ở trang người dùng (trang quản trị giữ “·” vì là công cụ). Không dùng chủ đề dựng sẵn của `theme-factory` (“Botanical Garden” = nền kem + đất nung, đúng dấu hiệu AI) hay shadcn/ui |
| 🚏 Hướng B “Biển chỉ đường” (chọn 02/12/2026) | Người dùng chọn hướng B trong 3 hướng dựng trên khung vẽ (A Cột mốc / B Biển chỉ đường / C Bản đồ địa hình). Màu biển chỉ dẫn quốc lộ (xanh `#0A4C99`, viền trắng trong lòng biển, vàng vạch đường, nền bê tông); chữ hẹp **Barlow Condensed** cho tiêu đề / địa danh / giờ / tiền (Be Vietnam Pro cho câu chữ); **logo tấm biển**; ô kể chuyến đi nằm trong tấm biển, **biển chỉ dẫn** 3 nơi hợp tháng này (một mũi tên đi thẳng chung); lịch trình là **mặt đường có vạch giữa** + cột cây số + chấm vàng bữa ăn; tab ngày như biển nhỏ; chế độ tối riêng | `styles.css` (token + mục “HUONG B”), `thanh_phan.jsx` (`LogoBien`), `TrangChu.jsx` (`BienChiDan`), `main.jsx`, `public/icon-*.png`, `index.html`, `manifest.webmanifest`, `BanDo.jsx`, `AnhLichTrinh.jsx`, `web/DESIGN.md` | `@fontsource/barlow-condensed` 5.3.0 (tự lưu trong app); bỏ Literata khỏi gói tải. Sửa luôn màu cũ còn sót: đường đi trên bản đồ `#0f766e`, ảnh lịch trình xuất PNG còn nền kem `#faf7f2`. **Sửa lỗi ngẫu nhiên của bản đồ** (`_leaflet_pos`, lộ ra 1/3 lần chạy kiểm thử): `BanDo.jsx` hẹn `invalidateSize` 50 ms mà không huỷ khi gỡ bản đồ + `fitBounds` có hiệu ứng khi đổi ngày → nay huỷ hẹn giờ, không hiệu ứng |
| 🤖 Trợ lý AI: tiết kiệm token, nút Dừng, đánh giá, bộ câu hỏi đánh giá | **Đếm token thật** Groq trả về (cả khi trả lời dần; bị ngắt giữa chừng thì ước lượng) theo giờ → trang quản trị có mục “Trợ lý AI”: token 24 giờ qua / hạn mức 200.000, câu hỏi hôm nay, token trung bình mỗi câu, số công cụ gửi mỗi lượt, token tiết kiệm nhờ bộ nhớ, tỷ lệ hữu ích + lý do “chưa đúng”. **Chỉ gửi công cụ liên quan:** từ khóa trong câu → nhóm công cụ (+ nhóm của câu hỏi trước, luôn kèm `tim_web`); không khớp nhóm nào → gửi cả 15; mô hình gọi công cụ ngoài nhóm → Groq báo lỗi → tự gửi lại cả 15. **Bộ nhớ câu trả lời:** câu hỏi chung đầu cuộc trò chuyện giống hệt câu đã trả lời trong ngày → trả lời ngay, không gọi Groq (thời tiết 1 giờ, tra web 6 giờ, còn lại 12 giờ; không nhớ câu lập / sửa lịch, câu có thông tin cá nhân, câu có số chưa đối chiếu); giao diện ghi “Đã tra lúc 14:05”. **Lịch sử gọn:** 8 tin (trước 12), tin cũ cắt 500 ký tự. **Khung chat:** nút Gửi thành nút **Dừng** khi đang trả lời (ngắt luồng, máy chủ không gọi thêm mô hình, giữ phần đã viết); nút **hữu ích / chưa đúng** (+ 4 lý do); **đã đăng nhập → hội thoại lưu trên trình duyệt theo tài khoản** (mở tab mới vẫn còn, 30 ngày, đăng xuất là xóa). Bỏ nốt chuỗi “·” trong thẻ gợi ý của trợ lý | `tro_ly_ai.py` (`chon_cong_cu`, `NHOM_CONG_CU`, `_dem_token`, `TroLy._tu_bo_nho`), `tro_ly_so_lieu.py` (mới), `main.py` (`/api/chat_danh_gia`, `qt_tong_quan`), `TroLyAI.jsx` (`DanhGia`, `dung`, `khoaNd`), `api.js`, `QuanTri.jsx` (`TroLyQt`), `TrangThongTin.jsx`, `danh_gia_tro_ly.py` (mới) | kiểm thử: `kiem_thu_tro_ly_ai.py` phần 12 (83/83, mô hình + `requests` giả, không gọi Groq), bước 26 của `kiem_thu_giao_dien.py` (luồng trả lời giả qua Playwright). Bộ 32 câu ngoại tuyến: đủ công cụ 32/32, gửi trung bình 5,4 / 15 công cụ (định nghĩa công cụ giảm ~62%); từ khóa chỉnh trên chính bộ này nên số thật cần chạy `--that`. Bộ phát hiện số không nguồn bắt 3/5 số bịa – bỏ sót dạng “150k”, “1,2 triệu” |
| 🤖 Mô hình gợi ý (quản trị) | Thẻ "Hành vi khách hàng" → mục mới: bản mô hình đang dùng, dữ liệu học, đánh giá ngoại tuyến, bản trước + nơi sao lưu; cảnh báo khi tệp mô hình mới hơn bản máy chủ đang chạy (cần khởi động lại). Bảng **phản ứng của người dùng thật theo phiên bản**: tỷ lệ điểm bị bỏ / đổi, lịch có bỏ / đổi, chốt, sao TB, lượt "Đi tiếp đâu?" có chọn, MRR thực tế; nhận định tự động khi 2 bản đều ≥ 5 lịch; có trong CSV | `mo_hinh_hanh_vi_toan_quoc.thong_tin_ban_app`, `phan_tich_hanh_vi.theo_mo_hinh`, `GET /api/qt/hanh_vi` → `mo_hinh`, `QuanTriHanhVi.MoHinhGoiY` | phiên bản = ngày train, ghi kèm `hien_lich_trinh` và `hien_di_tiep`; chỉ phiên đang đồng ý ghi; ghi rõ đây là **so sánh trước / sau, chưa phải thử nghiệm ngẫu nhiên**. "Đi tiếp đâu?" chỉ ghi hạng gợi ý được chọn (`chon_di_tiep`), **không ghi vị trí, không ghi tên nơi** |

## Chạy khi phát triển (2 cửa sổ, từ thư mục tripbuilder)

```
# 1. backend (cổng 8000, nạp mô hình khoảng 15–30 giây) – TỰ BẬT máy chủ hiểu nghĩa câu e5 nếu có venv_sthgcn
cd web\backend && ..\..\.venv\Scripts\python.exe -m uvicorn main:app --port 8000
# 2. frontend (cổng 5173, tự chuyển /api sang backend)
cd web\frontend && npm run dev
```

Mở http://localhost:5173.

Trong khoảng 30 giây mô hình e5 đang nạp (hoặc khi máy không có môi trường PyTorch), tìm kiếm dùng **mô hình chưng cất chạy
CPU** (`models/tim_kiem_chung_cat.joblib`, `train/huong2_cosine/chung_cat_tim_kiem.py`). Câu gõ không dấu luôn dùng mô hình
này vì nó tốt hơn e5 với chữ không dấu (chọn trên val – `results/tim_kiem_chung_cat.md`).

## Chạy bản đóng gói (một cổng)

```
cd web\frontend && npm run build          # tạo web/frontend/dist
cd web\backend && ..\..\.venv\Scripts\python.exe -m uvicorn main:app --port 8000
```

Mở http://localhost:8000 – backend phục vụ luôn giao diện đã build.

## API chính

| Route | Việc |
|---|---|
| `GET /api/trang_thai` | Mô hình đã nạp xong chưa |
| `GET /api/khoi_tao` | Danh sách vùng, chủ đề, câu mẫu, hạng khách sạn … |
| `POST /api/tim` | Tìm nơi đi theo câu mô tả (mô-đun so khớp câu) |
| `POST /api/goi_y_vung` | Kệ gợi ý vùng theo tháng, kiểu chuyến đi, sở thích, nơi đã xem |
| `POST /api/dia_diem_vung` | Kệ gợi ý địa điểm trong vùng (người đến đây cũng đi, khớp câu, sở thích, phổ biến) |
| `POST /api/chon_diem` | Ghi nhận chọn / bỏ chọn một điểm (cập nhật hồ sơ sở thích) |
| `POST /api/uoc_tinh` | Ước tính chi phí ở + ăn tối thiểu |
| `POST /api/lap_lich` | Lập lịch trình (không vượt ngân sách) |
| `POST /api/mot_cau` | Hiểu một câu yêu cầu và lập lịch |
| `POST /api/hanh_dong` | Thích / Đổi / Không thích / Thêm điểm → lập lại lịch tối thiểu |
| `POST /api/chot` | Chốt lịch, chấm sao |
| `GET /api/xuat/{ics,md}` | Tải lịch .ics hoặc bản văn bản |
| `POST /api/chat` | Trợ lý AI: câu hỏi + lịch sử ngắn → câu trả lời + thẻ (vùng, địa điểm, chi phí, thời tiết, lịch) |
| `POST /api/chat_danh_gia` | Nút hữu ích / chưa đúng dưới câu trả lời của trợ lý (`{tot, ly_do, cong_cu}`) – chỉ cộng đếm theo ngày |
| `GET /api/thoi_tiet/{vung}` | Thời tiết hiện tại + mưa 3 giờ tới (WeatherAPI.com) |
| `GET /api/lich_hien_tai` | Lịch đang xem của phiên (giữ lịch khi tải lại trang) |
| `POST /api/hoan_tac` | Hoàn tác lần sửa lịch gần nhất (tối đa 10 bước) |
| `POST /api/sap_xep` | Kéo thả: đổi ngày / thứ tự các điểm đang có → lập lại giờ, đường đi, chi phí |
| `GET /api/hom_nay?ngay=` | Lịch của ngày hôm nay (lịch đang xem hoặc lịch đã lưu) |
| `GET /api/lich_mau?thang=` | Lịch mẫu hợp tháng – bấm là có |
| `POST /api/gan_toi` | Gần tôi: điểm / quán / chỗ ở quanh toạ độ (body), trạng thái mở cửa lúc này – không lưu vị trí |
| `GET /api/ty_gia` | Tỷ giá tham khảo VND → 9 ngoại tệ (ExchangeRate-API, lưu đệm 12 giờ) |
| `POST /api/tk/yeu_thich/lap_lich` | Lập lịch từ các điểm yêu thích của một vùng (cần đăng nhập) |
| `GET/POST /api/tk/lich/{id}/ghi_chu`, `DELETE …/ghi_chu/{id_gc}` | Nhật ký chuyến đi |
| `GET /api/tk/lich/{id}/san_sang` | Sẵn sàng cho chuyến đi: đếm ngược, việc cần làm, dự báo ngày đầu |
| `GET /api/tk/hanh_trinh?tat_ca=` | Hành trình của tôi: thống kê, 3 miền, huy hiệu, bản đồ nơi đã đến |
| `GET /api/thang_nen_di?vung=` | 12 tháng của một vùng: khí hậu thật + ngày lễ → hợp / lưu ý / không hợp |
| `POST /api/di_dau_gan` | Vùng đi ngắn ngày từ nơi ở: thời gian, chi phí ước tính, thời tiết tháng đi |
| `GET /api/xuat/{gpx,kml}` | Lịch đang xem ra GPX / KML cho bản đồ ngoại tuyến, Google My Maps |
| `POST /api/nhap_diem` | Tệp GPX / KML / KMZ → điểm khớp danh mục (tệp không lưu) |
| `POST /api/tk/lich/{id}/dat_cho/nhap_ics` | Tệp .ics → bản nháp đặt chỗ |
| `GET/PUT /api/tk/lich/{id}/ngay_de_xuat`, `POST /api/chia_se/{ma}/binh_chon_ngay` | Bình chọn ngày đi cho nhóm |
| `POST /api/di_ngay` | Kế hoạch vài giờ tới từ vị trí hiện tại |
| `GET /api/tim_nhanh?q=` | Tìm nhanh vùng + địa điểm toàn app |
| `GET /api/so_sanh_vung?vung=a,b,c&thang=&tu=` | So sánh 2–3 vùng |
| `POST /api/tk/lich/{id}/ghi_chu/{id_gc}/anh`, `GET/DELETE /api/tk/anh_nhat_ky/{ma}` | Ảnh nhật ký (đã bỏ EXIF / GPS) |
| `POST /api/tk/lich/{id}/chi_tieu/nhanh` | Ghi chi tiêu bằng một câu |

Mỗi trình duyệt tự tạo một mã phiên ngẫu nhiên (gửi qua header `X-Phien`); thao tác chỉ được ghi vào
`ung_dung/du_lieu_app/hanh_vi.db` khi người dùng tích ô đồng ý. Kệ địa điểm ghi cả **lượt hiện** (`hien_kham_pha`, kèm
hạng) để mô hình phản hồi có cả điểm bị bỏ qua; kệ "Được ghé nhiều nhất" có xác suất 25 % đặt một điểm **ngẫu nhiên**
ở ô cuối (nhãn "🎲 khám phá thêm", ghi `ngau_nhien` + `xac_suat`) để giảm thiên lệch hiển thị (`EPS_KHAM_PHA` trong
`backend/dich_vu.py`).

## Tài khoản và quản trị (11/2026)

CSDL riêng `ung_dung/du_lieu_app/tai_khoan.db` (biến môi trường `TAI_KHOAN_DB` để chạy thử) – tách khỏi `hanh_vi.db`.
Đăng nhập bằng cookie HttpOnly `tb_tk` (SameSite=Lax, 30 ngày; đặt `COOKIE_SECURE=1` khi chạy sau HTTPS).

```
# tạo quản trị viên đầu tiên (hoặc nâng quyền / đặt lại mật khẩu tài khoản có sẵn) – mật khẩu nhập ẩn
cd web\backend && ..\..\.venv\Scripts\python.exe tao_quan_tri.py admin@vidu.vn "Quản trị"
# kiểm thử 52 phép (CSDL tạm, không đụng dữ liệu thật; nạp mô hình ~1 phút)
cd web\backend && ..\..\.venv\Scripts\python.exe kiem_thu_tai_khoan.py
```

| Route | Việc |
|---|---|
| `POST /api/tk/dang_ky`, `/dang_nhap`, `/dang_xuat[?tat_ca=true]`, `GET /api/tk/toi` | Đăng ký / đăng nhập / đăng xuất |
| `PUT /api/tk/toi`, `POST /api/tk/doi_mat_khau`, `POST /api/tk/xoa`, `DELETE /api/tk/ho_so_so_thich` | Hồ sơ, mật khẩu, xóa tài khoản / hồ sơ sở thích |
| `GET/POST /api/tk/lich`, `GET/PATCH/DELETE /api/tk/lich/{id}`, `POST /api/tk/lich/{id}/mo` | Lịch đã lưu: lưu lịch đang xem (có `id` → ghi đè), xem, đổi tên, xóa, mở lại để sửa tiếp |
| `POST/GET /api/tk/bao_loi` | Báo sai giá / giờ / vị trí của địa điểm, xem phản hồi |
| `GET /api/qt/tong_quan`, `/api/qt/nhat_ky`, `/api/qt/xuat/{nguoi_dung,bao_loi,khao_sat}` | Quản trị: số liệu, nhật ký, xuất CSV |
| `GET/PATCH/DELETE /api/qt/nguoi_dung[/{id}]`, `POST .../{id}/dat_lai_mat_khau` | Quản lý người dùng |
| `GET/PATCH /api/qt/bao_loi[/{id}]` | Xử lý báo lỗi |
| `GET /api/qt/vung`, `GET/POST /api/qt/dia_diem`, `DELETE /api/qt/dia_diem/sua/{id}` | Sửa giá / giờ / thời lượng, ẩn / loại / hiện lại địa điểm – áp dụng ngay, hủy được |

## Tiện ích chuyến đi (tham khảo TripAdvisor, Wanderlog, Splitwise, PackPoint, TripIt)

| Route | Việc |
|---|---|
| `GET /api/dia_diem/{ma}` | Chi tiết địa điểm + tóm tắt đánh giá, liên quan, gần đây (không cần đăng nhập) |
| `POST/DELETE /api/dia_diem/{ma}/danh_gia`, `POST /api/dia_diem/{ma}/yeu_thich`, `GET /api/tk/yeu_thich` | Đánh giá sao + nhận xét; yêu thích |
| `POST /api/tk/lich/{id}/chia_se` (`{bat}`), `POST .../chia_se/doi`, `GET /api/chia_se/{ma}`, `POST /api/chia_se/{ma}/sao_chep` | Link chia sẻ chỉ xem (trang `/chia-se/<mã>`), thu hồi, chép vào tài khoản |
| `GET/POST /api/tk/lich/{id}/chi_tieu[?id=]`, `DELETE .../chi_tieu/{id_ct}`, `PUT .../thanh_vien` | Sổ chi tiêu, chia tiền nhóm |
| `GET/POST /api/tk/lich/{id}/hanh_ly`, `POST .../hanh_ly/goi_y`, `PATCH/DELETE .../hanh_ly/{id_hl}` | Danh sách hành lý gợi ý |
| `GET/POST /api/tk/lich/{id}/dat_cho[?id=]`, `DELETE .../dat_cho/{id_dc}`, `GET /api/tk/lich/{id}/tien_ich` | Đặt chỗ & ghi chú; tóm tắt + số khẩn cấp |
| `GET /api/qt/danh_gia`, `PATCH/DELETE /api/qt/danh_gia/{id}` | Kiểm duyệt đánh giá |

## Quên mật khẩu qua email

Tắt mặc định. Bật bằng tệp `ung_dung/du_lieu_app/cau_hinh_email.json` (hoặc biến môi trường cùng tên viết hoa):

```json
{"smtp_host": "smtp.gmail.com", "smtp_port": 587, "smtp_user": "ten@gmail.com", "smtp_pass": "<mật khẩu ứng dụng 16 ký tự>",
 "smtp_from": "Đi đâu đây <ten@gmail.com>", "app_url": "http://localhost:8000"}
```

Gmail: bật xác minh 2 bước → tạo “Mật khẩu ứng dụng”. Liên kết đặt lại hiệu lực 30 phút, dùng 1 lần, CSDL chỉ lưu bản băm;
trả lời giống nhau dù email có đăng ký hay không; tối đa 3 yêu cầu / giờ cho mỗi email và mỗi địa chỉ. Đặt lại xong → đăng
xuất mọi thiết bị. Route: `GET /api/tk/email_bat`, `POST /api/tk/quen_mat_khau`, `POST /api/tk/dat_lai_mat_khau`; trang
`/dat-lai-mat-khau/<token>`. Chưa cấu hình → giao diện hướng dẫn liên hệ quản trị viên (mật khẩu tạm như trước).
