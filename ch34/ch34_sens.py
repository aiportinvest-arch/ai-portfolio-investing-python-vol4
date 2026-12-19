"""34장 민감도: 안정 소득이 생활비의 몇 %를 대느냐(0~90%)에 따라 부족이 있는 삶이 바뀌는 모양.

원래 책은 0%·50%·80% 세 점만 계산했다. 같은 원본 함수(vi8.withdraw)로 10% 간격을
채운다. 인출 세금 22%, 고정 인출. 시간을 줄이려고 삶 2만 명 가운데 앞의 1만 명만
쓴다(같은 씨앗, 같은 순서의 앞 절반). 그래서 50%·80% 점은 2만 명 결과와 조금 다르다.
결과 표를 찍고, 그림용 숫자를 _work/ch34/sens.json 에 쓴다(원본 폴더에는 쓰지 않는다).
"""
import json
import os
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True
DR = Path(os.environ.get("DIGITAL_ROOT", "_없음_"))
if not (DR / "engine8" / "vi8.py").is_file():
    print("원본 엔진이 없으면 out/ 의 출력을 읽으세요.")
    sys.exit(0)
WORK = Path(__file__).resolve().parent.parent / "_work" / "ch34"
os.environ.setdefault("NUMBA_CACHE_DIR", str(WORK / "numba_cache"))
sys.path.insert(0, str(DR / "engine8"))
import numpy as np  # noqa: E402
import core8 as C  # noqa: E402
import vh8 as H  # noqa: E402
import vi8 as V  # noqa: E402

t0 = time.time()
VI = DR / "results8" / "main_x" / "X_vi.json"
S = json.loads(VI.read_text(encoding="utf-8"))["S"]
n, LV, e_hist = V.level_returns()
IDX = C.sb_index(720, V.N, 6.0, C.rng_for(43, 0, 0, 0), total=n)[:10000]
SH = [round(0.1 * i, 1) for i in range(10)]
tau = 0.22
res = {}
for lv in ("below", "equal", "history"):
    for w in (0.0, 0.05):
        Z = LV[lv][IDX]
        r = H.port(Z, np.full(720, w))
        Wc = np.zeros(len(Z))
        for k in range(360):
            Wc = (Wc + 1.0 / 12.0) * (1 + r[:, k])
        for e in ("A", "B"):
            row = []
            for I in SH:
                W0 = Wc.copy() if e == "A" else np.full(len(Z), V.W0_B)
                sh, Wf = V.withdraw(W0, r[:, 360:], "fixed", S, I * S, tau, 360)
                st = V.shortfall_stats(sh, None)
                row.append({"I": I, "p_short": st["p_short"],
                            "cum_short": st["cum_short"],
                            "ruin": float((Wf <= 1e-12).mean())})
            res[e + "_" + lv + "_" + V.wtag(w)] = row
        del Z, r

print("삶 1만 명, 세금 22%, 고정 인출.")
print("칸 = 부족이 있는 삶(%), 괄호 = 30년 누적 부족액 평균(연 생활비 S 의 배수)")
for part in (SH[:5], SH[5:]):
    print("\n안정 소득 몫  " + " ".join(f"{int(I * 100):>11d}%" for I in part))
    for key, row in res.items():
        cells = [x for x in row if x["I"] in part]
        print(f"{key:12s} " + " ".join(
            f"{x['p_short'] * 100:6.2f}({x['cum_short'] / S:4.2f})" for x in cells))
print(f"\n걸린 시간 {time.time() - t0:.0f}초")
WORK.mkdir(parents=True, exist_ok=True)
(WORK / "sens.json").write_text(json.dumps({"S": S, "res": res}), encoding="utf-8")
