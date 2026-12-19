"""27장 실제 자료로 돌려 보기.

원본 vi8.withdraw(고정·정률·남은 연수), vj8.withdraw_gr(단순 가드레일),
vk8.withdraw_gk(GK 변형 가드레일과 75% 하한)를 읽기 전용으로 불러,
책과 같은 2만 명(씨앗 43,0,0,0)·같은 은퇴 자산 80으로 실험 B를 다시 계산하고
저장된 X_vi.json(B)·X_vj.json(gr)·X_vk.json(gk)와 대조한다.
이어 vl8.path_one 으로 예시 경로를 다시 만들어 X_vl.json 과 대조한다.
비중 0%·5%, 안정 소득 0, 세금 0·22% 칸만 계산한다(책의 나머지 칸은 저장값을 읽는다).
삶을 2,500명씩 나눠 계산한다. 원본 폴더에는 쓰지 않는다.
사용: DIGITAL_ROOT=<book8_digital_asset 폴더> python ch27_real.py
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
import vk8 as K  # noqa: E402
import vl8 as L  # noqa: E402

N, CH = 20000, 2500
RULES = ("fixed", "rate", "finite", "gr", "gk", "gk_floor")


def load(name):
    path = os.path.join(ROOT_ENV, "results8", "main_x", name)
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def run_rule(rule, r, cpi, S, tau):
    W0 = np.full(r.shape[0], V.W0_B)
    if rule in ("fixed", "rate", "finite"):
        return V.withdraw(W0, r, rule, S, 0.0, tau, 360)            # vi8.py:107
    if rule == "gr":
        return J.withdraw_gr(W0, r, S, 0.0, tau, 360, V.W0_B)       # vj8.py:98
    fl = K.FLOOR_SHARE * S if rule == "gk_floor" else None
    return K.withdraw_gk(W0, r, cpi, S, 0.0, tau, 360, fl)          # vk8.py:122


def saved_cell(VI, VJ, VK, lv, wt, rule, tn):
    if rule in ("fixed", "rate", "finite"):
        return VI["B"][lv][wt][f"{rule}_i0_{tn}"]
    if rule == "gr":
        return VJ["gr"][lv][wt][f"i0_{tn}"]
    return VK["gk"][lv][wt][f"{rule}_i0_{tn}"]


def main():
    t0 = time.time()
    VI, VJ, VK, VL = load("X_vi.json"), load("X_vj.json"), load("X_vk.json"), load("X_vl.json")
    S = VI["S"]
    n, LV, _ = V.level_returns()
    IDX = C.sb_index(720, N, 6.0, C.rng_for(43, 0, 0, 0), total=n)
    cpi_all = K.cpi_months()
    print(f"S = {S:.6f}, 출발 자산 {V.W0_B}, 4% × 80 = {V.S_RULE * V.W0_B:.4f}")
    print(f"인출기 월 물가 평균(표본 {n}개월): {cpi_all.mean():.4%}")
    worst = 0.0
    for tn, tau in V.TAUS.items():
        rows = []
        for lv in V.LEVELS:
            for w in (0.0, 0.05):
                wt = V.wtag(w)
                acc = {rule: {"cum_short": [], "p_short": [], "ruin": []} for rule in RULES}
                for a in range(0, N, CH):
                    ix = IDX[a:a + CH]
                    r = H.port(LV[lv][ix], np.full(720, w))[:, 360:]
                    cpi = cpi_all[ix][:, 360:]
                    for rule in RULES:
                        sh, Wf = run_rule(rule, r, cpi, S, tau)
                        st = V.shortfall_stats(sh, None)
                        acc[rule]["cum_short"].append(st["cum_short"])
                        acc[rule]["p_short"].append(st["p_short"])
                        acc[rule]["ruin"].append(float((Wf <= 1e-12).mean()))
                cols = []
                for rule in RULES:
                    m = {k: float(np.mean(v)) for k, v in acc[rule].items()}
                    s = saved_cell(VI, VJ, VK, lv, wt, rule, tn)
                    worst = max([worst] + [abs(m[k] - s[k]) for k in m])
                    cols.append(f"{m['cum_short']:>6.2f}/{m['p_short']:>6.1%}"
                                f"/{m['ruin']:>6.1%}")
                rows.append((f"{lv:<8} {w:>4.0%} ", cols))
        for part in (RULES[:3], RULES[3:]):
            print(f"\n세금 {tau:.0%}, 안정 소득 0: 누적 부족 / 부족 있는 삶 / 바닥난 삶")
            print("수준     비중 " + "".join(f"{r:>21}" for r in part))
            j = RULES.index(part[0])
            for head, cols in rows:
                print(head + "".join(f"{c:>21}" for c in cols[j:j + 3]))
    print(f"\n저장된 X_vi(B)·X_vj(gr)·X_vk(gk) 와의 최대 차이: {worst:.2e}")
    # 예시 경로(vl8.py:63-88 의 선정과 path_one) 다시 만들기
    r0 = H.port(LV["equal"][IDX], np.zeros(720))[:, 360:]
    cum = np.prod(1 + r0, axis=1)
    cpi = cpi_all[IDX][:, 360:]
    worst_p, bad = 0.0, 0
    print("\n예시 경로: 비트코인 없는 60/40 의 인출기 누적 수익 백분위에 가장 가까운 삶")
    for qn, q in L.QUANT.items():
        i = int(np.argmin(np.abs(cum - np.quantile(cum, q))))
        sel = VL["select"][qn]
        print(f"  {qn}: 삶 {i} (저장 {sel['life']}), 누적 {cum[i]:.3f}배")
        for lv in L.LEVELS:
            for w in L.WEIGHTS:
                wt = "w0" if w == 0.0 else "w5"
                r = H.port(LV[lv][IDX[i:i + 1]], np.full(720, w))[:, 360:]
                for rule in L.RULES:
                    sp, bal = L.path_one(rule, r[0], cpi[i], S)
                    cell = VL["paths"][qn][f"{lv}_{wt}"][rule]
                    worst_p = max(worst_p, float(np.max(np.abs(sp - cell["spend_annual"]))),
                                  float(np.max(np.abs(bal - cell["balance"]))))
                    if rule == "gk":
                        sh, Wf = K.withdraw_gk(np.full(1, 80.0), r, cpi[i:i + 1],
                                               S, 0.0, 0.0, 360)
                    else:
                        sh, Wf = V.withdraw(np.full(1, 80.0), r, rule, S, 0.0, 0.0, 360)
                    ss = float(np.sum(np.maximum(S - sp, 0.0)) / 12.0)
                    bad += (abs(ss - float(sh.sum())) > 1e-9
                            or abs(bal[-1] - float(Wf[0])) > 1e-9)
                    if qn == "p10" and lv == "equal" and w == 0.05:
                        print(f"    equal 5% {rule:<6}: 가장 낮은 지출 {sp.min() / S:.3f}×S,"
                              f" 마지막 잔액 {bal[-1]:.2f},"
                              f" 목표 미달 달 {(sp < S * (1 - 1e-9)).sum()}")
    print(f"저장된 X_vl.json 과의 최대 차이: {worst_p:.2e}")
    print(f"한 삶 함수(path_one)와 벡터 함수의 부족 합·잔액 불일치: {bad}")
    print(f"걸린 시간 {time.time() - t0:.0f}초")


if __name__ == "__main__":
    main()
