"""29장 직접 해 볼 것: 정해진 시점의 손실(vj8.py 충격 실험을 표준 라이브러리로).

월 수익은 가상 자료다(정규분포로 만든 142개월, 실제 시장 자료가 아님).
1) 충격 달의 포트폴리오 수익을 산수로 보인다(다른 자산 수익은 0).
2) 가상 142개월에서 정상 블록 부트스트랩(평균 6개월)으로
   800개 삶 x 720개월을 뽑는다. 30년 저축(매달 1/12) 뒤 30년 고정 인출.
   생활비 S = 비트코인 없는 삶의 은퇴 자산 중앙값의 4%.
   비트코인 평균은 주식 평균과 같게 옮긴다(원본의 'equal' 수준).
   충격은 그 달 수익을 바꿔 넣는다(더하지 않음).
"""
import random
import statistics

SEED = 20261008
N_HIST, T, LIVES, L_BLOCK = 142, 720, 800, 6.0
CO, CC = 0.0002, 0.002     # vh8.py:19 회전율 비용(주식·채권, 비트코인)
SHOCKS = {"none": None, "m300": 300, "m366": 366, "m480": 480}


def synth(rng):
    """가상 실질 월 수익 (주식, 채권, 비트코인). 비트코인은 -80%에서 자른다."""
    h = []
    for _ in range(N_HIST):
        h.append([rng.gauss(0.007, 0.042), rng.gauss(0.001, 0.018),
                  max(rng.gauss(0.045, 0.21), -0.8)])
    eq_mean = statistics.fmean(x[0] for x in h)
    bt_mean = statistics.fmean(x[2] for x in h)
    # 비트코인 평균을 주식 평균으로(vi8.level_returns 의 equal)
    for x in h:
        x[2] = x[2] - bt_mean + eq_mean
    return h


def sb_index(rng):
    """정상 블록 부트스트랩 지수 한 줄(core8.sb_index).
    매달 1/L 확률로 새 블록을 시작한다."""
    out, pos = [], 0
    for t in range(T):
        if t == 0 or rng.random() < 1.0 / L_BLOCK:
            pos = rng.randrange(N_HIST)
        else:
            pos = (pos + 1) % N_HIST
        out.append(pos)
    return out


def port(path, w):
    """한 삶의 월 수익(vh8.port).
    매달 60/40 x (1-w) 와 비트코인 w 로 되돌리고 비용을 뺀다."""
    te, tb, tc = 0.6 * (1 - w), 0.4 * (1 - w), w
    pe = pb = pc = 0.0
    out = []
    for e, b, c in path:
        gross = te * e + tb * b + tc * c
        cost = CO * (abs(te - pe) + abs(tb - pb)) + CC * abs(tc - pc)
        out.append(gross - cost)
        g1 = 1 + gross
        pe = te * (1 + e) / g1
        pb = tb * (1 + b) / g1
        pc = tc * (1 + c) / g1
    return out


def save(r):
    W = 0.0
    for k in range(360):
        W = (W + 1.0 / 12.0) * (1 + r[k])
    return W


def short_any(W, r, S):
    """고정 인출(vi8.withdraw "fixed", 세금 0).
    한 달이라도 모자라면 True."""
    need = S / 12.0
    for t in range(360, 720):
        pay = min(need, W)
        if need - pay > 1e-12:
            return True
        W = (W - pay) * (1 + r[t])
    return False


def main():
    rng = random.Random(SEED)
    print("1) 충격 달의 포트폴리오 수익(다른 자산은 0이라고 둘 때):")
    for w in (0.0, 0.05, 0.10, 0.15):
        btc_only = w * -0.70 + 0.0
        joint = 0.6 * (1 - w) * -0.20 + w * -0.70
        print(f"  비중 {w * 100:4.0f}%: 비트코인만 {btc_only * 100:6.1f}%"
              f"   주식 동반 {joint * 100:6.1f}%")
    hist = synth(rng)
    paths = [[hist[i] for i in sb_index(rng)] for _ in range(LIVES)]
    W0 = sorted(save(port(p, 0.0)) for p in paths)
    S = 0.04 * statistics.median(W0)
    print(f"\n2) 가상 자료, 삶 {LIVES}개: 비트코인 없는 은퇴 자산 중앙값"
          f" {statistics.median(W0):.2f}, 생활비 S = {S:.3f}")
    print("(부족이 있는 삶의 비중)")
    print("충격  종류     비중 0%  비중 5%")
    res = {}
    for sn, m in SHOCKS.items():
        for kind in ("btc", "joint"):
            if m is None and kind == "joint":
                continue
            row = []
            for w in (0.0, 0.05):
                cnt = 0
                for p in paths:
                    q = list(p)
                    if m is not None:
                        e, b, c = q[m]
                        e2 = -0.20 if kind == "joint" else e
                        q[m] = (e2, b, -0.70)
                    r = port(q, w)
                    cnt += short_any(save(r), r, S)
                row.append(cnt / LIVES)
            res[(sn, kind)] = row
            a, b = row[0] * 100, row[1] * 100
            print(f"{sn:<6}{kind:<7}{a:>8.1f}%{b:>8.1f}%")
    base = res[("none", "btc")]
    print("\n충격 없음 대비 증가폭(%p):")
    for (sn, kind), row in res.items():
        if sn == "none":
            continue
        d0, d5 = (row[0] - base[0]) * 100, (row[1] - base[1]) * 100
        print(f"  {sn:<6}{kind:<7}{d0:+6.1f} {d5:+6.1f}")


if __name__ == "__main__":
    main()
