# DESIGN.md – "Đi đâu đây" (TripBuilder)

Hệ thiết kế của giao diện web (`web/frontend`). Người và trợ lý AI sửa giao diện đọc tệp này **trước**. Mã nguồn của các
token nằm ở `:root` trong `web/frontend/src/styles.css`. Cập nhật lần cuối: 02/12/2026 (hướng B “Biển chỉ đường”).

## Sản phẩm

- **Là gì:** kể chuyến đi bằng một câu, nhận lịch trình từng ngày vừa ngân sách, rồi dùng nó khi đang đi.
- **Cho ai:** du khách Việt tự túc (gia đình, nhóm bạn, đi một mình), dùng trên điện thoại khi đang đi và trên máy tính
  khi lên kế hoạch.
- **Việc chính của giao diện:** đọc được lịch trình như một **lộ trình**: giờ, điểm, đường đi, tiền. Mọi thứ khác phục vụ
  việc đó.

## Nguyên tắc

1. **Lộ trình là trung tâm.** Thứ duy nhất được phép nổi bật là dòng thời gian của ngày:
   - cột giờ thẳng hàng;
   - điểm đánh số khớp với chấm trên bản đồ;
   - đường tuyến là **mặt đường nhựa có vạch giữa**.
   Mọi thứ quanh nó yên lặng.
2. **Phân cấp bằng đường kẻ mảnh và sắc nền, không bằng bóng đổ.** Bóng đổ chỉ cho lớp nổi thật: menu, hộp thoại, nút trợ
   lý nổi, thẻ đang kéo.
3. **Số liệu là dữ liệu.** Giờ và tiền dùng chữ số đều cột (`tabular-nums`). Ngân sách là một dòng sổ sách gọn, không
   phải ba ô "số to + nhãn nhỏ".
4. **Không trang trí vô nghĩa:**
   - không gradient làm nền khối;
   - không thẻ nhấc lên khi rê chuột;
   - không chuyển động tự chạy.
   Chuyển động chỉ để trả lời thao tác: mở, gập, xác nhận.
5. **Chữ Việt trước tiên.** Phông phải đủ dấu tiếng Việt. Câu chữ là lời của app: động từ rõ, viết hoa đầu câu, không
   quảng cáo.
6. **Thông tin viết thành câu, không nối bằng “·”.**
   - Mẩu ngắn (ngày, người, tiền) → câu nối dấu phẩy: “3 ngày, 2 người, khoảng 7 triệu”.
   - Dữ kiện có nghĩa riêng → đặt **sau biểu tượng** của nó, cách bằng khoảng trắng (`.du-kien`): “Di tích lịch sử  🎟 vé ~200.000 đ”, “Bảo tàng  ⏱ ~60 phút”.
   - Thông tin thừa (ngày đã có ở tiêu đề ngày) thì bỏ.
   - Trang quản trị (công cụ, bảng dày) được giữ “·”.
7. **Biểu tượng mang nghĩa, không trang trí.** Có ở nút, tab, mục thu gọn, dòng dữ kiện; **không** đứng đầu tiêu đề (h1–h4, tiêu đề hộp thoại).

## Nhận diện: biển chỉ đường (hướng B, chọn 02/12/2026)

- **Ý tưởng:** biển chỉ dẫn trên quốc lộ Việt Nam: nền xanh, **viền trắng trong lòng biển**, chữ trắng hẹp, mũi tên và cây số. Người Việt nào cũng đọc được ngay, và nó nói đúng việc của app: đi đâu, bao xa, bao nhiêu tiền. Ba hướng đã cân nhắc (Cột mốc / Biển chỉ đường / Bản đồ địa hình) nằm trên khung vẽ “Ba hướng thiết kế Đi đâu đây”.
- **Logo** (`LogoBien` trong `thanh_phan.jsx`): tấm biển nhỏ, mũi tên chéo + “Đi đâu đây” chữ hẹp. Biểu tượng PWA / favicon: tấm biển vuông viền trắng + mũi tên (`public/icon-*.png`, `apple-touch-icon.png`, SVG trong `index.html`; maskable thu vào vùng an toàn 80%).
- **Trang chủ:** ô kể chuyến đi nằm **trong một tấm biển** (`.tc-hop` khi chưa có hội thoại), nút gửi vàng; bên phải là **biển chỉ dẫn** 3 nơi hợp tháng này (`BienChiDan`): **một mũi tên “đi thẳng” chung** cho cả cột (như biển thật khi nhiều nơi cùng hướng – không vẽ mũi tên tùy ý vì sẽ thành thông tin sai), số bên phải là ngân sách cả chuyến.
- **Lịch trình:** đường tuyến = **mặt đường nhựa có vạch giữa đứt**; điểm = vòng xanh viền trắng (số khớp bản đồ); bữa ăn = chấm vàng; khách sạn = ô màu mực; chặng di chuyển = **cột cây số** đỏ trắng đứng trên mặt đường. Tab ngày = biển nhỏ (đang mở: nền xanh; còn lại: viền xanh).
- **Tấm biển chỉ dùng cho:** logo, ô kể chuyến đi, biển chỉ dẫn trang chủ. Không bọc thẻ / hộp thoại / nút thành biển – để biển còn là điểm nhấn.
- `--bien` (nền biển), `--tren-bien` (chữ, viền trắng), `--bien-phu` (chữ phụ trên biển), `--duong` (mặt đường), `--vach` (vạch giữa), `--son` (đầu cột cây số) – xem bảng màu.

