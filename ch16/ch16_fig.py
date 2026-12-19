"""16장 그림: figs/ch16_1.png(월 자기상관과 구간), ch16_2.png(walk-forward 결정마다의 최소분산 비중).

환경 변수 DIGITAL_ROOT(book8_digital_asset). 저장 결과와 자료를 읽기만 하고 그림은 ../figs 에 쓴다.
글꼴 폴더는 KR_FONT_DIR(NotoSansKR-400.ttf·-700.ttf)로 줄 수 있다.
"""

import json
import os
import sys
import tempfile

sys.dont_write_bytecode = True
os.environ.setdefault("NUMBA_CACHE_DIR", os.path.join(tempfile.gettempdir(), "vol04_numba"))
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
ENGINE = os.path.join(ROOT_ENV or "", "engine8")
if not ROOT_ENV or not os.path.isfile(os.path.join(ENGINE, "v8.py")):
    print("환경 변수 DIGITAL_ROOT(book8_digital_asset 폴더)가 없습니다."
          " 원본 엔진이 없으면 out/ 의 출력을 읽으세요.")
    sys.exit(0)
sys.path.insert(0, ENGINE)

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib import font_manager as fm  # noqa: E402
import v8  # noqa: E402

FONT_DIR = os.environ.get("KR_FONT_DIR", "")
for w in ("400", "700"):
    f = os.path.join(FONT_DIR, "NotoSansKR-" + w + ".ttf")
    if os.path.isfile(f):
        fm.fontManager.addfont(f)
plt.rcParams.update({"font.family": "Noto Sans KR", "font.size": 11, "axes.titlesize": 13.5,
                     "axes.titleweight": "bold", "axes.unicode_minus": False,
                     "savefig.dpi": 200})
BLUE, GRAY, RED, GREEN, OCHRE = "#1f4e9c", "#6b7280", "#c0392b", "#2e8b57", "#b8860b"
FIGS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "figs")
SAVED = os.path.join(ROOT_ENV, "results8", "main_v")


def fig1():
    names = [("BTC-ret", "비트코인\n수익"), ("BTC-abs", "비트코인\n절댓값"),
             ("ETH-ret", "이더\n수익"), ("ETH-abs", "이더\n절댓값")]
    fig, ax = plt.subplots(figsize=(6.4, 3.4))
    ax.axhspan(-0.10, 0.10, color=GRAY, alpha=0.15, lw=0)
    ax.axhline(0, color=GRAY, lw=0.8)
    for i, (k, lab) in enumerate(names):
        with open(os.path.join(SAVED, "V4", k + ".json"), encoding="utf-8") as f:
            r = json.load(f)
        ax.plot([i, i], [r["lo"], r["hi"]], color=GRAY, lw=2.4)
        ax.plot(i, r["d"], "o", color=GRAY, ms=6)
        ax.text(i + 0.08, r["d"], f"{r['d']:+.2f}", va="center", fontsize=9)
    ax.set_xticks(range(4))
    ax.set_xticklabels([x[1] for x in names])
    ax.text(-0.45, -0.095, "잣대 ±0.10", color=GRAY, fontsize=9, ha="left", va="bottom")
    ax.set_xlim(-0.5, 3.5)
    ax.set_title("월 수익과 그 크기의 1차 자기상관")
    ax.set_ylabel("자기상관")
    ax.set_xlabel("자산과 측정치(모두 잣대 이상 입증 안 됨)")
    fig.tight_layout()
    fig.savefig(os.path.join(FIGS, "ch16_1.png"))
    plt.close(fig)


def fig2():
    X, cal = v8.sample("BTC")
    cols = ["US_EQ", "US_BOND", "TBILL", "BTC"]
    ix = v8.panel().loc["2014-09":"2026-06", cols].dropna().index
    ts = [t for t in range(v8.TRAIN, len(X)) if t == v8.TRAIN or cal[t] == 0]
    raw = np.array([v8.mv_weight(X[t - v8.TRAIN:t]) for t in ts]) * 100
    pick = np.clip(raw, 0, 15)
    lab = [f"{ix[t]:%Y-%m}" for t in ts]
    fig, ax = plt.subplots(figsize=(6.4, 3.6))
    xs = np.arange(len(ts))
    ax.bar(xs, raw, color=[OCHRE if v < 0 else GRAY for v in raw], width=0.6,
           label="창의 최소분산 비중")
    ax.plot(xs, pick, "s", color=BLUE, ms=5, label="고른 비중(0~15%로 자름)")
    ax.axhline(5, color=GREEN, lw=1.2, ls="--", label="고정 5% 규칙(F5)")
    ax.axhline(0, color=GRAY, lw=0.8)
    ax.set_xticks(xs)
    ax.set_xticklabels(lab, rotation=45, ha="right", fontsize=9)
    ax.set_ylim(-9, 6.5)
    ax.set_title("walk-forward 결정마다의 비트코인 비중")
    ax.set_ylabel("비중(%)")
    ax.set_xlabel("결정한 달(직전 36개월 창)")
    ax.legend(loc="lower left", fontsize=8.5, frameon=False)
    fig.tight_layout()
    fig.savefig(os.path.join(FIGS, "ch16_2.png"))
    plt.close(fig)


if __name__ == "__main__":
    fig1()
    fig2()
    print("ok")
