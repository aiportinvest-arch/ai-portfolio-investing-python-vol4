"""11장 실제 자료: latam8.panel11 로 아르헨티나 자료(공식 환율·INDEC 물가·BADLAR)를 읽고,
latam8.main11 의 창 계산을 파일 쓰기 없이 다시 해 저장 결과(results8/main/Q11/none)와 대조한다.

환경 변수 DIGITAL_ROOT 에 book8_digital_asset 폴더를 지정한다. 원본 폴더에는 쓰지 않는다.
"""

import json
import os
import sys
import tempfile

sys.dont_write_bytecode = True
os.environ.setdefault(
    "NUMBA_CACHE_DIR", os.path.join(tempfile.gettempdir(), "vol04_numba")
)
sys.stdout.reconfigure(encoding="utf-8")
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV or not os.path.isdir(os.path.join(ROOT_ENV, "engine8")):
    print(
        "원본 엔진이 없으면 out/ 의 출력을 읽으세요. (환경 변수 DIGITAL_ROOT ="
        " book8_digital_asset 폴더)"
    )
    sys.exit(0)
sys.path.insert(0, os.path.join(ROOT_ENV, "engine8"))

import numpy as np  # noqa: E402
import latam8 as LA  # noqa: E402


def windows(df, h, L, c, lag=0, haircut=0.0, skip0=True):
    """latam8.py:158-166 의 창 계산. lag=1 이면 같은 달 말 금리를 그달에 적용(민감도용), haircut 은 금리에서 뺄 %p."""
    fx, cpi, bad = (
        df["fx"].to_numpy(),
        df["cpi"].to_numpy(),
        df["badlar"].to_numpy() - haircut,
    )
    n = len(df)
    out = []
    for s in range(0, n - h):
        if skip0 and s == 0:
            continue
        e = s + h
        infl = cpi[e] / cpi[s]
        dep = np.prod(1 + bad[s + lag : e + lag] / 100.0 / 12.0) / infl
        cash = fx[e] / fx[s] / infl
        stb = (1 - c) ** 2 * (1 - L) * fx[e] / fx[s] / infl
        out.append((df.index[s], dep - 1, stb - 1, cash - 1))
    return out


def main():
    df = LA.panel11()
    print(
        f"자료 {df.index[0]} ~ {df.index[-1]}, {len(df)}개월. 첫 줄: 환율"
        f" {df['fx'].iloc[0]:.2f}페소, BADLAR {df['badlar'].iloc[0]:.2f}%, 끝 줄: 환율"
        f" {df['fx'].iloc[-1]:.1f}페소, BADLAR {df['badlar'].iloc[-1]:.2f}%"
    )
    print(
        f"기간 물가 배수 {df['cpi'].iloc[-1] / df['cpi'].iloc[0]:.1f}배, 환율 배수"
        f" {df['fx'].iloc[-1] / df['fx'].iloc[0]:.1f}배"
    )
    base = os.path.join(ROOT_ENV, "results8", "main", "Q11", "none")
    print(
        "보유 손실  비용  창수  예금중앙  스테이블중앙  현금중앙  스테이블>예금 "
        " 현금>예금  예금실질<0  저장값과 최대차이"
    )
    for h in LA.Q11_H:
        for L in LA.Q11_LOSS:
            for c in LA.Q11_COST:
                w = windows(df, h, L, c)
                R_dep, R_stb, R_cash = (np.array([x[k] for x in w]) for k in (1, 2, 3))
                q = lambda a: [float(np.quantile(a, x)) for x in (0.1, 0.5, 0.9)]
                rec = {
                    "n_windows": len(R_dep),
                    "deposit_p10_p50_p90": q(R_dep),
                    "stablecoin_p10_p50_p90": q(R_stb),
                    "dollar_cash_p10_p50_p90": q(R_cash),
                    "share_stable_beats_deposit": float(np.mean(R_stb > R_dep)),
                    "share_cash_beats_deposit": float(np.mean(R_cash > R_dep)),
                    "share_stable_negative_real": float(np.mean(R_stb < 0)),
                    "share_deposit_negative_real": float(np.mean(R_dep < 0)),
                }
                sv = json.load(
                    open(
                        os.path.join(
                            base, f"h{h}_loss{int(L * 100)}_cost{c * 100:g}.json"
                        ),
                        encoding="utf-8",
                    )
                )
                diff = 0.0
                for k, v in rec.items():
                    diff = max(
                        diff,
                        float(
                            np.max(np.abs(np.array(v, float) - np.array(sv[k], float)))
                        ),
                    )
                print(
                    f"{h:>3} {L * 100:4.0f}% {c * 100:4.1f}% {rec['n_windows']:>4}"
                    f" {rec['deposit_p10_p50_p90'][1] * 100:8.1f}%"
                    f" {rec['stablecoin_p10_p50_p90'][1] * 100:10.1f}%"
                    f" {rec['dollar_cash_p10_p50_p90'][1] * 100:8.1f}%"
                    f" {rec['share_stable_beats_deposit'] * 100:11.1f}%"
                    f" {rec['share_cash_beats_deposit'] * 100:9.1f}%"
                    f" {rec['share_deposit_negative_real'] * 100:9.1f}%   {diff:.1e}"
                )
    # 손익분기: 스테이블 > 예금 ⇔ (현금+1)/(예금+1) > 1/((1-c)^2 (1-L))
    w = windows(df, 12, 0.0, 0.0)
    ratio = np.array([(1 + x[3]) / (1 + x[1]) for x in w])
    print(
        "1년 창의 '현금 ÷ 예금' 배수 분포: 10%·50%·90% =",
        np.round(np.quantile(ratio, [0.1, 0.5, 0.9]), 3),
    )
    for L in (0.0, 0.10):
        for c in (0.005, 0.03):
            th = 1 / ((1 - c) ** 2 * (1 - L))
            print(
                f"  손실 {L * 100:3.0f}%, 비용 {c * 100:3.1f}%: 손익분기 {th:.4f}배,"
                f" 넘은 창 {np.mean(ratio > th) * 100:5.1f}%"
            )
    print(
        "  손실 10% 의 두 손익분기(1.1223, 1.1809) 사이에 든 창:",
        int(np.sum((ratio > 1 / (0.995**2 * 0.9)) & (ratio <= 1 / (0.97**2 * 0.9)))),
    )
    print(
        "시작 연도별 1년 창(손실 0, 비용 0.5%): 연도, 창 수, 스테이블>예금 비율, 예금"
        " 실질 중앙"
    )
    w = windows(df, 12, 0.0, 0.005)
    years = sorted({x[0].year for x in w})
    for y in years:
        g = [x for x in w if x[0].year == y]
        print(
            f"  {y}  {len(g):>2}  {np.mean([x[2] > x[1] for x in g]) * 100:5.1f}% "
            f" {np.median([x[1] for x in g]) * 100:6.1f}%"
        )


