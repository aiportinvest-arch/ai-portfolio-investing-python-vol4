"""32장 그림: 묶음별로 세 단추에 남는 줄 수(ch32_real_out.txt 의 1번 표를 읽는다)."""
import os
import re

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
FIGS = os.path.join(HERE, "..", "figs")
FD = os.environ.get("FONT_DIR", "")          # NotoSansKR-400/700.ttf 가 있는 폴더
for w in ("400", "700"):
    if os.path.isfile(os.path.join(FD, f"NotoSansKR-{w}.ttf")):
        font_manager.fontManager.addfont(os.path.join(FD, f"NotoSansKR-{w}.ttf"))
plt.rcParams.update({"font.family": "Noto Sans KR", "font.size": 11, "axes.titlesize": 13.5,
                     "axes.titleweight": "bold", "axes.unicode_minus": False, "figure.dpi": 200})
BLUE, GRAY, RED, GREEN, OCHRE = "#1f4e9c", "#6b7280", "#c0392b", "#2e8b57", "#b8860b"
NAME = {"risk": "위험과 분산", "last": "이어질까·얼마가 적당한가", "rules": "규칙·사이클·비용", "latam": "중남미",
        "accts": "은퇴 계좌", "spend": "지출과 인출", "law": "법과 위치",
        "limits": "한계와 결론", "korea": "한국·동아시아"}

txt = open(os.path.join(HERE, "ch32_real_out.txt"), encoding="utf-8").read()
rows = re.findall(r"^  (\w+)\s+(\d+)\s+(\d+)\s+(\d+)\s+\(장:줄", txt, re.M)
labs = [NAME[r[0]] for r in rows][::-1]
v, s, f = ([int(r[i]) for r in rows][::-1] for i in (1, 2, 3))
fig, ax = plt.subplots(figsize=(6.4, 4.2))
y = range(len(labs))
ax.barh(y, v, color=BLUE, label="판정·발견")
ax.barh(y, s, left=v, color=OCHRE, label="“입증 안 됨”")
ax.barh(y, f, left=[a + b for a, b in zip(v, s)], color=GRAY, label="사실·시나리오·서술")
for i in y:
    x = 0
    for val in (v[i], s[i], f[i]):
        if val:
            ax.text(x + val / 2, i, str(val), ha="center", va="center", color="white", fontsize=9)
        x += val
ax.set_yticks(list(y)); ax.set_yticklabels(labs, fontsize=9.5)
ax.set_xlabel("장 끝 표의 줄 수(원고 ko_src 기준)")
ax.set_title("부록 탭: 묶음별로 단추마다 남는 줄")
ax.legend(frameon=False, fontsize=8.5, loc="lower right")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout(); fig.savefig(os.path.join(FIGS, "ch32_1.png")); plt.close(fig)
print("그림 저장: ch32_1.png", rows)
