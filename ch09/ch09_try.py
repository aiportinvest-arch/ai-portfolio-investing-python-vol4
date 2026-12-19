"""9장 직접 해 볼 것: ETF 대 직접 보유(desc8._q9_path 를 순수 파이썬으로 옮김).

표준 라이브러리만 쓴다. 월 수익은 가상 자료(합성)(정규분포로 만든 142개월)이며 실제 시장 자료가 아니다.
그 142개월에서 정상 블록 부트스트랩(평균 블록 6개월)으로 10년(120개월) 경로를 뽑고,
여섯 시나리오에 같은 경로와 같은 실패 난수를 쓴다(공통 난수).
"""

import random
import sys
import statistics

SEED = 20261008
N_MONTHS, T, NPATHS, L_BLOCK = 142, 120, 3000, 6.0

# (연 보수, 가상자산 편도 비용, 연 보관 실패 확률, 실패 시 손실) — desc8.py:70-74 와 같은 값
Q9_SCEN = {
    "E1": (0.0025, 0.0002, 0.0, 0.0),
    "E2": (0.0012, 0.0002, 0.0, 0.0),
    "D1": (0.0, 0.005, 0.0, 0.0),
    "D2": (0.0, 0.005, 0.005, 1.0),
    "D3": (0.0, 0.005, 0.02, 0.5),
    "D4": (0.0, 0.005, 0.02, 1.0),
}


def synth(rng):
    """합성 월 수익 (주식, 채권, 비트코인). 비트코인은 -90% 아래로 내려가지 않게 자른다."""
    out = []
    for _ in range(N_MONTHS):
        eq = rng.gauss(0.008, 0.043)
        bd = rng.gauss(0.003, 0.020)
        bt = max(rng.gauss(0.040, 0.220), -0.9)
        out.append((eq, bd, bt))
    return out


def sb_index(n, total, rng):
    """정상 블록 부트스트랩 지수 하나: 매달 1/L 확률로 새 블록을 시작한다(core8.sb_index 와 같은 생각)."""
    idx = []
    pos = 0
    for t in range(n):
        if t == 0 or rng.random() < 1.0 / L_BLOCK:
            pos = rng.randrange(total)
        else:
            pos = (pos + 1) % total
        idx.append(pos)
    return idx


def q9_path(X, idx, fee, ccost, pf, lf, U):
    """desc8._q9_path 를 줄마다 옮김. 시작 달은 1월(cal = t % 12), 분기 말(3·6·9·12월)에 57/38/5 로 되돌린다."""
    h0, h1, h2 = 0.57, 0.38, 0.05
    c0 = 0.95 * 0.0002 + 0.05 * ccost
    h0 *= 1 - c0
    h1 *= 1 - c0
    h2 *= 1 - c0
    nfail = 0
    for t in range(len(idx)):
        r = X[idx[t]]
        h0 *= 1 + r[0]
        h1 *= 1 + r[1]
        h2 *= 1 + r[2] - fee / 12
        if U[t] < pf / 12:
            h2 *= 1 - lf
            nfail += 1
        V = h0 + h1 + h2
        if (t % 12) % 3 == 2:
            n0, n1, n2 = 0.57 * V, 0.38 * V, 0.05 * V
            cost = (abs(n0 - h0) + abs(n1 - h1)) * 0.0002 + abs(n2 - h2) * ccost
            sc = (V - cost) / V
            h0, h1, h2 = n0 * sc, n1 * sc, n2 * sc
    return h0 + h1 + h2, nfail


def q05(a):
    s = sorted(a)
    return s[int(0.05 * (len(s) - 1))]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    rng = random.Random(SEED)
    X = synth(rng)
    IDX = [sb_index(T, N_MONTHS, rng) for _ in range(NPATHS)]
    U = [[rng.random() for _ in range(T)] for _ in range(NPATHS)]
    W, F = {}, {}
    for k, (fee, cc, pf, lf) in Q9_SCEN.items():
        res = [q9_path(X, IDX[b], fee, cc, pf, lf, U[b]) for b in range(NPATHS)]
        W[k] = [w for w, _ in res]
        F[k] = [n for _, n in res]
    print(f"가상 자료(합성) {N_MONTHS}개월, 10년 경로 {NPATHS}개, 씨앗 {SEED}")
    print("시나리오  중앙 비율  5% 비율   실패 경로 비율")
    for k in Q9_SCEN:
        ratio = [a / b for a, b in zip(W[k], W["E1"])]
        share = sum(1 for n in F[k] if n > 0) / NPATHS
        print(
            f"{k:<8} {statistics.median(ratio):9.4f} {q05(ratio):9.4f}"
            f" {share * 100:8.1f}%"
        )
    # D4 를 실패 횟수별로 나눠 본다
    ratio4 = [a / b for a, b in zip(W["D4"], W["E1"])]
    print("D4 실패 횟수별: 횟수, 경로 비율, 그 안의 중앙 비율")
    for n in range(0, 4):
        grp = [r for r, f in zip(ratio4, F["D4"]) if f == n]
        if grp:
            print(
                f"  {n}회  {len(grp) / NPATHS * 100:5.1f}% "
                f" {statistics.median(grp):.4f}"
            )
    for p in (0.005, 0.02):
        th = 1 - (1 - p / 12) ** T
        print(
            f"연 {p * 100:g}% 실패가 10년에 한 번이라도 일어날 확률(이론):"
            f" {th * 100:.1f}%"
        )


if __name__ == "__main__":
    main()
