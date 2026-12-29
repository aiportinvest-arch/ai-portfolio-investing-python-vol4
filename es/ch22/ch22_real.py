"""Capítulo 22, datos reales: volver a correr vk8.withdraw_rmd en las
20,000 trayectorias remuestreadas y comparar con lo guardado.

vk8.run() escribe archivos, así que no se llama. La parte (1) de run()
(vk8.py:100-113) se recalcula con las mismas funciones y semilla, de
2,000 vidas a la vez (las vidas son independientes, así que los valores
son iguales). Defina DIGITAL_ROOT como la carpeta book8_digital_asset.
No se escribe nada allí (la caché de numba va a una carpeta temporal).
Pase 75 para fijar la edad de la distribución mínima en 75.
"""
import json
import os
import sys
import tempfile
import time

sys.dont_write_bytecode = True
os.environ.setdefault(
    "NUMBA_CACHE_DIR",
    os.path.join(tempfile.gettempdir(), "vol04_numba"))
sys.stdout.reconfigure(encoding="utf-8")
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV or not os.path.isdir(
        os.path.join(ROOT_ENV, "engine8")):
    print("Sin el motor original, lea la salida guardada.")
    sys.exit(0)
sys.path.insert(0, os.path.join(ROOT_ENV, "engine8"))

import numpy as np  # noqa: E402
import core8 as C  # noqa: E402
import vh8 as H  # noqa: E402
import vi8 as V  # noqa: E402
import vk8 as K  # noqa: E402

RMD_AGE = int(sys.argv[1]) if len(sys.argv) > 1 else K.RMD_AGE
K.RMD_AGE = RMD_AGE   # withdraw_rmd lee la global del módulo
CHUNK = 2000
t0 = time.time()


def load(name):
    p = os.path.join(ROOT_ENV, "results8", "main_x", name)
    with open(p, encoding="utf-8") as f:
        return json.load(f)


if RMD_AGE == 73:
    # K.tests() imprime etiquetas en el idioma original;
    # se guardan los seis veredictos y se numeran.
    import contextlib
    import io
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        K.tests()
    out = buf.getvalue().splitlines()
    res = [ln for ln in out if "PASS" in ln or "FAIL" in ln]
    print("vk8.tests(): pruebas propias del original")
    for i, ln in enumerate(res, 1):
        print(f"  prueba {i}: {'PASA' if 'PASS' in ln else 'FALLA'}")

saved = load("X_vk.json")
S = load("X_vi.json")["S"]
n, LV, e_hist = V.level_returns()
rng = C.rng_for(43, 0, 0, 0)
# misma semilla y tamaño que vk8.py:96-97
IDX = C.sb_index(720, K.N, 6.0, rng, total=n)
print(f"\ngasto S = {S:.4f} (años de aportes),"
      f" inicio {V.W0_B}, {n} meses, {K.N} vidas,"
      f" edad RMD {RMD_AGE}")


def combine(parts):
    """Une los bloques (igual tamaño: media de medias = total)."""
    out = {}
    for key in ("p_short", "months_short", "max_run",
                "cum_short"):
        out[key] = float(np.mean([p[key] for p in parts]))
    allf = np.concatenate([p["_final"] for p in parts])
    out["ruin"] = float((allf <= 1e-12).mean())
    out["final_med"] = float(np.median(allf))
    if "_forced" in parts[0]:
        out["forced_share"] = float(np.concatenate(
            [p["_forced"] for p in parts]).mean())
        out["moved_mean"] = float(np.concatenate(
            [p["_moved"] for p in parts]).mean())
    return out


rows = []
for lv in ("equal", "history"):
    for w in K.W5:
        for tn, tau in V.TAUS.items():
            pl, rm = [], []
            for s0 in range(0, K.N, CHUNK):
                ids = IDX[s0:s0 + CHUNK]
                m = ids.shape[0]
                r = H.port(LV[lv][ids], np.full(720, w))[:, 360:]
                sh0, W0f = V.withdraw(
                    np.full(m, V.W0_B), r, "fixed", S, 0.0,
                    tau, 360)
                st0 = V.shortfall_stats(sh0, None)
                st0["_final"] = W0f
                sh, acct, side, forced, moved = K.withdraw_rmd(
                    np.full(m, V.W0_B), r, S, 0.0, tau)
                st = V.shortfall_stats(sh, None)
                st.update(_final=acct + side, _forced=forced,
                          _moved=moved)
                pl.append(st0)
                rm.append(st)
            rows.append((lv, K.wtag(w), tn, combine(pl),
                         combine(rm)))

print("\ncaso          forzado movido neto  con falta"
      "    riqueza a 94 (sin/con)")
for lv, wt, tn, a, b in rows:
    case = f"{lv[0].upper()}, {wt}, {tn}"
    print(f"{case:<12} {b['forced_share']:>7.1%}"
          f"  {b['moved_mean']:>9.2f}  {b['p_short']:>11.1%}"
          f"   {a['final_med']:>7.2f} / {b['final_med']:>7.2f}")

if RMD_AGE == 73:
    worst = 0.0
    for lv, wt, tn, a, b in rows:
        sv = saved["rmd"][lv][wt][tn]
        for k in ("forced_share", "moved_mean", "p_short",
                  "final_med", "cum_short", "ruin"):
            worst = max(worst, abs(sv["rmd"][k] - b[k]))
        for k in ("p_short", "final_med", "cum_short"):
            worst = max(worst, abs(sv["plain"][k] - a[k]))
    print("\nmayor diferencia con lo guardado"
          f" (X_vk.json, rmd): {worst:.2e}")
print(f"tiempo {time.time() - t0:.0f} s")
