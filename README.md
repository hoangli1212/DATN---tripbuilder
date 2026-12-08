# Hệ thống AI gợi ý và lập lịch trình du lịch Việt Nam

Chạy mọi lệnh từ thư mục `tripbuilder` (trừ khi ghi khác). **Cài đặt nhanh: chạy `cai_dat.bat`, rồi `chay_ung_dung.bat`**
(mở http://localhost:8000). Môi trường Python riêng của dự án (Python 3.12, không còn phụ thuộc thư mục `massive_steps`):
- `.venv` – `requirements.txt` (chạy app, CPU: FastAPI, scikit-learn, LightGBM, OR-Tools…); thêm `requirements-train.txt`
  để huấn luyện / đánh giá / vẽ hình (XGBoost, CatBoost, pyarrow, matplotlib).
- `.venv_gpu` (không bắt buộc) – `requirements-gpu.txt` (PyTorch CUDA 12.4, sentence-transformers, pyvi): máy chủ hiểu nghĩa
  câu e5 + reranker và train hướng 2. Backend tự tìm theo thứ tự `NHUNG_PYTHON` → `.venv_gpu` → môi trường cũ
  `..\massive_steps\external\venv_sthgcn`; không có thì dùng mô hình chưng cất chạy CPU.
- Các lệnh bên dưới viết `python` = `.venv\Scripts\python.exe`. Môi trường cũ `..\massive_steps\.venv` vẫn chạy được
  (các tệp .bat tự dùng nếu chưa có `.venv`).

## Cấu trúc thư mục (theo chức năng)

| Thư mục | Chức năng |
|---|---|
| `ung_dung/` | **Ứng dụng** – chỉ những gì app cần để chạy |
| | `app_vn.py`: app chính (Streamlit) · `kham_pha.py`: trang Khám phá (gợi ý theo tháng, theo sở thích, tìm theo câu, “người đến đây cũng đi”) |
| | `lap_lich_vn.py`: bộ lập lịch · `hieu_cau_ml.py`, `hieu_cau.py`, `doc_cau_them.py`: hiểu câu · `ca_nhan_hoa.py`: hồ sơ cá nhân |
| | `ghi_hanh_vi.py`: ghi thao tác (khi người dùng đồng ý) · `thoi_tiet.py`, `am_lich.py`, `xuat_lich.py` |
| | `nhung_cau_server.py`: máy chủ nhúng câu e5 (cổng 8765) · `demo_cosine.py`: demo hướng 2 |
| | `kiem_thu_hoi_quy.py`: 15 phép thử hồi quy · `kiem_tra_lich.py`: kiểm tra lịch (ngân sách, giờ, an toàn) |
| | `sasrec_numpy.py`: suy luận SASRec bằng NumPy cho mô hình lai của nút “Đổi” (`models/sasrec_app.npz`, `models/lgbm_hanh_vi_toan_quoc_lai_app.txt`) |
| | dữ liệu app: `*.csv`, `*.npz`, `mo_hinh_hieu_cau.joblib`, `du_lieu_app/` (nhật ký hành vi, bộ nhớ đệm thời tiết) |
| `train/` | **Mọi script train và đánh giá mô hình** |
| | `huong1_hanh_vi/`: hướng 1 – gợi ý theo hành vi (LightGBM): `train_hanh_vi_toan_quoc.py` (điểm tiếp theo), `train_goi_y_vung.py` (vùng theo tháng), `danh_gia_lien_quan.py` (“người đến đây cũng đi”), `train_phan_hoi_app.py` + `tao_du_lieu_tu_app.py` (học từ người dùng app), `mo_phong_ban_thuc.py` + `chon_tron_pho_bien.py` (thí nghiệm bán thực), `thu_noi_dung_phobert.py` / `thu_gio_tour.py` (thử nội dung PhoBERT, tọa độ lệch vùng, sửa giờ tour – không cải thiện, giữ bản cũ), `sasrec_diem_tiep.py` (SASRec / GRU4Rec, chạy bằng `venv_sthgcn`; `--app`: bản cho ứng dụng) + `so_sanh_tuan_tu.py` (so với LightGBM, mô hình lai; `--app`) |
| | `huong2_cosine/`: hướng 2 – so khớp câu (chạy bằng `venv_sthgcn`): `vong3_tong_hop.py` (tinh chỉnh toàn quốc + câu tổng hợp, so sánh 15 mô hình → mô hình e5 app dùng), `chon_cau_hinh_e5_app.py`, `train_ba_vung.py`, `train_toan_quoc.py` (PhoBERT, các vòng trước), `tao_vector_ung_dung.py`, `danh_gia_tim_vung.py` (tìm điểm đến theo câu), `chung_cat_tim_kiem.py` (chưng cất e5 thành mô hình chạy CPU, dùng khi không có máy chủ và cho câu không dấu) + `danh_gia_chung_cat_nguoi_dung.py` (kiểm chứng trên câu người dùng) |
| | `danh_gia_app/`: đánh giá cả app (`danh_gia_toan_quoc_app.py` – có cấu hình `dong` cho lập lịch tuần tự, `bao_cao_lap_lich_tuan_tu.py`, `danh_gia_thuc_te.py`, `mo_phong_ca_nhan_hoa.py`, `toi_uu_hieu_cau.py`, `phan_tich_so_sanh.py` – phân tích thử nghiệm so sánh mù với người dùng, …) |
| | `colab/`: script + notebook train trên Google Colab (mô hình đã train nằm ở `models/`) |
| `thu_thap/` | **Thu thập dữ liệu**: tour 11 công ty, OSM, OSRM, Wikidata / Wikipedia / Wikivoyage, Commons (gồm ảnh Wikidata P18 cho thẻ địa điểm – `anh_wikidata_p18.py`), YFCC, khí hậu Open-Meteo |
| `xu_ly/` | **Tiền xử lý và tạo dữ liệu**: tour → chuỗi địa điểm, bộ toàn quốc, rà soát địa điểm, `tao_dia_diem_toan_quoc_app.py` (dữ liệu địa điểm của app) |
| `thu_vien/` | Thư viện lõi dùng chung (chỉ để import) |
| `bao_cao/` | Bản báo cáo cuối cùng (`BAOCAO_TruongPhiHoang_v3.docx`, `.pdf`) và video giới thiệu `video/Gioi_thieu_DiDauDay_v6.mp4` (4:56, kèm phụ đề `.srt`) |
| `deploy/` | Chạy app công khai qua Cloudflare Tunnel: `cloudflare/chay_cong_khai.bat` (Docker, CSDL riêng); `docker/` đóng gói image |
| `du_lieu_train/` | **Dữ liệu dùng để train và đánh giá mô hình** |
| | `toan_quoc/`: `hanh_trinh.csv` + `luot_ghe.csv` (13.000 hành trình tour / ảnh, cột `tap` A/B/C), `luot_ghe_gio_tour.csv`, `chuoi_vung_tripadvisor.csv` (lựa chọn vùng của khách TripAdvisor), `cau_mo_ta.jsonl` (câu mô tả tour đã che tên, train/val/test), `tai_lieu_dia_diem.jsonl`, `ban_thuc/` (nhật ký bán thực) |
| | `tour_vn/`, `tour_vn2/`: chuỗi địa điểm tour + câu hỏi (hướng 1, hướng 2) · `ba_vung/`: bộ 3 vùng (hành trình, câu hỏi, bộ train cosine) · `yfcc/`: hành trình ảnh YFCC theo thành phố |
| | App cũng đọc `toan_quoc/hanh_trinh.csv`, `luot_ghe.csv`, `chuoi_vung_tripadvisor.csv` và 4 file `ba_vung/` để tính thống kê (độ phổ biến, “người đến đây cũng đi”) – chỉ tính từ tập A khi đánh giá |
| `data_vn/` | Dữ liệu **app tra cứu** khi chạy (`toan_quoc/`: địa điểm, vùng, khí hậu, ma trận đường đi OSRM, ảnh Commons) và dữ liệu thô / trung gian của bước xử lý (`ngoai/`, rà soát, OSM, Overture) |
| `data_tour/` | Dữ liệu tour thô thu thập từ 11 công ty |
| `models/` | Mô hình app dùng: `nhung_v3_e5_toan_quoc` (nhúng câu e5, từ 17/11/2026; `nhung_phobert_ba_vung_v2` là bản PhoBERT cũ), `lgbm_*.txt`, `*.npz`, `*.json` (tham số đã chọn) |
| `results/` | Kết quả đánh giá (`*.md`, `*.csv`), `ghi_chu_han_che.md`, `kich_ban_thu_nguoi_dung.md` |

Các mô hình thử nghiệm không dùng nữa (PhoBERT / e5 cũ, bản Colab) và bộ nhớ đệm đã chuyển vào
`D:\DoAnTotNghiep\_thung_rac\don_dep_2026-10-30\` (danh sách và cách khôi phục: `DANH_SACH.txt` trong thư mục đó).

## Tệp không có trong repo GitHub

Danh sách đầy đủ ở `.gitignore`. Sau khi clone cần chuẩn bị:

- **Môi trường:** `cai_dat.bat` (tạo `.venv`) và `cd web\frontend && npm install && npm run build`.
- **3 mô hình vượt giới hạn 100 MB/tệp của GitHub.** Đặt đúng đường dẫn dưới đây. Nếu thiếu, app vẫn chạy nhưng "tìm theo ý thích" chỉ so khớp theo từ.
  - `models/nhung_v3_e5_toan_quoc/`: e5 tinh chỉnh, khoảng 1 GB; `ung_dung/nhung_cau_server.py` dùng. Train lại bằng `train/huong2_cosine` (cấu hình ở `models/cau_hinh_app_e5.json`).
  - `models/nhung_phobert_ba_vung_v2/`: PhoBERT bản cũ, dùng khi tắt e5.
  - `models/tim_kiem_chung_cat.joblib`: chỉ mục tìm kiếm chưng cất; `ung_dung/tim_kiem_cau.py` dùng.
- **Dữ liệu người dùng của app** (`ung_dung/du_lieu_app/`: tài khoản, phiên đăng nhập, ảnh nhật ký, sao lưu CSDL) không đưa lên. App tự tạo thư mục và CSDL trống khi chạy lần đầu.
  - 694 sửa giá do quản trị nhập (12/2026) nằm trong `tai_khoan.db` nên cũng không có trong repo. Hồ sơ sửa giá ở `results/kiem_tra_gia_12_2026/`.
- **Dữ liệu tour gốc** (`data_tour/`: nguyên văn lịch trình từ trang các công ty du lịch) không công bố lại. Thu thập lại bằng các script trong `thu_thap/`. Dữ liệu đã xử lý ở `data_vn/` và `du_lieu_train/` vẫn có trong repo.
- **Sản phẩm thí nghiệm** app không dùng: 5 mô hình nhúng so sánh (gte, halong, phobert_A, dvt, bkai), `results/_diem_vong3`, `results/_diem_cosine`. Chỉ cần khi chạy lại các so sánh trong `train/huong2_cosine`.
- **Bản nháp báo cáo và script tạo tệp báo cáo** (tạo Word, vẽ hình, chụp màn hình, dựng video; các chương rời, bản cũ): chỉ giữ trên máy. `bao_cao/` trên GitHub chỉ có bản cuối cùng.

## Chạy ứng dụng

Mỗi lệnh một cửa sổ, chạy từ `ung_dung/`:

```
..\.venv_gpu\Scripts\python.exe nhung_cau_server.py
..\.venv\Scripts\streamlit.exe run app_vn.py --server.port 8501
```

Máy chủ nhúng câu cần cho phần “tìm theo ý thích”; thiếu nó app vẫn chạy nhưng chỉ so khớp theo từ.

**Bản demo 2 hướng AI** (báo cáo tiến độ): chỉ gồm *gợi ý điểm đến tiếp theo* (hướng 1) và *so khớp câu với địa điểm*
(hướng 2):

```
..\.venv\Scripts\streamlit.exe run demo_bao_cao.py --server.port 8501
```

**Danh mục mở rộng từ nguồn mở** (điểm chưa có trong tour, độ nổi tiếng ước lượng bằng mô hình cold-start – `results/cold_start.md`). Dựng lại theo thứ tự:

```
python thu_thap\wikidata_vn_poi.py                       (Wikidata, có cache)
python xu_ly\mo_rong_danh_muc.py                         (vũ trụ ứng viên: Overture + Wikidata)
python train\huong1_hanh_vi\mo_hinh_cold_start.py         (mô hình + đánh giá bỏ-một-vùng)
python xu_ly\them_dia_diem_mo_rong.py                    (→ ung_dung\dia_diem_app_mo_rong.csv)
..\massive_steps\external\venv_sthgcn\Scripts\python.exe train\huong2_cosine\tao_vector_ung_dung.py --mo-rong
python xu_ly\ra_soat_du_lieu_toan_quoc.py                (rà soát: → ung_dung\sua_du_lieu_toan_quoc.csv + results\ra_soat_du_lieu.md)
python train\danh_gia_app\ai_theo_vung.py --bao-cao      (AI có / không theo 32 vùng → results\ai_theo_vung.md)
python train\danh_gia_app\xep_tang_khi_hau.py            (cái giá của xếp tầng khí hậu trong gợi ý vùng → results\xep_tang_khi_hau.md)
python train\danh_gia_app\do_nhay_khi_hau.py             (độ nhạy các ngưỡng khí hậu → results\do_nhay_khi_hau.md)
python train\danh_gia_app\chon_trong_so_gon.py --luoi | --chon | --bao-cao   (chọn trọng số theo độ gọn → results\chon_trong_so_gon.md)
python train\danh_gia_app\so_sanh_chien_luoc_ngay.py --luoi | --chon | --c | --bao-cao   (tối ưu di chuyển nhiều ngày → results\chien_luoc_ngay.md)
python train\danh_gia_app\so_sanh_chien_luoc_ngay.py --luoi2 | --chon2 | --c2 | --bao-cao2   (vòng 2: bỏ w_cung, chọn rồi chia lại + W_KM 0,003)
python train\danh_gia_app\danh_gia_toan_quoc_app.py --tap C --nhan cl2_it_di_chuyen --it_di_chuyen   (đo tùy chọn “ít di chuyển”, chạy trong ung_dung)
python train\danh_gia_app\chon_solver_ms.py --b | --chon | --c | --bao-cao   (giới hạn thời gian bộ giải / ngày → results\chon_solver_ms.md)
python train\danh_gia_app\danh_gia_test5.py   (hiểu sở thích TEST5, báo cáo một lần → results\so_thich_test5.md)
python xu_ly\xac_minh_toan_bo.py   (xác minh vị trí ngoại tuyến toàn danh mục: Wikidata / GeoNames / OSM / Overture → data_vn\toan_quoc\xac_minh_toan_bo.csv, results\xac_minh_toan_bo.md)
python xu_ly\xac_minh_truc_tuyen.py [--mau 40 | --con-lai]   (tra trực tuyến Wikidata + Nominatim ≤ 1 yêu cầu/giây: điểm tự xếp bằng chứng yếu, hoặc mẫu 40 điểm ẩn chỉ có Overture, hoặc --con-lai: MỌI điểm còn bằng chứng yếu ~1,3 giờ)
python xu_ly\loc_trung_ten_anh.py   (ứng viên điểm trùng tên tiếng Anh / không dấu → data_vn\toan_quoc\trung_ten_anh.csv, xem tay trước khi đưa vào THU_CONG)
python train\huong1_hanh_vi\mo_hinh_bao_gom.py [--app]   (MO_RONG=0; mô hình “bao gồm” cho lịch nhiều ngày, quy tắc đặt trước trong docstring → models\bao_gom_*.json, results\bao_gom.md; đánh giá: danh_gia_toan_quoc_app.py --cau_hinh day_du chi_pho_bien bao_gom_05 bao_gom_10 --chien_luoc chia_lai)
python train\danh_gia_app\gan_nhan_lan_hai.py --xuat test3 --nguoi B | --tu-app <db> | --tinh test3 nhan_B.json   (gán nhãn lần hai + đồng thuận κ → results\gan_nhan\, results\dong_thuan_<tap>.md)
python train\danh_gia_app\danh_gia_test4.py              (hiểu sở thích trên TEST4 → results\so_thich_test4.md; CHỈ chạy để tái lập)
```

**Rà soát dữ liệu (11/2026):** bộ lập lịch áp `sua_du_lieu_toan_quoc.csv` khi nạp (giá vé theo trung vị giá có nguồn cùng loại, toạ độ theo Wikidata, loại 105 điểm không đi trong ngày được / không phải điểm tham quan – lý do hiện khi người dùng tìm hoặc hỏi "Vì sao"). Dữ liệu gốc không đổi; `SUA_DU_LIEU=0` để chạy lại số liệu cũ.

Ứng dụng tự bật danh mục mở rộng (`MO_RONG=1` trong `web/backend/dich_vu.py`, `ung_dung/app_vn.py`); các script đánh giá mặc định tắt nên kết quả đã báo cáo không đổi. Giao diện web còn có: sửa kết quả hiểu câu bằng chip, đề xuất ghép tuyến khi vùng ít điểm, tìm và thêm nơi bất kỳ, chế độ trong chuyến (lập lại phần còn lại hôm nay).

**Thử nghiệm với người dùng:** tab **⚖️ So sánh hai lịch** của giao diện web (so sánh mù 2 lịch + phiếu khảo sát SUS); kịch bản ở `results/kich_ban_thu_nguoi_dung.md`.

**Giao diện web mới (ViteJS + FastAPI)** – dùng lại toàn bộ mô hình và bộ lập lịch của `ung_dung/`; cách cài và chạy
trong [web/README.md](web/README.md). Bản đóng gói chạy ở một cổng:

```
cd web\frontend && npm run build
cd ..\backend && ..\..\.venv\Scripts\python.exe -m uvicorn main:app --port 8000     → http://localhost:8000
```

**Mở app ra Internet (miễn phí, không cần tài khoản):** chạy `deploy\cloudflare\chay_cong_khai.bat`. Script dựng image Docker
từ `deploy\docker\tao_goi.py`, chạy app với CSDL riêng (không ghi vào `ung_dung\du_lieu_app`), rồi mở Cloudflare Tunnel và in
địa chỉ `https://….trycloudflare.com`. Địa chỉ đổi mỗi lần chạy, máy phải bật trong lúc dùng. Cần Docker Desktop, `cloudflared`
và tệp `deploy\cloudflare\.env` (`QT_EMAIL`, `QT_MAT_KHAU` – không đưa lên GitHub); khóa Groq / WeatherAPI lấy từ biến môi
trường Windows. `chay_cong_khai.bat cap_nhat` dựng lại sau khi sửa code; `tat_cong_khai.bat` để tắt.

## Chạy lại train / đánh giá (ví dụ)

```
python train\huong1_hanh_vi\train_hanh_vi_toan_quoc.py
python train\huong1_hanh_vi\train_goi_y_vung.py
python train\huong1_hanh_vi\danh_gia_lien_quan.py
python train\huong2_cosine\danh_gia_tim_vung.py        (cần máy chủ nhúng câu)
python train\huong2_cosine\chung_cat_tim_kiem.py       (cần máy chủ nhúng câu; ~5 phút)
python ung_dung\kiem_thu_hoi_quy.py
```
