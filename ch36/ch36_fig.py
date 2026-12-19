"""36장 그림: (1) 현지 통화 - 달러 연 변동성 차이와 동시 구간, (2) 환율 변화 배수별 점추정.

저장된 결과(ke.KE1)와 원본 ke8 함수를 읽기만 한다. DIGITAL_ROOT, 글꼴 폴더 NOTO_DIR.
"""
import json
import os
import sys
from pathlib import Path

sys.dont_write_bytecode = True
DR = Path(os.environ.get("DIGITAL_ROOT", "_없음_"))
if not (DR / "engine8" / "ke8.py").is_file():
    print("원본 엔진이 없으면 out/ 의 출력을 읽으세요.")
    sys.exit(0)
HERE = Path(__file__).resolve().parent
os.environ.setdefault("NUMBA_CACHE_DIR", str(HERE.parent / "_work" / "ch36" / "numba_cache"))
sys.path.insert(0, str(DR / "engine8"))
import numpy as np  # noqa: E402
import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager  # noqa: E402
import ke8 as K  # noqa: E402

FONTS = os.environ.get("NOTO_DIR", "")
for fn in ("NotoSansKR-400.ttf", "NotoSansKR-700.ttf"):
    if FONTS and os.path.isfile(os.path.join(FONTS, fn)):
        font_manager.fontManager.addfont(os.path.join(FONTS, fn))
plt.rcParams.update({"font.family": "Noto Sans KR", "font.size": 11,
                     "axes.titlesize": 13.5, "axes.titleweight": "bold",
                     "axes.unicode_minus": False, "savefig.dpi": 200})
BLUE, GRAY, RED, GREEN, OCHRE = "#1f4e9c", "#6b7280", "#c0392b", "#2e8b57", "#b8860b"
NAMES = {"KRW": "원", "JPY": "엔", "TWD": "대만달러", "SGD": "싱가포르달러"}

ke = json.loads((DR / "writing" / "values" / "results_values_plus.json")
                .read_text(encoding="utf-8"))["ke"]["KE1"]
X = K.panel1().to_numpy(float)

fig, ax = plt.subplots(1, 2, figsize=(6.4, 3.5))
ax[0].axhspan(-2, 2, color=GRAY, alpha=0.18, lw=0)
for i, cur in enumerate(K.CUR):
    r = ke[cur]
    ax[0].plot([i, i], [r["lo"] * 100, r["hi"] * 100], color=BLUE, lw=2)
    ax[0].plot(i, r["d"] * 100, "o", color=BLUE, ms=4)
ax[0].axhline(0, color=GRAY, lw=0.8)
ax[0].set_xticks(range(4))
ax[0].set_xticklabels([NAMES[c] for c in K.CUR], fontsize=8.5)
ax[0].set_title("저장 결과와 동시 구간", fontsize=10.5)
ax[0].set_ylabel("현지 − 달러 연 변동성(%포인트)")
ax[0].set_xlabel("현지 통화")
ks = [0, 1, 2, 4, 8]
cols = [BLUE, RED, GREEN, OCHRE]
ax[1].axhspan(-2, 2, color=GRAY, alpha=0.18, lw=0)
for i, cur in enumerate(K.CUR):
    ys = []
    for k in ks:
        Y = X.copy()
        Y[:, 1:] = k * X[:, 1:]
        ys.append(K.vol_diff(Y)[i] * 100)
    ax[1].plot(ks, ys, "o-", color=cols[i], ms=3.5, label=NAMES[cur])
ax[1].set_xticks(ks)
ax[1].set_xlabel("환율 변화 배수(1 = 실제)")
ax[1].set_title("환율 변동을 키우면(점추정)", fontsize=10.5)
ax[1].legend(frameon=False, fontsize=8)
for a in ax:
    a.spines[["top", "right"]].set_visible(False)
fig.suptitle("현지 통화로 잰 비트코인 변동성 − 달러 기준", fontsize=13.5, fontweight="bold")
fig.tight_layout()
fig.savefig(HERE.parent / "figs" / "ch36_1.png")
print("saved ch36_1.png")