## Màu

| Token | Sáng | Tối | Vai trò |
|---|---|---|---|
| `--nen` | `#eceff1` bê tông | `#11161a` | nền trang |
| `--mat` | `#ffffff` | `#1a2127` | mặt khối, thẻ |
| `--mat-2` | `#e2e7ea` | `#232c33` | sắc nền phụ (ô số, khung chờ) |
| `--chu` | `#1d252c` nhựa đường | `#e6ebee` | chữ chính |
| `--chu-phu` | `#55616b` | `#a2b1bc` | chữ phụ (≥ 4,5:1 trên nền) |
| `--vien` | `#cfd6db` | `#2e3942` | đường kẻ mảnh |
| `--chinh` | `#0a4c99` xanh biển chỉ dẫn | `#6ea8e8` | nút chính, liên kết, số thứ tự điểm, tab đang mở |
| `--chinh-dam` | `#083b78` | `#a7cbf3` | hover, chữ nhấn trên nền nhạt |
| `--chinh-nhat` | `#e1ebf6` | `#142a43` | sắc nền chọn / hộp thông tin |
| `--tren-chinh` | `#ffffff` | `#07182c` | chữ trên nền `--chinh` |
| `--bien` | `#0a4c99` | `#0d4a90` | nền tấm biển (luôn xanh đậm, chữ trắng – kể cả chế độ tối) |
| `--tren-bien` / `--bien-phu` | `#ffffff` / `#d6e4f5` | `#ffffff` / `#c9dcf2` | chữ, viền trắng / chữ phụ trên biển |
| `--duong` / `--vach` | `#3b444b` / `#ffffff` | `#48535b` / `#e6ebee` | mặt đường / vạch giữa của tuyến |
| `--vang` | `#f4b400` vàng vạch đường | `#f4c430` | mục đang mở (vạch dưới / trên), bữa ăn, nút gửi, vòng focus trên biển (chữ tối) |
| `--son` | `#c62f24` | `#e0533f` | **chỉ** đầu cột cây số |
| `--nhan` | `#b42318` | `#f08a72` | cảnh báo: vượt ngân sách, lỗi, đang ghi âm |
| `--nhan-nhat` | `#fbe6e3` | `#3a201b` | nền cảnh báo |

- Chip trạng thái (`chip-hop` xanh lá, `chip-mua` đỏ, `chip-xu` cam, `chip-tt` xám…) mang nghĩa cố định. Không dùng
  lại các màu đó cho việc khác.
- Không dùng màu làm tín hiệu duy nhất: trạng thái luôn kèm chữ hoặc biểu tượng.
- Vòng focus mặc định 2px `--chinh`; **trên tấm biển** đổi sang `--vang` (xanh trên xanh sẽ mất).

## Chữ

- **Hai họ phông, vai rõ ràng (từ 02/12/2026):**
  - **Barlow Condensed 500 / 600 / 700** (`--chu-dia-danh`, `@fontsource/barlow-condensed`, có dấu tiếng Việt): chữ hẹp như biển báo cho **tiêu đề (h1–h3), tên địa danh, giờ, số tiền, số thứ tự, nhãn thanh điều hướng**. Không giãn chữ âm.
  - **Be Vietnam Pro 400–700** (`@fontsource/be-vietnam-pro`, do người Việt thiết kế) cho câu chữ, mô tả, nút, nhãn nhỏ – nơi cần đọc dài.
  - Cả hai tự lưu trong app, không gọi Google Fonts. Literata (hướng cũ) đã bỏ khỏi gói tải.
