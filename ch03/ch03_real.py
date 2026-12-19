"""3장 실제 자료로: Q3(위험 배수 여덟 칸)를 원본 함수로 다시 돌려 저장값과 대조한다.

본 계산과 같은 씨앗 rng_for(3, 0, 0, 0)으로 run8.stats·labels_for 를 부른다
(파일을 쓰지 않는다).
두 자산 공식에 넣을 연 변동성·상관도 같은 표본에서 잰다. 원본 경로는 DIGITAL_ROOT.
"""
import json
import os
import sys
import tempfile

sys.dont_write_bytecode = True
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV or not os.path.isdir(os.path.join(ROOT_ENV, "engine8")):
    print("원본 엔진이 없으면 out/ 의 출력을 읽으세요. (DIGITAL_ROOT 미설정)")
    sys.exit(0)
os.environ.setdefault("NUMBA_CACHE_DIR",
                      os.path.join(tempfile.gettempdir(), "vol04_numba_cache"))
sys.path.insert(0, os.path.join(ROOT_ENV, "engine8"))

import numpy as np          # noqa: E402
import core8 as C           # noqa: E402
import questions8 as Q      # noqa: E402
import run8 as R            # noqa: E402

p = R.panel()
Xs, cals, dates = {}, {}, {}
for sn in R.SAMPLES:
    Xs[sn], cals[sn], dates[sn] = R.sample(sn, p)
BASE = os.path.join(ROOT_ENV, "results8", "main", "Q3")


def saved(sn, nm):
    with open(os.path.join(BASE, sn, nm + ".json"), encoding="utf-8") as fh:
        return json.load(fh)


# ---------------------------------------------------------------- 1. 본 계산 재현
res = R.stats("Q3", Xs, cals, dates, R.B_MAIN, C.rng_for(3, 0, 0, 0))
J, fin = R.labels_for("Q3", res, Xs)
worst = 0.0
for sn, (d, D, names) in res.items():
    j = J[sn]
    print(f"표본 {sn} ({len(Xs[sn])}개월): c = {j['c']:.5f}"
          f"  (저장 {saved(sn, names[0])['c']:.5f})")
    print("  칸        d        s      배수    lo(d)   hi(d)  라벨  p_maxT")
    for i, nm in enumerate(names):
        sv = saved(sn, nm)
        worst = max(worst, abs(d[i] - sv["d"]), abs(j["s"][i] - sv["s"]))
        cs = j["c"] * j["s"][i]
        print(f"  {nm:6s}{d[i]:9.5f}{j['s'][i]:9.5f}{d[i] + 2:7.2f}"
              f"{d[i] - cs:+8.2f}{d[i] + cs:+8.2f}"
              f"{int(j['label'][i]):5d}{j['p_maxT'][i]:8.4f}")
print(f"저장값과의 최대 절대 차이(d, s): {worst:.2e}")
print("최종 라벨 1 인 칸:", [nm for nm, f in zip(res["S1_BTC"][2], fin) if f[0] == 1],
      " 비고:", sorted(set(f[1] for f in fin)))

# ---------------------------------------------------------------- 2. 두 자산 공식의 재료
X = Xs["S1_BTC"]
c, p0 = X[:, 3], 0.6 * X[:, 0] + 0.4 * X[:, 1]
sc, s0 = c.std(ddof=1) * 12 ** 0.5, p0.std(ddof=1) * 12 ** 0.5
rho = np.corrcoef(c, p0)[0, 1]
print()
print(f"S1_BTC 비트코인 연 변동성 {sc:.4f}, 60/40 연 변동성 {s0:.4f}, 상관 {rho:.4f}")
for w in (0.05, 0.10, 0.15):
    cov_cp = (1 - w) * rho * sc * s0 + w * sc * sc
    var_p = (1 - w) ** 2 * s0 ** 2 + 2 * w * (1 - w) * rho * sc * s0 + (w * sc) ** 2
    k = Q.W8.index(w)
    eng = res["S1_BTC"][0][k] + 2
    print(f"  비중 {w:4.0%}: 공식 배수 {cov_cp / var_p:.4f}  엔진 배수 {eng:.4f}"
          f"  위험 몫 {w * (cov_cp / var_p):.3f}")

# ---------------------------------------------------------------- 3. 5% 칸의 재표집 분포
k5 = Q.W8.index(0.05)
Dm = res["S1_BTC"][1][:, k5] + 2
q = np.quantile(Dm, [0.025, 0.5, 0.975])
print()
print(f"5% 칸 재표집 배수: 2.5% {q[0]:.2f}, 중앙값 {q[1]:.2f}, 97.5% {q[2]:.2f}"
      f"  -> 위험 몫 {0.05 * q[0]:.1%} ~ {0.05 * q[2]:.1%}")
print(f"재표집에서 배수가 2.5 미만인 비율 {np.mean(Dm < 2.5):.3f},"
      f" 2 미만인 비율 {np.mean(Dm < 2):.3f}")

# ---------------------------------------------------------------- 4. 버린 대안: 떠내려간 비중
P = np.array([C.port_row(0.95, 0.05, 0, rb) for rb in ("Q", "A")])
for row, nm in zip(P, ("분기", "연 1회")):
    wt = np.empty(len(X))
    v = np.array([row[0], row[1], row[2]])
    for t in range(len(X)):
        wt[t] = v[2] / v.sum()
        v = v * (1 + X[t, [0, 1, 3]])
        m = cals["S1_BTC"][t]
        if (nm == "분기" and m % 3 == 2) or (nm == "연 1회" and m == 11):
            v = v.sum() * row[:3]
    print(f"{nm} 리밸런싱일 때 월초 비트코인 비중: 평균 {wt.mean():.3f}, 최대 {wt.max():.3f}")
