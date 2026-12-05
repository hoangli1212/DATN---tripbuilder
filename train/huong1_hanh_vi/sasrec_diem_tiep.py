# -*- coding: utf-8 -*-
"""
HUONG 1 (TOAN QUOC) - MOC MO HINH TUAN TU (SASRec, GRU4Rec) cho bai toan GOI Y DIEM TIEP THEO, CUNG bai toan / CUNG mau /
CUNG tap ung vien voi train_hanh_vi_toan_quoc.py (LightGBM LambdaMART) -> so sanh ghep cap duoc.

BAI TOAN (y het tao_mau): biet k diem dau cua hanh trinh (+ lich su cac hanh trinh truoc cua cung nguoi / nhom tour)
-> xep hang moi diem CUNG VUNG chua ghe; dap an = diem ghe tiep theo.

MO HINH:
  SASRec  (Kang & McAuley, ICDM 2018): Transformer tren chuoi diem da ghe; diem ung vien = <h, e_i> + b_i
          (dung chung bang nhung vao / ra). Them: nhung DOAN (lich su / hanh trinh hien tai), nhung NGUON (tour / anh).
  GRU4Rec (Hidasi et al., ICLR 2016): GRU tren cung chuoi, cung dau ra.
  Ham mat mat: cross-entropy tren DUNG tap ung vien luc danh gia (diem cung vung, tru diem da ghe trong hanh trinh).

CHIA TAP (cot `tap`, theo nhom - nhu LightGBM):
  A = train; B = chon cau hinh (luoi) + dung som theo NDCG@10; C = chi tinh diem, KHONG chon gi tren C.
  Diem OUT-OF-FOLD tren A (5 phan theo nhom, CUNG cach chia voi tao_mau_oof, so epoch = epoch tot nhat khi train tren
  toan A) -> de so_sanh_tuan_tu.py dung lam DAC TRUNG cho LightGBM ma khong ro ri.

RA: results/tuan_tu/diem_tuan_tu.npz (diem tung ung vien cho B / C / A-oof, theo seed), results/tuan_tu/luoi_B.csv,
    results/tuan_tu/cau_hinh.json. Danh gia + bao cao: so_sanh_tuan_tu.py (chay bang .venv co LightGBM).
CHAY (tu thu muc tripbuilder, moi truong co PyTorch):
    ..\\massive_steps\\external\\venv_sthgcn\\Scripts\\python.exe train/huong1_hanh_vi/sasrec_diem_tiep.py [--nhanh]
"""
import argparse
import copy
import itertools
import json
import os
import sys
import time

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
import torch.nn.functional as F

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(HERE, "train/huong1_hanh_vi"))
import train_hanh_vi_toan_quoc as T  # noqa: E402  (chi dung nap / hanh_trinh / chi_so: numpy + pandas)

OUT = os.path.join(HERE, "results", "tuan_tu")
DO_DAI = 30                    # so diem toi da dua vao chuoi (lich su + hanh trinh hien tai, lay cuoi)
SEEDS = [0, 1, 2]
NGUON = {"tour": 0, "yfcc": 1, "commons": 2}
LUOI = dict(kieu=["sasrec", "gru"], thong_tin=["id", "day_du"], d=[64, 128], lop=[1, 2], drop=[0.2, 0.5])
CO_DINH = dict(lr=1e-3, wd=1e-4, batch=256, epoch_max=200, kien_nhan=10, dau=2)
THIET_BI = "cuda" if torch.cuda.is_available() else "cpu"


# ============================================================================ mau (y het T.tao_mau, cung thu tu)
def mau_chuoi(chuyen, lich_su, S):
    out = []
    for c in chuyen:
        d = c["diem"]
        truoc = lich_su.get((c["nguoi"], c["id"]), [])
        for k in range(1, len(d)):
            tien, dich = d[:k], d[k]
            ung = S["THEO_VUNG"].get(c["vung"])
            if ung is None:
                continue
            ung = ung[~np.isin(ung, tien)]
            if dich not in ung or len(ung) < 2:
                continue
            out.append(dict(tien=list(tien), truoc=list(truoc), ung=ung, dich=int(dich), vung=c["vung"],
                            nguon=c["nguon"], k=k))
    return out


