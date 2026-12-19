"""18장 민감도: 인출률, 믿음(시나리오), 블록 길이를 바꿔 은퇴 시뮬레이션을
다시 돌린다.

본계산과 같은 씨앗(43)의 재표집 지수에서 앞 5,000개 인생만 쓴다
(본계산은 20,000개). 계산 본문은 ch18_real.py 의 life()를 쓴다.
  환경 변수 DIGITAL_ROOT = book8_digital_asset 폴더
"""
import os
import sys
import time

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ch18_real as R  # noqa: E402  (DIGITAL_ROOT 확인은 여기서 한다)
import numpy as np  # noqa: E402

C, E = R.C, R.E
t0 = time.time()
X, cal, idx = E.panel()
n = len(X)
S = R.scenarios(X)
real = S["history"]
lg_b, lg_e = np.log1p(real[:, 3]), np.log1p(real[:, 0])
# 추가 믿음 두 가지: 평균 초과분의 절반만 번다 / 기하 성장률이 주식과 같다
half = real.copy()
half[:, 3] = real[:, 3] - 0.5 * (real[:, 3].mean() - real[:, 0].mean())
geo = real.copy()
geo[:, 3] = (1 + real[:, 3]) * np.exp(lg_e.mean() - lg_b.mean()) - 1
S2 = {"history": real, "half": half, "equal_mean": S["equal_mean"],
      "equal_geo": geo}


def geo_y(b):
    return (np.exp(np.log1p(b).mean() * 12) - 1) * 100


print("(가) 믿음별 비트코인 실질 수익: 연 산술 평균(월x12) / 연 기하 성장률")
for k, v in S2.items():
    b = v[:, 3]
    print(f"    {k:10s} 산술 {b.mean() * 1200:7.2f}%   기하 {geo_y(b):7.2f}%")
print(f"    참고 주식: 산술 {real[:, 0].mean() * 1200:.2f}%"
      f"  기하 {geo_y(real[:, 0]):.2f}%")

M = 5000
IDX = C.sb_index(720, 20000, E.L_BLOCK, C.rng_for(43, 0, 0, 0), total=n)[:M]
WS = (0.0, 0.05, 0.10, 0.15)
TWO = {"history": real, "equal_mean": S["equal_mean"]}


def ruin_tbl(Sx, Ix, rate=0.04):
    return {k: [R.life(v[Ix], w, rate)[0].mean() * 100 for w in WS]
            for k, v in Sx.items()}


def row(v):
    return " ".join(f"{x:5.2f}" for x in v)


print("(나) 믿음 네 가지 x 비중, 바닥날 확률(%, 인생 5,000개, 인출 4%)")
print("    믿음        비중 0%   5%   10%   15%")
for k, v in ruin_tbl(S2, IDX).items():
    print(f"    {k:10s}  {row(v)}")

print("(다) 인출률별 바닥날 확률(%, 비중 0/5/10/15%)")
for rate in (0.03, 0.04, 0.05):
    t = ruin_tbl(TWO, IDX, rate)
    print(f"    인출 {rate * 100:.0f}%: history {row(t['history'])}"
          f" | equal_mean {row(t['equal_mean'])}")

print("(라) 평균 블록 길이별 바닥날 확률(%, 같은 씨앗으로 지수를 새로 뽑음)")
for L in (3.0, 6.0, 12.0):
    I2 = C.sb_index(720, M, L, C.rng_for(43, 0, 0, 0), total=n)
    t = ruin_tbl(TWO, I2)
    print(f"    L={L:4.0f}: history {row(t['history'])}"
          f" | equal_mean {row(t['equal_mean'])}")
print(f"실행 시간 {time.time() - t0:.0f}초")
