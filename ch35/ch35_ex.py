"""35장 연습문제 풀이 확인. 1·3번은 표준 라이브러리, 2·4번은 저장 결과(DIGITAL_ROOT)."""
import json
import os
import random
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

# 문제 1: 원화 수익
for r, f in ((-0.20, 0.05), (-0.08, 0.05), (0.10, -0.03)):
    print(f"[1] 달러 {r:+.0%}, 원/달러 {f:+.0%} -> 원화 {(1 + r) * (1 + f) - 1:+.1%}")


# 문제 3: 환율이 매달 같은 비율로 오르면 위험 배수 차이는?
def rm5(e, b, c, w=0.05):
    P = [(1 - w) * (0.6 * x + 0.4 * y) + w * z for x, y, z in zip(e, b, c)]
    mc, mp = sum(c) / len(c), sum(P) / len(P)
    return (sum((z - mc) * (p - mp) for z, p in zip(c, P))
            / sum((p - mp) ** 2 for p in P))


rng = random.Random(3)
e = [rng.gauss(0.01, 0.04) for _ in range(80)]
b = [rng.gauss(0.0, 0.02) for _ in range(80)]
c = [rng.gauss(0.02, 0.2) for _ in range(80)]
k = [lambda r: (1 + r) * 1.01 - 1][0]
d3 = rm5([k(x) for x in e], [k(x) for x in b], [k(x) for x in c]) - rm5(e, b, c)
print(f"[3] 환율 매달 +1% 고정: 원화 - 달러 위험 배수(비중 5%) = {d3:+.2e}")

DR = Path(os.environ.get("DIGITAL_ROOT", "_없음_"))
VAL = DR / "writing" / "values" / "results_values_plus.json"
if not VAL.is_file():
    print("원본 엔진이 없으면 out/ 의 출력을 읽으세요.")
    sys.exit(0)
ke = json.loads(VAL.read_text(encoding="utf-8"))["ke"]["KE2"]

# 문제 2: 구간이 ±0.5 안에 통째로 드는 칸, 그리고 그렇게 되는 잣대 배수
for t in ("w0p5", "w5", "w10", "w15"):
    r = ke[t]
    need = max(-r["lo"], r["hi"]) / 0.5
    print(f"[2] {t:5s} [{r['lo']:+.3f}, {r['hi']:+.3f}] 띠 안에 들려면 잣대 x{need:.2f}")

# 문제 4: 위험 몫 = 위험 배수 x 비중 (비중 5%, 달러 4.09, 원화 3.75 는 ch35_real 출력)
for name, m in (("달러", 4.09), ("원화", 3.75)):
    print(f"[4] {name}: 위험 몫 = {m} x 5% = {m * 0.05:.1%}")
