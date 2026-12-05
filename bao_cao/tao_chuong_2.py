# -*- coding: utf-8 -*-
"""
TAO FILE WORD "CHUONG 2: PHUONG PHAP DE XUAT" (bo cuc theo mau do an: y tuong -> luu do -> du lieu -> xay dung va huan
luyen mo hinh -> trien khai -> ket luan). So lieu lay tu du lieu / ket qua that (du_lieu_train/, results/, models/);
ket qua tren tap kiem tra C de danh cho Chuong 4. Dung lai lop Chuong va ham OMML cua tao_chuong_1.py.
Trich dan [n] theo danh muc chung bao_cao/tai_lieu_tham_khao.py.
CHAY (tu thu muc tripbuilder):  python bao_cao/tao_chuong_2.py  -> bao_cao/Chuong_2_Phuong_phap_de_xuat.docx
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tao_bao_cao_word as W  # noqa: E402
from tao_chuong_1 import Chuong, D, F, HAT, SUB, SUM, SUP, r, s_, tx  # noqa: E402

RA = os.path.join(W.HERE, "bao_cao", "Chuong_2_Phuong_phap_de_xuat.docx")
HINH_2 = os.path.join(W.HERE, "bao_cao", "hinh_chuong_2")
HINH_BC = os.path.join(W.HERE, "bao_cao", "hinh_bao_cao")


def hinh(t, thu_muc, ten, chu_thich, rong=W.NOI_DUNG_CM):
    W.HINH = thu_muc
    t.hinh(ten, chu_thich, rong)


def noi_dung(t):
    t.tieu_de_chuong("Phương pháp đề xuất gợi ý điểm đến và so khớp nhu cầu du lịch")
    t.doan("Trên cơ sở lý thuyết của Chương 1, chương này trình bày ý tưởng và phương pháp đề xuất, lưu đồ thuật toán của "
           "hai mô-đun, quy trình thu thập và tiền xử lý dữ liệu, cách xây dựng và huấn luyện từng mô hình, phương pháp "
           "tối ưu lịch trình dùng điểm của hai mô-đun, và cách triển khai trong ứng dụng. Kết quả trên tập kiểm tra và so sánh với các phương pháp cơ sở được dành cho Chương 4.")

    # ================================================================ 2.1
    t.tieu_de("2.1. Ý tưởng nghiên cứu và phương pháp đề xuất", 2)
    t.tieu_de("2.1.1. Nhận diện vấn đề và ý tưởng cốt lõi", 3)
    t.doan("Như đã phân tích ở Chương 1, bài toán gợi ý du lịch có đặc thù khởi đầu lạnh: phần lớn người dùng không có "
           "lịch sử cá nhân, và mỗi chuyến đi chỉ kéo dài vài ngày. Các cách gợi ý đơn giản thường gặp trong ứng dụng du "
           "lịch đều có hạn chế rõ ràng:")
    t.gach(["**Gợi ý điểm gần nhất:** dễ cài đặt nhưng bỏ qua việc điểm đó có đáng đi hay không, có hợp với những gì "
            "du khách vừa đi hay không.",
            "**Gợi ý điểm phổ biến nhất:** mọi người nhận cùng một danh sách, không phản ánh ngữ cảnh của chuyến đi "
            "(vừa đi đâu, đang ở đâu, đi vào mùa nào).",
            "**Luật viết tay** (“đi chùa xong thì đi chợ”): không bao quát được hàng nghìn địa điểm của 33 vùng du lịch "
            "và khó cập nhật.",
            "**Tìm kiếm theo từ khóa:** người dùng thường mô tả mong muốn (“muốn tắm biển, ăn hải sản”) chứ không gõ "
            "đúng tên địa điểm, nên so khớp mặt chữ bỏ sót nhiều kết quả đúng nghĩa."])
    t.doan("Từ đó, ý tưởng cốt lõi của đồ án là **để mô hình học từ hành vi thật của nhiều du khách** thay vì dựa vào luật "
           "cố định. Thay vì hỏi “điểm nào gần nhất?”, hệ thống hỏi: “những du khách đã đi giống hành trình này thường "
           "đi tiếp đến đâu, vào giờ nào, mùa nào?”. Câu trả lời được rút ra từ hơn mười ba nghìn hành trình thật của "
           "các tour du lịch và của du khách tự túc. Song song, để người dùng có thể diễn đạt nhu cầu bằng lời, hệ "
           "thống cần **hiểu nghĩa** của câu tiếng Việt và so khớp với mô tả địa điểm theo nghĩa thay vì theo mặt chữ.")

    t.tieu_de("2.1.2. Phương pháp đề xuất", 3)
    t.doan("Đồ án đề xuất hệ thống gồm hai mô-đun trí tuệ nhân tạo hoạt động độc lập, cùng trả về một danh sách địa điểm "
           "được xếp hạng (Hình 2.1):")
    t.gach(["**Mô-đun 1 – Gợi ý điểm đến tiếp theo:** phát biểu dưới dạng bài toán học xếp hạng (mục 1.3). Mỗi ứng viên "
            "được mô tả bằng 22 đặc trưng, gồm hành vi tập thể, mức thích nghi theo phiên hiện tại, khoảng cách, thời "
            "gian và thuộc tính địa điểm; mô hình LightGBM [21] với mục tiêu LambdaMART [18] học cách kết hợp chúng.",
            "**Mô-đun 2 – So khớp câu mô tả với địa điểm:** dùng mô hình bi-encoder [27] multilingual-e5 [53] được tinh "
            "chỉnh trên dữ liệu du lịch toàn quốc (mục 1.4), kết hợp với TF-IDF [23] để vừa hiểu nghĩa vừa không bỏ sót từ khóa riêng."])
    hinh(t, HINH_2, "h2_1_tong_quan_phuong_phap.png", "Tổng quan phương pháp đề xuất gồm hai mô-đun", 15.5)
    t.doan("Hai mô-đun dùng chung một nguồn dữ liệu nền gồm hành trình thật và mô tả địa điểm (mục 2.3), nhưng được "
           "huấn luyện và đánh giá riêng. Cách tách này giúp mỗi mô-đun có thước đo rõ ràng và có thể thay thế hoặc cải "
           "tiến độc lập.")
    t.doan("Hình 2.2 cho thấy toàn bộ quy trình (pipeline) từ dữ liệu đến ứng dụng, gồm năm chặng:")
    hinh(t, HINH_2, "h2_2_pipeline_tong_the.png", "Quy trình tổng thể từ dữ liệu mở đến ứng dụng", 16)
    t.gach(["**Nguồn dữ liệu mở:** lịch trình tour, ảnh có định vị, đánh giá TripAdvisor, cùng dữ liệu địa lý và mô tả "
            "địa điểm (Wikidata, Wikipedia, OpenStreetMap, Overture…), đường đi OSRM và khí hậu (mục 2.3.1).",
            "**Xử lý và chia tập:** trích chuỗi địa điểm thành 13.122 hành trình, chia A / B / C theo nhóm; xây dựng danh "
            "mục địa điểm, câu mô tả đã che tên, câu người dùng và câu tổng hợp (mục 2.3).",
            "**Huấn luyện và chọn tham số:** mô-đun 1 học trên A và chọn trên B (mục 2.4, Hình 2.6); mô-đun 2 tinh chỉnh "
            "multilingual-e5 và chọn trên tập phát triển (mục 2.5, Hình 2.10). Tập kiểm tra chỉ dùng một lần ở Chương 4.",
            "**Sản phẩm đã lưu:** mô hình, thống kê tính sẵn, tham số đã chọn và vectơ địa điểm – ứng dụng chỉ nạp, không "
            "huấn luyện lại.",
            "**Ứng dụng:** giao diện web, máy chủ ứng dụng có bộ lập lịch OR-Tools (mục 2.6) và máy chủ nhúng câu riêng "
            "(mục 2.7)."])

    # ================================================================ 2.2
    t.tieu_de("2.2. Lưu đồ thuật toán của phương pháp đề xuất", 2)
    t.tieu_de("2.2.1. Lưu đồ mô-đun gợi ý điểm đến tiếp theo", 3)
    hinh(t, HINH_2, "h2_2_luu_do_mo_dun_1.png", "Lưu đồ thuật toán gợi ý điểm đến tiếp theo", 12.5)
    t.doan("Các bước trong lưu đồ Hình 2.3:")
    t.gach(["**Bước 1 – Nhận ngữ cảnh:** danh sách điểm đã chọn theo thứ tự (p₁, …, pₖ), giờ hiện tại, tháng đi và các "
            "điểm đã đi ở những ngày trước của chuyến.",
            "**Bước 2 – Lấy ứng viên:** mọi địa điểm cùng vùng du lịch với hành trình mà du khách chưa ghé.",
            "**Bước 3 – Tính đặc trưng:** với mỗi ứng viên, tính 22 đặc trưng (mục 2.4.2). Các thống kê hành vi tập thể "
            "(xác suất chuyển tiếp, độ phổ biến …) đã được tính sẵn từ dữ liệu huấn luyện, nên bước này chỉ là tra bảng "
            "và vài phép tính vectơ.",
            "**Bước 4 – Chấm điểm:** mô hình LightGBM trả về một điểm số cho mỗi ứng viên; danh sách được sắp xếp giảm dần.",
            "**Bước 5 – Hiển thị:** k ứng viên đầu được hiển thị kèm lý do dễ hiểu lấy từ đặc trưng nổi bật (ví dụ “nhiều "
            "du khách đi sau điểm vừa chọn”, “cách 1,2 km”).",
            "**Bước 6 – Lặp:** khi người dùng chọn thêm một điểm, điểm đó được nối vào hành trình và quy trình lặp lại "
            "với ngữ cảnh mới; gợi ý vì thế thay đổi theo từng lựa chọn."])

    t.tieu_de("2.2.2. Lưu đồ mô-đun so khớp câu với địa điểm", 3)
    t.doan("Lưu đồ Hình 2.4 gồm hai nhánh xử lý song song trên cùng một câu của người dùng, sau đó kết hợp điểm:")
    hinh(t, HINH_2, "h2_3_luu_do_mo_dun_2.png", "Lưu đồ thuật toán so khớp câu mô tả với địa điểm", 14.5)
    t.gach(["**Nhánh ngữ nghĩa:** câu được thêm tiền tố “query: ” theo quy ước của e5 (không cần tách từ vì e5 dùng từ "
            "con), sau đó mã hóa thành vectơ 768 chiều. Vectơ mô tả của mọi địa điểm đã được tính một lần và lưu sẵn, nên chỉ cần tính cosine.",
            "**Nhánh từ vựng:** câu được biểu diễn bằng TF-IDF và so với tài liệu mô tả của từng địa điểm.",
            "**Kết hợp:** điểm của mỗi nhánh được chuẩn hóa z-score trong phạm vi tìm (một vùng hoặc cả nước), rồi tổ hợp "
            "tuyến tính với trọng số α theo công thức (1.15); danh sách được sắp xếp và trả về k địa điểm đầu."])

    # ================================================================ 2.3
    t.tieu_de("2.3. Thu thập và tiền xử lý dữ liệu", 2)
    t.doan("Không có bộ dữ liệu công khai nào về hành trình du lịch tại Việt Nam ở mức từng địa điểm, nên đồ án tự xây "
           "dựng dữ liệu từ các nguồn mở. Quá trình gồm bốn giai đoạn: thu thập, trích chuỗi địa điểm, xây dựng dữ liệu "
           "văn bản và chia tập (Hình 2.5). Mọi bước được tự động hóa bằng chương trình nên có thể chạy lại để tái lập "
           "dữ liệu.")
    hinh(t, HINH_2, "h2_4_quy_trinh_du_lieu.png", "Quy trình xây dựng dữ liệu hành trình")

    t.tieu_de("2.3.1. Giai đoạn 1: Thu thập dữ liệu thô", 3)
    t.doan("Bảng 2.1 liệt kê các nguồn dữ liệu được thu thập, nội dung lấy về và mục đích sử dụng của từng nguồn.")
    t.bang([["Nguồn", "Nội dung lấy về", "Dùng cho"],
            ["Trang lịch trình tour của 15 công ty du lịch", "Mô tả lịch trình từng ngày", "Hành trình (mô-đun 1), câu mô tả "
             "(mô-đun 2)"],
            ["YFCC100M [32] (ảnh Flickr giấy phép Creative Commons)", "Ảnh có tọa độ và giờ chụp", "Hành trình tự túc thật"],
            ["Wikimedia Commons", "Ảnh có tọa độ, giấy phép mở", "Hành trình tự túc"],
            ["Wikidata [33], Wikipedia, Wikivoyage", "Tên, tọa độ, bài viết mô tả địa điểm", "Danh mục địa điểm, văn bản mô tả"],
            ["OpenStreetMap [34], Overture Maps [35]", "Địa điểm, quán ăn, dịch vụ xung quanh", "Từ điển tên, đặc trưng địa điểm"],
            ["OSRM [36]", "Thời gian và quãng đường di chuyển", "Khoảng cách giữa các địa điểm"],
            ["Open-Meteo [37]", "Khí hậu theo tháng", "Gợi ý theo mùa"]],
           [5.4, 5.2, 5.4], "Các nguồn dữ liệu được thu thập")
    t.doan("Việc thu thập tuân thủ điều khoản sử dụng và tệp robots.txt của từng trang; đồ án không thu thập dữ liệu từ "
           "các nền tảng cấm thu thập tự động (như Google Maps, TripAdvisor).")

    t.tieu_de("2.3.2. Giai đoạn 2: Trích chuỗi địa điểm thành hành trình", 3)
    t.doan("**a) Từ lịch trình tour.** Mô tả mỗi ngày của tour là văn bản tự do. Hệ thống trích tên địa điểm theo thứ tự "
           "xuất hiện như sau:")
    t.gach(["Chỉ giữ tour trong nước (tiêu đề và mô tả có địa danh Việt Nam, không có địa danh nước ngoài).",
            "Xây từ điển tên từ Overture Maps (khoảng 1,57 triệu mục) và Wikidata; chỉ giữ tên có tính du lịch (bắt đầu "
            "bằng từ chỉ loại như chùa, đền, chợ, bảo tàng, hồ, thác, bãi, đảo … hoặc thuộc loại hình du lịch), dài từ "
            "2 âm tiết.",
            "Quét văn bản từ trái sang phải, ưu tiên cụm khớp dài nhất (2–8 âm tiết), giữ nguyên thứ tự xuất hiện.",
            "Khi một tên có nhiều vị trí, chọn vị trí gần tâm vùng của ngày đó nhất, bỏ nếu cách quá 120 km; gộp các vị trí "
            "cách nhau dưới 150 m thành một địa điểm.",
            "Gom các tour gần trùng nhau (cùng tuyến, khác ngày khởi hành hoặc giá) thành một nhóm khi độ tương đồng "
            "Jaccard của tập địa điểm từ 0,6 trở lên, để phục vụ việc chia tập ở giai đoạn 4."])
    t.doan("**b) Từ ảnh có định vị (YFCC100M, Commons).** Ảnh của cùng một người được sắp theo thời gian chụp; mỗi ảnh được "
           "gán vào địa điểm gần nhất trong phạm vi 100 m (250 m với công viên, cảnh quan thiên nhiên). Chuỗi ảnh được "
           "tách thành chuyến mới khi hai ảnh liên tiếp cách nhau quá 8 giờ; các ảnh liên tiếp tại cùng địa điểm gộp "
           "thành một lượt ghé. Khác với tour, dữ liệu ảnh cho **giờ ghé thật** và thời gian lưu lại tại mỗi điểm.")
    t.bang([["Nguồn", "Số hành trình", "Tỉ lệ"],
            ["Lịch trình tour (15 công ty)", "9.476", "72,2 %"],
            ["Ảnh YFCC100M", "2.992", "22,8 %"],
            ["Ảnh Wikimedia Commons", "654", "5,0 %"],
            ["Tổng", "13.122", "100 %"]],
           [7.0, 3.5, 3.0], "Thống kê hành trình sau tiền xử lý", so_canh_phai=(1, 2))
    t.doan("Bộ dữ liệu cuối gồm 13.122 hành trình (mỗi hành trình là một ngày đi) với 30.193 lượt ghé, thuộc 33 vùng du "
           "lịch; trung vị 2 điểm mỗi ngày (Bảng 2.2). Dữ liệu được lưu thành hai bảng: bảng hành trình (12 cột: mã hành "
           "trình, nguồn, nhóm, công ty, vùng, số điểm, ngày, tập …) và bảng lượt ghé (6 cột: mã hành trình, thứ tự ghé, "
           "mã địa điểm, giờ đến – rời, số ảnh). Danh mục địa điểm gồm 1.301 địa điểm với 88 cột: "
           "tọa độ, nhóm loại, 12 nhãn chủ đề (biển đảo, núi đèo, tâm linh, lịch sử …), số nguồn xác nhận, có bài "
           "Wikipedia hay không, số quán ăn và điểm tham quan xung quanh, thời gian tham quan ước tính.")
    t.doan("Một hạn chế cần ghi nhận: lịch trình tour không ghi giờ cho từng điểm, nên giờ của dữ liệu tour chỉ giữ thứ "
           "tự trong ngày; chỉ dữ liệu ảnh và một phần tour có ghi giờ rõ (3.863 lượt ghé) mang giờ thật.")

    t.tieu_de("2.3.3. Giai đoạn 3: Xây dựng dữ liệu câu mô tả cho mô-đun 2", 3)
    t.doan("Ý tưởng chính: trong lịch trình tour, mỗi câu thường mô tả một hoạt động tại một địa điểm cụ thể. Nếu **che "
           "tên địa điểm** trong câu (thay bằng “[địa điểm]”) thì thu được một cặp (câu mô tả hoạt động → địa điểm đúng). "
           "Mô hình học từ các cặp này buộc phải hiểu nghĩa hoạt động (“đi cáp treo”, “ngắm hoàng hôn”) thay vì dựa "
           "vào tên riêng, nhờ đó áp dụng được cho câu do người dùng tự viết. Bảng 2.3 tóm tắt các tập dữ liệu văn bản.")
    t.bang([["Tệp", "Số dòng", "Vai trò"],
            ["Câu mô tả giai đoạn đầu (Đà Nẵng – Hội An, Huế)", "9.992", "Tinh chỉnh PhoBERT bản đầu (mốc so sánh); tài "
             "liệu các địa điểm đã rà tay của ứng dụng"],
            ["Câu mô tả tour toàn quốc", "24.536", "Tinh chỉnh mô hình e5 của ứng dụng (tập train), chọn epoch (val), "
             "đánh giá (test)"],
            ["Câu tổng hợp toàn quốc", "343", "Câu kiểu người dùng do mô hình ngôn ngữ viết, 30 vùng: train 171, dev 69, "
             "test 103"],
            ["Tài liệu mô tả địa điểm toàn quốc", "1.149", "Tài liệu mô tả địa điểm (chỉ ghép từ câu tập huấn luyện)"],
            ["Câu người dùng có gán nhãn", "121", "Câu người dùng có gán nhãn: dev 41, test 80"]],
           [6.8, 2.0, 7.2], "Dữ liệu văn bản của mô-đun 2", so_canh_phai=(1,))
    t.doan("Tệp tinh chỉnh chính gồm 9.992 câu về 142 địa điểm và 20 khách sạn của Đà Nẵng – Hội An (6.037 câu) và Huế "
           "(3.955 câu); 8.368 câu tiếng Việt và 1.624 câu tiếng Anh. Nguồn câu gồm Wikipedia (2.531), trang mô tả địa "
           "điểm (1.977), lịch trình tour (1.954), đánh giá khách sạn (1.855) và các nguồn khác. Mỗi dòng có 11 cột "
           "(Bảng 2.4):")
    t.bang([["Cột", "Ý nghĩa"],
            ["loai, ma", "Loại (địa điểm / khách sạn) và mã – nhãn đúng của câu"],
            ["ten, vung, nhom_dd", "Tên, vùng, loại địa điểm"],
            ["cau_goc", "Câu gốc, ví dụ “Quý khách đi cáp treo, tham quan Vườn Tháp Tổ, Chùa Hoa Yên”"],
            ["cau_che", "Câu đã che tên: “quý khách đi cáp treo tham quan vườn tháp tổ [địa điểm]”"],
            ["ngon_ngu, nguon", "Tiếng Việt / tiếng Anh; nguồn của câu"],
            ["tai_lieu", "Tài liệu mô tả địa điểm (phía được so khớp)"],
            ["tap", "train / val / test"]],
           [4.2, 11.8], "Cấu trúc tệp dữ liệu tinh chỉnh của mô-đun 2")
    t.doan("Ngoài câu tự động sinh từ tour, đồ án xây dựng bộ 121 câu do tác giả viết, mỗi câu được gán các địa điểm "
           "phù hợp, ví dụ “muốn ngắm tượng Phật Bà cao nhất nhìn ra biển” → Chùa Linh Ứng Bãi Bụt. Bộ câu này gần với "
           "cách người dùng thật diễn đạt, được chia thành tập dev (41 câu, dùng chọn trọng số α) và tập test (80 câu, "
           "chỉ dùng để báo cáo ở Chương 4).")
    t.doan("Bộ 121 câu chỉ thuộc Đà Nẵng – Hội An và Huế, trong khi ứng dụng phục vụ toàn quốc. Để có câu kiểu người dùng ở các vùng "
           "khác, đồ án bổ sung 343 **câu tổng hợp**: câu do mô hình ngôn ngữ lớn (Claude) viết theo hướng dẫn của tác giả, "
           "mỗi câu gắn với các địa điểm đích có thật trong danh mục, ví dụ “bãi đá bazan hình lục giác xếp chồng như tổ ong” → "
           "Ghềnh Đá Đĩa (Phú Yên). Câu tổng hợp phủ 30 vùng (không gồm các vùng của bộ 121 câu) và được chia theo địa điểm đích "
           "thành train 171, dev 69, test 103 câu, nên địa điểm của câu test không xuất hiện trong câu train. Đây **không "
           "phải câu của người thật**: chúng giúp mô hình làm quen với cách diễn đạt ý định (“muốn…”, “thích…”) thay vì "
           "câu mô tả hoạt động của tour, nhưng không thay được dữ liệu người dùng thật.")

    t.tieu_de("2.3.4. Giai đoạn 4: Phân chia dữ liệu và chống rò rỉ", 3)
    t.doan("Một bước quan trọng là chia dữ liệu sao cho kết quả đánh giá phản ánh đúng khả năng gợi ý cho du khách mới. "
           "Nếu chia ngẫu nhiên theo dòng, các tour gần trùng nhau của cùng một công ty, hoặc các ngày của cùng một người "
           "chụp ảnh, sẽ rơi vào cả tập huấn luyện lẫn tập kiểm tra; mô hình khi đó chỉ cần “nhớ” tour mà vẫn đạt điểm "
           "cao – đây là rò rỉ dữ liệu (data leakage) [38]. Bảng 2.5 trình bày cách chia ba tập A, B, C của đồ án.")
    t.bang([["Tập", "Tỉ lệ", "Hành trình", "Lần dự đoán", "Vai trò"],
            ["A", "60 %", "7.872", "9.112", "Huấn luyện; tính mọi thống kê hành vi"],
            ["B", "20 %", "2.626", "2.927", "Chọn siêu tham số, dừng sớm"],
            ["C", "20 %", "2.624", "2.994", "Kiểm tra – chỉ dùng một lần để báo cáo"]],
           [1.4, 1.6, 2.4, 2.6, 8.0], "Chia tập dữ liệu theo người / nhóm tour", so_canh_phai=(1, 2, 3))
    t.gach(["**Chia theo nhóm:** mọi ngày của một nhóm tour gần trùng (hoặc của một người chụp ảnh) nằm trọn trong một "
            "tập; tỉ lệ 60 / 20 / 20 được cân theo số hành trình, riêng cho từng nguồn, với hạt giống ngẫu nhiên cố định.",
            "**Thống kê chỉ từ tập A:** các đặc trưng hành vi tập thể (xác suất chuyển tiếp, độ phổ biến …) chỉ được tính "
            "trên A. Riêng mẫu huấn luyện thuộc A dùng thống kê **out-of-fold** 5 phần theo nhóm: thống kê cho một hành "
            "trình được tính từ 4 phần còn lại, để hành trình đó không “nhìn thấy” chính nó.",
            "**Văn bản cũng theo cùng cách chia:** tài liệu mô tả địa điểm chỉ ghép từ câu thuộc tập huấn luyện; tập "
            "train / val / test của câu mô tả đặt theo A / B / C của nhóm tour."])

    # ================================================================ 2.4
    t.tieu_de("2.4. Xây dựng và huấn luyện mô hình gợi ý điểm đến tiếp theo", 2)
    t.tieu_de("2.4.1. Tạo mẫu huấn luyện", 3)
    t.doan("Mỗi hành trình gồm n điểm sinh ra n − 1 tình huống dự đoán: với k = 1, …, n − 1, biết k điểm đầu, mô hình "
           "phải xếp hạng các ứng viên và đáp án đúng là điểm thứ k + 1. Tập ứng viên gồm mọi địa điểm cùng vùng chưa "
           "ghé; tình huống bị bỏ qua nếu đáp án không thuộc tập ứng viên hoặc có ít hơn 2 ứng viên. Nhãn của mỗi cặp "
           "(tình huống, ứng viên) là 1 nếu ứng viên là điểm được ghé tiếp theo, ngược lại là 0. Trung bình mỗi tình huống "
           "có khoảng 69 ứng viên; mỗi tình huống là một “truy vấn” (nhóm) trong LambdaMART.")

    t.tieu_de("2.4.2. Thiết kế đặc trưng", 3)
    t.doan("Mỗi cặp (tình huống, ứng viên j) được mô tả bằng 22 đặc trưng chia thành 5 nhóm (Bảng 2.6). Hai đặc trưng hành vi tập thể "
           "quan trọng nhất được tính như sau (với pₖ là điểm vừa ghé, T(i, j) là số lần j được ghé ngay sau i trong tập A):")
    t.cong_thuc(tx("chuyen") + D(r("j")) + r("=") + F(r("T") + D(SUB(r("p"), r("k")) + r(",j")),
                                                     SUM(r("j'"), None, r("T") + D(SUB(r("p"), r("k")) + r(",j'")))))
    t.cong_thuc(tx("cung_chuyen") + D(r("j")) + r("=") + F(r("1"), r("k")) +
                SUM(r("t=1"), r("k"), SUB(r("P"), tx("cùng")) + D(SUB(r("p"), r("t")) + r(",j"))))
    t.trong_do(["chuyen(j): xác suất chuyển tiếp kiểu chuỗi Markov từ điểm vừa ghé sang j;",
                "P_cùng(pₜ, j): xác suất j nằm trong cùng một hành trình với điểm pₜ;",
                "cung_chuyen(j): trung bình trên **mọi** điểm đã ghé trong phiên – đây là phần “thích nghi theo phiên”: "
                "mỗi điểm người dùng chọn thêm đều làm thay đổi gợi ý."])
    t.bang([["Nhóm", "Đặc trưng", "Ý nghĩa"],
            ["Hành vi tập thể (tính từ A)", "pho_bien", "Số người / đoàn đã từng ghé ứng viên"],
            ["", "chuyen, chuyen_dem", "Xác suất (2.1) và số lần chuyển tiếp thật (log) từ điểm vừa ghé"],
            ["", "cung_chuyen", "Mức hay đi cùng hành trình với các điểm đã ghé (2.2)"],
            ["", "gio_khop", "Tỉ lệ lượt ghé ứng viên rơi vào khung 3 giờ hiện tại (chỉ có khi có giờ thật)"],
            ["", "o_lai", "Thời gian lưu lại trung bình (phút) đo từ ảnh"],
            ["", "mua_khop", "Tỉ lệ lượt ghé ứng viên rơi vào mùa của chuyến đi"],
            ["Không gian", "kc_km, kc_hang", "Khoảng cách tới điểm vừa ghé và thứ hạng khoảng cách trong tập ứng viên"],
            ["Thích nghi phiên, nội dung", "loai_ty_le, cung_loai", "Tỉ lệ điểm đã ghé cùng nhóm loại; cùng loại với điểm "
             "vừa ghé"],
            ["", "da_ghe_truoc", "Đã ghé ở những ngày trước của chuyến"],
            ["", "cos_noi_dung, cos_max", "Cosine TF-IDF giữa mô tả ứng viên và các điểm đã ghé (trung bình, lớn nhất)"],
            ["", "the_khop", "Cosine giữa vectơ 12 nhãn chủ đề của ứng viên và trung bình các điểm đã ghé"],
            ["Thuộc tính địa điểm", "thoi_gian_uoc, so_xac_nhan", "Thời gian tham quan ước tính; số nguồn xác nhận địa "
             "điểm"],
            ["", "dv_an_uong, dv_tham_quan, co_wiki", "Số quán ăn, điểm tham quan xung quanh; có bài Wikipedia"],
            ["Ngữ cảnh", "nguon_that, vi_tri", "Hành trình từ ảnh (1) hay tour (0); số điểm đã ghé k"]],
           [3.6, 4.4, 8.0], "22 đặc trưng của mô-đun gợi ý điểm đến tiếp theo")
    t.doan("Thiết kế này phản ánh ý tưởng ở mục 2.1: nhóm hành vi tập thể mang “kinh nghiệm của đám đông”, nhóm thích "
           "nghi phiên giúp gợi ý thay đổi theo từng lựa chọn của người dùng, còn khoảng cách chỉ là một trong nhiều tín "
           "hiệu thay vì tiêu chí duy nhất. Giá trị thiếu (ví dụ giờ của tour không có giờ thật) được để trống (NaN) để "
           "LightGBM tự học hướng rẽ phù hợp, thay vì điền một giá trị giả.")

    t.tieu_de("2.4.3. Cấu hình và quy trình huấn luyện", 3)
    t.doan("Mô hình là bộ xếp hạng của thư viện LightGBM [21] với mục tiêu lambdarank – một cài đặt của LambdaMART "
           "(mục 1.3.4). Quy trình huấn luyện gồm 7 bước (Hình 2.6), toàn bộ được ghi nhật ký (cấu hình, phiên bản thư "
           "viện, mã băm dữ liệu, thời gian chạy). Bảng 2.7 liệt kê các siêu tham số.")
    hinh(t, HINH_2, "h2_5_quy_trinh_huan_luyen_mo_dun_1.png", "Quy trình huấn luyện mô-đun gợi ý điểm đến tiếp theo")
    t.bang([["Siêu tham số", "Giá trị", "Giải thích"],
            ["num_leaves", "Dò {7, 15, 31} → chọn 7", "Số lá tối đa mỗi cây; ít lá thì cây đơn giản, giảm quá khớp"],
            ["learning_rate", "Dò {0,05; 0,1} → chọn 0,05", "Tốc độ học ν trong công thức (1.5)"],
            ["min_child_samples", "Dò {20, 50, 100} → chọn 50", "Số mẫu tối thiểu ở một lá"],
            ["n_estimators", "1.500 (tối đa)", "Số cây tối đa; số cây thực tế do dừng sớm quyết định"],
            ["subsample, colsample_bytree", "0,8; 0,8", "Mỗi cây học trên 80 % mẫu và 80 % đặc trưng – chống quá khớp"],
            ["reg_lambda", "1,0", "Điều chuẩn L2 trên giá trị lá"],
            ["Dừng sớm", "50 vòng", "Dừng khi NDCG@10 trên B không tăng sau 50 cây"],
            ["Seed", "0, 1, 2", "Huấn luyện 3 lần để đo độ dao động"]],
           [3.8, 4.4, 7.8], "Siêu tham số của mô hình LightGBM LambdaMART")
    t.doan("Lưới dò gồm 3 × 2 × 3 = 18 cấu hình, mỗi cấu hình được huấn luyện trên A và chấm NDCG@10 trên B; cấu hình tốt "
           "nhất được giữ cố định cho mọi bước sau. Tập C không được dùng ở bất kỳ bước chọn lựa nào.")

    t.tieu_de("2.4.4. Kết quả huấn luyện", 3)
    hinh(t, HINH_BC, "h1_06_luoi_sieu_tham_so.png", "Kết quả dò 18 cấu hình siêu tham số trên tập B", 14.5)
    t.doan("Kết quả dò lưới (Hình 2.7): cấu hình num_leaves = 7, learning_rate = 0,05, min_child_samples = 50 đạt "
           "NDCG@10 = 0,642 trên tập B và được chọn. Các cấu hình có nhiều lá hơn không tốt hơn, cho thấy với khoảng chín nghìn tình huống huấn luyện, cây "
           "nhỏ khái quát hóa tốt hơn cây lớn.")
    hinh(t, HINH_BC, "h1_04_duong_hoc.png", "Đường học: NDCG@10 trên tập B theo số cây, 3 seed (chấm tròn: điểm dừng sớm)",
         15)
    t.doan("Đường học (Hình 2.8) tăng nhanh trong vài trăm cây đầu rồi đi ngang; dừng sớm chọn được 507, 404 và 285 cây "
           "tương ứng với seed 0, 1, 2. Ba đường gần như trùng nhau, cho thấy kết quả ổn định theo hạt giống ngẫu nhiên.")
    hinh(t, HINH_BC, "h1_03_dac_trung.png", "Độ quan trọng của đặc trưng (tổng gain của LightGBM, trung bình 3 seed)", 15)
    t.doan("Độ quan trọng đặc trưng (Hình 2.9) xác nhận thiết kế ở mục 2.4.2: hai đặc trưng hành vi tập thể cung_chuyen (38,1 %) và "
           "chuyen (27,3 %) chiếm phần lớn quyết định; nhóm thích nghi phiên đóng góp đáng kể (da_ghe_truoc 9,5 %, "
           "cos_noi_dung và cos_max 7,3 %); khoảng cách chỉ chiếm khoảng 5 %, tức mô hình không đơn thuần chọn điểm gần "
           "nhất. Đặc trưng giờ gần như không đóng góp do phần lớn dữ liệu tour không có giờ thật (mục 2.3.2).")

    t.tieu_de("2.4.5. Lưu mô hình", 3)
    t.doan("Sau khi đánh giá, mô hình được huấn luyện lại trên A + B + C với đúng cấu hình đã chọn và số cây bằng trung "
           "vị số cây dừng sớm của 3 seed (404 cây) để dùng trong ứng dụng. Bản này không còn tập nào để đánh giá, nên mọi "
           "con số báo cáo đều là của mô hình học trên A. Mô hình được lưu dưới dạng tệp văn bản của LightGBM cùng tệp thống kê hành vi đã tính sẵn và tệp cấu hình. "
           "Ứng dụng chỉ nạp các tệp này, không cần huấn luyện lại.")

    # ================================================================ 2.5
    t.tieu_de("2.5. Xây dựng và huấn luyện mô hình so khớp câu với địa điểm", 2)
    t.tieu_de("2.5.1. Kiến trúc mô hình", 3)
    t.doan("Mô hình nền là multilingual-e5-base [53] (mục 1.4.3): khoảng 278 triệu tham số, đầu ra vectơ 768 chiều, đầu "
           "vào không cần tách từ; câu truy vấn được thêm tiền tố “query: ”, tài liệu địa điểm thêm “passage: ”. Kiến trúc "
           "bi-encoder (Hình 1.5) được giữ nguyên; đồ án tinh chỉnh tiếp trên dữ liệu du lịch toàn quốc để mô hình hiểu "
           "cách các hoạt động và mong muốn du lịch được diễn đạt. Mỗi địa điểm được biểu diễn bằng một tài liệu gồm tên, "
           "loại và tối đa 40 câu mô tả thuộc tập huấn luyện của địa điểm đó.")
    t.doan("Mô hình nền được chọn bằng thực nghiệm chứ không chọn trước. Phiên bản đầu của ứng dụng dùng "
           "vietnamese-bi-encoder của BKAI [28] (PhoBERT-base [25] đã huấn luyện cho truy hồi tiếng Việt, khoảng 135 triệu "
           "tham số, cần tách từ bằng pyvi [39]) tinh chỉnh trên dữ liệu giai đoạn đầu (Đà Nẵng – Hội An, Huế), gọi là "
           "**PhoBERT bản đầu**. Khi ứng dụng mở rộng ra toàn quốc, đồ án "
           "so sánh 15 mô hình nhúng trên cùng dữ liệu: PhoBERT bản đầu nói trên, 8 mô hình không tinh chỉnh và 6 bản "
           "tinh chỉnh theo cùng một công thức (mục 2.5.3). Bản multilingual-e5 tinh chỉnh có MRR cao nhất trên câu mô tả "
           "tour của 33 vùng (mục 4.4.2) nên được dùng trong ứng dụng; bản PhoBERT được giữ làm mốc so sánh.")
    t.doan("Quy trình huấn luyện mô-đun 2 gồm tám bước (Hình 2.10). Bước 1–2 chuẩn bị bộ ba huấn luyện (mục 2.5.2); "
           "bước 3–5 tinh chỉnh và chọn epoch (mục 2.5.3–2.5.4); bước 6 chọn trọng số kết hợp TF-IDF và bước xếp hạng lại "
           "(mục 2.5.5); bước 7–8 tạo các sản phẩm ứng dụng dùng khi chạy: vectơ địa điểm tính sẵn và mô hình chưng cất "
           "chạy trên CPU (mục 2.5.6, 2.7.2). Các bước chọn (tô cam) chỉ dùng tập phát triển.")
    hinh(t, HINH_2, "h2_10_quy_trinh_huan_luyen_mo_dun_2.png", "Quy trình huấn luyện mô-đun so khớp câu với địa điểm", 15.5)

    t.tieu_de("2.5.2. Tạo bộ ba huấn luyện và mẫu âm khó", 3)
    hinh(t, HINH_2, "h2_6_bo_ba_huan_luyen.png", "Cách tạo bộ ba huấn luyện từ câu mô tả tour", 15.5)
    t.doan("Mỗi mẫu huấn luyện là một bộ ba (Hình 2.11): câu đã che tên làm neo, một câu khác của cùng địa điểm làm mẫu "
           "dương, và một câu của địa điểm khác **cùng vùng, ưu tiên cùng loại** làm mẫu âm khó – ví dụ hai ngôi chùa "
           "cùng ở Đà Nẵng. Cách dùng mẫu âm khó kế thừa từ truy hồi dày đặc [30]; mẫu âm khó buộc mô hình học những chi tiết phân biệt thay vì chỉ phân biệt “chùa” với “bãi "
           "biển”. Mỗi lô chỉ chứa các địa điểm khác nhau, để các câu khác trong lô thật sự là mẫu âm của nhau khi tính "
           "hàm mất mát MNRL (1.14) [29].")
    t.doan("Bộ ba được tạo từ hai nguồn. Câu mô tả tour toàn quốc thuộc tập huấn luyện cho 9.926 bộ ba theo đúng cách "
           "trên. Mỗi câu tổng hợp của tập huấn luyện (171 câu, mục 2.3.3) cho thêm một bộ ba: neo là câu tổng hợp, dương "
           "là một câu tập huấn luyện của địa điểm đích, âm khó là câu của địa điểm khác cùng vùng, ưu tiên cùng loại. Vì "
           "câu tổng hợp ít hơn nhiều so với câu tour, phần này được lặp 4 lần, tổng cộng 10.610 bộ ba.")

    t.tieu_de("2.5.3. Cấu hình huấn luyện", 3)
    t.doan("Mô hình được tinh chỉnh bằng thư viện sentence-transformers [27] với các siêu tham số trong Bảng 2.8. Sáu mô "
           "hình tinh chỉnh được so sánh ở Chương 4 dùng chung đúng công thức này, chỉ khác mô hình nền.")
    t.bang([["Siêu tham số", "Giá trị", "Giải thích"],
            ["Số epoch", "Tối đa 10, dừng sớm", "Dừng khi 2 epoch liền không cải thiện tiêu chí chọn; giữ epoch tốt nhất"],
            ["Tiêu chí chọn epoch", "TB(MRR val tour, nDCG@5 dev tổng hợp)",
             "Chỉ dùng tập phát triển; nDCG@5 dev câu người dùng chỉ theo dõi"],
            ["Learning rate", "2 × 10⁻⁵", "Mức thường dùng khi tinh chỉnh mô hình BERT [5]; khởi động trong 10 % số bước của epoch đầu"],
            ["Batch size", "32", "Mỗi lô có 31 mẫu âm trong lô cho mỗi câu"],
            ["Hàm mất mát", "MNRL có bộ nhớ đệm, s = 20", "Công thức (1.14); tính gradient theo lô con 8 câu [55] để vừa "
             "GPU 4 GB mà vẫn giữ 31 mẫu âm"],
            ["Tham số được cập nhật", "86 triệu", "Đóng băng bảng vectơ từ vựng đa ngữ (192 triệu tham số)"],
            ["Độ dài tối đa", "128 token", "Đủ cho một câu mô tả hoạt động"],
            ["Seed", "0", "Cố định để tái lập"],
            ["Môi trường", "GPU NVIDIA RTX 3050 Laptop 4 GB", "Khoảng 7 phút mỗi epoch"]],
           [3.6, 4.0, 8.4], "Siêu tham số tinh chỉnh mô hình nhúng câu e5")

    t.tieu_de("2.5.4. Kết quả huấn luyện", 3)
    hinh(t, HINH_2, "h2_7_tinh_chinh_e5.png", "MRR câu tour (val) và nDCG@5 câu tổng hợp (dev) qua các epoch tinh "
         "chỉnh e5; đường chấm là epoch được chọn", 15.5)
    t.bang([["Epoch", "1", "2", "3", "4", "5", "6", "7"],
            ["MRR câu tour (val)", "0,721", "0,735", "0,739", "0,743", "0,746", "0,746", "0,749"],
            ["nDCG@5 câu tổng hợp (dev)", "0,789", "0,802", "0,825", "0,816", "**0,826**", "0,806", "0,801"],
            ["Tiêu chí chọn (trung bình)", "0,755", "0,768", "0,782", "0,780", "**0,786**", "0,776", "0,775"]],
           [4.4, 1.65, 1.65, 1.65, 1.65, 1.65, 1.65, 1.65], "Diễn biến tinh chỉnh e5 theo epoch",
           so_canh_phai=(1, 2, 3, 4, 5, 6, 7))
    t.doan("Theo Hình 2.12 và Bảng 2.9, MRR trên câu tour tăng đều qua các epoch, còn nDCG@5 trên câu tổng hợp đạt đỉnh "
           "ở epoch 3–5 rồi giảm, tức mô hình bắt đầu khớp quá mức với câu tour và kém dần với câu kiểu người dùng. Tiêu "
           "chí chọn đạt cao nhất ở epoch 5 (0,786); hai epoch sau không vượt được nên quá trình dừng sớm ở epoch 7 và "
           "giữ trọng số epoch 5. Tổng thời gian huấn luyện khoảng 51 phút.")

    t.tieu_de("2.5.5. Kết hợp với TF-IDF và chọn trọng số", 3)
    t.doan("Điểm cuối cùng của một địa điểm d với câu q được tính theo công thức (1.15). Trọng số α luôn được chọn trên "
           "dữ liệu phát triển, không dùng tập test, và được chọn riêng cho từng bối cảnh:")
    t.gach(["**Bối cảnh đánh giá mô hình** (so sánh 15 mô hình nhúng, Chương 4): α chọn riêng cho từng mô hình và từng "
            "loại câu trên tập phát triển tương ứng (val câu tour, dev câu tổng hợp, dev câu người dùng). Với e5 tinh "
            "chỉnh: α = 1,0 cho câu tour và câu tổng hợp, α = 0,7 cho câu người dùng.",
            "**Bối cảnh ứng dụng** (tài liệu địa điểm và câu được tách vế như khi chạy thật): α chọn lại trên 41 câu dev "
            "người dùng, được α = 0,7 và lưu kèm tệp vectơ địa điểm."])
    t.doan("Trong cả hai bối cảnh, thành phần ngữ nghĩa của e5 chiếm ưu thế, TF-IDF đóng vai trò bổ trợ cho tên "
           "riêng và từ khóa hiếm. Ở bản ứng dụng, khi tìm địa điểm, 15 kết quả đầu còn được xếp hạng lại bằng mô hình "
           "cross-encoder bge-reranker-v2-m3 [40] (bản gốc, không tinh chỉnh). Điểm cuối kết hợp 0,8 × z(điểm cross-encoder) "
           "với 0,2 × z(điểm trước đó), trọng số cũng chọn trên 41 câu dev. Bước này không dùng khi chỉ xếp hạng vùng, "
           "vì trang khám phá cần phản hồi nhanh.")

    t.tieu_de("2.5.6. Lưu mô hình", 3)
    t.doan("Mô hình sau tinh chỉnh được lưu kèm tệp thông tin ghi cấu hình và lịch sử huấn luyện. Vectơ 768 chiều "
           "của tài liệu mọi địa điểm được tính một lần và lưu sẵn; khi chạy, ứng dụng chỉ cần mã hóa câu của "
           "người dùng.")

    # ================================================================ 2.6
    t.tieu_de("2.6. Phương pháp tối ưu lịch trình", 2)
    t.doan("Hai mô-đun AI cho biết địa điểm nào đáng đi và hợp với người dùng; bộ lập lịch biến điểm số đó thành lịch "
           "trình nhiều ngày khả thi. Theo cơ sở lý thuyết ở mục 1.6, mỗi ngày được mô hình hóa thành một bài toán định "
           "tuyến có thu thưởng và cửa sổ thời gian, giải bằng OR-Tools [52]; lịch nhiều ngày và nhiều vùng được ghép từ "
           "các bài toán một ngày cùng các bước phân bổ lại. Lưu đồ tổng quát ở Hình 2.13.")
    hinh(t, HINH_2, "h2_8_luu_do_toi_uu_lich.png", "Lưu đồ tối ưu lịch trình nhiều ngày", 13.0)

    t.tieu_de("2.6.1. Điểm thưởng của địa điểm", 3)
    t.doan("Trước khi giải, mỗi ứng viên v trong vùng nhận một điểm thưởng wᵥ – đại lượng bộ tối ưu cố gắng thu được "
           "nhiều nhất. Điểm thưởng kết hợp điểm của mô hình gợi ý (mô-đun 1) với mức nổi tiếng, rồi nhân các hệ số "
           "thực tế và hệ số sở thích:")
    t.cong_thuc(s_("w", "v") + r("=") + tx("max") + D(r("0,05;  0,5·") + SUB(HAT(r("f")), tx("hv")) + D(r("v")) +
                                                       r("+0,5·n") + D(r("v"))) + r("·") + s_("g", "v") + r("·") +
                SUP(D(F(s_("τ", "v"), r("60"))), r("0,5")) + r("·") + s_("m", "v") + r("·") + SUB(r("h"), tx("st")) +
                D(r("v")) + r("·") + SUB(r("h"), tx("cn")) + D(r("v")))
    t.trong_do(["f̂_hv(v): điểm LightGBM của v, chuẩn hóa min–max về [0, 1] trong vùng (ngày đầu: trung bình có trọng số "
                "khi xuất phát từ 10 điểm phổ biến nhất; các ngày sau: có thêm các điểm của những ngày trước làm ngữ "
                "cảnh);",
                "n(v): mức nổi tiếng – giá trị lớn hơn giữa log số tour và log số người chụp ảnh tại v, chuẩn hóa;",
                "gᵥ: hệ số giảm cho điểm chưa từng có trong tour hoặc chưa có ai ghé (tránh xếp điểm “lấp chỗ”);",
                "τᵥ: thời gian tham quan (phút) – mũ 0,5 chọn trên tập B để một điểm lớn tốn nhiều thời gian không thua "
                "nhiều điểm nhỏ;",
                "mᵥ: hệ số mùa mưa bão hoặc dự báo mưa (điểm ngoài trời giảm, bảo tàng tăng);",
                "h_st(v): hệ số sở thích nhóm địa điểm (0,2 / 1 / 2,5 ứng với không thích / bình thường / rất thích); "
                "h_cn(v): hệ số cá nhân hóa trong phiên."])
    t.doan("Khi người dùng nhập câu mô tả, điểm khớp câu của mô-đun 2 (chuẩn hóa) được trộn đều với điểm trên: "
           "w′ᵥ = 0,5 · cos(v) + 0,5 · wᵥ.")

    t.tieu_de("2.6.2. Mô hình hóa bài toán lập lịch một ngày", 3)
    t.doan("Mỗi ngày là một bài toán định tuyến một xe: xe xuất phát từ khách sạn (hoặc sân bay, ga ngày đến), đi qua một "
           "tập con ứng viên và kết thúc ở khách sạn (hoặc điểm về ngày cuối). Theo dạng có thu thưởng ở mục 1.6.2, phạt "
           "bỏ điểm v là πᵥ = 10⁶ · wᵥ / w_max (điểm bắt buộc: 10⁹), và hàm mục tiêu cần cực tiểu là:")
    t.cong_thuc(tx("min ") + SUM(r("v bị bỏ"), None, s_("π", "v")) + r("+") +
                SUM(r("(i,j)"), None, D(s_("c", "ij") + r("+") + SUP(r("10"), r("6")) +
                                        D(SUB(r("λ"), tx("km")) + r("·") + s_("d", "ij") + r("+") + SUB(r("λ"), tx("cn")) +
                                          r("·") + D(r("1−") + s_("P", "ij")))) + s_("x", "ij")) + r("+") +
                SUB(tx("Phạt"), tx("mềm")))
    t.trong_do(["cᵢⱼ: chi phí thật của chặng, nghìn đồng (taxi hoặc tàu ra đảo cộng vé tại điểm j);",
                "dᵢⱼ: km đường bộ (ma trận OSRM); λ_km = 0,003 – phạt nhỏ, chủ yếu để sắp thứ tự tránh đi zic-zắc;",
                "Pᵢⱼ ∈ [0, 1]: tần suất hai điểm i, j được đi cùng ngày trong tour thật và ảnh YFCC; λ_cn = 0,3 – phạt "
                "ghép hai điểm hiếm khi đi chung một ngày;",
                "Phạt mềm: vượt số điểm mong muốn (mỗi điểm thêm 0,5 · 10⁶, tối đa 2 điểm) và vượt trần km/ngày học "
                "từ tour thật (P90 của ngày tour cùng vùng; mỗi km vượt 0,01 · 10⁶)."])
    t.doan("Thang 10⁶ đưa các thành phần về cùng đơn vị số nguyên mà OR-Tools yêu cầu: điểm tốt nhất trong ngày đáng "
           "10⁶, trong khi tiền đi lại chỉ vài trăm đơn vị nghìn đồng, nên tiền chủ yếu đóng vai trò ràng buộc (ngân sách) "
           "và tiêu chí phụ. Các ràng buộc được cài đặt bằng đại lượng tích lũy và các công cụ của OR-Tools (Bảng 2.10).")
    t.bang([["Ràng buộc", "Loại", "Cách cài đặt trong OR-Tools"],
            ["Giờ mở – đóng cửa theo đúng thứ trong tuần; khung giờ ngày (giờ bắt đầu – kết thúc)", "Cứng",
             "Đại lượng “thời gian”: miền giờ đến của mỗi điểm [mở; đóng − thời gian tham quan]"],
            ["Bữa trưa 60 phút trong 11:00–14:00, bữa tối 75 phút trong 18:00–20:30", "Cứng",
             "Khoảng nghỉ (break interval) trên đại lượng thời gian"],
            ["Tránh nắng trưa 11:00–14:00 ở điểm ngoài trời vào tháng nóng; tắm biển ngoài 10:00–15:00; tránh giờ dự báo "
             "mưa; giờ nghỉ trưa của điểm", "Cứng", "Loại khoảng giờ khỏi miền giờ đến (RemoveInterval); che kín cả "
             "khung giờ thì bỏ điểm trong ngày"],
            ["Tiền vé + đi lại trong ngày ≤ trần ngân sách ngày", "Cứng", "Đại lượng “tiền” có sức chứa bằng trần ngày"],
            ["Mỗi ngày tối đa 1 chợ đêm, 1 chợ, 1 bãi biển (2 nếu thích biển)", "Cứng",
             "Tổng biến “điểm được chọn” của nhóm ≤ giới hạn"],
            ["Số điểm mỗi ngày theo nhịp đi", "Mềm", "Đại lượng “số điểm”: cận trên mềm, được vượt tối đa 2 điểm có phạt"],
            ["Tổng km giữa các điểm trong ngày", "Mềm / cứng", "Cận mềm bằng P90 km của ngày tour thật; cận cứng gấp đôi"],
            ["Điểm người dùng bắt buộc đi", "Gần như cứng", "Phạt bỏ 10⁹ (luôn được xếp nếu khả thi)"]],
           [6.6, 1.9, 7.5], "Các ràng buộc của bài toán lập lịch một ngày")

    t.tieu_de("2.6.3. Thuật toán giải", 3)
    t.doan("Lời giải ban đầu được tạo bằng chèn rẻ nhất song song (PARALLEL_CHEAPEST_INSERTION) và cải thiện bằng tìm "
           "kiếm cục bộ có hướng dẫn (GUIDED_LOCAL_SEARCH) – hai phương pháp ở mục 1.6.3 và 1.6.4. Bộ giải dừng sau 500 ms "
           "mỗi ngày. Cả ba lựa chọn (chiến lược ban đầu, metaheuristic, giới hạn thời gian) được chọn trên tập phát triển "
           "B bằng so sánh ghép cặp với các phương án path cheapest arc, savings, mô phỏng luyện kim, tìm kiếm tabu và "
           "các mức 150–3.000 ms (`results/toi_uu_bo_giai.md`, `results/chon_solver_ms.md`). Khi đánh giá, bộ giải dừng theo số lời giải (150) thay vì thời gian "
           "để kết quả tái lập được trên mọi máy.")
    t.doan("Hai trường hợp đặc biệt được giải thêm phương án phụ rồi giữ phương án có tổng thưởng cao hơn: (1) điểm “trọn "
           "ngày” (từ 300 phút, như khu du lịch trên núi hoặc đảo) che kín khung ăn trưa, nên giải thêm phương án ăn trưa "
           "trong khu; (2) ngày không xếp được điểm nào vì các điểm còn lại bị lọc giá trị thấp, nên giải lại không lọc.")

    t.tieu_de("2.6.4. Lập lịch nhiều ngày", 3)
    t.doan("Ngân sách tham quan bằng ngân sách trừ chi phí cố định (lưu trú, ăn uống) và 5 % dự phòng. Các ngày được lập "
           "**tuần tự**: ngày d được chi tối đa 2 lần mức trung bình còn lại, các điểm đã đi bị loại khỏi ngày sau, tiền "
           "chưa dùng chuyển sang ngày sau, và các điểm của những ngày trước được đưa vào mô hình gợi ý làm ngữ cảnh. Vì "
           "cách tham lam này có thể làm ngày sau thiếu tiền hoặc trống, và chưa tối ưu quãng đường trên cả chuyến, bộ "
           "lập lịch thêm ba bước:")
    t.gach(["**Phương án ngân sách:** nếu có ngày thiếu tiền hoặc không có điểm, lập thêm phương án chia đều ngân sách "
            "(trần = mức trung bình) và phương án ở một khu (vùng có nhiều khu lưu trú); chọn phương án có ít ngày trống "
            "nhất, sau đó đến tổng thưởng cao nhất.",
            "**Chọn rồi chia lại – VRP nhiều xe (mặc định):** giữ tập điểm mà cách tuần tự đã chọn, giải một bài toán "
            "nhiều xe (mỗi ngày một xe xuất phát và về khách sạn) với chi phí là km đường bộ, ràng buộc số điểm mỗi ngày "
            "không quá ngày nhiều nhất của lịch gốc, thời gian tham quan cộng di chuyển (25 km/h) không quá khung ngày trừ "
            "2,5 giờ ăn uống, và điểm chỉ được giao cho ngày nó mở cửa. Nếu tổng km ước tính giảm ít nhất 3 %, mỗi ngày "
            "được lập lại bằng bài toán một ngày trên tập điểm đã giao; lịch mới chỉ được nhận khi không mất điểm, không "
            "thêm ngày trống và tổng km giảm.",
            "**Gom cụm theo ngày – k-means có giới hạn kích thước** (tùy chọn “đi thong thả, ít di chuyển”): lấy "
            "M = D · (N + 2) ứng viên thưởng cao nhất (D ngày, N điểm/ngày), khởi tạo tâm bằng điểm thưởng cao nhất rồi "
            "các điểm xa nhất, gán tham lam theo khoảng cách tăng dần với sức chứa ⌈M / D⌉ + 1 mỗi cụm, cập nhật tâm có "
            "trọng số theo điểm thưởng (tối đa 30 vòng); cụm giàu thưởng nhất là ngày 1. Tùy chọn này so sánh hai phương án "
            "– phạt km mạnh (λ_km = 0,01) kèm chia lại, và gom cụm – rồi nhận phương án ít km nhất nếu ít km hơn lịch "
            "thường, không thêm ngày trống và giữ ít nhất 75 % số điểm."])

    t.tieu_de("2.6.5. Chuyến nhiều vùng", 3)
    t.doan("Với chuyến qua nhiều vùng, số ngày của vùng r được chia tỉ lệ với max(4, nᵣ), trong đó nᵣ là số địa điểm của "
           "vùng; mỗi vùng nhận ít nhất 1 ngày và không quá ⌈nᵣ / 3⌉ ngày (vùng nhỏ không bị dồn ngày trống); vùng phải đi "
           "chặng từ 5 giờ trở lên được ít nhất 2 ngày nếu tổng số ngày đủ. Chặng nối hai vùng dùng chuyến có nguồn do "
           "quản trị viên nhập (giá, thời gian, giờ khởi hành) hoặc ước lượng theo quãng đường; ngày chuyển vùng bắt đầu "
           "theo giờ đến. Mỗi vùng sau đó được lập như mục 2.6.2–2.6.4 với phần ngân sách còn lại của cả chuyến, nên tổng "
           "chi phí không vượt ngân sách. Bảng 2.11 tổng hợp các tham số của bộ lập lịch.")
    t.bang([["Tham số", "Giá trị", "Cách chọn"],
            ["Giới hạn thời gian bộ giải / ngày", "500 ms", "Tập B (150–3.000 ms)"],
            ["Chiến lược ban đầu / metaheuristic", "Chèn rẻ nhất song song / GLS", "Tập B"],
            ["Trọng số mô hình gợi ý trong điểm thưởng", "0,5", "Tập B"],
            ["Mũ thời lượng tham quan", "0,5", "Tập B (lưới 3 × 3)"],
            ["Phạt mỗi điểm vượt số điểm mong muốn", "0,5 (tối đa +2 điểm)", "Tập B (lưới 3 × 3)"],
            ["Phạt km λ_km (mặc định / “ít di chuyển”)", "0,003 / 0,01", "Tập B"],
            ["Phạt ghép điểm ít đi cùng ngày λ_cn", "0,3", "Tập B"],
            ["Phạt mỗi km vượt trần km/ngày", "0,01", "Tập B"],
            ["Ngưỡng nhận chia lại (km mới / km cũ)", "≤ 0,97", "Tăng tốc; kiểm trên B: kết quả không đổi"],
            ["Trần chi tiêu một ngày", "2 × mức trung bình còn lại", "Quy ước"],
            ["Dự phòng ngân sách", "5 %", "Quy ước"]],
           [7.0, 4.4, 4.6], "Tham số của bộ lập lịch")

    # ================================================================ 2.7
    t.tieu_de("2.7. Triển khai trong ứng dụng", 2)
    t.tieu_de("2.7.1. Yêu cầu hệ thống", 3)
    t.gach(["**Ngôn ngữ và thư viện:** Python; LightGBM, scikit-learn, NumPy, pandas cho mô-đun 1; PyTorch, "
            "sentence-transformers cho mô-đun 2 (pyvi chỉ còn dùng khi chạy lại bản PhoBERT làm mốc so sánh, vì e5 không "
            "cần tách từ); FastAPI cho máy chủ ứng dụng và React cho giao diện web.",
            "**Hai môi trường chạy:** môi trường CPU cho giao diện và mô-đun 1; môi trường có GPU (không bắt buộc) cho "
            "máy chủ nhúng câu của mô-đun 2.",
            "**Dữ liệu chạy:** danh mục địa điểm, ma trận khoảng cách OSRM, thống kê hành vi và vectơ địa điểm tính sẵn."])

    t.tieu_de("2.7.2. Luồng xử lý khi chạy", 3)
    t.gach(["**Mô-đun 1** chạy trực tiếp trong tiến trình máy chủ ứng dụng: khi người dùng chọn một điểm, ứng dụng tính đặc trưng "
            "cho các ứng viên, gọi mô hình LightGBM và cập nhật danh sách gợi ý ngay.",
            "**Mô-đun 2** chạy trong một máy chủ nhúng câu riêng để mô hình e5 chỉ nạp một lần. Máy chủ ứng dụng "
            "gửi câu của người dùng qua HTTP, nhận vectơ, rồi tính cosine với vectơ địa "
            "điểm và kết hợp TF-IDF. Khi máy chủ nhúng câu chưa chạy (khoảng 30 giây đầu khi khởi động) hoặc câu gõ "
            "không dấu, ứng dụng dùng một mô hình chưng cất nhỏ chạy trên CPU (học lại không gian vectơ của e5) "
            "kết hợp TF-IDF; khi cả hai đều không có thì chỉ dùng TF-IDF và báo cho người dùng.",
            "**Địa điểm mới do quản trị viên thêm** được mã hóa bằng chính máy chủ nhúng câu (chế độ tài liệu, cùng "
            "mô hình với vectơ có sẵn) rồi nối vào cuối danh mục, nên tìm theo câu và cá nhân hóa dùng được ngay; mô-đun 1 "
            "chưa có dữ liệu hành trình cho điểm này nên dùng mức trung tính tới lần huấn luyện lại.",
            "**Trợ lý AI** (mục 3.3.10) không phải một mô-đun được huấn luyện trong đồ án: mô hình ngôn ngữ lớn bên ngoài "
            "chỉ chọn và gọi lại mô-đun 2 (tìm nơi đi theo câu), bộ hiểu câu và bộ lập lịch như các công cụ, nên kết quả "
            "trùng với khi người dùng thao tác trực tiếp trên giao diện."])

    t.tieu_de("2.7.3. Tốc độ xử lý", 3)
    t.doan("Thời gian suy luận của hai mô hình được đo trực tiếp trên máy thực nghiệm (trung bình nhiều lần chạy, đã bỏ lần "
           "chạy đầu tiên; Bảng 2.12):")
    t.bang([["Thao tác", "Thời gian"],
            ["LightGBM chấm điểm 69 ứng viên × 22 đặc trưng (chỉ phần mô hình)", "≈ 0,26 ms"],
            ["e5 mã hóa một câu – GPU", "≈ 22 ms"],
            ["e5 mã hóa một câu – CPU", "≈ 54 ms"]],
           [11.0, 5.0], "Thời gian suy luận đo được", so_canh_phai=(1,))
    t.doan("Cả hai mô-đun đều phản hồi trong thời gian rất ngắn so với ngưỡng người dùng cảm nhận được độ trễ, kể cả khi "
           "chạy hoàn toàn trên CPU. Điều này có được nhờ hai quyết định thiết kế: mô-đun 1 dùng mô hình cây trên đặc "
           "trưng dạng bảng với thống kê tính sẵn, và mô-đun 2 dùng kiến trúc bi-encoder với vectơ địa điểm tính sẵn. "
           "Phần tốn thời gian nhất là bộ tối ưu lịch trình: chạy riêng, mỗi lịch của tập B (cấu hình mặc định) mất "
           "trung bình khoảng 2,7 giây (`chon_solver_ms.md`).")

    # ================================================================ 2.8
    t.tieu_de("2.8. Kết luận chương 2", 2)
    t.doan("Chương 2 đã trình bày phương pháp đề xuất và toàn bộ quy trình xây dựng hai mô-đun AI của hệ thống. Xuất phát "
           "từ hạn chế của các cách gợi ý theo khoảng cách, độ phổ biến, luật viết tay và từ khóa, đồ án đề xuất để mô hình "
           "học từ hành vi thật của du khách và hiểu nghĩa câu mô tả tiếng Việt.")
    t.doan("Về dữ liệu, chương đã mô tả quy trình bốn giai đoạn để xây dựng 13.122 hành trình thật từ lịch trình tour và "
           "ảnh có định vị, bộ câu mô tả đã che tên địa điểm, bộ câu người dùng có gán nhãn và bộ câu tổng hợp toàn quốc, cùng cách chia tập theo "
           "nhóm và thống kê out-of-fold để tránh rò rỉ dữ liệu. Về mô hình, mô-đun 1 dùng LightGBM LambdaMART trên 22 "
           "đặc trưng với siêu tham số chọn trên tập B; mô-đun 2 tinh chỉnh bi-encoder multilingual-e5 trên câu tour "
           "toàn quốc và câu tổng hợp bằng hàm mất mát MNRL với mẫu âm khó, chọn sau khi so sánh 15 mô hình nhúng, và "
           "kết hợp TF-IDF. Kết quả huấn luyện cho thấy cả hai mô hình hội tụ ổn định, và thời gian "
           "suy luận đủ nhanh để dùng trực tiếp trong ứng dụng.")
    t.doan("Về lập lịch, điểm của hai mô-đun được đưa vào điểm thưởng của một bài toán định tuyến có thu thưởng và cửa sổ "
           "thời gian cho từng ngày, với ràng buộc ngân sách, giờ ăn, thời tiết và số điểm, giải bằng OR-Tools (chèn rẻ "
           "nhất song song + tìm kiếm cục bộ có hướng dẫn). Lịch nhiều ngày được lập tuần tự rồi chia lại bằng bài toán "
           "nhiều xe để giảm quãng đường; tùy chọn “ít di chuyển” dùng thêm k-means có giới hạn kích thước.")
    t.doan("Chương 3 sẽ trình bày phân tích và thiết kế hệ thống ứng dụng; kết quả đánh giá trên tập kiểm tra và so sánh "
           "với các phương pháp cơ sở được trình bày ở Chương 4.")


if __name__ == "__main__":
    t = Chuong(2)
    noi_dung(t)
    t.luu(RA)
    print("ghi", RA, "-", t.so_hinh, "hinh,", t.so_bang, "bang,", t.so_ct, "cong thuc")
