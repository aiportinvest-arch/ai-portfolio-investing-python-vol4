"""33장 민감도: 잣대를 바꾸면 270칸 가운데 판정이 몇 칸이 되나.

판정기 core8.judge 는 |d| - c*s >= 잣대 일 때 판정한다. 저장된 결과에는
구간 lo = d - c*s, hi = d + c*s 와 잣대가 함께 있으므로, 잣대에 배수 k 를 곱해
판정 수를 다시 셀 수 있다(c 는 max-T 분위수라 잣대와 무관하다).
등록한 판정은 k = 1 뿐이고, 나머지는 '만약' 계산이다. DIGITAL_ROOT 필요.
"""
import json
import os
import sys
from collections import defaultdict
from pathlib import Path

sys.dont_write_bytecode = True
DR = Path(os.environ.get("DIGITAL_ROOT", "_없음_"))
WEB = DR.parent / "book8_web"
if not ((DR / "writing" / "values").is_dir()
        and (WEB / "build_digitallab_data.py").is_file()):
    print("원본 엔진이 없으면 out/ 의 출력을 읽으세요.")
    sys.exit(0)
sys.path.insert(0, str(WEB))
import build_digitallab_data as BD  # noqa: E402

VAL = DR / "writing" / "values" / "results_values_plus.json"
d = json.loads(VAL.read_text(encoding="utf-8"))
rows = []   # (묶음, 장, lo, hi, 잣대) — 첫 표본(사이트 기본 화면과 같은 값)
for g, ch, row, cols in BD.GROUPS:
    if g.startswith("Q"):
        smp = d["r"][g]
        src = smp[list(smp.keys())[0]]
    else:
        src = d["v"][g] if g in ("V1", "V2", "V3", "V4", "V5") else d["c"][g]
    for k, r in src.items():
        rows.append((g, ch, r["lo"], r["hi"], r["sesoi"]))


def count(k):
    by = defaultdict(int)
    for g, ch, lo, hi, se in rows:
        if lo >= k * se or hi <= -k * se:
            by[ch] += 1
    return by


def inside(k):
    return sum(1 for g, ch, lo, hi, se in rows if lo > -k * se and hi < k * se)


K = [0.0, 0.25, 0.5, 0.75, 0.9, 1.0, 1.1, 1.25, 1.5, 2.0, 3.0]
chs = sorted({r[1] for r in rows})
print(f"칸 {len(rows)}개. 잣대 배수 k 별 판정 수(장별)와 구간이 ±k*잣대 안에 든 칸 수")
print("   k   합계 | " + " ".join(f"{c:>3d}" for c in chs) + " | 띠 안")
for k in K:
    by = count(k)
    line = " ".join(f"{by.get(c, 0):3d}" for c in chs)
    print(f"{k:5.2f} {sum(by.values()):5d} | {line} | {inside(k):4d}")

v6 = d["c"]["V6"]
print("\n17장 V6: 판정된 칸을 위험회피별로(비중 1·2·3·5·7.5·10·15%)")
for g in sorted({k.split("_")[0] for k in v6}, key=BD.gkey):
    ks = sorted([k for k in v6 if k.startswith(g + "_")], key=BD.wkey)
    print(f"  {g:6s} " + "".join("■" if v6[k]["label"] else "·" for k in ks))
print("■ = 판정, · = 입증 안 됨")
