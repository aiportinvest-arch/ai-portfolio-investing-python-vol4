"""12장 그림: (1) 사실표 날짜의 연표, (2) 부록 탭 묶음별 줄 종류(원고의 장 끝 표)."""

import datetime as dt
import os
import sys

sys.dont_write_bytecode = True
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV or not os.path.isdir(os.path.join(ROOT_ENV, "writing", "ko_src")):
    print(
        "원본 엔진이 없으면 out/ 의 출력을 읽으세요. (DIGITAL_ROOT ="
        " book8_digital_asset 폴더)"
    )
    sys.exit(0)
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager as fm  # noqa: E402
import ch12_real as R  # noqa: E402

FONT_DIR = os.environ.get("KR_FONT_DIR", "")
for w in ("400", "700"):
    f = os.path.join(FONT_DIR, "NotoSansKR-" + w + ".ttf")
    if os.path.isfile(f):
        fm.fontManager.addfont(f)
plt.rcParams.update({
    "font.family": "Noto Sans KR",
    "font.size": 11,
    "axes.titlesize": 13.5,
    "axes.titleweight": "bold",
    "axes.unicode_minus": False,
    "figure.dpi": 200,
})
BLUE, GRAY, RED, GREEN, OCHRE = "#1f4e9c", "#6b7280", "#c0392b", "#2e8b57", "#b8860b"
OUT = os.path.join(os.path.dirname(HERE), "figs")

# (1) 연표: 색은 출처 종류(파랑 1차, 황토 2차, 회색 확인 못 함)
EV = [
    (dt.date(2021, 9, 1), "비트코인법 시행(2021-09)", GRAY),
    (dt.date(2024, 6, 30), "사용 8.1% 조사(2024)", OCHRE),
    (dt.date(2025, 1, 29), "개정 통과 2025-01-29", OCHRE),
    (dt.date(2025, 2, 26), "IMF 확대신용 승인 2025-02-26", BLUE),
    (dt.date(2025, 11, 15), "보유 약 7,474 BTC 보도(2025-11)", OCHRE),
    (dt.date(2026, 10, 1), "2·3차 점검 완료 2026-10-01", BLUE),
    (dt.date(2028, 6, 26), "확대신용 40개월 끝(계산)", BLUE),
]
fig, ax = plt.subplots(figsize=(6.4, 3.9))
ax.axhline(0, color=GRAY, lw=1)
ax.axvspan(dt.date(2025, 2, 26), dt.date(2028, 6, 26), color=BLUE, alpha=0.07)
ax.axvline(dt.date(2026, 10, 8), color=RED, lw=1, ls="--")
ax.text(dt.date(2026, 10, 8), -3.05, " 기준일 2026-10-08", color=RED, fontsize=8.5)
lv = [1.0, 1.3, 2.2, -2.2, -1.0, 2.6, -1.9]
for (d, lab, c), y in zip(EV, lv):
    ax.plot([d, d], [0, y], color=c, lw=1)
    ax.plot(d, 0, "o", color=c, ms=5)
    ha = "right" if (d > dt.date(2027, 1, 1) or lab.startswith("사용")) else "left"
    ax.text(
        d,
        y + (0.12 if y > 0 else -0.12),
        lab,
        color=c,
        fontsize=8.5,
        ha=ha,
        va="bottom" if y > 0 else "top",
    )
ax.set_ylim(-3.2, 3.3)
ax.set_yticks([])
ax.set_xlim(dt.date(2021, 3, 1), dt.date(2028, 12, 31))
for s in ("left", "right", "top"):
    ax.spines[s].set_visible(False)
ax.set_title("엘살바도르 비트코인 정책의 연표(사실표의 날짜)")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "ch12_1.png"))
plt.close(fig)

# (2) 묶음별 줄 종류
kinds = {}
for n in range(1, 37):
    t = R.md_tables(open(os.path.join(R.SRC, "%02d.md" % n), encoding="utf-8").read())
    kinds[n] = [R.kind_of(r[1]) for r in t[-1][2]]
NAMES = {
    "risk": "위험과 분산",
    "last": "이어질까",
    "rules": "규칙·사이클·비용",
    "latam": "중남미",
    "accts": "은퇴 계좌",
    "spend": "지출과 인출",
    "law": "법과 위치",
    "limits": "한계와 결론",
    "korea": "한국·동아시아",
}
labs, v, ns, fa = [], [], [], []
for g, nums in R.GROUPS:
    labs.append(NAMES[g])
    v.append(sum(kinds[x].count("verdict") for x in nums))
    ns.append(sum(kinds[x].count("notshown") for x in nums))
    fa.append(sum(kinds[x].count("facts") for x in nums))
fig, ax = plt.subplots(figsize=(6.4, 3.8))
y = list(range(len(labs)))[::-1]
ax.barh(y, v, color=BLUE, label="판정(정규식에 안 걸림)")
ax.barh(y, ns, left=v, color=GRAY, label="입증 안 됨")
ax.barh(
    y, fa, left=[a + b for a, b in zip(v, ns)], color=OCHRE, label="사실·시나리오·서술"
)
ax.set_yticks(y)
ax.set_yticklabels(labs)
ax.set_xlabel("장 끝 표의 줄 수")
ax.set_title("부록 탭 묶음별 줄 종류(한국어 원고)")
ax.legend(frameon=False, fontsize=9, loc="lower right")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "ch12_2.png"))
plt.close(fig)
print("ok")
