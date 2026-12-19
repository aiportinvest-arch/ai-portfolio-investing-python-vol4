"""16장 민감도: 순위 지속의 우연 문턱, 12개월 구간의 시작 달, 훈련 창 길이, 고정 비중, 비용,
V4 의 블록 길이를 바꿔 다시 잰다.

원본 엔진은 읽기만 한다. 훈련 창 길이는 이 스크립트 안에서만 v8.TRAIN 값을 바꿔 돌리고 되돌린다.
실행: 환경 변수 DIGITAL_ROOT 에 book8_digital_asset 폴더를 지정한다.
"""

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

B = 1999


def spearman(a):
    return float(pd.Series(a[:-1]).corr(pd.Series(a[1:]), method="spearman"))


def seg_stats(X, off):
    """off 달 건너뛴 뒤 겹치지 않는 12개월 구간의 변동성·수익 순위 지속."""
    Y = X[off:]
    n = len(Y) // 12
    seg = [Y[i * 12:(i + 1) * 12] for i in range(n)]
    vol = np.array([s[:, 3].std(ddof=1) for s in seg])
    ret = np.array([np.prod(1 + s[:, 3]) - 1 for s in seg])
    return n - 1, spearman(vol), spearman(ret), vol


def judge_v5(X, cal, rules, seed=(35, 0, 0, 0)):
    rng = C.rng_for(*seed)
    IDX = C.sb_index(len(X), B, v8.L_BLOCK, rng)
    d = np.array([v8.wf_sharpe(X[None], cal, r)[0] for r in rules])
    D = np.stack([v8.wf_sharpe(X[IDX], cal, r) for r in rules], -1)
    j = C.judge(d, D, v8.YARD["V5"])
    return d, d - j["c"] * j["s"], d + j["c"] * j["s"], j["label"]


def main():
    data = v8.data_all()
    X, cal = data["BTC"]

    print("[A] 이웃한 해 10쌍의 스피어만이 우연히 얼마나 커질 수 있나(순서 섞기 20,000번)")
    _, rv, rr, vol = seg_stats(X, 0)
    rng = np.random.default_rng(16)
    sims = np.array([spearman(rng.permutation(vol)) for _ in range(20000)])
    q95, q975 = np.quantile(sims, 0.95), np.quantile(sims, 0.975)
    print(f"    섞은 순서의 95% 분위 {q95:.3f}, 97.5% 분위 {q975:.3f}")
    print(f"    변동성 순위 지속 {rv:.3f} 이상이 나올 비율 {np.mean(sims >= rv):.3f}")

    print("\n[B] 12개월 구간의 시작 달을 바꾸면(엔진은 2014-09 부터)")
    cols = ["US_EQ", "US_BOND", "TBILL", "BTC"]
    ix = v8.panel().loc["2014-09":"2026-06", cols].dropna().index
    for off in (0, 3, 4, 6, 9):
        npair, rv, rr, _ = seg_stats(X, off)
        print(f"    {ix[off]:%Y-%m} 시작: 쌍 {npair}, 변동성 {rv:+.3f}, 수익 {rr:+.3f}")

    print("\n[C] 훈련 창 길이 바꾸기(MV 규칙, 점추정과 판정)")
    keep = v8.TRAIN
    try:
        for tr in (24, 36, 60):
            v8.TRAIN = tr
            w = [float(np.clip(v8.mv_weight(X[t - tr:t]), 0, 0.15))
                 for t in range(tr, len(X)) if t == tr or cal[t] == 0]
            d, lo, hi, lab = judge_v5(X, cal, ("MV", "F5"))
            print(f"    창 {tr}개월: 결정 {len(w)}번, 0 이 아닌 해 {sum(x > 0 for x in w)}번,"
                  f" 최대 {max(w) * 100:.2f}% | MV {d[0]:+.4f} [{lo[0]:+.4f}, {hi[0]:+.4f}]"
                  f" F5 {d[1]:+.3f} [{lo[1]:+.3f}, {hi[1]:+.3f}]")
    finally:
        v8.TRAIN = keep

    print("\n[D] 고정 비중 규칙을 1·3·5·10% 로(표본 밖 106개월, 비용 뺀 샤프 차이 점추정)")
    for fw in (0.01, 0.03, 0.05, 0.10):
        tgt = np.zeros(len(X))
        tgt[v8.TRAIN:] = fw
        e, b, tb, c = X[:, 0], X[:, 1], X[:, 2], X[:, 3]

        def sh(wt):
            t3 = np.stack([0.6 * (1 - wt), 0.4 * (1 - wt), wt], -1)
            ret = np.stack([e, b, c], -1)
            gross = (t3 * ret).sum(-1)
            drift = t3 * (1 + ret)
            drift = drift / drift.sum(-1, keepdims=True)
            prev = np.concatenate([t3[:1], drift[:-1]], 0)
            turn = np.abs(t3 - prev)
            cost = turn[:, 0] * v8.CO + turn[:, 1] * v8.CO + turn[:, 2] * v8.CC
            ex = (gross - cost - tb)[v8.TRAIN:]
            return ex.mean() / ex.std(ddof=1) * np.sqrt(12)

        s1, s0 = sh(tgt), sh(np.zeros(len(X)))
        print(f"    {fw * 100:4.0f}%: 규칙 샤프 {s1:.3f}, 60/40 샤프 {s0:.3f}, 차이 {s1 - s0:+.3f}")
    print(f"    (확인) 5% 는 엔진 F5 와 같은가: {v8.wf_sharpe(X[None], cal, 'F5')[0]:+.4f}")

    print("\n[E] 코인 거래 비용을 0.2% -> 1% 로(점추정)")
    keep = v8.CC
    try:
        for cc in (0.002, 0.01):
            v8.CC = cc
            print(f"    비용 {cc * 100:.1f}%: MV {v8.wf_sharpe(X[None], cal, 'MV')[0]:+.4f},"
                  f" F5 {v8.wf_sharpe(X[None], cal, 'F5')[0]:+.4f}")
    finally:
        v8.CC = keep

    print("\n[F] V4 블록 길이 바꾸기(비트코인 월 수익 자기상관 [구간])")
    for L in (3.0, 6.0, 12.0):
        rng = C.rng_for(34, 0, 0, 0)
        ds, Ds = [], []
        for a in ("BTC", "ETH"):
            Xa, _ = data[a]
            IDX = C.sb_index(len(Xa), B, L, rng)
            ds.append(v8.v4(Xa))
            Ds.append(v8.v4(Xa[IDX]))
        d, D = np.concatenate(ds), np.concatenate(Ds, 1)
        j = C.judge(d, D, 0.10)
        s = j["s"]
        print(f"    L={L:4.0f}: BTC-ret {d[0]:+.3f} [{d[0] - j['c'] * s[0]:+.3f},"
              f" {d[0] + j['c'] * s[0]:+.3f}]  ETH-abs {d[3]:+.3f}"
              f" [{d[3] - j['c'] * s[3]:+.3f}, {d[3] + j['c'] * s[3]:+.3f}]"
              f"  라벨 {[int(x) for x in j['label']]}")


if __name__ == "__main__":
    main()
