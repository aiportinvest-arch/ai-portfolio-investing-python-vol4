"""13장 민감도: 이름표·날짜 정렬을 바로잡은 표본으로 Q13 을 다시 돌리고, 블록 길이·잣대·기간·귀무 시험을 바꿔 본다.

환경 변수 DIGITAL_ROOT 에 book8_digital_asset 폴더를 지정한다. 원본 폴더에는 아무것도 쓰지 않는다.
귀무 시험은 원래(R=500, B=999, 긴 경로 1,200,000개월)보다 줄여(R=100, B=499, 긴 경로 120,000개월) 돌린다.
"""

import json
import os
import sys
import tempfile
import time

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
import pandas as pd  # noqa: E402
import core8 as C  # noqa: E402
import latam8 as L  # noqa: E402


def monthly_last_sorted(s):
    s = s.dropna()
    s.index = pd.to_datetime(s.index)
    s = s.sort_index()  # 바로잡음: 날짜순으로 정렬한 뒤 달의 마지막 값
    return s.groupby(s.index.to_period("M")).last()


def panel_fixed():
    """panel13 과 같되 (1) BCRA 일별 자료를 날짜순으로 정렬하고 (2) 열을 COUNTRIES 순서로 맞춘다."""
    fx = L.load_fx()
    fx["AR"] = monthly_last_sorted(
        pd.Series(json.loads((L.LAT / "bcra_usd_daily.json").read_text()))
    )
    fx = fx.loc[L.START : L.END]
    p = pd.read_csv(L.ROOT / "data8" / "panel_monthly.csv", index_col=0, parse_dates=True)
    p.index = p.index.to_period("M")
    df = (
        pd.DataFrame({"BTC": p["BTC"]})
        .join(fx.pct_change(), how="inner")
        .loc[L.START : L.END]
        .dropna()
    )
    return df[["BTC"] + L.COUNTRIES]


def run(X, B=L.B_MAIN, Lb=L.L_BLOCK, sesoi=L.SESOI13, seed=(L.QI, 0, 0, 0)):
    rng = C.rng_for(*seed)
    d, D, _ = L.stats13(X, C.sb_index(len(X), B, Lb, rng))
    j = C.judge(d, D, sesoi)
    lo, hi = d - j["c"] * j["s"], d + j["c"] * j["s"]
    return d, lo, hi, j["label"], j["c"]


def show(tag, r, names=L.COUNTRIES):
    d, lo, hi, lab, c = r
    print(f"  {tag}  (c={c:.3f})")
    for i, k in enumerate(names):
        print(
            f"    {k}: {d[i] * 100:+6.2f} [{lo[i] * 100:+7.2f}, {hi[i] * 100:+7.2f}]  "
            f"라벨 {int(lab[i]):+d}"
        )


