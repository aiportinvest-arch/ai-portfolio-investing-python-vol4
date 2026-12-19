"""31장 그림: 세 계좌의 산수(ch31_try.py 함수)와 엔진 대조(ch31_real_out.txt 의 값)."""
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ch31_try as T  # noqa: E402
import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager  # noqa: E402

FIGS = os.path.join(HERE, "..", "figs")
FD = os.environ.get("FONT_DIR", "")          # NotoSansKR-400/700.ttf 가 있는 폴더
for w in ("400", "700"):
    if os.path.isfile(os.path.join(FD, f"NotoSansKR-{w}.ttf")):
        font_manager.fontManager.addfont(os.path.join(FD, f"NotoSansKR-{w}.ttf"))
plt.rcParams.update({"font.family": "Noto Sans KR", "font.size": 11, "axes.titlesize": 13.5,
                     "axes.titleweight": "bold", "axes.unicode_minus": False, "figure.dpi": 200})
BLUE, GRAY, RED, GREEN, OCHRE = "#1f4e9c", "#6b7280", "#c0392b", "#2e8b57", "#b8860b"

# 그림 1: 두 배와 반
labs = ["전통형\n(인출 22%)", "로스형", "과세\n(이익 15%)", "과세\n+손실 공제"]
dbl = [T.traditional(2), T.roth(2), T.taxable(2), T.taxable(2, loss_credit=True)]
hlf = [T.traditional(0.5), T.roth(0.5), T.taxable(0.5), T.taxable(0.5, loss_credit=True)]
fig, axs = plt.subplots(1, 2, figsize=(6.4, 3.6))
for ax, v, tt in ((axs[0], dbl, "조각이 두 배"), (axs[1], hlf, "조각이 반")):
    bars = ax.bar(range(4), v, color=[BLUE, GREEN, OCHRE, GRAY])
    for b, x in zip(bars, v):
        ax.text(b.get_x() + b.get_width() / 2, x + max(v) * 0.02, f"{x:.2f}".rstrip("0").rstrip("."),
                ha="center", fontsize=8.5)
    ax.set_xticks(range(4)); ax.set_xticklabels(labs, fontsize=7.5)
    ax.set_title(tt, fontsize=11.5); ax.set_ylim(0, max(v) * 1.15)
    ax.spines[["top", "right"]].set_visible(False)
axs[0].set_ylabel("세후 쓸 수 있는 금액(세전 급여 100 기준)")
fig.suptitle("같은 세전 100이 세 계좌에서 남기는 돈", fontsize=13.5, fontweight="bold")
fig.tight_layout(); fig.savefig(os.path.join(FIGS, "ch31_1.png")); plt.close(fig)

# 그림 2: 배수에 따른 차이
gs = [0.25 + 0.05 * i for i in range(56)]
fig, ax = plt.subplots(figsize=(6.4, 3.8))
ax.plot(gs, [T.roth(g) - T.roth(g) for g in gs], color=GREEN, label="로스형(기준 0)")
ax.plot(gs, [T.taxable(g) - T.roth(g) for g in gs], color=OCHRE, label="과세(손실 공제 없음)")
ax.plot(gs, [T.taxable(g, loss_credit=True) - T.roth(g) for g in gs], color=GRAY, ls="--",
        label="과세(손실 15% 공제)")
for t, c in ((0.12, BLUE), (0.32, RED)):
    ax.plot(gs, [T.traditional(g, t) - T.roth(g) for g in gs], color=c, label=f"전통형(인출 {t:.0%})")
ax.axvline(1, color=GRAY, lw=0.7)
ax.set_xlabel("조각의 배수 g (1 = 그대로)"); ax.set_ylabel("로스형 대비 차이")
ax.set_title("어느 계좌가 나은가는 배수와 세율에 달렸다")
ax.legend(frameon=False, fontsize=8); ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout(); fig.savefig(os.path.join(FIGS, "ch31_2.png")); plt.close(fig)

# 그림 3: 엔진 대조(ch31_real_out.txt 를 읽는다)
txt = open(os.path.join(HERE, "ch31_real_out.txt"), encoding="utf-8").read()
blocks = txt.split("비트코인 ")[1:]
names = ["전통형, 인출 0%", "전통형, 인출 12%", "전통형, 인출 22%", "전통형, 인출 32%", "로스형"]
vals = []
for b in blocks:
    vals.append([float(x) for x in re.findall(r"\s([\d.]+)%\s+[\d.]+\n", b)][:5])
fig, ax = plt.subplots(figsize=(6.4, 3.6))
x = range(5)
ax.bar([i - 0.2 for i in x], vals[0], 0.4, color=GRAY, label="비트코인 0%")
ax.bar([i + 0.2 for i in x], vals[1], 0.4, color=BLUE, label="비트코인 5%")
for i in x:
    ax.text(i - 0.2, vals[0][i] + 0.6, f"{vals[0][i]:.1f}", ha="center", fontsize=7.5, color=GRAY)
    ax.text(i + 0.2, vals[1][i] + 0.6, f"{vals[1][i]:.1f}", ha="center", fontsize=7.5, color=BLUE)
ax.set_xticks(list(x)); ax.set_xticklabels([n.replace(", ", "\n") for n in names], fontsize=8)
ax.set_ylabel("부족이 있는 삶의 비중(%)"); ax.set_xlabel("계좌와 인출 세율")
ax.set_title("엔진으로 본 전통형과 로스형(E 수준, 2만 개 삶)")
ax.legend(frameon=False, fontsize=9); ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout(); fig.savefig(os.path.join(FIGS, "ch31_3.png")); plt.close(fig)
print("그림 3장 저장: ch31_1.png ch31_2.png ch31_3.png", vals)
