"""6장 실제 자료: 반감기 위상(Q6a)과 추세 규칙 대 무작위 타이밍(Q6b)을 원본 함수로 다시 돌려
저장 결과(results8/main/Q6a, Q6b)와 대조하고, 저장되지 않은 중간값(위상별 달 수, 보유 비율, 전환 확률)을 찍는다.

환경 변수 DIGITAL_ROOT 에 book8_digital_asset 폴더를 지정한다. 원본 폴더에는 아무것도 쓰지 않는다.
"""

import json
import os
import sys
import tempfile
import time

sys.dont_write_bytecode = True
os.environ.setdefault("NUMBA_CACHE_DIR", os.path.join(tempfile.gettempdir(), "vol04_numba"))
sys.stdout.reconfigure(encoding="utf-8")
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV or not os.path.isdir(os.path.join(ROOT_ENV, "engine8")):
    print(
        "환경 변수 DIGITAL_ROOT(book8_digital_asset 폴더)가 없다. 원본 엔진이 없으면 out/ 의 출력을 읽으세요."
    )
    sys.exit(0)
sys.path.insert(0, os.path.join(ROOT_ENV, "engine8"))

import numpy as np  # noqa: E402
import core8 as C  # noqa: E402
import run8 as R  # noqa: E402
import questions8 as Q  # noqa: E402

t0 = time.time()
RES = os.path.join(ROOT_ENV, "results8", "main")


def stored(qid, sn, name):
    with open(os.path.join(RES, qid, sn, name + ".json"), encoding="utf-8") as f:
        return json.load(f)


p = R.panel()
Xs, cals, dates = {}, {}, {}
for sn in R.SAMPLES:
    Xs[sn], cals[sn], dates[sn] = R.sample(sn, p)
X, dt = Xs["S1_BTC"], dates["S1_BTC"]

# 1) 반감기 위상: 위상별 달 수와 평균 월 로그 수익
ph = Q.phases(dt)
lr = np.log1p(X[:, 3])
print(f"비트코인 표본 {dt[0]:%Y-%m} ~ {dt[-1]:%Y-%m}, {len(X)}개월. 반감기 {Q.HALVINGS}")
print("위상  달 수  평균 월 로그 수익  나머지 평균   차이")
for k in (1, 2, 3, 4):
    inn = ph == k
    yrs = sorted({d.year for d in dt[inn]})
    print(
        f" {k}    {int(inn.sum()):4d}     {lr[inn].mean():+.4f}        {lr[~inn].mean():+.4f} "
        f"  {lr[inn].mean() - lr[~inn].mean():+.4f}   ({yrs[0]}~{yrs[-1]})"
    )
starts = [dt[i] for i in range(len(dt)) if ph[i] == 1 and (i == 0 or ph[i - 1] != 1)]
print("1년차가 시작된 달:", ", ".join(f"{d:%Y-%m}" for d in starts))

# 2) Q6a 본 계산 재현
res = R.stats("Q6a", Xs, cals, dates, R.B_MAIN, C.rng_for(R.QS["Q6a"]["qi"], 0, 0, 0))
J, fin = R.labels_for("Q6a", res, Xs)
j = J["S1_BTC"]
D = res["S1_BTC"][1]
print(f"\nQ6a 재현(잣대 월 {R.QS['Q6a']['sesoi']}, B={R.B_MAIN}): c = {j['c']:.4f}")
print("위상    d        s       구간              라벨  재표집 중앙값  저장 d 와 차이")
for i, nm in enumerate(res["S1_BTC"][2]):
    sv = stored("Q6a", "S1_BTC", nm)
    print(
        f"{nm}  {j['d'][i]:+.4f}  {j['s'][i]:.4f}  [{j['d'][i] - j['c'] * j['s'][i]:+.3f}, "
        f"{j['d'][i] + j['c'] * j['s'][i]:+.3f}]  {fin[i][0]:+d}    {np.median(D[:, i]):+.4f} "
        f"     {abs(j['d'][i] - sv['d']):.1e}"
    )

# 3) Q6b 본 계산 재현: 공통 균등 난수 한 줄기(1999 x 142)
res = R.stats("Q6b", Xs, cals, dates, R.B_MAIN, C.rng_for(R.QS["Q6b"]["qi"], 0, 0, 0))
J, fin = R.labels_for("Q6b", res, Xs)
j = J["S1"]
d, D, names = res["S1"]
print(
    f"\nQ6b 재현(잣대 {R.QS['Q6b']['sesoi']}, 대조군 {R.B_MAIN}개, 전환 비용 {C.CCOST:.1%}): c = "
    f"{j['c']:.4f}"
)
print(
    "규칙          보유비율  p01   p10   전환수  규칙 샤프  대조 중앙  항상보유  d(규칙-중앙) 구간             저장 d 와 차이"
)
rng = C.rng_for(R.QS["Q6b"]["qi"], 0, 0, 0)
U = rng.random((R.B_MAIN, max(len(Xs["S1_BTC"]), len(Xs["S1_ETH"]))))
k = 0
mx = 0.0
for asset, Xa, col in (("BTC", Xs["S1_BTC"], 3), ("ETH", Xs["S1_ETH"], 4)):
    r, tb = Xa[:, col], Xa[:, 2]
    n, warm = len(r), 12
    bh = Q._sh(Q._timed(r, tb, np.ones(n), warm, C.CCOST), tb, warm, n)
    for kind, nm in ((0, "MA"), (1, "TSMOM")):
        for L in (3, 6, 9, 12):
            pos = Q._rule_pos(r, kind, L, warm)
            s_rule = Q._sh(Q._timed(r, tb, pos, warm, C.CCOST), tb, warm, n)
            ctl = np.empty(R.B_MAIN)
            Q._controls(r, tb, pos, warm, U[:, :n], C.CCOST, ctl)
            w = pos[warm:]
            pi = w.mean()
            p01 = np.sum((w[:-1] == 0) & (w[1:] == 1)) / max(np.sum(w[:-1] == 0), 1)
            p10 = np.sum((w[:-1] == 1) & (w[1:] == 0)) / max(np.sum(w[:-1] == 1), 1)
            sw = int(np.sum(np.abs(np.diff(pos[warm - 1 :]))))
            sv = stored("Q6b", "S1", f"{asset}_{nm}{L}")
            mx = max(mx, abs(d[k] - sv["d"]), abs(j["s"][k] - sv["s"]))
            print(
                f"{asset + '_' + nm + str(L):12s}  {pi:.2f}   {p01:.2f}  {p10:.2f}   {sw:3d}  "
                f"   {s_rule:+.3f}     {np.median(ctl):+.3f}    {bh:+.3f}    {d[k]:+.3f}   "
                f"[{d[k] - j['c'] * j['s'][k]:+.2f}, {d[k] + j['c'] * j['s'][k]:+.2f}]  "
                f"{abs(d[k] - sv['d']):.1e}"
            )
            k += 1
print(f"d·s 의 저장 값과 최대 차이 {mx:.1e}, 라벨 {sorted(set(int(f[0]) for f in fin))}")
print(f"걸린 시간 {time.time() - t0:.1f}초")
