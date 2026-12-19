"""24장 실제 자료: x8.retire_accounts 의 계산을 2,000명씩 나눠 다시 하고 저장 결과와 견준다.

retire_accounts 는 끝에서 JSON 을 쓰므로 부르지 않는다. 같은 씨앗(43)·같은 재표집 지수를 만들고
x8.py:178-216 의 식을 그대로 옮겨 돌린 뒤 results8/main_x/X_accounts.json 과
results8/main_c/V8_retire.json(18장)을 읽어 견준다. 아무 파일도 쓰지 않는다.
환경 변수 DIGITAL_ROOT 에 book8_digital_asset 폴더를 지정한다. 인자로 세율을 주면
(예: 0 0.05 0.15) 그 세율의 바닥날 확률을 더 계산한다(ch24_sens.py 가 쓴다).
"""
import json
import os
import sys
import tempfile
import time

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
import core8 as C  # noqa: E402
import x8  # noqa: E402  (불러오기만; 계산 함수는 부르지 않는다)

EXTRA = [float(a) for a in sys.argv[1:]]
N, CH = 20000, 2000
t_start = time.time()

X, cal, idx = E.panel()
n = len(X)
infl = X[:, 3]
real = (1 + X[:, [0, 1, 2, 4]]) / (1 + infl[:, None]) - 1
scen = {"history": real.copy()}
sh = real.copy()
sh[:, 3] = real[:, 3] - real[:, 3].mean() + real[:, 0].mean()
scen["equal_mean"] = sh
rng = C.rng_for(43, 0, 0, 0)
IDX = C.sb_index(720, N, x8.L_BLOCK, rng, total=n)          # 전체를 한 번에 만든다
TAUS = {"t0": 0.0, "t10": 0.10, "t22": 0.22, "t32": 0.32}
TAUS.update({f"x{t:g}": t for t in EXTRA})


def one_chunk(R4, ids, w):
    """x8.py:182-216 을 삶 묶음 하나에 그대로 적용한다."""
    Z = R4[ids]
    m = len(ids)
    te, tb, tc = 0.6 * (1 - w), 0.4 * (1 - w), w
    e, b, c = Z[..., 0], Z[..., 1], Z[..., 3]
    gross = te * e + tb * b + tc * c
    g1 = 1 + gross
    de, db, dc = te * (1 + e) / g1, tb * (1 + b) / g1, tc * (1 + c) / g1
    z = np.zeros((m, 1))
    pe = np.concatenate([z, de[:, :-1]], 1)
    pb = np.concatenate([z, db[:, :-1]], 1)
    pc = np.concatenate([z, dc[:, :-1]], 1)
    r = gross - (x8.CO * (np.abs(te - pe) + np.abs(tb - pb)) + x8.CC * np.abs(tc - pc))
    W = np.zeros(m)
    for t in range(360):
        W = (W + 1.0 / 12.0) * (1 + r[:, t])
    w360 = W.copy()
    got = {"w360": w360}
    for tn, tau in TAUS.items():
        wd = 0.04 / 12.0 * w360 / (1.0 - tau)
        Wf = w360.copy()
        ruin = np.zeros(m, bool)
        for t in range(360, 720):
            Wf = (Wf - wd) * (1 + r[:, t])
            ruin |= Wf <= 0
            Wf = np.where(ruin, 0.0, Wf)
        got["ruin_" + tn] = ruin
        got["lt25_" + tn] = Wf < 0.25 * w360
    Wp = w360.copy()
    spend = np.zeros((m, 30))
    for k in range(30):
        a = Wp / (30 - k)
        spend[:, k] = a
        for mm in range(12):
            Wp = (Wp - a / 12.0) * (1 + r[:, 360 + 12 * k + mm])
            Wp = np.maximum(Wp, 0.0)
    ratio = spend / spend[:, [0]]
    got.update(mn=ratio.min(1), last=ratio[:, -1], first=spend[:, 0])
    return got


saved = json.load(open(os.path.join(ROOT_ENV, "results8", "main_x", "X_accounts.json"),
                       encoding="utf-8"))
v8 = json.load(open(os.path.join(ROOT_ENV, "results8", "main_c", "V8_retire.json"),
                    encoding="utf-8"))
