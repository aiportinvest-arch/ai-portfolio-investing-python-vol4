"""35장 그림: (1) 원화 - 달러 위험 배수 차이와 동시 구간, (2) 환율 변화의 성질별 차이.

저장된 결과(ke.KE2)와 원본 ke8 함수를 읽기만 한다. DIGITAL_ROOT, 글꼴 폴더 NOTO_DIR.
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
os.environ.setdefault("NUMBA_CACHE_DIR", str(HERE.parent / "_work" / "ch35" / "numba_cache"))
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

ke = json.loads((DR / "writing" / "values" / "results_values_plus.json")
                .read_text(encoding="utf-8"))["ke"]["KE2"]
tags = [K.wtag(w).replace(".", "p") for w in K.W8]
xs = np.arange(len(tags))
lab = [f"{w * 100:g}" for w in K.W8]

X = K.panel2().to_numpy(float)
f = X[:, 3]


def dfor(fx):
    Y = X.copy()
    Y[:, 3] = fx
    return K.rm_diff(Y)


rs = np.random.default_rng(7)
perm = np.mean([dfor(f[rs.permutation(len(f))]) for _ in range(200)], axis=0)

fig, ax = plt.subplots(1, 2, figsize=(6.4, 3.5), sharey=True)
ax[0].axhspan(-0.5, 0.5, color=GRAY, alpha=0.18, lw=0)
for i, t in enumerate(tags):
    r = ke[t]
    ax[0].plot([i, i], [r["lo"], r["hi"]], color=BLUE, lw=2)
    ax[0].plot(i, r["d"], "o", color=BLUE, ms=4)
ax[0].axhline(0, color=GRAY, lw=0.8)
ax[0].set_title("저장 결과와 동시 구간", fontsize=10.5)
ax[0].set_ylabel("원화 − 달러 위험 배수")
ax[1].axhspan(-0.5, 0.5, color=GRAY, alpha=0.18, lw=0)
ax[1].plot(xs, dfor(f), "o-", color=BLUE, ms=3.5, label="실제 환율 변화")
ax[1].plot(xs, perm, "s--", color=OCHRE, ms=3.5, label="순서 섞음(상관 제거)")
ax[1].plot(xs, dfor(2 * f), "^:", color=RED, ms=3.5, label="환율 변화 2배")
ax[1].axhline(0, color=GRAY, lw=0.8)
ax[1].set_title("환율 변화의 성질을 바꾸면", fontsize=10.5)
ax[1].legend(frameon=False, fontsize=8)
for a in ax:
    a.set_xticks(xs)
    a.set_xticklabels(lab, fontsize=8.5)
    a.set_xlabel("비트코인 비중(%)")
    a.spines[["top", "right"]].set_visible(False)
fig.suptitle("원화로 센 위험 배수 − 달러로 센 위험 배수", fontsize=13.5, fontweight="bold")
fig.tight_layout()
fig.savefig(HERE.parent / "figs" / "ch35_1.png")
print("saved ch35_1.png")