- **Thang cỡ chữ:**
  - `h1` (Barlow 700) clamp tới ~4.5rem ở tấm biển trang chủ, dòng 0.98–1.02;
  - `h2` 1.5rem / 700; `h3` 1.28rem / 700; tên điểm trong lịch 1.45rem; giờ 1.32rem;
  - chữ thường 1rem / 1.55; `.nho` 0.86rem (điện thoại tối thiểu 12px).
- Dòng chữ dài ≤ 75 ký tự (đoạn giới thiệu `max-width` ~ 48ch).
- Không VIẾT HOA cho nhãn. Không đặt nhãn nhỏ phía trên mọi tiêu đề.

## Hình khối

- **Bo góc** (gọn như tấm biển; theo cấp độ):

  | Bo | Dùng cho |
  |---|---|
  | 6px (`--bo-nho`) | chip, ô số, nút nhỏ |
  | 8px | nút, chip chọn nhanh (`.vien-tron`), tab ngày |
  | 10px (`--bo`) | thẻ, khối, ô nhập trong biển |
  | 12px | hộp thoại |
  | 16–20px | tấm biển (logo 9px, biển chỉ dẫn 16px, ô kể chuyến đi 20px) |

- **Viền trong lòng biển:** `box-shadow: inset 0 0 0 8px var(--bien), inset 0 0 0 11px var(--tren-bien)` (không thêm phần tử).
- **Đường kẻ:** 1px `--vien`. Mặt đường lộ trình 12px `--duong` + vạch giữa 2px `--vach` đứt 10/10 (`.dong-thoi-gian::before/::after`, `isolation: isolate` để vạch nằm dưới mốc mà kéo thả vẫn nổi trên).
- **Bóng** (`--bong`, `--bong-noi`): chỉ cho lớp nổi.

## Bố cục các trang

- **Trang chủ = landing** (trạng thái chưa có hội thoại; có hội thoại thì về dạng trợ lý + lịch trình):
  - **Hero hai cột:** trái là **tấm biển** chứa tiêu đề “Kể chuyến đi bằng một câu” + ô kể chuyến đi + câu mẫu (chip viền trắng); phải là **biển chỉ dẫn** 3 nơi hợp nhất tháng này (cùng truy vấn lịch mẫu, bấm một nơi = lập lịch).
  - **Dải điểm đến** “Tháng N hợp đi đâu”: các nơi còn lại (từ nơi thứ 4), ảnh 4:3 + tên chữ hẹp, không khung thẻ; điện thoại 1 cột ảnh trái.
  - **“Từ một câu tới chuyến đi”:** 3 chặng đánh số (là trình tự thật) trên **mặt đường có vạch giữa**; điện thoại thành đường dọc.
  - “Cuối tuần đi đâu gần nhà” tách bằng đường kẻ mảnh, cùng lưới 1180px.
- **Lịch trình** (mọi nơi hiện lịch: trang chủ, Khám phá bước 4, lịch đã lưu, trang chia sẻ):
  - **Bìa chuyến đi:** dải ảnh vùng (cùng ảnh thẻ vùng ở Khám phá – máy chủ trả `tuyen[].anh`, bản 1600px) với tên vùng chữ hẹp lớn + ngày / người đè trên lớp tối dần (để đọc được, không trang trí), ghi nguồn ảnh góc trên. Bên dưới là dải sổ sách ngân sách. Ảnh lỗi hoặc lịch cũ chưa có ảnh → đầu lịch chữ như cũ. Đây là điểm nhấn duy nhất của trang.
  - **Tiêu đề từng ngày:** “Ngày 1, thứ tư 02/12” (chữ hẹp) + một dòng: số điểm, vé + đi lại, vùng. Tab ngày là biển nhỏ, **dính ở đỉnh** khi cuộn trên điện thoại.
  - **Dòng thời gian = mặt đường:** điểm tham quan không khung thẻ; số thứ tự nằm **trên mặt đường** (khớp chấm trên bản đồ); tên điểm chữ hẹp; giờ chữ hẹp xanh; ảnh 132×99. Bữa ăn = chấm vàng, khách sạn = ô màu mực, chặng = cột cây số. Thẻ đang kéo mới có nền + bóng.
