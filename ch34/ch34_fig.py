"""34장 그림: 안정 소득 몫과 부족이 있는 삶의 비중. ch34_sens.py 가 남긴 _work/ch34/sens.json 을 읽는다."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

import os  # noqa: E402
FONTS = os.environ.get("NOTO_DIR", "")      # NotoSansKR-400/700.ttf 가 있는 폴더
for f in ("NotoSansKR-400.ttf", "NotoSansKR-700.ttf"):
    if FONTS and os.path.isfile(os.path.join(FONTS, f)):
        font_manager.fontManager.addfont(os.path.join(FONTS, f))
plt.rcParams.update({"font.family": "Noto Sans KR", "font.size": 11, "axes.titlesize": 13.5, "axes.titleweight": "bold",
                     "axes.unicode_minus": False, "savefig.dpi": 200})
BLUE, GRAY, RED, GREEN, OCHRE = "#1f4e9c", "#6b7280", "#c0392b", "#2e8b57", "#b8860b"
HERE = Path(__file__).resolve().parent
res = json.loads((HERE.parent / "_work" / "ch34" / "sens.json").read_text(encoding="utf-8"))["res"]

fig, axes = plt.subplots(1, 2, figsize=(6.4, 3.6), sharey=True)
lines = [("A_equal_w0", "비트코인 없음", GRAY, "-"), ("A_below_w5", "5%, 주식보다 덜 벎", RED, "-"),
         ("A_equal_w5", "5%, 주식만큼 벎", OCHRE, "-"), ("A_history_w5", "5%, 역사 그대로", BLUE, "-")]
for ax, e, ttl in ((axes[0], "A", "실험 A: 적립 30년 + 인출 30년"), (axes[1], "B", "실험 B: 같은 은퇴 자산 80")):
    for key, lab, col, ls in lines:
        row = res[key.replace("A_", e + "_")]
        ax.plot([x["I"] * 100 for x in row], [x["p_short"] * 100 for x in row], ls, marker="o", ms=3.5, color=col, label=lab)
    ax.set_title(ttl, fontsize=10.5)
    ax.set_xlabel("안정 소득이 대는 생활비 몫(%)")
    ax.spines[["top", "right"]].set_visible(False)
    for x in (50, 80):
        ax.axvline(x, color=GRAY, lw=0.8, ls=":")
axes[0].set_ylabel("부족이 있는 삶(%)")
axes[1].legend(frameon=False, fontsize=8.5)
fig.suptitle("안정 소득 몫과 생활비가 모자란 삶(세금 22%, 고정 인출)", fontsize=13.5, fontweight="bold")
fig.tight_layout()
fig.savefig(HERE.parent / "figs" / "ch34_1.png"); plt.close(fig)
print("saved ch34_1.png")
