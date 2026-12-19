"""33장 실제 자료로 돌려 보기: 저장된 결과에서 270칸 지도를 다시 만들어 센다.

원본 폴더는 환경 변수 DIGITAL_ROOT(book8_digital_asset 폴더)로 받는다. 원본에 쓰지 않는다.
사이트 코드 build_digitallab_data.py 는 DIGITAL_ROOT 의 이웃 폴더 book8_web 에서
읽기 전용으로 import 한다(main() 을 부르지 않으므로 cells.json 을 쓰지 않는다).
칸 만들기는 main() 의 63-86줄을 따른다. 더해서 (1) 표본별 label 차이,
(2) 판정 여유의 분포, (3) 한국어판 KE 12칸을 넣으면 몇 칸인지 본다.
"""
import json
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.dont_write_bytecode = True
DR = Path(os.environ.get("DIGITAL_ROOT", "_없음_"))
WEB = DR.parent / "book8_web"
if not ((DR / "writing" / "values").is_dir()
        and (WEB / "build_digitallab_data.py").is_file()):
    print("원본 엔진이 없으면 out/ 의 출력을 읽으세요.")
    sys.exit(0)
sys.path.insert(0, str(WEB))
import build_digitallab_data as BD  # noqa: E402  (읽기 전용)

VAL = DR / "writing" / "values" / "results_values_plus.json"
d = json.loads(VAL.read_text(encoding="utf-8"))

# ---- main() 63-86줄과 같은 칸 만들기(파일은 쓰지 않음)
cells, groups = [], []
for g, ch, row, cols in BD.GROUPS:
    if g.startswith("Q"):
        smp = d["r"][g]
        names = list(smp.keys())
        first = smp[names[0]]
        for k in BD.order_keys(g, list(first.keys())):
            by = {s: BD.rec(smp[s][k]) for s in names if k in smp[s]}
            fl = first[k].get("final_label", first[k].get("label", 0))
            cells.append({"g": g, "ch": ch, "k": k, "v": fl, "s": by})
        groups.append((g, ch, names))
    else:
        src = d["v"][g] if g in ("V1", "V2", "V3", "V4", "V5") else d["c"][g]
        for k in BD.order_keys(g, list(src.keys())):
            r = src[k]
            cells.append({"g": g, "ch": ch, "k": k, "v": r.get("label", 0),
                          "s": {"S": BD.rec(r)}})
        groups.append((g, ch, ["S"]))

tot, ver = len(cells), sum(1 for c in cells if c["v"])
same = "일치" if (tot, ver) == (270, 32) else "어긋남"
print(f"칸 {tot}, 기본이 아닌 판정 {ver}  (사이트 assert 270, 32 와 {same})")

print("\n[묶음별]  키  장  칸  판정(+1/-1)")
for g, ch, names in groups:
    cs = [c for c in cells if c["g"] == g]
    up = sum(1 for c in cs if c["v"] > 0)
    dn = sum(1 for c in cs if c["v"] < 0)
    print(f"  {g:4s} {ch:3d}  {len(cs):4d}  {up:3d}/{dn:d}   표본 {','.join(names)}")

bych = defaultdict(lambda: [0, 0])
for c in cells:
    bych[c["ch"]][0] += 1
    bych[c["ch"]][1] += bool(c["v"])
print("\n[장별] 장: (칸, 판정)")
items = [f"{k}: ({v[0]}, {v[1]})" for k, v in sorted(bych.items())]
print("  " + ", ".join(items[:6]))
print("  " + ", ".join(items[6:]))
part1 = sum(v[1] for k, v in bych.items() if k <= 13)
print(f"  1부 주 질문(2~13장) 판정 {part1}칸, 15~19장 보강 판정 {ver - part1}칸")

# ---- dl.js cellState: 표본을 고르면 label, 기본이면 final_label
qcells = [c for c in cells if c["g"].startswith("Q")]
diff_first = sum(1 for c in qcells if c["v"] != next(iter(c["s"].values()))[4])
diff_any = sum(1 for c in qcells
               if any(bool(r[4]) != bool(c["v"]) for r in c["s"].values()))
print(f"\n첫 표본 label 과 final_label 이 다른 칸: {diff_first}")
print(f"어느 표본이든 판정 여부가 final_label 과 다른 칸: {diff_any}")


# ---- 판정 여유: |d| - c*s - 잣대 (= lo - 잣대 또는 -hi - 잣대). 0 이상이면 판정
def margin(r):
    return max(r[1] - r[3], -r[2] - r[3])


def show(m, c):
    r = next(iter(c["s"].values()))
    print(f"  {c['g']:4s} {c['k']:12s} d={r[0]:+.4f} 구간[{r[1]:+.4f}, {r[2]:+.4f}]"
          f" 잣대 {r[3]:.4f} 여유 {m:+.4f}")


ms = [(margin(next(iter(c["s"].values()))), c) for c in cells]
print("\n판정에 가장 가까웠던 '입증 안 됨' 칸(여유가 0에 가까운 순):")
for m, c in sorted([x for x in ms if not x[1]["v"]], key=lambda x: -x[0])[:6]:
    show(m, c)
print("가장 아슬아슬하게 판정된 칸:")
for m, c in sorted([x for x in ms if x[1]["v"]], key=lambda x: x[0])[:5]:
    show(m, c)

# ---- 구간이 잣대 띠 안에 통째로 든 칸(동등성 쪽으로 읽을 수 있는 칸)
inside = [c for c in cells
          if (lambda r: r[1] > -r[3] and r[2] < r[3])(next(iter(c["s"].values())))]
cnt = dict(sorted(Counter(c["g"] for c in inside).items()))
print(f"\n구간 전체가 ±잣대 안에 든 칸: {len(inside)}  묶음별 {cnt}")

# ---- 한국어판 KE 12칸
ke = d["ke"]
yard = {"KE1": 0.02, "KE2": 0.5}
ke_cells = [(q, k, r) for q in ("KE1", "KE2") for k, r in ke[q].items()]
kv = sum(1 for q, k, r in ke_cells if r["label"])
print(f"\n한국어판 KE 칸 {len(ke_cells)} (판정 {kv}) -> 합치면 "
      f"{tot + len(ke_cells)}칸, 판정 {ver + kv}")
ke_in = [f"{q}:{k}" for q, k, r in ke_cells if -yard[q] < r["lo"] and r["hi"] < yard[q]]
print(f"KE 가운데 구간 전체가 ±잣대 안: {len(ke_in)}  {ke_in}")