def phan_oof(chuyen, seed=42):
    """y het T.tao_mau_oof: nhom -> phan 0..4."""
    nh = np.array(sorted({c["nguoi"] for c in chuyen}))
    np.random.default_rng(seed).shuffle(nh)
    return {u: i % 5 for i, u in enumerate(nh)}


class Lo:
    """dong goi mau thanh tensor (dem phai: chuoi dat tu vi tri 0, do dai thuc te = dai)."""
    def __init__(self, mau, n, vung_id):
        m = len(mau)
        self.seq = np.full((m, DO_DAI), n, np.int64)
        self.seg = np.zeros((m, DO_DAI), np.int64)
        self.dai = np.zeros(m, np.int64)
        self.tien = np.full((m, DO_DAI), n, np.int64)          # diem da ghe trong hanh trinh (bi loai khoi ung vien)
        for i, x in enumerate(mau):
            s = (x["truoc"] + x["tien"])[-DO_DAI:]
            g = ([1] * len(x["truoc"]) + [2] * len(x["tien"]))[-DO_DAI:]
            self.seq[i, :len(s)], self.seg[i, :len(s)], self.dai[i] = s, g, len(s)
            t = x["tien"][-DO_DAI:]
            self.tien[i, :len(t)] = t
        self.vung = np.array([vung_id[x["vung"]] for x in mau], np.int64)
        self.nguon = np.array([NGUON[x["nguon"]] for x in mau], np.int64)
        self.dich = np.array([x["dich"] for x in mau], np.int64)
        self.ung = [x["ung"] for x in mau]
        self.y = np.concatenate([(x["ung"] == x["dich"]).astype(int) for x in mau])
        self.g = [len(x["ung"]) for x in mau]

    def __len__(self):
        return len(self.dich)

    def tensor(self, idx):
        f = lambda a: torch.from_numpy(a[idx]).to(THIET_BI)
        return f(self.seq), f(self.seg), f(self.dai), f(self.tien), f(self.vung), f(self.nguon), f(self.dich)


