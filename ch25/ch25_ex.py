"""25장 연습문제 풀이 확인: 원본 vh8.PATHS·vh8.port 를 읽기 전용으로 불러 손계산과 맞춰 본다.
사용: DIGITAL_ROOT=<book8_digital_asset 폴더> python ch25_ex.py
"""
import os
import sys

sys.dont_write_bytecode = True
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV or not os.path.isdir(os.path.join(ROOT_ENV, "engine8")):
    print("DIGITAL_ROOT(book8_digital_asset 폴더)가 없습니다.")
    print("원본 엔진이 없으면 out/ 의 출력을 읽으세요.")
    sys.exit(0)
sys.path.insert(0, os.path.join(ROOT_ENV, "engine8"))

import numpy as np  # noqa: E402
import vh8 as H  # noqa: E402

t = np.arange(720)
g = np.asarray(H.PATHS["glide10"](t), float)
print("문제 1  glide10 의 330개월 비중:", round(g[330], 6),
      "| 손계산 0.10 × 30/120 =", 0.10 * 30 / 120)

# 문제 2: 인출액이 은퇴 자산에 비례하면 바닥남은 자산 크기와 무관하다
rng = np.random.default_rng(7)
r = rng.normal(0.003, 0.05, (1000, 360))      # 가상 자료


def ruin(W0):
    wd = 0.04 / 12 * W0
    W = W0.copy()
    bad = np.zeros(len(W0), bool)
    for k in range(360):
        W = (W - wd) * (1 + r[:, k])
        bad |= W <= 0
        W = np.where(bad, 0, W)
    return bad


a, b = ruin(np.full(1000, 80.0)), ruin(np.full(1000, 182.0))
print("문제 2  은퇴 자산 80 과 182 의 바닥남 비율:", a.mean(), b.mean(),
      "| 삶마다 같은가:", bool((a == b).all()))

# 문제 3·4: 수익이 모두 0 인 세계에서 port 가 빼는 것은 비용뿐이다
Z = np.zeros((1, 720, 4))
for pn in ("fixed10", "glide10"):
    rr = H.port(Z, np.asarray(H.PATHS[pn](t), float))[0]
    print(f"문제 3  {pn} 첫 달 비용 {-rr[0]:.6f}"
          f" | 손계산 0.0002×0.9 + 0.002×0.1 = {0.0002 * 0.9 + 0.002 * 0.1:.6f}")
    print(f"문제 4  {pn} 240~359개월 비용 합 {abs(rr[240:360].sum()):.6f}"
          f" | 손계산 (0.002 + 0.0002) × 0.10 = {0.0022 * 0.1:.6f}")
