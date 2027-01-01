"""26장 연습문제 풀이 확인: 원본 vi8.withdraw·vi8.shortfall_stats 를 읽기 전용으로 불러
손계산과 맞춰 본다.
사용: DIGITAL_ROOT=<book8_digital_asset 폴더> python ch26_ex.py
"""
import os
import sys
sys.stdout.reconfigure(encoding="utf-8")

sys.dont_write_bytecode = True
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV or not os.path.isdir(os.path.join(ROOT_ENV, "engine8")):
    print("DIGITAL_ROOT(book8_digital_asset 폴더)가 없습니다.")
    print("원본 엔진이 없으면 out/ 의 출력을 읽으세요.")
    sys.exit(0)
sys.path.insert(0, os.path.join(ROOT_ENV, "engine8"))

import numpy as np  # noqa: E402
import vi8 as V  # noqa: E402

# 문제 1: 수익 0, 자산 10, 생활비 1.2(월 0.1), 24개월
r0 = np.zeros((1, 24))
sh, Wf = V.withdraw(np.array([10.0]), r0, "fixed", 1.2, 0.0, 0.0, 24)
print("문제 1  잔액", round(float(Wf[0]), 6), "| 손계산 10 − 0.1×24 = 7.6 | 부족 합", sh.sum())
sh, Wf = V.withdraw(np.array([10.0]), r0, "fixed", 1.2, 0.6, 0.0, 24)
print("        안정 소득 0.6 이면 잔액", round(float(Wf[0]), 6), "| 손계산 10 − 0.05×24 = 8.8")

# 문제 2: 부족 통계 손계산
st = V.shortfall_stats(np.array([[0, 1, 1, 0, 2]], float), None)
print("문제 2 ", st)

# 문제 3: 고정 규칙에서 부족은 계좌가 빈 뒤에만 생긴다 → 부족 비중 = 바닥남 비중
rng = np.random.default_rng(3)
r = rng.normal(0.002, 0.04, (2000, 360))          # 가상 자료
sh, Wf = V.withdraw(np.full(2000, 60.0), r, "fixed", 3.2, 0.0, 0.0, 360)
ok = all(Wf[i] <= 1e-12 for i in range(2000) if (sh[i] > 1e-12).any())
print(f"문제 3  부족 있는 삶 {(sh > 1e-12).any(1).mean():.3f},"
      f" 바닥난 삶 {(Wf <= 1e-12).mean():.3f},"
      f" 부족 있는 삶은 모두 바닥났나: {ok}")

# 문제 4: 세금 22%, 수익 0, 자산 80, 생활비 3.2 — 몇 달 버티나
sh, Wf = V.withdraw(np.array([80.0]), np.zeros((1, 360)), "fixed", 3.2, 0.0, 0.22, 360)
print("문제 4  세금 22%: 부족 없는 달", int((sh[0] <= 1e-12).sum()),
      "| 손계산 80 ÷ (3.2/12/0.78) =", round(80 / (3.2 / 12 / 0.78), 1), "개월")
sh, Wf = V.withdraw(np.array([80.0]), np.zeros((1, 360)), "fixed", 3.2, 0.0, 0.0, 360)
print("        세금 없음: 부족 없는 달", int((sh[0] <= 1e-12).sum()),
      "| 손계산 80 ÷ (3.2/12) = 300개월")
