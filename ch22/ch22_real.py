"""22장 실제 자료: vk8.withdraw_rmd 를 실제 재표집 경로 2만 개에 다시 돌려 저장 결과와 견준다.

vk8.run() 은 결과 파일을 쓰므로 부르지 않는다. run() 의 (1) 부분(vk8.py:100-113)을
같은 함수·같은 씨앗으로 2,000명씩 나눠 다시 계산한다(삶마다 독립이므로 값이 같다).
환경 변수 DIGITAL_ROOT 에 book8_digital_asset 폴더를 지정한다. 원본 폴더에는
아무것도 쓰지 않는다(numba 캐시는 임시 폴더). 인자 75 를 주면 RMD 나이를 75세로.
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
    print("원본 엔진이 없으면 out/ 의 출력을 읽으세요.")
    sys.exit(0)
sys.path.insert(0, os.path.join(ROOT_ENV, "engine8"))

import numpy as np  # noqa: E402
import core8 as C  # noqa: E402
import vh8 as H  # noqa: E402
import vi8 as V  # noqa: E402
import vk8 as K  # noqa: E402

RMD_AGE = int(sys.argv[1]) if len(sys.argv) > 1 else K.RMD_AGE
K.RMD_AGE = RMD_AGE            # withdraw_rmd 는 모듈 전역 RMD_AGE 를 읽는다
CHUNK = 2000
t0 = time.time()


def load(name):
    p = os.path.join(ROOT_ENV, "results8", "main_x", name)
    with open(p, encoding="utf-8") as f:
        return json.load(f)


if RMD_AGE == 73:
    print("vk8.tests() — 원본의 자체 시험")
    K.tests()

saved = load("X_vk.json")
S = load("X_vi.json")["S"]
n, LV, e_hist = V.level_returns()
rng = C.rng_for(43, 0, 0, 0)
IDX = C.sb_index(720, K.N, 6.0, rng, total=n)    # vk8.py:96-97 과 같은 씨앗·크기
print(f"\n생활비 S = {S:.4f}(납입액 몇 년치), 시작 자산 {V.W0_B},"
      f" 표본 {n}개월, 삶 {K.N}개, RMD 나이 {RMD_AGE}")


def combine(parts):
    """조각별 결과를 2만 명 전체 값으로 합친다(조각 크기가 같아 평균의 평균 = 전체 평균)."""
    out = {}
    for key in ("p_short", "months_short", "max_run", "cum_short"):
        out[key] = float(np.mean([p[key] for p in parts]))
    allf = np.concatenate([p["_final"] for p in parts])
    out["ruin"] = float((allf <= 1e-12).mean())
    out["final_med"] = float(np.median(allf))
    if "_forced" in parts[0]:
        out["forced_share"] = float(np.concatenate([p["_forced"] for p in parts]).mean())
        out["moved_mean"] = float(np.concatenate([p["_moved"] for p in parts]).mean())
    return out


rows = []
for lv in ("equal", "history"):
    for w in K.W5:
        for tn, tau in V.TAUS.items():
            pl, rm = [], []
            for s0 in range(0, K.N, CHUNK):
                ids = IDX[s0:s0 + CHUNK]
                m = ids.shape[0]
                r = H.port(LV[lv][ids], np.full(720, w))[:, 360:]
                sh0, W0f = V.withdraw(np.full(m, V.W0_B), r, "fixed", S, 0.0, tau, 360)
                st0 = V.shortfall_stats(sh0, None)
                st0["_final"] = W0f
                sh, acct, side, forced, moved = K.withdraw_rmd(
                    np.full(m, V.W0_B), r, S, 0.0, tau)
                st = V.shortfall_stats(sh, None)
                st.update(_final=acct + side, _forced=forced, _moved=moved)
                pl.append(st0)
                rm.append(st)
            rows.append((lv, K.wtag(w), tn, combine(pl), combine(rm)))

print("\n경우         강제된 삶  옮긴 세후  부족 있는 삶  94세 총자산(없음 / 있음)")
for lv, wt, tn, a, b in rows:
    case = f"{lv[0].upper()}, {wt}, {tn}"
    print(f"{case:<12} {b['forced_share']:>7.1%}  {b['moved_mean']:>8.2f}"
          f"  {b['p_short']:>10.1%}   {a['final_med']:>7.2f} / {b['final_med']:>7.2f}")

if RMD_AGE == 73:
    worst = 0.0
    for lv, wt, tn, a, b in rows:
        sv = saved["rmd"][lv][wt][tn]
        for k in ("forced_share", "moved_mean", "p_short", "final_med", "cum_short", "ruin"):
            worst = max(worst, abs(sv["rmd"][k] - b[k]))
        for k in ("p_short", "final_med", "cum_short"):
            worst = max(worst, abs(sv["plain"][k] - a[k]))
    print(f"\n저장 결과(results8/main_x/X_vk.json 의 rmd)와 최대 절대 차이: {worst:.2e}")
print(f"걸린 시간 {time.time() - t0:.0f}초")
