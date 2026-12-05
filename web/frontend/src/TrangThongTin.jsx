import { BT } from "./bieu_tuong.jsx";
import { useNhaAI } from "./nha_ai.js";
// TRANG THONG TIN: huong dan su dung + cau hoi thuong gap, chinh sach quyen rieng tu, dieu khoan su dung.
// Noi dung viet theo DUNG cach ung dung dang luu / xu ly du lieu (tai_khoan.py, ghi_hanh_vi.py, thoi_tiet.py) - sua ma
// nguon thi sua ca trang nay.

function Muc({ tieu_de, children }) {
  return (
    <section className="tt-muc">
      <h2>{tieu_de}</h2>
      {children}
    </section>
  );
}

function Hoi({ hoi, children }) {
  return (
    <details className="tt-hoi">
      <summary>{hoi}</summary>
      <div className="nho">{children}</div>
    </details>
  );
}

export function HuongDan({ onDen }) {
  const nha_ai = useNhaAI();
  return (
    <div className="trang-tt">
      <h1>Hướng dẫn sử dụng</h1>
      <p className="nho">Ứng dụng gợi ý nơi đi và tự lập lịch trình nhiều ngày cho 33 vùng du lịch Việt Nam, trong ngân sách
        của bạn, đúng giờ mở cửa và có tính thời tiết.</p>

      <Muc tieu_de="Bắt đầu nhanh – 2 cách lập lịch">
        <ol className="tt-buoc">
          <li><b><BT e="✨" /> Lên kế hoạch</b> (<a href="/" onClick={(e) => (e.preventDefault(), onDen("tro_ly"))}>mở</a>): gõ một
            câu tự nhiên, ví dụ “Hai vợ chồng đi Đà Lạt 3 ngày cuối tháng 12, 7 triệu, thích cà phê và thiên nhiên” – trợ lý
            lập lịch và hiện lịch đầy đủ ngay bên dưới (bấm “Hiểu chưa đúng? Sửa lại” nếu hiểu sai). Cũng hỏi được giá vé,
            khách sạn, thời tiết, hay “tháng 12 nên đi biển ở đâu?”. Bấm <b><BT e="🎤" /></b> để <b>nói thay vì gõ</b> (Chrome, Edge,
            Safari) – xem lại chữ rồi mới gửi.</li>
          <li><b>Lịch mẫu – bấm là có</b>: cuối trang chính có vài nơi hợp thời tiết tháng này kèm số ngày và ngân sách đã ước
            tính; bấm một thẻ là có lịch đầy đủ để sửa tiếp (không cần trợ lý AI).</li>
          <li><b><BT e="🔎" /> Khám phá</b> (<a href="/kham-pha" onClick={(e) => (e.preventDefault(), onDen("kham_pha"))}>mở</a>):
            tự chọn nơi đi theo mùa và sở thích → chọn điểm muốn ghé → nhập số ngày, số người, ngân sách → ứng dụng lập lịch.</li>
        </ol>
        <p className="nho">Ngôn ngữ, giao diện sáng / tối và tùy chọn ghi ẩn danh nằm trong menu <b>⋯ Thêm</b>. Lỡ
          <b> tải lại trang</b>? Lịch đang xem (cả các chỉnh sửa) tự hiện lại; nếu máy chủ vừa khởi động lại, bấm
          <b> “Lập lại”</b> ở thẻ “Lịch lần trước”.</p>
      </Muc>

      <Muc tieu_de="Chỉnh lịch trình">
        <ul>
          <li><b><BT e="👎" /></b> (không thích) một điểm → ứng dụng thay điểm khác và sắp lại giờ; <b><BT e="👍" /></b> để giữ; <b><BT e="🔁" /> Đổi</b> để xem lựa chọn.</li>
          <li><b><BT e="➕" /> Thêm điểm vào lịch</b> (cuối lịch), hoặc tìm theo tên – ứng dụng tự xếp giờ và giữ trong ngân sách.</li>
          <li><b><BT e="🛠" /> Chỉnh lịch & giải thích</b> → <b>Vì sao không có…?</b> cho biết lý do một điểm không vào lịch (đóng cửa, quá xa, vượt ngân sách…).</li>
          <li>Chọn <b>ngày bắt đầu thật</b> để có dự báo thời tiết (≤ 3 ngày tới), sự kiện âm lịch (đêm rằm phố cổ Hội
            An) và giá vé theo mùa / ngày lễ nếu có.</li>
          <li><b><BT e="✏" /> Chỉnh lịch bằng câu</b>: gõ “bỏ chợ đêm, thêm Bà Nà Hills”, “ngày 2 thong thả hơn”, “không đi chùa nữa”.
            Ứng dụng cho xem “App hiểu là…” trước, bạn bấm <b>Áp dụng</b> mới đổi; phần không hiểu được báo lại.</li>
          <li><b>Nói với trợ lý AI</b> để sửa lịch đang xem: “bỏ Đầm Chuồn”, “ngày 2 nhẹ thôi”, “quay lại như cũ”, “lưu lịch
            này” – lịch cập nhật ngay ở trang bạn đang xem.</li>
          <li><b><BT e="↕" /> Kéo thả</b>: giữ tay cầm <BT e="⠿" /> của một điểm rồi thả lên điểm khác để đổi thứ tự, hoặc thả lên tab <b>Ngày …</b>
            để chuyển sang ngày đó – trên điện thoại <b>chạm giữ</b> <BT e="⠿" /> rồi kéo; dùng bàn phím: Tab tới <BT e="⠿" />, Space, phím mũi tên,
            Space. Ô <b><BT e="↕" /> Chuyển…</b> vẫn có để chọn chính xác. Giờ, đường đi, chi phí tự tính lại; thứ tự không kịp giờ mở
            cửa thì ứng dụng giữ đúng ngày bạn chọn và tự sắp thứ tự.</li>
          <li><b><BT e="📅" /> Dạng lịch tuần</b>: xem cả chuyến trên lưới giờ như lịch điện thoại; bấm một điểm để mở ngày đó và chi
            tiết điểm.</li>
          <li><b><BT e="💰" /> Chi tiết chi phí</b>: thanh màu cho biết ở / ăn / vé / đi lại chiếm bao nhiêu ngân sách, biểu đồ vé + đi
            lại từng ngày (bấm “Xem dạng bảng” để xem số).</li>
          <li><b><BT e="↩" /> Hoàn tác</b>: quay lại trước lần sửa gần nhất (đổi / bỏ / thêm điểm, chỉnh bằng câu, kéo thả, lập lại hôm
            nay) – nhớ tối đa 10 bước.</li>
          <li><b><BT e="🏨" /> Gợi ý chỗ ở</b> (dưới chi phí): vài khách sạn / homestay gần khu bạn ngủ từng đêm, đúng hạng bạn chọn (gõ
            “khách sạn 4 sao”, “ở homestay” hoặc sửa mục <BT e="🏨" /> Chỗ ở), có đường link Google Maps để xem giá và đánh giá.</li>
        </ul>
      </Muc>

      <Muc tieu_de="Trong chuyến đi">
        <ul>
          <li><b>Thẻ “Hôm nay”</b> ở đầu trang chính (khi lịch đang xem hoặc lịch đã lưu có ngày hôm nay): việc “bây giờ” và
            “tiếp theo” theo giờ, nút <b><BT e="🧭" /> Chỉ đường tới …</b> (Google Maps, tính từ chỗ bạn đang đứng; tới giờ ăn thì chỉ
            đường tới quán gợi ý), thời tiết bây giờ và các điểm còn lại.</li>
          <li>Bấm <b><BT e="🧭" /> Tôi đang đi chuyến này</b>: xem thời tiết bây giờ, đánh dấu nơi đã đi, và khi <b>trễ giờ / trời
            mưa / hơi mệt</b> → ứng dụng lập lại phần còn lại của hôm nay từ chỗ bạn đang đứng.</li>
          <li><b><BT e="🖨" /> In / Lưu PDF</b> để mang theo khi không có mạng; <b><BT e="📅" /> Thêm vào lịch điện thoại</b> (tệp .ics) cho Google /
            Apple Calendar; <b><BT e="🖼" /> Ảnh lịch trình</b> (một ảnh gọn, có mã QR) để gửi Zalo / Facebook.</li>
          <li><b>Bản đồ ngày</b>: đường đi thật theo đường bộ (khi máy chủ bật dịch vụ đường đi), nút <b>Vị trí của tôi</b>,
            <b><BT e="🏨" /> Chỗ ở quanh khu ngủ</b> (gom nhóm khi nhiều), và <b><BT e="📥" /> Tải bản đồ ngoại tuyến</b> cho vùng có sẵn bản đồ –
            mất sóng vẫn xem được bản đồ.</li>
          <li><b><BT e="🔔" /> Nhắc chuyến đi</b> (Chuyến đi của tôi): bật trên điện thoại / máy tính để nhận thông báo 19:00 hôm trước
            ngày đi và khi dự báo thời tiết của chuyến sắp đi đổi – kể cả khi không mở ứng dụng.</li>
          <li><b><BT e="📍" /> Gần tôi</b> (trang chính, thẻ Hôm nay, menu ⋯ Thêm): điểm tham quan, quán ăn, chỗ ở quanh chỗ bạn đứng –
            <b>đang mở / sắp đóng / nghỉ trưa</b>, mấy phút đi bộ, chỉ đường. Trong cùng hộp có <b><BT e="🆘" /> Gửi vị trí của tôi</b>:
            chia sẻ / chép / nhắn SMS link vị trí cho người thân hoặc cứu hộ (kèm số 113, 114, 115).</li>
          <li><b><BT e="🛣" /> Điểm dừng dọc đường</b>: ngày chuyển vùng hoặc đi / về nhà bằng đường bộ có gợi ý tối đa 4 điểm nổi tiếng
            nằm gần đường (ước theo đường thẳng giữa hai vùng – xem bản đồ trước khi ghé).</li>
          <li><b><BT e="✅" /> Sẵn sàng cho chuyến đi</b>: thẻ chuyến sắp tới ở trang đầu đếm việc còn thiếu (đặt chỗ ở, vé chặng xa,
            hành lý) và dự báo ngày đầu; bấm một việc là mở đúng mục của chuyến.</li>
          <li><b><BT e="🌅" /> Bản tin buổi sáng</b>: đã bật “Nhắc chuyến đi” thì 6:30 mỗi ngày của chuyến đang đi nhận thông báo các
            điểm hôm nay, chặng xe và dự báo.</li>
          <li><b><BT e="📝" /> Nhật ký</b> (Chuyến đi của tôi → mở chuyến → tab Nhật ký): ghi chú theo ngày / điểm kèm cảm xúc, tải về
            tệp .md. <b><BT e="📊" /> Hành trình</b>: thống kê các chuyến đã đi, 3 miền, bản đồ nơi đã đến và huy hiệu.</li>
          <li><b>⭐ Lập lịch từ yêu thích</b>: trong <BT e="❤" /> Yêu thích, mỗi vùng có nút “Lập lịch từ các điểm này” – các điểm bạn
            lưu thành điểm bắt buộc của lịch mới.</li>
          <li><b><BT e="💱" /> Quy đổi tiền tệ</b>: trong “Chi tiết chi phí” và sổ chi tiêu (tỷ giá tham khảo); giao diện tiếng Anh hiện
            “≈ US$” cạnh tổng tiền.</li>
          <li><b><BT e="🗓" /> Tháng nào hợp đi</b> (Khám phá và đầu mỗi lịch): 12 tháng của vùng theo khí hậu thật 10 năm (mưa, nắng
            nóng, biển) kèm các dịp lễ đông khách. <b><BT e="🚗" /> Cuối tuần này đi đâu gần nhà?</b> (trang chính): chọn nơi bạn ở để
            xem các vùng trong vài giờ đường cùng chi phí ước tính.</li>
          <li>Mỗi ngày trong lịch có <b><BT e="🌅" /> giờ bình minh / hoàng hôn</b> và giờ vàng chụp ảnh; ngày có điểm ngoài trời có
            mục <b><BT e="☔" /> Nếu trời mưa</b> gợi ý điểm trong nhà gần đó. Phần chi phí có <b><BT e="🌱" /> dấu chân carbon</b> ước tính của
            chuyến; nút <b><BT e="🗺" /> Bản đồ cả chuyến</b> hiện mọi điểm của các ngày trên một bản đồ.</li>
          <li><b><BT e="🗣" /> Câu tiếng Việt thông dụng</b> (menu ⋯ Thêm) cho bạn bè nước ngoài: câu theo tình huống, đọc to, chữ to
            để đưa người bán xem, đọc số tiền thành chữ.</li>
          <li><b><BT e="⬇" /> Tải về → GPX / KML</b>: mở lịch trong Organic Maps, OsmAnd (dẫn đường khi không có mạng) hoặc Google My
            Maps. Ngược lại, ở <b><BT e="❤" /> Yêu thích</b> có thể <b>nhập tệp KML / KMZ / GPX</b> (vd danh sách từ Google My Maps) để
            lưu nhanh các điểm có trong app.</li>
          <li>Tab <b>Đặt chỗ</b>: <b>nhập từ tệp .ics</b> trong email xác nhận vé / phòng; nút <BT e="📅" /> thêm từng đặt chỗ vào lịch
            điện thoại có báo trước. Đã bật nhắc thì app báo trước giờ bay 24 giờ (check-in) và 3 giờ, tàu / xe / tour 2 giờ,
            khách sạn trong ngày nhận phòng.</li>
          <li>Sổ chi tiêu có bảng <b>theo ngày</b> (dự kiến / đã chi / còn) và nút <b>xuất CSV</b>; thẻ Hôm nay hiện số đã chi
            trong ngày. Tab <b>Chia sẻ</b>: <b><BT e="🗳" /> hỏi nhóm chọn ngày đi</b> – bạn đồng hành bình chọn qua link.</li>
          <li><b><BT e="⚡" /> Đi ngay</b> (trong <BT e="📍" /> Gần tôi): app xếp lộ trình 2–6 giờ tới từ chỗ bạn đứng, gồm điểm đang mở và bữa ăn
            đúng giờ. <b>Cỡ chữ / tương phản cao</b>: menu ⋯ Thêm → Cài đặt.</li>
          <li><b><BT e="🔎" /> Tìm nhanh</b>: nút <BT e="🔎" /> ở đầu trang hoặc phím <b>/</b> (Ctrl+K) – gõ tên điểm hay vùng để mở ngay.
            <b><BT e="⚖" /> So sánh vùng</b> (Khám phá, menu ⋯ Thêm): đặt 2–3 nơi cạnh nhau theo thời tiết, chi phí, thời gian đi.</li>
          <li><b>Nhật ký</b>: thêm <b><BT e="📸" /> ảnh</b> vào từng ghi chú và mở <b><BT e="📖" /> Sổ kỷ niệm</b> để in / lưu PDF cả chuyến.
            Trang chi tiết địa điểm có nút <b><BT e="🔊" /> Nghe giới thiệu</b>.</li>
          <li>Đang đi: bật <b><BT e="📍" /> Tự nhận ra khi tôi tới một điểm</b> để app hỏi đánh dấu đã đến. Sổ chi tiêu có ô
            <b><BT e="✍" /> Ghi nhanh bằng một câu</b> (vd “bún bò 90k Lan trả”).</li>
          <li><b><BT e="🧭" /> Hướng dẫn nhanh</b> (menu ⋯ Thêm): xem lại các bước chỉ dẫn lần đầu.</li>
          <li>Đăng nhập để <b>lưu lịch</b>, ghi <b>chi tiêu</b> và chia tiền nhóm, <b>danh sách hành lý</b>, <b>đặt chỗ</b>
            (vé máy bay, khách sạn), và <b>chia sẻ</b> lịch bằng đường link.</li>
          <li><b>Đi theo nhóm:</b> bật link chia sẻ và gửi cho bạn đồng hành – họ nhập tên và bấm <BT e="👍" /> / <BT e="👎" /> từng điểm (không
            cần tài khoản); bạn thấy tổng hợp khi mở lịch đã lưu.</li>
          <li><b>Dự báo đổi:</b> chuyến đã lưu bắt đầu trong 3 ngày tới mà dự báo mới có mưa to / biển động / nắng nóng khác
            lúc lập lịch → trang đầu và lịch đã lưu nhắc bạn, kèm nút <b><BT e="🔄" /> Lập lại theo dự báo mới</b>.</li>
          <li><b>Cài lên điện thoại:</b> trên trình duyệt điện thoại chọn “Thêm vào màn hình chính”. Lịch đã lưu bạn từng mở
            xem được cả khi <b>mất mạng</b> (lập lịch mới vẫn cần mạng).</li>
          <li>Nút <BT e="🌓" /> ở đầu trang đổi <b>giao diện sáng / tối</b>; nút <b>EN</b> đổi chữ giao diện sang tiếng Anh (nội dung
            gợi ý do máy chủ tạo vẫn là tiếng Việt).</li>
        </ul>
      </Muc>

      <Muc tieu_de="Câu hỏi thường gặp">
        <Hoi hoi="Giá vé và chi phí có chính xác không?">
          Là <b>giá tham khảo</b>. Giá vé lấy từ trang chính thức / trang du lịch (có ghi nguồn và ngày kiểm tra ở từng
          điểm); điểm chưa tra được nguồn dùng giá ước lượng theo loại điểm và được ghi rõ “ước lượng”. Khách sạn, ăn uống,
          taxi là mức trung bình theo vùng. Hãy kiểm tra lại trước khi đặt.
        </Hoi>
        <Hoi hoi="Danh sách chỗ ở gợi ý lấy ở đâu, có giá không?">
          Tên và vị trí lấy từ dữ liệu bản đồ mở <b>Overture Maps</b> (khoảng 19.600 chỗ ở tại 32 vùng, đã lọc bỏ cửa hàng,
          phòng khám… lẫn trong dữ liệu). Dữ liệu này <b>không có giá, hạng sao hay đánh giá</b>: hạng “bình dân / tầm trung /
          cao cấp” chỉ đoán theo tên và loại, còn giá phòng dùng để tính ngân sách là mức trung bình theo vùng. Một vài vùng
          có thêm danh sách khách sạn <b>có giá tham khảo</b> (dữ liệu cũ, hiện có ở Đà Nẵng) hoặc khách sạn <b>được đánh giá
          cao trên TripAdvisor</b> – chỉ hiện những nơi cách khu bạn ngủ không quá 8 km. Bấm tên chỗ ở để mở Google Maps xem
          giá, đánh giá, ảnh trước khi đặt.
        </Hoi>
        <Hoi hoi="Dự báo thời tiết lấy ở đâu, xa bao lâu thì còn tin được?">
          Từ WeatherAPI.com (gói miễn phí: dự báo 3 ngày, độ cao sóng 1 ngày). Ứng dụng dùng giờ mưa cụ thể khi ngày đi
          trong 2 ngày tới, mức mưa cả ngày và biển động trong 3 ngày; xa hơn thì xếp theo khí hậu trung bình nhiều năm
          (Open-Meteo / ERA5 2015–2024). Hãy mở lại lịch 1–2 ngày trước khi đi để cập nhật. “Thời tiết bây giờ” cập nhật
          khoảng 15–30 phút, là số từ mô hình dự báo, không phải trạm đo.
        </Hoi>
        <Hoi hoi="AI trong ứng dụng làm gì?">
          Hiểu câu tiếng Việt bạn gõ, tìm điểm theo nghĩa (“chỗ ngắm hoàng hôn”), gợi ý nơi đi và điểm hay đi cùng nhau
          (học từ hơn 13.000 hành trình thật), và tối ưu thứ tự đi trong ngày. Xem tab “<BT e="🔬" /> AI” để biết từng phần và mức
          chính xác đã đo.
        </Hoi>
        <Hoi hoi="Trợ lý AI (ô hỏi đáp) trả lời dựa vào đâu?">
          Trợ lý dùng mô hình ngôn ngữ {nha_ai.chinh.mo_hinh} qua dịch vụ {nha_ai.chinh.ten}
          {nha_ai.du_phong ? ` (khi dịch vụ này hết lượt hoặc lỗi thì dùng ${nha_ai.du_phong.mo_hinh} qua ${nha_ai.du_phong.ten})` : ""}, nhưng mọi con số (giá vé, giờ mở cửa, chi phí phòng,
          thời tiết, lịch) đều lấy từ chính các chức năng của ứng dụng – trợ lý chỉ chọn chức năng cần dùng rồi tóm tắt
          kết quả, kèm nguồn. Khi bạn hỏi giá mới nhất, trợ lý có thể tra thêm trên web và ghi riêng “Trên web (chưa kiểm
          chứng)” kèm tên trang và ngày đăng – giá này không thay giá của ứng dụng, hãy kiểm tra lại trước khi đặt. Gói miễn phí của
          {nha_ai.chinh.ten} có giới hạn mỗi ngày; khi hết, trợ lý báo thời gian chờ và bạn vẫn lập lịch được bằng cách gõ một câu như
          “Huế 2 ngày 2 người 4 triệu”. Câu trả lời đang viết dở có thể dừng bằng nút <BT e="⏹" />; câu hỏi chung giống hệt câu đã
          hỏi trong ngày được trả lời ngay từ kết quả đã tra (ghi “Đã tra lúc …”).
        </Hoi>
        <Hoi hoi="Ứng dụng hiểu sai số người / ngân sách / nơi đi?">
          Ở phần “Ứng dụng đã hiểu là…”, bấm vào từng mục để sửa rồi lập lại. Khi câu không nói rõ (ví dụ “hai vợ chồng”),
          ứng dụng ghi chú số đã tạm tính để bạn kiểm tra.
        </Hoi>
        <Hoi hoi="Ngân sách có gồm vé máy bay / xe tới nơi không?">
          Chỉ khi bạn cho biết đi từ đâu: chọn “<BT e="🛫" /> Đi từ” ở bước 3 trang Khám phá, hoặc gõ “từ Hà Nội đi Đà Nẵng …”. Khi đó
          ứng dụng tính chặng đi và về (chuyến có nguồn do quản trị viên nhập, không có thì ước lượng theo quãng đường:
          xe khách ~1.100 đ/km/người, máy bay ~1,5 triệu/người/chiều khi xa trên 700 km), trừ vào ngân sách, cho ngày đầu
          bắt đầu sau khi tới nơi và ngày cuối kết thúc kịp giờ về. Giá vé máy bay thay đổi theo ngày – hãy kiểm tra trước khi đặt.
        </Hoi>
        <Hoi hoi="Có cần tài khoản không?">
          Không. Mọi chức năng lập lịch dùng được ngay. Tài khoản chỉ cần để lưu lịch, mở trên thiết bị khác, ghi chi tiêu
          / hành lý, đánh giá địa điểm và gửi báo lỗi.
        </Hoi>
        <Hoi hoi="Thấy thông tin địa điểm sai thì làm gì?">
          Bấm “<BT e="⚠" /> Báo sai thông tin” ở địa điểm đó. Quản trị viên sửa và trả lời trong trang Tài khoản → Báo lỗi đã gửi.
        </Hoi>
        <Hoi hoi="Quên mật khẩu?">
          Bấm Đăng nhập → “Quên mật khẩu” để nhận đường link đặt lại qua email (nếu máy chủ đã cấu hình gửi email); nếu
          không, liên hệ quản trị viên để được đặt mật khẩu tạm.
        </Hoi>
      </Muc>
    </div>
  );
}

