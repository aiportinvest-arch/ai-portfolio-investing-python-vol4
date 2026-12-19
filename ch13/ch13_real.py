"""13장 실제 자료: latam8 의 자료 함수와 판정기로 Q13 을 다시 계산해 저장 결과(results8/main/Q13)와 대조한다.

환경 변수 DIGITAL_ROOT 에 book8_digital_asset 폴더를 지정한다. 원본 폴더에는 아무것도 쓰지 않는다.
latam8.main13 은 결과 파일을 쓰므로 부르지 않고, 같은 순서(같은 난수 씨앗)로 줄을 다시 쓴다.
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
        "환경 변수 DIGITAL_ROOT(book8_digital_asset 폴더)가 없습니다. 원본 엔진이 없으면 out/ 의 출력을 읽으세요."
    )
    sys.exit(0)
sys.path.insert(0, os.path.join(ROOT_ENV, "engine8"))

import numpy as np  # noqa: E402
import core8 as C  # noqa: E402
import latam8 as L  # noqa: E402

NAMES = {"AR": "아르헨티나", "BR": "브라질", "MX": "멕시코", "CO": "콜롬비아"}


def mdd(r):
    w = np.cumprod(1 + r)
    return float((w / np.maximum.accumulate(w) - 1).min())


def main():
    df = L.panel13()
    X = df.to_numpy(float)
    n = len(X)
    cols = list(df.columns[1:])
    print(f"[1] 표본: {df.index[0]} ~ {df.index[-1]}, {n}개월")
    print(
        f"    (START={L.START} 은 환율 수준의 첫 달이고, 변화율은 다음 달부터라서 수익 표본은 {df.index[0]} 에 시작)"
    )
    print(f"    panel13() 의 실제 열 순서: {list(df.columns)}")
    print(f"    vol_diff 와 COUNTRIES 가 가정한 순서: ['BTC'] + {L.COUNTRIES}")
    print(
        f"    순서 일치: {cols == L.COUNTRIES}  -> 엔진 이름표와 실제 열의 짝: "
        + ", ".join(f"{a}<-{c}" for a, c in zip(L.COUNTRIES, cols))
    )

    b = X[:, 0]
    print(
        f"\n[2] 재료(실제 열 이름 기준): 비트코인 달러 수익 연 변동성 {b.std(ddof=1) * np.sqrt(12):.3f}"
    )
    print("    나라  환율 월 표준편차  환율 연 변동성  비트코인과 상관  월평균 환율 변화")
    for k in L.COUNTRIES:
        f = df[k].to_numpy()
        print(
            f"    {k}    {f.std(ddof=1):.4f}           "
            f"{f.std(ddof=1) * np.sqrt(12):.3f}          {np.corrcoef(b, f)[0, 1]:+.3f}"
            f"           {f.mean():+.4f}"
        )

    print("\n[3] 근사식과 엔진 식의 비교(실제 열 이름 기준, 연 %p)")
    for k in L.COUNTRIES:
        f = df[k].to_numpy()
        sb, sf = b.std(ddof=1), f.std(ddof=1)
        r = np.corrcoef(b, f)[0, 1]
        loc = (1 + b) * (1 + f) - 1
        vd = (loc.std(ddof=1) - sb) * np.sqrt(12)
        ap = (np.sqrt(sb * sb + sf * sf + 2 * r * sb * sf) - sb) * np.sqrt(12)
        print(
            f"    {k}: vol_diff {vd * 100:+7.2f}   근사식 {ap * 100:+7.2f}   차이(곱셈항 몫) "
            f"{(vd - ap) * 100:+6.2f}"
        )

    print(
        "\n[4] 본 계산 재현: rng_for(13,0,0,0), 정상 부트스트랩 B=1,999, L=6, 잣대 0.02"
    )
    rng = C.rng_for(L.QI, 0, 0, 0)
    d, D, names = L.stats13(X, C.sb_index(n, L.B_MAIN, L.L_BLOCK, rng))
    j = C.judge(d, D, L.SESOI13)
    print(f"    가족 임계값 c = {j['c']:.4f}")
    print(
        "    엔진 이름표(실제 열)  d [동시 구간]                s     p_maxT  라벨 | 저장 파일 d, 라벨"
    )
    worst = 0.0
    for i, k in enumerate(names):
        lo, hi = d[i] - j["c"] * j["s"][i], d[i] + j["c"] * j["s"][i]
        sv = json.loads(
            open(
                os.path.join(ROOT_ENV, "results8", "main", "Q13", "S_L2016", f"{k}.json"),
                encoding="utf-8",
            ).read()
        )
        diff = max(abs(d[i] - sv["d"]), abs(j["s"][i] - sv["s"]), abs(j["c"] - sv["c"]))
        worst = max(worst, diff)
        print(
            f"    {k}({cols[i]})  {d[i] * 100:+6.2f} [{lo * 100:+6.2f}, "
            f"{hi * 100:+6.2f}]  {j['s'][i] * 100:.2f}"
            f"  {j['p_maxT'][i]:.4f}  {int(j['label'][i]):+d}  | "
            f"{sv['d'] * 100:+6.2f}, {sv['label']:+d}"
        )
    print(f"    저장 결과와의 최대 절대 차이(d, s, c): {worst:.2e}")
    print("    바로잡은 이름표(실제 열 이름으로 다시 읽기):")
    for i, c in enumerate(cols):
        lo, hi = d[i] - j["c"] * j["s"][i], d[i] + j["c"] * j["s"][i]
        print(
            f"    {c} {NAMES[c]:5s} {d[i] * 100:+6.2f} [{lo * 100:+6.2f}, "
            f"{hi * 100:+6.2f}]  라벨 {int(j['label'][i]):+d}"
        )

    print("\n[5] 부수 서술(라벨 없음): 최대 낙폭(실제 열 이름 기준)과 저장 파일 값")
    for i, k in enumerate(L.COUNTRIES):
        loc = (1 + b) * (1 + df[k].to_numpy()) - 1
        sv = json.loads(
            open(
                os.path.join(ROOT_ENV, "results8", "main", "Q13", "S_L2016", f"{k}.json"),
                encoding="utf-8",
            ).read()
        )
        print(
            f"    {k}: 현지 통화 {mdd(loc):+.3f}   달러 {mdd(b):+.3f}   | 저장 파일 {k}.json 의 "
            f"현지 낙폭 {sv['max_drawdown_local']:+.3f}"
        )

    print("\n[6] 아르헨티나 환율이 가장 크게 움직인 달(달러의 페소 가격 변화)")
    ar = df["AR"].sort_values(ascending=False).head(5)
    for p, v in ar.items():
        print(
            f"    {p}: 환율 {v:+.3f}, 그달 비트코인(달러) {df.loc[p, 'BTC']:+.3f}, 페소로 "
            f"{(1 + df.loc[p, 'BTC']) * (1 + v) - 1:+.3f}"
        )

    nl = json.loads(
        open(os.path.join(ROOT_ENV, "null8", "null_Q13.json"), encoding="utf-8").read()
    )
    print("\n[7] 저장된 귀무 시험(null8/null_Q13.json, 읽기만)")
    for w in nl["worlds"]:
        print(
            f"    세계 {w['world']:9s}: 반복 {nl['R']}번 중 거짓 판정 {w['false_verdicts']}번(허용 "
            f"33), 통과 {w['pass']}"
        )


if __name__ == "__main__":
    main()
