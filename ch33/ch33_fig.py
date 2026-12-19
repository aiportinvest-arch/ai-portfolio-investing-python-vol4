"""33장 그림: (1) 장별 칸 수와 판정 수, (2) 잣대 배수에 따른 판정 수. 저장된 결과를 읽기만 한다(DIGITAL_ROOT)."""
import json
import os
import sys
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

sys.dont_write_bytecode = True
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV or not Path(ROOT_ENV).is_dir():
    print("환경 변수 DIGITAL_ROOT 에 book8_digital_asset 폴더를 지정하세요.")
    sys.exit(0)
DR = Path(ROOT_ENV)
sys.path.insert(0, str(DR.parent / "book8_web"))
import build_digitallab_data as BD  # noqa: E402

import os  # noqa: E402
FONTS = os.environ.get("NOTO_DIR", "")      # NotoSansKR-400/700.ttf 가 있는 폴더
for f in ("NotoSansKR-400.ttf", "NotoSansKR-700.ttf"):
    if FONTS and os.path.isfile(os.path.join(FONTS, f)):
        font_manager.fontManager.addfont(os.path.join(FONTS, f))
plt.rcParams.update({"font.family": "Noto Sans KR", "font.size": 11, "axes.titlesize": 13.5, "axes.titleweight": "bold",
                     "axes.unicode_minus": False, "savefig.dpi": 200})
BLUE, GRAY, RED, GREEN, OCHRE = "#1f4e9c", "#6b7280", "#c0392b", "#2e8b57", "#b8860b"
OUT = Path(__file__).resolve().parent.parent / "figs"

d = json.loads((DR / "writing" / "values" / "results_values_plus.json").read_text(encoding="utf-8"))
rows = []
for g, ch, row, cols in BD.GROUPS:
    if g.startswith("Q"):
        smp = d["r"][g]; first = smp[list(smp.keys())[0]]
        for k, r in first.items():
            rows.append((g, ch, r["lo"], r["hi"], r["sesoi"], first[k].get("final_label", r.get("label", 0))))
    else:
        src = d["v"][g] if g in ("V1", "V2", "V3", "V4", "V5") else d["c"][g]
        for k, r in src.items():
            rows.append((g, ch, r["lo"], r["hi"], r["sesoi"], r.get("label", 0)))

# (1) 장별
cells, ver = defaultdict(int), defaultdict(int)
for g, ch, lo, hi, se, lab in rows:
    cells[ch] += 1; ver[ch] += bool(lab)
chs = sorted(cells)
fig, ax = plt.subplots(figsize=(6.4, 3.8))
x = range(len(chs))
ax.bar(x, [cells[c] for c in chs], color="#d1d5db", label="비교한 칸")
ax.bar(x, [ver[c] for c in chs], color=BLUE, label="기본이 아닌 판정")
for i, c in enumerate(chs):
    ax.text(i, cells[c] + 2, f"{ver[c]}/{cells[c]}", ha="center", fontsize=8.5, color=GRAY)
ax.set_xticks(list(x)); ax.set_xticklabels([f"{c}장" for c in chs], fontsize=9)
ax.set_ylabel("칸 수"); ax.set_xlabel("책의 장(1부 2~13장, 보강 15~19장)")
ax.set_title("270칸의 장별 분포와 판정 32칸")
ax.legend(frameon=False, fontsize=9); ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout(); fig.savefig(OUT / "ch33_1.png"); plt.close(fig)

# (2) 잣대 배수
K = [0, 0.25, 0.5, 0.75, 0.9, 1.0, 1.1, 1.25, 1.5, 2.0, 2.5, 3.0]
tot = [sum(1 for r in rows if r[2] >= k * r[4] or r[3] <= -k * r[4]) for k in K]
v6 = [sum(1 for r in rows if r[0] == "V6" and (r[2] >= k * r[4] or r[3] <= -k * r[4])) for k in K]
ins = [sum(1 for r in rows if r[2] > -k * r[4] and r[3] < k * r[4]) for k in K]
fig, ax = plt.subplots(figsize=(6.4, 3.8))
ax.plot(K, tot, "-o", color=BLUE, label="판정 칸(전체)")
ax.plot(K, v6, "-s", color=OCHRE, label="그 가운데 17장 V6")
ax.plot(K, ins, "-^", color=GREEN, label="구간이 ±잣대 안에 통째로 든 칸")
ax.axvline(1.0, color=GRAY, ls="--", lw=1); ax.text(1.03, max(tot) * 0.92, "등록한 잣대(k=1)", color=GRAY, fontsize=9)
ax.set_xlabel("잣대에 곱한 배수 k"); ax.set_ylabel("칸 수")
ax.set_title("잣대를 바꾸면 판정 수는 어떻게 움직이나")
ax.legend(frameon=False, fontsize=9); ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout(); fig.savefig(OUT / "ch33_2.png"); plt.close(fig)
print("saved ch33_1.png ch33_2.png", tot[K.index(1.0)], v6[K.index(1.0)])
