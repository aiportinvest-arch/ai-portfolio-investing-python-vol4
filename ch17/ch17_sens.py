"""17장 민감도: 잣대, 블록 길이, 가족 범위, 훈련 길이, 비용을 바꿔
V6/V7 을 다시 돌린다.

원본 ce8/core8 함수를 읽기 전용으로 쓴다. 모듈 상수(TRAIN, CC)는
메모리에서만 바꾸고 파일은 건드리지 않는다.
  환경 변수 DIGITAL_ROOT = book8_digital_asset 폴더
"""
import os
import sys
import tempfile
import time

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


def nlab(j):
    return int((j["label"] != 0).sum())


# (가) 잣대만 바꾸기: 같은 부트스트랩(씨앗 41, 1999개)
rng = C.rng_for(E.QI["V6"], 0, 0, 0)
IDX = C.sb_index(n, E.B_MAIN, E.L_BLOCK, rng)
d, D = E.v6_stats(X, IDX)
print("(가) 잣대별 V6 판정 칸 수(105칸 중)")
for y in [0.0, 0.0025, 0.005, 0.01, 0.02]:
    print(f"    잣대 ±{y * 100:.2f}%p -> 판정 {nlab(C.judge(d, D, y)):3d}칸")

# (나) 평균 블록 길이만 바꾸기: 같은 씨앗, 잣대 0.25%p
print("(나) 평균 블록 길이별 V6 판정 칸 수")
for L in [3.0, 6.0, 12.0, 24.0]:
    I2 = C.sb_index(n, E.B_MAIN, L, C.rng_for(E.QI["V6"], 0, 0, 0))
    j2 = C.judge(*E.v6_stats(X, I2), E.YARD)
    print(f"    L={L:4.0f}개월 -> 판정 {nlab(j2):3d}칸, c = {j2['c']:.3f}")

# (다) 처음 등록한 17단계(8, 10 포함) 가족으로 판정하면
d3, D3 = E.v6_stats(X, IDX, gl=E.GAMMAS)
j3 = C.judge(d3, D3, E.YARD)
nm3 = E.v6_names(E.GAMMAS)
print(f"(다) 17단계 가족(119칸): 판정 {nlab(j3)}칸, c = {j3['c']:.3f}")
for k in ["g8_w5", "g10_w5", "g10_w15"]:
    i = nm3.index(k)
    lo = d3[i] - j3["c"] * j3["s"][i]
    hi = d3[i] + j3["c"] * j3["s"][i]
    print(f"    {k:8s} 추정 {d3[i] * 100:+5.2f}"
          f" 구간 [{lo * 100:+6.2f}, {hi * 100:+6.2f}] 라벨 {j3['label'][i]}")

# (라) 표본 밖 훈련 길이(점추정만)
print("(라) 훈련 길이별 표본 밖 CE - 60/40 (점추정, 연 %p)")
print("    TRAIN  고른 규칙: γ2, 4, 6.5, 10 | 고정 5%: γ2, 4, 6.5, 10")
keep = E.TRAIN
for tr in [36, 48, 60, 84]:
    E.TRAIN = tr
    v = E.v7_one(X[None], cal)[0] * 100
    print(f"    {tr:4d}  " + " ".join(f"{x:+6.2f}" for x in v[:4])
          + " | " + " ".join(f"{x:+6.2f}" for x in v[4:]))
E.TRAIN = keep

# (마) 비트코인 거래 비용(편도) 바꾸기: V6 점추정, 위험회피 4
print("(마) 비트코인 편도 비용별 V6 점추정(위험회피 4)")
keep = E.CC
nm6 = E.v6_names()
zero = np.zeros((1, n), dtype=np.int64)
for cc in [0.0, 0.002, 0.01, 0.02]:
    E.CC = cc
    dz, _ = E.v6_stats(X, zero)
    a, b = dz[nm6.index("g4_w5")] * 100, dz[nm6.index("g4_w15")] * 100
    print(f"    비용 {cc * 100:4.1f}% -> w5 {a:+5.2f}, w15 {b:+5.2f}")
E.CC = keep
print(f"실행 시간 {time.time() - t0:.0f}초")
