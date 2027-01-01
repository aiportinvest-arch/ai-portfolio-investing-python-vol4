"""19장 민감도: 평균·분산 1차 근사의 손익분기를 확실성등가(CRRA) 계산과
견주고, 표본 구간과 블록 길이를 바꿔 본다.

(가) 비트코인 월 수익 전체를 상수만큼 낮추며, 60/40 대비 CE 이득이 0이 되는
     초과 수익(연)을 이분법으로 찾는다. 원본 ce8.port_ret, logG, ce 를 쓴다.
(나) 표본 앞 절반, 뒤 절반의 변동성과 상관으로 손익분기 공식을 다시 쓴다.
(다) 블록 길이를 바꿔 관측 초과 수익의 부트스트랩 범위를 다시 잰다.
  환경 변수 DIGITAL_ROOT = book8_digital_asset 폴더
"""
import os
import sys
import tempfile
import time
sys.stdout.reconfigure(encoding="utf-8")

sys.dont_write_bytecode = True
os.environ.setdefault("NUMBA_CACHE_DIR",
                      os.path.join(tempfile.gettempdir(), "vol04_numba"))
ROOT = os.environ.get("DIGITAL_ROOT", "")
ENGINE = os.path.join(ROOT, "engine8")
if not ROOT or not os.path.isdir(ENGINE):
    print("DIGITAL_ROOT(book8_digital_asset 폴더)를 찾지 못했다.")
    print("원본 엔진이 없으면 out/ 의 출력을 읽으세요.")
    sys.exit(0)
sys.path.insert(0, ENGINE)

import numpy as np  # noqa: E402
import core8 as C  # noqa: E402
import ce8 as E  # noqa: E402

t0 = time.time()
X, cal, idx = E.panel()
n = len(X)
P = 0.6 * X[:, 0] + 0.4 * X[:, 1]
b = X[:, 4]
gap_obs = (b.mean() - P.mean()) * 12


def moments(Pp, bb):
    sP = Pp.std(ddof=1) * np.sqrt(12)
    sb = bb.std(ddof=1) * np.sqrt(12)
    return sP, sb, np.corrcoef(Pp, bb)[0, 1]


sP, sb, rho = moments(P, b)


def ce_gain(shift_m, w, g):
    """비트코인 월 수익을 shift_m 만큼 낮췄을 때 비중 w 의 CE 이득(연)."""
    Y = X.copy()
    Y[:, 4] = X[:, 4] - shift_m
    r = E.port_ret(Y, [0.0, w])
    c = E.ce(E.logG(r), g)
    return float(c[1] - c[0])


def breakeven(w, g):
    lo, hi = -0.1, 0.2          # 월 10% 높이기 ~ 20% 낮추기 사이에서 찾는다
    for _ in range(50):
        mid = (lo + hi) / 2
        if ce_gain(mid, w, g) > 0:
            lo = mid
        else:
            hi = mid
    return gap_obs - lo * 12    # 이득이 0이 되는 초과 수익(연)


print("(가) 손익분기 초과 수익(연 %p): 1차 공식 대 CE 계산(겹치는 12개월 창)")
print(f"    관측 초과 수익 {gap_obs * 100:.1f}%p, 공식 = γ(ρσbσP − σP²)")
print("    위험회피   공식    CE w=1%   CE w=5%   CE w=10%")
for g in (2.0, 4.0, 6.5, 10.0):
    f = g * (rho * sb * sP - sP * sP)
    v = [breakeven(w, g) for w in (0.01, 0.05, 0.10)]
    print(f"    {g:6g}  {f * 100:+6.2f}   " + "   ".join(f"{x * 100:+7.2f}" for x in v))

print("(나) 표본 절반별 변동성, 상관과 위험회피 4의 손익분기(연 %p)")
h = n // 2
for name, sl in (("앞 절반", slice(0, h)), ("뒤 절반", slice(h, n)), ("전체", slice(0, n))):
    a, bb_, r = moments(P[sl], b[sl])
    gp = (b[sl].mean() - P[sl].mean()) * 12
    print(f"    {name} {idx[sl][0]:%Y-%m}~{idx[sl][-1]:%Y-%m}: σP {a * 100:5.2f}%"
          f" σb {bb_ * 100:5.1f}% ρ {r:+.3f}"
          f" -> 손익분기 {4 * (r * bb_ * a - a * a) * 100:+6.2f},"
          f" 관측 {gp * 100:6.1f}")

print("(다) 블록 길이별 관측 초과 수익의 부트스트랩 95% 범위(연 %p, 1999개)")
for L in (1.0, 3.0, 6.0, 12.0, 24.0):
    I2 = C.sb_index(n, 1999, L, C.rng_for(E.QI["V9"], 0, 0, 0))
    gs = (b[I2].mean(1) - P[I2].mean(1)) * 12
    req = 4 * (rho * sb * sP - sP * sP)
    print(f"    L={L:4.0f}: [{np.quantile(gs, 0.025) * 100:5.1f}, "
          f"{np.quantile(gs, 0.975) * 100:6.1f}], 위험회피 4 기준 이상 "
          f"{(gs >= req).mean() * 100:5.1f}%")
print(f"실행 시간 {time.time() - t0:.0f}초")