- **Khám phá:**
  - **Thanh 4 bước = tuyến 4 chặng** nối nét đứt (cùng hình ảnh “Từ một câu tới chuyến đi”): chặng đang ở tô xanh biển, chặng xong có dấu ✓, chặng chưa tới viền nhạt; điện thoại chỉ còn 4 vòng tròn.
  - **Bước 1** trên nền trang (không khung): tiêu đề chữ hẹp, “So sánh vùng” ở góc phải, ô tìm, chủ đề.
  - **Thẻ vùng không khung:** ảnh bo 12px + tên chữ hẹp đè ảnh; chip thành các dòng chữ có biểu tượng; “Chọn nơi này” (không thêm “→”).
  - **Bước 2 có bìa vùng** (`BiaVung`, ảnh `anh_vung` – cùng ảnh thẻ vùng / bìa lịch trình) trên tiêu đề “Chọn nơi muốn ghé”; thẻ điểm giữ khung (cần cho trạng thái đã chọn), tên điểm chữ hẹp, chip thành dòng chữ.
- **Chuyến đi của tôi:**
  - Tab tài khoản và tab chuyến đi là **thanh gạch chân một hàng** (cuộn ngang trên điện thoại), không phải nhóm nút viên thuốc.
  - **Thẻ lịch đã lưu:** ảnh vùng + tên chuyến chữ hẹp + nhãn thời gian thật (“Còn N ngày nữa”, “Đi ngày mai”, “Đang đi”, “Đã đi”) tính từ ngày đi. Danh sách / bản xem / trang chia sẻ được máy chủ bổ sung `anh` cho cả lịch lưu từ trước (`_them_anh_tuyen`).
  - **Bản xem lịch đã lưu và trang chia sẻ** dùng cùng bìa (`BiaChuyen`) với trang lịch trình; tên ngày chữ hẹp.
  - **Hành trình:** ô số liệu thành bảng kẻ mảnh; huy hiệu là biểu tượng SVG (chưa đạt: nhạt, đạt: xanh biển).
  - **Yêu thích:** tên vùng nhóm chữ hẹp.
- **Hộp thoại** (`HopThoai` trong `tai_khoan.jsx`, mọi hộp dùng chung):
  - Đầu hộp cố định: tiêu đề chữ (không biểu tượng), nút đóng tròn 36px (44px trên màn hình cảm ứng). Chỉ phần thân cuộn, nên nút đóng luôn trong tầm tay.
  - Điện thoại: **tấm trượt từ dưới lên** (bo 2 góc trên, cao ≤ 92% màn hình). Riêng Tìm nhanh trượt từ trên xuống để bàn phím không che kết quả.
  - Tiêu đề hộp là h2 chữ hẹp, không biểu tượng; tên địa danh trong hộp cũng chữ hẹp.
  - Tab trong hộp là thanh gạch chân như “Chuyến đi của tôi”.
  - **Đăng nhập:** một dòng nói lợi ích (lưu lịch, mở lại trên điện thoại); “hoặc dùng email” nằm giữa 2 đường kẻ; nút hiện mật khẩu nằm trong ô.
  - **Gần tôi:**
    - màn đầu là vòng bán kính nét đứt quanh chấm “bạn ở đây” (điểm nhấn duy nhất của hộp);
    - kết quả là danh sách kẻ mảnh, tên chữ hẹp;
    - “Đi tiếp đâu?” đánh số theo hạng gợi ý;
    - “Rảnh vài giờ? Đi ngay” là **tuyến có giờ**, cùng hình ảnh dòng thời gian lịch trình (điểm = chấm đặc, bữa ăn = chấm rỗng);
    - “Gửi vị trí của tôi” viền đỏ (việc khẩn cấp), không tô nền.
  - **Tìm nhanh:** đặt cao, không nhảy khi kết quả hiện thêm. Ô tìm có kính lúp bên trong. Mỗi kết quả = ô biểu tượng + tên chữ hẹp + dòng phụ; vùng du lịch có ô biểu tượng nền xanh biển. Mẹo phím tắt ẩn trên máy không có chuột.
  - **So sánh vùng:**
    - đầu cột là ảnh vùng 4:3 + tên chữ hẹp;
    - bảng sổ sách mở (không khung), cột nhãn đứng yên khi cuộn ngang;
    - ô tốt nhất nền xanh nhạt + ⭐;
    - “Không hợp” có biểu tượng đỏ.
