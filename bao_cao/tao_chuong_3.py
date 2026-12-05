# -*- coding: utf-8 -*-
"""
TAO FILE WORD "CHUONG 3: PHAN TICH VA THIET KE HE THONG" (bo cuc theo mau do an: yeu cau + lua chon phuong phap ->
kien truc tong the -> thiet ke cac module -> kien truc du lieu -> ket luan). Noi dung doi chieu voi ma nguon ung_dung/
(web/backend: main.py, dich_vu.py, tai_khoan.py ...; web/frontend React; ung_dung/: kham_pha.py, lap_lich_vn.py,
ca_nhan_hoa.py, hieu_cau_ml.py, nhung_cau_server.py, ghi_hanh_vi.py ...). Cap nhat 14/11/2026 theo ung dung web; 20/11/2026: tro ly AI (tro_ly_ai.py, Groq), du bao
WeatherAPI.com, giao dien rut gon (trang chinh mot o nhap).
CHAY (tu thu muc tripbuilder):  python bao_cao/tao_chuong_3.py  -> bao_cao/Chuong_3_Phan_tich_thiet_ke.docx
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tao_bao_cao_word as W  # noqa: E402
from tao_chuong_1 import Chuong, D, F, SS, SUB, SUM, SUP, r, tx  # noqa: E402

RA = os.path.join(W.HERE, "bao_cao", "Chuong_3_Phan_tich_thiet_ke.docx")
W.HINH = os.path.join(W.HERE, "bao_cao", "hinh_chuong_3")


def noi_dung(t):
    t.tieu_de_chuong("Phân tích và thiết kế hệ thống")

    # ================================================================ 3.1
    t.tieu_de("3.1. Phân tích yêu cầu và lựa chọn phương pháp", 2)
    t.tieu_de("3.1.1. Yêu cầu hệ thống", 3)
    t.doan("Hệ thống được xây dựng dưới dạng một ứng dụng web giúp du khách khám phá điểm đến và lập lịch trình du "
           "lịch Việt Nam. Hai mô-đun AI trình bày ở Chương 2 là lõi gợi ý; xung quanh chúng là các thành phần lập lịch, "
           "hiểu yêu cầu, cá nhân hóa, quản trị và hiển thị. Hệ thống có ba tác nhân:")
    t.gach(["**Du khách:** người dùng cuối, dùng được mọi chức năng lập lịch mà không cần tài khoản; đăng nhập để lưu "
            "lịch và dùng tiện ích chuyến đi.",
            "**Quản trị viên:** quản lý người dùng và chất lượng dữ liệu (địa điểm, giá vé, chi phí, chuyến liên vùng), "
            "đăng thông báo, sao lưu – qua trang quản trị, áp dụng khi ứng dụng đang chạy.",
            "**Người phát triển:** thu thập, xử lý dữ liệu, huấn luyện và đánh giá mô hình (ngoại tuyến), xuất dữ liệu "
            "thao tác và nhãn của người dùng để huấn luyện lại."])
    t.doan("**a) Yêu cầu chức năng.** Bảng 3.1 liệt kê các chức năng dành cho du khách, Bảng 3.2 các chức năng quản "
           "trị; Hình 3.1 là sơ đồ use case tổng quát.")
    t.bang([["Mã", "Chức năng", "Mô tả"],
            ["CN1", "Tìm điểm đến theo câu", "Gõ mong muốn tự do (“tôi muốn đi biển”), hệ thống trả về vùng và địa điểm "
             "phù hợp nghĩa (mô-đun 2)"],
            ["CN2", "Gợi ý nơi nên đi theo tháng", "Xếp hạng vùng theo tháng đi, kiểu chuyến đi (gia đình, cặp đôi …), "
             "nơi đã xem"],
            ["CN3", "Chọn điểm muốn ghé", "Gợi ý điểm tiếp theo và “người đến đây cũng đi” sau mỗi lần chọn (mô-đun 1)"],
            ["CN4", "Nhập thông tin chuyến đi", "Ngày đi, số ngày, số người, ngân sách cả nhóm; cảnh báo sớm khi ngân "
             "sách thấp"],
            ["CN5", "Lập lịch trình", "Lịch từng ngày theo giờ, bản đồ, chi phí; tổng chi phí không vượt ngân sách"],
            ["CN6", "Lập lịch bằng một câu", "Một câu như “Đà Nẵng 3 ngày 8 triệu 2 người thích biển” gõ ở ô nhập của "
             "trang chính được hiểu và lập lịch ngay"],
            ["CN7", "Phản hồi trên lịch", "Thích / Không thích / Đổi từng điểm, chốt lịch; gợi ý thay đổi theo phản hồi"],
            ["CN8", "Chỉnh lịch bằng câu", "“bỏ chợ đêm, thêm Bà Nà Hills”, “ngày 2 thong thả hơn”: xem “App hiểu "
             "là…” rồi mới áp dụng"],
            ["CN9", "Xuất lịch", "Tệp lịch .ics, bản in / PDF đủ các ngày, bản văn bản để chia sẻ, đường đi từng ngày "
             "trên Google Maps"],
            ["CN10", "Chế độ đang đi", "Thời tiết hiện tại, đánh dấu nơi đã đi; trễ giờ / trời mưa / hơi mệt → lập lại "
             "phần còn lại của ngày"],
            ["CN11", "Tài khoản và lịch đã lưu", "Lưu, mở lại để sửa tiếp trên thiết bị khác; nhắc khi dự báo thời tiết "
             "thay đổi và lập lại theo dự báo mới; tải dữ liệu cá nhân, xóa tài khoản"],
            ["CN12", "Tiện ích chuyến đi", "Sổ chi tiêu và chia tiền nhóm, danh sách hành lý, đặt chỗ; link chia sẻ "
             "để bạn đồng hành bình chọn 👍 / 👎 từng điểm"],
            ["CN13", "Đánh giá, báo lỗi", "Trang chi tiết địa điểm, đánh giá sao, yêu thích, báo sai giá / giờ / vị trí"],
            ["CN14", "Dùng trên điện thoại", "Cài như ứng dụng (PWA), xem lịch đã lưu khi mất mạng; giao diện sáng / "
             "tối, tiếng Việt / tiếng Anh"],
            ["CN15", "Đồng ý ghi thao tác", "Chỉ ghi thao tác (ẩn danh) khi người dùng tích chọn đồng ý"],
            ["CN16", "Hỏi trợ lý AI", "Hỏi đáp tiếng Việt tự do (“Huế giờ có mưa không?”, “phòng ở Sa Pa bao nhiêu?”); "
             "trợ lý gọi chức năng sẵn có của ứng dụng để trả lời, kèm thẻ bấm được mở Khám phá / lịch đầy đủ"]],
           [1.4, 4.4, 10.2], "Yêu cầu chức năng dành cho du khách")
    t.bang([["Mã", "Chức năng", "Mô tả"],
            ["QT1", "Tổng quan, người dùng", "Số liệu sử dụng; tìm, cấp / bỏ quyền, khóa, đặt lại mật khẩu tạm, xóa"],
            ["QT2", "Báo lỗi, đánh giá", "Xử lý báo lỗi địa điểm và trả lời người gửi; ẩn / xóa đánh giá"],
            ["QT3", "Dữ liệu địa điểm", "Sửa giá vé, giờ mở cửa, thời lượng, ẩn / loại khỏi gợi ý; thêm địa điểm mới "
             "(chọn vị trí trên bản đồ, nguồn bắt buộc) rồi nạp lại dữ liệu khi đang chạy"],
            ["QT4", "Giá và chi phí có nguồn", "Giá vé theo mùa / ngày lễ có hiệu lực theo ngày; chi phí phòng, ăn, taxi "
             "của vùng; chuyến liên vùng (máy bay, tàu, xe khách) – mọi số liệu ghi nguồn"],
            ["QT5", "Thông báo", "Thông báo chung hoặc theo vùng (bão, đóng cửa, lễ hội) có thời hạn hiển thị"],
            ["QT6", "Chất lượng dữ liệu", "Danh sách giá cần kiểm tra; nghi vấn dữ liệu do luật tự kiểm tra; tỷ lệ "
             "điểm gợi ý bị người dùng bỏ / đổi theo vùng"],
            ["QT7", "Vận hành", "Sao lưu tự động hằng ngày, tải về, khôi phục có kiểm tra; nhật ký mọi thao tác quản trị"]],
           [1.4, 4.4, 10.2], "Yêu cầu chức năng dành cho quản trị viên")
    t.hinh("h3_1_use_case.png", "Sơ đồ use case tổng quát của hệ thống", 16.0)
    t.doan("**b) Yêu cầu phi chức năng.**")
    t.gach(["**Không vượt ngân sách:** lịch trình không bao giờ có tổng chi phí vượt ngân sách do người dùng nhập; nếu "
            "không khả thi thì báo rõ thay vì trả về lịch vượt.",
            "**Phản hồi nhanh:** gợi ý cập nhật ngay sau mỗi lần chọn; lập lịch cả chuyến trong vài giây.",
            "**Giải thích được:** mỗi gợi ý kèm lý do lấy từ dữ liệu thật (ví dụ “N lịch trình có cả 2 điểm”, “tháng này "
            "ít mưa”).",
            "**Hoạt động khi thiếu thành phần:** khi máy chủ nhúng câu e5 không chạy, tìm kiếm vẫn hoạt động bằng mô hình chưng cất chạy CPU kết hợp TF-IDF; khi "
            "không tải được dự báo thời tiết, dùng khí hậu trung bình nhiều năm; khi trợ lý AI lỗi hoặc hết hạn mức, câu "
            "yêu cầu lập lịch ở trang chính được chuyển thẳng cho bộ hiểu câu và bộ lập lịch.",
            "**Riêng tư:** không lưu tên, email, số điện thoại; mã phiên là chuỗi ngẫu nhiên; chỉ ghi khi người dùng đồng ý. "
            "Dịch vụ ngoài chỉ nhận dữ liệu cần thiết: dịch vụ thời tiết nhận tọa độ trung tâm vùng; dịch vụ mô hình ngôn "
            "ngữ nhận nội dung trò chuyện và dữ liệu địa điểm công khai, không kèm email hay tài khoản (ghi rõ trên giao "
            "diện); dịch vụ tìm kiếm web chỉ nhận câu tìm “giá vé + tên địa điểm + vùng + năm” do máy chủ tự ghép.",
            "**Tiếng Việt tự nhiên:** hiểu câu có dấu lẫn không dấu, cách viết tiền như “8tr5”.",
            "**Số liệu có nguồn:** giá vé, chi phí, chuyến liên vùng ghi nguồn và ngày kiểm tra; chỗ chưa có nguồn ghi rõ "
            "“ước lượng”, không bịa hệ số.",
            "**Vận hành không gián đoạn:** chỉnh sửa dữ liệu của quản trị áp dụng ngay; thêm địa điểm thì nạp lại dữ liệu "
            "ở nền mà người dùng vẫn dùng tiếp; sao lưu cơ sở dữ liệu tự động.",
            "**Bảo mật:** mật khẩu băm, phiên trong cookie HttpOnly, phân quyền quản trị, dữ liệu ẩn danh tách khỏi tài "
            "khoản.",
            "**Đánh giá trung thực:** mọi tham số chọn trên tập phát triển, số liệu báo cáo trên tập kiểm tra riêng."])

    t.tieu_de("3.1.2. Lựa chọn phương pháp giải quyết", 3)
    t.doan("Các quyết định kỹ thuật được chọn để cân bằng giữa chất lượng gợi ý, tốc độ và khả năng giải thích trên phần "
           "cứng thông thường (Bảng 3.3).")
    t.bang([["Quyết định kỹ thuật", "Lý do lựa chọn", "Đáp ứng yêu cầu"],
            ["Gợi ý điểm tiếp theo: LightGBM LambdaMART trên đặc trưng dạng bảng",
             "Tối ưu trực tiếp thứ tự xếp hạng; chạy trên CPU dưới 1 ms; đặc trưng có ý nghĩa nên sinh được lý do",
             "Phản hồi nhanh, giải thích được"],
            ["So khớp câu: e5 bi-encoder + TF-IDF",
             "Hiểu nghĩa tiếng Việt; vectơ địa điểm tính sẵn nên chỉ mã hóa một câu; TF-IDF làm dự phòng",
             "Tiếng Việt tự nhiên, hoạt động khi thiếu thành phần"],
            ["Lập lịch: OR-Tools (bài toán định tuyến có chọn điểm)",
             "Biểu diễn trực tiếp ràng buộc giờ mở cửa, thời gian di chuyển và trần chi phí",
             "Ngân sách không bị vượt"],
            ["Hiểu câu yêu cầu: hồi quy logistic (scikit-learn)",
             "Nhỏ, chạy tức thì, không cần GPU hay dịch vụ ngoài", "Phản hồi nhanh"],
            ["Trợ lý AI: mô hình ngôn ngữ lớn gpt-oss-120b qua Groq, gọi công cụ",
             "Hiểu câu hội thoại phức tạp và trả lời tự nhiên; mọi số liệu lấy từ công cụ là chức năng sẵn có (không để mô "
             "hình tự nêu giá); gói miễn phí, API tương thích OpenAI nên đổi nhà cung cấp chỉ cần đổi cấu hình",
             "Dễ dùng, số liệu có nguồn"],
            ["Cá nhân hóa trong phiên: Rocchio + hậu nghiệm Beta",
             "Học được ngay từ vài phản hồi, không cần lịch sử dài", "Giải thích được (“giống … bạn đã thích”)"],
            ["Máy chủ ứng dụng: FastAPI (Python)", "Gọi trực tiếp các module AI viết bằng Python; API REST tách khỏi "
             "giao diện; nhiều bản sao bộ lập lịch để phục vụ đồng thời", "Phản hồi nhanh, nhiều người dùng"],
            ["Giao diện: React + Vite (ứng dụng một trang, PWA)", "Tương tác mượt (bản đồ, kéo chọn, cập nhật từng "
             "phần); đường dẫn riêng cho từng trang; cài lên điện thoại, xem lịch khi mất mạng", "Dễ dùng, dùng được khi "
             "đi du lịch"],
            ["Lưu trữ: SQLite (hai cơ sở dữ liệu)", "Một tệp, không cần máy chủ CSDL; tài khoản và thao tác ẩn danh tách "
             "riêng; sao lưu bằng API backup của SQLite", "Riêng tư, dễ triển khai"]],
           [4.6, 7.2, 4.2], "Phân tích lựa chọn kỹ thuật để đáp ứng yêu cầu")

    # ================================================================ 3.2
    t.tieu_de("3.2. Thiết kế kiến trúc tổng thể", 2)
    t.tieu_de("3.2.1. Sơ đồ khối kiến trúc hệ thống", 3)
    t.doan("Hệ thống được tổ chức theo bốn lớp (Hình 3.2), lớp trên chỉ gọi lớp dưới:")
    t.hinh("h3_2_kien_truc_tong_the.png", "Sơ đồ kiến trúc tổng thể của hệ thống")
    t.gach(["**Lớp giao diện** (`web/frontend`, React + Vite): ba thẻ chính – “Lên kế hoạch” (trang chính với một ô nhập "
            "dùng chung cho trợ lý AI và lập lịch bằng một câu, lịch hiện ngay bên dưới), “Khám phá” (4 bước) và “Chuyến "
            "đi của tôi”; cài đặt (ngôn ngữ, giao diện sáng / tối, đồng ý ghi thao tác) gom vào menu; hướng dẫn, trang "
            "quản trị; service worker giữ khung ứng dụng và lịch đã lưu để "
            "xem khi mất mạng. Giao diện chỉ gọi API, không chứa logic gợi ý.",
            "**Lớp API và nghiệp vụ** (`web/backend`, FastAPI): `main.py` định nghĩa API và phân quyền, `dich_vu.py` giữ "
            "phiên người dùng và một kho bản sao bộ lập lịch (mỗi yêu cầu lập lịch mượn một bản nên nhiều người dùng "
            "cùng lúc không phải chờ nhau), `tai_khoan.py` và `tien_ich_chuyen_di.py` cho tài khoản, quản trị, tiện ích "
            "chuyến đi. Bên dưới là các module dùng chung: khám phá và gợi ý (`kham_pha.py`), lập lịch tối ưu "
            "(`lap_lich_vn.py`), hiểu câu yêu cầu (`hieu_cau_ml.py`, `doc_cau_them.py`, `so_thich_v2.py`), chỉnh lịch "
            "bằng câu (`sua_bang_cau.py`), cá nhân hóa (`ca_nhan_hoa.py`), thời tiết (`thoi_tiet.py`), xuất lịch "
            "(`xuat_lich.py`), ghi thao tác (`ghi_hanh_vi.py`), trợ lý AI (`tro_ly_ai.py`, mục 3.3.10).",
            "**Lớp mô hình AI:** LightGBM gợi ý điểm tiếp theo, e5 bi-encoder chạy trong máy chủ riêng, LightGBM gợi "
            "ý vùng theo tháng, mô hình hiểu câu. Hai dịch vụ ngoài: WeatherAPI.com (dự báo thời tiết) và Groq (mô hình "
            "ngôn ngữ lớn, chỉ dùng cho trợ lý AI) – thiếu một trong hai thì các chức năng còn lại vẫn chạy.",
            "**Lớp dữ liệu:** các tệp CSV / npz đọc khi chạy; hai cơ sở dữ liệu SQLite – `tai_khoan.db` (tài khoản, "
            "dữ liệu quản trị) và `hanh_vi.db` (thao tác ẩn danh)."])
    t.doan("Việc **huấn luyện được tách hẳn khỏi ứng dụng** (thư mục `train/`): ứng dụng chỉ nạp tệp mô hình và thống kê "
           "đã tính sẵn. Nhờ vậy ứng dụng khởi động nhanh, và có thể huấn luyện lại mô hình mà không sửa mã ứng dụng.")

    t.tieu_de("3.2.2. Luồng xử lý chính của ứng dụng", 3)
    t.doan("Ứng dụng có hai lối vào dẫn tới cùng một bộ lập lịch. **Lối nhanh** là ô nhập ở trang chính: người đã biết "
           "muốn đi đâu gõ một câu (“Huế 2 ngày 2 người 4 triệu thích văn hóa”) hoặc đặt câu hỏi; câu được gửi cho trợ lý "
           "AI (mục 3.3.10), trợ lý gọi chức năng lập lịch và lịch đầy đủ hiện ngay dưới khung trò chuyện. **Lối khám "
           "phá** dành cho người chưa biết đi đâu, gồm 4 bước như Hình 3.3. Thẻ vùng trong câu trả lời của trợ lý mở thẳng "
           "bước 2 của lối khám phá, nên hai lối nối vào nhau. Lịch tạo từ lối nào cũng dùng chung các thao tác Thích / Đổi "
           "/ Bỏ, chỉnh bằng câu, lưu và xuất.")
    t.hinh("h3_3_luong_4_buoc.png", "Luồng 4 bước của chức năng khám phá và lập lịch (hàng dưới: thành phần AI được dùng)")
    t.doan("Chức năng chính được thiết kế thành 4 bước có thanh tiến trình; người dùng có thể quay lại bước trước bất kỳ "
           "lúc nào mà không mất lựa chọn:")
    t.gach(["**Bước 1 – Nơi đi:** gõ câu mô tả, chọn sở thích (12 chủ đề như biển đảo, núi đèo, tâm linh …), tháng đi "
            "và đi cùng ai. Hệ thống hiển thị nhiều “kệ” gợi ý vùng: khớp câu tìm, “vì bạn đã xem …”, nhiều điểm đúng sở "
            "thích, nơi nhiều du khách chọn trong tháng.",
            "**Bước 2 – Điểm muốn ghé:** chọn những địa điểm chắc chắn muốn đến. Sau mỗi lần chọn, kệ “Vì bạn chọn …” cập "
            "nhật những nơi người đến điểm đó cũng ghé; có thể thêm vùng đi tiếp để lập chuyến nhiều điểm đến.",
            "**Bước 3 – Thông tin chuyến đi:** ngày đi, số ngày, số người, ngân sách cả nhóm. Ứng dụng ước tính ngay chi "
            "phí ở và ăn tối thiểu và cảnh báo nếu ngân sách sát mức này.",
            "**Bước 4 – Lịch trình:** lịch từng ngày theo giờ, bản đồ, bảng chi phí. Người dùng Thích / Không thích / Đổi "
            "từng điểm, chốt lịch, xuất lịch."])

    # ================================================================ 3.3
    t.tieu_de("3.3. Thiết kế các module phần mềm chính", 2)

    t.tieu_de("3.3.1. Module gợi ý điểm đến tiếp theo và “người đến đây cũng đi”", 3)
    t.doan("Module bọc mô hình LightGBM của mô-đun 1 (Chương 2): nhận hành trình hiện tại và ngữ cảnh, trả về điểm số cho "
           "các ứng viên cùng vùng. Kết quả được dùng ở hai nơi: kệ gợi ý ở bước 2, và điểm thưởng của bộ lập lịch "
           "(mục 3.3.5).")
    t.doan("Bên cạnh đó, kệ “người đến đây cũng đi” dùng lọc cộng tác theo đối tượng (item-to-item, mục 1.2.2) trên số "
           "hành trình chứa đồng thời hai địa điểm, có hiệu chỉnh độ phổ biến và độ tin cậy:")
    t.cong_thuc(r("s") + D(r("i,j")) + r("=") + F(SUB(r("C"), r("ij")),
                                                 SS(r("n"), r("i"), r("α")) + r("·") + SS(r("n"), r("j"), r("1−α"))) +
                r("·") + F(SUB(r("C"), r("ij")), SUB(r("C"), r("ij")) + r("+λ")) + r("+β·") + tx("cos") +
                D(SUB(r("e"), r("i")) + r(",") + SUB(r("e"), r("j"))))
    t.trong_do(["Cᵢⱼ: số hành trình có cả i và j; nᵢ: số hành trình có i;",
                "α điều chỉnh mức phạt độ phổ biến của j; hệ số Cᵢⱼ / (Cᵢⱼ + λ) giảm điểm các cặp có quá ít bằng chứng;",
                "cos(eᵢ, eⱼ): độ giống nội dung giữa hai địa điểm trên vectơ mô tả, giúp điểm chưa ai ghé cùng vẫn có thể "
                "được gợi ý;",
                "α, λ, β được chọn trên tập B; lý do hiển thị cho người dùng là chính số Cᵢⱼ (“N lịch trình có cả 2 "
                "điểm”)."])

    t.tieu_de("3.3.2. Module so khớp câu và máy chủ nhúng câu", 3)
    t.doan("Ứng dụng giao diện chạy trong môi trường không có PyTorch, nên mô hình nhúng câu e5 được đặt trong một máy chủ "
           "HTTP riêng (`nhung_cau_server.py`, cổng 8765), nạp mô hình một lần khi khởi động. Giao diện lập trình gồm "
           "một điểm cuối `POST /nhung` với ba dạng yêu cầu:")
    t.bang([["Yêu cầu (JSON)", "Phản hồi", "Dùng cho"],
            ["{\"cau\": \"…\"}", "{\"vec\": [768 số]}", "Mã hóa câu tìm kiếm của người dùng"],
            ["{\"cac_cau\": […], \"la_cau_hoi\": true/false}", "{\"vecs\": [[…], …]}", "Mã hóa nhiều câu (demo, đánh "
             "giá)"],
            ["{\"rerank\": {\"cau\": …, \"tai_lieu\": […]}}", "{\"diem\": […]}", "Xếp hạng lại bằng cross-encoder (tùy "
             "chọn)"]],
           [6.6, 4.0, 5.4], "Giao diện lập trình của máy chủ nhúng câu")
    t.hinh("h3_4_tuan_tu_tim_theo_cau.png", "Sơ đồ tuần tự của chức năng tìm điểm đến theo câu mô tả")
    t.doan("Điểm của địa điểm kết hợp hai nhánh với α = 0,7 (mục 2.5.5); khi tìm địa điểm, 15 kết quả đầu được xếp hạng "
           "lại bằng cross-encoder qua yêu cầu `rerank`. Điểm của một vùng bằng trung bình điểm của 3 địa điểm khớp nhất "
           "trong vùng, và các địa điểm đó được hiển thị làm minh chứng (ví dụ “có Bãi biển Mỹ Khê, Bán đảo Sơn Trà”). "
           "Nếu máy chủ không phản hồi, ứng dụng dùng mô hình chưng cất chạy trên CPU kết hợp TF-IDF (mục 2.7.2) và "
           "hiển thị thông báo cho người dùng.")
    t.doan("Khi người dùng chọn tháng đi, các vùng đang mùa mưa bão miền Trung (tháng 9 – 12, theo khí hậu nhiều năm) "
           "được xếp sau; nhưng nếu vùng đó nằm trong 6 vùng khớp nhất thì vẫn được hiện riêng bên dưới kèm cảnh báo, "
           "thay vì bị ẩn. Khi câu nhắc tới ăn uống, mỗi thẻ vùng có thêm số liệu thật: số quán được Michelin / báo chí "
           "giới thiệu (hoặc số quán trên OpenStreetMap) và tỷ lệ câu mô tả tour có trải nghiệm ẩm thực; các số liệu này "
           "chỉ để hiển thị, không thay đổi thứ tự xếp hạng.")

    t.tieu_de("3.3.3. Module gợi ý vùng theo tháng", 3)
    t.doan("Ở bước 1, các vùng được xếp hạng bằng một mô hình LightGBM LambdaMART riêng, học từ lựa chọn vùng thật của "
           "du khách: 7.256 lần lưu trú khách sạn của 3.230 người trên TripAdvisor (bộ dữ liệu mở Zenodo 7967494, có "
           "ngày và kiểu chuyến đi) cùng dữ liệu ảnh YFCC / Commons. Mỗi lần chọn vùng là một mẫu; đầu vào gồm tháng đi, "
           "kiểu chuyến đi và các vùng đã đến trước đó; đặc trưng gồm độ phổ biến theo tháng và theo kiểu chuyến đi, xác "
           "suất chuyển vùng, khoảng cách, khí hậu của tháng (lượng mưa, nắng nóng, rét, gió mạnh) và thành phần chủ đề "
           "của vùng. Dữ liệu được chia theo người 60 / 20 / 20. Lý do hiển thị (ví dụ lượng mưa của tháng so với trung bình "
           "năm) được lấy trực tiếp từ đặc trưng khí hậu.")

    t.tieu_de("3.3.4. Module hiểu câu yêu cầu", 3)
    t.doan("Chức năng “Lập lịch bằng một câu” cần chuyển một câu tự do thành yêu cầu có cấu trúc (vùng, số ngày, số đêm, "
           "ngân sách, số người, sở thích …). Module `hieu_cau_ml.py` dùng học máy thay cho luật:")
    t.gach(["**Gán nhãn chuỗi:** hồi quy logistic gán nhãn B / I / O cho từng từ để tìm các cụm điểm đến, số ngày, số đêm, "
            "tiền, số người, sở thích, không thích; đặc trưng gồm từ và lân cận ±2, hình dạng từ, từ chỉ địa danh.",
            "**Phân loại văn bản:** TF-IDF n-gram ký tự + hồi quy logistic để xác định nhóm sở thích, ngân sách theo người "
            "hay cả nhóm, theo ngày hay cả chuyến, nhịp đi.",
            "**Chuẩn hóa:** quy tắc nhỏ đổi cụm thành giá trị (“8tr5” → 8.500.000 đ, “cuối tuần” → 2 ngày), suy ra mặc "
            "định (số đêm = số ngày − 1) và đặt câu hỏi lại khi thiếu thông tin bắt buộc.",
            "**Dữ liệu huấn luyện:** khoảng 6.000 câu sinh tự động từ mẫu và từ điển cụm từ; 75 câu thử viết độc lập chỉ "
            "dùng để đánh giá. Module `doc_cau_them.py` bổ sung tên địa điểm cụ thể (“không muốn đi Bà Nà” → điểm tránh), "
            "phương tiện và thứ tự vùng."])

    t.tieu_de("3.3.5. Module lập lịch trình tối ưu", 3)
    t.hinh("h3_5_luu_do_lap_lich.png", "Lưu đồ module lập lịch trình với ràng buộc ngân sách", 13.5)
    t.doan("Module `lap_lich_vn.py` biến danh sách địa điểm có điểm thưởng thành lịch từng ngày. Trước hết, phần ngân "
           "sách dành cho tham quan và đi lại được tính:")
    t.cong_thuc(tx("Còn lại") + r("=NS−") + D(tx("phòng") + r("+") + tx("ăn uống")) + r("−0,05·NS"))
    t.doan("trong đó NS là ngân sách người dùng nhập, 5 % được giữ làm dự phòng phát sinh. Nếu phần còn lại âm, hệ thống "
           "báo không khả thi và gợi ý hạ hạng khách sạn. Điểm thưởng của mỗi địa điểm v kết hợp mô hình hành vi với độ "
           "phổ biến, nhân với hệ số sở thích và hệ số cá nhân hóa:")
    t.cong_thuc(SUB(r("w"), r("v")) + r("=") + D(r("a·") + tx("chuẩn") + D(SUB(r("f"), tx("hv")) + D(r("v"))) +
                                                r("+") + D(r("1−a")) + r("·") + tx("chuẩn") + D(tx("phổ biến") +
                                                                                                D(r("v"))), "[", "]") +
                r("·") + SUB(r("h"), tx("st")) + D(r("v")) + r("·") + SUB(r("h"), tx("cn")) + D(r("v")))
    t.doan("Mỗi ngày là một bài toán định tuyến có chọn điểm (mỗi địa điểm có thể được bỏ qua với một mức phạt; điểm bắt "
           "buộc có mức phạt rất lớn nên luôn được xếp), giải bằng thư viện Google OR-Tools với các chiều ràng buộc:")
    t.gach(["**Thời gian:** thời gian tham quan + di chuyển, giờ mở cửa (cho phép chờ), nghỉ trưa và nghỉ tối, giờ kết "
            "thúc ngày.",
            "**Chi phí:** vé × số người + tiền taxi ≤ trần chi phí của ngày, với trần ngày tối đa bằng 2 lần (phần còn "
            "lại ÷ số ngày còn lại); tiền chưa dùng chuyển sang ngày sau. Giá vé lấy theo **đúng ngày đi** nếu quản trị đã nhập bảng giá "
            "theo mùa / ngày lễ (khoảng ngày hẹp ưu tiên hơn; lễ > cuối tuần / ngày thường > mọi ngày), không thì dùng giá "
            "cơ bản.",
            "**Số điểm và quãng đường:** giới hạn mềm số điểm mỗi ngày theo nhịp đi (được vượt tối đa 2 điểm có phạt) "
            "và trần km mỗi ngày học từ ngày tour thật (P90 của vùng); phạt nhẹ theo km để tránh đi zic-zắc.",
            "**Thực tế trong ngày:** tránh nắng trưa 11:00–14:00 ở điểm ngoài trời vào tháng nóng, tắm biển ngoài "
            "10:00–15:00, tránh giờ dự báo mưa và giờ nghỉ trưa của điểm; mỗi ngày tối đa 1 chợ đêm, 1 chợ, 1 bãi biển; "
            "phạt ghép hai điểm hiếm khi được đi cùng ngày trong tour thật.",
            "**Di chuyển:** quãng đường theo ma trận đường đi OSRM; dưới 1 km đi bộ, xa hơn đi taxi (một xe cho tối đa "
            "4 người)."])
    t.doan("Lời giải ban đầu được tạo bằng chiến lược PARALLEL_CHEAPEST_INSERTION và cải thiện bằng tìm kiếm cục bộ có "
           "hướng dẫn (GUIDED_LOCAL_SEARCH) trong 500 ms mỗi ngày; các lựa chọn này được chọn trên tập phát triển "
           "(`results/toi_uu_bo_giai.md`). Vì ràng buộc chi phí nằm trong chính bài toán tối ưu, lịch trả về luôn có tổng chi phí không vượt "
           "ngân sách.")
    t.doan("Với lịch nhiều ngày, các ngày được lập tuần tự rồi **chia lại** bằng một bài toán nhiều xe của OR-Tools (mỗi "
           "ngày một xe) để giảm tổng km đường bộ, chỉ nhận khi không mất điểm và không thêm ngày trống; tùy chọn “đi "
           "thong thả, ít di chuyển” thử thêm cách gom điểm theo ngày bằng k-means có giới hạn kích thước. Với chuyến "
           "nhiều vùng, số ngày của mỗi vùng được chia theo tỉ lệ số địa điểm và sức chứa của vùng. Mô hình toán học, "
           "bảng ràng buộc và tham số chi tiết ở mục 2.6.")
    t.doan("Với chuyến nhiều vùng, chặng nối hai vùng dùng **chuyến có nguồn** do quản trị nhập (giá, thời gian, giờ khởi "
           "hành; ưu tiên cùng loại phương tiện với ước lượng, rẻ nhất trước) và giờ rời khách sạn theo giờ khởi hành; "
           "chưa có thì ước lượng theo quãng đường đường bộ và ghi rõ “ước lượng”.")

    t.tieu_de("3.3.6. Module cá nhân hóa trong phiên", 3)
    t.doan("Module `ca_nhan_hoa.py` học sở thích ngay trong phiên từ phản hồi của chính người dùng: Thích (+1), Không thích "
           "(−1), Đổi (−0,5), Chốt lịch (+0,3 mỗi điểm). Vectơ sở thích u được cập nhật theo phương pháp Rocchio trong "
           "không gian vectơ e5 của địa điểm (đã trừ vectơ trung bình của vùng để phản ánh loại địa điểm thay vì "
           "vùng), và mức ưa thích từng nhóm địa điểm được ước lượng bằng phân phối hậu nghiệm Beta:")
    t.cong_thuc(r("u=") + SUM(r("k∈") + SUB(r("T"), r("+")), None, SUB(r("w"), r("k")) + SUB(r("e"), r("k"))) +
                r("−β") + SUM(r("k∈") + SUB(r("T"), r("−")), None, D(SUB(r("w"), r("k")), "|", "|") +
                                SUB(r("e"), r("k"))))
    t.cong_thuc(SUB(r("h"), tx("cn")) + D(r("k")) + r("=") + tx("clip") +
                D(tx("exp") + D(r("γ·") + tx("cos") + D(r("u,") + SUB(r("e"), r("k")))) + r("·") +
                  SUP(D(r("2") + SUB(r("p"), r("g"))), r("δ")) + r(", 1/T, T")))
    t.trong_do(["T₊, T₋: tập địa điểm được phản hồi tích cực / tiêu cực, wₖ là trọng số phản hồi, eₖ là vectơ địa điểm;",
                "p_g: mức ưa thích nhóm g của địa điểm k, là trung bình hậu nghiệm Beta(2 + số lần thích, 2 + số lần chê);",
                "γ = 3, δ = 1, β = 1, T = 5: chọn trên tập người dùng mô phỏng dùng để phát triển; hệ số bị chặn trong "
                "[1/T, T] để một vài phản hồi không lấn át mô hình chung."])
    t.doan("Lý do hiển thị được sinh trực tiếp từ hồ sơ: “giống <địa điểm cùng nhóm bạn đã thích>” hoặc “bạn đã thích N "
           "điểm nhóm …”. Hồ sơ chỉ được lưu cho lần sau khi người dùng bấm “Ghi nhớ sở thích của tôi”.")

    t.tieu_de("3.3.7. Các module hỗ trợ", 3)
    t.gach(["**Thời tiết** (`thoi_tiet.py`): dự báo thực tế từ WeatherAPI.com [56] (gói miễn phí): 3 ngày theo giờ (khả "
            "năng mưa, lượng mưa, nhiệt độ, cảm nhận, gió) và độ cao sóng trong ngày (Marine API, chỉ 14 vùng ven biển), "
            "lấy tại tọa độ trung tâm từng vùng, lưu đệm và làm mới mỗi giờ; khóa API đọc từ biến môi trường. Mã thời tiết "
            "của WeatherAPI được đổi sang mã WMO để phần còn lại của ứng dụng không phụ thuộc nhà cung cấp. Độ tin cậy "
            "giảm theo khoảng cách tới ngày đi nên chỉ dùng giờ mưa khi ngày đi trong 2 ngày tới; mức mưa ban ngày và biển "
            "động dùng trong phạm vi dự báo; xa hơn dùng khí hậu trung bình nhiều năm (Open-Meteo / ERA5 2015–2024 [37], "
            "thu sẵn). Ngày nắng nóng (≥ 35 °C) hoặc biển động (gió ≥ 39 km/h hoặc sóng ≥ 2 m) được dùng để tránh xếp tàu "
            "ra đảo, bãi tắm. Thời tiết hiện tại và mưa 3 giờ tới (lưu đệm 30 phút để giữ hạn mức 100.000 lượt / tháng) "
            "hiển thị trong chế độ đang đi; với lịch đã lưu, dự báo mới được so với dự báo lúc lập lịch để nhắc người "
            "dùng lập lại.",
            "**Chỉnh lịch bằng câu** (`sua_bang_cau.py`, dùng luật): tách vế, nhận động từ (bỏ / thêm / đổi / giữ), "
            "khớp tên địa điểm sau khi bỏ dấu, nhận loại địa điểm theo từ khóa, số ngày và nhịp đi; câu có dấu được so "
            "trên chữ có dấu để không nhầm “chợ / chỗ”, “chùa / chưa”, “bỏ / bộ”. Ứng dụng hiển thị cách hiểu trước khi "
            "áp dụng; phần không hiểu được báo lại nguyên văn.",
            "**Tự kiểm tra dữ liệu** (`kiem_du_lieu.py`, dùng luật): tên giống khách sạn / căn hộ / cửa hàng, tọa độ xa "
            "bất thường, điểm trùng, thời lượng dài hơn giờ mở cửa → hàng chờ để quản trị viên duyệt.",
            "**Âm lịch** (`am_lich.py`): đổi ngày dương sang âm lịch để xếp sự kiện theo âm lịch (ví dụ đêm phố cổ Hội An "
            "ngày 14 âm lịch).",
            "**Xuất lịch** (`xuat_lich.py`): tệp iCalendar (.ics) để nhập vào lịch điện thoại, bản văn bản để chia sẻ qua "
            "Zalo / email, đường đi mỗi ngày trên Google Maps.",
            "**Kiểm tra lịch** (`kiem_tra_lich.py`): chấm lỗi thực tế của một lịch theo cùng thước đo – địa điểm không có "
            "trong cơ sở dữ liệu, vượt ngân sách, sai giờ mở cửa, không kịp di chuyển, mất an toàn khi mưa bão, trùng "
            "điểm; dùng cho kịch bản thử nghiệm người dùng ở Chương 4.",
            "**Kiểm thử hồi quy** (`kiem_thu_hoi_quy.py`): 20 phép thử tự động bảo đảm các thay đổi không làm hỏng chức "
            "năng đã có của bộ lập lịch."])

    t.tieu_de("3.3.8. Thiết kế kiến trúc dữ liệu", 3)
    t.doan("Dữ liệu được tách thành hai nhóm: **dữ liệu huấn luyện** (thư mục `du_lieu_train/`, chỉ dùng ngoại tuyến – "
           "đã trình bày ở Chương 2) và **dữ liệu chạy** của ứng dụng (Bảng 3.5).")
    t.bang([["Tệp", "Nội dung", "Module dùng"],
            ["dia_diem_app_mo_rong.csv", "1.813 địa điểm của 32 vùng (818 điểm đã rà soát + 995 điểm từ nguồn mở "
             "Overture / Wikidata; 840 điểm được lịch tự xếp, số còn lại chỉ xếp khi người dùng chọn hoặc đã bị loại khi "
             "rà soát): tọa độ, nhóm, giờ mở – đóng, ngày nghỉ, giá vé, thời gian tham quan, nguồn và mức tin cậy",
             "Lập lịch, khám phá"],
            ["chi_phi_vn.csv, chi_phi_vung_them.csv", "Giá phòng theo hạng khách sạn, mức ăn, cước taxi theo vùng",
             "Lập lịch, ước tính chi phí"],
            ["du_lieu_osrm.npz", "Ma trận quãng đường / thời gian đường bộ giữa các địa điểm", "Lập lịch"],
            ["vector_dia_diem_mo_rong.npz", "Vectơ 768 chiều, tài liệu mô tả, trọng số α của các địa điểm",
             "So khớp câu, cá nhân hóa"],
            ["models/*.txt, *.npz, *.json", "Mô hình LightGBM, thống kê hành vi tính sẵn, cấu hình",
             "Gợi ý điểm tiếp theo, gợi ý vùng"],
            ["khi_hau_thang.csv", "Khí hậu trung bình theo tháng của từng vùng", "Lập lịch (dự phòng khi không có dự "
             "báo)"],
            ["mo_hinh_hieu_cau.joblib", "Mô hình hiểu câu đã huấn luyện", "Lập lịch bằng một câu"],
            ["quan_an_vn.csv, quan_an_osm.csv", "Quán ăn đã rà soát (Michelin, báo chí) và quán từ OpenStreetMap",
             "Gợi ý bữa ăn trong lịch"],
            ["du_lieu_app/hanh_vi.db", "Thao tác người dùng ẩn danh (SQLite, Hình 3.6)", "Ghi thao tác, cá nhân hóa, nhãn"],
            ["du_lieu_app/tai_khoan.db", "Tài khoản, lịch đã lưu, tiện ích chuyến đi, dữ liệu quản trị (Bảng 3.7)",
             "Tài khoản, quản trị, lập lịch"]],
           [4.8, 7.4, 3.8], "Dữ liệu chạy của ứng dụng")
    t.hinh("h3_6_co_so_du_lieu.png", "Lược đồ cơ sở dữ liệu ghi thao tác người dùng (hanh_vi.db)")
    t.doan("Cơ sở dữ liệu thao tác gồm 4 bảng:")
    t.gach(["`phien`: một dòng cho mỗi phiên dùng, gồm mã phiên ngẫu nhiên, thời điểm bắt đầu và trạng thái đồng ý;",
            "`su_kien`: mỗi thao tác của người dùng – nhập câu, hiển thị gợi ý (kèm thứ hạng), tạo lịch, giữ, bỏ, đổi, "
            "chốt, đánh giá – cùng vị trí trong lịch trình và dữ liệu kèm theo dạng JSON;",
            "`khao_sat`: phiếu đánh giá sau khi dùng, gồm 10 câu thang SUS và các câu về mức hài lòng, độ hợp sở thích, "
            "hợp ngân sách;",
            "`ho_so`: hồ sơ sở thích được lưu khi người dùng chọn ghi nhớ, khóa là mã cá nhân ngẫu nhiên."])
    t.doan("Dữ liệu trong `su_kien` có thể được xuất thành hành trình cùng định dạng với dữ liệu huấn luyện "
           "(`train/huong1_hanh_vi/tao_du_lieu_tu_app.py`), khép kín vòng “ứng dụng thu thập → mô hình học lại”. Sự kiện "
           "`chon_vung_tim` (câu tìm kiếm → vùng người dùng bấm chọn rồi lập lịch) tạo **nhãn câu người dùng thật** cho "
           "chức năng tìm điểm đến; quy tắc đánh giá được đặt trước khi có dữ liệu (đủ 200 nhãn mới chọn lại cấu hình, "
           "chia dev / test theo phiên).")

    t.tieu_de("3.3.9. Module tài khoản và quản trị", 3)
    t.doan("Ứng dụng web có tài khoản người dùng và trang quản trị (`web/backend/tai_khoan.py`, các route `/api/tk/...` "
           "và `/api/qt/...`). Dữ liệu tài khoản nằm ở CSDL riêng `du_lieu_app/tai_khoan.db`, **tách khỏi** `hanh_vi.db` "
           "để dữ liệu thử nghiệm ẩn danh không bao giờ gắn với email.")
    t.bang([["Vai trò", "Chức năng"],
            ["Khách (chưa đăng nhập)", "Dùng đầy đủ khám phá, lập lịch, so sánh; dữ liệu theo mã phiên ngẫu nhiên"],
            ["Người dùng", "Đăng ký / đăng nhập; lưu lịch trình, mở lại trên thiết bị khác để sửa tiếp, xuất .ics; đổi tên, "
             "xóa lịch; gửi báo lỗi giá / giờ / vị trí của địa điểm và xem phản hồi; hồ sơ sở thích theo tài khoản; đổi "
             "tên, đổi mật khẩu, đăng xuất mọi thiết bị, xóa hồ sơ sở thích, xóa tài khoản"],
            ["Người dùng – tiện ích chuyến đi", "Trang chi tiết địa điểm, đánh giá sao + nhận xét, yêu thích; mỗi chuyến đã "
             "lưu có sổ chi tiêu và chia tiền nhóm (ai trả ai), danh sách hành lý gợi ý theo chuyến, đặt chỗ & ghi chú, "
             "link chia sẻ chỉ xem (người nhận chép được vào tài khoản, bạn đồng hành bình chọn 👍 / 👎 từng điểm không "
             "cần tài khoản), nhắc khi dự báo thời tiết đổi, số khẩn cấp, tải toàn bộ dữ liệu cá nhân"],
            ["Quản trị viên", "Tổng quan; quản lý người dùng (tìm, cấp / bỏ quyền, khóa, đặt lại mật khẩu tạm, xóa); xử lý "
             "báo lỗi; kiểm duyệt đánh giá; sửa dữ liệu địa điểm (giá vé, giờ mở cửa, thời lượng, ẩn, loại khỏi gợi ý, "
             "hủy chỉnh sửa); thêm địa điểm mới và nạp lại dữ liệu; giá vé theo mùa; chi phí vùng; chuyến liên vùng; "
             "thông báo; nghi vấn dữ liệu; chất lượng gợi ý theo vùng; sao lưu / khôi phục; nhật ký thao tác"]],
           [3.8, 12.2], "Vai trò và chức năng của module tài khoản")
    t.doan("Các tiện ích chuyến đi được chọn bằng cách đối chiếu với ứng dụng du lịch phổ biến: trang địa điểm và đánh "
           "giá (TripAdvisor), danh sách đã lưu (Google Maps), chia sẻ lịch và chia tiền nhóm (Wanderlog, Splitwise), "
           "danh sách hành lý (PackPoint), gom vé và mã đặt chỗ (TripIt). Mọi dữ liệu theo chuyến kiểm tra quyền sở hữu "
           "lịch trước khi đọc / ghi; link chia sẻ là chuỗi ngẫu nhiên 16 ký tự, chỉ lộ lịch trình (không lộ email, "
           "chi tiêu, đặt chỗ) và thu hồi được.")
    t.gach(["**Bảo mật:** mật khẩu băm PBKDF2-SHA256 (200.000 vòng, muối 16 byte); phiên đăng nhập là token ngẫu nhiên "
            "trong cookie HttpOnly, SameSite=Lax, hết hạn sau 30 ngày, CSDL chỉ lưu giá trị băm của token; sai mật khẩu 5 "
            "lần thì tạm khóa 5 phút; thông báo đăng nhập sai không lộ email nào đã đăng ký. Khóa tài khoản hoặc đặt lại "
            "mật khẩu thì đăng xuất ngay mọi phiên; mật khẩu tạm buộc người dùng đặt mật khẩu mới trước khi dùng tiếp.",
            "**Phân quyền:** quản trị viên đầu tiên được tạo bằng dòng lệnh (`tao_quan_tri.py`), không có API tự cấp "
            "quyền; luôn phải còn ít nhất một quản trị viên hoạt động; quản trị viên không tự hạ quyền / tự khóa được.",
            "**Sửa dữ liệu địa điểm áp dụng ngay:** chỉnh sửa được kiểm tra hợp lệ, ghi vào bảng `sua_dia_diem` (kèm giá "
            "trị cũ để hủy), áp ngay vào bộ lập lịch gốc; các bản sao trong kho bộ lập lịch nhận chỉnh sửa khi được mượn "
            "lần sau, nên không cần khởi động lại; khi khởi động, các chỉnh sửa còn hiệu lực được áp đè lên dữ liệu đã rà "
            "soát. Nhãn mức tin cậy của điểm ghi “quản trị viên sửa: <lý do>”.",
            "**Thêm địa điểm khi đang chạy:** địa điểm mới lưu trong `tai_khoan.db` và được **nối vào cuối** danh mục "
            "khi nạp lại dữ liệu (chạy nền, khoảng 15 giây với một bản sao bộ lập lịch); vì chỉ số các điểm cũ không đổi "
            "nên phiên và hồ sơ sở thích của người dùng đang dùng được giữ nguyên. Độ nổi tiếng của điểm mới lấy theo "
            "mức quản trị chọn (phân vị 25 / 50 / 75 % của các điểm cùng vùng) cho tới lần huấn luyện lại.",
            "**Lịch đã lưu:** lưu cả trạng thái lập lịch (để mở lại và sửa tiếp) lẫn bản chụp kết quả (để xem nhanh và "
            "vẫn xem được nếu bộ lập lịch đổi phiên bản).",
            "**Sao lưu:** dùng API backup của SQLite (an toàn khi đang ghi); tự động khi khởi động và khi bản mới nhất "
            "cũ hơn 24 giờ, giữ 30 bản; khôi phục phải gõ lại tên bản, kiểm tra toàn vẹn và phải còn quản trị viên, tự "
            "sao lưu bản hiện tại trước khi ghi đè.",
            "**Kiểm thử** qua API thật với CSDL tạm: `kiem_thu_tai_khoan.py` – 112 phép thử (tài khoản, quyền, lịch đã "
            "lưu, báo lỗi → sửa giá → áp vào lịch, giá theo mùa, thông báo, chi phí vùng, tải dữ liệu …); "
            "`kiem_thu_dia_diem_moi.py` – 29 (thêm địa điểm, nạp lại khi đang chạy); `kiem_thu_quan_tri_mo_rong.py` – 31 "
            "(chuyến liên vùng, nghi vấn dữ liệu, chất lượng, sao lưu / khôi phục); `kiem_thu_nguoi_dung_mo_rong.py` – 29 "
            "(chỉnh lịch bằng câu, bình chọn nhóm, nhắc dự báo, ẩm thực, nhãn câu tìm kiếm, PWA); `kiem_thu_tro_ly_ai.py` "
            "– 44 (trợ lý AI với mô hình giả và dịch vụ tìm kiếm giả, xem mục 3.3.10)."])
    t.doan("Bảng 3.7 liệt kê các bảng chính của `tai_khoan.db`.")
    t.bang([["Nhóm", "Bảng", "Nội dung"],
            ["Tài khoản", "nguoi_dung, phien_dn, dat_lai_mk, ho_so_tk", "Người dùng (mật khẩu băm), phiên đăng nhập "
             "(băm token), liên kết đặt lại mật khẩu, hồ sơ sở thích"],
            ["Chuyến đi", "lich_luu, chi_tieu, hanh_ly, dat_cho, binh_chon", "Lịch đã lưu (trạng thái + bản chụp, mã chia "
             "sẻ, thành viên), chi tiêu, hành lý, đặt chỗ, phiếu bình chọn của bạn đồng hành"],
            ["Địa điểm", "danh_gia, yeu_thich, bao_loi", "Đánh giá, yêu thích, báo lỗi và phản hồi"],
            ["Dữ liệu quản trị", "sua_dia_diem, dia_diem_them, gia_mua, sua_chi_phi, chuyen_lien_vung, thong_bao, "
             "nghi_van_bo_qua", "Chỉnh sửa địa điểm (kèm giá trị cũ), địa điểm thêm mới, giá theo mùa, chi phí vùng, "
             "chuyến liên vùng, thông báo, nghi vấn đã duyệt"],
            ["Kiểm soát", "nhat_ky_qt", "Nhật ký mọi thao tác quản trị"]],
           [2.6, 6.0, 7.4], "Các bảng của cơ sở dữ liệu tài khoản và quản trị (tai_khoan.db)")

    t.tieu_de("3.3.10. Module trợ lý AI (chatbot gọi công cụ)", 3)
    t.doan("Trợ lý AI (`web/backend/tro_ly_ai.py`, API `POST /api/chat`) cho phép hỏi đáp bằng tiếng Việt tự do. Thiết kế "
           "theo hướng **tác tử gọi công cụ** (tool calling): mô hình ngôn ngữ lớn không tự trả lời từ hiểu biết của nó mà "
           "đọc câu hỏi, chọn công cụ cần gọi, nhận kết quả rồi mới viết câu trả lời – ý tưởng kết hợp suy luận với hành "
           "động của ReAct [57] và mô hình tự dùng công cụ của Toolformer [58]. Mô hình dùng là gpt-oss-120b [59] chạy "
           "trên Groq qua API tương thích OpenAI có hỗ trợ gọi công cụ [60]; nhiệt độ 0,2, mức suy luận thấp để trả lời "
           "nhanh. Quy trình được trình bày ở Hình 3.7.")
    t.hinh("h3_7_tro_ly_ai.png", "Quy trình xử lý một câu hỏi của trợ lý AI")
    t.doan("Trừ công cụ tra giá trên web, mỗi **công cụ là một chức năng đã có** của ứng dụng (Bảng 3.8), nên kết quả "
           "trùng với khi người dùng bấm trên giao diện. Công cụ tra giá trên web là nguồn bên ngoài duy nhất: kết quả "
           "của nó được trình bày tách riêng, ghi “chưa kiểm chứng” và không bao giờ ghi vào dữ liệu ứng dụng. Trợ lý chỉ "
           "đọc dữ liệu; lịch do trợ lý lập được lưu vào phiên "
           "như khi bấm “Lập lịch”, không ghi vào tài khoản.")
    t.bang([["Công cụ", "Chức năng sẵn có được gọi", "Trả về"],
            ["tim_diem_den", "So khớp câu e5 + gợi ý vùng theo tháng (mục 3.3.2, 3.3.3)", "Tối đa 6 vùng, điểm khớp, "
             "lưu ý mùa"],
            ["thong_tin_dia_diem", "Tìm địa điểm theo tên (bỏ dấu, theo vùng hoặc cả nước)", "Chi tiết điểm khớp nhất + "
             "các điểm trùng tên"],
            ["chi_tiet_dia_diem", "Trang chi tiết địa điểm", "Giá vé, giờ mở cửa, mô tả, nguồn, mức tin cậy"],
            ["chi_phi_vung", "Bảng chi phí vùng do quản trị nhập", "Giá phòng theo hạng, ăn uống, taxi, khu nên ở, nguồn"],
            ["thoi_tiet", "Thời tiết hiện tại (WeatherAPI.com)", "Nhiệt độ, mô tả, mưa 3 giờ tới"],
            ["lap_lich", "Hiểu câu + lập lịch tối ưu (mục 3.3.4, 3.3.5)", "Lịch đầy đủ, tổng chi phí, hoặc câu cần hỏi "
             "lại"],
            ["tra_gia_web", "Tìm kiếm web qua Tavily [61] (không phải chức năng sẵn có); máy chủ tự ghép câu tìm từ tên "
             "địa điểm chuẩn, lưu đệm 12 giờ, tối đa 30 lần / ngày", "Trích đoạn, tên trang, ngày đăng (trang .gov.vn xếp "
             "trước) + giá của ứng dụng để so sánh"]],
           [3.4, 6.8, 5.8], "Các công cụ của trợ lý AI và chức năng tương ứng")
    t.doan("Các quyết định thiết kế chính:")
    t.gach(["**Số liệu chỉ từ công cụ:** chỉ dẫn hệ thống (7 quy tắc) yêu cầu mọi giá, giờ, chi phí, nhiệt độ phải lấy từ "
            "kết quả công cụ và nêu kèm nguồn / mức tin cậy; ứng dụng không có giá thời gian thực nên câu hỏi “giá mới "
            "nhất” được trả lời bằng giá của ứng dụng kèm nguồn và ngày kiểm tra, cộng với kết quả tra web tách riêng "
            "(“Trên web (chưa kiểm chứng): <trang> ghi … (đăng ngày …)”) – chỉ nêu con số có nguyên văn trong trích đoạn; "
            "máy chủ đối chiếu lại: con số giá trong câu trả lời không có trong dữ liệu vừa tra thì bị gắn cảnh báo. "
            "Kết quả công cụ, kể cả nội dung trang web, được coi là dữ liệu, không phải mệnh lệnh. Một bộ lọc cuối xóa "
            "mọi tên trường dữ liệu (dạng `abc_xyz`) khỏi câu trả lời, vì khi thử nghiệm mô hình đã chép tên trường vào "
            "câu trả lời.",
            "**Bám đúng ý người dùng:** người dùng đã nêu nơi đến thì trợ lý không gợi ý vùng khác; tên vùng (“Đà Nẵng”) "
            "được nhận ra trước khi tìm như tên địa điểm. Mô tả công cụ không chứa câu ví dụ, vì khi thử nghiệm mô hình đã "
            "chép nguyên câu ví dụ làm tham số và gợi ý sai vùng.",
            "**Tên tiếng Việt:** kết quả công cụ đi qua lớp tên hiển thị (70 tên đã duyệt) trước khi gửi cho mô hình, để "
            "câu trả lời không dùng tên tiếng Anh của nguồn dữ liệu mở.",
            "**Thẻ bấm được:** cùng với câu trả lời, máy chủ trả các thẻ (vùng, địa điểm, chi phí, thời tiết, lịch) dựng từ "
            "kết quả công cụ; thẻ vùng chỉ giữ các vùng được nhắc trong câu trả lời, theo thứ tự nhắc. Thẻ lịch mang toàn "
            "bộ kết quả lập lịch để giao diện hiện lịch đầy đủ với các thao tác như lịch thường; thẻ vùng mở bước 2 của "
            "Khám phá.",
            "**Giới hạn chi phí:** tối đa 6 lượt gọi mô hình cho một câu hỏi, gửi kèm 12 tin gần nhất, kết quả mỗi công cụ "
            "cắt ở 6.000 ký tự; chỉ dẫn và mô tả công cụ được rút gọn vì chúng được gửi lại ở mỗi lượt, mà gói miễn phí "
            "giới hạn số token theo phút và theo ngày.",
            "**Dự phòng:** thiếu khóa API, lỗi mạng hay hết hạn mức thì giao diện báo rõ; nếu câu ở trang chính là yêu cầu "
            "lập lịch (không phải câu hỏi), ứng dụng chuyển thẳng câu đó cho bộ hiểu câu và bộ lập lịch nên người dùng "
            "vẫn có lịch. Hết hạn mức ngày thì báo số phút cần chờ theo phản hồi của Groq.",
            "**Riêng tư:** chỉ nội dung trò chuyện và dữ liệu địa điểm công khai được gửi tới Groq, không gửi email hay "
            "thông tin tài khoản; trang chính ghi rõ điều này dưới ô nhập. Câu tìm gửi tới Tavily do máy chủ ghép từ tên "
            "địa điểm, không chứa câu chat; tên có dấu hiệu thông tin cá nhân (email, dãy số dài) bị từ chối.",
            "**Kiểm thử:** `kiem_thu_tro_ly_ai.py` – 44 phép thử dùng mô hình giả và dịch vụ tìm kiếm giả (không gọi Groq "
            "hay Tavily thật): chọn và chạy đúng công cụ, kết quả trùng API gốc, thẻ, nhận tên vùng, tên tiếng Việt, "
            "trạng thái giá, câu tìm web không chứa câu chat, lưu đệm và trần lượt tra web, xử lý lỗi và hạn mức. Đây là kiểm "
            "thử chức năng, không phải đánh giá chất lượng câu trả lời của mô hình ngôn ngữ."])

    # ================================================================ 3.4
    t.tieu_de("3.4. Kết luận", 2)
    t.doan("Chương 3 đã phân tích yêu cầu và trình bày thiết kế hệ thống. Từ 16 chức năng cho du khách, 7 nhóm chức năng "
           "quản trị và các yêu cầu phi chức năng – nổi bật là ngân sách không được vượt, phản hồi nhanh, gợi ý giải thích "
           "được, số liệu có nguồn và tôn trọng quyền riêng tư – chương đã lý giải các lựa chọn kỹ thuật: LightGBM "
           "LambdaMART cho gợi ý, e5 bi-encoder kết hợp TF-IDF cho so khớp câu, OR-Tools cho lập lịch có ràng buộc "
           "chi phí, mô hình ngôn ngữ lớn gọi công cụ cho trợ lý AI, FastAPI và React cho ứng dụng web, SQLite cho lưu "
           "trữ.")
    t.doan("Kiến trúc bốn lớp tách biệt giao diện, API và nghiệp vụ, mô hình AI và dữ liệu, với việc huấn luyện được thực "
           "hiện ngoại tuyến. Thiết kế chi tiết các module – gợi ý điểm tiếp theo, so khớp câu qua máy chủ nhúng, gợi ý vùng "
           "theo tháng, hiểu câu yêu cầu, lập lịch tối ưu, cá nhân hóa trong phiên, tài khoản và quản trị, trợ lý AI – cùng kiến "
           "trúc dữ liệu là cơ sở để Chương 4 trình bày việc xây dựng, thử nghiệm và đánh giá hệ thống. Các chức năng "
           "dùng luật (chỉnh lịch bằng câu, tự kiểm tra dữ liệu, nhắc dự báo) được ghi rõ là luật, không phải học máy.")


if __name__ == "__main__":
    t = Chuong(3)
    noi_dung(t)
    t.luu(RA)
    print("ghi", RA, "-", t.so_hinh, "hinh,", t.so_bang, "bang,", t.so_ct, "cong thuc")
