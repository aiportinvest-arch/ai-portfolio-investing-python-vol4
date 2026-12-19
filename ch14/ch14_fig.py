"""14장 그림: figs/ch14_1.png(브라질 결의 날짜와 기준일), ch14_2.png(나라별 표의 출처 상태).

환경 변수 DIGITAL_ROOT(book8_digital_asset), 선택 DIGITAL_WEB(book8_web). 읽기만 하고 그림은 ../figs 에 쓴다.
"""

import datetime as dt
import os
import sys

sys.dont_write_bytecode = True
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV:
    print(
        "환경 변수 DIGITAL_ROOT(book8_digital_asset 폴더)가 없습니다. 원본 엔진이 없으면 out/ 의 출력을 읽으세요."
    )
    sys.exit(0)
WEB = os.environ.get("DIGITAL_WEB") or os.path.join(
    os.path.dirname(os.path.abspath(ROOT_ENV)), "book8_web"
)
sys.path.insert(0, WEB)

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.dates as mdates  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager as fm  # noqa: E402
import build_digitallab as BL  # noqa: E402

FONT_DIR = os.environ.get(
    "KR_FONT_DIR", ""
)  # NotoSansKR-400.ttf·-700.ttf 가 있는 폴더(없으면 기본 글꼴)
for w in ("400", "700"):
    f = os.path.join(FONT_DIR, "NotoSansKR-" + w + ".ttf")
    if os.path.isfile(f):
        fm.fontManager.addfont(f)
plt.rcParams.update(
    {
        "font.family": "Noto Sans KR",
        "font.size": 11,
        "axes.titlesize": 13.5,
        "axes.titleweight": "bold",
        "axes.unicode_minus": False,
        "savefig.dpi": 200,
    }
)
BLUE, GRAY, RED, GREEN, OCHRE = "#1f4e9c", "#6b7280", "#c0392b", "#2e8b57", "#b8860b"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "figs")

EV = [
    ("2025-11-10", "519·520 의결", BLUE),
    ("2026-02-02", "519·520 시행", BLUE),
    ("2026-04-30", "561 의결", OCHRE),
    ("2026-09-23", "589 의결", RED),
    ("2026-10-01", "561 eFX 시행\n589 효력", OCHRE),
    ("2026-10-30", "처음 금지일(대체됨)\neFX 등록 기한", GRAY),
    ("2026-11-06", "미인가 사업자\n거래 금지", RED),
]


def fig1():
    fig, ax = plt.subplots(figsize=(6.4, 3.4))
    ax.axhline(0, color=GRAY, lw=1)
    for i, (d, lab, col) in enumerate(EV):
        x = dt.date.fromisoformat(d)
        y = [1.0, -1.0, 1.0, -1.0, 1.7, -1.7, 1.0][i]
        ha = ["center", "center", "center", "right", "right", "left", "left"][i]
        ax.plot([x, x], [0, y * 0.8], color=col, lw=1)
        ax.plot(x, 0, "o", color=col, ms=6)
        ax.text(
            x,
            y,
            f"{d[5:]}\n{lab}" if i else f"{d}\n{lab}",
            ha=ha,
            va="center",
            fontsize=8,
            color=col,
        )
    ref = dt.date(2026, 10, 8)
    ax.axvline(ref, color=GREEN, lw=1.5, ls="--")
    ax.text(ref, 2.45, "기준일 2026-10-08", color=GREEN, ha="center", fontsize=8.5)
    ax.set_ylim(-2.9, 2.6)
    ax.set_yticks([])
    ax.set_xlim(dt.date(2025, 10, 1), dt.date(2027, 1, 31))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y-%m"))
    ax.set_xlabel("날짜")
    ax.set_title("브라질 중앙은행 결의의 날짜(결의 원문 기준)")
    for s in ("left", "right", "top"):
        ax.spines[s].set_visible(False)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "ch14_1.png"))
    plt.close(fig)


def fig2():
    z, ch = BL.load("ko")
    rows = ch[14]["tables"][0][1:]
    names = [BL.plain(r[0]) for r in rows]
    stat = [BL.plain(r[5]) for r in rows]
    cat = [
        (
            "읽지 않음"
            if s.startswith("읽지")
            else (
                "일부 1차"
                if s.startswith("일부")
                else "1차" if s.startswith("1차") else "2차"
            )
        )
        for s in stat
    ]
    col = {"1차": BLUE, "일부 1차": GREEN, "2차": OCHRE, "읽지 않음": GRAY}
    fig, ax = plt.subplots(figsize=(6.4, 3.8))
    y = list(range(len(rows)))[::-1]
    for yi, n, c in zip(y, names, cat):
        ax.barh(yi, 1, color=col[c])
        ax.text(0.03, yi, c, va="center", color="white", fontsize=9, fontweight="bold")
    ax.set_yticks(y, names, fontsize=8.5)
    ax.set_xticks([])
    ax.set_xlim(0, 1)
    ax.set_title("14장 나라별 표의 출처 상태(줄마다)")
    ax.set_xlabel("출처 상태: 1차 3줄 · 일부 1차 2줄 · 2차 3줄 · 읽지 않음 1줄")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "ch14_2.png"))
    plt.close(fig)
    return cat


if __name__ == "__main__":
    fig1()
    print(fig2())
