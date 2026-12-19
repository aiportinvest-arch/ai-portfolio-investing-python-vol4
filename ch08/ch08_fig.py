"""8장 그림: (1) 세 언어 부록 표 줄의 분류(data-kind) 개수, (2) 주문 시각별 처리일과 현금 도착일.

(1)은 빌드된 사이트(digitallab/site)의 index.html 을 읽기만 한다. DIGITAL_ROOT 필요(그 옆 폴더로 찾는다).
(2)는 ch08_try.py 와 같은 가정(오후 1시 마감, 2영업일)의 가상 주문이다. 그림은 이 책의 figs/ 에만 쓴다.
"""

import os
import re
import sys
from datetime import date, datetime, timedelta

sys.dont_write_bytecode = True
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV or not os.path.isdir(os.path.join(ROOT_ENV, "engine8")):
    print(
        "환경 변수 DIGITAL_ROOT(book8_digital_asset 폴더)가 없다. 원본 엔진이 없으면 out/ 의 출력을 읽으세요."
    )
    sys.exit(0)
SITE = os.environ.get(
    "DIGITAL_SITE",
    os.path.join(os.path.dirname(os.path.abspath(ROOT_ENV)), "digitallab", "site"),
)
FIGS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "figs")

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager as fm  # noqa: E402

FD = os.environ.get(
    "NOTO_KR_DIR", ""
)  # NotoSansKR-400.ttf·-700.ttf 가 있는 폴더(없으면 기본 글꼴)
for w in ("400", "700"):
    if os.path.isfile(os.path.join(FD, f"NotoSansKR-{w}.ttf")):
        fm.fontManager.addfont(os.path.join(FD, f"NotoSansKR-{w}.ttf"))
plt.rcParams.update(
    {
        "font.family": "Noto Sans KR",
        "font.size": 11,
        "axes.titlesize": 13.5,
        "axes.titleweight": "bold",
        "axes.unicode_minus": False,
        "figure.dpi": 200,
    }
)
BLUE, GRAY, RED, GREEN, OCHRE = "#1f4e9c", "#6b7280", "#c0392b", "#2e8b57", "#b8860b"

# 그림 8-2: 언어별 분류 개수
cnt = {}
for lg in ("ko", "en", "es"):
    s = open(os.path.join(SITE, lg, "index.html"), encoding="utf-8").read()
    ks = re.findall(r'<tr data-kind="(\w+)">', s)
    cnt[lg] = [ks.count(k) for k in ("verdict", "notshown", "facts")]
fig, ax = plt.subplots(figsize=(6.4, 3.0))
labs = {"ko": "한국어", "en": "영어", "es": "스페인어"}
cols = (BLUE, GRAY, OCHRE)
names = ("판정·발견(verdict)", "입증 안 됨(notshown)", "사실·시나리오·서술(facts)")
for i, lg in enumerate(("ko", "en", "es")):
    left = 0
    for j, v in enumerate(cnt[lg]):
        ax.barh(i, v, left=left, color=cols[j], label=names[j] if i == 0 else None)
        ax.text(
            left + v / 2, i, str(v), ha="center", va="center", color="white", fontsize=10
        )
        left += v
    ax.text(left + 0.6, i, f"계 {left}", va="center", fontsize=10)
ax.set_yticks(range(3), [labs[k] for k in ("ko", "en", "es")])
ax.invert_yaxis()
ax.set_xlim(0, 52)
ax.set_xlabel("부록 장별 표의 줄 수")
ax.set_title("같은 장부, 언어마다 다른 분류")
ax.legend(
    loc="upper center", bbox_to_anchor=(0.5, -0.24), ncol=3, fontsize=8.5, frameon=False
)
fig.subplots_adjust(left=0.14, right=0.97, top=0.88, bottom=0.34)
fig.savefig(os.path.join(FIGS, "ch08_2.png"))
plt.close(fig)

# 그림 8-1: 주문 시각과 현금 도착(가상 주문, 주말만 쉼)


def nb(d):
    d += timedelta(days=1)
    while d.weekday() >= 5:
        d += timedelta(days=1)
    return d


orders = [
    datetime(2026, 10, 5, 9),
    datetime(2026, 10, 5, 14, 30),
    datetime(2026, 10, 9, 12, 59),
    datetime(2026, 10, 9, 13),
    datetime(2026, 10, 10, 10),
]
fig, ax = plt.subplots(figsize=(6.4, 3.6))
base = datetime(2026, 10, 5)
for d in range(12):
    day = base + timedelta(days=d)
    if day.weekday() >= 5:
        ax.axvspan(d, d + 1, color="#eef0f4", zorder=0)
for i, t in enumerate(orders):
    td = t.date() if (t.weekday() < 5 and t.hour < 13) else nb(t.date())
    a2 = nb(nb(td))
    x0 = (t - base).total_seconds() / 86400
    x1 = (datetime.combine(a2, datetime.min.time()) - base).total_seconds() / 86400
    xt = (datetime.combine(td, datetime.min.time()) - base).total_seconds() / 86400
    ax.plot([x0, x1], [i, i], color=GRAY, lw=2, zorder=1)
    ax.scatter([x0], [i], color=RED, zorder=3, s=26, label="주문" if i == 0 else None)
    ax.scatter(
        [xt + 0.5],
        [i],
        color=OCHRE,
        marker="s",
        zorder=3,
        s=26,
        label="처리일" if i == 0 else None,
    )
    ax.scatter(
        [x1],
        [i],
        color=BLUE,
        marker="D",
        zorder=3,
        s=26,
        label="현금 도착(2영업일)" if i == 0 else None,
    )
    ax.text(x1 + 0.15, i, f"{x1 - x0:.1f}일", va="center", fontsize=9)
ax.set_yticks(range(5), [f"{t:%m-%d %H:%M}" for t in orders])
ax.invert_yaxis()
ax.set_xticks(
    [d + 0.5 for d in range(12)],
    ["월화수목금토일"[(base + timedelta(days=d)).weekday()] for d in range(12)],
)
ax.set_xlim(0, 12)
ax.set_xlabel("2026-10-05(월)부터의 날짜(회색은 주말)")
ax.set_title("오후 1시 마감과 2영업일: 주문에서 현금까지")
ax.legend(loc="upper right", fontsize=8.5, frameon=False)
fig.tight_layout()
fig.savefig(os.path.join(FIGS, "ch08_1.png"))
plt.close(fig)
print("저장: ch08_1.png, ch08_2.png", cnt)