# ============================================================================ mo hinh
class MoHinhTuanTu(nn.Module):
    """thong_tin='id': chi ma diem (SASRec / GRU4Rec goc).
    thong_tin='day_du': + THONG TIN PHU cua diem (vector noi dung PhoBERT tu cau tour tap A + Wikipedia, 12 the, nhom)
    chieu vao cung khong gian voi nhung ma diem (giup diem it du lieu), + DO LECH KHOANG CACH hoc duoc theo 16 nac
    log(km) tu diem vua ghe (y tuong GeoSAN / STAN: mo hinh next-POI hien dai deu dung khoang cach)."""
    def __init__(self, n, kieu, d, lop, drop, thong_tin="id", PHU=None, NAC=None):
        super().__init__()
        self.n, self.kieu, self.thong_tin = n, kieu, thong_tin
        self.E = nn.Embedding(n + 1, d, padding_idx=n)
        self.b = nn.Embedding(n + 1, 1)
        nn.init.normal_(self.E.weight, std=0.05)
        nn.init.zeros_(self.b.weight)
        if thong_tin == "day_du":
            self.register_buffer("PHU", PHU)                     # (n + 1, p), dong dem = 0
            self.register_buffer("NAC", NAC)                     # (n + 1, n + 1) nac khoang cach
            self.chieu = nn.Linear(PHU.shape[1], d, bias=False)
            self.kc = nn.Embedding(int(NAC.max()) + 1, 1)
            nn.init.zeros_(self.kc.weight)
        self.seg = nn.Embedding(3, d, padding_idx=0)
        self.nguon = nn.Embedding(len(NGUON), d)
        self.drop = nn.Dropout(drop)
        if kieu == "sasrec":
            self.pos = nn.Embedding(DO_DAI, d)                 # vi tri tinh tu CUOI chuoi (diem vua ghe = 0)
            lp = nn.TransformerEncoderLayer(d, CO_DINH["dau"], 2 * d, drop, batch_first=True, norm_first=True)
            self.enc = nn.TransformerEncoder(lp, lop, enable_nested_tensor=False)
            self.ln = nn.LayerNorm(d)
        else:
            self.gru = nn.GRU(d, d, lop, batch_first=True, dropout=drop if lop > 1 else 0.0)

    def bang_diem(self):
        W = self.E.weight
        return W + self.chieu(self.PHU) if self.thong_tin == "day_du" else W

    def forward(self, seq, seg, dai, nguon):
        W = self.bang_diem()
        x = F.embedding(seq, W) + self.seg(seg)
        cuoi = (dai - 1).clamp(min=0)
        if self.kieu == "sasrec":
            j = torch.arange(DO_DAI, device=seq.device)[None]
            x = x + self.pos((cuoi[:, None] - j).clamp(min=0))
            h = self.enc(self.drop(x), src_key_padding_mask=seq == self.n)
            h = self.ln(h[torch.arange(len(seq)), cuoi])
        else:
            p = nn.utils.rnn.pack_padded_sequence(self.drop(x), dai.cpu(), batch_first=True, enforce_sorted=False)
            _, hn = self.gru(p)
            h = hn[-1]
        h = self.drop(h) + self.nguon(nguon)
        z = h @ W.T + self.b.weight.T                            # (lo, n + 1)
        if self.thong_tin == "day_du":
            vua = seq[torch.arange(len(seq)), cuoi]              # diem vua ghe (cuoi hanh trinh hien tai)
            z = z + self.kc(self.NAC[vua]).squeeze(-1)
        return z


def mat_na(M, vung, tien):
    """ung vien hop le = diem cung vung, tru diem da ghe trong hanh trinh (cot n = dem, luon False)."""
    m = M[vung].clone()
    m.scatter_(1, tien, False)
    return m


@torch.no_grad()
def cham(mh, lo, M, batch=1024):
    """diem tung ung vien (theo thu tu ung cua mau) -> mang phang, khop y / g cua T.chi_so."""
    mh.eval()
    out = []
    for s in range(0, len(lo), batch):
        idx = np.arange(s, min(s + batch, len(lo)))
        seq, seg, dai, tien, vung, ng, _ = lo.tensor(idx)
        z = mh(seq, seg, dai, ng).float().cpu().numpy()
        out += [z[i, lo.ung[s + i]] for i in range(len(idx))]
    return np.concatenate(out)


def ndcg(diem, lo):
    return T.chi_so(diem, lo.y, lo.g)[:, 4].mean()


def thong_tin_phu(dd):
    """vector noi dung (models/vector_noi_dung_toan_quoc.npz: cau tour TAP A + Wikipedia -> khong ro ri), 12 the, nhom
    (one-hot); nac log(km) giua moi cap diem."""
    z = np.load(os.path.join(HERE, "models", "vector_noi_dung_toan_quoc.npz"))
    assert (z["ma_dd"] == dd.ma_dd.to_numpy()).all()
    v = z["vec"] / (np.linalg.norm(z["vec"], axis=1, keepdims=True) + 1e-9)
    the = dd[[f"the_p_{t}" for t in T.THE]].fillna(0).to_numpy()
    nhom = pd.get_dummies(dd.nhom.astype(str)).to_numpy(float)
    P = np.c_[v, the, nhom].astype(np.float32)
    P = np.r_[P, np.zeros((1, P.shape[1]), np.float32)]
    lat, lon = np.radians(dd.latitude.to_numpy()), np.radians(dd.longitude.to_numpy())
    KC = 6371 * 2 * np.arcsin(np.sqrt(np.sin((lat[:, None] - lat) / 2) ** 2 +
                                       np.cos(lat[:, None]) * np.cos(lat) * np.sin((lon[:, None] - lon) / 2) ** 2))
    nac = np.digitize(np.log1p(np.nan_to_num(KC, nan=1e4)), np.linspace(0, np.log1p(300), 15)).astype(np.int64)
    N = np.zeros((len(dd) + 1, len(dd) + 1), np.int64)
    N[:-1, :-1] = nac
    return torch.from_numpy(P), torch.from_numpy(N)


