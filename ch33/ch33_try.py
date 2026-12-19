"""33장 직접 해 볼 것: 270칸을 세고, 화면의 칸 색 규칙과 판정기의 뼈대를 따라간다.

표준 라이브러리만 쓴다. 파일을 읽지 않는다.
(1) 묶음별 칸·판정 수는 저장된 결과를 ch33_real.py 로 센 값을 옮겨 적은 것이다.
(2) dl.js:115-118 의 cellState 와 core8.py:192-200 의 final_label 을 옮겨,
    두 값이 다를 때 화면 색이 어떻게 달라지는지 본다.
(3) core8.judge 의 판정 규칙(|d| - c*s >= 잣대, c = max-T 95% 분위수)을
    작게 옮겨 가상 자료(정규분포 난수)에서 돌린다. 실제 시장 자료가 아니다.
"""
import random
import statistics
import sys

sys.stdout.reconfigure(encoding="utf-8")   # python -I 는 PYTHONIOENCODING 을 무시한다

# (1) 묶음: (키, 책 장, 칸 수, 판정 수) — build_digitallab_data.py:22-25 의 순서
GROUPS = [("Q2a", 2, 18, 0), ("Q2b", 2, 6, 0), ("Q3", 3, 8, 4), ("Q4", 4, 42, 0),
          ("Q5a", 5, 4, 0), ("Q6a", 6, 4, 0), ("Q6b", 6, 16, 0), ("Q10", 10, 15, 0),
          ("Q13", 13, 4, 0), ("V1", 15, 4, 0), ("V2", 15, 4, 1), ("V3", 15, 8, 4),
          ("V4", 16, 4, 0), ("V5", 16, 2, 0), ("V6", 17, 105, 23), ("V7", 17, 8, 0),
          ("V10", 19, 18, 0)]
tot = sum(g[2] for g in GROUPS)
ver = sum(g[3] for g in GROUPS)
ok = "통과" if (tot, ver) == (270, 32) else "실패"
print(f"(1) 합계: 칸 {tot}, 기본이 아닌 판정 {ver}  -> assert(270, 32) {ok}")
bych = {}
for g, ch, n, v in GROUPS:
    a = bych.setdefault(ch, [0, 0])
    a[0] += n
    a[1] += v
items = [f"{c}:({a[0]},{a[1]})" for c, a in sorted(bych.items())]
print("    장별 (칸, 판정):", ", ".join(items[:6]))
print("                    ", ", ".join(items[6:]))
share = {g: v / ver for g, ch, n, v in GROUPS if v}
print("    판정 32칸의 출처:", ", ".join(f"{g} {v * 100:.0f}%" for g, v in share.items()))
print(f"    판정 비율: 전체 {ver / tot * 100:.1f}%, "
      f"17장 V6 을 빼면 {(ver - 23) / (tot - 105) * 100:.1f}%")


# (2) 화면의 칸 색
def final_label(l1, l2=None):
    """core8.py:192-200 을 옮김: S2 가 반대면 0, S2 가 구분 못 하면 S1 유지."""
    if l2 is None:
        return l1
    if l1 != 0 and l2 == -l1:
        return 0
    return l1


def cell_state(cell, choice):
    """dl.js:115-118 을 옮김. 'v' 는 기본 화면(final_label), 표본 이름이면 그 label."""
    if choice == "v":
        return cell["v"]
    r = cell["s"].get(choice)
    return None if r is None else r[4]


def colour(l):
    if l is None:
        return "빈칸"
    return "파랑" if l > 0 else "주황" if l < 0 else "회색"


print("\n(2) 표본 라벨 조합별 화면 색")
for l1, l2 in [(1, 1), (1, 0), (1, -1), (0, 1), (0, 0)]:
    cell = {"v": final_label(l1, l2),
            "s": {"S1": [0, 0, 0, 0, l1], "S2": [0, 0, 0, 0, l2]}}
    cols = [colour(cell_state(cell, k)) for k in ("v", "S1", "S2", "S9")]
    print(f"    S1={l1:+d} S2={l2:+d} | 기본 {cols[0]}  S1 고름 {cols[1]}  "
          f"S2 고름 {cols[2]}  없는 표본 {cols[3]}")


# (3) 판정기의 뼈대: 한 가족 m 개 비교, 평균 차이의 부트스트랩, max-T 임계값
def judge(d, D, sesoi):
    m, B = len(d), len(D)
    s = [statistics.stdev([D[b][i] for b in range(B)]) for i in range(m)]
    cen = [statistics.median([D[b][i] for b in range(B)]) for i in range(m)]
    mx = sorted(max(abs(D[b][i] - cen[i]) / s[i] for i in range(m)) for b in range(B))
    c = mx[min(B - 1, int(0.95 * (B - 1) + 0.999999))]      # 95% 분위수(higher)
    lab = [0] * m
    for i in range(m):
        if abs(d[i]) - c * s[i] >= sesoi:
            lab[i] = 1 if d[i] > 0 else -1
    return lab, c, s


def one_world(rng, effects, n=60, B=199, sd=0.04, sesoi=0.004):
    m = len(effects)
    X = [[rng.gauss(e, sd) for e in effects] for _ in range(n)]
    d = [statistics.fmean(row[i] for row in X) for i in range(m)]
    D = []
    for _ in range(B):
        idx = [rng.randrange(n) for _ in range(n)]
        D.append([statistics.fmean(X[j][i] for j in idx) for i in range(m)])
    return judge(d, D, sesoi), d


rng = random.Random(20261008)
(lab, c, s), d = one_world(rng, [0.0, 0.004, 0.008, 0.016])
print("\n(3) 가상 세계 하나(참 효과 0, 0.4, 0.8, 1.6%p, 잣대 0.4%p, 60개월, B=199)")
print(f"    c = {c:.3f}  (가족 4칸의 max-T 95% 분위수, 한 칸 기준 1.96보다 크다)")
for i in range(4):
    lo, hi = (d[i] - c * s[i]) * 100, (d[i] + c * s[i]) * 100
    print(f"    칸{i + 1}: d={d[i] * 100:+.2f}  구간[{lo:+.2f}, {hi:+.2f}]  라벨 {lab[i]:+d}")

CASES = [("참 효과 모두 0", [0.0] * 4),
         ("참 효과 모두 잣대와 같음(0.4)", [0.004] * 4),
         ("참 효과 모두 잣대의 4배(1.6)", [0.016] * 4)]
for name, eff in CASES:
    R, anyv, cells_v = 60, 0, 0
    for _ in range(R):
        (lab, c, s), d = one_world(rng, eff)
        anyv += any(lab)
        cells_v += sum(1 for x in lab if x)
    print(f"    {name}: 판정이 하나라도 난 세계 {anyv}/{R}, "
          f"판정 칸 비율 {cells_v / (4 * R) * 100:.1f}%")
