"""36장 실제 자료로 돌려 보기: 36.7절 KE1(현지 통화 변동성 - 달러 변동성)을 다시 계산한다.

원본 engine8/ke8.py 의 panel1, stats 와 core8 의 rng_for, sb_index, judge 를
읽기 전용으로 쓴다. ke8.main 은 결과 파일을 쓰므로 부르지 않고, 같은 순서
(rng_for(21, 0, 0, 0) -> sb_index(n, 1999, 6.0) -> judge)와 같은 최대 낙폭 식
(ke8.py:157-159)을 따라 한다. 저장된 결과(ke.KE1)와 칸마다 대조하고,
통화별 환율 변동의 크기와 비트코인과의 상관을 함께 찍는다. DIGITAL_ROOT 필요.
"""
import json
import os
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True
DR = Path(os.environ.get("DIGITAL_ROOT", "_없음_"))
if not (DR / "engine8" / "ke8.py").is_file():
    print("원본 엔진이 없으면 out/ 의 출력을 읽으세요.")
    sys.exit(0)
HERE = Path(__file__).resolve().parent
os.environ.setdefault("NUMBA_CACHE_DIR", str(HERE.parent / "_work" / "ch36" / "numba_cache"))
sys.path.insert(0, str(DR / "engine8"))
import numpy as np  # noqa: E402
import core8 as C  # noqa: E402
import ke8 as K  # noqa: E402

t0 = time.time()
P = K.panel1()
X = P.to_numpy(float)
n = len(X)
print(f"패널 KE1: {n}개월 {P.index[0]}~{P.index[-1]}, 열 {list(P.columns)}")
rng = C.rng_for(K.Q1, 0, 0, 0)
d, D = K.stats(1, X, C.sb_index(n, K.B_MAIN, K.L_BLOCK, rng))
j = C.judge(d, D, K.SESOI1)
saved = json.loads((DR / "writing" / "values" / "results_values_plus.json")
                   .read_text(encoding="utf-8"))["ke"]["KE1"]
print(f"동시 임계값 c = {j['c']:.4f} (저장 {saved['KRW']['c']:.4f}),"
      f" 잣대 ±{K.SESOI1 * 100:g}%p")


def mdd(r):
    v = np.cumprod(1 + r)
    return float((v / np.maximum.accumulate(v) - 1).min())


b = X[:, 0]
print("\n통화  차이(%p)  구간(%p)          라벨 같음  띠 안  최대 낙폭 현지/달러")
bad = 0
for i, cur in enumerate(K.CUR):
    sv = saved[cur]
    lo, hi = d[i] - j["c"] * j["s"][i], d[i] + j["c"] * j["s"][i]
    ml, mu = mdd((1 + b) * (1 + X[:, 1 + i]) - 1), mdd(b)
    same = abs(d[i] - sv["d"]) < 1e-12 and abs(lo - sv["lo"]) < 1e-9 and \
        j["label"][i] == sv["label"] and abs(ml - sv["max_drawdown_local"]) < 1e-12
    bad += not same
    band = "예" if -K.SESOI1 < lo and hi < K.SESOI1 else ""
    print(f"{cur}  {d[i] * 100:+6.2f}  [{lo * 100:+5.2f}, {hi * 100:+5.2f}]  "
          f"{j['label'][i]:+d}  {'예' if same else '아니오'}   {band:2s}  "
          f"{ml * 100:5.1f} / {mu * 100:5.1f}")
print(f"저장값과 다른 칸: {bad}")

print(f"\n비트코인 달러 연 변동성 {b.std(ddof=1) * np.sqrt(12) * 100:.1f}%")
print("통화  환율 월 변동  비트코인과 상관  현지 통화 연 변동성")
for i, cur in enumerate(K.CUR):
    f = X[:, 1 + i]
    loc = (1 + b) * (1 + f) - 1
    print(f"{cur}    {f.std(ddof=1) * 100:5.2f}%        {np.corrcoef(b, f)[0, 1]:+.2f}"
          f"          {loc.std(ddof=1) * np.sqrt(12) * 100:5.1f}%")
print(f"걸린 시간 {time.time() - t0:.1f}초")