- **Trợ lý AI** (khung nổi; trang chủ dùng chung danh sách tin):
  - Nút nổi và đầu khung màu phẳng: không gradient, không nhấc lên khi rê chuột. Biểu tượng la bàn / tin nhắn, không dùng ✨.
  - **Lời trợ lý đặt thẳng trên nền giấy** như sách hướng dẫn, không bong bóng. Câu của người dùng là bong bóng xanh biển; lỗi là khối đỏ son nhạt.
  - Thẻ gợi ý vùng: ảnh bo 10px + tên chữ hẹp, không khung. Thẻ điểm / lịch: tên chữ hẹp.
  - “Thử hỏi” là một danh sách kẻ mảnh trong một khối (không 5 thẻ rời), nhãn viết thường.
  - Đang trả lời: nút Gửi **đổi chỗ** thành nút Dừng (tròn, màu nhựa đường `--chu`, rê chuột thành đỏ son), không thêm nút thứ ba. Câu đã dừng giữ phần đã viết + một dòng chữ phụ “Đã dừng theo yêu cầu của bạn.”
  - Đánh giá: hai nút biểu tượng 👍 / 👎 mờ (`--chu-phu`), không khung tới khi rê chuột, nằm dưới dòng “Đã tra”; 👎 mở hàng chip lý do. Bấm xong thay bằng một câu cảm ơn, không đếm số, không ngôi sao.
  - Thẻ gợi ý trong khung chat cũng theo nguyên tắc 6: “Huế, Di tích” và dữ kiện sau biểu tượng, không “·”.
- **Sổ kỷ niệm** (`SoKyNiem.jsx`, in / lưu PDF):
  - **Trang giấy luôn sáng** vì là bản in: màu cố định `--s-*` trong `.skn-trang`, không dùng token đổi theo chế độ tối. Khung quanh trang (nền, thanh công cụ) theo sáng / tối.
  - Bìa = ảnh vùng tràn lề (cùng ảnh bìa lịch trình) + tên chuyến chữ hẹp lớn + ngày đi + **một dòng** số liệu (“2 ngày · 10 điểm đã ghé · ~48 km · …”), không hàng số to. Ghi nguồn ảnh bìa ở chân sổ.
  - Mỗi ngày là một chương “Ngày 1, thứ năm 22/10” (chữ hẹp). Điểm đã ghé = **tuyến có giờ** như dòng thời gian lịch trình. Ghi chú: cảm xúc nằm ở cột giờ, tên điểm nhỏ phía trên, ảnh lưới 1–3 cột.
  - Khi in: chỉ in sổ (ẩn `#root` và thanh công cụ), ảnh bìa không tràn lề. Quy tắc in lịch trình `body * { visibility: hidden }` phải được bật lại cho `.so-ky-niem`.
- **Hướng dẫn nhanh** (driver.js, `huong_dan_nhanh.js`):
  - Hộp nổi theo màu app, bo 14px. Nút “Tiếp” nền xanh biển, “Trước” là nút chữ; không thêm mũi tên.
  - **Tiến trình = tuyến chấm nối nét đứt** (chặng đã qua đặc, chặng đang ở có quầng). Chữ “2/3” vẫn còn cho trình đọc màn hình.
  - Emoji trong lời hướng dẫn (➤ 🎤 💬 ↩️) đổi thành **đúng biểu tượng SVG app đang hiện**: vẽ `BT` vào nút tạm rồi lấy HTML, chữ được thoát HTML trước.
  - Bước “Kể chuyến đi” làm sáng cả khung nhập (ô chữ + micro + nút gửi), vì lời hướng dẫn nhắc cả hai nút.
- **Trang thông tin** (hướng dẫn, quyền riêng tư, điều khoản): bài đọc ≤ 760px, dòng ≤ 68 ký tự, mục tách bằng kẻ mảnh.
- **Quản trị:** công cụ vận hành → yên lặng, không trang trí du lịch. 15 mục gom 4 nhóm trên **thanh bên** (Theo dõi / Người dùng & phản hồi / Dữ liệu du lịch / Vận hành; điện thoại: một hàng cuộn ngang). Ô số liệu ghép thành **một bảng kẻ mảnh** thay cho các thẻ rời.
- **Trạng thái trống** mời hành động (vd “Chuyến đi của tôi” chưa có lịch → nút “Lên kế hoạch chuyến mới”).

## Điện thoại (≤ 640px)

