"""2장 직접 해 볼 것: 판정식 다시 계산하기와, 가짜 자료로 본 샤프 차이의 퍼짐.

표준 라이브러리만. 파일·네트워크를 쓰지 않는다.
(1) 책의 저장된 결과에서 옮겨 적은 18칸의 d·s 와 가족 임계값 c 로 구간과 라벨을 다시 계산한다.
(2) 합성 월 자료 142개월(실제 자료 아님)로 정상 부트스트랩 999번을 돌려 샤프 차이의 퍼짐과
    세 칸 가족의 max-T 임계값 c 를 직접 만든다. 비용·리밸런싱은 생략(매달 목표 비중).
"""
import math
import random
import statistics as st

# ---------------------------------------------------------------- (1) 저장값으로 판정식
C_FAM = 2.50951                       # 저장된 가족 임계값(S1_BTC)
SESOI = 0.10
# 칸: (d, s) — results8/main/Q2a/S1_BTC/*.json 에서 옮겨 적음(소수 다섯째 자리 반올림)
SAVED = {
    "w1_M": (0.04617, 0.02876), "w1_Q": (0.06432, 0.03235), "w1_A": (0.11621, 0.05060),
    "w2_M": (0.08670, 0.05481), "w2_Q": (0.11964, 0.06077), "w2_A": (0.19583, 0.08282),
    "w3_M": (0.12161, 0.07807), "w3_Q": (0.16614, 0.08526), "w3_A": (0.24779, 0.10472),
    "w5_M": (0.17573, 0.11673), "w5_Q": (0.23525, 0.12406), "w5_A": (0.30131, 0.13439),
    "w7.5_M": (0.21870, 0.15317), "w7.5_Q": (0.28637, 0.15870), "w7.5_A": (0.32359, 0.16048),
    "w10_M": (0.24179, 0.18035), "w10_Q": (0.31142, 0.18384), "w10_A": (0.32760, 0.18076),
}


def label(d, s, c=C_FAM, sesoi=SESOI):
    """core8.judge 의 마지막 if: |d| − c·s ≥ 잣대 일 때만 방향 라벨."""
    if abs(d) - c * s >= sesoi:
        return 1 if d > 0 else -1
    return 0


print("(1) 저장값으로 다시 계산한 판정 (c = %.3f, 잣대 ±%.2f)" % (C_FAM, SESOI))
print(f"{'칸':8s}{'d':>8s}{'lo':>9s}{'hi':>8s}{'라벨':>5s}{'필요|d|':>9s}{'모자란 양':>10s}")
zero = 0
for k, (d, s) in SAVED.items():
    lo, hi = d - C_FAM * s, d + C_FAM * s
    need = C_FAM * s + SESOI
    lab = label(d, s); zero += lab == 0
    print(f"{k:8s}{d:+8.3f}{lo:+9.3f}{hi:+8.3f}{lab:5d}{need:9.3f}{need - abs(d):10.3f}")
print("라벨 0 인 칸:", zero, "/ 18")
print("필요한 |d| 범위: %.3f ~ %.3f" % (min(C_FAM * s + SESOI for d, s in SAVED.values()),
                                   max(C_FAM * s + SESOI for d, s in SAVED.values())))

# ---------------------------------------------------------------- (2) 합성 자료
rng = random.Random(20261008)
N = 142
eq, bd, tb, bt = [], [], [], []
for _ in range(N):
    z1, z2, z3 = rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1)
    eq.append(0.008 + 0.042 * z1)
    bd.append(0.002 + 0.018 * (0.1 * z1 + math.sqrt(1 - 0.01) * z2))
    # 가상 비트코인: 주식과 상관 0.3, 월 변동성 20%
    bt.append(0.045 + 0.20 * (0.30 * z1 + math.sqrt(1 - 0.09) * z3))
    tb.append(0.0012)


def sharpe(idx, w):
    ex = [(1 - w) * (0.6 * eq[t] + 0.4 * bd[t]) + w * bt[t] - tb[t] for t in idx]
    m, s = st.mean(ex), st.stdev(ex)
    return m / s * math.sqrt(12)


def sb_index(n, L, r):
    out = []
    for t in range(n):
        if t == 0 or r.random() < 1.0 / L:
            pos = r.randrange(n)
        else:
            pos = (pos + 1) % n
        out.append(pos)
    return out


W = [0.01, 0.05, 0.10]
base = list(range(N))
d = [sharpe(base, w) - sharpe(base, 0.0) for w in W]
Bn = 999
D = [[] for _ in W]
for b in range(Bn):
    idx = sb_index(N, 6.0, rng)
    s0 = sharpe(idx, 0.0)
    for i, w in enumerate(W):
        D[i].append(sharpe(idx, w) - s0)
s = [st.stdev(x) for x in D]
cen = [st.median(x) for x in D]
Mx = [max(abs(D[i][b] - cen[i]) / s[i] for i in range(len(W))) for b in range(Bn)]
Mx.sort()
c = Mx[math.ceil(0.95 * Bn) - 1]          # numpy quantile(method="higher") 와 같은 자리
print()
print("(2) 가상 자료(합성) 142개월, 정상 부트스트랩 %d회, 평균 블록 6개월" % Bn)
print("    가상 자료의 60/40 샤프 %.3f" % sharpe(base, 0.0))
for i, w in enumerate(W):
    q = sorted(D[i])
    print(f"    비중 {w:4.0%}: d {d[i]:+.3f}  표준편차 {s[i]:.3f}"
          f"  2.5~97.5% 분위 [{q[24]:+.3f}, {q[974]:+.3f}]")
    print(f"               동시구간 [{d[i] - c * s[i]:+.3f}, {d[i] + c * s[i]:+.3f}]"
          f"  라벨 {label(d[i], s[i], c)}")
print("    세 칸 가족의 max-T 95%% 분위수 c = %.3f  (칸 하나만 볼 때의 1.96 보다 크다)" % c)
one = sorted(abs(D[1][b] - cen[1]) / s[1] for b in range(Bn))[math.ceil(0.95 * Bn) - 1]
print("    5%% 칸 하나만의 95%% 분위수 = %.3f" % one)
