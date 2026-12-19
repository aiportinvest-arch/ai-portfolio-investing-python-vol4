"""24장 직접 해 볼 것: 고정 인출에 세금을 붙이고, 남은 연수 배분형 인출과 견준다.

표준 라이브러리만 쓴다. 142개월의 '가짜 역사'는 정규분포로 만든 가상 자료이며 실제 성과가
아니다. 구조는 x8.retire_accounts 와 같다: 30년 저축(매달 1/12) → 30년 인출.
"""
import random
import sys

sys.stdout.reconfigure(encoding="utf-8")
rng = random.Random(43)
M, LIVES, L = 142, 1000, 6.0
# 가상 자료: 실질 월 수익(주식, 채권, 비트코인)
HIST = [(rng.gauss(0.006, 0.043), rng.gauss(0.001, 0.015), rng.gauss(0.035, 0.20))
        for _ in range(M)]
mean_eq = sum(h[0] for h in HIST) / M
mean_bt = sum(h[2] for h in HIST) / M
EQUAL = [(e, b, c - mean_bt + mean_eq) for e, b, c in HIST]     # 비트코인 평균 = 주식 평균


def sb_path(n=720):
    """정상 부트스트랩: 평균 길이 L 의 블록을 이어 붙인 지수 n 개."""
    out, pos = [], rng.randrange(M)
    for t in range(n):
        if t > 0 and rng.random() < 1.0 / L:
            pos = rng.randrange(M)
        out.append(pos)
        pos = (pos + 1) % M
    return out


PATHS = [sb_path() for _ in range(LIVES)]


def life(hist, path, w, taus):
    r = [0.6 * (1 - w) * hist[i][0] + 0.4 * (1 - w) * hist[i][1] + w * hist[i][2]
         for i in path]
    W = 0.0
    for t in range(360):
        W = (W + 1 / 12) * (1 + r[t])
    w360, ruined = W, []
    for tau in taus:                               # 고정 인출: 세후 4% → 총 4%/(1-세율)
        Wf, wd = w360, 0.04 / 12 * w360 / (1 - tau)
        for t in range(360, 720):
            Wf = (Wf - wd) * (1 + r[t])
            if Wf <= 0:
                break
        ruined.append(Wf <= 0)
    Wp, spend = w360, []                           # 남은 연수 배분형
    for k in range(30):
        a = Wp / (30 - k)
        spend.append(a)
        for m in range(12):
            Wp = max((Wp - a / 12) * (1 + r[360 + 12 * k + m]), 0.0)
    return w360, ruined, min(s / spend[0] for s in spend)


def p10(xs):
    return sorted(xs)[len(xs) // 10]


print("1) 세후 4% 를 쓰려면 꺼내야 하는 총액(은퇴 시점 자산 대비)")
for tau in (0.0, 0.10, 0.22, 0.32):
    print(f"   세율 {tau:>4.0%}: {0.04 / (1 - tau):.2%}")

print("2) 가상 자료, 1,000명: 바닥난 삶(%) 과 배분형의 최저 지출/첫해(하위 10%)")
print("   시나리오    비중  세율0 세율22 세율32 | 배분형 하위10%  은퇴 시점 중앙값")
for name, hist in (("history", HIST), ("equal_mean", EQUAL)):
    for w in (0.0, 0.10):
        res = [life(hist, p, w, (0.0, 0.22, 0.32)) for p in PATHS]
        rr = [100 * sum(x[1][j] for x in res) / LIVES for j in range(3)]
        med = sorted(x[0] for x in res)[LIVES // 2]
        print(f"   {name:<10} {w:>4.0%}  {rr[0]:>5.1f} {rr[1]:>6.1f} {rr[2]:>6.1f} |"
              f"       {p10([x[2] for x in res]):>6.1%}       {med:>7.1f}")

print("3) 원래 책의 결과(실제 자료, 2만 명; 24.5절에서 다시 계산)")
BOOK = {("history", 0): (1.7, 11.0, 86.4), ("history", 10): (0.2, 1.3, 85.7),
        ("equal_mean", 0): (1.7, 11.0, 86.4), ("equal_mean", 10): (8.8, 22.3, 70.0)}
for (name, w), (a, b, c) in BOOK.items():
    print(f"   {name:<10} w{w:<3} 세율0 {a:>4.1f}%  세율22 {b:>4.1f}%  배분형 하위10% {c}%")
