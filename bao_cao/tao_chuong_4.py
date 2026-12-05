# -*- coding: utf-8 -*-
"""
TAO FILE WORD "CHUONG 4: XAY DUNG, THU NGHIEM VA DANH GIA HE THONG" (Chuong 2, 3 hen trinh bay ket qua tren tap kiem tra
va so sanh voi phuong phap co so o chuong nay). Moi so lieu chep tu results/ (ghi ten tep o tung muc):
  hanh_vi_toan_quoc.md, so_sanh_mo_hinh.md, so_sanh_tuan_tu.md, chung_cat_nguoi_dung.md, cosine_vong3_tong_hop.md, cosine_app_e5.md,
  vong3_cau_tour.md, tim_vung.md, goi_y_vung.md, lien_quan.md, toi_uu_hieu_cau.md, hieu_cau_danh_gia.json, lap_lich_toan_quoc.md,
  lap_lich_dong.md, danh_gia_hoc_thuat.md (ablation 3 vung), danh_gia_toan_quoc_app.md, lap_lich_tuan_tu.md,
  so_sanh_ca_chuyen.md, mo_phong_ca_nhan_hoa.md, danh_gia_goi_y_rieng.md, phan_hoi_ban_thuc.md, tron_pho_bien.md.
21/11/2026: bo muc cold-start (4.5.4) va ca nhan hoa (4.7 + thi nghiem 2) theo yeu cau - mo-dun phu, van mo ta o Chuong 2-3.
21/11/2026: bo muc 4.6.2 (ablation ba vung) va 4.6.7 (cau hinh bo giai, ba vung); 'PhoBERT ba vung' -> 'PhoBERT ban dau'.
Hieu cau tren bo 30 cau doc lap (cau_thu_moi.json): do lai 1 lan bang mo hinh hien tai (11/11/2026), khong chinh mo hinh.
20/11/2026: giao dien moi (anh chup that tren may chu tam, CSDL tam -> bao_cao/hinh_chuong_4), kiem thu (so phep thu do
lai cung ngay), muc 4.1.3 giao dien, 4.1.4 thu nghiem tro ly AI (Groq) - kiem thu chuc nang, KHONG phai danh gia chat luong.
CHAY (tu thu muc tripbuilder):  python bao_cao/tao_chuong_4.py  -> bao_cao/Chuong_4_Thu_nghiem_danh_gia.docx
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tao_bao_cao_word as W  # noqa: E402
from tao_chuong_1 import Chuong  # noqa: E402

RA = os.path.join(W.HERE, "bao_cao", "Chuong_4_Thu_nghiem_danh_gia.docx")


def noi_dung(t):
    t.tieu_de_chuong("Xây dựng, thử nghiệm và đánh giá hệ thống")
    t.doan("Chương này trình bày môi trường cài đặt, quy trình đánh giá chung, kết quả của từng thành phần học máy so với "
           "các phương pháp cơ sở, đánh giá bộ lập lịch ở mức cả ứng dụng, thiết kế thử nghiệm với người dùng, và thảo "
           "luận trung thực về đóng góp thực tế của học máy. Mọi tham số được chọn trên tập phát triển; mọi con số báo cáo "
           "là kết quả **một lần** trên tập kiểm tra riêng, kèm khoảng tin cậy 95 % khi so sánh.")

    # ================================================================ 4.1
    t.tieu_de("4.1. Môi trường cài đặt và kiểm thử", 2)
    t.tieu_de("4.1.1. Môi trường thực nghiệm", 3)
    t.bang([["Thành phần", "Cấu hình"],
            ["Máy tính", "Laptop Windows 11, GPU NVIDIA RTX 3050 Laptop 4 GB"],
            ["Huấn luyện mô hình nhúng câu", "GPU RTX 3050 Laptop của máy trên (e5 và các mô hình so sánh, mục 2.5.3); "
             "PhoBERT bản đầu: Google Colab, GPU T4"],
            ["Ngôn ngữ, thư viện", "Python 3.12; LightGBM 4.7, scikit-learn, pandas, NumPy; OR-Tools; PyTorch 2.6, "
             "sentence-transformers"],
            ["Ứng dụng", "Giao diện web ViteJS + React, máy chủ FastAPI dùng lại nguyên các mô-đun của Chương 3; bản "
             "Streamlit ban đầu vẫn giữ"],
            ["Lưu trữ", "SQLite (nhật ký thao tác có đồng ý, thử nghiệm so sánh, khảo sát)"],
            ["Dịch vụ ngoài", "WeatherAPI.com – gói miễn phí (dự báo 3 ngày, 100.000 lượt / tháng) cho thời tiết; Groq – "
             "mô hình gpt-oss-120b, gói miễn phí (8.000 token / phút, 200.000 token / ngày) cho trợ lý AI; Tavily – gói "
             "miễn phí (1.000 lượt / tháng) cho tra giá trên web"]],
           [4.0, 12.0], "Môi trường cài đặt và thực nghiệm")
    t.doan("Giao diện web có ba thẻ chính (mục 4.1.3): **Lên kế hoạch** – trang chính với một ô nhập dùng chung cho trợ "
           "lý AI và lập lịch bằng một câu (CN6, CN16 của Bảng 3.1); **Khám phá** – 4 bước chọn nơi đi, điểm muốn ghé, "
           "thông tin chuyến đi và xem lịch (CN1–CN5, CN7, CN8); **Chuyến đi của tôi** – lịch đã lưu và tiện ích chuyến "
           "đi. Trang **So sánh hai lịch** phục vụ thử nghiệm người dùng (mục 4.7) nằm trong menu “Thêm”. Mỗi yêu cầu lập "
           "lịch mượn một bản sao trong kho bộ lập lịch (mục 3.2.1), nên các phiên không dùng chung trạng thái lập lịch.")
    t.tieu_de("4.1.2. Kiểm thử", 3)
    t.gach(["**Kiểm thử hồi quy** (`ung_dung/kiem_thu_hoi_quy.py`): 20 phép thử cho các lỗi từng gặp – không vượt "
            "ngân sách, không chồng giờ, giữ điểm bắt buộc, trẻ nhỏ, tránh biển giữa trưa và khi dự báo mưa to / biển động, "
            "sự kiện âm lịch, hiểu ngân sách “tổng / mỗi người”, tháng trong câu, cá nhân hóa, tùy chọn “ít di chuyển”, "
            "xuất lịch. **20/20 đạt** sau mọi thay đổi trình bày trong chương này (chạy lại 20/11/2026).",
            "**Kiểm thử máy chủ ứng dụng** qua API thật, trên cơ sở dữ liệu tạm (không chạm dữ liệu thật): tài khoản, lịch "
            "đã lưu và tiện ích chuyến đi – 112 phép thử; quản trị mở rộng – 31; thêm địa điểm và nạp lại khi đang chạy – "
            "29; chức năng người dùng mở rộng (chỉnh lịch bằng câu, bình chọn nhóm, nhắc dự báo …) – 29; trợ lý AI – 44. "
            "**Tất cả đạt.** Phép thử phụ thuộc thời tiết dùng dự báo giả cố định để kết quả không đổi theo ngày chạy.",
            "**Kiểm tra liên kết các thành phần AI** – 34 phép kiểm tra gọi qua HTTP đúng như giao diện, dùng máy chủ e5 thật "
            "và WeatherAPI thật: tìm nơi đi theo câu, gợi ý vùng và địa điểm, thời tiết đưa vào lịch, lập lịch, đổi / giữ / "
            "chỉnh lịch bằng câu, giải thích; kết quả từng công cụ của trợ lý AI được so với API gốc tương ứng, và lịch do "
            "trợ lý lập vẫn đổi điểm, xuất .ics được. **34/34 đạt.**",
            "**Kiểm thử giao diện trên trình duyệt thật** (Microsoft Edge chế độ không giao diện, điều khiển qua Chrome "
            "DevTools Protocol): 10 kịch bản – khi trợ lý AI lỗi trang chính vẫn tự lập lịch bằng bộ hiểu câu; lịch hiện "
            "“Ứng dụng hiểu là …” và nhãn hợp sở thích; nút Đổi đổi được điểm; thẻ vùng mở đúng bước 2 của Khám phá; nút "
            "“Hỏi trợ lý AI” mở khung chat và tự gửi câu; trang chính và khung chat nổi dùng chung một cuộc trò chuyện. "
            "**10/10 đạt.**",
            "**Kiểm thử API** của trang so sánh: dữ liệu vào sai bị từ chối (422 / 400 / 404), không gửi trùng, phiên chưa "
            "đồng ý không được lưu, thứ tự hai lịch được xáo cân bằng (1.008 / 992 trên 2.000 lần).",
            "**Kiểm tra tương đương** khi chuyển mô hình SASRec sang NumPy để chạy trong ứng dụng: sai số lớn nhất so với "
            "PyTorch 5,4 × 10⁻⁶ trên 300 mẫu."])
    t.doan("Kiểm tra liên kết đã phát hiện ba lỗi thật, đều đã sửa và có phép thử hồi quy tương ứng: (1) lịch lập bằng một "
           "câu không đánh dấu điểm nào hợp sở thích, dù sở thích vẫn được dùng khi xếp lịch; (2) sau khi bấm Bỏ / Đổi, ứng "
           "dụng coi mọi điểm còn lại là điểm người dùng tự chọn, nên ghi lý do sai “Bạn chọn bắt buộc ghé” và câu “không đi "
           "chùa nữa” không bỏ được chùa đã bị ghim; (3) trợ lý AI nhận tên tiếng Anh của điểm từ nguồn mở và viết lại "
           "nguyên văn trong câu trả lời.")

    W.HINH = os.path.join(W.HERE, "bao_cao", "hinh_chuong_4")
    t.tieu_de("4.1.3. Giao diện ứng dụng", 3)
    t.doan("Các hình dưới đây chụp từ ứng dụng thật, chạy trên cơ sở dữ liệu tạm (không chứa dữ liệu người dùng), với "
           "máy chủ e5, WeatherAPI và Groq thật. Trang chính (Hình 4.1) chỉ có một ô nhập: người dùng kể chuyến đi bằng một "
           "câu hoặc đặt câu hỏi, dưới ô nhập là các câu mẫu và lối vào trang Khám phá cho người chưa biết đi đâu.")
    t.hinh("h4_1_trang_chinh.png", "Trang chính: một ô nhập dùng chung cho trợ lý AI và lập lịch bằng một câu", 15.0)
    t.doan("Với câu “Huế 2 ngày 2 người 4 triệu, thích văn hóa lịch sử”, trợ lý gọi công cụ lập lịch một lần rồi tóm tắt "
           "trong vài câu; thẻ lịch dẫn xuống lịch đầy đủ ngay bên dưới, kèm phần “Ứng dụng hiểu là …” để người dùng sửa "
           "từng mục (Hình 4.2). Lịch hiển thị theo ngày với giờ, giá vé, giờ mở cửa, nhãn hợp sở thích, gợi ý quán ăn, "
           "quãng đường, bản đồ và các nút 👍 / 👎 / Đổi cho từng điểm (Hình 4.3).")
    t.hinh("h4_2_tro_ly_lap_lich.png", "Trợ lý AI lập lịch từ một câu; lịch đầy đủ và cách ứng dụng hiểu câu hiện bên "
           "dưới", 15.0)
    t.hinh("h4_4_lich_ngay.png", "Lịch một ngày: giờ, chi phí, nhãn hợp sở thích, quán ăn gợi ý và bản đồ đường đi", 15.0)
    t.doan("Ở trang Khám phá, nút “Hỏi trợ lý AI” mở khung chat nổi và tự gửi câu hỏi về vùng đang xem; trợ lý gọi công "
           "cụ chi phí và thời tiết, các thẻ được dựng trực tiếp từ kết quả công cụ kèm nguồn (Hình 4.4). Giao diện dùng "
           "được trên điện thoại và cài được như ứng dụng (Hình 4.5).")
    t.hinh("h4_6_chat_noi.png", "Bước 2 của trang Khám phá và khung chat nổi với thẻ chi phí, thời tiết", 15.0)
    t.hinh("h4_7_dien_thoai.png", "Trang chính trên điện thoại", 6.5)

    t.tieu_de("4.1.4. Thử nghiệm trợ lý AI", 3)
    t.doan("Trợ lý AI được kiểm tra theo hướng **chức năng**: trợ lý có gọi đúng công cụ, có giữ đúng số liệu của ứng dụng "
           "và có xử lý được lỗi hay không. Đây không phải đánh giá chất lượng câu trả lời của mô hình ngôn ngữ.")
    t.gach(["**Kiểm thử tự động với mô hình giả** (`kiem_thu_tro_ly_ai.py`, 44 phép thử): mô hình thật được thay bằng "
            "một hàm trả lời theo kịch bản, nên kết quả lặp lại được và không tốn hạn mức. Các phép thử kiểm tra việc chạy "
            "từng công cụ, nhận tên vùng (“Đà Nẵng”, “hội an”, “Tuy Hòa”) khác với tên địa điểm (“Bảo tàng Đà Nẵng”), thẻ "
            "kết quả, tên tiếng Việt trong dữ liệu gửi cho mô hình, giới hạn số lượt, xử lý lỗi mạng, thiếu khóa và hết "
            "hạn mức.",
            "**Thử với mô hình thật** (ít câu, vì gói miễn phí giới hạn 200.000 token / ngày): câu hỏi thời tiết Huế dùng "
            "đúng công cụ thời tiết và nêu số liệu lấy từ WeatherAPI kèm nguồn; câu lập lịch Huế 2 ngày, 2 người, 4 triệu (Hình 4.2) gọi "
            "công cụ lập lịch một lần, nêu tổng chi phí 3.625.731 đ đúng như bộ lập lịch và chỉ tóm tắt thay vì chép lại "
            "từng ngày; lưu ý mùa mưa bão tháng 12 trùng với cảnh báo khí hậu của bộ lập lịch.",
            "**Tra giá trên web với Tavily thật** (câu “Giá vé Văn Miếu Quốc Tử Giám mới nhất hiện nay là bao nhiêu?”): trợ "
            "lý gọi công cụ tra giá trên web, trình bày tách riêng giá trong ứng dụng (70.000 đ, có nguồn, kiểm tra "
            "07/12/2023) và các trang web; trang chính thức vanmieu.gov.vn được xếp đầu. Kết quả tìm kiếm thay đổi giữa "
            "hai lần gọi liên tiếp, và hai trang du lịch vẫn ghi mức 30.000 đ / 15.000 đ (nhiều khả năng là giá cũ) – minh "
            "chứng cho việc phải ghi rõ “chưa kiểm chứng” và không tự ghi giá web vào dữ liệu ứng dụng. Từ lần thử này, "
            "máy chủ đối chiếu thêm mọi con số giá trong câu trả lời với dữ liệu vừa tra và gắn cảnh báo nếu không khớp."])
    t.doan("Thử với mô hình thật cũng làm lộ ra các lỗi mà kiểm thử với mô hình giả không thấy, đã được sửa:")
    t.gach(["Với câu “tôi muốn đi Đà Nẵng”, mô hình chép nguyên câu ví dụ “đi biển ngắm hoàng hôn” trong mô tả công cụ làm "
            "tham số tìm kiếm và gợi ý Phú Quốc, Vũng Tàu. Cách sửa: bỏ câu ví dụ khỏi mô tả công cụ, thêm quy tắc “người "
            "dùng đã nêu nơi đến thì không gợi ý vùng khác”, và chỉ hiện thẻ vùng được nhắc trong câu trả lời.",
            "Mô hình viết tên tiếng Anh của điểm (“Le Ba Dang Art Museum”) vì dữ liệu nguồn mở dùng tên này; kết quả công "
            "cụ nay đi qua lớp tên hiển thị tiếng Việt trước khi gửi cho mô hình.",
            "Trong quá trình phát triển, chính các lần thử đã dùng gần hết hạn mức ngày; khi đó Groq trả lỗi 429 và giao "
            "diện chỉ báo “quá tải”. Ứng dụng nay báo rõ đã hết hạn mức ngày và số phút cần chờ, còn câu yêu cầu lập lịch "
            "vẫn được bộ hiểu câu xử lý.",
            "Khi người dùng nói đã thấy giá khác trên web, trợ lý chép tên trường dữ liệu vào câu trả lời và hỏi ngược "
            "người dùng ngày cập nhật; đồng thời thẻ ghi giá vé Văn Miếu là “ước lượng” dù giá có nguồn chính thức (chỉ "
            "thời lượng tham quan là ước lượng). Cách sửa: gửi cho mô hình trạng thái giá đã diễn giải (có nguồn từ trang "
            "nào, kiểm tra ngày nào), bỏ tên trường khỏi chỉ dẫn, thêm bộ lọc tên trường, xác định “giá ước lượng” theo "
            "cùng quy tắc với trang quản trị giá; và thêm công cụ tra giá trên web để trả lời câu hỏi giá mới nhất."])
    t.doan("Hạn chế: số câu thử với mô hình thật còn ít và do tác giả đặt; đồ án chưa có bộ câu hỏi đánh giá để đo tỉ lệ "
           "gọi đúng công cụ hay tỉ lệ câu trả lời đúng hoàn toàn, và mô hình bên ngoài có thể thay đổi theo thời gian. "
           "Đây là hướng phát triển tiếp theo.")

    # ================================================================ 4.2
    t.tieu_de("4.2. Quy trình đánh giá chung", 2)
    t.doan("Dữ liệu hành trình toàn quốc (13.122 hành trình, 1.301 địa điểm, 33 vùng) được chia theo **nhóm** thành A "
           "(60 %), B (20 %), C (20 %): mọi ngày của cùng một nhóm tour hoặc cùng một người chụp ảnh nằm trọn trong một "
           "tập (mục 2.3.4). Quy tắc dùng xuyên suốt chương:")
    t.gach(["**Học trên A**, thống kê hành vi trên A tính out-of-fold 5 phần theo nhóm;",
            "**chọn siêu tham số, cấu hình, trọng số trên B**; quy tắc chọn đặt trước khi xem C;",
            "**báo cáo một lần trên C**, 3 hạt giống khi mô hình có yếu tố ngẫu nhiên (ghi trung bình ± độ lệch chuẩn);",
            "so sánh hai cách bằng **bootstrap ghép cặp** 2.000 lần trên cùng các lần dự đoán / yêu cầu, ghi khoảng tin "
            "cậy 95 %; dấu * nghĩa là khoảng không chứa 0."])
    t.doan("Bài toán gợi ý điểm tiếp theo trên C gồm 2.994 lần dự đoán (trung bình 69 ứng viên mỗi lần), trong đó 2.538 "
           "từ hành trình tour, 395 từ du khách tự đi (YFCC) và 61 từ ảnh Commons.")

    # ================================================================ 4.3
    t.tieu_de("4.3. Mô-đun 1: gợi ý điểm đến tiếp theo", 2)
    t.tieu_de("4.3.1. So sánh với các phương pháp cơ sở", 3)
    t.bang([["Phương pháp", "Hit@1", "Hit@5", "Hit@10", "MRR", "NDCG@10"],
            ["**LightGBM LambdaMART (đề xuất)**", "0,428", "0,778", "0,894", "0,580", "**0,651**"],
            ["Markov (điểm hay đi tiếp)", "0,376", "0,692", "0,812", "0,519", "0,582"],
            ["Cùng chuyến (đồng xuất hiện)", "0,305", "0,687", "0,827", "0,470", "0,549"],
            ["Phổ biến", "0,202", "0,564", "0,724", "0,368", "0,442"],
            ["Nội dung (cosine TF-IDF)", "0,204", "0,501", "0,667", "0,343", "0,407"],
            ["Gần nhất", "0,118", "0,329", "0,485", "0,238", "0,279"]],
           [6.0, 2.0, 2.0, 2.0, 2.0, 2.0], "Gợi ý điểm tiếp theo trên tập C (2.994 lần dự đoán; `hanh_vi_toan_quoc.md`)",
           so_canh_phai=(1, 2, 3, 4, 5))
    t.doan("LightGBM vượt mọi phương pháp cơ sở; so với Markov – phương pháp cơ sở mạnh nhất – NDCG@10 tăng 0,069 và "
           "Hit@1 tăng 5,2 điểm phần trăm. Mô hình hơn Markov ở 26/32 vùng.")
    t.tieu_de("4.3.2. Phân tích theo nguồn dữ liệu và độ dài ngữ cảnh", 3)
    t.bang([["Nhóm trên C", "Số lần", "LightGBM", "Markov", "Gần nhất", "Phổ biến"],
            ["Hành trình tour", "2.538", "0,688", "0,622", "0,260", "0,472"],
            ["Du khách tự đi (YFCC)", "395", "0,453", "0,380", "0,379", "0,292"],
            ["Ảnh Commons", "61", "0,393", "0,248", "**0,426**", "0,166"],
            ["Biết 1 điểm (k = 1)", "1.314", "0,619", "0,559", "0,267", "0,430"],
            ["Biết ≥ 3 điểm", "934", "0,696", "0,610", "0,322", "0,463"]],
           [5.2, 2.0, 2.2, 2.2, 2.2, 2.2], "NDCG@10 theo nguồn và theo số điểm đã biết", so_canh_phai=(1, 2, 3, 4, 5))
    t.doan("Mô hình mạnh nhất trên hành trình tour – nguồn chiếm 77 % dữ liệu huấn luyện – và vẫn hơn Markov rõ trên "
           "du khách tự đi (+0,073). Cần nêu trung thực: với 61 lần dự đoán từ ảnh Commons, LightGBM **không** hơn cách "
           "chọn điểm gần nhất (0,393 so với 0,426). Ngữ cảnh càng dài, mô hình càng hơn Markov, nhờ nhóm đặc trưng thích "
           "nghi trong phiên.")
    t.tieu_de("4.3.3. Ablation các nhóm đặc trưng", 3)
    t.bang([["Biến thể", "NDCG@10", "Chênh so với đầy đủ"],
            ["Đầy đủ (22 đặc trưng)", "0,651 ± 0,003", "–"],
            ["Bỏ đặc trưng nội dung", "0,638 ± 0,004", "−0,013"],
            ["Chỉ hành vi tập thể", "0,602 ± 0,007", "−0,049"],
            ["Bỏ thích nghi trong phiên", "0,601 ± 0,001", "−0,050"]],
           [7.0, 4.5, 4.5], "Ablation mô hình gợi ý điểm tiếp theo trên C", so_canh_phai=(1, 2))
    t.tieu_de("4.3.4. So sánh thuật toán xếp hạng", 3)
    t.bang([["Thuật toán (cùng 22 đặc trưng)", "NDCG@10 trên C", "Chênh so với LightGBM"],
            ["XGBoost rank:ndcg", "0,653", "+0,004 [+0,000; +0,007]*"],
            ["LightGBM LambdaMART", "0,651", "–"],
            ["CatBoost YetiRank", "0,648", "−0,001 [−0,005; +0,003]"],
            ["XGBoost rank:pairwise", "0,647", "−0,005 [−0,009; +0,000]"],
            ["LightGBM phân loại từng điểm", "0,643", "−0,004 [−0,009; +0,001]"],
            ["MLP", "0,630", "−0,015 [−0,021; −0,009]*"],
            ["Hồi quy logistic", "0,608", "−0,043 [−0,050; −0,036]*"]],
           [6.4, 3.6, 6.0], "Các thuật toán xếp hạng trên cùng đặc trưng (`so_sanh_mo_hinh.md`)", so_canh_phai=(1, 2))
    t.doan("Các mô hình cây tăng cường cho kết quả gần như bằng nhau (chênh ≤ 0,005); LightGBM được giữ vì huấn luyện "
           "nhanh gấp 3,5 lần XGBoost (11 so với 38 giây). Giới hạn nằm ở đặc trưng và dữ liệu, không ở thuật toán.")
    t.tieu_de("4.3.5. So sánh với mô hình tuần tự học sâu", 3)
    t.doan("Để trả lời câu hỏi mô hình tuần tự – hướng phổ biến trong các nghiên cứu gợi ý điểm tiếp theo – có tốt hơn "
           "không, đồ án huấn luyện **SASRec** (Transformer tự chú ý) và **GRU4Rec** trên đúng các lần dự đoán và tập ứng "
           "viên của LightGBM, với hai biến thể: chỉ dùng mã địa điểm (bản gốc), và thêm thông tin phụ (vectơ nội dung "
           "PhoBERT, nhãn chủ đề, nhóm) cùng độ lệch học được theo khoảng cách từ điểm vừa ghé (ý tưởng của các mô hình "
           "GeoSAN, STAN). Lưới 32 cấu hình chọn trên B; mô hình tốt nhất còn được dùng làm 3 đặc trưng bổ sung cho "
           "LightGBM (mô hình lai; đặc trưng trên A tính out-of-fold).")
    t.bang([["Phương pháp", "NDCG@10 trên C", "Chênh so với LightGBM"],
            ["**LightGBM + SASRec (mô hình lai)**", "**0,657 ± 0,005**", "**+0,010 [+0,005; +0,015]***"],
            ["LightGBM (22 đặc trưng)", "0,651 ± 0,003", "–"],
            ["Markov", "0,582", "−0,069*"],
            ["SASRec + nội dung + khoảng cách", "0,579 ± 0,010", "−0,063*"],
            ["GRU4Rec + nội dung + khoảng cách", "0,577 ± 0,003", "−0,066*"],
            ["SASRec (chỉ mã địa điểm)", "0,466 ± 0,002", "−0,180*"],
            ["GRU4Rec (chỉ mã địa điểm)", "0,467 ± 0,003", "−0,183*"]],
           [6.6, 3.8, 5.6], "Mô hình tuần tự và mô hình lai trên C (`so_sanh_tuan_tu.md`)", so_canh_phai=(1, 2))
    t.doan("Với khoảng chín nghìn tình huống huấn luyện và 1.301 địa điểm (nhiều điểm hiếm), mô hình tuần tự chỉ dùng mã "
           "địa điểm chỉ hơn xếp theo độ phổ biến; thêm thông tin phụ và khoảng cách đưa chúng lên ngang Markov nhưng vẫn "
           "kém LightGBM rõ. Đây là bằng chứng cho lựa chọn mô hình cây ở Chương 3. Tuy vậy, điểm của SASRec mang tín "
           "hiệu bổ sung: mô hình lai hơn LightGBM có ý nghĩa thống kê (chọn theo quy tắc đặt trước trên B: 0,647 so với "
           "0,638), rõ nhất ở du khách tự đi (0,462 so với 0,453) và ở đầu hành trình. Ứng dụng dùng mô hình lai cho nút "
           "“Đổi” (gợi ý điểm thay thế), chạy bằng NumPy trong 4–26 ms.")

    # ================================================================ 4.4
    t.tieu_de("4.4. Mô-đun 2: so khớp câu với địa điểm", 2)
    t.tieu_de("4.4.1. Trên câu người dùng", 3)
    t.doan("Tập test 80 câu người dùng có gán nhãn (mục 2.3.3; Đà Nẵng – Hội An, Huế), 156 địa điểm đã rà tay, xếp hạng trong vùng của câu "
           "(`chung_cat_nguoi_dung.md`). Ngoài cấu hình có máy chủ e5, đồ án chưng cất e5 thành mô hình nhỏ chạy "
           "trên CPU, dùng khi không có máy chủ và cho câu gõ không dấu. Bảng không dùng bước xếp hạng lại để so sánh "
           "công bằng giữa các cách.")
    t.bang([["Cách", "Có dấu: nDCG@5", "Có dấu: P@1", "Không dấu: nDCG@5", "Không dấu: P@1"],
            ["e5 tinh chỉnh + TF-IDF", "**0,734**", "**0,637**", "0,619", "**0,537**"],
            ["Mô hình chưng cất + TF-IDF bỏ dấu", "0,684", "0,575", "**0,660**", "**0,537**"],
            ["Chỉ TF-IDF (có dấu)", "0,623", "0,487", "0,251", "0,188"]],
           [5.8, 2.6, 2.4, 2.8, 2.4], "So khớp câu người dùng (80 câu test)", so_canh_phai=(1, 2, 3, 4))
    t.doan("e5 tinh chỉnh kết hợp TF-IDF tốt nhất với câu có dấu. Với câu không dấu, mô hình chưng cất cao hơn e5 "
           "(+0,041 [−0,009; +0,090]) nhưng chưa có ý nghĩa thống kê trên 80 câu; ứng dụng vẫn dùng mô hình chưng cất cho "
           "câu không dấu vì quy tắc chọn đặt trước dựa trên tập val câu tour (MRR câu không dấu 0,488 so với 0,466 – "
           "`tim_kiem_chung_cat.md`). So với chỉ TF-IDF, câu không dấu tăng từ 0,251 lên 0,660 (+0,409 [+0,316; +0,503]*).")
    t.doan("Trên chính tập này, PhoBERT bản đầu dùng trước đây đạt nDCG@5 0,790 với câu có dấu, cao hơn e5. Đo trong "
           "đúng cấu hình ứng dụng (có xếp hạng lại), e5 kém PhoBERT bản đầu 0,033 [−0,064; −0,004]* (`cosine_app_e5.md`). "
           "Đồ án vẫn chọn e5 vì 80 câu này chỉ thuộc các vùng mà PhoBERT bản đầu được tinh chỉnh riêng, trong khi ứng dụng "
           "phục vụ 33 vùng và e5 tốt hơn rõ trên câu tour toàn quốc (mục 4.4.2). Hạn chế: 80 câu, do tác giả viết, ít "
           "vùng – khoảng tin cậy rộng; tập này đã được dùng ở các vòng so sánh trước khi đổi sang e5 nên các số đo e5 "
           "ở mục này **chưa đo sạch** (mục 4.8.2).")
    t.tieu_de("4.4.2. So sánh các mô hình nhúng trên dữ liệu toàn quốc", 3)
    t.doan("Đồ án so sánh 15 mô hình nhúng trên ba loại câu test: 3.634 câu mô tả tour của 33 vùng (MRR), 103 câu tổng "
           "hợp của 30 vùng và 80 câu người dùng (nDCG@5). Mọi mô hình được kết hợp TF-IDF với trọng số chọn "
           "trên tập phát triển tương ứng; sáu bản tinh chỉnh dùng chung công thức ở mục 2.5.3. Bảng dưới đây nêu các mô hình "
           "chính (bảng đủ 15 mô hình và chi tiết từng mô hình: `vong3_ket_qua_tung_mo_hinh.md`).")
    t.bang([["Mô hình (+ TF-IDF)", "MRR câu tour", "nDCG@5 câu tổng hợp", "nDCG@5 câu người dùng"],
            ["**e5 tinh chỉnh toàn quốc (ứng dụng)**", "**0,741***", "0,771", "**0,618**"],
            ["Halong tinh chỉnh toàn quốc", "0,738*", "0,738", "0,601"],
            ["PhoBERT bản đầu + tinh chỉnh toàn quốc", "0,734*", "**0,788**", "0,616"],
            ["PhoBERT bkai tinh chỉnh toàn quốc", "0,734*", "0,779", "0,556"],
            ["dangvantuan tinh chỉnh toàn quốc", "0,730*", "0,762", "0,591"],
            ["gte-multilingual tinh chỉnh toàn quốc", "0,727*", "0,764", "0,570"],
            ["PhoBERT bản đầu (mốc)", "0,696", "0,765", "0,608"],
            ["bge-m3 (không tinh chỉnh)", "0,698", "0,738", "0,578"],
            ["multilingual-e5-base (không tinh chỉnh)", "0,688", "0,719", "0,573"],
            ["Chỉ TF-IDF", "0,641", "0,642", "0,498"]],
           [6.4, 3.0, 3.3, 3.3], "Các mô hình nhúng trên dữ liệu toàn quốc (`cosine_vong3_tong_hop.md`); * = khác "
           "PhoBERT bản đầu có ý nghĩa (bootstrap ghép cặp 2.000 lần)", so_canh_phai=(1, 2, 3))
    W.HINH = os.path.join(W.HERE, "bao_cao", "hinh_so_sanh")
    t.hinh("h2_vong3_cot_mo_hinh_chinh.png", "So sánh các mô hình nhúng chính trên ba loại câu test", 15.5)
    t.doan("Sáu bản tinh chỉnh toàn quốc đều hơn PhoBERT bản đầu có ý nghĩa trên câu mô tả tour; e5 tinh chỉnh cao "
           "nhất (0,741, +0,045 [+0,035; +0,055]*), và tinh chỉnh nâng e5 từ 0,688 lên 0,741. Trên câu tổng hợp và câu "
           "người dùng, không bản nào khác PhoBERT bản đầu có ý nghĩa. Vì ứng dụng phục vụ toàn quốc, đồ án chọn e5 "
           "tinh chỉnh – mô hình tốt nhất trên thước đo phủ cả 33 vùng – cho ứng dụng; e5 cũng cho kết quả ổn định qua "
           "các lần chạy lại, trong khi một số bản PhoBERT dao động do tính toán trên GPU không tất định.")
    t.doan("Cần đọc bảng với hai lưu ý: câu tổng hợp do mô hình ngôn ngữ viết, **không phải câu của người thật**; và vòng "
           "so sánh này chạy sau khi các tập test đã được dùng ở những vòng trước, nên kết quả **chưa đo sạch** – dùng để "
           "mô tả và chọn mô hình, chưa phải bằng chứng độc lập. Khoảng cách giữa các bản tinh chỉnh (0,727–0,741) cũng "
           "nhỏ so với khoảng cách giữa có và không tinh chỉnh.")

    t.tieu_de("4.4.3. So sánh trên câu mô tả tour", 3)
    t.doan("Câu mô tả tour (đã che tên địa điểm) là dữ liệu chính dùng để tinh chỉnh mô hình nhúng (mục 2.3.3, 2.5.2), nên "
           "đây là phép đo đúng miền nhất. Tập test gồm 3.634 câu của 33 vùng, thuộc các nhóm tour không xuất hiện trong "
           "tập huấn luyện; với mỗi câu, mọi địa điểm cùng vùng được xếp hạng và ghi vị trí của địa điểm đúng. Bảng dưới "
           "đây nêu đủ 15 mô hình (mỗi mô hình kết hợp TF-IDF với trọng số chọn trên tập val, như Bảng 4.8), thêm R@k – tỉ "
           "lệ câu có địa điểm đúng nằm trong k kết quả đầu (`vong3_cau_tour.md`).")
    t.bang([["Mô hình (+ TF-IDF)", "MRR", "R@1", "R@5", "R@10", "Chênh MRR so với bản cũ (KTC 95 %)"],
            ["**e5 tinh chỉnh toàn quốc (ứng dụng)**", "**0,741**", "**0,630**", "**0,881**", "0,934", "+0,045 [+0,035; +0,055]*"],
            ["Halong tinh chỉnh toàn quốc", "0,738", "0,624", "0,879", "0,933", "+0,042 [+0,032; +0,052]*"],
            ["PhoBERT bản đầu + tinh chỉnh toàn quốc", "0,734", "0,618", "0,879", "**0,935**", "+0,038 [+0,027; +0,048]*"],
            ["PhoBERT bkai tinh chỉnh toàn quốc", "0,734", "0,620", "0,878", "0,934", "+0,038 [+0,028; +0,048]*"],
            ["dangvantuan tinh chỉnh toàn quốc", "0,730", "0,614", "0,869", "0,928", "+0,033 [+0,023; +0,044]*"],
            ["gte-multilingual tinh chỉnh toàn quốc", "0,727", "0,609", "0,878", "0,934", "+0,031 [+0,021; +0,041]*"],
            ["bge-m3 (không tinh chỉnh)", "0,698", "0,577", "0,852", "0,916", "+0,002 [−0,008; +0,012]"],
            ["PhoBERT bản đầu (mốc)", "0,696", "0,551", "**0,881**", "0,930", "–"],
            ["PhoBERT bkai (không tinh chỉnh)", "0,696", "0,552", "0,875", "0,931", "−0,001 [−0,007; +0,006]"],
            ["AITeamVN v1 (không tinh chỉnh)", "0,692", "0,575", "0,838", "0,912", "−0,004 [−0,015; +0,006]"],
            ["Halong (không tinh chỉnh)", "0,690", "0,547", "0,863", "0,919", "−0,006 [−0,014; +0,001]"],
            ["multilingual-e5-base (không tinh chỉnh)", "0,688", "0,546", "0,870", "0,927", "−0,008 [−0,015; −0,0003]*"],
            ["AITeamVN v2 (không tinh chỉnh)", "0,688", "0,548", "0,863", "0,921", "−0,008 [−0,016; −0,0004]*"],
            ["gte-multilingual-base (không tinh chỉnh)", "0,684", "0,542", "0,860", "0,919", "−0,012 [−0,019; −0,004]*"],
            ["dangvantuan (không tinh chỉnh)", "0,681", "0,536", "0,869", "0,929", "−0,015 [−0,023; −0,008]*"],
            ["Chỉ TF-IDF", "0,641", "0,487", "0,842", "0,913", "−0,055 [−0,063; −0,047]*"]],
           [5.6, 1.4, 1.4, 1.4, 1.4, 4.8], "15 mô hình nhúng trên 3.634 câu mô tả tour test, 33 vùng (`vong3_cau_tour.md`); "
           "* = khác PhoBERT bản đầu có ý nghĩa (bootstrap ghép cặp 2.000 lần)", so_canh_phai=(1, 2, 3, 4, 5))
    t.hinh("h2_vong3_cau_tour.png", "MRR trên câu mô tả tour trước (chấm rỗng) và sau (chấm đặc) khi tinh chỉnh toàn quốc", 15)
    t.doan("Ba nhận xét rút ra từ bảng và hình:")
    t.gach(["**Tinh chỉnh quan trọng hơn chọn mô hình nền.** Không tinh chỉnh, các mô hình nằm sát nhau quanh 0,68–0,70 "
            "và không hơn PhoBERT bản đầu (bge-m3, tốt nhất nhóm này, chỉ +0,002, không có ý nghĩa); bốn mô hình còn kém "
            "có ý nghĩa. Sau khi tinh chỉnh cùng một công thức, cả sáu mô hình lên 0,727–0,741 và đều hơn bản cũ có ý "
            "nghĩa. Khoảng cách giữa các bản tinh chỉnh (khoảng 0,014) nhỏ hơn nhiều so với mức tăng do tinh chỉnh "
            "(khoảng 0,04–0,05).",
            "**Mức tăng nằm chủ yếu ở vị trí đầu tiên.** R@1 của e5 tinh chỉnh là 0,630 so với 0,551 của bản cũ (thêm "
            "khoảng 8 câu đúng ngay ở vị trí đầu trên mỗi 100 câu), trong khi R@5 bằng nhau (0,881) và R@10 gần như bằng "
            "nhau (0,934 so với 0,930). Nghĩa là các mô hình đều đã đưa được địa điểm đúng vào nhóm đầu; tinh chỉnh giúp "
            "xếp nó lên đúng vị trí số một – điều quan trọng với ứng dụng vì người dùng thường chỉ xem vài kết quả đầu.",
            "**e5 tinh chỉnh cao nhất nhưng không vượt hẳn.** e5 dẫn đầu MRR và R@1, nhưng hơn Halong và hai bản PhoBERT "
            "tinh chỉnh chỉ 0,003–0,008; bảng không kiểm định chênh lệch giữa các bản tinh chỉnh với nhau, nên chỉ có thể "
            "nói e5 thuộc nhóm tốt nhất trên câu tour. Lý do chọn e5 cho ứng dụng được trình bày ở mục 4.4.2."])
    t.doan("Lưu ý: kết quả mục này thuộc vòng so sánh **chưa đo sạch** (mục 4.8.2) và câu tour là câu công ty viết để mô "
           "tả hoạt động, khác cách người dùng diễn đạt mong muốn – vì vậy kết quả trên câu tour cao không bảo đảm kết quả "
           "tương ứng trên câu người dùng (mục 4.4.1, 4.4.2).")
    t.tieu_de("4.4.4. Tìm vùng theo câu ngắn", 3)
    t.doan("Trên câu mô tả tour ngắn 5–8 từ (362 câu test, `tim_vung.md`, đo lại sau khi đổi sang e5), cấu hình của "
           "ứng dụng đạt MRR 0,452 và Hit@6 0,669 (bản PhoBERT trước đó: 0,429 và 0,635), cao hơn chỉ TF-IDF (0,418), "
           "chỉ e5 (0,418), phổ biến (0,214) và ngẫu nhiên (0,121). Cấu hình chọn lại trên val (K = 1, có cộng độ phổ "
           "biến vùng) không hơn cấu hình đang dùng (−0,009 [−0,027; +0,010]) nên ứng dụng giữ nguyên. Đây là giới hạn của tập "
           "đánh giá: câu tour mô tả hoạt động, khác câu ý định người dùng gõ (“tôi muốn đi biển”); cần câu người dùng "
           "thật để chọn cấu hình tiếp.")

    # ================================================================ 4.5
    t.tieu_de("4.5. Các mô hình hỗ trợ", 2)
    t.doan("Mục này đánh giá các mô hình hỗ trợ trực tiếp cho việc chọn nơi đi và hiểu yêu cầu. Hai mô-đun phụ mô tả ở "
           "Chương 3 – ước lượng độ đáng đi cho điểm lấy từ nguồn mở (danh mục mở rộng) và cá nhân hóa trong phiên – không "
           "được trình bày riêng trong chương này để tập trung vào hai mô-đun chính và bộ lập lịch.")
    t.tieu_de("4.5.1. Gợi ý vùng theo tháng", 3)
    t.bang([["Phương pháp", "Hit@1", "Hit@5", "MRR", "NDCG@10"],
            ["**LightGBM**", "0,223", "0,638", "0,409", "**0,495**"],
            ["LightGBM bỏ đặc trưng khí hậu", "0,216", "0,635", "0,405", "0,492"],
            ["Markov vùng trước", "0,167", "0,548", "0,339", "0,432"],
            ["Phổ biến theo kiểu chuyến đi", "0,136", "0,515", "0,309", "0,399"],
            ["Phổ biến", "0,129", "0,460", "0,290", "0,373"]],
           [6.4, 2.4, 2.4, 2.4, 2.4], "Gợi ý vùng trên 1.532 lần chọn thật (`goi_y_vung.md`)", so_canh_phai=(1, 2, 3, 4))
    t.doan("Mô hình hơn mọi phương pháp cơ sở, nhưng đặc trưng khí hậu chỉ đóng góp 0,003 – lựa chọn vùng của du khách "
           "chủ yếu theo độ nổi tiếng và vùng đã đến, ít theo thời tiết của tháng.")
    t.tieu_de("4.5.2. “Người đến đây cũng đi”", 3)
    t.doan("Trên 3.572 truy vấn bỏ-một ở C (`lien_quan.md`), lọc cộng tác item-to-item đạt NDCG@5 0,596, hơn phổ biến "
           "(0,501) và chỉ nhúng mô tả (0,333) có ý nghĩa. LightGBM trên cùng thống kê (0,599) không hơn xác suất có điều "
           "kiện P(j | i) có ý nghĩa, nên ứng dụng dùng công thức đơn giản hơn.")
    t.tieu_de("4.5.3. Hiểu câu yêu cầu", 3)
    t.bang([["Bộ câu", "Số câu", "Đúng hoàn toàn", "Sở thích", "Không thích", "Các trường còn lại"],
            ["Bộ câu 1 (tác giả, đã dùng khi sửa)", "47", "87,2 %", "91,5 %", "95,7 %", "≥ 97,9 %"],
            ["Bộ câu 2 (tác giả, đã dùng khi sửa)", "24", "83,3 %", "91,7 %", "100 %", "≥ 95,8 %"],
            ["**Bộ câu độc lập**", "30", "**60,0 %**", "**63,3 %**", "86,7 %", "100 %"]],
           [5.4, 1.6, 2.4, 2.0, 2.2, 2.4], "Bộ hiểu câu học máy (`hieu_cau_ml.py`)", so_canh_phai=(1, 2, 3, 4, 5))
    t.doan("**Hiểu sở thích v2.** Để đo trên câu thật sự độc lập, đồ án lấy câu người dùng từ bộ dữ liệu chatbot du lịch "
           "công khai (HuggingFace, viết độc lập với đồ án), gán nhãn trước khi chạy mô hình; đợt 1 (160 câu) để phát triển, "
           "mã nguồn và tham số được đóng băng (mã băm md5) trước khi lấy đợt kiểm tra. Bản v2 kết hợp theo loại câu: câu mô tả "
           "chuyến đi giữ mô hình học máy và thêm nhóm chắc chắn từ từ khóa miền du lịch; câu hỏi tự do dùng từ khóa kèm bộ "
           "chặn câu hỏi thủ tục. Trên 120 câu kiểm tra sạch (TEST3): đúng hoàn toàn 50,0 % → **66,7 %** (+16,7 [+6,7; +26,7]*), "
           "ở câu có nói sở thích 38,5 % → **94,9 %**; tỉ lệ đoán ra sở thích ở câu hỏi thủ tục chưa giảm (~47 %) – phần lớn do từ "
           "khóa nằm trong *tên tour* (“tour Châu Đốc – Núi Cấm – Rừng Tràm”). Bản tiếp theo bỏ tên sản phẩm trước khi tìm "
           "bằng chứng, phát triển trên đợt 1–3, đóng băng rồi đo một lần trên **TEST4** (120 câu mới): đúng hoàn toàn 67,5 % "
           "→ **76,7 %** (+9,2 [+3,3; +15,8]*), đoán bừa 42,7 % → **26,7 %** (`so_thich_test4.md`). Lỗi còn lại trên TEST4 "
           "chủ yếu do “hồ sơ / hồ bơi” bị đọc là *hồ* (thiên nhiên); bản sửa lỗi này đóng băng rồi đo một lần trên "
           "**TEST5** (120 câu mới, seed 2030): **83,3 %** so với 75,0 % của bản TEST4 (+8,3 [+3,3; +13,3]*), đoán bừa "
           "32,5 % → **20,5 %** (`so_thich_test5.md`); lỗi còn lại: tên tour có “Show …”, “hồ bơi” trong một số câu, câu "
           "kể lại chuyến đi. Lần thử đầu "
           "chọn tham số chỉ trên câu chatbot đã làm câu chuyến đi tụt 91,5 % → 70,2 % và bị loại – lý do phải chọn trên hai "
           "miền (`so_thich_v2.md`).")
    t.doan("Hai bộ câu đầu đã được dùng nhiều lần khi sửa mô hình nên kết quả lạc quan. Trên bộ 30 câu độc lập (đo lại một "
           "lần bằng mô hình hiện tại, không chỉnh mô hình theo bộ này), mọi trường có cấu trúc – địa điểm, số ngày, số "
           "đêm, ngân sách, số người, nhịp đi – đều đúng 100 %; lỗi tập trung ở **phân loại sở thích** (63,3 %), ví dụ "
           "“thích cà phê và đồi thông” chỉ nhận ra “ẩm thực”. Nguyên nhân là bộ phân loại học trên câu sinh từ mẫu "
           "(F1 nhóm sở thích 0,477 khi kiểm định chéo theo cụm gốc, `toi_uu_hieu_cau.md`).")

    # ================================================================ 4.6
    t.tieu_de("4.6. Đánh giá bộ lập lịch", 2)
    t.doan("Lịch trình được so với ngày tour thật của tập đánh giá bằng **độ giống tour** (Jaccard lớn nhất giữa tập điểm "
           "của một ngày lịch và một ngày tour cùng vùng), cùng độ phủ “điểm phải đi”, số điểm mỗi ngày và quãng đường "
           "theo đường bộ OSRM.")
    t.tieu_de("4.6.1. Lịch một ngày", 3)
    t.bang([["Cách xếp (biết điểm đầu, xếp n − 1 điểm)", "Jaccard", "Độ phủ", "Km"],
            ["LightGBM chọn lần lượt (không tối ưu)", "0,358", "0,451", "63,7"],
            ["Tham lam động: LightGBM chấm lại sau mỗi điểm", "0,351", "0,447", "51,4"],
            ["OR-Tools, phần thưởng LightGBM tĩnh", "0,326", "0,437", "43,1"],
            ["OR-Tools, phần thưởng Markov", "0,289", "0,399", "84,8"],
            ["OR-Tools, phần thưởng độ phổ biến", "0,256", "0,344", "26,0"]],
           [8.2, 2.4, 2.4, 2.0], "Lịch một ngày trên 820 ngày đi thật của C (`lap_lich_toan_quoc.md`, `lap_lich_dong.md`)",
           so_canh_phai=(1, 2, 3))
    t.doan("Đưa điểm LightGBM vào bộ tối ưu làm lịch giống ngày đi thật hơn dùng độ phổ biến: +0,069 [+0,050; +0,089]*; "
           "chấm lại sau mỗi điểm còn tăng thêm +0,026* so với phần thưởng tĩnh.")
    t.tieu_de("4.6.2. Mức cả ứng dụng – toàn quốc và lập lịch tuần tự", 3)
    t.doan("Trên 20 vùng có đủ ngày tour ở C (120 lịch 2–3 ngày mỗi cấu hình). Ngoài các ablation, đồ án thử **lập lịch "
           "tuần tự**: sau khi giải một ngày, chấm lại điểm mô hình theo ngữ cảnh lịch vừa lập rồi giải lại (số vòng T và "
           "trọng số λ chọn trên B: T = 2, λ = 1). Số liệu đo trên dữ liệu đã rà soát và bộ lập lịch đã sửa lỗi (mục 4.6.4).")
    t.bang([["Cấu hình", "Giống tour", "Phủ phải đi", "Km giữa điểm / ngày", "Ngày ≤ 1 điểm", "Giây / lịch"],
            ["Đầy đủ (ứng dụng)", "0,443", "0,887", "48,7", "2,1 %", "5,3"],
            ["Lập lịch tuần tự", "0,435", "0,883", "45,1", "2,5 %", "10,8"],
            ["Bỏ mô hình hành vi", "0,440", "0,890", "48,5", "3,3 %", "4,6"],
            ["Chỉ phổ biến + luật", "0,463", "0,883", "45,2", "0,8 %", "4,5"]],
           [4.4, 2.2, 2.3, 2.8, 2.3, 2.0], "Mức cả ứng dụng trên 20 vùng, tập C (`lap_lich_tuan_tu.md`; bộ giải tất định, "
           "W_KM = 0,003, chọn rồi chia lại – mục 4.6.5; thời gian đo khi chạy song song 3 tiến trình)",
           so_canh_phai=(1, 2, 3, 4, 5))
    t.gach(["**Học máy không giúp ở mức lịch nhiều ngày.** So với *chỉ phổ biến + luật*, ứng dụng đầy đủ **kém** hơn: giống "
            "tour −0,020 [−0,038; −0,003]*, mỗi ngày đi thêm 3,5 km [+1,3; +5,9]*. Bỏ riêng mô hình hành vi không khác biệt "
            "(km −0,2 [−3,0; +2,4], giống tour −0,003). Lưới trọng số trên B cũng cho thấy phạt ma trận cùng ngày "
            "(w_cung > 0) luôn làm lịch xa hơn.",
            "Lập lịch tuần tự không cải thiện độ giống tour (−0,008), gọn hơn 3,6 km/ngày [−5,8; −1,3]* nhưng chậm 2,0 lần – "
            "ứng dụng giữ cách chấm tĩnh.",
            "Số liệu đã đổi qua các lần chạy khi dữ liệu và bộ lập lịch được sửa (bỏ riêng mô hình hành vi: +4,5* → +3,1* → "
            "+1,6* → +0,4 → −0,4 → −0,3 → −0,2 km/ngày). Kết luận vững qua mọi lần: giống tour bão hòa (0,43–0,46), học máy không tạo khác biệt "
            "có lợi so với độ nổi tiếng + luật thực tế.",
            "Đóng góp đo được của học máy nằm ở các bài toán khác: gợi ý điểm tiếp theo / thay thế, gợi ý vùng, so khớp câu "
            "(mục 4.3–4.5)."])
    t.doan("**Chọn lại trọng số theo độ gọn** (đo khi W_KM = 0,001). Chọn trên B với quy tắc đặt trước được w_hv = 2, w_cung "
           "= 0; trên C so với chỉ phổ biến + luật **−7,9 km/ngày [−10,1; −5,8]*** nhưng **phủ điểm phải đi −0,123*** – "
           "lịch gọn hơn một phần vì bỏ điểm nổi tiếng ở xa (`chon_trong_so_gon.md`); không đưa vào mặc định.")
    t.doan("**Mô hình “bao gồm” – sửa mục tiêu học** (`bao_gom.md`, quy tắc đặt trước trong "
           "`mo_hinh_bao_gom.py`). Giả thuyết: mô hình hành vi học “điểm ghé ngay sau”, còn lịch nhiều ngày cần “điểm nào nằm "
           "trong một ngày tour của vùng”. Mô hình mới là LightGBM LambdaMART, mỗi nhóm là một ngày tour thật, nhãn là điểm có "
           "trong ngày, đặc trưng tĩnh (số ngày tour đếm loại trừ chính ngày đó, số người chụp ảnh, nhóm, thẻ, thời lượng, "
           "giá, khoảng cách tới tâm vùng). Xếp hạng điểm của ngày tour B: NDCG@10 0,666, so với đếm số ngày tour 0,657 và "
           "công thức nổi tiếng đang dùng 0,623. Trên B, quy tắc chọn cấu hình chỉ dùng điểm bao gồm (w_hv = 1, w_cung = 0); "
           "báo cáo một lần trên C:")
    t.bang([["Cấu hình (C, 120 lịch)", "Giống tour", "Phủ phải đi", "Điểm/ngày", "Km/ngày"],
            ["Đầy đủ (trước)", "0,443", "0,887", "4,77", "48,7"],
            ["Chỉ phổ biến + luật", "0,463", "0,883", "4,48", "45,2"],
            ["Bao gồm (w_hv 0,5, w_cung 0,3)", "0,460", "0,912", "4,61", "50,2"],
            ["**Bao gồm (w_hv 1, w_cung 0) – chọn**", "**0,496**", "**0,926**", "4,13", "**44,9**"]],
           [6.0, 2.4, 2.6, 2.4, 2.4], "Mô hình “bao gồm” ở mức lịch nhiều ngày (`bao_gom.md`)", so_canh_phai=(1, 2, 3, 4))
    t.gach(["So với chỉ phổ biến + luật: giống tour **+0,033 [+0,016; +0,051]***, phủ điểm phải đi **+0,043 [+0,025; "
            "+0,062]***, km −0,3 [−3,7; +2,8]; so với cách trước: +0,053*, +0,039*, −3,8 km*. Lần đầu học máy có lợi ở lịch "
            "nhiều ngày – nguyên nhân trước đó là **mục tiêu học lệch**, không phải thiếu dữ liệu.",
            "Đánh đổi: ít điểm hơn (−0,34 điểm/ngày*). Jaccard có lợi khi số điểm gần cỡ ngày tour nên một phần mức tăng "
            "có thể đến từ đây; phủ điểm phải đi vẫn tăng nên không chỉ do cỡ tập. Mô hình chủ yếu dùng số ngày tour – thực "
            "chất là độ phổ biến theo tour được học cho đúng mục tiêu.",
            "Ứng dụng web dùng cấu hình này cho lịch từ 2 ngày; lịch 1 ngày, nút “Đổi” và gợi ý giữ mô hình hành vi."])
    t.tieu_de("4.6.3. Lập lịch cả chuyến một lần", 3)
    t.doan("Mô hình team orienteering cho cả chuyến (mỗi ngày một “xe”, ngân sách chung) được so với cách lập tham lam "
           "từng ngày trên 36 yêu cầu ở C (`so_sanh_ca_chuyen.md`). Khi tìm được lời giải, cách cả chuyến ngang về độ giống "
           "tour (0,459 so với 0,465) và đi ít hơn 4,4 km/ngày, nhưng **9/36 yêu cầu ra lịch rỗng** trong giới hạn thời "
           "gian; ứng dụng giữ cách tham lam từng ngày.")
    t.tieu_de("4.6.4. Rà soát dữ liệu và tác dụng của AI theo từng vùng", 3)
    t.doan("Khi dùng thử ở Phong Nha, nút “AI đã giúp gì?” cho thấy lịch có AI đi xa hơn 11,5 km/ngày, còn lịch không AI "
           "xếp Hang Sơn Đoòng như một điểm 90 phút – thực tế là tour thám hiểm 4 ngày, toạ độ trong dữ liệu lệch 17 km. "
           "Rà soát toàn quốc (`ra_soat_du_lieu.md`) cho thấy lỗi hệ thống: giá vé ước lượng bằng P75 giá cùng nhóm nên "
           "chợ, chùa, bãi biển bị tính vé (trung vị giá có nguồn của các loại này là 0 đ); một số toạ độ lệch 17–24 km so "
           "với Wikidata; danh mục mở rộng lẫn tin bất động sản, khách sạn, bến xe mang nhãn “Di tích lịch sử”. Sửa bằng "
           "tệp hiệu chỉnh có ghi quy tắc và lý do cho từng dòng (giá theo trung vị có nguồn cùng loại, toạ độ Wikidata, "
           "105 điểm loại khỏi gợi ý). Sau đó đo lại ở từng vùng: 32 vùng × 3 yêu cầu (không sở thích / văn hóa / thiên "
           "nhiên), tháng 11, chỉ dùng khí hậu trung bình để tái lập được; *không AI* = chỉ phổ biến + luật. Cột “sau rà "
           "soát” và đoạn dưới đo lại sau đợt tra giá vé thứ hai (13/11/2026):")
    t.bang([["Chỉ số", "Trước rà soát", "Sau rà soát"],
            ["Km / ngày có AI − không AI [KTC 95 %, theo vùng]", "+1,7 [−0,7; +3,9]", "−1,0 [−4,1; +2,0]"],
            ["Lượt điểm sai dữ liệu được xếp vào lịch", "23 (8 vùng)", "0"],
            ["Chi phí TB có AI (triệu đ, ngân sách 12)", "9,99", "8,87"]],
           [6.5, 4.5, 4.5], "Rà soát dữ liệu và so sánh có / không AI theo 32 vùng (`ai_theo_vung.md`)",
           so_canh_phai=(1, 2))
    t.doan("Rà soát loại hết điểm sai khỏi lịch; về quãng đường, lịch có AI và lịch chỉ dùng độ nổi tiếng + luật không khác "
           "biệt có ý nghĩa – khớp với mục 4.6.2. **Đính chính:** bản đầu của phép đo này (1 yêu cầu mỗi vùng, dùng dự báo "
           "thời tiết thật lúc chạy) cho −5,7 km/ngày [−10,0; −1,5]*; khi dự báo cập nhật và khi đo 3 yêu cầu mỗi vùng, "
           "kết quả không giữ được, nên số đó đã bỏ.")
    t.doan("**Đo lại với cấu hình lịch nhiều ngày mới** (mô hình “bao gồm”, mục 4.6.2; cùng 32 vùng × 3 yêu cầu, *không "
           "AI* vẫn là chỉ phổ biến + luật): km/ngày chênh **+0,1 [−4,5; +4,6]** (trung vị 0,0; 12 vùng đi xa hơn > 2 km/ngày, "
           "12 vùng gọn hơn) – **không khác biệt có ý nghĩa**, khớp kết quả tập C (−0,3 km, n.s.); lịch ít điểm hơn "
           "**−0,17 điểm/ngày [−0,28; −0,08]***; 0 điểm sai dữ liệu; chi phí 8,99 / 9,00 triệu đ. Chênh lệch giữa các vùng "
           "lớn (Nha Trang −26,0 đến Ninh Thuận +23,0 km/ngày) do mỗi vùng chỉ 3 yêu cầu. Phép đo này không có dữ liệu tour "
           "để tính “giống tour”, nên chỉ cho biết cấu hình mới **không làm lịch xa hơn có ý nghĩa** trên toàn quốc; lợi "
           "ích “giống tour / phủ điểm phải đi” chỉ được chứng minh trên tập C.")
    t.doan("**Xác minh vị trí toàn bộ danh mục** (`xac_minh_toan_bo.md`, `ghi_chu_han_che.md` mục 84–85). Mỗi điểm được "
           "đối chiếu ngoại tuyến với Wikidata, GeoNames, OpenStreetMap và Overture (khớp tên ≥ 0,85 trong 2 km); **mọi** "
           "điểm còn bằng chứng yếu (659 điểm) được tra trực tuyến (Wikidata, Nominatim). Kết quả: cả **841 điểm ứng dụng "
           "tự xếp vào lịch đều đã xác minh vị trí** – 155 kiểm tra tay, 683 khớp nguồn bản đồ, 3 điểm còn lại (Sunset Town, "
           "Long Beach ở Phú Quốc, bãi Hùng Thắng ở Hạ Long) kiểm tay toạ độ; 4 điểm tự xếp không xác minh được chuyển sang "
           "ẩn. 566 điểm chỉ có trong danh bạ Overture, không có tour / ảnh và không tìm thấy trên nguồn nào bị loại; 24 "
           "điểm chỉ hiện khi tìm vẫn chỉ khớp Overture nhưng có tour / ảnh thật, được giữ với nhãn “chưa xác minh vị trí”. "
           "Bộ lọc tên trùng (bỏ dấu, bỏ từ chỉ loại, ≤ 1,5 km) tìm 12 cặp, kiểm tay còn 2 cặp trùng thật đã gộp; bản trùng "
           "dịch nghĩa sang tiếng Anh không bắt được bằng quy tắc này. Khi làm, chính bộ so khớp có hai lỗi gây xác nhận "
           "nhầm (trùng mã điểm −1 của danh mục mở rộng; khớp chuỗi con và tên làng GeoNames quá lỏng) – đã sửa, kiểm tay "
           "40 kết quả thì 39 đúng.")
    t.doan("**Giá vé và giờ mở cửa** là phần chưa khắc phục hết. Trong các điểm tự xếp có giá ước lượng > 0, 30 điểm đã "
           "có giá tra web kèm đường dẫn (vd VinWonders Phú Quốc 200.000 → 950.000 đ), 45 điểm kiểm tay là không bán vé, "
           "4 điểm bị loại và 4 bị ẩn. Đợt tra thứ hai cho 92 điểm còn lại tìm được nguồn cho 48 điểm: 47 điểm có giá "
           "(trong đó 3 điểm miễn phí) và 1 điểm bị ẩn vì là một phân khu của VinWonders Nha Trang, dùng chung vé. Các sai "
           "lệch lớn nhất là VinWonders Nha Trang (200.000 → 1.050.000 đ), VinWonders Vũ Yên (200.000 → 650.000 đ) và "
           "Tràng An (50.000 → 300.000 đ, gồm thuyền). Khi các nguồn mâu thuẫn, đồ án lấy mức cao hơn để không làm ngân "
           "sách bị thiếu. Còn 44 điểm vẫn dùng giá ước lượng theo loại vì không tìm được nguồn, hoặc điểm chỉ đi được "
           "theo tour trọn gói; tất cả nguồn đều là trang du lịch, chưa có bảng giá chính thức. Giờ mở cửa chỉ có từ OpenStreetMap cho 51/1.301 điểm và 6 điểm tra web, còn lại là ước "
           "lượng theo loại; giao diện ghi rõ mức tin cậy từng điểm, người dùng gửi báo lỗi và quản trị viên sửa trực tiếp "
           "(trang quản trị của ứng dụng web).")
    t.doan("Cũng trong đợt này, kiểm tra lịch tháng 11 phát hiện và sửa các lỗi của bộ lập lịch, gợi ý vùng và hiểu câu "
           "(`ghi_chu_han_che.md` mục 78–79; 4 phép thử hồi quy mới, 19/19 đạt):")
    t.gach(["**Ngày trống:** cơ chế dự phòng “chia đều ngân sách” bị một điều kiện viết sai bỏ qua ở mọi vùng không chia "
            "khu ở – ngày đầu tiêu gần hết tiền (vd Hạ Long: taxi 3,9 triệu đi Yên Tử), ngày cuối trống. Đã sửa; chọn "
            "phương án ít ngày trống trước rồi mới so tổng điểm thưởng; ngày vẫn trống thì lập lại không lọc “điểm giá trị "
            "thấp”. Mùa mưa bão miền Trung không xếp đảo nhỏ phải đi thuyền (“Hòn …”).",
            "**Biển mùa mưa bão:** luật “không tắm biển mùa mưa bão” chỉ bắt tên bắt đầu bằng “biển / bãi biển” (Bãi Kỳ Co, "
            "Soi Beach lọt qua); điểm biển của 29 vùng toàn quốc không bị giảm ưu tiên khi mưa; giới hạn 1 bãi biển / "
            "ngày cũng chỉ bắt các tên đó (Phú Quốc: 4 bãi ở hai đầu đảo trong 1 ngày). Mức mưa tính tương đối theo vùng "
            "nên Phan Thiết tháng 11 (5 % số ngày mưa to) bị coi như đỉnh mùa mưa – thêm ngưỡng tuyệt đối.",
            "**Gợi ý vùng theo tháng** xếp thuần theo mô hình (du khách thật vẫn đi Đà Nẵng tháng 11), mưa chỉ là nhãn. Nay "
            "xếp tầng theo khí hậu: không nêu sở thích → chỉ đẩy xuống mùa mưa bão miền Trung (tháng 9–12); thích biển → "
            "theo điều kiện tắm biển. Cái giá đo trên tập C của mô hình (`xep_tang_khi_hau.md`): NDCG@10 −0,011 "
            "[−0,016; −0,006]; bản đầu đẩy mọi vùng mùa mưa mất −0,087 nên đã bỏ.",
            "**Tìm theo câu** “leo núi săn mây” ra Cát Tiên, Vũng Tàu (khớp chữ “Mây”, “Núi” trong tên); nay ưu tiên vùng "
            "núi cao xác định bằng khí hậu (nhiệt độ trưa TB năm ≤ 25,7 °C).",
            "**Hiểu câu:** bỏ qua tháng (“đi biển tháng 11”); “gia đình / vợ chồng” không nêu số → 1 người, ngân sách bị "
            "coi là mỗi người; chữ “hai” trong “tháng mười hai” bị đọc thành số người. Đã thêm trường tháng / ngày đi và số "
            "người mặc định có ghi chú; 3 bộ câu thử giữ nguyên kết quả."])

    t.tieu_de("4.6.5. Tối ưu di chuyển cho lịch nhiều ngày", 3)
    t.doan("Cách lập tham lam từng ngày chọn điểm thưởng cao nhất ở bất kỳ đâu trong vùng nên các điểm gần nhau bị tách "
           "ra nhiều ngày: trên C, **32 % số điểm nằm gần tâm của một ngày khác hơn ngày của chính nó**. Bốn hướng được thử, "
           "chọn trên B theo quy tắc đặt trước (tổng km/ngày nhỏ nhất, không giảm phủ điểm phải đi quá 0,02, giống tour "
           "quá 0,005, số điểm / ngày quá 0,2) và báo cáo trên C (`chien_luoc_ngay.md`): (1) **tăng phạt quãng đường** "
           "trong bộ giải từng ngày (W_KM 0,001 → 0,003 / 0,01 / 0,03); (2) **gom cụm trước, xếp sau** – chia ứng viên tốt "
           "nhất thành *số ngày* cụm địa lý cân bằng (k-means giới hạn kích thước), mỗi ngày một cụm; (3) **gom cụm mềm** "
           "(điểm ngoài cụm giảm nửa điểm thưởng); (4) **chọn rồi chia lại** – giữ tập điểm của cách tham lam, giải bài "
           "toán nhiều xe (mỗi ngày một xe, ràng buộc ngày nghỉ, số điểm, thời gian) để chia lại điểm cho tổng km nhỏ "
           "nhất, chỉ nhận khi không mất điểm.")
    t.bang([["So với cách cũ (tập C)", "Km cả ngày", "Điểm lệch cụm", "Giống tour", "Phủ phải đi", "Điểm / ngày"],
            ["W_KM 0,003 (**chọn theo quy tắc, đã dùng**)", "−6,8*", "−0,9 %", "+0,002", "−0,008*", "−0,004"],
            ["Chọn rồi chia lại (thăm dò)", "−4,9*", "−5,9 %*", "+0,009", "0", "0"],
            ["Gom cụm (thăm dò)", "−16,2*", "−22,2 %*", "+0,055*", "−0,029*", "−0,62*"]],
           [5.6, 2.0, 2.2, 2.0, 2.2, 2.0], "Tối ưu di chuyển nhiều ngày (`chien_luoc_ngay.md`)",
           so_canh_phai=(1, 2, 3, 4, 5))
    t.gach(["W_KM 0,003 là cấu hình hợp lệ có km nhỏ nhất trên B → dùng làm mặc định (các bảng 4.6.2, 4.6.4 đo lại với giá trị "
            "này). W_KM 0,01 / 0,03 và gom cụm gọn hơn nhiều nhưng mất điểm phải đi hoặc số điểm / ngày.",
            "**Gom cụm làm lịch giống tour thật hơn rõ rệt** (+0,055*, lần đầu thước đo này nhích khỏi mức bão hòa) và "
            "giảm điểm lệch cụm từ 32 % xuống 10 % – công ty tour cũng xếp các điểm gần nhau cùng ngày. Đổi lại mỗi ngày ít "
            "hơn 0,6 điểm; đây là lựa chọn “đi thong thả, ít di chuyển” phù hợp để người dùng tự bật.",
            "Chọn rồi chia lại an toàn (không mất điểm nào) nhưng chỉ áp dụng được ở ~30 % yêu cầu."])
    t.doan("**Vòng 2** (sau khi đổi W_KM, mốc mới = W_KM 0,003; quy tắc đặt trước tương tự, thêm điều kiện phụ: nếu không "
           "cấu hình nào giảm ≥ 2 km/ngày thì nhận cấu hình tăng giống tour ≥ 0,01 mà không tăng km). Trên B: bỏ phạt ma "
           "trận cùng ngày (w_cung = 0) giảm 7 km/ngày nhưng mất 0,30 điểm/ngày và phủ −0,016 → **không hợp lệ**; chọn rồi "
           "chia lại + W_KM 0,003 giảm 4,8 km/ngày, không mất điểm → **chọn**. Trên C: **−4,1 km/ngày [−6,0; −2,4]***, điểm "
           "lệch cụm −5,1 %*, giống tour +0,009 (n.s.), số điểm không đổi. Chỉ lập lại khi bài toán nhiều xe ước tính giảm "
           "≥ 3 % km (kiểm trên B: 108/108 lịch giống hệt, nhanh hơn 1,2 giây); chạy riêng, một lịch mất ~2,7 giây; giới "
           "hạn 500 ms / ngày được giữ vì 350 ms đã giảm thưởng (`chon_solver_ms.md`). Đã dùng "
           "làm mặc định; các bảng 4.6.2, 4.6.4 đo lại với cấu hình này. Lưu ý: ý tưởng bỏ w_cung đến từ kết quả C ở mục "
           "4.6.2, nên nếu được chọn thì phép kiểm trên C không hoàn toàn độc lập – nó đã không qua bước chọn trên B.")
    t.doan("**Tùy chọn người dùng “Đi thong thả, ít di chuyển”.** Gom cụm đơn thuần có thể làm *tăng* km ở vùng có cụm xa "
           "khách sạn (thử: Đà Lạt, Sa Pa, Nha Trang), nên tùy chọn thử hai phương án – phạt quãng đường mạnh (W_KM 0,01, "
           "rồi chia lại) và gom cụm – và chỉ nhận phương án ít km nhất nếu ít km hơn lịch thường, không thêm ngày trống, "
           "giữ ≥ 75 % số điểm; nếu không, giữ lịch thường và báo lý do. Người dùng bật bằng ô chọn ở bước lập lịch, nút "
           "trong phần sửa câu, hoặc câu như “ít di chuyển”, “các điểm gần nhau”, “không muốn ngồi xe nhiều”.")
    t.bang([["Tùy chọn “ít di chuyển” − mặc định (tập C, 120 lịch)", "Thay đổi [KTC 95 %]"],
            ["Km cả ngày (90,4 → 66,1)", "−24,3 [−28,9; −20,4]*"],
            ["Điểm lệch cụm (26 % → 14 %)", "−12,3 % [−15,6; −9,1]*"],
            ["Giống tour", "+0,022 [+0,008; +0,037]*"],
            ["Điểm / ngày", "−0,41 [−0,48; −0,33]*"],
            ["Phủ điểm phải đi", "−0,040 [−0,060; −0,023]*"],
            ["Số lịch đi xa hơn mặc định", "0 / 120 (áp dụng ở 108 lịch)"]],
           [9.0, 6.5], "Tùy chọn “ít di chuyển” (mô tả, không dùng để chọn cấu hình; `chien_luoc_ngay.md`)",
           so_canh_phai=(1,))

    # ================================================================ 4.7
    t.tieu_de("4.7. Thử nghiệm với người dùng", 2)
    t.doan("Vì thước đo ngoại tuyến đã bão hòa (mục 4.6.2), câu hỏi “người dùng có thích lịch do học máy lập hơn không” "
           "chỉ trả lời được bằng **so sánh mù**. Trang “So sánh hai lịch” lập hai lịch cho cùng một yêu cầu bằng hai cấu "
           "hình, hiển thị theo thứ tự ngẫu nhiên, không cho biết cấu hình; người dùng chấm sao từng lịch và chọn lịch muốn "
           "đi (hoặc “như nhau”).")
    t.bang([["Thí nghiệm", "Lịch A", "Lịch B", "Câu hỏi"],
            ["Mô hình hành vi", "Ứng dụng đầy đủ", "Chỉ phổ biến + luật", "Thành phần học máy có làm lịch được ưa "
             "thích hơn không?"]],
           [3.2, 3.8, 3.2, 5.8], "Thiết kế thử nghiệm so sánh mù")
    t.gach(["**Quy mô:** 20–30 người, mỗi người 3 lượt; kèm phiếu "
            "SUS và câu mô tả chuyến đi (làm bộ thử độc lập cho mục 4.4, 4.5.3). Kế hoạch chi tiết: "
            "`bao_cao/ke_hoach_thu_nghiem_nguoi_dung.md`.",
            "**Phân tích** (`train/danh_gia_app/phan_tich_so_sanh.py`): tỷ lệ chọn với khoảng tin cậy Wilson và kiểm định "
            "dấu chính xác, tính cả **theo người** (mỗi người một phiếu) để tránh người làm nhiều lượt chiếm ưu thế; chênh "
            "số sao với bootstrap theo người và Wilcoxon; kiểm tra thiên lệch vị trí.",
            "**Lực kiểm định:** với 60 lượt có chọn, kiểm định dấu (α = 0,05) phát hiện tỷ lệ chọn thật 70 % với lực 84 %, "
            "68 % với lực 74 %."])
    t.doan("**[Kết quả: điền từ `results/so_sanh_nguoi_dung.md` sau khi hoàn thành thử nghiệm.]**")

    # ================================================================ 4.8
    t.tieu_de("4.8. Thảo luận", 2)
    t.tieu_de("4.8.1. Học máy đóng góp ở đâu", 3)
    t.bang([["Bài toán", "Đóng góp đo được của học máy"],
            ["Gợi ý điểm tiếp theo", "Có, rõ: NDCG@10 0,651 so với Markov 0,582 và phổ biến 0,442; mô hình lai +0,010*"],
            ["Lịch một ngày (biết điểm đầu)", "Có: Jaccard +0,069* so với phổ biến"],
            ["Gợi ý vùng theo tháng", "Có: NDCG@10 0,495 so với Markov 0,432"],
            ["So khớp câu", "Có: nDCG@5 0,734 so với TF-IDF 0,623; câu không dấu 0,660 so với 0,251; tinh chỉnh toàn "
             "quốc nâng MRR câu tour 0,689 → 0,741"],
            ["Hiểu sở thích (v2)", "Có: 83,3 % so với 42,5 % (bộ cũ) câu đúng hoàn toàn trên câu độc lập TEST5"],
            ["Lịch nhiều ngày", "Mô hình “điểm ghé ngay sau”: không (kém chỉ phổ biến + luật −0,020*, +3,5 km/ngày*). Mô hình "
             "“bao gồm” (học đúng mục tiêu): có – giống tour +0,033*, phủ +0,043* so với chỉ phổ biến, km ngang, ít điểm "
             "hơn (mục 4.6.2)"],
            ["Trợ lý AI (mô hình ngôn ngữ lớn bên ngoài)", "Chưa đo định lượng: là lớp giao tiếp gọi lại các chức năng "
             "trên; kiểm thử chức năng đạt (44 + 34 phép), thử với mô hình thật mới ở mức vài câu (mục 4.1.4)"]],
           [5.0, 11.0], "Tổng hợp đóng góp của các thành phần học máy")
    t.doan("Ở lịch nhiều ngày, chất lượng chủ yếu do **tối ưu ràng buộc cùng dữ liệu thực tế** quyết định: trên 20 vùng, cấu "
           "hình chỉ dùng độ nổi tiếng + luật thực tế đạt độ giống tour 0,463, không kém ứng dụng đầy đủ (mục 4.6.2). Điểm của mô hình chỉ "
           "chiếm một nửa phần thưởng, sau đó nhân với nhiều hệ số luật và bị lọc bởi ràng buộc, nên hiếm khi đổi được tập "
           "điểm được chọn – lý giải vì sao chấm điểm động và các lưới trọng số không đổi độ giống tour. Thay đổi có tác dụng là "
           "đổi **mục tiêu học** của điểm thưởng sang “điểm có trong ngày tour” (mô hình bao gồm).")
    t.tieu_de("4.8.2. Các đe dọa tính hợp lệ", 3)
    t.gach(["**Thước đo đại diện:** “giống tour công ty” không phải “tốt cho người dùng”, và có lợi cho điểm nổi tiếng. "
            "Đồ án đo thêm một thước đo độc lập với tour – độ giống với ngày đi thật của du khách tự túc (YFCC, Commons) – "
            "trên chính các lịch nhiều ngày đã lập. Chỉ 2/30 vùng có từ 5 ngày tự túc trở lên; trên C, mô hình “bao gồm” "
            "không khác chỉ phổ biến + luật (+0,017 [−0,019; +0,053]), nhưng trên B nó phủ các điểm du khách tự túc hay "
            "đến kém cách đầy đủ (−0,139*). Sức kiểm định thấp nên đe dọa này chỉ được giải quyết bằng thử nghiệm người "
            "dùng (mục 4.7).",
            "**Dữ liệu:** 77 % hành trình là tour (công ty chọn), YFCC cũ (2004–2014); mô hình học cách công ty xếp tuyến "
            "nhiều hơn sở thích cá nhân.",
            "**Bộ câu thử** cho so khớp câu và hiểu câu do tác giả viết, một người gán nhãn.",
            "**Mô hình nhúng câu được chọn sau khi đã xem tập test:** ứng dụng đổi từ PhoBERT bản đầu sang e5 sau vòng so "
            "sánh 15 mô hình (mục 4.4.2), chạy khi tập 80 câu người dùng và tập câu tour test đã được dùng ở các vòng "
            "trước; các số đo e5 vì vậy **chưa đo sạch**. Câu tổng hợp do mô hình ngôn ngữ viết, không phải người thật. "
            "Cách khắc phục là một tập câu người dùng thật mới, phủ nhiều vùng, có quy tắc đánh giá đăng ký trước và chỉ "
            "đo một lần.",
            "**Trợ lý AI phụ thuộc dịch vụ ngoài:** mô hình gpt-oss-120b chạy trên Groq, không do đồ án huấn luyện, có "
            "thể thay đổi hoặc bị giới hạn hạn mức; câu trả lời không tất định. Thiết kế buộc mọi số liệu lấy từ công cụ "
            "và có dự phòng khi dịch vụ lỗi, nhưng chất lượng ngôn ngữ của câu trả lời chưa được đánh giá định lượng.",
            "**Bộ giải OR-Tools dừng theo thời gian:** kết quả lệch nhẹ khi nhiều tiến trình chạy song song; mọi so sánh "
            "trong chương chạy tuần tự trong cùng tiến trình.",
            "**Thông tin địa điểm:** phần lớn giá vé, giờ mở cửa ngoài các điểm đã đối chiếu là ước lượng theo loại "
            "(sau rà soát: trung vị giá có nguồn cùng loại); kiểm tra toạ độ theo Wikidata chỉ áp được cho điểm có mã "
            "Wikidata (385 điểm)."])

    # ================================================================ 4.9
    t.tieu_de("4.9. Kết luận chương", 2)
    t.doan("Chương 4 đã đánh giá từng thành phần theo cùng một quy trình chống rò rỉ dữ liệu. Mô hình gợi ý điểm tiếp "
           "theo vượt mọi phương pháp cơ sở và các mô hình tuần tự học sâu, đồng thời mô hình lai với SASRec cho cải thiện "
           "nhỏ nhưng có ý nghĩa; mô-đun so khớp câu dùng e5 tinh chỉnh toàn quốc – tốt nhất trên câu tour 33 "
           "vùng trong 15 mô hình nhúng, dù kém PhoBERT bản đầu trên 80 câu người dùng và chưa đo sạch – "
           "và hoạt động tốt cả với câu không dấu nhờ mô hình chưng cất. Ở mức lịch "
           "nhiều ngày, học máy không làm lịch tốt hơn so với độ nổi tiếng + luật thực tế; độ gọn của lịch cải thiện nhờ tối "
           "ưu di chuyển (phạt quãng đường, chọn rồi chia lại, tùy chọn “ít di chuyển” – mục 4.6.5); chất lượng lịch chủ yếu nhờ tối "
           "ưu ràng buộc và dữ liệu thực tế. Điểm yếu lớn nhất là hiểu sở thích trong câu hỏi tự do (83,3 % câu đúng hoàn toàn trên câu độc lập TEST5) "
           "và việc chưa có người dùng thật – thử nghiệm so sánh mù ở mục 4.7 được thiết kế để khắc phục điều này.")
    t.doan("Về mặt hệ thống, ứng dụng web đã hoàn chỉnh với giao diện rút gọn quanh một ô nhập, trợ lý AI gọi lại chính các "
           "chức năng của ứng dụng, dự báo thời tiết thực tế và các bộ kiểm thử tự động (hồi quy, API, liên kết các thành "
           "phần AI, giao diện trên trình duyệt) đều đạt; trợ lý AI mới được kiểm tra về chức năng, chưa được đánh giá "
           "định lượng về chất lượng câu trả lời.")


if __name__ == "__main__":
    t = Chuong(4)
    noi_dung(t)
    t.luu(RA)
    print("ghi", RA, "-", t.so_hinh, "hinh,", t.so_bang, "bang,", t.so_ct, "cong thuc")
