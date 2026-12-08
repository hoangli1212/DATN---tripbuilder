# "Đi đâu đây" (TripBuilder) - image Docker chay app (can ~1,6 GB RAM), cong 7860.
# Goi tao boi deploy/docker/tao_goi.py (chi ma + mo hinh + du lieu app dung; khong co CSDL that).
FROM python:3.12-slim

# lightgbm can libgomp (OpenMP)
RUN apt-get update && apt-get install -y --no-install-recommends libgomp1 && rm -rf /var/lib/apt/lists/*

# chay bang uid 1000 (khong chay bang root)
RUN useradd -m -u 1000 user
USER user
ENV HOME=/home/user PATH=/home/user/.local/bin:$PATH \
    PYTHONIOENCODING=utf-8 PYTHONUNBUFFERED=1 \
    TU_BAT_NHUNG=0 COOKIE_SECURE=1 TAT_THONG_BAO_DAY=1
WORKDIR /home/user/app

COPY --chown=user requirements.txt .
RUN pip install --no-cache-dir --user -r requirements.txt

COPY --chown=user . .
# thu muc du lieu app (CSDL / cache) tao san voi chu uid 1000: volume Docker gan vao day se ke thua quyen ghi
RUN mkdir -p /home/user/app/ung_dung/du_lieu_app

EXPOSE 7860
CMD ["python", "khoi_dong.py"]
