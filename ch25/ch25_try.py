"""25장 직접 해 볼 것: 비중 경로 함수와 vh8.port 를 표준 라이브러리로 옮겨,
가상 자료(가짜 142개월)에서 일정 비중과 나이에 따라 줄이는 경로를 비교한다.
실제 자료가 아니며 숫자는 실제 성과가 아니다.
"""
import math
import random
import statistics as st

SEED = 2025
N_LIFE, MONTHS, SAVE = 500, 720, 360
CO, CC = 0.0002, 0.002        # 주식·채권 0.02%, 비트코인 0.2% (vh8.py:19)


def fake_history(n=142, seed=SEED):
    """가짜 실질 월 수익 (주식, 채권, 비트코인). 실제 자료가 아니다."""
    rnd = random.Random(seed)
    out = []
    for _ in range(n):
        z1, z2, z3 = rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1)
        e = 0.0110 + 0.040 * z1
        b = 0.0010 + 0.015 * (0.2 * z1 + 0.98 * z2)
        c = 0.0400 + 0.200 * (0.35 * z1 + 0.94 * z3)
        out.append([e, b, max(c, -0.75)])
    return out


def equal_mean(hist):
    """비트코인 평균을 주식 평균으로 옮긴다(변동은 그대로) — vh8.scenarios 의 equal_mean."""
    me = st.mean(h[0] for h in hist)
    mc = st.mean(h[2] for h in hist)
    return [[h[0], h[1], h[2] - mc + me] for h in hist]


def sb_index(n, L, total, rnd):
    """정상 블록 부트스트랩 한 삶: 평균 블록 L개월, 원 표본 안에서 순환."""
    idx, cur = [], 0
    for t in range(n):
        if t == 0 or rnd.random() < 1.0 / L:
            cur = rnd.randrange(total)
        else:
            cur = (cur + 1) % total
        idx.append(cur)
    return idx


def path_w(name, t):
    """vh8.py:25-31 의 다섯 경로 가운데 셋."""
    if name == "fixed0":
        return 0.0
    if name == "fixed10":
        return 0.10
    if t < 240:                            # glide10
        return 0.10
    return 0.10 * (360 - t) / 120.0 if t < 360 else 0.0


def port(life, wpath):
    """vh8.port 의 한 삶 판: 직전 달 표류 비중과 목표의 차이에 비용(첫 매수 포함)."""
    r, pe, pb, pc = [], 0.0, 0.0, 0.0
    for t, (e, b, c) in enumerate(life):
        w = wpath[t]
        te, tb, tc = 0.6 * (1 - w), 0.4 * (1 - w), w
        gross = te * e + tb * b + tc * c
        cost = CO * (abs(te - pe) + abs(tb - pb)) + CC * abs(tc - pc)
        r.append(gross - cost)
        g1 = 1 + gross
        pe, pb, pc = te * (1 + e) / g1, tb * (1 + b) / g1, tc * (1 + c) / g1
    return r


def one_life(r, tau):
    W = 0.0
    for k in range(SAVE):
        W = (W + 1.0 / 12.0) * (1 + r[k])
    idx, peak, dd = 1.0, 1.0, 0.0          # 은퇴 전 60개월(300~359) 최악 낙폭
    for k in range(300, 360):
        idx *= 1 + r[k]
        peak = max(peak, idx)
        dd = min(dd, idx / peak - 1)
    wd = 0.04 / 12.0 * W / (1.0 - tau)     # 은퇴 자산의 4%(세후), 고정액
    Wf, ruin = W, False
    for k in range(SAVE, MONTHS):
        Wf = (Wf - wd) * (1 + r[k])
        if Wf <= 0:
            ruin = True
            break
    return W, dd, ruin


def q(xs, p):
    s = sorted(xs)
    i = p * (len(s) - 1)
    lo = math.floor(i)
    return s[lo] + (s[min(lo + 1, len(s) - 1)] - s[lo]) * (i - lo)


def main():
    hist = fake_history()
    scen = {"history": hist, "equal_mean": equal_mean(hist)}
    print("가상 자료 142개월(월 평균): 주식 %.2f%%,"
          " 비트코인 %.2f%%(history), %.2f%%(equal_mean)" % (
        100 * st.mean(h[0] for h in hist), 100 * st.mean(h[2] for h in hist),
        100 * st.mean(h[2] for h in scen["equal_mean"])))
    paths = ("fixed0", "fixed10", "glide10")
    wp = {p: [path_w(p, t) for t in range(MONTHS)] for p in paths}
    g = wp["glide10"]
    print("glide10 비중: 0개월 %.3f | 239개월 %.3f | 300개월 %.3f"
          " | 359개월 %.4f | 360개월 %.3f" % (g[0], g[239], g[300], g[359], g[360]))
    rnd = random.Random(SEED + 1)
    lives = [sb_index(MONTHS, 6.0, 142, rnd) for _ in range(N_LIFE)]
    print(f"삶 {N_LIFE}개, 평균 블록 6개월")
    print("시나리오    경로      은퇴자산 중앙 하위10%  낙폭평균 낙폭>30%  바닥남 세0  세22%")
    ruin_sets = {}
    for sn, H in scen.items():
        for p in paths:
            Ws, dds, r0, r22 = [], [], [], []
            for li in lives:
                r = port([H[i] for i in li], wp[p])
                W, dd, ru0 = one_life(r, 0.0)
                _, _, ru22 = one_life(r, 0.22)
                Ws.append(W); dds.append(dd); r0.append(ru0); r22.append(ru22)
            ruin_sets[(sn, p)] = r0
            d30 = sum(d < -0.3 for d in dds) / N_LIFE
            print(f"{sn:<11} {p:<8} {st.median(Ws):>10.1f} {q(Ws, 0.1):>8.1f}"
                  f" {st.mean(dds):>8.1%} {d30:>7.1%}"
                  f" {sum(r0) / N_LIFE:>9.1%} {sum(r22) / N_LIFE:>6.1%}")
    a, b = ruin_sets[("history", "glide10")], ruin_sets[("history", "fixed0")]
    same = sum(x == y for x, y in zip(a, b))
    print(f"glide10 과 fixed0 의 바닥남이 삶마다 같은 수: {same}/{N_LIFE}")
    print("원래 책의 결과(2만 명):")
    for line in ("history     fixed0   중앙  80.1 하위10%  52.5 바닥남 1.74% 낙폭>30%  3.1%",
                 "history     fixed10  중앙 233.7 하위10% 108.9 바닥남 0.24% 낙폭>30%  8.7%",
                 "history     glide10  중앙 182.3 하위10%  92.8 바닥남 1.74% 낙폭>30%  3.7%",
                 "equal_mean  fixed10  중앙  82.8 하위10%  42.2 바닥남 8.77% 낙폭>30% 20.1%",
                 "equal_mean  glide10  중앙  82.5 하위10%  45.9 바닥남 1.74% 낙폭>30%  5.2%"):
        print("  " + line)


if __name__ == "__main__":
    main()
