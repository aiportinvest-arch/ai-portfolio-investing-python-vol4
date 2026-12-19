"""34장 직접 해 볼 것: 34.1~34.3절의 산수와 안정 소득이 인출에 들어가는 자리를 따라간다.

표준 라이브러리만 쓴다. 파일을 읽지 않는다.
(1) 세액공제·위험자산 한도·연금 원천징수·계좌 밖 가상자산 과세의 산수.
    세율·한도는 원래 책 34.2절 표의 값이다.
(2) vi8.withdraw 의 '고정' 규칙을 옮겨 손계산 예(vi8.tests 와 같은 값)로 확인한다.
(3) 가상 자료(정규분포로 만든 142개월, 실제 시장 자료 아님)에서 정상 블록
    부트스트랩으로 60년(720개월) 삶 1,000개를 만들고, 같은 저축·같은 생활비에서
    안정 소득 0%·50%·80%를 넣어 부족이 있는 삶의 비중을 센다.
    비용·물가는 넣지 않은 단순판이다.
"""
import random
import statistics
import sys

sys.stdout.reconfigure(encoding="utf-8")


def won(x):
    return f"{x:,.0f}원"


# ---------------------------------------------------------------- (1) 산수
print("(1) 34.1~34.3절 산수")
for saving, irp in ((9_000_000, 0), (7_000_000, 3_000_000), (4_000_000, 6_000_000)):
    rec = min(min(saving, 6_000_000) + irp, 9_000_000)
    print(f"    연금저축 {saving // 10000}만 + IRP {irp // 10000}만 -> 인정 {rec // 10000}만,"
          f" 공제 15% {won(rec * 0.15)}, 12% {won(rec * 0.12)}")
print(f"    적립금 1억원의 위험자산 총한도 70%: {won(1e8 * 0.70)}"
      " (가상자산은 열거에 없어 계좌 안에서는 0원)")
for age, rate in (("70세 미만", 0.05), ("70~79세", 0.04), ("80세 이상", 0.03)):
    print(f"    연금 연 1,200만원, {age}: 국세 원천징수 {won(12_000_000 * rate)}")


def crypto_tax(gain, deduction=2_500_000, rate=0.22):
    """2027-01-01 시행 예정 규칙: 연 순이익에서 250만원 공제 뒤 22%."""
    return max(gain - deduction, 0) * rate


for g in (2_000_000, 10_000_000, 30_000_000):
    t = crypto_tax(g)
    print(f"    계좌 밖 이익 {g // 10000:,}만원: 세금 {won(t)}, 세후 이익 {won(g - t)}")
print(f"    같은 해 A 코인 +1,500만, B 코인 -700만(1인 순손익): "
      f"세금 {won(crypto_tax(15_000_000 - 7_000_000))}")


# ---------------------------------------------------------------- (2) vi8.withdraw 옮김
def withdraw_fixed(W, r, S, I, tau):
    """W 시작 자산, r 월 수익 목록, S 연 생활비, I 연 안정 소득, tau 인출 세율.
    반환: 월별 부족액 목록, 마지막 잔액."""
    need = (S - I) / 12.0
    short = []
    for rt in r:
        pay = min(need / (1.0 - tau), W)          # 세전으로 꺼낼 돈(잔액이 한도)
        short.append(max(need - pay * (1.0 - tau), 0.0))
        W = (W - pay) * (1 + rt)
    return short, W


def n_short(sh):
    return sum(1 for x in sh if x > 0)


print("\n(2) 손계산 예(vi8.py:143-153 의 시험과 같은 값)")
sh, Wf = withdraw_fixed(10.0, [0.0] * 24, 1.2, 0.0, 0.0)
print(f"    자산 10, 생활비 1.2, 수익 0, 24개월: 잔액 {Wf:.2f}, 부족 개월 {n_short(sh)}")
sh, Wf = withdraw_fixed(1.0, [0.0] * 24, 1.2, 0.0, 0.0)
print(f"    자산 1.0이면: 잔액 {Wf:.2f}, 부족 개월 {n_short(sh)} (10개월 지급 뒤 바닥)")
sh, Wf = withdraw_fixed(10.0, [0.0] * 24, 1.2, 0.6, 0.0)
print(f"    안정 소득이 생활비의 절반(0.6): 잔액 {Wf:.2f} (매달 0.05만 꺼냄)")
sh, Wf = withdraw_fixed(10.0, [0.0] * 12, 1.0, 0.0, 0.5)
print(f"    세율 50%, 생활비 1.0, 12개월: 잔액 {Wf:.2f} (세전으로 2.0 을 꺼냄)")

# ---------------------------------------------------------------- (3) 가상 삶
rng = random.Random(20261008)
N_MONTHS, LIVES, L = 142, 1000, 6.0
panel = [(rng.gauss(0.0075, 0.043), rng.gauss(0.0025, 0.020),
          max(rng.gauss(0.030, 0.200), -0.85)) for _ in range(N_MONTHS)]
eq_mean = statistics.fmean(p[0] for p in panel)
btc_mean = statistics.fmean(p[2] for p in panel)
# 비트코인 평균을 옮기는 양(vi8.level_returns 와 같은 생각)
LEVEL = {"주식만큼": eq_mean - btc_mean, "가상 역사 그대로": 0.0}


def life_index(rng):
    out, pos = [], rng.randrange(N_MONTHS)
    for t in range(720):
        if t > 0 and rng.random() < 1.0 / L:
            pos = rng.randrange(N_MONTHS)
        out.append(pos % N_MONTHS)
        pos += 1
    return out


LIVES_IDX = [life_index(rng) for _ in range(LIVES)]


def port_returns(idx, w, shift):
    return [(1 - w) * (0.6 * panel[i][0] + 0.4 * panel[i][1]) + w * (panel[i][2] + shift)
            for i in idx]


def save(r):
    W = 0.0
    for k in range(360):
        W = (W + 1.0 / 12.0) * (1 + r[k])
    return W


R0 = [port_returns(ix, 0.0, 0.0) for ix in LIVES_IDX]
W0s = [save(r) for r in R0]
med = statistics.median(W0s)
S = 0.04 * med
print(f"\n(3) 가상 삶 {LIVES}개, 해마다 1씩 30년 저축 뒤 30년 고정 인출.")
print(f"    생활비 S = 비트코인 없는 경로 은퇴 자산 중앙값 {med:.1f} 의 4% = {S:.3f}")
print("    부족이 있는 삶의 비중(세금 22%, 가상 자료)")
for lv, shift in LEVEL.items():
    for w in (0.0, 0.05):
        if w == 0.0 and lv != "주식만큼":
            continue
        Rs = R0 if w == 0.0 else [port_returns(ix, w, shift) for ix in LIVES_IDX]
        Ws = W0s if w == 0.0 else [save(r) for r in Rs]
        cells = []
        for I in (0.0, 0.5, 0.8):
            k = sum(1 for W, r in zip(Ws, Rs)
                    if n_short(withdraw_fixed(W, r[360:], S, I * S, 0.22)[0]))
            cells.append(f"소득 {int(I * 100):2d}% {k / LIVES * 100:5.1f}%")
        name = "비트코인 없음" if w == 0 else "5%, " + lv
        print(f"    {name:16s} " + "  ".join(cells))
