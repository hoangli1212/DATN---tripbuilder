# -*- coding: utf-8 -*-
"""
LAY DIA DIEM VIET NAM tu OVERTURE MAPS PLACES (kho S3 cong khai, giay phep CDLA-Permissive-2.0 / ODbL tuy nguon).
OpenStreetMap / Overpass khong truy cap duoc tu mang hien tai; Overture tong hop Meta, Microsoft, Foursquare, OSM...

  - Doc truc tiep tu S3 (an danh) bang pyarrow; chi tai cac nhom dong (row group) co bbox giao khung Viet Nam
    (dua vao thong ke min/max cua cot bbox.xmin / bbox.ymin) -> khong tai ca 11 GB.
  - Giu dong co dia chi quoc gia = VN (hoac khong co dia chi nhung nam trong khung, danh dau).
  - Cot giu lai: id, ten (primary, vi, en), loai (basic_category, taxonomy), do tin cay, toa do, tinh/thanh, dia chi,
    website, so nguon, tinh trang hoat dong.

Ket qua: ../overture_vn/ov_vn_<release>.parquet

CHAY (tu thu muc tripbuilder):
    python thu_thap/ov_dia_diem.py                 # ban phat hanh moi nhat
    python thu_thap/ov_dia_diem.py --thu 1         # chi 1 tep de thu
"""

import argparse
import os
import time

import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.fs as fs
import pyarrow.parquet as pq

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # thu muc goc tripbuilder
RA = os.path.join(HERE, "..", "overture_vn")
BUCKET = "overturemaps-us-west-2/release"
# khung Viet Nam (lon_min, lon_max, lat_min, lat_max) - rong hon mot chut, gom Phu Quoc, Con Dao
VN = (102.0, 109.6, 8.3, 23.5)
COT = ["id", "names", "basic_category", "taxonomy", "confidence", "bbox", "addresses", "websites", "sources",
       "operating_status"]


def giao(md, i, idx):
    """Nhom dong i co bbox giao khung VN khong (dua vao thong ke min/max)."""
    rg = md.row_group(i)
    st = {k: rg.column(j).statistics for k, j in idx.items()}
    if any(s is None or not s.has_min_max for s in st.values()):
        return True
    return not (st["bbox.xmin"].min > VN[1] or st["bbox.xmax"].max < VN[0] or
                st["bbox.ymin"].min > VN[3] or st["bbox.ymax"].max < VN[2])


def phang(t):
    """Bang Overture (cot long nhau) -> bang phang."""
    names = t["names"].combine_chunks()
    common = pc.struct_field(names, "common")

    def ten_lang(lang):
        out = []
        for m in common.to_pylist():
            d = dict(m) if m else {}
            out.append(d.get(lang))
        return pa.array(out, pa.string())

    bbox = t["bbox"].combine_chunks()
    tax = t["taxonomy"].combine_chunks()
    dc = t["addresses"].to_pylist()
    dau = [(a[0] if a else {}) or {} for a in dc]
    return pa.table({
        "id": t["id"],
        "ten": pc.struct_field(names, "primary"),
        "ten_vi": ten_lang("vi"), "ten_en": ten_lang("en"),
        "loai": t["basic_category"],
        "loai_chinh": pc.struct_field(tax, "primary"),
        "phan_cap": pa.array([" > ".join(h) if h else None for h in pc.struct_field(tax, "hierarchy").to_pylist()]),
        "tin_cay": t["confidence"],
        "lon": pc.divide(pc.add(pc.struct_field(bbox, "xmin"), pc.struct_field(bbox, "xmax")), 2),
        "lat": pc.divide(pc.add(pc.struct_field(bbox, "ymin"), pc.struct_field(bbox, "ymax")), 2),
        "quoc_gia": pa.array([d.get("country") for d in dau], pa.string()),
        "tinh": pa.array([d.get("region") for d in dau], pa.string()),
        "quan_huyen": pa.array([d.get("locality") for d in dau], pa.string()),
        "dia_chi": pa.array([d.get("freeform") for d in dau], pa.string()),
        "website": pa.array([(w[0] if w else None) for w in t["websites"].to_pylist()], pa.string()),
        "so_nguon": pa.array([len(s or []) for s in t["sources"].to_pylist()], pa.int32()),
        "nguon": pa.array([",".join(sorted({x["dataset"] for x in (s or []) if x.get("dataset")})) for s in
                           t["sources"].to_pylist()], pa.string()),
        "hoat_dong": t["operating_status"],
    })


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--release")
    ap.add_argument("--thu", type=int)
    args = ap.parse_args()
    s3 = fs.S3FileSystem(anonymous=True, region="us-west-2")
    rel = args.release or sorted(f.path for f in s3.get_file_info(fs.FileSelector(BUCKET)))[-1].rsplit("/", 1)[-1]
    tep = sorted(f.path for f in s3.get_file_info(fs.FileSelector(f"{BUCKET}/{rel}/theme=places/type=place"))
                 if f.path.endswith(".parquet"))[:args.thu]
    print(f"Overture {rel}: {len(tep)} tep", flush=True)
    os.makedirs(RA, exist_ok=True)
    phan = []
    for k, p in enumerate(tep):
        t0 = time.time()
        f = pq.ParquetFile(p, filesystem=s3)
        md = f.metadata
        ten_cot = [md.schema.column(j).path for j in range(md.num_columns)]
        idx = {c: ten_cot.index(c) for c in ["bbox.xmin", "bbox.xmax", "bbox.ymin", "bbox.ymax"]}
        chon = [i for i in range(md.num_row_groups) if giao(md, i, idx)]
        n = 0
        for i in chon:
            t = f.read_row_group(i, columns=COT)
            b = t["bbox"].combine_chunks()
            x, y = pc.struct_field(b, "xmin"), pc.struct_field(b, "ymin")
            m = pc.and_(pc.and_(pc.greater_equal(x, VN[0]), pc.less_equal(x, VN[1])),
                        pc.and_(pc.greater_equal(y, VN[2]), pc.less_equal(y, VN[3])))
            t = t.filter(m)
            if t.num_rows == 0:
                continue
            t = phang(t)
            # giu VN; dong khong co quoc gia nhung trong khung cung giu (loc lai sau theo toa do)
            t = t.filter(pc.or_kleene(pc.equal(t["quoc_gia"], "VN"), pc.is_null(t["quoc_gia"])))
            phan.append(t)
            n += t.num_rows
        print(f"  [{k + 1}/{len(tep)}] {len(chon)}/{md.num_row_groups} nhom dong giao khung -> {n} dia diem "
              f"({time.time() - t0:.0f}s)", flush=True)
    out = pa.concat_tables(phan) if phan else None
    if out is None:
        print("Khong co dia diem nao")
        return
    f_ra = os.path.join(RA, f"ov_vn_{rel}.parquet")
    pq.write_table(out, f_ra, compression="zstd")
    print(f"XONG: {out.num_rows} dia diem -> {f_ra}")
    df = out.select(["loai", "quoc_gia"]).to_pandas()
    print(df["quoc_gia"].value_counts(dropna=False).head(5).to_string())
    print(df["loai"].value_counts().head(30).to_string())


if __name__ == "__main__":
    main()
