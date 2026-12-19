"""5장 직접 해 볼 것: 스트레스 표시, 사건 수, 상관 차이와 동시 구간, 낙폭을 표준 라이브러리로 다시 쓴다.

자료는 합성(난수 씨앗 고정)이다. 실제 주식·비트코인 가격이 아니다. 합성 자료에서는 스트레스 달과 평소 달의
상관을 일부러 같게(참 차이 0) 만들었다. 마지막 몇 줄은 원래 책에 저장된 값을 상수로 함께 찍는다.
"""

import math
import random
import sys

sys.stdout.reconfigure(encoding="utf-8")
random.seed(20261008)
N_PRE, N = 240, 142  # 표본 앞 20년(고점 기준을 잡는 데만 쓴다) + 표본 142개월
B, L, SESOI = 999, 6.0, 0.15  # 재표집 수(책은 1999), 평균 블록 길이, 잣대


# ---- 합성 월 수익: 주식, 채권, 비트코인(주식과 상관 약 0.3, 스트레스와 무관)
eq, bd, btc = [], [], []
for t in range(N_PRE + N):
    z1, z2, z3 = random.gauss(0, 1), random.gauss(0, 1), random.gauss(0, 1)
    e = 0.008 + 0.040 * z1
    eq.append(e)
    bd.append(0.003 + 0.020 * (0.1 * z1 + math.sqrt(1 - 0.01) * z2))
    btc.append(0.030 + 0.200 * (0.3 * z1 + math.sqrt(1 - 0.09) * z3))


def stress_flags(r, thr=-0.10):
    """run8.py:54-58 과 같은 규칙: 누적 지수가 그때까지의 고점보다 thr 이하이면 1."""
    v, pk, out = 1.0, 1.0, []
    for x in r:
        v *= 1 + x
        pk = max(pk, v)
        out.append(1 if v / pk - 1 <= thr else 0)
    return out


def episodes(st):
    """questions8.py:110-112: 평소 → 스트레스로 넘어간 횟수(첫 달이 스트레스면 1 더함)."""
    return sum(1 for a, b in zip(st[:-1], st[1:]) if b and not a) + (1 if st[0] else 0)


def corr(x, y):
    n = len(x)
    if n < 3:
        return float("nan")
    mx, my = sum(x) / n, sum(y) / n
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    sxx = sum((a - mx) ** 2 for a in x)
    syy = sum((b - my) ** 2 for b in y)
    return sxy / math.sqrt(sxx * syy) if sxx > 0 and syy > 0 else float("nan")


def corr_diff(rows):
    """rows: (주식, 채권, 비트코인, 스트레스) 의 목록 → [BTC-주식, BTC-채권] 의 (스트레스 상관 − 평소 상관)."""
    out = []
    for col in (0, 1):
        g1 = [(r[2], r[col]) for r in rows if r[3]]
        g0 = [(r[2], r[col]) for r in rows if not r[3]]
        out.append(
            corr([a for a, _ in g1], [b for _, b in g1])
            - corr([a for a, _ in g0], [b for _, b in g0])
        )
    return out


def sb_index(n, L, rng):
    """core8.sb_index 의 한 줄: 매 달 확률 1/L 로 새 블록을 시작하고, 아니면 앞 달의 다음 달을 잇는다(순환)."""
    out = []
    for t in range(n):
        if t == 0 or rng.random() < 1 / L:
            cur = rng.randrange(n)
        else:
            cur = (cur + 1) % n
        out.append(cur)
    return out


def dd_stats(r):
    """desc8.py:19-30 과 같은 규칙: 최대 낙폭, 최장 물밑 길이, '회복 못함' 표시."""
    v, pk, dd = 1.0, 1.0, []
    for x in r:
        v *= 1 + x
        pk = max(pk, v)
        dd.append(v / pk - 1)
    longest = cur = 0
    for x in dd:
        cur = cur + 1 if x < 0 else 0
        longest = max(longest, cur)
    return min(dd), longest, (dd[-1] < 0 and cur == longest)