export function QuyenRiengTu({ onDen }) {
  const nha_ai = useNhaAI();
  return (
    <div className="trang-tt">
      <h1>Chính sách quyền riêng tư</h1>
      <p className="nho">Trang này mô tả đúng những gì ứng dụng lưu và gửi đi trong phiên bản hiện tại.</p>
      <Muc tieu_de="1. Khi không đăng nhập">
        <ul>
          <li>Trình duyệt giữ một <b>mã phiên ngẫu nhiên</b> (localStorage) để máy chủ nhớ lịch đang xem và sở thích trong
            phiên. Mã này không chứa tên, email, số điện thoại hay vị trí.</li>
          <li><b>Ghi ẩn danh để cải thiện gợi ý</b> chỉ khi bạn tích ô đồng ý ở đầu trang: lưu thao tác (câu đã gõ, điểm
            giữ / bỏ / đổi, đánh giá, khảo sát) theo mã phiên ngẫu nhiên, ở một cơ sở dữ liệu <b>tách riêng</b> khỏi tài
            khoản. Bỏ tích là dừng ghi.</li>
          <li>Khi đồng ý ghi, câu bạn tìm ở trang Khám phá và vùng bạn bấm chọn sau đó được dùng làm <b>nhãn</b> để đánh
            giá / cải thiện cách tìm điểm đến (chỉ dùng câu và vùng, theo mã phiên ngẫu nhiên).</li>
          <li>Ứng dụng có thể <b>lưu trên trình duyệt</b> lịch đã lưu, chi tiêu, hành lý, đặt chỗ bạn đã mở để xem khi mất
            mạng; <b>đăng xuất</b> sẽ xóa bản lưu này. Trên máy dùng chung, hãy đăng xuất khi xong.</li>
          <li>Để <b>giữ lịch khi tải lại trang</b>, máy chủ nhớ lịch đang xem và tối đa 10 bước hoàn tác <b>trong bộ nhớ</b>
            theo mã phiên (mất khi máy chủ khởi động lại); trình duyệt lưu <b>câu lập lịch gần nhất</b> (localStorage, tối đa
            30 ngày) để hiện nút “Lập lại lịch lần trước”. Bấm <BT e="✕" /> ở thẻ đó hoặc “<BT e="↺" /> Bắt đầu lại” để xóa câu đã lưu.</li>
        </ul>
      </Muc>
      <Muc tieu_de="2. Khi có tài khoản">
        <ul>
          <li>Lưu: email, tên hiển thị, mật khẩu dưới dạng <b>băm PBKDF2-SHA256</b> (không lưu bản rõ), lịch đã lưu, yêu
            thích, đánh giá, báo lỗi, chi tiêu, hành lý, đặt chỗ, <b>nhật ký chuyến đi (kèm ảnh)</b>, hồ sơ sở thích. “Hành trình của
            tôi” được tính lại từ lịch đã lưu mỗi lần xem, không lưu riêng.</li>
          <li>Đăng nhập bằng cookie <b>HttpOnly</b> (trang web không đọc được), hết hạn sau 30 ngày; đăng xuất là hủy phiên
            trên máy chủ.</li>
          <li><b>Cuộc trò chuyện với trợ lý AI</b> được lưu <b>trên trình duyệt của máy bạn đang dùng</b> (tối đa 30 ngày) để
            mở lại sau khi đóng tab – không gửi lên máy chủ. Bấm “Cuộc trò chuyện mới” hoặc đăng xuất là xóa. Khi chưa đăng
            nhập, cuộc trò chuyện chỉ còn tới khi đóng tab.</li>
          <li>Email chỉ dùng để đăng nhập và gửi đường link đặt lại mật khẩu – không gửi quảng cáo, không chia sẻ cho bên
            thứ ba.</li>
          <li><b>Đăng nhập bằng Google</b> (nếu máy chủ bật): ứng dụng chỉ nhận <b>email đã xác minh và tên</b> từ Google, tạo /
            mở tài khoản theo email đó; không nhận danh bạ, Drive hay dữ liệu khác.</li>
          <li><b>Nhắc chuyến đi</b>: khi bạn bật, máy chủ lưu địa chỉ đăng ký thông báo của trình duyệt (gắn với tài khoản) để
            gửi nhắc. Nội dung thông báo được <b>mã hóa</b> trước khi đi qua dịch vụ đẩy của trình duyệt (Google / Mozilla /
            Apple); tắt nhắc hoặc xóa tài khoản là xóa đăng ký. Bản tin buổi sáng chỉ gửi trong những ngày của chuyến đang
            đi, tối đa một lần mỗi ngày.</li>
        </ul>
      </Muc>
      <Muc tieu_de="3. Dịch vụ bên ngoài">
        <ul>
          <li><b>WeatherAPI.com</b> (thời tiết): máy chủ chỉ gửi toạ độ trung tâm vùng du lịch, không gửi gì về bạn.</li>
          <li><b>{nha_ai.chinh.ten}{nha_ai.du_phong ? ` (dự phòng: ${nha_ai.du_phong.ten})` : ""}</b> (mô hình AI của trợ lý
            ở trang chính): máy chủ gửi câu bạn nhập, tối đa 8 tin trước đó của cuộc
            trò chuyện (tin cũ được rút gọn) và dữ liệu địa điểm công khai – <b>không</b> gửi email, tên hay thông tin tài
            khoản. Đừng nhập thông tin cá nhân vào ô hỏi đáp. Máy chủ không lưu nội dung trò chuyện, trừ một <b>bộ nhớ ngắn
            hạn</b>: câu trả lời cho câu hỏi chung đầu cuộc trò chuyện (giá vé, thời tiết, chi phí…) được giữ trong bộ nhớ máy
            chủ trong ngày (thời tiết 1 giờ, thông tin trên web 6 giờ, còn lại tối đa 12 giờ) để trả lời ngay khi có câu hỏi y
            hệt, đỡ gọi lại mô hình AI. Máy chủ chỉ giữ <b>mã băm</b> của câu hỏi, không giữ nguyên văn; câu có email, số điện thoại,
            dãy số dài hay “tôi tên…” và câu lập / sửa lịch không được nhớ; khởi động lại máy chủ là xóa. Khi trợ lý lập lịch
            giúp bạn, câu yêu cầu được ghi như khi bạn tự lập lịch bằng một câu (chỉ khi bạn đã đồng ý ghi ẩn danh).</li>
          <li><b>Nút <BT e="👍" /> / <BT e="👎" /> dưới câu trả lời</b> chỉ gửi “hữu ích / chưa đúng”, lý do bạn chọn và tên chức năng
            trợ lý đã dùng; máy chủ cộng vào bộ đếm theo ngày, không lưu câu hỏi, câu trả lời, mã phiên hay tài khoản.</li>
          <li><b>Tavily</b> (tìm kiếm web – trợ lý lấy giá vé, giá phòng, vé xe / tàu / máy bay, giờ mở cửa, lễ hội… <b>trên
            web</b> thay cho giá tham khảo của ứng dụng): giá vé một địa điểm dùng câu tìm “giá vé + tên địa điểm + vùng + năm”
            do máy chủ tự ghép; các câu hỏi khác dùng câu tìm ngắn do trợ lý viết từ câu hỏi, máy chủ <b>tự xóa email, số điện
            thoại, dãy số dài (CCCD, tài khoản) và đường dẫn</b> trước khi gửi – không gửi nguyên văn câu bạn nhập hay thông tin
            tài khoản. Kết quả lưu đệm trên máy chủ (giá 72 giờ, thông tin khác 24 giờ) để không tra lại.</li>
          <li><b>Nhập bằng giọng nói (<BT e="🎤" />)</b>: chỉ chạy khi bạn bấm nút và cho phép micro. Nếu máy chủ bật nhận dạng
            <b>PhoWhisper</b>, đoạn ghi âm (tối đa 15 giây) được gửi tới <b>máy chủ của ứng dụng</b>, nhận dạng xong là bỏ,
            không lưu và không gửi đi đâu khác. Nếu không, việc nhận dạng do <b>trình duyệt</b> làm: Chrome / Edge gửi âm
            thanh tới dịch vụ của Google / Microsoft (Safari có thể nhận dạng ngay trên máy).</li>
          <li><b>Đường đi trên bản đồ</b> (OSRM / Valhalla): máy chủ chỉ gửi <b>toạ độ các điểm công khai</b> trong lịch
            (điểm tham quan, khu khách sạn) để lấy hình dạng đường – không gửi vị trí của bạn hay thông tin tài khoản. Nút
            “Vị trí của tôi” chỉ hiện vị trí trên máy bạn, không gửi lên máy chủ.</li>
          <li><b>Tìm địa chỉ nơi đi</b> (chỉ khi máy chủ tự chạy Photon): địa chỉ bạn gõ được gửi tới máy chủ tìm địa chỉ
            <b>của chính ứng dụng</b>, không gửi cho dịch vụ bên ngoài.</li>
          <li><b>Bản đồ ngoại tuyến</b>: tệp bản đồ vùng (dữ liệu OpenStreetMap) do máy chủ ứng dụng cung cấp, lưu trong
            trình duyệt của bạn khi bạn bấm Tải; xóa bằng nút <BT e="🗑" />.</li>
          <li><b>Báo lỗi tự động</b> (chỉ khi người vận hành bật Sentry): lỗi của máy chủ được gửi kèm thông tin kỹ thuật;
            nội dung bạn nhập, cookie, mã phiên, email và địa chỉ truy vấn được <b>ẩn</b> trước khi gửi.</li>
          <li><b>Chỉ đường / chỗ ở</b>: nút “<BT e="🧭" /> Chỉ đường tới …” và tên chỗ ở mở <b>Google Maps</b> trong tab mới – link chỉ
            chứa <b>điểm đến</b>; vị trí hiện tại của bạn do Google Maps hỏi và xử lý.</li>
          <li><b><BT e="📍" /> Gần tôi</b>: chỉ khi bạn bấm “Dùng vị trí hiện tại” và cho phép, trình duyệt gửi toạ độ tới <b>máy chủ của
            ứng dụng</b> (bằng POST, không nằm trong địa chỉ trang) để tìm điểm quanh bạn trong dữ liệu có sẵn. Máy chủ
            <b>không lưu, không ghi nhật ký</b> và không gửi toạ độ cho bên nào khác.</li>
          <li><b><BT e="🆘" /> Gửi vị trí của tôi</b>: vị trí chỉ nằm trên máy bạn; bạn tự chọn chia sẻ / chép / nhắn cho ai.</li>
          <li><b>Tệp bạn nhập</b> (GPX / KML / KMZ, .ics): máy chủ của ứng dụng đọc trong bộ nhớ để lấy điểm / đặt chỗ rồi bỏ,
            <b>không lưu tệp</b>; chỉ những mục bạn bấm lưu mới vào tài khoản. “<BT e="⚡" /> Đi ngay” gửi vị trí giống “Gần tôi”: không
            lưu, không ghi nhật ký.</li>
          <li><b><BT e="📸" /> Ảnh nhật ký</b>: lưu trên máy chủ của ứng dụng, gắn với lịch của bạn; trước khi lưu, ảnh được mã hóa lại và
            <b>bỏ thông tin vị trí (GPS), máy chụp</b> và các dữ liệu kèm theo khác. Chỉ bạn (chủ lịch) xem được; xóa ghi chú,
            lịch hoặc tài khoản là xóa ảnh. “<BT e="📍" /> Tự nhận điểm đã tới” chỉ dùng vị trí trên máy bạn, không gửi lên máy chủ.</li>
          <li><b>Bình chọn ngày đi</b>: tên bạn đồng hành tự nhập và lựa chọn <BT e="✅" /> / <BT e="❌" /> lưu kèm lịch đó; chủ lịch và người có link
            thấy tên. Xóa lịch là xóa hết.</li>
          <li><b><BT e="🔊" /> Đọc câu tiếng Việt</b>: dùng giọng đọc của trình duyệt, ưu tiên giọng chạy trên máy. Nếu máy chỉ có giọng
            trực tuyến (vd “Google tiếng Việt” trong Chrome), câu mẫu hoặc số tiền bạn bấm đọc được gửi tới dịch vụ đọc của
            hãng trình duyệt.</li>
          <li>Giờ bình minh / hoàng hôn, đánh giá tháng, dấu chân carbon được <b>tính trên máy chủ của ứng dụng</b> từ dữ liệu
            có sẵn (không gửi gì ra ngoài). “Cuối tuần đi đâu” chỉ gửi nơi bạn chọn tới máy chủ của ứng dụng; trình duyệt nhớ
            lựa chọn gần nhất trên máy bạn.</li>
          <li><b>ExchangeRate-API</b> (tỷ giá tham khảo cho ô quy đổi tiền): máy chủ hỏi tỷ giá theo VND tối đa khoảng 2 lần
            mỗi ngày (lưu đệm 12 giờ) – chỉ gửi mã tiền tệ, không gửi gì về bạn.</li>
          <li><b>OpenStreetMap</b> (bản đồ) và <b>Wikimedia Commons</b> (ảnh): trình duyệt của bạn tải ảnh bản đồ / ảnh địa
            điểm trực tiếp từ các trang này, nên họ thấy địa chỉ IP của bạn như khi bạn mở trang của họ.</li>
          <li><b>Wikimedia Commons</b> (tìm thêm ảnh): khi một địa điểm có ít ảnh, máy chủ gửi toạ độ của địa điểm đó (thông
            tin công khai) để tìm ảnh chụp gần đó – không gửi gì về bạn. Ảnh và đoạn giới thiệu Wikipedia ghi rõ tác giả,
            giấy phép.</li>
          <li>Đường link chia sẻ lịch: ai có link đều xem được lịch đó (không thấy email của bạn); bạn có thể đổi hoặc tắt
            link bất cứ lúc nào.</li>
          <li>Bình chọn qua link chia sẻ: lưu <b>tên bạn tự nhập</b> và phiếu <BT e="👍" /> / <BT e="👎" /> kèm lịch đó (chủ lịch và người có
            link thấy tên); trình duyệt giữ một mã ngẫu nhiên để bạn đổi phiếu của mình.</li>
          <li>Máy chủ <b>tự sao lưu</b> cơ sở dữ liệu tài khoản mỗi ngày (giữ 30 bản gần nhất) để khôi phục khi có sự cố;
            tài khoản đã xóa vẫn có thể còn trong các bản sao lưu cũ tới khi bản đó bị thay (tối đa khoảng 30 ngày).</li>
        </ul>
      </Muc>
      <Muc tieu_de="4. Quyền của bạn">
        <ul>
          <li><b>Xem / tải dữ liệu</b>: Tài khoản → Hồ sơ & bảo mật → “Tải dữ liệu của tôi” (tệp JSON).</li>
          <li><b>Sửa</b>: tên, mật khẩu, hồ sơ sở thích trong trang Tài khoản.</li>
          <li><b>Xóa</b>: “Xóa tài khoản” xóa vĩnh viễn tài khoản cùng lịch, đánh giá, yêu thích, chi tiêu, hành lý, đặt
            chỗ, nhật ký. Báo lỗi địa điểm đã gửi được giữ lại để sửa dữ liệu nhưng <b>bỏ liên kết</b> với bạn.</li>
          <li>Dữ liệu ẩn danh không gắn với tài khoản nên không tìm lại được theo người – xóa dữ liệu trình duyệt để bỏ mã
            phiên.</li>
        </ul>
      </Muc>
      <p className="nho">Xem thêm <a href="/dieu-khoan" onClick={(e) => (e.preventDefault(), onDen("dieu_khoan"))}>Điều
        khoản sử dụng</a>.</p>
    </div>
  );
}

