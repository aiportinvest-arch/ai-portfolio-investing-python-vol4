"""13장 연습문제 풀이 확인. 환경 변수 DIGITAL_ROOT(book8_digital_asset)를 읽기만 한다."""

import os
import sys
import tempfile

sys.dont_write_bytecode = True
os.environ.setdefault(
    "NUMBA_CACHE_DIR", os.path.join(tempfile.gettempdir(), "vol04_numba")
)
sys.stdout.reconfigure(encoding="utf-8")
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV:
    print(
        "환경 변수 DIGITAL_ROOT(book8_digital_asset 폴더)가 없습니다. 원본 엔진이 없으면 out/ 의 출력을 읽으세요."
    )
    sys.exit(0)
sys.path.insert(0, os.path.join(ROOT_ENV, "engine8"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np  # noqa: E402
import latam8 as L  # noqa: E402
import ch13_sens as S  # noqa: E402

print("[문제 1] 달러 수익 +20%, 달러의 현지 가격 +30%")
print(
    f"  현지 통화 수익 = {(1.2 * 1.3 - 1):+.1%}, 단순 합 = {0.2 + 0.3:+.1%}, 곱셈항 = {0.2 * 0.3:+.1%}"
)
sb = 0.732 / np.sqrt(12)
for sf, rho in ((0.04, 0.0), (0.04, -0.15)):
    ap = (np.sqrt(sb**2 + sf**2 + 2 * rho * sb * sf) - sb) * np.sqrt(12)
    print(
        f"  근사식: 비트코인 월 sd {sb:.3f}, 환율 월 sd {sf}, 상관 {rho:+.2f} -> 격차 {ap * 100:+.2f}%p"
    )

print(
    "\n[문제 2] 환율 열을 무작위로 섞어 비트코인과의 의존을 끊으면(바로잡은 표본, 1,000번)"
)
fix = S.panel_fixed()
X = fix.to_numpy(float)
d0 = L.vol_diff(X)
rng = np.random.default_rng(13)
sims = []
for _ in range(1000):
    Xs = X.copy()
    Xs[:, 1:] = X[rng.permutation(len(X))][:, 1:]
    sims.append(L.vol_diff(Xs))
sims = np.array(sims)
for i, k in enumerate(L.COUNTRIES):
    print(
        f"  {k}: 실제 {d0[i] * 100:+6.2f}   섞은 뒤 평균 {sims[:, i].mean() * 100:+6.2f}  "
        f"(5%~95%: {np.quantile(sims[:, i], 0.05) * 100:+.2f} ~ "
        f"{np.quantile(sims[:, i], 0.95) * 100:+.2f})"
    )

print("\n[문제 3] 열 순서 검사 한 줄")
raw = L.panel13()
ok = list(raw.columns[1:]) == L.COUNTRIES
print(
    f"  assert list(df.columns[1:]) == COUNTRIES -> {'통과' if ok else '실패'}: "
    f"{list(raw.columns[1:])} 대 {L.COUNTRIES}"
)

print(
    "\n[문제 4] 아르헨티나가 잣대 2%p 로 판정을 받으려면 점추정이 얼마여야 하나(반폭 c*s 가 그대로일 때)"
)
for tag, Xm in (("원래 책", raw.to_numpy(float)), ("바로잡은 표본", X)):
    d, lo, hi, lab, c = S.run(Xm)
    half = d[0] - lo[0]
    print(
        f"  {tag}: 반폭 {half * 100:.2f}%p -> 필요한 점추정 {(half + 0.02) * 100:.2f}%p, 실제 "
        f"{d[0] * 100:.2f}%p"
    )
