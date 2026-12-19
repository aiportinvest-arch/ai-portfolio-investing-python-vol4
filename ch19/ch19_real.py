"""19장 실제 자료로 돌려 보기: ce8.believe(V9 손익분기 서술)와
V10(비트코인, 소형주, 가치주 18칸 판정)을 다시 계산해 저장 결과와 대조한다.

believe() 는 끝에서 JSON 을 쓰므로 부르지 않고 본문(ce8.py:337-352)을 옮긴다.
V10 은 원본 v10_stats, core8.judge, 씨앗(QI["V10"] = 45)을 그대로 쓴다.
  환경 변수 DIGITAL_ROOT = book8_digital_asset 폴더
"""
import json
import os
import sys
import tempfile
import time

sys.dont_write_bytecode = True
os.environ.setdefault("NUMBA_CACHE_DIR",
                      os.path.join(tempfile.gettempdir(), "vol04_numba"))
ROOT = os.environ.get("DIGITAL_ROOT", "")
ENGINE = os.path.join(ROOT, "engine8")
if not ROOT or not os.path.isdir(ENGINE):
    print("DIGITAL_ROOT(book8_digital_asset 폴더)를 찾지 못했다.")
    print("원본 엔진이 없으면 out/ 의 출력을 읽으세요.")
    sys.exit(0)
sys.path.insert(0, ENGINE)

import numpy as np  # noqa: E402
import core8 as C  # noqa: E402
import ce8 as E  # noqa: E402

RES = os.path.join(ROOT, "results8", "main_c")


def load(*p):
    with open(os.path.join(RES, *p), encoding="utf-8") as f:
        return json.load(f)


def believe(X):
    """ce8.py:337-352 의 계산(파일 쓰기만 뺐다)."""
    n = len(X)
    P = 0.6 * X[:, 0] + 0.4 * X[:, 1]
    b = X[:, 4]
    sP, sb = P.std(ddof=1) * np.sqrt(12), b.std(ddof=1) * np.sqrt(12)
    rho = float(np.corrcoef(P, b)[0, 1])
    mu_gap = float((b.mean() - P.mean()) * 12)
    IDX = C.sb_index(n, 1999, E.L_BLOCK, C.rng_for(E.QI["V9"], 0, 0, 0))
    gaps = (b[IDX].mean(1) - P[IDX].mean(1)) * 12
    rows = {}
    for g in E.GAMMAS:
        row = {}
        for nm, r in (("rho0", 0.0), ("sample", rho), ("rho0p6", 0.6)):
            req = g * (r * sb * sP - sP * sP)
            row[nm] = {"required_gap": float(req),
                       "share_boot_above": float((gaps >= req).mean())}
        rows[E.gtag(g)] = row
    return {"sigma_P": float(sP), "sigma_b": float(sb), "rho": rho,
            "observed_gap": mu_gap, "gap_boot_lo": float(np.quantile(gaps, 0.025)),
            "gap_boot_hi": float(np.quantile(gaps, 0.975)), "rows": rows}, gaps


if __name__ == "__main__":
    t0 = time.time()
    X, cal, idx = E.panel()
    n = len(X)
    print(f"[1] 표본 {n}개월 {idx[0]:%Y-%m}~{idx[-1]:%Y-%m} (명목 월 수익)")

    out, gaps = believe(X)
    sv = load("V9_believe.json")
    diff = max(abs(out[k] - sv[k]) for k in out if k != "rows")
    for g, row in out["rows"].items():
        for nm, c in row.items():
            for k, v in c.items():
                diff = max(diff, abs(v - sv["rows"][g][nm][k]))
    print(f"[2] V9 다시 계산, 저장 V9_believe.json 과 최대 차이 {diff:.1e}")
    print(f"    60/40 연 변동성 {out['sigma_P'] * 100:.2f}%, 비트코인 "
          f"{out['sigma_b'] * 100:.1f}%, 상관 {out['rho']:.4f}")
    print(f"    관측 초과 수익 {out['observed_gap'] * 100:.1f}%p, 부트스트랩 95% 범위 "
          f"[{out['gap_boot_lo'] * 100:.1f}, {out['gap_boot_hi'] * 100:.1f}]")
    print(f"    부트스트랩 초과 수익의 중앙값 {np.median(gaps) * 100:.1f}%p,"
          f" 0 아래 비율 {(gaps < 0).mean() * 100:.2f}%")
    print("    손익분기 초과 수익(연 %p) · 부트스트랩이 그 이상인 비율(%)")
    print("    위험회피    상관 0          표본 상관       상관 0.6")
    for g in E.GAMMAS:
        row = out["rows"][E.gtag(g)]
        cells = [f"{row[k]['required_gap'] * 100:+6.2f} · "
                 f"{row[k]['share_boot_above'] * 100:5.1f}"
                 for k in ("rho0", "sample", "rho0p6")]
        print(f"    {g:6g}   " + "   ".join(cells))
    allreq = [c["required_gap"] for r in out["rows"].values() for c in r.values()]
    print(f"    17단계 x 3상관 51칸의 범위: {min(allreq) * 100:+.2f}"
          f" ~ {max(allreq) * 100:+.2f}%p")

    print("[3] V10 판정 재현(부트스트랩 1999, 씨앗 45, 잣대 ±0.25%p)")
    IDX = C.sb_index(n, E.B_MAIN, E.L_BLOCK, C.rng_for(E.QI["V10"], 0, 0, 0))
    d, D = E.v10_stats(X, IDX)
    j = C.judge(d, D, E.YARD)
    names = E.v10_names()
    bad = 0
    print("    칸              추정     동시 95% 구간         라벨")
    for i, nm in enumerate(names):
        r = load("V10", nm + ".json")
        lo, hi = d[i] - j["c"] * j["s"][i], d[i] + j["c"] * j["s"][i]
        bad += int(j["label"][i] != r["label"]) + int(abs(lo - r["lo"]) > 1e-12)
        print(f"    {nm:14s} {d[i] * 100:+6.2f}   [{lo * 100:+6.2f}, {hi * 100:+6.2f}]"
              f"   {j['label'][i]}")
    print(f"    c = {j['c']:.3f}, 판정 {int((j['label'] != 0).sum())}칸,"
          f" 저장값과 불일치 {bad}건")

    print("[4] 틸트 대용치의 연 평균과 변동성(명목)")
    for nm, col in E.ASSETS:
        r = X[:, col]
        print(f"    {nm:6s} 연 평균 {r.mean() * 1200:6.2f}%, 연 변동성 "
              f"{r.std(ddof=1) * np.sqrt(12) * 100:5.1f}%, 주식과 상관 "
              f"{np.corrcoef(r, X[:, 0])[0, 1]:.3f}")
    print(f"실행 시간 {time.time() - t0:.0f}초")
