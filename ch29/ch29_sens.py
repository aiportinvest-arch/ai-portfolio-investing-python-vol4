"""29장 민감도: 충격의 크기·길이·시점·비중을 바꿔 돌린다.

원래 책에 없는 계산이다.

(A) 비중 0·2·5·10·15% x 은퇴 첫해(366번째 달) 충격 여섯 가지:
    크기 -50·-70·-90%, 석 달 연속 -70%, 주식 동반.
(B) 충격 달을 300번째(은퇴 5년 전)부터 660번째(은퇴 25년차)까지 옮긴다.
E 수준, 세금 0%, 안정 소득 0, 원본과 같은 2만 개 삶(씨앗 43,0,0,0).
원본 함수는 읽기만 하고, 요약은 이 판의 작업 폴더(_work/ch29)에만 쓴다.
사용: DIGITAL_ROOT=<book8_digital_asset 폴더> python ch29_sens.py
"""
import json
import os
import sys
import time

sys.dont_write_bytecode = True
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV or not os.path.isdir(os.path.join(ROOT_ENV, "engine8")):
    print("원본 엔진이 없으면 out/ 의 출력을 읽으세요(DIGITAL_ROOT 미지정).")
    sys.exit(0)
sys.path.insert(0, os.path.join(ROOT_ENV, "engine8"))

import numpy as np  # noqa: E402
import core8 as C  # noqa: E402
import vh8 as H  # noqa: E402
import vi8 as V  # noqa: E402

N, CH = 20000, 2000
HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(HERE, "..", "_work", "ch29")


def p_short(LVlv, IDX, w, S, shocks):
    """부족이 있는 삶의 비중(세금 0). vj8.cell_A 와 같은 계산."""
    cnt = 0
    for a in range(0, N, CH):
        Z = LVlv[IDX[a:a + CH]].copy()
        for m, col, val in shocks:
            Z[:, m, col] = val
        r = H.port(Z, np.full(720, w))
        Wc = np.zeros(Z.shape[0])
        for k in range(360):
            Wc = (Wc + 1.0 / 12.0) * (1 + r[:, k])
        sh, _ = V.withdraw(Wc, r[:, 360:720], "fixed", S, 0.0, 0.0, 360)
        cnt += int((sh > 1e-12).any(1).sum())
    return cnt / N


def main():
    t0 = time.time()
    n, LV, _ = V.level_returns()
    path = os.path.join(ROOT_ENV, "results8", "main_x", "X_vj.json")
    S = json.loads(open(path, encoding="utf-8").read())["S"]
    IDX = C.sb_index(720, N, 6.0, C.rng_for(43, 0, 0, 0), total=n)
    E = LV["equal"]
    scen = [("충격 없음", []), ("BTC -50%", [(366, 3, -0.5)]),
            ("BTC -70%", [(366, 3, -0.7)]),
            ("BTC -90%", [(366, 3, -0.9)]),
            ("BTC -70% 석 달", [(m, 3, -0.7) for m in (366, 367, 368)]),
            ("BTC -70%+주식 -20%", [(366, 3, -0.7), (366, 0, -0.2)])]
    ws = [0.0, 0.02, 0.05, 0.10, 0.15]
    A = {}
    print("(A) 은퇴 첫해(366번째 달) 충격: 부족이 있는 삶의 비중, E, 세금 0%")
    print(f"{'충격':<20}" + "".join(f"{w * 100:>7g}%" for w in ws))
    for nm, sh in scen:
        A[nm] = [p_short(E, IDX, w, S, sh) for w in ws]
        print(f"{nm:<20}" + "".join(f"{x * 100:>7.1f}%" for x in A[nm]))
    print("충격 없음 대비 증가폭(%p):")
    for nm, _ in scen[1:]:
        d = [(x - y) * 100 for x, y in zip(A[nm], A["충격 없음"])]
        print(f"{nm:<20}" + "".join(f"{x:>+7.1f} " for x in d))
    print(f"[{time.time() - t0:.0f}초]")
    months = [300, 330, 359, 366, 390, 420, 480, 540, 600, 660]
    B = {"btc_w5": [], "joint_w0": [], "joint_w5": []}
    print("\n(B) 충격 달을 옮김: 부족이 있는 삶의 비중, E, 세금 0%")
    print("   달  은퇴 기준  BTC만 5%   동반 0%   동반 5%")
    for m in months:
        jt = [(m, 3, -0.7), (m, 0, -0.2)]
        b5 = p_short(E, IDX, 0.05, S, [(m, 3, -0.7)])
        j0 = p_short(E, IDX, 0.0, S, jt)
        j5 = p_short(E, IDX, 0.05, S, jt)
        B["btc_w5"].append(b5)
        B["joint_w0"].append(j0)
        B["joint_w5"].append(j5)
        print(f"{m:>5}{(m - 360) / 12:>+9.1f}년{b5 * 100:>9.1f}%"
              f"{j0 * 100:>9.1f}%{j5 * 100:>9.1f}%")
    os.makedirs(WORK, exist_ok=True)
    out = {"weights": ws, "A": A, "months": months, "B": B}
    path = os.path.join(WORK, "sens.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print(f"끝 ({time.time() - t0:.0f}초)")


if __name__ == "__main__":
    main()