def main():
    print("[0] 일별 원천 파일이 날짜순인가")
    for f in ("bcra_usd_daily.json", "banrep_trm_daily.json"):
        s = pd.Series(json.loads((L.LAT / f).read_text()))
        s.index = pd.to_datetime(s.index)
        print(f"    {f}: 날짜순 {s.index.is_monotonic_increasing}")
    for f in ("DEXBZUS", "DEXMXUS"):
        d = pd.read_csv(L.LAT / f"fred_{f}.csv")
        print(
            f"    fred_{f}.csv: 날짜순 {pd.to_datetime(d.iloc[:, 0]).is_monotonic_increasing}"
        )
    raw = L.panel13()
    fix = panel_fixed()
    a = monthly_last_sorted(
        pd.Series(json.loads((L.LAT / "bcra_usd_daily.json").read_text()))
    ).loc[L.START : L.END]
    u = L.load_fx()["AR"]
    print(f"    아르헨티나 월말 값이 달라지는 달: {int((a != u).sum())} / {len(a)}")
    for p in ("2023-11", "2023-12", "2024-01"):
        print(f"      {p}: 엔진 {u.loc[p]:8.2f}   정렬 뒤 {a.loc[p]:8.2f}")

    print("\n[A] 바로잡기 단계별 본 계산(B=1,999, L=6, 잣대 0.02, 같은 씨앗)")
    show("A0 엔진 그대로(이름표는 엔진 것)", run(raw.to_numpy(float)))
    rel = raw[["BTC"] + L.COUNTRIES]
    show("A1 열 순서만 바로잡음", run(rel.to_numpy(float)))
    show("A2 열 순서 + BCRA 날짜 정렬", run(fix.to_numpy(float)))

    X = fix.to_numpy(float)
    print("\n[B] 평균 블록 길이(바로잡은 표본)")
    for Lb in (3.0, 6.0, 12.0):
        d, lo, hi, lab, c = run(X, Lb=Lb)
        print(
            f"    L={Lb:>4}: "
            + "  ".join(
                f"{k} {d[i] * 100:+.1f}[{lo[i] * 100:+.1f},{hi[i] * 100:+.1f}]{int(lab[i]):+d}"
                for i, k in enumerate(L.COUNTRIES)
            )
        )

    print("\n[C] 잣대를 바꾸면(바로잡은 표본, 구간은 같고 라벨만 바뀐다)")
    d, lo, hi, lab, c = run(X)
    for y in (0.005, 0.01, 0.02, 0.03, 0.05):
        labs = [
            (1 if d[i] > 0 else -1) if abs(d[i]) - (d[i] - lo[i]) >= y else 0
            for i in range(4)
        ]
        print(
            f"    잣대 {y * 100:.1f}%p: 라벨 "
            + ", ".join(f"{k} {l:+d}" for k, l in zip(L.COUNTRIES, labs))
        )
    print(
        "    구간 아래 끝이 0 위인 나라: "
        + (", ".join(k for i, k in enumerate(L.COUNTRIES) if lo[i] > 0) or "없음")
    )

    print("\n[D] 기간을 나누면(바로잡은 표본)")
    for a_, b_ in (("2016-02", "2020-12"), ("2021-01", "2026-06")):
        Xs = fix.loc[a_:b_].to_numpy(float)
        d, lo, hi, lab, c = run(Xs)
        print(
            f"    {a_}~{b_} ({len(Xs)}개월): "
            + "  ".join(
                f"{k} {d[i] * 100:+.1f}[{lo[i] * 100:+.1f},{hi[i] * 100:+.1f}]"
                for i, k in enumerate(L.COUNTRIES)
            )
        )

    print("\n[E] 아르헨티나의 가장 큰 환율 달을 빼면(바로잡은 표본)")
    big = fix["AR"].idxmax()
    Xd = fix.drop(index=big).to_numpy(float)
    d, lo, hi, lab, c = run(Xd)
    print(
        f"    뺀 달 {big} (환율 {fix.loc[big, 'AR']:+.3f}): AR {d[0] * 100:+.2f} "
        f"[{lo[0] * 100:+.2f}, {hi[0] * 100:+.2f}] 라벨 {int(lab[0]):+d}"
    )

    print("\n[F] 줄인 귀무 시험(바로잡은 표본, R=100, B=499, 긴 경로 120,000개월)")
    n = len(X)
    for wi, w in enumerate(("raw", "fx_indep")):
        t0 = time.time()
        rng = C.rng_for(L.QI, 9, wi + 1, 0)
        XL = X[C.long_path(n, 120_000, L.L_BLOCK, rng)].copy()
        if w == "fx_indep":
            XL[:, 1:] = X[C.long_path(n, 120_000, L.L_BLOCK, rng)][:, 1:]
        Dl = L.vol_diff(XL)
        tnull = np.abs(Dl) < L.SESOI13
        fv = 0
        for rep in range(100):
            rng = C.rng_for(L.QI, 0, wi + 1, rep + 1)
            Xs = X[C.sb_index(n, 1, L.L_BLOCK, rng)[0]].copy()
            if w == "fx_indep":
                Xs[:, 1:] = Xs[C.sb_index(n, 1, L.L_BLOCK, rng)[0]][:, 1:]
            d, D, _ = L.stats13(Xs, C.sb_index(n, 499, L.L_BLOCK, rng))
            lab = C.judge(d, D, L.SESOI13)["label"]
            fv += bool(
                (
                    (tnull & (lab != 0)) | (~tnull & (lab == -np.sign(Dl)) & (lab != 0))
                ).any()
            )
        print(
            f"    세계 {w:9s}: 긴 경로 참값(연 %p) "
            + ", ".join(f"{k} {v * 100:+.1f}" for k, v in zip(L.COUNTRIES, Dl))
            + f" | 거짓 판정 {fv}/100 ({time.time() - t0:.0f}초)"
        )


if __name__ == "__main__":
    main()
