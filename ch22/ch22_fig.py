"""22장 그림: (1) 출생연도별 RMD 시작 나이와 나이별 RMD 비율, (2) ch22_real_out.txt 의 94세 총자산(규칙 없음·있음)."""
import re
from pathlib import Path

import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm

FONT = Path(os.environ.get("FONT_DIR", "fonts_static"))   # NotoSansKR-400/700.ttf 가 있는 폴더
for w in ("400", "700"):
    if (FONT / f"NotoSansKR-{w}.ttf").exists():
        fm.fontManager.addfont(str(FONT / f"NotoSansKR-{w}.ttf"))
plt.rcParams.update({"font.family": "Noto Sans KR", "font.size": 11, "axes.titlesize": 13.5, "axes.titleweight": "bold",
                     "axes.unicode_minus": False, "savefig.dpi": 200})
BLUE, GRAY, RED, GREEN, OCHRE = "#1f4e9c", "#6b7280", "#c0392b", "#2e8b57", "#b8860b"
HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "figs"
ULT = {72: 27.4, 73: 26.5, 74: 25.5, 75: 24.6, 76: 23.7, 77: 22.9, 78: 22.0, 79: 21.1, 80: 20.2, 81: 19.4, 82: 18.5, 83: 17.7, 84: 16.8, 85: 16.0, 86: 15.2, 87: 14.4, 88: 13.7, 89: 12.9, 90: 12.2,
       91: 11.5, 92: 10.8, 93: 10.1, 94: 9.5, 95: 8.9, 96: 8.4, 97: 7.8, 98: 7.3, 99: 6.8, 100: 6.4}

fig, (a1, a2) = plt.subplots(1, 2, figsize=(6.4, 3.4))
yrs = list(range(1948, 1967))
age = [72 if b <= 1950 else 73 if b <= 1959 else 75 for b in yrs]
a1.step(yrs, age, where="mid", color=BLUE, lw=2)
a1.scatter([1959], [73], color=RED, zorder=3); a1.text(1948.3, 74.35, "1959년생: 두 조건이 겹침", color=RED, fontsize=8.2)
a1.axvline(1961, color=GRAY, ls=":", lw=1); a1.text(1961.3, 72.2, "모형의\n저축자", fontsize=8.2, color=GRAY)
a1.set_ylim(71.5, 75.8); a1.set_xlabel("출생연도"); a1.set_ylabel("시작 나이")
a1.set_title("필수 인출 시작 나이", fontsize=11.5)
ages = list(range(72, 101))
a2.plot(ages, [100 / ULT[a] for a in ages], color=BLUE, lw=2, label="RMD = 잔액 ÷ 제수")
a2.axhline(4, color=OCHRE, ls="--", lw=1.4, label="4%")
a2.plot(ages[:21], [100 / (95 - a) for a in ages[:21]], color=GRAY, ls=":", lw=1.4, label="잔액 ÷ (95 − 나이)")
a2.set_ylim(0, 16); a2.set_xlabel("나이"); a2.set_ylabel("잔액 대비(%)")
a2.set_title("나이별 RMD 비율", fontsize=11.5); a2.legend(fontsize=7.8, frameon=False, loc="upper left")
fig.suptitle("그림 22-1 RMD의 시작 나이와 크기", fontsize=13.5, fontweight="bold")
fig.tight_layout(); fig.savefig(OUT / "ch22_1.png"); plt.close(fig)

# ---------------------------------------------------------------- 그림 22-2: 실제 경로 결과(이 판의 실행)
rows = []
for line in (HERE / "ch22_real_out.txt").read_text(encoding="utf-8").splitlines():
    m = re.match(r"([EH]), (w\d+)\s*, (t\d+)\s+([\d.]+)%\s+([\d.]+)\s+([\d.]+)%\s+([\d.]+) /\s+([\d.]+)", line)
    if m:
        rows.append((f"{m.group(1)} {m.group(2)[1:]}% {m.group(3)[1:]}%", float(m.group(4)), float(m.group(7)), float(m.group(8))))
fig, ax = plt.subplots(figsize=(6.4, 3.4))
x = range(len(rows))
ax.bar([i - 0.2 for i in x], [r[2] for r in rows], width=0.4, color=GRAY, label="규칙 없음")
ax.bar([i + 0.2 for i in x], [r[3] for r in rows], width=0.4, color=BLUE, label="RMD 규칙 있음")
for i, r in enumerate(rows):
    if r[2] - r[3] > 0.5:
        ax.text(i + 0.2, r[3] + 8, f"−{r[2] - r[3]:.0f}", ha="center", fontsize=8.4, color=RED)
ax.set_xticks(list(x)); ax.set_xticklabels([r[0] for r in rows], fontsize=8.2, rotation=30)
ax.set_ylabel("94세 총자산 중앙값\n(납입액 몇 년치)"); ax.set_xlabel("수익 수준(E 주식만큼, H 역사), 비트코인 비중, 인출 세율")
ax.set_title("그림 22-5 RMD 가 94세 자산에 하는 일(2만 명)"); ax.legend(fontsize=8.5, frameon=False)
fig.tight_layout(); fig.savefig(OUT / "ch22_2.png"); plt.close(fig)
print("saved", len(rows))
