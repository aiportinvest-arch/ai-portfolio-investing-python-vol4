"""30장 그림: 다섯 관문 매트릭스(ch30_try.py 의 줄인 상태)와 버린 대안의 숫자 폭."""
import itertools
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ch30_try as T  # noqa: E402
import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

FIGS = os.path.join(HERE, "..", "figs")
FD = os.environ.get("FONT_DIR", "")          # NotoSansKR-400/700.ttf 가 있는 폴더
for w in ("400", "700"):
    if os.path.isfile(os.path.join(FD, f"NotoSansKR-{w}.ttf")):
        font_manager.fontManager.addfont(os.path.join(FD, f"NotoSansKR-{w}.ttf"))
plt.rcParams.update({"font.family": "Noto Sans KR", "font.size": 11, "axes.titlesize": 13.5, "axes.titleweight": "bold",
                     "axes.unicode_minus": False, "figure.dpi": 200})
BLUE, GRAY, RED, GREEN, OCHRE = "#1f4e9c", "#6b7280", "#c0392b", "#2e8b57", "#b8860b"
COL = {"열림": GREEN, "닫힘": RED, "이름없음": "#e8a09a", "달림": OCHRE, "조사안함": "#d9c38a", "해당없음": "#eeeeee"}
LAB = {"열림": "열림", "닫힘": "닫힘", "이름없음": "이름 없음", "달림": "달림", "조사안함": "조사 안 함", "해당없음": "—"}

accts = list(T.M)
fig, ax = plt.subplots(figsize=(6.4, 4.4))
for j, a in enumerate(accts):
    st = T.M[a]
    g, _ = T.first_stop(st)
    for i, s in enumerate(st):
        y = len(T.GATES) - 1 - i
        ax.add_patch(Rectangle((j, y), 0.94, 0.9, color=COL[s]))
        ax.text(j + 0.47, y + 0.45, LAB[s], ha="center", va="center", fontsize=8.5, color="white" if s in ("열림", "닫힘", "달림") else "#222")
        if T.GATES[i] == g:
            ax.add_patch(Rectangle((j - 0.02, y - 0.02), 0.98, 0.94, fill=False, lw=2.2, ec="#111"))
ax.set_xlim(-0.05, len(accts)); ax.set_ylim(-0.1, len(T.GATES))
ax.set_xticks([j + 0.47 for j in range(len(accts))]); ax.set_xticklabels([a.replace(" ", "\n", 1) for a in accts], fontsize=8.5)
ax.set_yticks([len(T.GATES) - 1 - i + 0.45 for i in range(len(T.GATES))]); ax.set_yticklabels(T.GATES, fontsize=8.5)
ax.set_xlabel("계좌(굵은 테두리 = 처음 멈추는 관문)"); ax.set_ylabel("관문(위에서 아래로 순서)")
ax.set_title("법에서 보유 상품까지 다섯 관문")
for s in ax.spines.values():
    s.set_visible(False)
ax.tick_params(length=0)
fig.tight_layout(); fig.savefig(os.path.join(FIGS, "ch30_1.png")); plt.close(fig)

grid = [0.3, 0.5, 0.7, 0.9]
pairs = sorted(((a * b, a, b) for a, b in itertools.product(grid, grid)), key=lambda x: x[0])
fig, ax = plt.subplots(figsize=(6.4, 3.4))
ax.bar(range(len(pairs)), [p[0] for p in pairs], color=[RED if (p[1], p[2]) == (0.5, 0.5) else GRAY for p in pairs])
ax.set_xticks(range(len(pairs))); ax.set_xticklabels([f"{p[1]}\n×{p[2]}" for p in pairs], fontsize=7)
ax.set_ylabel("사슬 전체의 '가능성'"); ax.set_xlabel("2관문 × 3관문에 고른 숫자(1·4·5관문은 1)")
ax.set_title("버린 대안: 고른 숫자가 답을 정한다")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout(); fig.savefig(os.path.join(FIGS, "ch30_2.png")); plt.close(fig)
print("그림 2장 저장: ch30_1.png ch30_2.png")
