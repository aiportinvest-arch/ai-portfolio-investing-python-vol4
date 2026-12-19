"""17장 실제 자료로 돌려 보기: ce8.py 의 V6(확실성등가 105칸)과
V7(표본 밖 비중) 본계산을 다시 돌려 저장 결과와 대조한다.

원본 engine8 함수를 읽기 전용으로 import 하고, 원본 폴더에는 쓰지 않는다.
  환경 변수 DIGITAL_ROOT = book8_digital_asset 폴더
읽는 것: data8/panel_monthly.csv, 프렌치 요인 zip(ce8.panel 이 읽음),
         results8/main_c/*.json
"""
import json
import os
import sys
import tempfile
import time

sys.dont_write_bytecode = True
os.environ.setdefault("NUMBA_CACHE_DIR",
                      os.path.join(tempfile.gettempdir(), "vol04_numba"))
ROOT = os.environ.get("DIGITAL_ROOT", "")
ENGINE = os.path.join(ROOT, "engine8")
if not ROOT or not os.path.isdir(ENGINE):
    print("DIGITAL_ROOT(book8_digital_asset 폴더)를 찾지 못했다.")
    print("원본 엔진이 없으면 out/ 의 출력을 읽으세요.")
    sys.exit(0)
sys.path.insert(0, ENGINE)

import numpy as np  # noqa: E402
import core8 as C  # noqa: E402
import ce8 as E  # noqa: E402

RES = os.path.join(ROOT, "results8", "main_c")
t0 = time.time()


def load(*p):
    with open(os.path.join(RES, *p), encoding="utf-8") as f:
        return json.load(f)


def pct(x):
    return f"{x * 100:+6.2f}"


# 1. 자료 ------------------------------------------------------------
X, cal, idx = E.panel()
n = len(X)
print(f"[1] 표본 {n}개월 {idx[0]:%Y-%m}~{idx[-1]:%Y-%m}")
print("    열 = 주식, 채권, 단기채, 물가, 비트코인, 소형주, 가치주")
print(f"    겹치는 12개월 창 수 = {n - 11}")

# 2. V6 점추정(17단계 x 7비중) 대 저장값 -------------------------------
zero = np.zeros((1, n), dtype=np.int64)
dd, _ = E.v6_stats(X, zero, gl=E.GAMMAS)
saved_all = load("V6_cells_all.json")
names = E.v6_names(E.GAMMAS)
mx = max(abs(dd[i] - saved_all[nm]["d"]) for i, nm in enumerate(names))
print(f"[2] V6 점추정 {len(names)}칸 다시 계산, 저장값과 최대 차이 {mx:.1e}")
print("    60/40 대비 CE 이득(연 %p)")
print("    위험회피     1%     2%     3%     5%   7.5%    10%    15%")
for g in [0.5, 1.0, 1.5, 2.0, 4.0, 6.5, 8.0, 10.0]:
    row = [dd[names.index(f"{E.gtag(g)}_{E.wtag(w)}")] for w in E.W7]
    print(f"    {g:>6} " + " ".join(pct(v) for v in row))

# 3. V6 판정 재현(부트스트랩 1999, 씨앗 41) -----------------------------
rng = C.rng_for(E.QI["V6"], 0, 0, 0)
IDX = C.sb_index(n, E.B_MAIN, E.L_BLOCK, rng)
d, D = E.v6_stats(X, IDX)
j = C.judge(d, D, E.YARD)
lab, c, s = j["label"], j["c"], j["s"]
nm6 = E.v6_names()
sv = [load("V6", nm + ".json") for nm in nm6]
bad = sum(int(lab[i] != sv[i]["label"]) for i in range(len(nm6)))
dlo = max(abs((d[i] - c * s[i]) - sv[i]["lo"]) for i in range(len(nm6)))
nsv = sum(1 for r in sv if r["label"])
print(f"[3] V6 판정 재현: {len(nm6)}칸 중 판정 {int((lab != 0).sum())}칸"
      f" (저장 {nsv}칸)")
print(f"    라벨 불일치 {bad}, 구간 하한 최대 차이 {dlo:.1e}, c = {c:.3f}")
gs = sorted({nm.split("_")[0] for nm, l in zip(nm6, lab) if l},
            key=lambda t: float(t[1:].replace("p", ".")))
print("    판정 칸이 있는 위험회피:", gs)
print("    칸         추정     구간 하한  구간 상한  하한-잣대  라벨")
for k in ["g0p5_w2", "g0p5_w3", "g1p5_w3", "g1p5_w5", "g1p5_w15",
          "g2_w5", "g4_w5"]:
    i = nm6.index(k)
    lo, hi = d[i] - c * s[i], d[i] + c * s[i]
    print(f"    {k:9s} {pct(d[i])}  {pct(lo)}    {pct(hi)}    "
          f"{pct(lo - E.YARD)}   {lab[i]}")

# 4. 사후 최적 비중 w* ----------------------------------------------
ws = E.wstar(X)
desc = load("V6_desc.json")
gap = np.abs(ws - np.array(desc["wstar"])).max()
print(f"[4] 사후 최적 비중(격자 0~40%), 저장값과 최대 차이 {gap:.1e}")
pairs = [f"γ{g:g}:{w * 100:.1f}%" for g, w in zip(E.GAMMAS, ws)]
for i in range(0, len(pairs), 6):
    print("    " + "  ".join(pairs[i:i + 6]))

# 5. V7 표본 밖: 해마다 고른 비중 ----------------------------------------
print("[5] 표본 밖 규칙이 해마다 직전 60개월로 고른 비중(0~15%)")
R = E.port_ret(X[None], E.WG)[0]          # (31, n)
lgs = E.logG(R)
starts = list(range(E.TRAIN, n, 12))
print("    결정 시점:", ", ".join(f"{idx[t]:%Y-%m}" for t in starts))
print(f"    (결정 {len(starts)}번)")
for g in E.GV7:
    ks = []
    for t in starts:
        cc = E.ce(lgs[:, t - E.TRAIN:t - 11], g)
        ks.append(E.WG[int(np.argmax(cc))])
    print(f"    γ={g:<4g}: " + " ".join(f"{w * 100:4.1f}%" for w in ks))

# 6. V7 판정 재현(부트스트랩 1999, 씨앗 42) -----------------------------
print("[6] 표본 밖 CE - 60/40 (연 %p)과 동시 95% 구간")
rng = C.rng_for(E.QI["V7"], 0, 0, 0)
IDX7 = C.sb_index(n, E.B_MAIN, E.L_BLOCK, rng)
d7, D7 = E.v7_stats(X, cal, IDX7)
j7 = C.judge(d7, D7, E.YARD)
mism = 0
for i, nm in enumerate(E.v7_names()):
    r = load("V7", nm + ".json")
    mism += int(j7["label"][i] != r["label"]) + int(abs(d7[i] - r["d"]) > 1e-12)
    lo = d7[i] - j7["c"] * j7["s"][i]
    hi = d7[i] + j7["c"] * j7["s"][i]
    print(f"    {nm:12s} 추정 {pct(d7[i])}  구간 [{pct(lo)}, {pct(hi)}]"
          f"  라벨 {j7['label'][i]}")
print(f"    V7 저장값과 불일치 {mism}건, c = {j7['c']:.3f}")
print(f"실행 시간 {time.time() - t0:.0f}초")
