"""Capítulo 16, sensibilidad: azar en la persistencia de rangos, mes inicial,
ventana de entrenamiento, pesos fijos, costo y bloque de V4.

Motor de solo lectura. v8.TRAIN cambia solo en este script y se restaura.
Defina DIGITAL_ROOT con la carpeta book8_digital_asset.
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
    print("Falta DIGITAL_ROOT (book8_digital_asset)."
          " Lea la salida guardada.")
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
    """Persistencia de volatilidad y rendimiento saltando los primeros meses."""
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

    print("[A] ¿Qué Spearman de 10 pares sale por azar? (20,000 revolturas)")
    _, rv, rr, vol = seg_stats(X, 0)
    rng = np.random.default_rng(16)
    sims = np.array([spearman(rng.permutation(vol)) for _ in range(20000)])
    q95, q975 = np.quantile(sims, 0.95), np.quantile(sims, 0.975)
    print(f"    orden revuelto: pct 95 {q95:.3f}, pct 97.5 {q975:.3f}")
    print(f"    parte igual o mayor que la persistencia de volatilidad {rv:.3f}: {np.mean(sims >= rv):.3f}")

    print("\n[B] Otros meses iniciales de los periodos (motor: 2014-09)")
    cols = ["US_EQ", "US_BOND", "TBILL", "BTC"]
    ix = v8.panel().loc["2014-09":"2026-06", cols].dropna().index
    for off in (0, 3, 4, 6, 9):
        npair, rv, rr, _ = seg_stats(X, off)
        print(f"    inicio {ix[off]:%Y-%m}: pares {npair}, volatilidad {rv:+.3f}, rend. {rr:+.3f}")

    print("\n[C] Otras ventanas de entrenamiento (regla MV, estimación y veredicto)")
    keep = v8.TRAIN
    try:
        for tr in (24, 36, 60):
            v8.TRAIN = tr
            w = [float(np.clip(v8.mv_weight(X[t - tr:t]), 0, 0.15))
                 for t in range(tr, len(X)) if t == tr or cal[t] == 0]
            d, lo, hi, lab = judge_v5(X, cal, ("MV", "F5"))
            print(f"    ventana {tr}: {len(w)} decisiones, no cero en {sum(x > 0 for x in w)},"
                  f" máx {max(w) * 100:.2f}% | MV {d[0]:+.4f} [{lo[0]:+.4f}, {hi[0]:+.4f}]"
                  f" F5 {d[1]:+.3f} [{lo[1]:+.3f}, {hi[1]:+.3f}]")
    finally:
        v8.TRAIN = keep

    print("\n[D] Pesos fijos de 1, 3, 5, 10% (106 meses, brecha de Sharpe con costos)")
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
        print(f"    {fw * 100:4.0f}%: Sharpe regla {s1:.3f}, Sharpe 60/40 {s0:.3f}, brecha {s1 - s0:+.3f}")
    print(f"    (control) 5% es la F5 del motor: {v8.wf_sharpe(X[None], cal, 'F5')[0]:+.4f}")

    print("\n[E] Costo de operar la moneda de 0.2% a 1% (estimaciones)")
    keep = v8.CC
    try:
        for cc in (0.002, 0.01):
            v8.CC = cc
            print(f"    costo {cc * 100:.1f}%: MV {v8.wf_sharpe(X[None], cal, 'MV')[0]:+.4f},"
                  f" F5 {v8.wf_sharpe(X[None], cal, 'F5')[0]:+.4f}")
    finally:
        v8.CC = keep

    print("\n[F] Bloque de V4 (autocorrelación del rend. mensual de bitcoin [interv.])")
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
        print(f"    L={L:4.0f}: BTC-rend {d[0]:+.3f} [{d[0] - j['c'] * s[0]:+.3f},"
              f" {d[0] + j['c'] * s[0]:+.3f}]  ETH-abs {d[3]:+.3f}"
              f" [{d[3] - j['c'] * s[3]:+.3f}, {d[3] + j['c'] * s[3]:+.3f}]"
              f"  etiquetas {[int(x) for x in j['label']]}")


if __name__ == "__main__":
    main()