PHU_NAC = {}


def train(lo_a, lo_b, M, n, ch, seed, so_epoch=None):
    """so_epoch=None: dung som theo NDCG@10 tren B; so: train dung so epoch do (out-of-fold, khong nhin B)."""
    torch.manual_seed(seed)
    rng = np.random.default_rng(seed)
    mh = MoHinhTuanTu(n, ch["kieu"], ch["d"], ch["lop"], ch["drop"], ch["thong_tin"], *PHU_NAC.get("v", (None, None))
                      ).to(THIET_BI)
    opt = torch.optim.AdamW(mh.parameters(), lr=CO_DINH["lr"], weight_decay=CO_DINH["wd"])
    tot, tot_ep, cho, duong = -1.0, 0, 0, []
    for ep in range(1, (so_epoch or CO_DINH["epoch_max"]) + 1):
        mh.train()
        thu_tu = rng.permutation(len(lo_a))
        for s in range(0, len(lo_a), CO_DINH["batch"]):
            idx = thu_tu[s:s + CO_DINH["batch"]]
            seq, seg, dai, tien, vung, ng, dich = lo_a.tensor(idx)
            z = mh(seq, seg, dai, ng).masked_fill(~mat_na(M, vung, tien), -1e4)
            loss = F.cross_entropy(z, dich)
            opt.zero_grad()
            loss.backward()
            opt.step()
        if so_epoch is None:
            nb = ndcg(cham(mh, lo_b, M), lo_b)
            duong.append(round(float(nb), 5))
            if nb > tot:
                tot, tot_ep, cho, best = nb, ep, 0, copy.deepcopy(mh.state_dict())
            else:
                cho += 1
                if cho >= CO_DINH["kien_nhan"]:
                    break
    if so_epoch is None:
        mh.load_state_dict(best)
    return mh, (tot_ep if so_epoch is None else so_epoch), tot, duong


