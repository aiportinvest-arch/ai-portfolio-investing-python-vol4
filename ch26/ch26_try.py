"""26장 직접 해 볼 것: 비트코인 평균을 네 수준으로 옮기고(vi8.level_returns),
모두가 같은 생활비 S 를 고정 실질 인출로 맞출 때(vi8.withdraw "fixed")
부족이 한 달이라도 있는 삶의 비중을 잰다.
표준 라이브러리, 가상 자료(가짜 142개월). 실제 자료가 아니며 숫자는 실제 성과가 아니다.
"""
import random
import statistics as st

SEED = 2026
N_LIFE = 500
CO, CC = 0.0002, 0.002
LEVELS = {"below": -0.5, "equal": 0.0, "half": 0.5, "history": 1.0}


def fake_history(n=142, seed=SEED):
    rnd = random.Random(seed)
    out = []
    for _ in range(n):
        z1, z2, z3 = rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1)
        e = 0.0100 + 0.040 * z1
        b = 0.0010 + 0.015 * (0.2 * z1 + 0.98 * z2)
        c = max(0.040 + 0.200 * (0.35 * z1 + 0.94 * z3), -0.70)
        out.append([e, b, c])
    return out


def level_returns(hist):
    """비트코인 평균 = 주식 평균 + f × (역사의 초과분). 변동은 그대로 (vi8.py:35-47)."""
    me = st.mean(h[0] for h in hist)
    mc = st.mean(h[2] for h in hist)
    e_hist = mc - me
    out = {}
    for lv, f in LEVELS.items():
        R = [[h[0], h[1], h[2] - mc + me + f * e_hist] for h in hist]
        assert min(1 + r[2] for r in R) > 0.2, lv       # −80% 보다 나쁜 달이 생기면 멈춘다
        out[lv] = R
    return out, e_hist, me


def sb_index(n, L, total, rnd):
    idx, cur = [], 0
    for t in range(n):
        if t == 0 or rnd.random() < 1.0 / L:
            cur = rnd.randrange(total)
        else:
            cur = (cur + 1) % total
        idx.append(cur)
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


def accumulate(r):
    W = 0.0
    for k in range(360):
        W = (W + 1.0 / 12.0) * (1 + r[k])
    return W


def withdraw_fixed(W, r, S, I, tau):
    """vi8.withdraw 고정 규칙의 한 삶 판. 반환: 부족한 달 수, 누적 부족액."""
    need = (S - I) / 12.0
    months, cum = 0, 0.0
    for t in range(360):
        pay = min(need / (1.0 - tau), W)
        short = max(need - pay * (1.0 - tau), 0.0)
        if short > 1e-12:
            months += 1
            cum += short
        W = (W - pay) * (1 + r[360 + t])
    return months, cum


def main():
    hist = fake_history()
    LV, e_hist, me = level_returns(hist)
    print(f"가상 자료: 주식 평균 {me:.2%}/월, 비트코인 초과분 {e_hist:.2%}/월")
    for lv, f in LEVELS.items():
        m = st.mean(r[2] for r in LV[lv])
        print(f"  수준 {lv:<8} f={f:+.1f}: 비트코인 평균 {m:+.2%}/월")
    rnd = random.Random(SEED + 1)
    lives = [sb_index(720, 6.0, 142, rnd) for _ in range(N_LIFE)]
    W0 = [accumulate(port([LV["equal"][i] for i in li], 0.0)) for li in lives]
    S = 0.04 * st.median(W0)
    print(f"생활비 S = 비트코인 없는 은퇴 자산 중앙값 {st.median(W0):.1f} × 4% = {S:.3f}"
          "(납입액 몇 년치)")
    print("  S 는 모든 비중·수준에 같다")
    print("부족이 한 달이라도 있는 삶의 비중  [소득0·세0 / 소득0·세22% / 소득50%·세22%]")
    for lv in LEVELS:
        row = []
        for w in (0.0, 0.05):
            cnt = [0, 0, 0]
            for li in lives:
                r = port([LV[lv][i] for i in li], w)
                W = accumulate(r)
                for j, (I, tau) in enumerate(((0.0, 0.0), (0.0, 0.22), (0.5 * S, 0.22))):
                    m, _ = withdraw_fixed(W, r, S, I, tau)
                    cnt[j] += m > 0
            row.append(f"w{w:.0%} " + "/".join(f"{c / N_LIFE:5.1%}" for c in cnt))
        print(f"  {lv:<8} " + "   ".join(row))
    print("원래 책의 결과(2만 명): S = 3.20, 초과분 4.23%/월")
    for line in ("below    w0  9.51/23.69/ 1.05   w5 35.67/55.23/10.62",
                 "equal    w0  9.51/23.69/ 1.05   w5 13.13/26.67/ 2.48",
                 "half     w0  9.51/23.69/ 1.05   w5  3.38/ 8.70/ 0.47",
                 "history  w0  9.51/23.69/ 1.05   w5  0.61/ 1.98/ 0.04"):
        print("  " + line)


if __name__ == "__main__":
    main()
