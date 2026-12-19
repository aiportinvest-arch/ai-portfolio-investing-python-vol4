"""35장 민감도: 원화 - 달러 위험 배수 차이가 무엇에 따라 움직이나.

(1) 비중 5% 칸의 공분산·분산을 원화 환산 성분별로 나눈다.
(2) 환율 변화의 순서를 섞어(분산은 그대로, 자산과의 상관만 없앰) 차이를 다시 잰다.
(3) 환율 변화를 0배·2배로 바꾼다.
(4) 평균 블록 길이 3·6·12개월, (5) 앞 절반·뒤 절반 표본에서 판정기를 다시 돌린다.
등록한 판정은 블록 6, 전체 142개월 하나뿐이고, 나머지는 '만약' 계산이다.
원본 함수만 읽기 전용으로 쓴다. DIGITAL_ROOT 필요.
"""
import os
import sys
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

X = K.panel2().to_numpy(float)
n = len(X)
e, b, c, f = X[:, 0], X[:, 1], X[:, 2], X[:, 3]

# (1) 비중 5% 분해: x' = (1+x)(1+f)-1 = x + f + x*f
w = 0.05
P = (1 - w) * (0.6 * e + 0.4 * b) + w * c
Pk = (1 - w) * (0.6 * ((1 + e) * (1 + f) - 1) + 0.4 * ((1 + b) * (1 + f) - 1)) \
    + w * ((1 + c) * (1 + f) - 1)
ck = (1 + c) * (1 + f) - 1


def cv(x, y):
    return np.cov(x, y)[0, 1] * 1e4


print("(1) 비중 5%, 월 단위 x1e4. 원화 수익 = 달러 수익 + f + (곱 항)")
print(f"  cov(BTC, P) 달러 {cv(c, P):6.2f} | + cov(BTC, f) {cv(c, f):+6.2f}"
      f" + cov(f, P) {cv(f, P):+6.2f} + var(f) {cv(f, f):+6.2f}")
print(f"     합 {cv(c, P) + cv(c, f) + cv(f, P) + cv(f, f):6.2f}"
      f" (곱 항까지 넣은 실제 원화 값 {cv(ck, Pk):6.2f})")
print(f"  var(P)      달러 {cv(P, P):6.2f} | + 2cov(f, P) {2 * cv(f, P):+6.2f}"
      f" + var(f) {cv(f, f):+6.2f}")
print(f"     합 {cv(P, P) + 2 * cv(f, P) + cv(f, f):6.2f}"
      f" (실제 원화 값 {cv(Pk, Pk):6.2f})")


def diff_for(fx):
    Y = X.copy()
    Y[:, 3] = fx
    return K.rm_diff(Y)


names = [f"{x * 100:g}%" for x in K.W8]
print("\n(2)(3) 점추정 d(원화 - 달러), 비중별")
print("  경우              " + " ".join(f"{x:>6s}" for x in names))
rows = [("실제 f", f), ("f 0배", 0 * f), ("f 2배", 2 * f)]
rs = np.random.default_rng(7)
perm = np.mean([diff_for(f[rs.permutation(n)]) for _ in range(200)], axis=0)
for lab, fx in rows:
    print(f"  {lab:16s}" + " ".join(f"{x:+6.2f}" for x in diff_for(fx)))
print(f"  {'f 순서 섞기(200회)':14s}" + " ".join(f"{x:+6.2f}" for x in perm))


def run(Y, L):
    m = len(Y)
    rng = C.rng_for(K.Q2, 0, 0, 0)
    d, D = K.stats(2, Y, C.sb_index(m, K.B_MAIN, L, rng))
    j = C.judge(d, D, K.SESOI2)
    lo, hi = d - j["c"] * j["s"], d + j["c"] * j["s"]
    return d, lo, hi, j["c"], j["label"]


print("\n(4)(5) 판정기 다시 돌리기. 칸 = d [lo, hi], 비중 0.5%·5%·15%. *는 등록값")
cases = [("블록 3", X, 3.0), ("블록 6*", X, 6.0), ("블록 12", X, 12.0),
         ("앞 71개월", X[:71], 6.0), ("뒤 71개월", X[71:], 6.0)]
for lab, Y, L in cases:
    d, lo, hi, cc, lab_ = run(Y, L)
    cells = " ".join(f"{d[i]:+.2f}[{lo[i]:+.2f},{hi[i]:+.2f}]" for i in (0, 4, 7))
    nb = int(((lo > -0.5) & (hi < 0.5)).sum())
    print(f"  {lab:8s} c={cc:.2f} {cells} 판정{int((lab_ != 0).sum())} 띠안{nb}")