- **Thanh điều hướng ở đáy** (tầm ngón cái), 5 mục biểu tượng + nhãn ngắn: Kế hoạch · Khám phá · Chuyến đi · Thêm · Tìm.
  - Mục đang mở: chữ xanh biển + **vạch vàng trên đỉnh mục** (máy tính: vạch vàng dưới chữ).
  - Nhãn ngắn là **một phần** của nhãn đầy đủ (“Kế hoạch” ⊂ “Lên kế hoạch”); nhãn đầy đủ vẫn nằm trong nút (ẩn bằng `clip`), nên trình đọc màn hình và điều khiển bằng giọng nói đều dùng được.
  - “Thêm” mở thành **tấm trượt lên** ngay trên thanh đáy.
- **Đầu trang một hàng** (logo + tài khoản), **không dính**: thanh đáy đã có điều hướng, nhường chỗ cho nội dung.
- **Không dùng `backdrop-filter`** trên đầu trang / thanh đáy ở điện thoại: nó biến phần tử thành khung chứa cho con `position: fixed` (thanh đáy và tấm “Thêm” sẽ nằm sai chỗ).
- Lớp nổi nằm **trên** thanh đáy (`--day` = 62px + vùng an toàn): nút trợ lý, thanh “Tiếp tục” ở Khám phá, dải “Đang …”. Thông báo ngắn ở **đỉnh** màn hình (bàn phím, thanh đáy không che).
- **Lịch trình:** thanh chọn ngày **dính ở đỉnh** khi cuộn (đổi ngày không phải cuộn ngược); nút ngày gọn một dòng.
- **Vùng chạm** trên màn hình cảm ứng (`pointer: coarse`): nút ≥ 44px, nút nhỏ / chip / tab ≥ 40px, mục menu ≥ 44px, ô đánh dấu 20px, nút ✕ / chữ ≥ 40px.
- Chữ tối thiểu 12px (ghi nguồn ảnh, chú thích, nhãn biểu đồ).
- Bảng rộng (vd “Tháng nên đi”) cuộn ngang **trong khung**, trang không bao giờ cuộn ngang.

## Thành phần

| Thành phần | Quy tắc |
|---|---|
| Nút chính `.nut-chinh` | nền `--chinh`, chữ `--tren-chinh`, không quầng sáng; hover đổi màu, không nhấc lên |
| Thẻ `.the` | nền `--mat`, viền mảnh, không bóng; hover đổi viền sang `--chinh` |
| Khối mở đầu `.hero`, `.tc-hop` | nền `--mat` phẳng, viền mảnh; tiêu đề tự gánh phần nổi bật |
| Tóm tắt lịch `.lich-tom-tat` | một dải sổ sách sáng: tên tuyến lớn bên trái; ngân sách / dự kiến / còn dư ngăn bằng kẻ dọc; thanh tiến độ mảnh |
| Dòng thời gian | cột giờ đều số; điểm `.dia-danh` có viền, không bóng; bữa ăn `.muc-an` chỉ là sắc nền `--mat-2`; đường nối pha xanh biển |
| Chip trong thẻ lịch mẫu | chữ màu theo nghĩa, không nền viên thuốc (tránh khối méo khi xuống dòng) |
| Tab ngày đang mở | nền `--chu`, chữ `--nen` (đúng cả chế độ tối) |

## Bề mặt trình duyệt

Phải theo bảng màu, không để mặc định:
- vùng chọn chữ (`::selection`);
- con trỏ nhập (`caret-color`);
- vòng focus (`:focus-visible` 2px `--chinh`);
- thanh cuộn (`scrollbar-color`);
- gạch chân liên kết (`text-underline-offset`).

## Không làm (dấu hiệu "giao diện AI")

- Nền kem ấm + phông serif tương phản cao + màu đất nung.
- Vệt gradient làm nền khối, chữ gradient, logo gradient.
- Thẻ bo tròn giống hệt nhau, cùng một bóng mờ, nhấc lên khi rê chuột; thẻ lồng thẻ.
- Khối "số to + nhãn nhỏ + thống kê" làm điểm nhấn.
- Nhãn VIẾT HOA giãn chữ phía trên tiêu đề; đánh số 01 / 02 / 03 khi nội dung không phải trình tự.
- Thanh màu một bên của khối bo tròn.
- Chuỗi thông tin nối bằng “·” (“3 ngày · 2 người · 7 triệu”) – khung mẫu xuất hiện bất kể chủ đề.
- Biểu tượng đứng đầu mọi tiêu đề mục.
- Logo / biểu tượng du lịch chung chung (la bàn, máy bay, ghim bản đồ) thay cho thứ riêng của chủ đề.
- Chủ đề màu dựng sẵn (vd `theme-factory`: “Botanical Garden” = nền kem + đất nung) và bộ thành phần `shadcn/ui` mặc định.

