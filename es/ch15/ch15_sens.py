"""Capítulo 15, sensibilidad: V1 y V3 con otro bloque, rebalanceo,

periodos y activo. Motor de solo lectura; juez core8.judge (B=1999).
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
import core8 as C  # noqa: E402
import v8  # noqa: E402

B = 1999
SHOW = (0.01, 0.03, 0.05, 0.10)


def judge_v3(X, L=6.0, seed=(33, 0, 0, 0)):
    rng = C.rng_for(*seed)
    IDX = C.sb_index(len(X), B, L, rng)
    d, D = v3(X), v3(X[IDX])
    j = C.judge(d, D, v8.YARD["V3"])
    return d, d - j["c"] * j["s"], d + j["c"] * j["s"], j["label"]


def v3(R):
    return v8.v3(R)


def line(tag, d, lo, hi, lab):
    cells = []
    for w in SHOW:
        i = v8.W8.index(w)
        cells.append(f"{d[i] * 100:+.2f}[{lo[i] * 100:+.2f},{hi[i] * 100:+.2f}]"
                     f"{int(lab[i]):+d}")
    print(f"    {tag:16s} " + "  ".join(cells))


def vol_drift(X, w, every):
    """Yearly volatility when weights are reset every 'every' months."""
    tgt = np.array([0.6 * (1 - w), 0.4 * (1 - w), w])
    R = X[:, [0, 1, 3]]
    h = tgt.copy()
    out = []
    for t in range(len(R)):
        if t % every == 0:
            h = tgt.copy()
        r = float(h @ R[t])
        out.append(r)
        h = h * (1 + R[t])
        h = h / h.sum()
    return np.std(out, ddof=1) * np.sqrt(12)


def main():
    data = v8.data_all()
    X, _ = data["BTC"]
    head = "".join(f"{'w' + format(w * 100, 'g') + '%':22s}" for w in SHOW)
    print("[A] V3 con otras longitudes de bloque (pp/año [intervalo] etiqueta)")
    print("    " + " " * 17 + head.rstrip())
    for L in (3.0, 6.0, 12.0):
        line(f"bloque medio {L:g}", *judge_v3(X, L))

    print("\n[B] V1 con otros bloques (corr. bitcoin-acciones [intervalo])")
    for L in (3.0, 6.0, 12.0):
        rng = C.rng_for(31, 0, 0, 0)
        ds, Ds = [], []
        for a in ("BTC", "ETH"):
            Xa, _ = data[a]
            IDX = C.sb_index(len(Xa), B, L, rng)
            ds.append(v8.v1(Xa))
            Ds.append(v8.v1(Xa[IDX]))
        d, D = np.concatenate(ds), np.concatenate(Ds, 1)
        j = C.judge(d, D, 0.15)
        s = j["s"]
        print(f"    L={L:4.0f}: BTC-EQ {d[0]:+.3f} [{d[0] - j['c'] * s[0]:+.3f},"
              f" {d[0] + j['c'] * s[0]:+.3f}] etiqueta {int(j['label'][0]):+d}"
              f"   ETH-EQ {d[2]:+.3f} [{d[2] - j['c'] * s[2]:+.3f},"
              f" {d[2] + j['c'] * s[2]:+.3f}]")

    print("\n[C] Rebalanceo: cambio de volatilidad vs 60/40 (pp, solo estimación)")
    print("    v3 del motor: pesos meta mensuales (rebalanceo mensual).")
    print("    cada      " + "".join(f"{'w' + format(w * 100, 'g') + '%':>8s}" for w in SHOW))
    for every, nm in ((1, "mes"), (12, "año"), (10**6, "nunca")):
        base = vol_drift(X, 0.0, every)
        row = [vol_drift(X, w, every) - base for w in SHOW]
        print(f"    {nm:6s}  " + "".join(f"{r * 100:+8.2f}" for r in row))
    print(f"    (control) rebalanceo mensual w5% = {vol_drift(X, 0.05, 1) - vol_drift(X, 0, 1):+.5f},"
          f" v3 = {v8.v3(X)[v8.W8.index(0.05)]:+.5f}")

    print("\n[D] Periodos partidos: V3 en los primeros y últimos 71 meses")
    h = len(X) // 2
    for nm, part in (("2014-09~2020-07", X[:h]), ("2020-08~2026-06", X[len(X) - h:])):
        line(nm, *judge_v3(part))
        base = 0.6 * part[:, 0] + 0.4 * part[:, 1]
        sc = part[:, 3].std(ddof=1) * np.sqrt(12)
        sb = base.std(ddof=1) * np.sqrt(12)
        print(f"        peso mín. var. {v8.mv_weight(part) * 100:+.2f}%, vol anual bitcoin {sc:.3f}"
              f" / 60/40 {sb:.3f} (razón {sc / sb:.1f}x),"
              f" correlación {np.corrcoef(base, part[:, 3])[0, 1]:.3f}")

    print("\n[E] Con éter (2016-01~2026-06, 126 meses)")
    Xe, _ = data["ETH"]
    line("éter", *judge_v3(Xe))
    line("bitcoin, igual", *judge_v3(X[len(X) - len(Xe):]))


if __name__ == "__main__":
    main()
