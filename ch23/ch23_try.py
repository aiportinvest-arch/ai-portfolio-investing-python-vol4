"""23장 직접 해 볼 것: 칠레 다섯 펀드의 주식 범위, 연금 밖 디지털 자산의 몫.

표준 라이브러리만 쓴다. 펀드 범위는 원래 책 23.1절 표(2026-10-10 열람)다.
3)~4)의 변동성·상관은 설명용 가상 가정이며 실제 자료가 아니다.
"""
import math
import sys

sys.stdout.reconfigure(encoding="utf-8")

FUNDS = {"A": (0.40, 0.80), "B": (0.25, 0.60), "C": (0.15, 0.40),
         "D": (0.05, 0.20), "E": (0.00, 0.05)}

# --- 1. 펀드의 주식 범위
print("1) 펀드별 주식 범위와 가운데 값(디지털 자산은 목록에 없음 → 0%)")
for f, (lo, hi) in FUNDS.items():
    print(f"   {f}: {lo:.0%}~{hi:.0%}, 가운데 {(lo + hi) / 2:.1%}")
print("   A→E 로 옮기면 주식 최대치", f"{FUNDS['A'][1]:.0%} → {FUNDS['E'][1]:.0%}")

# --- 2. 전체 자산에서 디지털 자산의 몫
print("2) 연금 90 + 연금 밖 10: 연금 밖 가운데 디지털 자산 비율 q")
for q in (0.05, 0.25, 0.50, 1.00):
    print(f"   q = {q:>4.0%} → 전체에서 {0.10 * q:.1%}")

# --- 3. 위험의 몫(가상 가정)
VOL = {"eq": 0.16, "bd": 0.06, "btc": 0.70, "tb": 0.0}
COR = {("eq", "bd"): 0.10, ("eq", "btc"): 0.30, ("bd", "btc"): 0.05}


def cov(a, b):
    if a == b:
        return VOL[a] ** 2
    r = COR.get((a, b), COR.get((b, a), 0.0))
    return r * VOL[a] * VOL[b]


def btc_share(eq_share, q, pension=0.90):
    """전체 = 연금(주식 e, 채권 1-e) + 연금 밖(비트코인 q, 현금 1-q)."""
    w = {"eq": pension * eq_share, "bd": pension * (1 - eq_share),
         "btc": (1 - pension) * q, "tb": (1 - pension) * (1 - q)}
    var = sum(w[a] * w[b] * cov(a, b) for a in w for b in w)
    contrib = sum(w["btc"] * w[b] * cov("btc", b) for b in w)
    return contrib / var, math.sqrt(var)


print("3) 가상 가정(주식 16%, 채권 6%, 비트코인 70%, 상관 0.1/0.3/0.05)")
print("   펀드  q=5%: 몫  변동성 | q=25%: 몫  변동성 | q=50%: 몫  변동성")
for f, (lo, hi) in FUNDS.items():
    e = (lo + hi) / 2
    cells = []
    for q in (0.05, 0.25, 0.50):
        s, v = btc_share(e, q)
        cells.append(f"{s:>6.1%} {v:>6.1%}")
    print(f"   {f}    " + " | ".join(cells))

# --- 4. 같은 몫을 주는 q
print("4) 비트코인이 전체 분산의 20% 를 차지하는 q(가상 가정)")
for f in ("A", "C", "E"):
    e = sum(FUNDS[f]) / 2
    lo, hi = 0.0, 1.0
    for _ in range(60):                       # 이분법
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if btc_share(e, mid)[0] < 0.20 else (lo, mid)
    print(f"   펀드 {f}: q = {lo:.1%}, 전체에서 비트코인 {0.10 * lo:.2%}")
