"""Capítulo 16, datos reales: repite V4 y V5 de v8.py, compara con lo
guardado y vuelve a medir las descripciones con fechas.

El motor es de solo lectura (v8.main escribe archivos, no se llama).
Defina DIGITAL_ROOT con la carpeta book8_digital_asset.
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
    print("Falta DIGITAL_ROOT (book8_digital_asset)."
          " Lea la salida guardada.")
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

    print("[1] Veredictos repetidos (misma semilla, B=1999) contra los guardados")
    for q in ("V4", "V5"):
        rng = C.rng_for(v8.QI[q], 0, 0, 0)
        d, D, names = v8.stats(q, data, v8.B_MAIN, rng)
        j = C.judge(d, D, v8.YARD[q])
        worst = 0.0
        print(f"  {q}  vara {v8.YARD[q]}  valor crítico de la familia c = {j['c']:.3f}")
        for i, nm in enumerate(names):
            lo = d[i] - j["c"] * j["s"][i]
            hi = d[i] + j["c"] * j["s"][i]
            sv = saved(q, nm)
            worst = max(worst, abs(d[i] - sv["d"]), abs(lo - sv["lo"]), abs(hi - sv["hi"]))
            print(f"    {nm:8s} {d[i]:+.4f} [{lo:+.4f}, {hi:+.4f}]"
                  f" etiqueta {int(j['label'][i]):+d} | guardada {sv['label']:+d}")
        print(f"    mayor diferencia con lo guardado {worst:.2e}")

    print("\n[2] Meses en que se fijó el peso (tras 36 meses, luego cada enero)")
    raw, picked = [], []
    for t in range(v8.TRAIN, len(X)):
        if t == v8.TRAIN or cal[t] == 0:
            m = v8.mv_weight(X[t - v8.TRAIN:t])
            raw.append(m)
            picked.append(float(np.clip(m, 0, 0.15)))
            print(f"    {ix[t]:%Y-%m} (ventana {ix[t - v8.TRAIN]:%Y-%m}~{ix[t - 1]:%Y-%m}):"
                  f" mín. var. {m * 100:+6.2f}% -> elegido {picked[-1] * 100:.2f}%")
    with open(os.path.join(SAVED, "V_desc.json"), encoding="utf-8") as f:
        desc = json.load(f)
    same = np.allclose(picked, desc["wf_mv_weights"])
    print(f"    {len(picked)} decisiones, cero en {sum(p == 0 for p in picked)},"
          f" igual a la trayectoria guardada: {same}")

    print("\n[3] Sharpe fuera de muestra (2017-09~2026-06, 106 meses, con costos)")
    for rule in ("MV", "F5"):
        diff = v8.wf_sharpe(X[None], cal, rule)[0]
        print(f"    {rule}: regla - 60/40 =  {diff:+.4f}")

    print("\n[4] Persistencia de rangos año a año (descripción): periodos de 12 meses")
    n = len(X) // 12
    for i in range(n):
        s = X[i * 12:(i + 1) * 12]
        r = np.corrcoef(s[:, 3], s[:, 0])[0, 1]
        sd = s[:, 3].std(ddof=1)
        print(f"    {ix[i * 12]:%Y-%m}~{ix[i * 12 + 11]:%Y-%m}: vol mensual {sd:.3f},"
              f" rend.  {np.prod(1 + s[:, 3]) - 1:+8.1%}, corr. acc.  {r:+.2f}")
    print(f"    se descartan los últimos {len(X) - n * 12} meses:  {ix[n * 12]:%Y-%m}~{ix[-1]:%Y-%m}")
    rp = v8.rank_persist(X)
    print("    Spearman (periodos vecinos):", {k: (round(v, 3) if isinstance(v, float) else v)
                                    for k, v in rp.items()})
    print("    guardado:", {k: (round(v, 3) if isinstance(v, float) else v)
                      for k, v in desc["rank_persist_btc"].items()})


if __name__ == "__main__":
    main()
