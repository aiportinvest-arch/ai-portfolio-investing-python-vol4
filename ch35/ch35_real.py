"""35장 실제 자료로 돌려 보기: 35.6절 KE2(원화 위험 배수 - 달러 위험 배수)를 다시 계산한다.

원본 engine8/ke8.py 의 panel2, rm_diff, _rm 과 core8 의 rng_for, sb_index, judge 를
읽기 전용으로 쓴다. ke8.main 은 결과 파일을 쓰므로 부르지 않고, 같은 순서
(rng_for(22, 0, 0, 0) -> sb_index(n, 1999, 6.0) -> judge)를 따라 한다.
저장된 결과(writing/values/results_values_plus.json 의 ke.KE2)와 칸마다 대조하고,
원화·달러 위험 배수를 따로, 환율 변화와 자산의 상관을 함께 찍는다.
원본 폴더는 환경 변수 DIGITAL_ROOT(book8_digital_asset). 원본에 쓰지 않는다.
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
os.environ.setdefault("NUMBA_CACHE_DIR", str(HERE.parent / "_work" / "ch35" / "numba_cache"))
sys.path.insert(0, str(DR / "engine8"))
import numpy as np  # noqa: E402
import core8 as C  # noqa: E402
import ke8 as K  # noqa: E402

t0 = time.time()
P = K.panel2()
X = P.to_numpy(float)
n = len(X)
print(f"패널 KE2: {n}개월 {P.index[0]}~{P.index[-1]}, 열 {list(P.columns)}")
rng = C.rng_for(K.Q2, 0, 0, 0)
IDX = C.sb_index(n, K.B_MAIN, K.L_BLOCK, rng)
d, D = K.stats(2, X, IDX)
j = C.judge(d, D, K.SESOI2)
saved = json.loads((DR / "writing" / "values" / "results_values_plus.json")
                   .read_text(encoding="utf-8"))["ke"]["KE2"]
print(f"동시 임계값 c = {j['c']:.4f} (저장 {saved['w5']['c']:.4f}), 잣대 ±{K.SESOI2}")
print("\n비중    차이 d   구간(d -/+ c*s)        라벨  저장 d     같음  띠 안")
bad = 0
for i, w in enumerate(K.W8):
    tag = K.wtag(w).replace(".", "p")
    sv = saved[tag]
    lo, hi = d[i] - j["c"] * j["s"][i], d[i] + j["c"] * j["s"][i]
    same = abs(d[i] - sv["d"]) < 1e-12 and abs(lo - sv["lo"]) < 1e-9 and \
        j["label"][i] == sv["label"]
    bad += not same
    band = "예" if -K.SESOI2 < lo and hi < K.SESOI2 else ""
    print(f"{w * 100:5.1f}%  {d[i]:+.3f}  [{lo:+.3f}, {hi:+.3f}]  {j['label'][i]:+d}"
          f"   {sv['d']:+.3f}   {'예' if same else '아니오'}  {band}")
print(f"저장값과 다른 칸: {bad}")

# ---- 원화·달러 위험 배수 따로
e, b, c, f = X[:, 0], X[:, 1], X[:, 2], X[:, 3]
k = lambda r: (1 + r) * (1 + f) - 1  # noqa: E731
usd, krw = K._rm(e, b, c), K._rm(k(e), k(b), k(c))
print("\n비중    달러 배수  원화 배수")
for w, u, a in zip(K.W8, usd, krw):
    print(f"{w * 100:5.1f}%   {u:7.2f}    {a:7.2f}")

# ---- 환율 변화(f > 0 은 원화 약세)와 자산의 관계
cor = np.corrcoef(np.vstack([f, e, b, c]))[0]
print(f"\n원/달러 월 변화: 평균 {f.mean() * 100:+.2f}%, 표준편차 {f.std(ddof=1) * 100:.2f}%")
print(f"상관: 미국 주식 {cor[1]:+.2f}, 미국 채권 {cor[2]:+.2f}, 비트코인 {cor[3]:+.2f}")
worst = np.argsort(e)[:12]
print(f"미국 주식이 가장 나빴던 12개월의 원/달러 평균 변화 {f[worst].mean() * 100:+.2f}%"
      f" (주식 평균 {e[worst].mean() * 100:+.1f}%)")

# ---- 비중 5%: 공분산·분산이 원화 환산으로 어떻게 바뀌나
w = 0.05
Pu = (1 - w) * (0.6 * e + 0.4 * b) + w * c
Pk = (1 - w) * (0.6 * k(e) + 0.4 * k(b)) + w * k(c)
cu, vu = np.cov(c, Pu)[0, 1], Pu.var(ddof=1)
ck, vk = np.cov(k(c), Pk)[0, 1], Pk.var(ddof=1)
print("\n비중 5% 분해(월 단위, x1e4)")
print(f"  달러: cov(BTC, P) {cu * 1e4:7.2f}  var(P) {vu * 1e4:6.2f}  배수 {cu / vu:.2f}")
print(f"  원화: cov(BTC, P) {ck * 1e4:7.2f}  var(P) {vk * 1e4:6.2f}  배수 {ck / vk:.2f}")
print(f"걸린 시간 {time.time() - t0:.1f}초")
