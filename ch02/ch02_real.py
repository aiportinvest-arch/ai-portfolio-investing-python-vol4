"""2장 실제 자료로: Q2a(비트코인 18칸)·Q2b(이더 6칸)를 원본 함수로 다시 돌려 저장값과 대조.

run8.stats 는 결과를 쓰지 않는다(파일 쓰기는 main_run 에만 있다).
씨앗은 본 계산과 같은 rng_for(qi, 0, 0, 0). 원본 경로는 DIGITAL_ROOT.
"""
import json
import os
import sys
import tempfile
import time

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
import run8 as R            # noqa: E402

p = R.panel()
Xs, cals, dates = {}, {}, {}
for sn in R.SAMPLES:
    Xs[sn], cals[sn], dates[sn] = R.sample(sn, p)
BASE = os.path.join(ROOT_ENV, "results8", "main")


def saved(qid, sn, nm):
    with open(os.path.join(BASE, qid, sn, nm + ".json"), encoding="utf-8") as fh:
        return json.load(fh)


HEAD = ("칸", "d", "s", "lo", "hi", "필요|d|", "p_one", "p_maxT", "라벨", "저장d")
for qid in ("Q2a", "Q2b"):
    t0 = time.time()
    ses = R.QS[qid]["sesoi"]
    rng = C.rng_for(R.QS[qid]["qi"], 0, 0, 0)
    res = R.stats(qid, Xs, cals, dates, R.B_MAIN, rng)
    J, fin = R.labels_for(qid, res, Xs)
    print(f"== {qid}  잣대 ±{ses}  B={R.B_MAIN}  ({time.time() - t0:.1f}초)")
    worst = 0.0
    for sn, (d, D, names) in res.items():
        j = J[sn]
        print(f"  표본 {sn}: c = {j['c']:.4f}  (저장 {saved(qid, sn, names[0])['c']:.4f})")
        print("  %-7s%7s%7s%8s%8s%8s%8s%8s%4s%8s" % HEAD)
        for i, nm in enumerate(names):
            sv = saved(qid, sn, nm)
            cs = j["c"] * j["s"][i]
            worst = max(worst, abs(d[i] - sv["d"]), abs(j["s"][i] - sv["s"]))
            if qid == "Q2b" or nm.endswith("_Q") or sn == "S1_BTC":
                print("  %-7s%+7.3f%7.3f%+8.3f%+8.3f%8.3f%8.4f%8.4f%4d%+8.3f"
                      % (nm, d[i], j["s"][i], d[i] - cs, d[i] + cs, cs + ses,
                         j["p_one"][i], j["p_maxT"][i], int(j["label"][i]), sv["d"]))
    print(f"  저장값과의 최대 절대 차이(d, s): {worst:.2e}")
    print("  최종 라벨(S2 규칙 뒤):", sorted(set((a, b) for a, b in fin)))
    if qid == "Q2a":
        jb = J["S1_BTC"]
        print("  p_one < 0.05 인 칸:", int((jb["p_one"] < 0.05).sum()), "개",
              " Holm 최소:", round(float(jb["holm"].min()), 3),
              " BH 최소:", round(float(jb["bh"].min()), 3),
              " p_maxT 최소:", round(float(jb["p_maxT"].min()), 4))

# 5% 분기 칸을 손으로 풀기: 두 포트폴리오의 연 샤프 비율
X, cal = Xs["S1_BTC"], cals["S1_BTC"]
P = np.array([C.port_row(1.0, 0, 0, "Q"), C.port_row(0.95, 0.05, 0, "Q")])
a = np.empty((1, 2))
C.sharpe_batch(X, np.arange(len(X))[None, :], cal, P, 0, a)
print()
print(f"5% 분기 칸 풀기: 60/40 샤프 {a[0, 0]:.4f}, 95/5 샤프 {a[0, 1]:.4f},"
      f" 차이 {a[0, 1] - a[0, 0]:.4f}")
print("port_row(0.95, 0.05, 0, 'Q') =", [round(float(x), 4) for x in P[1]])
buf = np.empty(len(X))
C.path_ret(X, np.arange(len(X)), cal, *P[1, :4], int(P[1, 4]), P[1, 5], P[1, 6],
           0.0002, buf)
ex = buf - X[:, 2]
m, s = ex.mean(), ex.std(ddof=1)
sh = m / s * 12 ** 0.5
print(f"95/5 월 초과수익 평균 {m:.5f}, 표준편차 {s:.5f}, x sqrt(12) = {sh:.4f}")
mix = 0.57 * X[0, 0] + 0.38 * X[0, 1] + 0.05 * X[0, 3]
print(f"첫 달 수익(첫 매수 비용 포함) {buf[0]:.5f}, 비용 없는 혼합 수익 {mix:.5f}")
