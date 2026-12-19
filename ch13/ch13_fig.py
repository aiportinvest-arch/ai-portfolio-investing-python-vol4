"""13장 그림: figs/ch13_1.png(나라별 격차와 구간), ch13_2.png(환율 변동성·상관과 격차), ch13_3.png(아르헨티나 환율과 비트코인).

환경 변수 DIGITAL_ROOT 에 book8_digital_asset 폴더를 지정한다(읽기만). 그림은 이 스크립트 옆 ../figs 에 쓴다.
"""

import os
import sys
import tempfile

sys.dont_write_bytecode = True
os.environ.setdefault(
    "NUMBA_CACHE_DIR", os.path.join(tempfile.gettempdir(), "vol04_numba")
)
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV:
    print(
        "환경 변수 DIGITAL_ROOT(book8_digital_asset 폴더)가 없습니다. 원본 엔진이 없으면 out/ 의 출력을 읽으세요."
    )
    sys.exit(0)
sys.path.insert(0, os.path.join(ROOT_ENV, "engine8"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager as fm  # noqa: E402
import numpy as np  # noqa: E402
import latam8 as L  # noqa: E402
import ch13_sens as S  # noqa: E402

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
KO = {"AR": "아르헨티나", "BR": "브라질", "MX": "멕시코", "CO": "콜롬비아"}


def fig1():
    raw = L.panel13().to_numpy(float)
    eng = S.run(raw)  # 엔진 그대로(이름표는 엔진 것)
    fix = S.run(S.panel_fixed().to_numpy(float))  # 열 순서 + 날짜 정렬 바로잡음
    fig, ax = plt.subplots(figsize=(6.4, 3.9))
    ax.axhspan(-2, 2, color=GRAY, alpha=0.18, lw=0, label="잣대 ±2%포인트")
    ax.axhline(0, color=GRAY, lw=0.8)
    x = np.arange(4)
    for off, r, col, lab in (
        (-0.14, eng, GRAY, "원래 책(저장 결과의 이름표)"),
        (0.14, fix, BLUE, "이 판(이름표·날짜 바로잡음)"),
    ):
        d, lo, hi, _, _ = r
        ax.errorbar(
            x + off,
            d * 100,
            yerr=[(d - lo) * 100, (hi - d) * 100],
            fmt="o",
            color=col,
            capsize=3,
            lw=1.4,
            label=lab,
        )
    ax.set_xticks(x, [KO[k] for k in L.COUNTRIES])
    ax.set_ylabel("현지 통화 − 달러, 연 변동성 %포인트")
    ax.set_title("현지 통화로 잰 비트코인 변동성의 격차")
    ax.legend(fontsize=8.5, loc="upper right", frameon=False)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "ch13_1.png"))
    plt.close(fig)


def fig2():
    fix = S.panel_fixed()
    b = fix["BTC"].to_numpy()
    sb = b.std(ddof=1)
    sf = np.linspace(0, 0.13, 200)
    fig, ax = plt.subplots(figsize=(6.4, 4.0))
    ax.axhspan(-2, 2, color=GRAY, alpha=0.18, lw=0)
    for rho, col in ((-0.3, GREEN), (0.0, GRAY), (0.3, RED)):
        y = (np.sqrt(sb**2 + sf**2 + 2 * rho * sb * sf) - sb) * np.sqrt(12) * 100
        ax.plot(sf * 100, y, color=col, lw=1.8, label=f"상관 {rho:+.1f}(근사식)")
    for k in L.COUNTRIES:
        f = fix[k].to_numpy()
        loc = (1 + b) * (1 + f) - 1
        dd = (loc.std(ddof=1) - sb) * np.sqrt(12) * 100
        ax.plot(f.std(ddof=1) * 100, dd, "o", color=BLUE, ms=7)
        off = {"AR": (-150, -4), "BR": (10, 6), "MX": (-95, 10), "CO": (10, -14)}[k]
        ax.annotate(
            f"{KO[k]} (상관 {np.corrcoef(b, f)[0, 1]:+.2f})",
            (f.std(ddof=1) * 100, dd),
            textcoords="offset points",
            xytext=off,
            fontsize=8.5,
        )
    ax.set_xlabel("환율(달러의 현지 가격) 월 변화의 표준편차, %")
    ax.set_ylabel("격차, 연 %포인트")
    ax.set_title("환율이 흔들릴수록, 상관이 양일수록 격차가 커진다")
    ax.legend(fontsize=8.5, frameon=False, loc="upper left")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "ch13_2.png"))
    plt.close(fig)


def fig3():
    fix = S.panel_fixed()
    idx = fix.index.to_timestamp()
    b, f = fix["BTC"].to_numpy(), fix["AR"].to_numpy()
    fig, (a1, a2) = plt.subplots(
        2, 1, figsize=(6.4, 5.2), sharex=True, gridspec_kw={"height_ratios": [1, 1.3]}
    )
    a1.bar(idx, f * 100, width=25, color=OCHRE)
    a1.set_ylabel("월 변화, %")
    a1.set_title("아르헨티나: 달러의 페소 가격(공식)과 비트코인")
    a1.annotate(
        "2023-12 +124%",
        (idx[list(fix.index.astype(str)).index("2023-12")], 124),
        xytext=(-110, -10),
        textcoords="offset points",
        fontsize=9,
    )
    usd = np.cumprod(1 + b)
    ars = np.cumprod((1 + b) * (1 + f))
    a2.plot(idx, usd, color=BLUE, lw=1.6, label="달러로 센 비트코인")
    a2.plot(idx, ars, color=RED, lw=1.6, label="페소로 센 비트코인")
    a2.set_yscale("log")
    a2.set_ylabel("2016-01 말 = 1 (로그)")
    a2.set_xlabel("월")
    a2.legend(fontsize=9, frameon=False)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "ch13_3.png"))
    plt.close(fig)


if __name__ == "__main__":
    fig1()
    fig2()
    fig3()
    print("ok")
