"""28장 실제 자료로 돌려 보기.

원본 vj8 의 생성기 여섯(평균 블록 1·3·6·12개월, 표본 앞 절반·뒤 절반)을 같은 씨앗
rng_for(43, 10+j, 0, 0) 으로 다시 만들고,
vj8.cell_A 와 같은 계산(30년 적립 → 고정 생활비 30년 인출)을
원본 vh8.port·vi8.withdraw·vi8.shortfall_stats 로 되풀이해 저장된 X_vj.json(gen)과 대조한다.
삶을 2,500명씩 나눠 계산한다(평균은 조각 평균의 평균, 중앙값은 전체를 모아서).
2만 명 × 여섯 생성기 × 세 수준 × 두 비중이라 3분 남짓 걸린다. 원본 폴더에는 쓰지 않는다.
사용: DIGITAL_ROOT=<book8_digital_asset 폴더> python ch28_real.py
"""
import json
import os
import sys
import time

sys.dont_write_bytecode = True
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV or not os.path.isdir(os.path.join(ROOT_ENV, "engine8")):
    print("DIGITAL_ROOT(book8_digital_asset 폴더)가 없습니다.")
    print("원본 엔진이 없으면 out/ 의 출력을 읽으세요.")
    sys.exit(0)
sys.path.insert(0, os.path.join(ROOT_ENV, "engine8"))

import numpy as np  # noqa: E402
import core8 as C  # noqa: E402
import vh8 as H  # noqa: E402
import vi8 as V  # noqa: E402
import vj8 as J  # noqa: E402

N, CH = 20000, 2500


def cell(Z, w, S):
    """vj8.cell_A(vj8.py:33-41)를 조각으로 나눠 계산. 세율 0·22% 두 칸."""
    Ws, acc = [], {tn: {} for tn in V.TAUS}
    for a in range(0, N, CH):
        r = H.port(Z[a:a + CH], np.full(Z.shape[1], w))
        Wc = np.zeros(r.shape[0])
        for k in range(360):
            Wc = (Wc + 1.0 / 12.0) * (1 + r[:, k])
        Ws.append(Wc)
        for tn, tau in V.TAUS.items():
            sh, Wf = V.withdraw(Wc.copy(), r[:, 360:720], "fixed", S, 0.0, tau, 360)
            st = V.shortfall_stats(sh, None)
            st["ruin"] = float((Wf <= 1e-12).mean())
            for k2, v in st.items():
                acc[tn].setdefault(k2, []).append(v)
    W = np.concatenate(Ws)
    out = {}
    for tn in V.TAUS:
        out[tn] = {k2: float(np.mean(v)) for k2, v in acc[tn].items()}
        out[tn]["w360_med"] = float(np.median(W))
        out[tn]["w360_p10"] = float(np.quantile(W, 0.10))
    return out


def main():
    t0 = time.time()
    path = os.path.join(ROOT_ENV, "results8", "main_x", "X_vj.json")
    with open(path, encoding="utf-8") as f:
        VJ = json.load(f)
    S = VJ["S"]
    n, LV, _ = V.level_returns()
    h = n // 2
    print(f"표본 {n}개월, 앞 절반 0~{h - 1}, 뒤 절반 {h}~{n - 1} ({h}개월씩), S = {S:.6f}")
    for nm, sl in (("전체", slice(0, n)), ("앞 절반", slice(0, h)), ("뒤 절반", slice(h, n))):
        e = LV["history"][sl, 0].mean()
        b = LV["history"][sl, 3].mean()
        be = LV["equal"][sl, 3].mean()
        print(f"  {nm:<5} 주식 {e:+.3%}/월, 비트코인(역사) {b:+.3%}, 비트코인(같음) {be:+.3%}")
    specs = [("block1", 1.0, 0, n), ("block3", 3.0, 0, n), ("block6", 6.0, 0, n),
             ("block12", 12.0, 0, n), ("first_half", 6.0, 0, n // 2),
             ("second_half", 6.0, n // 2, n)]                       # vj8.py:66
    worst = 0.0
    print("\n부족이 한 달이라도 있는 삶(세금 0) / 비트코인 없는 은퇴 자산 중앙값")
    print("생성기       낮음 w0  낮음 w5  같음 w0  같음 w5  역사 w0  역사 w5   은퇴자산")
    for j, (nm, L, a, b) in enumerate(specs):
        rng = C.rng_for(43, 10 + j, 0, 0)                           # vj8.py:68-69
        IDX = C.sb_index(720, N, L, rng, total=b - a) + a
        row, med = [], 0.0
        for lv in J.LVS:
            for w in J.W5:
                c = cell(LV[lv][IDX], w, S)
                s = VJ["gen"][nm][lv][J.wtag(w)]
                for tn in V.TAUS:
                    worst = max([worst] + [abs(c[tn][k] - s[tn][k]) for k in s[tn]])
                row.append(c["t0"]["p_short"])
                if lv == "equal" and w == 0.0:
                    med = c["t0"]["w360_med"]
        print(f"{nm:<12}" + "".join(f"{p:>9.2%}" for p in row) + f"{med:>10.1f}")
    print(f"\n저장된 X_vj.json(gen)과의 최대 차이: {worst:.2e}")
    print("vj8.check() (저장된 JSON 끼리의 대조, 읽기만):", end=" ")
    J.check()
    print(f"걸린 시간 {time.time() - t0:.0f}초")


if __name__ == "__main__":
    main()