Nguồn tham chiếu: skill `frontend-design` trong kho `anthropics/skills` (quy trình kế hoạch → soát → làm → tự phê bình; 5 nhóm dấu hiệu). Các skill khác của kho (`theme-factory`, `web-artifacts-builder`, `canvas-design`, `webapp-testing`) đã đọc: chỉ dùng tinh thần “tinh chỉnh thay vì thêm” của `canvas-design` và cách kiểm thử Playwright của `webapp-testing`; không dùng chủ đề dựng sẵn hay shadcn/ui vì đó chính là kiểu đại trà.

## Biểu tượng

- **Một bộ duy nhất: Lucide** (`lucide-react` 1.73.0, giấy phép ISC), nét 1.9, cỡ theo chữ (`.bt` = 1.15em), màu theo
  chữ (`currentColor`).
  - Luôn có nhãn chữ đi kèm.
  - Biểu tượng `aria-hidden`.
- Dùng qua `src/bieu_tuong.jsx`, không import Lucide rải rác:

  | Cách dùng | Khi nào |
  |---|---|
  | `<BT e="📍" />` | biểu tượng theo emoji quen thuộc (bảng `BANG`) |
  | `bt(_t("🔎 Tìm"))` | chuỗi đã dịch có emoji (đầu câu **hoặc giữa câu**, vd “bấm “💾 Lưu vào tài khoản””) → **một** `span.bt-chu` (biểu tượng + chữ, không bị tách dòng trong nhãn dạng lưới); **giữ nguyên khóa dịch** |
  | `boBieuTuong(s)` | bỏ emoji **ở mọi vị trí** cho `title`, `aria-label`, `placeholder`, `<option>` (chỉ nhận chữ) |

- `Chip`, `Ke` (tiêu đề mục), `HopThoai` (tiêu đề hộp thoại), `Anh` (ảnh trống) tự đổi emoji đầu chuỗi. Chip thời tiết,
  mô tả thời tiết (“☁️ nhiều mây”) và biểu tượng nhóm địa điểm do máy chủ gửi cũng thành SVG mà không cần sửa backend
  (hiển thị qua `bt()` / `<BT>`).
- Chuỗi mà thư viện tự in (FullCalendar ở dạng lịch tuần, driver.js ở hướng dẫn nhanh) không nhận phần tử React → tiêu đề
  để chữ trơn, biểu tượng vẽ qua `eventContent` / HTML của `<BT>` (`huong_dan_nhanh.js`).
- **Tay kéo** ở dòng thời gian là biểu tượng `GripVertical` (khóa `⠿` trong `BANG`), chữ hướng dẫn nhắc “tay kéo ⠿” cũng
  hiện đúng biểu tượng đó.
- **Giữ là emoji / ký tự** (là nội dung, không phải biểu tượng):
  - cảm xúc trong nhật ký (😍 😊 …);
  - ⭐ đánh dấu ô tốt nhất;
  - chấm trạng thái mở cửa 🟢🟠🔴;
  - ký tự chữ → ✓ ✗ ★ ⋯ ▲ ▼ ↗ ©.
- Thêm biểu tượng mới: thêm vào `BANG` (khóa = emoji bỏ U+FE0F). Mã viết sẵn bằng emoji có thể chuyển hàng loạt bằng
  `node cong_cu/doi_bieu_tuong.cjs --ghi` (dựa trên cây cú pháp Babel, không đụng chuỗi / chú thích).

## Còn nợ

- Hết emoji làm biểu tượng (đo 01/12/2026 trên 49 màn hình: mọi trang, hộp thoại, menu, tab chuyến đi, Sổ kỷ niệm, 15 mục
  quản trị; cả chữ hiện và `title` / `placeholder` / `aria-label`). Chỉ còn ký tự chữ và cảm xúc nhật ký (nội dung).
- Ảnh lịch trình xuất PNG (`AnhLichTrinh.jsx`, html-to-image) và ghim khách sạn (Leaflet) dùng SVG nhúng.
