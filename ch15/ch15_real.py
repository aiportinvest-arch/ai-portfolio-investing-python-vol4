"""15장 실제 자료: v8.py 의 V1(상관 수준)·V2(상관 변화)·V3(비중별 변동성)를 다시 돌려
저장 결과(results8/main_v)와 대조하고, 서술 값(최소분산 비중, 36개월 롤링 상관)을 다시 잰다.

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
import pandas as pd  # noqa: E402
import core8 as C  # noqa: E402
import v8  # noqa: E402

SAVED = os.path.join(ROOT_ENV, "results8", "main_v")


def saved(q, nm):
    with open(os.path.join(SAVED, q, nm + ".json"), encoding="utf-8") as f:
        return json.load(f)


def months(asset):
    p = v8.panel()
    start = "2014-09" if asset == "BTC" else "2016-01"
    s = p.loc[start:"2026-06", ["US_EQ", "US_BOND", "TBILL", asset]].dropna()
    return s.index


def main():
    data = v8.data_all()
    print("[0] 표본")
    for a in ("BTC", "ETH"):
        ix = months(a)
        print(f"    {a}: {len(ix)}개월, {ix[0]:%Y-%m} ~ {ix[-1]:%Y-%m}")
    X, cal = data["BTC"]
    base = 0.6 * X[:, 0] + 0.4 * X[:, 1]
    sb = base.std(ddof=1) * np.sqrt(12)
    sc = X[:, 3].std(ddof=1) * np.sqrt(12)
    rho = np.corrcoef(base, X[:, 3])[0, 1]
    print(f"    연 변동성: 60/40 {sb:.4f}, 비트코인 {sc:.4f} (비율 {sc / sb:.2f}배),"
          f" 비트코인-60/40 상관 {rho:.4f}")

    print("\n[1] 판정 다시 돌리기(같은 씨앗, B=1999) — 저장 결과와 대조")
    for q in ("V1", "V2", "V3"):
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
            if q == "V3":
                print(f"    {nm:6s} {d[i] * 100:+6.3f}%p [{lo * 100:+6.3f}, {hi * 100:+6.3f}]"
                      f" 라벨 {int(j['label'][i]):+d} | 저장 라벨 {sv['label']:+d}")
            else:
                print(f"    {nm:8s} {d[i]:+.3f} [{lo:+.3f}, {hi:+.3f}]"
                      f" 라벨 {int(j['label'][i]):+d} | 저장 라벨 {sv['label']:+d}")
        print(f"    저장 결과와의 최대 차이 {worst:.2e}")

    print("\n[2] V2 의 두 반쪽(앞 h 개월, 뒤 h 개월)")
    for a in ("BTC", "ETH"):
        Xa, _ = data[a]
        ix = months(a)
        h = len(Xa) // 2
        A, Bh = Xa[:h], Xa[len(Xa) - h:]
        c1, c2 = v8.v1(A), v8.v1(Bh)
        print(f"    {a}: 전반 {ix[0]:%Y-%m}~{ix[h - 1]:%Y-%m}, 후반 {ix[len(Xa) - h]:%Y-%m}~"
              f"{ix[-1]:%Y-%m} (각 {h}개월)")
        print(f"        주식 상관 {c1[0]:+.3f} -> {c2[0]:+.3f},"
              f" 채권 상관 {c1[1]:+.3f} -> {c2[1]:+.3f}")

    print("\n[3] 최소분산 비중(서술)")
    with open(os.path.join(SAVED, "V_desc.json"), encoding="utf-8") as f:
        desc = json.load(f)
    rng = C.rng_for(33, 1, 0, 0)
    IDX = C.sb_index(len(X), v8.B_MAIN, v8.L_BLOCK, rng)
    mw = v8.mv_weight(X[IDX])
    print(f"    표본 {v8.mv_weight(X) * 100:+.2f}%  부트스트랩 2.5%~97.5%"
          f" [{np.quantile(mw, 0.025) * 100:+.2f}, {np.quantile(mw, 0.975) * 100:+.2f}]"
          f"  | 저장 {desc['mv_weight'] * 100:+.2f}%"
          f" [{desc['mv_weight_p025'] * 100:+.2f}, {desc['mv_weight_p975'] * 100:+.2f}]")
    vb, vc = base.var(ddof=1), X[:, 3].var(ddof=1)
    print(f"    상관이 0이었다면 vb/(vb+vc) = {vb / (vb + vc) * 100:.2f}%")
    print(f"    5% 비중일 때 포트폴리오 분산 중 비트코인 몫 {desc['share_w5_actual']:.3f}"
          f" (상관이 1이었다면 {desc['share_w5_if_corr1']:.3f})")
    for a in ("ETH",):
        Xa, _ = data[a]
        print(f"    (참고) 이더 표본 최소분산 비중 {v8.mv_weight(Xa) * 100:+.2f}%")

    print("\n[4] 36개월 롤링 상관(서술)")
    ix = months("BTC")
    s = pd.Series(X[:, 3], ix)
    rc = s.rolling(36).corr(pd.Series(X[:, 0], ix)).dropna()
    rb = s.rolling(36).corr(pd.Series(X[:, 1], ix)).dropna()
    for nm, r in (("주식", rc), ("채권", rb)):
        print(f"    {nm}: 첫 창 끝 {r.index[0]:%Y-%m}, 최소 {r.min():+.3f}({r.idxmin():%Y-%m}),"
              f" 최대 {r.max():+.3f}({r.idxmax():%Y-%m}), 마지막 {r.iloc[-1]:+.3f}")
    print(f"    저장: 주식 최소 {desc['rolling36_corr_eq_min']:+.3f} 최대"
          f" {desc['rolling36_corr_eq_max']:+.3f} 마지막 {desc['rolling36_corr_eq_last']:+.3f}")


if __name__ == "__main__":
    main()
