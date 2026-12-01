"""VONG 2 (bo tinh): cham tap test mot lan theo results_v3/tuan9_vong2_botinh/khai_bao_vong2.json.
File moi, KHONG sua v3_test_mot_lan.py (vong 1 giu nguyen). Khong dat PG_BOTINH: ten file doc tu khai bao.

  python v3_test_vong2.py thu    # chay DUNG code nay tren dev OOF (oof_cal); khong doc test
  python v3_test_vong2.py test   # cham test MOT LAN; tu choi neu ma bam file lech hoac da co ket qua

Khong huan luyen lai: du doan test (test_cal) da sinh luc huan luyen va chua cham. Chi ghi so lieu gop.
"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score

sys.path.insert(0, str(Path(__file__).resolve().parent))
from v3_base import load_base_v3, CACHE3, RES3, TAG, run_config  # noqa: E402
from v2_lib import Report, boot_idx, load_core, within_batch_auc, NBOOT, SEED  # noqa: E402

MODE = sys.argv[1] if len(sys.argv) > 1 else ""
assert MODE in ("thu", "test"), "dung: thu | test"
assert TAG == "_nghe10", "khong dat PG_BOTINH / PG_NGHE10=0: ten file da ghi trong khai bao"
OUT = RES3 / "tuan9_vong2_botinh"
LOCK = OUT / "khai_bao_vong2.json"
V1 = RES3 / "tuan6_test_mot_lan" / "chi_so.csv"
DONE = OUT / "BAO_CAO.md"


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()[:16]


L = json.loads(LOCK.read_text(encoding="utf-8"))
bad = [f for f, h in L["ma_bam_file"].items() if sha(CACHE3 / f) != h]
assert not bad, f"file du doan da thay doi sau khi khai bao: {bad}"
if MODE == "test":
    assert not DONE.exists(), "test vong 2 DA duoc cham - khong cham lai"
SHA_LOCK, SHA_SCRIPT = sha(LOCK), sha(__file__)

# mo hinh -> (file, khoa du doan khong co tien to oof_/test_). Phai trung voi muc "mo_hinh" cua khai bao.
SRC = {"C": ("run_baselines_v3_nghe10.npz", "C")}
for m in ("L0", "L2", "X0", "X2", "GAT", "B3b"):
    SRC[m] = ("run_baselines_v3_nghe10_botinh.npz", m)
SRC.update({"T2": ("run_T2_nghe10_botinh.npz", None), "PG": ("run_PG-noctx_nghe10.npz", None),
            "PG-shuffle": ("run_PG-shuffle-noctx_nghe10.npz", None)})
MODELS = list(L["mo_hinh"])
assert MODELS == list(SRC), "danh sach mo hinh lech khai bao"
for m, (f, _) in SRC.items():
    assert L["mo_hinh"][m].startswith(f), f"{m}: file lech khai bao"
PAIRS = [(d["a"], d["b"], d["nhom"], d["chi_so"]) for d in L["so_sanh_ghep_cap"]]

B = load_base_v3(); core = load_core()
y, hi, uid, batch = B["y"], B["has_img"], np.asarray(B["uid"]), np.asarray(B["batch"])
ROWS = B["test"] if MODE == "test" else B["dev"]
g57 = ((core.bnn == 1) & (core.y == 0) & core.has_img).to_numpy()
KEY = "test_cal" if MODE == "test" else "oof_cal"


def pred(m):
    f, k = SRC[m]
    Z = np.load(CACHE3 / f, allow_pickle=False)
    p = np.asarray(Z[f"{KEY}_{k}" if k else KEY], float).copy(); p[~ROWS] = np.nan
    return p


P = {m: pred(m) for m in MODELS}
GRP = {"có ảnh": ROWS & hi, "không ảnh": ROWS & ~hi, "toàn bộ": ROWS}


def allm(yy, pp, bb):
    return dict(roc_auc=roc_auc_score(yy, pp), auc_trong_lo=within_batch_auc(yy, pp, bb) if bb is not None else np.nan,
                pr_auc=average_precision_score(yy, pp), brier=brier_score_loss(yy, pp))


def boot_all(yy, pp, bb, uu):
    base = allm(yy, pp, bb); rng = np.random.default_rng(SEED); V = []
    for _ in range(NBOOT):
        i = boot_idx(uu, rng)
        if len(np.unique(yy[i])) < 2: continue
        V.append(allm(yy[i], pp[i], bb[i] if bb is not None else None))
    V = pd.DataFrame(V)
    return {k: (v, *np.nanpercentile(V[k], [2.5, 97.5])) if np.isfinite(v) else (np.nan, np.nan, np.nan) for k, v in base.items()}


def mtable(excl=None):
    rows = []
    for m in MODELS:
        for g, msk in GRP.items():
            k = msk & np.isfinite(P[m])
            if excl is not None: k &= ~excl
            if g == "toàn bộ" and not (k == msk).all(): continue      # mo hinh chi co mot nhom
            if k.sum() < 20 or len(np.unique(y[k])) < 2: continue
            r = boot_all(y[k], P[m][k], batch[k] if g == "có ảnh" else None, uid[k])
            row = dict(mo_hinh=m, nhom=g, n=int(k.sum()), ti_le_benh=float(y[k].mean()), brier_nen=float(y[k].mean() * (1 - y[k].mean())))
            for kk, (v, lo, up) in r.items():
                row[kk] = v; row[kk + "_ktc"] = "" if not np.isfinite(v) else f"[{lo:.3f}–{up:.3f}]"
            rows.append(row)
    return pd.DataFrame(rows)


def paired(a, b, g, cs):
    k = GRP[g] & np.isfinite(P[a]) & np.isfinite(P[b]); yy, A, Bb, bb = y[k], P[a][k], P[b][k], batch[k]
    f = (lambda i: within_batch_auc(yy[i], A[i], bb[i]) - within_batch_auc(yy[i], Bb[i], bb[i])) if cs == "AUC trong lô" else \
        (lambda i: roc_auc_score(yy[i], A[i]) - roc_auc_score(yy[i], Bb[i]))
    d = f(np.arange(k.sum())); rng = np.random.default_rng(SEED); v = []
    for _ in range(NBOOT):
        i = boot_idx(uid[k], rng)
        if len(np.unique(yy[i])) < 2: continue
        v.append(f(i))
    v = np.array([x for x in v if np.isfinite(x)]); lo, up = np.percentile(v, [2.5, 97.5])
    return dict(so_sanh=f"{a} − {b}", nhom=g, chi_so=cs, n=int(k.sum()), delta=d, ktc=f"[{lo:+.3f}; {up:+.3f}]",
                ti_le_boot_a_hon=float((v > 0).mean()))


T = mtable(); D = pd.DataFrame([paired(*p) for p in PAIRS]); S = mtable(excl=g57); S = S[S.nhom == "có ảnh"]
D.insert(0, "ma", [d.get("ghi_chu", "").split(" ")[0] for d in L["so_sanh_ghep_cap"]])

# vong 1 vs vong 2: chi khi cham test (so vong 1 la so TEST, doc tu CSV, khong tinh lai)
CMP = None
if MODE == "test":
    v1 = pd.read_csv(V1, encoding="utf-8-sig")[["mo_hinh", "nhom", "roc_auc", "auc_trong_lo"]]
    CMP = T[["mo_hinh", "nhom", "n", "roc_auc", "auc_trong_lo"]].merge(v1, on=["mo_hinh", "nhom"], how="left", suffixes=("_v2", "_v1"))
    CMP["d_roc_auc"] = CMP.roc_auc_v2 - CMP.roc_auc_v1; CMP["d_auc_trong_lo"] = CMP.auc_trong_lo_v2 - CMP.auc_trong_lo_v1
    CMP = CMP[["mo_hinh", "nhom", "n", "roc_auc_v1", "roc_auc_v2", "d_roc_auc", "auc_trong_lo_v1", "auc_trong_lo_v2", "d_auc_trong_lo"]]

TEN = "tuan9_vong2_botinh" if MODE == "test" else "tuan9_vong2_botinh/thu_tren_dev_OOF"
R = Report(TEN, "Vòng 2 (bỏ tỉnh) — chấm tập test một lần" if MODE == "test" else "Vòng 2 — chạy thử script chấm trên dev OOF (không phải test)")
R.text(f"Khai báo: `{LOCK.name}` (sha256 {SHA_LOCK}), script `{Path(__file__).name}` (sha256 {SHA_SCRIPT}). "
       "Vòng 2: bỏ tỉnh khỏi mọi mô hình dùng lâm sàng; PG = PG-noctx, PG-shuffle = PG-shuffle-noctx, C giữ vòng 1. "
       "**Test vòng 1 đã được xem trước khi quyết định vòng 2** — vòng 2 không phải đánh giá độc lập hoàn toàn. "
       f"{'Tập test' if MODE == 'test' else 'Dev, dự đoán out-of-fold'}: {int(ROWS.sum())} lượt "
       f"({int((ROWS & hi).sum())} có ảnh, {int((ROWS & ~hi).sum())} không ảnh). KTC 95% bootstrap {NBOOT} lần theo người.")
NOTE = ("*`roc_auc` (ROC-AUC gộp): xác suất mô hình chấm một ca bệnh cao hơn một ca không bệnh, 0,5 = đoán bừa. "
        "`auc_trong_lo`: AUC tính riêng từng lô chụp rồi trung bình theo cỡ lô; loại phần mô hình 'nhận ra lô' thay vì nhận ra bệnh. "
        "`pr_auc`: độ chính xác trung bình khi bắt ca bệnh, so với `ti_le_benh`. `brier`: sai số bình phương của xác suất, "
        "càng thấp càng tốt, so với `brier_nen` (luôn đoán tỉ lệ nền).*")
R.table(T, "chi_so", "Chỉ số theo mô hình và nhóm", note=NOTE)
R.table(D, "so_sanh_ghep_cap", "So sánh ghép cặp (Δ = a − b, cùng lượt khám)",
        note="*H1a, H1b, H3a, H3b như vòng 1; H2 (PG − PG-shuffle) mới ở vòng 2. "
             "`ti_le_boot_a_hon` là tỉ lệ lần bootstrap a hơn b, không phải p-value.*")
R.table(S, "do_nhay_bo_g57", "Phân tích độ nhạy: bỏ các lượt bnn=Có nhưng ketqua=2 (nhóm có ảnh)")
if CMP is not None:
    R.table(CMP, "vong1_vs_vong2", "Test vòng 1 (có tỉnh) đặt cạnh vòng 2 (bỏ tỉnh)",
            note="*Chỉ mô tả, không kiểm định. Vòng 1 đọc từ `tuan6_test_mot_lan/chi_so.csv`; PG vòng 1 = PG có tỉnh; "
                 "PG-shuffle không có ở vòng 1.*")
R.save()
run_config(R.d.relative_to(RES3).as_posix() + "/bao_cao", __file__, data=[LOCK] + [CACHE3 / f for f in L["ma_bam_file"]],
           che_do=MODE, sha_khai_bao=SHA_LOCK, sha_script=SHA_SCRIPT)
print(f"da ghi {R.d / 'BAO_CAO.md'} | g57 trong nhom: {int((g57 & ROWS).sum())}")