# ---- 1) 스트레스 표시: 긴 역사로 고점을 잡은 것과 표본 안에서만 잡은 것
st_long = stress_flags(eq)[N_PRE:]
st_in = stress_flags(eq[N_PRE:])
rows = [(eq[N_PRE + t], bd[N_PRE + t], btc[N_PRE + t], st_long[t]) for t in range(N)]
print(
    f"합성 자료 {N}개월: 스트레스 달 {sum(st_long)}개, 사건 {episodes(st_long)}번 "
    f"(표본 안 고점만 쓰면 {sum(st_in)}개, {episodes(st_in)}번)"
)

# ---- 2) 상관 차이와 판정(중앙값 센터링 max-T, core8.judge 의 축약)
d = corr_diff(rows)
rng = random.Random(5)
D = []
for b in range(B):
    ix = sb_index(N, L, rng)
    D.append(corr_diff([rows[i] for i in ix]))
names = ["BTC-주식", "BTC-채권"]
ok = [row for row in D if not any(math.isnan(x) for x in row)]
nanfrac = 1 - len(ok) / B
s = [
    math.sqrt(
        sum((row[k] - sum(r[k] for r in ok) / len(ok)) ** 2 for row in ok) / (len(ok) - 1)
    )
    for k in (0, 1)
]
cen = [sorted(r[k] for r in ok)[len(ok) // 2] for k in (0, 1)]
mx = sorted(max(abs(row[k] - cen[k]) / s[k] for k in (0, 1)) for row in ok)
c = mx[math.ceil(0.95 * (len(mx) - 1))]  # 95% 분위수(위쪽 값)
print(f"재표집 {B}개 중 NaN {nanfrac:.1%}, 동시 구간 배수 c = {c:.2f}")
for k in (0, 1):
    g1 = [(r[2], r[k]) for r in rows if r[3]]
    g0 = [(r[2], r[k]) for r in rows if not r[3]]
    r1 = corr([a for a, _ in g1], [b for _, b in g1])
    r0 = corr([a for a, _ in g0], [b for _, b in g0])
    lo, hi = d[k] - c * s[k], d[k] + c * s[k]
    lab = 0 if abs(d[k]) - c * s[k] < SESOI else (1 if d[k] > 0 else -1)
    print(
        f"  {names[k]}: 스트레스 {r1:+.2f}, 평소 {r0:+.2f}, 차이 {d[k]:+.2f} [{lo:+.2f}, {hi:+.2f}]  "
        f"라벨 {lab:+d}"
    )

# ---- 3) 낙폭: 주식, 비트코인, 주식95%+비트코인5%(매달 비중 맞춤)
mix = [0.95 * r[0] + 0.05 * r[2] for r in rows]
for nm, ser in (
    ("주식", [r[0] for r in rows]),
    ("비트코인", [r[2] for r in rows]),
    ("주식95%+비트코인5%", mix),
):
    dep, ln, un = dd_stats(ser)
    print(f"  {nm:12s} 최대 낙폭 {dep:+6.1%}  최장 물밑 {ln:3d}개월  회복 못함 {un}")

# ---- 4) '회복 못함' 표시의 함정: 끝에서 물밑이어도 그 길이가 최장이 아니면 False
toy = [-0.3, 0.1, 0.1, 0.1, 0.2] + [0.01] * 3 + [-0.05, 0.01]
print("  예시 계열:", [round(x, 2) for x in toy], "→", dd_stats(toy))

# ---- 5) 원래 책의 저장 값(results8/main, 책에 적힌 상수)
print("책 결과: 스트레스 달 16 사건 3, c = 2.92")
for nm, dd_, s_ in (
    ("BTC-US_EQ", 0.3977, 0.1857),
    ("BTC-US_BOND", 0.2118, 0.3594),
    ("ETH-US_EQ", 0.5532, 0.2554),
    ("ETH-US_BOND", 0.0487, 0.3943),
):
    print(
        f"  {nm:12s} 차이 {dd_:+.2f} [{dd_ - 2.9219 * s_:+.2f}, {dd_ + 2.9219 * s_:+.2f}]"
    )
for nm, dep, ln, u in (
    ("BTC_daily", -0.834, 1079, "일"),
    ("60_40", -0.204, 26, "개월"),
    ("60_40+BTC5%", -0.222, 25, "개월"),
):
    print(f"  {nm:12s} 최대 낙폭 {dep:+.1%}  최장 물밑 {ln}{u}")