export function DieuKhoan({ onDen }) {
  return (
    <div className="trang-tt">
      <h1>Điều khoản sử dụng</h1>
      <Muc tieu_de="1. Thông tin tham khảo">
        <p>Lịch trình, giá vé, chi phí, giờ mở cửa, thời gian di chuyển và thời tiết là <b>thông tin tham khảo</b> được tính
          tự động từ dữ liệu mở và mô hình dự báo; có thể thay đổi hoặc sai. Hãy kiểm tra với đơn vị bán vé / cơ quan chức
          năng trước khi đặt dịch vụ, nhất là các chuyến tàu ra đảo và đường đèo khi thời tiết xấu.</p>
      </Muc>
      <Muc tieu_de="2. An toàn">
        <p>Ứng dụng tránh xếp tắm biển / đi tàu khi dự báo biển động và cảnh báo mùa mưa bão, nhưng không thay thế thông báo
          của chính quyền địa phương, biên phòng hay đơn vị vận hành. Luôn làm theo hướng dẫn tại chỗ.</p>
      </Muc>
      <Muc tieu_de="3. Tài khoản và nội dung của bạn">
        <ul>
          <li>Bạn chịu trách nhiệm giữ mật khẩu. Không dùng tài khoản của người khác.</li>
          <li>Đánh giá và báo lỗi phải đúng sự thật, không xúc phạm, không quảng cáo. Quản trị viên có thể ẩn đánh giá vi
            phạm và khóa tài khoản lạm dụng.</li>
        </ul>
      </Muc>
      <Muc tieu_de="4. Dữ liệu">
        <p>Cách lưu và xử lý dữ liệu xem ở <a href="/quyen-rieng-tu"
          onClick={(e) => (e.preventDefault(), onDen("quyen_rieng_tu"))}>Chính sách quyền riêng tư</a>. Ảnh địa điểm thuộc
          tác giả trên Wikimedia Commons theo giấy phép ghi ở từng ảnh; bản đồ © những người đóng góp OpenStreetMap (bản đồ
          ngoại tuyến cắt từ bản dựng Protomaps, giấy phép ODbL); tên và vị trí chỗ ở từ Overture Maps Foundation (giấy phép
          CDLA-Permissive-2.0, một phần ODbL tùy nguồn); ngày lễ theo thư viện holidays; danh mục 34 tỉnh / thành theo
          vietnamadminunits; nhận dạng giọng nói PhoWhisper (VinAI, BSD-3).</p>
      </Muc>
      <Muc tieu_de="5. Phạm vi">
        <p>Đây là ứng dụng của đồ án tốt nghiệp, phục vụ học tập và thử nghiệm; không thu phí và không bán dịch vụ du lịch.</p>
      </Muc>
    </div>
  );
}