# ============================================================================ ban cho ung dung (--app)
def xuat_app():
    """BAN CHO UNG DUNG (nhu buoc 7 cua train_hanh_vi_toan_quoc): SASRec + noi dung + khoang cach, cau hinh da chon tren B,
    so epoch = trung vi epoch dung som (3 seed) -> train tren TOAN BO hanh trinh (A + B + C), xuat trong so cho
    ung_dung/sasrec_numpy.py (models/sasrec_app.npz) + diem OUT-OF-FOLD 5 phan theo nhom tren toan bo (cung cach chia voi
    T.tao_mau_oof) -> results/tuan_tu/diem_app_oof.npz de so_sanh_tuan_tu.py --app train LightGBM lai cho app.
    Kiem tra: diem tinh bang numpy khop PyTorch."""
    t0 = time.time()
    ch_ = json.load(open(os.path.join(OUT, "cau_hinh.json"), encoding="utf-8"))
    ch = ch_["cau_hinh_tot"]["sasrec_day_du"]
    so_ep = int(np.median([v for k, v in ch_["epoch"].items() if k.startswith("sasrec_day_du_s")]))
    dd, lg = T.nap()
    ds = T.hanh_trinh(lg)
    n = len(dd)
    S = dict(THEO_VUNG={v: g.ma_dd.to_numpy() for v, g in dd.groupby("vung")})
    vung_id = {v: i for i, v in enumerate(sorted(S["THEO_VUNG"]))}
    M = torch.zeros(len(vung_id), n + 1, dtype=torch.bool)
    for v, ma in S["THEO_VUNG"].items():
        M[vung_id[v], ma] = True
    M = M.to(THIET_BI)
    PHU_NAC["v"] = tuple(x.to(THIET_BI) for x in thong_tin_phu(dd))
    lich_su, theo_nguoi = {}, {}
    for c in sorted(ds, key=lambda c: (c["t0"] if c["t0"] == c["t0"] else pd.Timestamp(0))):
        lich_su[(c["nguoi"], c["id"])] = list(theo_nguoi.get(c["nguoi"], []))
        theo_nguoi.setdefault(c["nguoi"], []).extend(c["diem"])
    ds_all = [c for c in ds if len(c["diem"]) >= 2]
    lo_all = Lo(mau_chuoi(ds_all, lich_su, S), n, vung_id)
    print(f"ban app: {len(lo_all)} mau, cau hinh {ch}, {so_ep} epoch", flush=True)
    mh, _, _, _ = train(lo_all, None, M, n, ch, 0, so_epoch=so_ep)
    mh.eval()
    sd = {k: v.detach().float().cpu().numpy() for k, v in mh.state_dict().items()}
    with torch.no_grad():
        W = mh.bang_diem().float().cpu().numpy()
    xuat = dict(W=W, b=sd["b.weight"], seg=sd["seg.weight"], nguon=sd["nguon.weight"], pos=sd["pos.weight"],
                kc=sd["kc.weight"], ln_g=sd["ln.weight"], ln_b=sd["ln.bias"], so_lop=np.array(ch["lop"]),
                dau=np.array(CO_DINH["dau"]), vung_id=np.array([vung_id[v] for v in dd.vung]),
                lat=dd.latitude.to_numpy(float), lon=dd.longitude.to_numpy(float),
                moc_nac=np.linspace(0, np.log1p(300), 15))
    for i in range(ch["lop"]):
        q = f"enc.layers.{i}."
        xuat.update({f"l{i}_in_w": sd[q + "self_attn.in_proj_weight"], f"l{i}_in_b": sd[q + "self_attn.in_proj_bias"],
                     f"l{i}_out_w": sd[q + "self_attn.out_proj.weight"], f"l{i}_out_b": sd[q + "self_attn.out_proj.bias"],
                     f"l{i}_ff1_w": sd[q + "linear1.weight"], f"l{i}_ff1_b": sd[q + "linear1.bias"],
                     f"l{i}_ff2_w": sd[q + "linear2.weight"], f"l{i}_ff2_b": sd[q + "linear2.bias"],
                     f"l{i}_ln1_g": sd[q + "norm1.weight"], f"l{i}_ln1_b": sd[q + "norm1.bias"],
                     f"l{i}_ln2_g": sd[q + "norm2.weight"], f"l{i}_ln2_b": sd[q + "norm2.bias"]})
    f_app = os.path.join(HERE, "models", "sasrec_app.npz")
    np.savez_compressed(f_app, **xuat)
    # ---- kiem tra numpy == PyTorch tren 300 mau
    sys.path.insert(0, os.path.join(HERE, "ung_dung"))
    from sasrec_numpy import SASRecNumpy
    sn = SASRecNumpy(f_app)
    idx = np.random.default_rng(0).choice(len(lo_all), 300, replace=False)
    tt = cham(mh, lo_all, M)
    dau = np.r_[0, np.cumsum(lo_all.g)]
    lech = 0.0
    for i in idx:
        mau_ = lo_all
        dai = int(mau_.dai[i])
        seq, seg = mau_.seq[i, :dai].tolist(), mau_.seg[i, :dai].tolist()
        tien = [s for s, g in zip(seq, seg) if g == 2]
        truoc = [s for s, g in zip(seq, seg) if g == 1]
        assert int(mau_.nguon[i]) in (0, 1, 2)
        ds_, z_ = sn.diem(tien, truoc, int(mau_.nguon[i]), int(mau_.vung[i]))
        ref = dict(zip(mau_.ung[i].tolist(), tt[dau[i]:dau[i + 1]]))
        lech = max(lech, max(abs(z - ref[int(k)]) for k, z in zip(ds_, z_)))
    print(f"kiem tra numpy - PyTorch: sai so lon nhat {lech:.2e} (300 mau)", flush=True)
    assert lech < 1e-3, "suy luan numpy KHONG khop PyTorch"
    # ---- diem out-of-fold tren toan bo (thu tu y het T.tao_mau_oof(ds_all, ...))
    ph = phan_oof(ds_all)
    oof, ys, gs = [], [], []
    for f in range(5):
        hoc = Lo(mau_chuoi([c for c in ds_all if ph[c["nguoi"]] != f], lich_su, S), n, vung_id)
        dg = Lo(mau_chuoi([c for c in ds_all if ph[c["nguoi"]] == f], lich_su, S), n, vung_id)
        mf, _, _, _ = train(hoc, None, M, n, ch, 0, so_epoch=so_ep)
        oof.append(cham(mf, dg, M))
        ys.append(dg.y)
        gs += dg.g
        print(f"  out-of-fold phan {f} xong ({time.time() - t0:.0f}s)", flush=True)
    np.savez_compressed(os.path.join(OUT, "diem_app_oof.npz"), oof=np.concatenate(oof), y=np.concatenate(ys),
                        g=np.array(gs), so_epoch=so_ep)
    json.dump(dict(cau_hinh=ch, so_epoch=so_ep, so_mau=len(lo_all), sai_so_numpy=float(lech), mo_hinh=f_app,
                   ngay=time.strftime("%Y-%m-%d")),
              open(os.path.join(OUT, "cau_hinh_app.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"XONG ban app ({time.time() - t0:.0f}s) -> {f_app}")


# ============================================================================ main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--nhanh", action="store_true", help="luoi nho + 1 seed (thu nhanh)")
    ap.add_argument("--app", action="store_true", help="ban cho ung dung (sau khi da chay luoi)")
    a = ap.parse_args()
    if a.app:
        return xuat_app()
    luoi = dict(kieu=["sasrec", "gru"], thong_tin=["id", "day_du"], d=[64], lop=[1], drop=[0.2]) if a.nhanh else LUOI
    seeds = [0] if a.nhanh else SEEDS
    os.makedirs(OUT, exist_ok=True)
    t0 = time.time()
    # ---------------- du lieu: y het train_hanh_vi_toan_quoc buoc 1, 3
    dd, lg = T.nap()
    ds = T.hanh_trinh(lg)
    n = len(dd)
    tap = {k: [c for c in ds if c["tap"] == k and len(c["diem"]) >= 2] for k in "ABC"}
    S = dict(THEO_VUNG={v: g.ma_dd.to_numpy() for v, g in dd.groupby("vung")})
    vung_id = {v: i for i, v in enumerate(sorted(S["THEO_VUNG"]))}
    M = torch.zeros(len(vung_id), n + 1, dtype=torch.bool)
    for v, ma in S["THEO_VUNG"].items():
        M[vung_id[v], ma] = True
    M = M.to(THIET_BI)
    PHU_NAC["v"] = tuple(x.to(THIET_BI) for x in thong_tin_phu(dd))
    lich_su, theo_nguoi = {}, {}
    for c in sorted(ds, key=lambda c: (c["t0"] if c["t0"] == c["t0"] else pd.Timestamp(0))):
        lich_su[(c["nguoi"], c["id"])] = list(theo_nguoi.get(c["nguoi"], []))
        theo_nguoi.setdefault(c["nguoi"], []).extend(c["diem"])
    lo = {k: Lo(mau_chuoi(tap[k], lich_su, S), n, vung_id) for k in "ABC"}
    ph = phan_oof(tap["A"])
    lo_f = [(Lo(mau_chuoi([c for c in tap["A"] if ph[c["nguoi"]] != f], lich_su, S), n, vung_id),
             Lo(mau_chuoi([c for c in tap["A"] if ph[c["nguoi"]] == f], lich_su, S), n, vung_id)) for f in range(5)]
    print(f"mau: A {len(lo['A'])} | B {len(lo['B'])} | C {len(lo['C'])} | thiet bi {THIET_BI} ({time.time() - t0:.0f}s)",
          flush=True)
    # ---------------- 1. luoi tren B (seed 0)
    rows = []
    for vals in itertools.product(*luoi.values()):
        ch = dict(zip(luoi, vals))
        t = time.time()
        _, ep, nb, _ = train(lo["A"], lo["B"], M, n, ch, 0)
        rows.append(dict(**ch, epoch_tot=ep, NDCG10_B=round(float(nb), 4), giay=round(time.time() - t, 1)))
        print(f"  {ch}: B {nb:.4f} (epoch {ep}, {time.time() - t:.0f}s)", flush=True)
    L = pd.DataFrame(rows).sort_values("NDCG10_B", ascending=False)
    L.to_csv(os.path.join(OUT, "luoi_B.csv"), index=False, encoding="utf-8-sig")
    L["ten"] = L.kieu + "_" + L.thong_tin
    tot = {ten: {k: (v.item() if hasattr(v, "item") else v) for k, v in L[L.ten == ten].iloc[0][list(luoi)].items()}
           for ten in L.ten.unique()}
    kieu_lai = L.iloc[0].ten                                    # mo hinh tot nhat tren B -> lam dac trung cho LightGBM
    # ---------------- 2. cau hinh tot nhat x seed: diem B, C; 3. out-of-fold tren A cho mo hinh tot nhat
    luu = dict(y_A=np.concatenate([lo_f[f][1].y for f in range(5)]), g_A=np.concatenate([lo_f[f][1].g for f in range(5)]),
               y_B=lo["B"].y, g_B=np.array(lo["B"].g), y_C=lo["C"].y, g_C=np.array(lo["C"].g))
    thong_tin = dict(cau_hinh_tot=tot, kieu_lam_dac_trung=kieu_lai, co_dinh=CO_DINH, do_dai=DO_DAI, seeds=seeds,
                     thiet_bi=THIET_BI, torch=torch.__version__, epoch={}, NDCG10_B={})
    for kieu, ch in tot.items():
        for s in seeds:
            t = time.time()
            mh, ep, nb, duong = train(lo["A"], lo["B"], M, n, ch, s)
            luu[f"{kieu}_B_s{s}"], luu[f"{kieu}_C_s{s}"] = cham(mh, lo["B"], M), cham(mh, lo["C"], M)
            thong_tin["epoch"][f"{kieu}_s{s}"], thong_tin["NDCG10_B"][f"{kieu}_s{s}"] = ep, round(float(nb), 4)
            print(f"  {kieu} seed {s}: B {nb:.4f} C {ndcg(luu[f'{kieu}_C_s{s}'], lo['C']):.4f} "
                  f"(epoch {ep}, {time.time() - t:.0f}s)", flush=True)
            if kieu == kieu_lai:
                oof = []
                for f in range(5):
                    mf, _, _, _ = train(lo_f[f][0], None, M, n, ch, s, so_epoch=ep)
                    oof.append(cham(mf, lo_f[f][1], M))
                luu[f"{kieu}_Aoof_s{s}"] = np.concatenate(oof)
                print(f"    out-of-fold A xong ({time.time() - t:.0f}s)", flush=True)
    np.savez_compressed(os.path.join(OUT, "diem_tuan_tu.npz"), **luu)
    thong_tin["giay"] = round(time.time() - t0)
    json.dump(thong_tin, open(os.path.join(OUT, "cau_hinh.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1,
              default=str)
    print(f"XONG ({time.time() - t0:.0f}s) -> {OUT}")


if __name__ == "__main__":
    main()
