"""16장 연습문제 확인. [1]·[2]는 표준 라이브러리(ch16_real 출력의 값을 옮겨 씀),
[3]·[4]는 DIGITAL_ROOT 의 자료를 읽는다."""

import os
import random
import sys

sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding="utf-8")

VOL = [0.154, 0.150, 0.246, 0.307, 0.249, 0.190, 0.242, 0.205, 0.156, 0.163, 0.135]
RAW = [-1.64, -1.68, -0.50, 0.53, -1.90, -1.81, -7.47, -5.20, -7.64, -3.59]


def ranks(a):
    o = sorted(range(len(a)), key=lambda i: a[i])
    r = [0] * len(a)
    for k, i in enumerate(o):
        r[i] = k + 1
    return r


def sp_next(a):
    x, y = ranks(a[:-1]), ranks(a[1:])
    n = len(x)
    mx, my = sum(x) / n, sum(y) / n
    sxy = sum((p - mx) * (q - my) for p, q in zip(x, y))
    return sxy / (sum((p - mx) ** 2 for p in x) * sum((q - my) ** 2 for q in y)) ** 0.5


print("[문제 1] 변동성 순위 지속 0.43 은 순서를 섞었을 때 얼마나 자주 나오나")
obs = sp_next(VOL)
rng = random.Random(161)
hit = 0
for _ in range(20000):
    v = VOL[:]
    rng.shuffle(v)
    hit += sp_next(v) >= obs - 1e-12
print(f"  관측 {obs:.3f}, 섞은 20,000번 중 같거나 큰 비율 {hit / 20000:.3f}")

print("\n[문제 2] 아래 끝을 0 대신 -5% 로 두면(빌려 팔기 허용) 고른 비중은")
pick = [min(max(r, -5.0), 15.0) for r in RAW]
print("  " + ", ".join(f"{p:+.2f}%" for p in pick))
print(f"  음수인 해 {sum(p < 0 for p in pick)}번, -5% 에 닿은 해 {sum(p == -5.0 for p in pick)}번")

ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV or not os.path.isdir(os.path.join(ROOT_ENV, "engine8")):
    print("\n환경 변수 DIGITAL_ROOT(book8_digital_asset 폴더)가 없어 [3]·[4]는 건너뜁니다."
          " out/ 의 출력을 읽으세요.")
    sys.exit(0)
sys.path.insert(0, os.path.join(ROOT_ENV, "engine8"))
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import v8  # noqa: E402

cols = ["US_EQ", "US_BOND", "TBILL", "BTC"]
p = v8.panel().loc["2014-09":"2026-06", cols].dropna()

print("\n[문제 3] 달력 해(1~12월) 구간으로 자르면 순위 지속은")
yrs = [y for y in range(2015, 2026)]
vol = [p.loc[str(y), "BTC"].std(ddof=1) for y in yrs]
ret = [np.prod(1 + p.loc[str(y), "BTC"]) - 1 for y in yrs]


def sp(a):
    return float(pd.Series(a[:-1]).corr(pd.Series(a[1:]), method="spearman"))


print(f"  {yrs[0]}~{yrs[-1]} ({len(yrs)}해, 쌍 {len(yrs) - 1}): 변동성 {sp(vol):+.3f},"
      f" 수익 {sp(ret):+.3f}")

print("\n[문제 4] 2020-01 결정의 창(2017-01~2019-12)과 2025-01 결정의 창(2022-01~2024-12)")
for a, b in (("2017-01", "2019-12"), ("2022-01", "2024-12")):
    w = p.loc[a:b]
    base = 0.6 * w["US_EQ"] + 0.4 * w["US_BOND"]
    sc, sb = w["BTC"].std(ddof=1) * 12 ** 0.5, base.std(ddof=1) * 12 ** 0.5
    rho = np.corrcoef(base, w["BTC"])[0, 1]
    print(f"  {a}~{b}: 상관 {rho:+.3f}, 변동성 비율 {sc / sb:.1f}배,"
          f" 문턱 σb/σc {sb / sc:.3f}, 최소분산 {v8.mv_weight(w.to_numpy(float)) * 100:+.2f}%")
