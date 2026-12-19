"""16장 실제 자료: v8.py 의 V4(월 자기상관)·V5(표본 밖 비중 규칙)를 다시 돌려 저장 결과와 대조하고,
서술 값(해마다 순위 지속, walk-forward 가 고른 비중)을 날짜와 함께 다시 잰다.

원본 엔진은 읽기만 한다(v8.main 은 결과 파일을 쓰므로 부르지 않는다).
실행: 환경 변수 DIGITAL_ROOT 에 book8_digital_asset 폴더를 지정한다.
"""

import json
import os
import sys
import tempfile

sys.dont_write_bytecode = True
os.environ.setdefault("NUMBA_CACHE_DIR", os.path.join(tempfile.gettempdir(), "vol04_numba"))
sys.stdout.reconfigure(encoding="utf-8")
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
ENGINE = os.path.join(ROOT_ENV or "", "engine8")
if not ROOT_ENV or not os.path.isfile(os.path.join(ENGINE, "v8.py")):
    print("환경 변수 DIGITAL_ROOT(book8_digital_asset 폴더)가 없습니다."
          " 원본 엔진이 없으면 out/ 의 출력을 읽으세요.")
    sys.exit(0)
sys.path.insert(0, ENGINE)

import numpy as np  # noqa: E402
import core8 as C  # noqa: E402
import v8  # noqa: E402

SAVED = os.path.join(ROOT_ENV, "results8", "main_v")


def saved(q, nm):
    with open(os.path.join(SAVED, q, nm + ".json"), encoding="utf-8") as f:
        return json.load(f)


def btc_index():
    p = v8.panel()
    return p.loc["2014-09":"2026-06", ["US_EQ", "US_BOND", "TBILL", "BTC"]].dropna().index


def main():
    data = v8.data_all()
    X, cal = data["BTC"]
    ix = btc_index()

    print("[1] 판정 다시 돌리기(같은 씨앗, B=1999) — 저장 결과와 대조")
    for q in ("V4", "V5"):
        rng = C.rng_for(v8.QI[q], 0, 0, 0)
        d, D, names = v8.stats(q, data, v8.B_MAIN, rng)
        j = C.judge(d, D, v8.YARD[q])
        worst = 0.0
        print(f"  {q}  잣대 {v8.YARD[q]}  가족 임계값 c = {j['c']:.3f}")
        for i, nm in enumerate(names):
            lo = d[i] - j["c"] * j["s"][i]
            hi = d[i] + j["c"] * j["s"][i]
            sv = saved(q, nm)
            worst = max(worst, abs(d[i] - sv["d"]), abs(lo - sv["lo"]), abs(hi - sv["hi"]))
            print(f"    {nm:8s} {d[i]:+.4f} [{lo:+.4f}, {hi:+.4f}]"
                  f" 라벨 {int(j['label'][i]):+d} | 저장 라벨 {sv['label']:+d}")
        print(f"    저장 결과와의 최대 차이 {worst:.2e}")

    print("\n[2] walk-forward 가 비중을 정한 달(처음 36개월 뒤 첫 달, 그 뒤 매년 1월)")
    raw, picked = [], []
    for t in range(v8.TRAIN, len(X)):
        if t == v8.TRAIN or cal[t] == 0:
            m = v8.mv_weight(X[t - v8.TRAIN:t])
            raw.append(m)
            picked.append(float(np.clip(m, 0, 0.15)))
            print(f"    {ix[t]:%Y-%m} (창 {ix[t - v8.TRAIN]:%Y-%m}~{ix[t - 1]:%Y-%m}):"
                  f" 최소분산 {m * 100:+6.2f}% -> 고른 비중 {picked[-1] * 100:.2f}%")
    with open(os.path.join(SAVED, "V_desc.json"), encoding="utf-8") as f:
        desc = json.load(f)
    same = np.allclose(picked, desc["wf_mv_weights"])
    print(f"    결정 {len(picked)}번, 0 인 해 {sum(p == 0 for p in picked)}번,"
          f" 저장 경로와 같은가 {same}")

    print("\n[3] 표본 밖 샤프 비율(2017-09~2026-06, 106개월, 비용 뺀 뒤)")
    for rule in ("MV", "F5"):
        diff = v8.wf_sharpe(X[None], cal, rule)[0]
        print(f"    {rule}: 규칙 − 60/40 = {diff:+.4f}")

    print("\n[4] 해마다 순위 지속(서술): 겹치지 않는 12개월 구간")
    n = len(X) // 12
    for i in range(n):
        s = X[i * 12:(i + 1) * 12]
        r = np.corrcoef(s[:, 3], s[:, 0])[0, 1]
        sd = s[:, 3].std(ddof=1)
        print(f"    {ix[i * 12]:%Y-%m}~{ix[i * 12 + 11]:%Y-%m}: 월 변동성 {sd:.3f},"
              f" 수익 {np.prod(1 + s[:, 3]) - 1:+8.1%}, 주식 상관 {r:+.2f}")
    print(f"    버린 마지막 {len(X) - n * 12}개월: {ix[n * 12]:%Y-%m}~{ix[-1]:%Y-%m}")
    rp = v8.rank_persist(X)
    print("    스피어만(이웃한 해끼리):", {k: (round(v, 3) if isinstance(v, float) else v)
                                    for k, v in rp.items()})
    print("    저장:", {k: (round(v, 3) if isinstance(v, float) else v)
                      for k, v in desc["rank_persist_btc"].items()})


if __name__ == "__main__":
    main()
