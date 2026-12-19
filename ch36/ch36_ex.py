"""36장 연습문제 풀이 확인. 1·2번은 표준 라이브러리, 3·4번은 저장 결과(DIGITAL_ROOT)."""
import json
import math
import os
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

# 문제 1: 현지 통화 수익
for r, f, name in ((0.10, -0.02, "엔 2% 강세"), (-0.30, 0.04, "원 4% 약세"),
                   (-0.30, -0.03, "싱가포르달러 3% 강세")):
    print(f"[1] 비트코인 {r:+.0%}, {name}: 현지 수익 {(1 + r) * (1 + f) - 1:+.1%}")

# 문제 2: 근사식으로 본 변동성 차이(연, %p). sd_b 월 21.1%, 상관 -0.12
sb = 0.211
for sf in (0.0259, 0.0518, 0.104, 0.207):
    for rho in (-0.12, 0.0):
        loc = math.sqrt(sb * sb + sf * sf + 2 * rho * sb * sf)
        print(f"[2] 환율 월 변동 {sf:5.1%}, 상관 {rho:+.2f}: "
              f"차이 {(loc - sb) * math.sqrt(12) * 100:+6.2f}%p")

DR = Path(os.environ.get("DIGITAL_ROOT", "_없음_"))
VAL = DR / "writing" / "values" / "results_values_plus.json"
if not VAL.is_file():
    print("원본 엔진이 없으면 out/ 의 출력을 읽으세요.")
    sys.exit(0)
ke = json.loads(VAL.read_text(encoding="utf-8"))["ke"]["KE1"]

# 문제 3: 구간이 ±2%p 안에 통째로 드는 통화와 필요한 잣대 배수
for cur, r in ke.items():
    need = max(-r["lo"], r["hi"]) / 0.02
    print(f"[3] {cur}: [{r['lo'] * 100:+.2f}, {r['hi'] * 100:+.2f}]%p,"
          f" 띠 안에 들려면 잣대 x{need:.2f}")

# 문제 4: 최대 낙폭 차이(현지 - 달러), %p
for cur, r in ke.items():
    print(f"[4] {cur}: 현지 {r['max_drawdown_local'] * 100:.1f}%, 달러 "
          f"{r['max_drawdown_usd'] * 100:.1f}%, 차이 "
          f"{(r['max_drawdown_local'] - r['max_drawdown_usd']) * 100:+.1f}%p")
