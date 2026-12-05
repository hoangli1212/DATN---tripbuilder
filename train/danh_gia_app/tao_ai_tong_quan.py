# -*- coding: utf-8 -*-
"""
TONG QUAN CAC THANH PHAN AI cho trang "AI hoat dong the nao" cua giao dien web (/api/ai_tong_quan): moi the = bai toan,
cach lam, ket qua tren TAP KIEM TRA so voi moc don gian, han che, tep nguon. So lieu CHEP tu results/ (ghi ten tep), deu la
ket qua bao cao MOT LAN tren tap kiem tra rieng. Chay lai khi cap nhat ket qua.
Ra: models/ai_tong_quan.json
CHAY (tu thu muc tripbuilder):  python train/danh_gia_app/tao_ai_tong_quan.py
"""
import json
import os

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def kq(ten, gia_tri, ai=False):
    return dict(ten=ten, gia_tri=gia_tri, ai=ai)


THE = [
    dict(ma="so_thich", ten="Hiểu sở thích trong câu", bieu_tuong="💬",
         bai_toan="Từ câu người dùng gõ, nhận ra họ thích / không thích những nhóm trải nghiệm nào.",
         cach="Kết hợp theo loại câu: câu mô tả chuyến đi giữ kết quả mô hình học máy (gán nhãn chuỗi + phân loại) và thêm nhóm "
              "chắc chắn từ từ khóa miền du lịch; câu hỏi tự do dùng từ khóa + chặn câu hỏi thủ tục. Mỗi nhóm có độ tin cậy "
              "và bằng chứng.",
         chi_so="Tỉ lệ câu hiểu đúng hoàn toàn phần sở thích – 120 câu người dùng độc lập, gán nhãn trước, báo cáo một lần",
         ket_qua=[kq("Hiểu sở thích v2", 0.667, True), kq("Bộ hiểu câu cũ", 0.500)],
         phu=["Ở câu có nói sở thích: 94,9 % so với 38,5 %", "Câu mô tả chuyến đi (30 câu): 76,7 % so với 63,3 %"],
         han_che="Câu hỏi thủ tục vẫn bị đoán ra sở thích ở ~47 % trường hợp; một người gán nhãn.",
         nguon="results/so_thich_v2.md"),
    dict(ma="diem_tiep", ten="Gợi ý điểm đến tiếp theo (nút “Đổi”)", bieu_tuong="🧭",
         bai_toan="Biết những điểm đã đi, xếp hạng mọi điểm cùng vùng chưa đi; đáp án = điểm được ghé tiếp theo thật.",
         cach="LightGBM LambdaMART trên 22 đặc trưng hành vi tập thể + thích nghi phiên + nội dung, cộng 3 đặc trưng từ "
              "SASRec (Transformer trên chuỗi điểm đã đi).",
         chi_so="NDCG@10 trên 2.994 lần dự đoán của tập C (nhóm tour / người chụp ảnh chưa gặp khi học)",
         ket_qua=[kq("LightGBM + SASRec (app)", 0.657, True), kq("LightGBM", 0.651, True), kq("Markov", 0.582),
                  kq("SASRec riêng", 0.579, True), kq("Độ phổ biến", 0.442), kq("Gần nhất", 0.279)],
         phu=["Mô hình lai hơn LightGBM +0,010 [+0,005; +0,015] (có ý nghĩa)", "Hơn Markov ở 26/32 vùng",
              "Bản LightGBM trong bộ lập lịch và “Đi tiếp đâu?” (01/12/2026) học thêm ảnh Commons 2004–2014, ưu tiên du "
              "khách tự túc: nhóm tự túc 0,458 so với 0,442 (+0,016 [+0,004; +0,027], có ý nghĩa), đổi lại nhóm tour "
              "−0,007 (results/thu_tu_tuc_kiem_lai.md)"],
         han_che="77 % dữ liệu là lịch trình tour (công ty chọn); với ảnh Commons (61 mẫu) không hơn cách chọn điểm gần nhất.",
         nguon="results/so_sanh_tuan_tu.md, results/hanh_vi_toan_quoc.md"),
    dict(ma="tim_cau", ten="Tìm địa điểm theo câu mô tả", bieu_tuong="🔎",
         bai_toan="Từ câu như “muốn ngắm hoàng hôn trên biển”, tìm địa điểm phù hợp nghĩa.",
         cach="multilingual-e5 tinh chỉnh toàn quốc (bi-encoder) + TF-IDF; mô hình chưng cất chạy CPU cho câu không dấu / khi không có máy chủ.",
         chi_so="nDCG@5 trên 80 câu người dùng test",
         ket_qua=[kq("e5 + TF-IDF", 0.734, True), kq("Chưng cất + TF-IDF", 0.684, True), kq("Chỉ TF-IDF", 0.623)],
         phu=["Câu gõ không dấu: 0,660 (chưng cất) so với 0,251 (TF-IDF)"],
         han_che="80 câu, 3 vùng, do tác giả viết – khoảng tin cậy rộng. Đo lại sau khi đổi sang e5 (17/11/2026) trên tập test "
                 "đã dùng trước đó → chưa đo sạch; bản PhoBERT 3 vùng cũ đạt 0,790 trên tập này.",
         nguon="results/chung_cat_nguoi_dung.md"),
    dict(ma="tim_vung", ten="Tìm điểm đến theo câu (trang Khám phá)", bieu_tuong="🗺️",
         bai_toan="Từ câu như “tôi muốn khám phá ẩm thực và văn hóa di tích”, xếp 32 vùng; hiện 6 thẻ.",
         cach="Điểm khớp từng địa điểm (e5 + TF-IDF, như thẻ trên) → điểm vùng = trung bình 3 địa điểm khớp nhất; "
              "có tháng đi thì vùng mùa mưa bão miền Trung xếp sau (vẫn hiện riêng kèm cảnh báo).",
         chi_so="MRR trên 362 câu mô tả tour ngắn (5–8 từ) tập test, đáp án = vùng của địa điểm câu nói tới",
         ket_qua=[kq("e5 + TF-IDF (app)", 0.452, True), kq("Chỉ TF-IDF", 0.418), kq("Chỉ e5", 0.418, True),
                  kq("Chỉ độ phổ biến vùng", 0.214), kq("Ngẫu nhiên", 0.121)],
         phu=["Hit@6 (vùng đúng nằm trong 6 thẻ): 0,669", "Đo lại với e5 ngày 17/11/2026 (bản PhoBERT cũ: MRR 0,429, Hit@6 0,635)"],
         han_che="Câu đánh giá là câu tour do công ty viết, không phải câu người dùng gõ; vùng có vài đình / văn miếu khớp "
                 "chữ có thể vượt vùng di sản lớn. Đang thu nhãn câu người dùng thật (results/nhan_cau_nguoi_dung.md) để "
                 "chọn lại theo quy tắc đặt trước.",
         nguon="results/tim_vung.md"),
    dict(ma="vung", ten="Gợi ý nơi nên đi theo tháng", bieu_tuong="🗓️",
         bai_toan="Xếp 33 vùng theo tháng đi, kiểu chuyến đi, nơi đã xem.",
         cach="LightGBM LambdaMART học từ 7.256 lần chọn vùng thật (TripAdvisor + ảnh du khách) + khí hậu.",
         chi_so="NDCG@10 trên 1.532 lần chọn vùng thật (tập C)",
         ket_qua=[kq("LightGBM", 0.495, True), kq("Markov vùng trước", 0.432), kq("Phổ biến", 0.373)],
         phu=["Đặc trưng khí hậu chỉ đóng góp 0,003"],
         han_che="Lựa chọn vùng chủ yếu theo độ nổi tiếng; thời tiết tháng ít ảnh hưởng.",
         nguon="results/goi_y_vung.md"),
    dict(ma="cold_start", ten="Độ đáng đi của điểm chưa có tour", bieu_tuong="🆕",
         bai_toan="Với vùng chưa có dữ liệu tour, ước lượng điểm nào đáng đi chỉ từ dữ liệu mở.",
         cach="Mô hình học trên 19.482 ứng viên Overture + Wikidata (liên kết wiki, bài Wikipedia, mật độ dịch vụ quanh "
              "điểm…), đánh giá bằng cách che hẳn từng vùng khi học.",
         chi_so="NDCG@10 trên 16 vùng TEST bị che hoàn toàn",
         ket_qua=[kq("Mô hình cold-start", 0.494, True), kq("Tổng tín hiệu đơn giản", 0.428), kq("Số liên kết Wikidata", 0.408),
                  kq("Trung bình theo loại", 0.115)],
         phu=["AUC 0,775", "Thêm 89 điểm hiển thị + 906 điểm ẩn cho app"],
         han_che="Độ phủ nguồn mở 61 % điểm có tour; vùng thưa nhất vẫn ít điểm (Lý Sơn 3).",
         nguon="results/cold_start.md"),
    dict(ma="lap_lich", ten="Lập lịch (tối ưu ràng buộc + học máy)", bieu_tuong="📅",
         bai_toan="Chọn và xếp điểm từng ngày: không vượt ngân sách, đúng giờ mở cửa, quãng đường hợp lý, an toàn.",
         cach="OR-Tools (orienteering có cửa sổ thời gian) với điểm thưởng từ mô hình hành vi + ma trận cùng ngày + độ nổi "
              "tiếng + luật thực tế.",
         chi_so="Lịch 1 ngày: độ giống ngày đi thật (Jaccard) trên 820 ngày tập C",
         ket_qua=[kq("Điểm thưởng LightGBM", 0.326, True), kq("Điểm thưởng Markov", 0.289), kq("Điểm thưởng độ phổ biến", 0.256)],
         phu=["Lịch 1 ngày: điểm thưởng học máy giống ngày đi thật hơn Markov và độ phổ biến",
              "Lịch nhiều ngày: mô hình “điểm ghé ngay sau” không giúp; mô hình “bao gồm” (học điểm có trong ngày tour) "
              "giống tour +0,033*, phủ điểm phải đi +0,043* so với chỉ độ nổi tiếng + luật, km ngang (tập C) – app dùng "
              "cho lịch từ 2 ngày"],
         han_che="Lịch “bao gồm” ít điểm hơn (−0,34 điểm/ngày); “giống tour” chưa phải “tốt cho người dùng” – cần thử "
                 "nghiệm so sánh mù với người dùng thật.",
         nguon="results/lap_lich_tuan_tu.md, results/bao_gom.md"),
]

