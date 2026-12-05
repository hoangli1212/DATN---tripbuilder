# Dịch vụ tự chạy (tuỳ chọn)

Ứng dụng chạy bình thường khi **không có** các dịch vụ này. Bật dịch vụ nào thì đặt biến môi trường tương ứng (Windows:
`setx TEN "gia_tri"`, rồi mở lại cửa sổ và chạy lại `chay_ung_dung.bat`).

| Dịch vụ | Dùng cho | Cách chạy | Biến môi trường |
|---|---|---|---|
| SearXNG (AGPL-3.0) | Tra giá vé trên web không giới hạn lượt (thay / dự phòng Tavily) | `docker compose up -d searxng` | `SEARXNG_URL=http://localhost:8888` |
| Valhalla (MIT) | Chỉ đường **xe máy** (tránh cao tốc), nút “15 phút đi bộ” trên bản đồ | `docker compose up -d valhalla` (lần đầu dựng dữ liệu Việt Nam 20–60 phút) | `VALHALLA_URL=http://localhost:8002` |
| OSRM (BSD-2) | Đường đi ô tô trên bản đồ do mình tự chạy (mặc định app dùng máy chủ công khai router.project-osrm.org, chỉ dùng nhẹ) | xem mục OSRM dưới đây | `OSRM_URL=http://localhost:5000` (để trống `OSRM_URL=` = tắt) |
| Photon (Apache-2.0) | Gõ địa chỉ nơi xuất phát có gợi ý | xem mục Photon dưới đây | `PHOTON_URL=http://localhost:2322` |

**Lưu ý giấy phép:** SearXNG là AGPL – chạy nguyên bản như một dịch vụ riêng thì không cần làm gì thêm; nếu sửa mã nguồn
SearXNG và cho người khác dùng qua mạng thì phải công bố phần mã đã sửa.

## SearXNG
1. Sửa `searxng/settings.yml`: đổi `secret_key` thành một chuỗi ngẫu nhiên dài.
2. `docker compose up -d searxng` → mở thử http://localhost:8888.
3. Đặt `SEARXNG_URL=http://localhost:8888`. Trợ lý dùng SearXNG khi không có khóa Tavily, hoặc khi Tavily hết hạn mức
   tháng / đạt trần ngày; đoạn trích giá lấy từ nội dung chính của trang (trafilatura).

## Valhalla
1. `docker compose up -d valhalla` – lần đầu tải bản đồ đường Việt Nam (Geofabrik, ~300 MB) và dựng dữ liệu.
2. Xem tiến trình: `docker compose logs -f valhalla`; xong khi http://localhost:8002/status trả về JSON.
3. Đặt `VALHALLA_URL=http://localhost:8002`. Lịch đi **xe máy** sẽ vẽ đường theo chế độ `motor_scooter`; bản đồ ngày có
   nút **🚶 15 phút đi bộ** quanh chỗ ngủ.
   Không ghi cứng máy chủ Valhalla công khai của FOSSGIS vào app (điều khoản của họ không cho phép).

## OSRM (ô tô)
```
mkdir osrm && cd osrm && curl -LO https://download.geofabrik.de/asia/vietnam-latest.osm.pbf
docker run -t -v "%cd%:/data" ghcr.io/project-osrm/osrm-backend osrm-extract -p /opt/car.lua /data/vietnam-latest.osm.pbf
docker run -t -v "%cd%:/data" ghcr.io/project-osrm/osrm-backend osrm-partition /data/vietnam-latest.osrm
docker run -t -v "%cd%:/data" ghcr.io/project-osrm/osrm-backend osrm-customize /data/vietnam-latest.osrm
docker run -d -p 5000:5000 -v "%cd%:/data" ghcr.io/project-osrm/osrm-backend osrm-routed --algorithm mld /data/vietnam-latest.osrm
```
rồi đặt `OSRM_URL=http://localhost:5000`.

## Photon (tìm địa chỉ)
Cần Java 21. Tải `photon-*.jar` ở https://github.com/komoot/photon/releases và bản dữ liệu tìm kiếm cho Việt Nam theo
hướng dẫn trong README của Photon, chạy `java -jar photon-*.jar -data-dir <thư mục dữ liệu>` (cổng 2322), rồi đặt
`PHOTON_URL=http://localhost:2322`. Địa chỉ người dùng gõ chỉ đi tới máy chủ Photon của chính bạn.