mine, worst = {}, 0.0
for sname, R4 in scen.items():
    mine[sname] = {}
    for w in x8.WEIGHTS:
        parts = [one_chunk(R4, IDX[i:i + CH], w) for i in range(0, N, CH)]
        g = {k: np.concatenate([p[k] for p in parts]) for k in parts[0]}
        cell = {"w360_med": float(np.median(g["w360"]))}
        for tn in TAUS:
            cell["ruin_" + tn] = float(g["ruin_" + tn].mean())
            cell["left_lt25_" + tn] = float(g["lt25_" + tn].mean())
        mn = g["mn"]
        cell.update({"prop_min_ratio_p10": float(np.quantile(mn, 0.10)),
                     "prop_min_ratio_med": float(np.median(mn)),
                     "prop_share_min_lt50": float((mn < 0.5).mean()),
                     "prop_last_ratio_med": float(np.median(g["last"])),
                     "prop_first_spend_med": float(np.median(g["first"]))})
        tag = x8.wtag(w)
        mine[sname][tag] = cell
        for k, v in saved[sname][tag].items():
            worst = max(worst, abs(v - cell[k]))

print(f"경로 {N}개 × 720개월, {len(scen)}개 시나리오 × {len(x8.WEIGHTS)}개 비중,"
      f" {time.time() - t_start:.0f}초")
print(f"저장 결과(X_accounts.json)와의 최대 절대 차이: {worst:.2e}")
same = all(abs(mine[s][x8.wtag(w)]["ruin_t0"] - v8[s][x8.wtag(w)]["ruin"]) < 1e-12
           and abs(mine[s][x8.wtag(w)]["w360_med"] - v8[s][x8.wtag(w)]["w360_med"]) < 1e-9
           for s in scen for w in x8.WEIGHTS)
print("세율 0 의 바닥날 확률·은퇴 시점 중앙값 = 18장 V8_retire.json:", same)

print("\n바닥날 확률(%) — 세율 0 / 10 / 22 / 32")
for sname in scen:
    for w in x8.WEIGHTS:
        c = mine[sname][x8.wtag(w)]
        rr = " ".join(f"{100 * c['ruin_' + t]:>5.1f}" for t in ("t0", "t10", "t22", "t32"))
        print(f"  {sname:<10} {w:>5.1%}  {rr}   은퇴 시점 중앙값 {c['w360_med']:>6.1f}")

print("\n남은 연수 배분형: 첫해 대비 가장 적은 해의 지출(하위 10% 삶 / 중앙)")
for sname in scen:
    for w in (0.0, 0.05, 0.10, 0.15):
        c = mine[sname][x8.wtag(w)]
        print(f"  {sname:<10} {w:>5.1%}  하위10% {c['prop_min_ratio_p10']:.1%}"
              f"  중앙 {c['prop_min_ratio_med']:.1%}"
              f"  반 아래로 준 삶 {c['prop_share_min_lt50']:.2%}")

if EXTRA:
    print("\n추가 세율의 바닥날 확률(%)")
    print("  " + " ".join(f"{t:>6.0%}" for t in EXTRA) + "   ← 세율")
    for sname in scen:
        for w in (0.0, 0.05, 0.10, 0.15):
            c = mine[sname][x8.wtag(w)]
            cells = " ".join(f"{100 * c['ruin_x%g' % t]:>6.1f}" for t in EXTRA)
            print(f"  {cells}   {sname} {w:.0%}")

# 24.2절: 다른 인출률(3·4·5%)은 저장된 X_vh.json 을 읽기만 한다
vh = json.load(open(os.path.join(ROOT_ENV, "results8", "main_x", "X_vh.json"),
                    encoding="utf-8"))["rates"]
print("\n저장된 X_vh.json: 세후 인출률 3·4·5%, 세율 0/22 의 바닥날 확률(%)")
for sname in scen:
    for w in (0.0, 0.10):
        c = vh[sname][x8.wtag(w)]
        cells = "  ".join(f"{r}% {100 * c['ruin_r%d_t0' % r]:>4.1f}"
                          f"/{100 * c['ruin_r%d_t22' % r]:>4.1f}" for r in (3, 4, 5))
        print(f"  {sname:<10} {w:>5.1%}  {cells}")
ok = all(abs(vh[s][x8.wtag(w)][f"ruin_r4_{t}"] - mine[s][x8.wtag(w)]["ruin_" + t]) < 1e-12
         for s in scen for w in x8.WEIGHTS if x8.wtag(w) in vh[s] for t in ("t0", "t22"))
print("  4% 칸 = 위에서 다시 계산한 값:", ok)
