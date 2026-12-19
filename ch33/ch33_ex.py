"""33장 연습문제 풀이 확인. 저장된 결과를 읽기만 한다(DIGITAL_ROOT)."""
import json
import os
import sys
from pathlib import Path

DR = Path(os.environ.get("DIGITAL_ROOT", "_없음_"))
VAL = DR / "writing" / "values" / "results_values_plus.json"
if not VAL.is_file():
    print("원본 엔진이 없으면 out/ 의 출력을 읽으세요.")
    sys.exit(0)
d = json.loads(VAL.read_text(encoding="utf-8"))

# 문제 1: 3장 비중 5% 칸을 손으로 판정
r = d["r"]["Q3"]["S1_BTC"]["w5"]
lo = r["d"] - r["c"] * r["s"]
print(f"[1] Q3 w5: d={r['d']:.4f}, c={r['c']:.4f}, s={r['s']:.4f}"
      f" -> lo = d - c*s = {lo:.4f}, 잣대 {r['sesoi']}")
print(f"    lo >= 잣대 ? {lo >= r['sesoi']} (저장된 label {r['label']}),"
      f" 판정이 사라지는 잣대 배수 {lo / r['sesoi']:.3f} 초과")
for w in ("w0p5", "w1", "w2", "w3", "w5", "w7p5", "w10", "w15"):
    x = d["r"]["Q3"]["S1_BTC"][w]
    s2 = d["r"]["Q3"]["S2"][w]["label"]
    print(f"    {w:5s} 위험 배수 {x['rm']:.2f} [{x['rm_lo']:.2f}, {x['rm_hi']:.2f}]"
          f"  lo-2={x['lo']:+.3f}  라벨 {x['label']}  S2 라벨 {s2}")

# 문제 2: 기본 화면 대신 둘째 표본(S2) label 을 쓰면 파란 칸 수
blue_s2 = blue_v = 0
for g in ("Q2a", "Q2b", "Q3", "Q4"):
    smp = d["r"][g]
    for k, x in smp[list(smp.keys())[0]].items():
        blue_v += bool(x.get("final_label", x["label"]))
        if k in smp.get("S2", {}):
            blue_s2 += bool(smp["S2"][k]["label"])
print(f"[2] 두 표본 묶음(Q2a·Q2b·Q3·Q4)의 파란 칸: 기본 {blue_v}, S2 를 고르면 {blue_s2}")

# 문제 3: KE 12칸을 넣으면 판정 비율
print(f"[3] 32/270 = {32 / 270 * 100:.2f}%, 32/282 = {32 / 282 * 100:.2f}%")

# 문제 4: 17장 V6 판정 칸의 여유(lo - 잣대)
m = sorted(x["lo"] - x["sesoi"] for x in d["c"]["V6"].values() if x["label"])
print(f"[4] V6 판정 23칸의 여유: 최솟값 {m[0]:.5f}, 중앙값 {m[len(m) // 2]:.5f},"
      f" 최댓값 {m[-1]:.5f} (잣대 0.0025)")
print(f"    여유가 잣대의 10%(0.00025) 미만인 칸: {sum(1 for x in m if x < 0.00025)}")