# CHUC NANG DUNG LUAT (KHONG phai hoc may) - ghi ro de khong nham la "AI": quy tac viet tay, minh bach, kiem thu bang tay
LUAT = [
    dict(ten="Chỉnh lịch bằng câu", mo_ta="Tách vế, nhận động từ (bỏ / thêm / đổi / giữ), khớp tên điểm bỏ dấu, nhóm điểm "
         "theo từ khóa; người dùng xem “App hiểu là…” trước khi áp dụng.", nguon="web/backend/sua_bang_cau.py"),
    dict(ten="Tự kiểm tra dữ liệu (quản trị)", mo_ta="Tên giống khách sạn / căn hộ / cửa hàng, tọa độ xa vùng, điểm trùng, "
         "thời lượng > giờ mở cửa → hàng chờ duyệt.", nguon="web/backend/kiem_du_lieu.py"),
    dict(ten="Nhắc dự báo thời tiết đổi", mo_ta="So dự báo lúc lập lịch với dự báo mới (WeatherAPI.com) cho ngày trong 3 ngày "
         "tới; mưa to / biển động / nắng nóng → nhắc lập lại.", nguon="web/backend/dich_vu.py (kiem_du_bao)"),
    dict(ten="Xếp sau vùng mưa bão theo tháng", mo_ta="Khí hậu nhiều năm (ERA5); chỉ đẩy xuống mưa bão miền Trung tháng 9–12 "
         "(chọn theo số đo NDCG, results/xep_tang_khi_hau.md).", nguon="web/backend/dich_vu.py (tang_thang)"),
    dict(ten="Chi phí, giá vé theo ngày, chuyến liên vùng", mo_ta="Bảng giá có nguồn do quản trị nhập; thiếu nguồn thì ước "
         "lượng theo quãng đường và ghi rõ “ước lượng”.", nguon="ung_dung/lap_lich_vn.py"),
]

if __name__ == "__main__":
    f = os.path.join(GOC, "models", "ai_tong_quan.json")
    json.dump(dict(the=THE, luat=LUAT, ghi_chu="Mọi số liệu là kết quả báo cáo MỘT LẦN trên tập kiểm tra riêng (tham số chọn trên tập "
                                    "phát triển). Thử nghiệm người dùng (so sánh mù) cập nhật trực tiếp từ dữ liệu app."),
              open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("ghi", f, len(THE), "the")
