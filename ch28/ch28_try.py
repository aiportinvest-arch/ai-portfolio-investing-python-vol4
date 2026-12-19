"""28장 직접 해 볼 것: 같은 가짜 역사에서 생성기만 바꿔 실험 A
(30년 적립 → 고정 생활비 30년 인출)를
되풀이한다. 평균 블록 1·3·6·12개월과 표본 앞 절반·뒤 절반(vj8.py:66 의 여섯 생성기).
표준 라이브러리, 가상 자료(가짜 142개월, 앞 절반의 주식이 조금 더 좋게 만듦), 400명.
실제 자료가 아니며 숫자는 실제 성과가 아니다. 비트코인은 주식만큼 번다(같음 수준).
"""
import random
import statistics as st

SEED = 2041
N_LIFE = 400
CO, CC = 0.0002, 0.002


def fake_history(n=142, seed=SEED):
    rnd = random.Random(seed)
    out = []
    for t in range(n):
        z1, z2, z3 = rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1)
        e = (0.0110 if t < n // 2 else 0.0050) + 0.040 * z1     # 앞 절반이 더 좋다
        b = 0.0010 + 0.015 * (0.2 * z1 + 0.98 * z2)
        c = max(0.040 + 0.200 * (0.35 * z1 + 0.94 * z3), -0.70)
        out.append([e, b, c])
    me = st.mean(h[0] for h in out)
    mc = st.mean(h[2] for h in out)
    return [[e, b, c - mc + me] for e, b, c in out]        # 같음 수준: 전체 표본으로 맞춤


def sb_index(n, L, a, b, rnd):
    """평균 블록 L 의 정상 블록 부트스트랩. 표본 [a, b) 안에서만 뽑는다(vj8.py:69)."""
    total, idx, cur = b - a, [], 0
    for t in range(n):
        if t == 0 or rnd.random() < 1.0 / L:
            cur = rnd.randrange(total)
        else:
            cur = (cur + 1) % total
        idx.append(cur + a)
    return idx


def port(life, w):
    r, pe, pb, pc = [], 0.0, 0.0, 0.0
    te, tb, tc = 0.6 * (1 - w), 0.4 * (1 - w), w
    for e, b, c in life:
        gross = te * e + tb * b + tc * c
        r.append(gross - (CO * (abs(te - pe) + abs(tb - pb)) + CC * abs(tc - pc)))
        g1 = 1 + gross
        pe, pb, pc = te * (1 + e) / g1, tb * (1 + b) / g1, tc * (1 + c) / g1
    return r


def one_life(r, S):
    """vj8.cell_A 의 한 삶: 은퇴 자산과 부족 여부(세금 0)."""
    W = 0.0
    for k in range(360):
        W = (W + 1.0 / 12.0) * (1 + r[k])
    W360, need, short = W, S / 12.0, False
    for t in range(360):
        pay = min(need, W)
        short = short or need - pay > 1e-12
        W = (W - pay) * (1 + r[360 + t])
    return W360, short


def main():
    hist = fake_history()
    n = len(hist)
    h = n // 2
    for nm, sl in (("전체", hist), ("앞 절반", hist[:h]), ("뒤 절반", hist[h:])):
        print(f"{nm:<5} 주식 평균 {st.mean(x[0] for x in sl):+.2%}/월,"
              f" 비트코인 {st.mean(x[2] for x in sl):+.2%}/월")
    specs = [("block1", 1.0, 0, n), ("block3", 3.0, 0, n), ("block6", 6.0, 0, n),
             ("block12", 12.0, 0, n), ("first_half", 6.0, 0, h), ("second_half", 6.0, h, n)]
    rnd = random.Random(SEED + 1)
    lives6 = [sb_index(720, 6.0, 0, n, rnd) for _ in range(N_LIFE)]
    W0 = [one_life(port([hist[i] for i in li], 0.0), 1.0)[0] for li in lives6]
    S = 0.04 * st.median(W0)
    print(f"S = 블록 6·전체 표본의 비트코인 없는 은퇴 자산 중앙값 {st.median(W0):.2f}"
          f" × 4% = {S:.2f}")
    print("생성기        비중0 부족   비중5 부족   비트코인 없을 때 은퇴 자산")
    for j, (nm, L, a, b) in enumerate(specs):
        rnd = random.Random(SEED + 10 + j)                   # 생성기마다 다른 씨앗
        lives = [sb_index(720, L, a, b, rnd) for _ in range(N_LIFE)]
        res = {}
        for w in (0.0, 0.05):
            out = [one_life(port([hist[i] for i in li], w), S) for li in lives]
            res[w] = (sum(s for _, s in out) / N_LIFE, st.median(x for x, _ in out))
        print(f"{nm:<12} {res[0.0][0]:>10.1%} {res[0.05][0]:>12.1%} {res[0.0][1]:>14.1f}")
    print("원래 책(2만 명, 비트코인이 주식만큼 벌 때):")
    for line in ("block1        11.35%  12.80%  은퇴 자산  79.8",
                 "block3         9.03%  12.36%  은퇴 자산  79.8",
                 "block6         9.07%  12.76%  은퇴 자산  80.7",
                 "block12        7.96%  11.51%  은퇴 자산  80.6",
                 "first_half     0.005%  0.00%  은퇴 자산 103.1",
                 "second_half   40.41%  58.37%  은퇴 자산  62.4"):
        print("  " + line)


if __name__ == "__main__":
    main()
