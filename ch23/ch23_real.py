"""23장 실제 자료: 연금 펀드 + 연금 밖 비트코인 조각의 위험 몫을 실제 월 수익으로 잰다.

중남미 연금 펀드의 실제 보유 자료는 엔진에 없다. 그래서 펀드를 미국 주식·채권의
섞음(펀드의 주식 범위 가운데 값)으로 대신한다. 실제 칠레 펀드의 수익이 아니다.
월 수익은 ce8.panel()(2014-09~2026-06, 142개월), 위험 몫은 x8.stat_vec 의 식을 쓴다.
stat_vec 은 '60/40 + 비중 W5' 를 계산하므로, 주식·채권 두 열에 같은 기준 수익을 넣고
x8.W5 를 바꿔 '기준 + 비트코인 w' 의 몫을 얻는다(원본 함수 그대로, 파일 쓰기 없음).
환경 변수 DIGITAL_ROOT 에 book8_digital_asset 폴더를 지정한다.
"""
import os
import sys
import tempfile

sys.dont_write_bytecode = True
os.environ.setdefault("NUMBA_CACHE_DIR",
                      os.path.join(tempfile.gettempdir(), "vol04_numba"))
sys.stdout.reconfigure(encoding="utf-8")
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV or not os.path.isdir(os.path.join(ROOT_ENV, "engine8")):
    print("원본 엔진이 없으면 out/ 의 출력을 읽으세요.")
    sys.exit(0)
sys.path.insert(0, os.path.join(ROOT_ENV, "engine8"))

import numpy as np  # noqa: E402
import ce8 as E  # noqa: E402
import x8  # noqa: E402

X, cal, idx = E.panel()                  # 열: 0 주식 1 채권 2 단기채 3 물가 4 BTC
eq, bd, tb, btc = X[:, 0], X[:, 1], X[:, 2], X[:, 4]
print(f"월 자료 {idx[0]:%Y-%m}~{idx[-1]:%Y-%m}, {len(X)}개월")


def share_of(base, w):
    """x8.stat_vec 으로 '기준(1-w) + 비트코인 w' 의 비트코인 분산 몫과 변동성 변화."""
    x8.W5 = w
    Z = np.stack([base, base, btc, btc], -1)
    v = x8.stat_vec(Z)
    return v[4], v[5]


# 확인: 원래의 60/40 + 비트코인 5% (3장의 '분산 몫')
x8.W5 = 0.05
v = x8.stat_vec(np.stack([eq, bd, btc, btc], -1))
print(f"확인: 60/40 + 비트코인 5% → 분산 몫 {v[4]:.1%}, 변동성 변화 {v[5]:+.2%}p")

FUNDS = {"A": 0.60, "B": 0.425, "C": 0.275, "D": 0.125, "E": 0.025}
print("\n연금 90 + 연금 밖 10(그중 비트코인 q, 나머지 단기채)")
print("펀드(주식)   q=5%: 몫  변동성↑ | q=25%: 몫 변동성↑ | q=50%: 몫 변동성↑")
for f, e in FUNDS.items():
    cells = []
    for q in (0.05, 0.25, 0.50):
        w = 0.10 * q
        pens = e * eq + (1 - e) * bd
        base = (0.90 * pens + 0.10 * (1 - q) * tb) / (1 - w)
        s, dv = share_of(base, w)
        cells.append(f"{s:>6.1%} {dv * 100:>+5.2f}")
    print(f"{f}({e:>5.1%})  " + " | ".join(cells))

# 직접 계산으로 한 칸 대조(펀드 C, q=25%)
e, q = FUNDS["C"], 0.25
w = np.array([0.9 * e, 0.9 * (1 - e), 0.1 * (1 - q), 0.1 * q])
R = np.stack([eq, bd, tb, btc], -1)
S = np.cov(R, rowvar=False)
print(f"\n대조(펀드 C, q=25%): 공분산 직접 계산 몫 {w[3] * (S[3] @ w) / (w @ S @ w):.1%}")