def panel11_sorted():
    """latam8.panel11 과 같되, 일별 자료를 날짜순으로 정렬한 뒤 달의 마지막 값을 고른다."""
    import pandas as pd

    lat = os.path.join(ROOT_ENV, "data8", "latam")

    def last(fname):
        s = pd.Series(json.load(open(os.path.join(lat, fname), encoding="utf-8")))
        s = s.dropna()
        s.index = pd.to_datetime(s.index)
        s = s.sort_index()
        return s.groupby(s.index.to_period("M")).last()

    df = LA.panel11()
    out = df.copy()
    out["fx"] = last("bcra_usd_daily.json").reindex(df.index)
    out["badlar"] = last("bcra_badlar_daily.json").reindex(df.index)
    return out


def check_order():
    """일별 파일이 날짜순인지, 순서가 '달의 마지막 값'을 바꾸는지 본다."""
    lat = os.path.join(ROOT_ENV, "data8", "latam")
    for fname in ("bcra_usd_daily.json", "bcra_badlar_daily.json"):
        keys = list(json.load(open(os.path.join(lat, fname), encoding="utf-8")))
        print(
            f"  {fname}: 처음 키 {keys[0]}, 끝 키 {keys[-1]}, 날짜순인가"
            f" {keys == sorted(keys)}"
        )
    df, ds = LA.panel11(), panel11_sorted()
    print(
        f"  115개월 가운데 환율이 달라지는 달 {int((df['fx'] != ds['fx']).sum())},"
        f" BADLAR 가 달라지는 달 {int((df['badlar'] != ds['badlar']).sum())}"
    )
    for m in ("2023-11", "2023-12", "2024-01"):
        print(
            f"  {m}: 엔진의 '월말' 환율 {df.loc[m, 'fx']:.2f}, 날짜순 월말"
            f" {ds.loc[m, 'fx']:.2f}"
        )
    print("  여덟 칸을 날짜순 월말로 다시 계산(스테이블>예금, 예금 실질<0):")
    for h in LA.Q11_H:
        for L in LA.Q11_LOSS:
            for c in LA.Q11_COST:
                a = windows(df, h, L, c)
                b = windows(ds, h, L, c)
                sa = np.mean([x[2] > x[1] for x in a]) * 100
                sb = np.mean([x[2] > x[1] for x in b]) * 100
                na = np.mean([x[1] < 0 for x in a]) * 100
                nb = np.mean([x[1] < 0 for x in b]) * 100
                print(
                    f"  {h:>2}개월 손실{L * 100:3.0f}% 비용{c * 100:4.1f}%:"
                    f" {sa:5.1f}% -> {sb:5.1f}%,  {na:5.1f}% -> {nb:5.1f}%"
                )


if __name__ == "__main__":
    main()
    print("자료 순서 점검")
    check_order()
