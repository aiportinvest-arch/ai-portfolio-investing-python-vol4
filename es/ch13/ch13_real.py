"""Capítulo 13, datos reales: recalcula Q13 y compara con results8/main/Q13.

Defina DIGITAL_ROOT (carpeta book8_digital_asset). No escribe nada allí.
latam8.main13 escribe archivos; aquí se repiten sus líneas, misma semilla.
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
        "Falta DIGITAL_ROOT (book8_digital_asset). Lea la salida guardada."
    )
    sys.exit(0)
sys.path.insert(0, os.path.join(ROOT_ENV, "engine8"))

import numpy as np  # noqa: E402
import core8 as C  # noqa: E402
import latam8 as L  # noqa: E402

NAMES = {"AR": "Argentina", "BR": "Brasil", "MX": "México", "CO": "Colombia"}


def mdd(r):
    w = np.cumprod(1 + r)
    return float((w / np.maximum.accumulate(w) - 1).min())


def main():
    df = L.panel13()
    X = df.to_numpy(float)
    n = len(X)
    cols = list(df.columns[1:])
    print(f"[1] muestra: {df.index[0]} a {df.index[-1]}, {n} meses")
    print(
        f"    (START={L.START}: primer nivel de tasa; rendimientos desde {df.index[0]})"
    )
    print(f"    orden real de columnas de panel13(): {list(df.columns)}")
    print(f"    orden que suponen vol_diff y COUNTRIES: ['BTC'] + {L.COUNTRIES}")
    print(
        f"    orden igual: {cols == L.COUNTRIES}  -> etiqueta<-columna real: "
        + ", ".join(f"{a}<-{c}" for a, c in zip(L.COUNTRIES, cols))
    )

    b = X[:, 0]
    print(
        f"\n[2] insumos (nombres reales): volatilidad anual de BTC en dólares {b.std(ddof=1) * np.sqrt(12):.3f}"
    )
    print("    cc    DE mensual tasa  vol anual tasa corr con BTC     cambio medio")
    for k in L.COUNTRIES:
        f = df[k].to_numpy()
        print(
            f"    {k}    {f.std(ddof=1):.4f}           "
            f"{f.std(ddof=1) * np.sqrt(12):.3f}          {np.corrcoef(b, f)[0, 1]:+.3f}"
            f"           {f.mean():+.4f}"
        )

    print("\n[3] aproximación vs fórmula del motor (nombres reales, puntos/año)")
    for k in L.COUNTRIES:
        f = df[k].to_numpy()
        sb, sf = b.std(ddof=1), f.std(ddof=1)
        r = np.corrcoef(b, f)[0, 1]
        loc = (1 + b) * (1 + f) - 1
        vd = (loc.std(ddof=1) - sb) * np.sqrt(12)
        ap = (np.sqrt(sb * sb + sf * sf + 2 * r * sb * sf) - sb) * np.sqrt(12)
        print(
            f"    {k}: vol_diff {vd * 100:+7.2f}   aprox. {ap * 100:+7.2f}   dif. (término producto) "
            f"{(vd - ap) * 100:+6.2f}"
        )

    print(
        "\n[4] corrida principal: rng_for(13,0,0,0), B=1,999, L=6, vara 0.02"
    )
    rng = C.rng_for(L.QI, 0, 0, 0)
    d, D, names = L.stats13(X, C.sb_index(n, L.B_MAIN, L.L_BLOCK, rng))
    j = C.judge(d, D, L.SESOI13)
    print(f"    valor crítico de la familia c = {j['c']:.4f}")
    print(
        "    etiq(columna) d [interv. simultáneo]    s     p_maxT  lab | guardado d, lab"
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
    print(f"    mayor diferencia absoluta con d, s, c guardados: {worst:.2e}")
    print("    etiquetas corregidas (por el nombre real de la columna):")
    for i, c in enumerate(cols):
        lo, hi = d[i] - j["c"] * j["s"][i], d[i] + j["c"] * j["s"][i]
        print(
            f"    {c} {NAMES[c]:9s} {d[i] * 100:+6.2f} [{lo * 100:+6.2f}, "
            f"{hi * 100:+6.2f}]  etiqueta {int(j['label'][i]):+d}"
        )

    print("\n[5] solo descripción: caída máxima (nombres reales) y valor guardado")
    for i, k in enumerate(L.COUNTRIES):
        loc = (1 + b) * (1 + df[k].to_numpy()) - 1
        sv = json.loads(
            open(
                os.path.join(ROOT_ENV, "results8", "main", "Q13", "S_L2016", f"{k}.json"),
                encoding="utf-8",
            ).read()
        )
        print(
            f"    {k}: local {mdd(loc):+.3f}   dólar {mdd(b):+.3f}   | caída local en el guardado "
            f"{k}.json {sv['max_drawdown_local']:+.3f}"
        )

    print("\n[6] mayores cambios mensuales del precio en pesos del dólar (Argentina)")
    ar = df["AR"].sort_values(ascending=False).head(5)
    for p, v in ar.items():
        print(
            f"    {p}: tasa {v:+.3f}, BTC ese mes (USD) {df.loc[p, 'BTC']:+.3f}, en pesos "
            f"{(1 + df.loc[p, 'BTC']) * (1 + v) - 1:+.3f}"
        )

    nl = json.loads(
        open(os.path.join(ROOT_ENV, "null8", "null_Q13.json"), encoding="utf-8").read()
    )
    print("\n[7] prueba de nulidad guardada (null8/null_Q13.json, solo lectura)")
    for w in nl["worlds"]:
        print(
            f"    mundo {w['world']:9s}: {w['false_verdicts']} veredictos falsos en {nl['R']} (tope "
            f"33), aprueba {w['pass']}"
        )


if __name__ == "__main__":
    main()
