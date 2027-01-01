"""27장 연습문제 풀이 확인: 원본 vi8.withdraw·vl8.path_one 을 읽기 전용으로 불러
손계산과 맞춰 본다.
모든 문제는 수익 0·물가 0 의 세계(가상 자료)에서 출발 자산 80, 생활비 S = 3.2033 으로 푼다.
사용: DIGITAL_ROOT=<book8_digital_asset 폴더> python ch27_ex.py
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
import vl8 as L  # noqa: E402

S, W0 = 3.2033, 80.0
r0 = np.zeros((1, 360))

# 문제 1: 정률 규칙의 첫해 부족과 30년 누적 부족
sh, Wf = V.withdraw(np.array([W0]), r0, "rate", S, 0.0, 0.0, 360)
print(f"문제 1  첫해 부족 {sh[0, :12].sum():.4f} (손계산 S − 0.04×80 = {S - 3.2:.4f})")
print(f"        30년 누적 {sh.sum():.2f}, 남은 잔액 {Wf[0]:.2f}")

# 문제 2: 남은 연수 규칙 — 정의대로 마지막 날 0이 된다
sh, Wf = V.withdraw(np.array([W0]), r0, "finite", S, 0.0, 0.0, 360)
print(f"문제 2  잔액 {Wf[0]:.2e}, 바닥남 판정(<=1e-12) {bool(Wf[0] <= 1e-12)}")
print(f"        누적 부족 {sh.sum():.2f} (손계산 30 × (S − 80/30) = {30 * (S - W0 / 30):.2f})")

# 문제 3: 남은 연수 규칙에 세금 22% — 세전 인출이 1/0.78 배라 일찍 빈다
sh, Wf = V.withdraw(np.array([W0]), r0, "finite", S, 0.0, 0.22, 360)
empty = int(np.argmax(sh[0] >= S / 12.0 - 1e-12))
print(f"문제 3  세금 22%: 생활비를 전혀 못 받는 첫 달 {empty}, 마지막 잔액 {Wf[0]:.2e}")

# 문제 4: GK 변형 — 수익 0이면 인출률이 오르며 지출이 깎이고, 마지막 15년은 깎지 않는다
sp, bal = L.path_one("gk", np.zeros(360), np.zeros(360), S)
yearly = [sp[12 * k] / S for k in range(30)]
print("문제 4  해마다 지출 ÷ S:", " ".join(f"{y:.2f}" for y in yearly[:12]), "...")
cuts = [k for k in range(1, 30) if yearly[k] < yearly[k - 1] - 1e-12]
print(f"        삭감한 해 {cuts}, 마지막 잔액 {bal[-1]:.2f}")
