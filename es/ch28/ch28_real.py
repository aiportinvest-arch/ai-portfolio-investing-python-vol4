"""Capítulo 28, con los datos reales.

Reconstruye los seis generadores de vj8 (bloque medio de 1, 3, 6, 12
meses, primera y segunda mitad) con las mismas semillas
rng_for(43, 10+j, 0, 0), repite el cálculo de vj8.cell_A (30 años de
ahorro, 30 de retiro de un costo de vida fijo) con vh8.port,
vi8.withdraw y vi8.shortfall_stats originales, y lo compara con
X_vj.json (gen) guardado. Calcula 2,500 vidas a la vez (las medias son
medias de bloques; las medianas usan todas). 20,000 vidas × seis
generadores × tres niveles × dos pesos tardan algo más de tres
minutos. No se escribe nada en la carpeta original.
Uso: DIGITAL_ROOT=<carpeta book8_digital_asset> python ch28_real.py
"""

import contextlib
import io
import json
import os
import sys
import time
sys.stdout.reconfigure(encoding="utf-8")

sys.dont_write_bytecode = True
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV or not os.path.isdir(
    os.path.join(ROOT_ENV, "engine8")
):
    print("Falta DIGITAL_ROOT (carpeta book8_digital_asset).")
    print("Sin el motor original, lea la salida guardada.")
    sys.exit(0)
sys.path.insert(0, os.path.join(ROOT_ENV, "engine8"))

import numpy as np  # noqa: E402
import core8 as C  # noqa: E402
import vh8 as H  # noqa: E402
import vi8 as V  # noqa: E402
import vj8 as J  # noqa: E402

N, CH = 20000, 2500


def cell(Z, w, S):
    """vj8.cell_A (vj8.py:33-41) por bloques; impuesto 0 y 22%."""
    Ws, acc = [], {tn: {} for tn in V.TAUS}
    for a in range(0, N, CH):
        r = H.port(Z[a : a + CH], np.full(Z.shape[1], w))
        Wc = np.zeros(r.shape[0])
        for k in range(360):
            Wc = (Wc + 1.0 / 12.0) * (1 + r[:, k])
        Ws.append(Wc)
        for tn, tau in V.TAUS.items():
            sh, Wf = V.withdraw(
                Wc.copy(), r[:, 360:720], "fixed", S, 0.0, tau, 360
            )
            st = V.shortfall_stats(sh, None)
            st["ruin"] = float((Wf <= 1e-12).mean())
            for k2, v in st.items():
                acc[tn].setdefault(k2, []).append(v)
    W = np.concatenate(Ws)
    out = {}
    for tn in V.TAUS:
        out[tn] = {
            k2: float(np.mean(v)) for k2, v in acc[tn].items()
        }
        out[tn]["w360_med"] = float(np.median(W))
        out[tn]["w360_p10"] = float(np.quantile(W, 0.10))
    return out


def main():
    t0 = time.time()
    path = os.path.join(ROOT_ENV, "results8", "main_x", "X_vj.json")
    with open(path, encoding="utf-8") as f:
        VJ = json.load(f)
    S = VJ["S"]
    n, LV, _ = V.level_returns()
    h = n // 2
    print(
        f"muestra {n} meses, 1a mitad 0-{h - 1}, 2a mitad"
        f" {h}-{n - 1} ({h} c/u), S = {S:.6f}"
    )
    for nm, sl in (
        ("completa", slice(0, n)),
        ("1a mitad", slice(0, h)),
        ("2a mitad", slice(h, n)),
    ):
        e = LV["history"][sl, 0].mean()
        b = LV["history"][sl, 3].mean()
        be = LV["equal"][sl, 3].mean()
        print(
            f"  {nm:<11} acciones {e:+.3%}/mes, btc(history) {b:+.3%},"
            f" btc(equal) {be:+.3%}"
        )
    specs = [
        ("block1", 1.0, 0, n),
        ("block3", 3.0, 0, n),
        ("block6", 6.0, 0, n),
        ("block12", 12.0, 0, n),
        ("first_half", 6.0, 0, n // 2),
        ("second_half", 6.0, n // 2, n),
    ]  # vj8.py:66
    worst = 0.0
    print(
        "\nvidas con faltante (sin impuesto) / riqueza mediana"
        " sin bitcoin"
    )
    print(
        "generador   below w0 below w5 equal w0 equal w5"
        "  hist w0  hist w5    riqueza"
    )
    for j, (nm, L, a, b) in enumerate(specs):
        rng = C.rng_for(43, 10 + j, 0, 0)  # vj8.py:68-69
        IDX = C.sb_index(720, N, L, rng, total=b - a) + a
        row, med = [], 0.0
        for lv in J.LVS:
            for w in J.W5:
                c = cell(LV[lv][IDX], w, S)
                s = VJ["gen"][nm][lv][J.wtag(w)]
                for tn in V.TAUS:
                    worst = max(
                        [worst]
                        + [abs(c[tn][k] - s[tn][k]) for k in s[tn]]
                    )
                row.append(c["t0"]["p_short"])
                if lv == "equal" and w == 0.0:
                    med = c["t0"]["w360_med"]
        print(
            f"{nm:<12}"
            + "".join(f"{p:>9.2%}" for p in row)
            + f"{med:>10.1f}"
        )
    print(f"\nmayor brecha con X_vj.json (gen): {worst:.2e}")
    print(
        "vj8.check() (JSON guardados entre sí, solo lectura):",
        end=" ",
    )
    out = io.StringIO()  # el motor imprime en otro idioma
    with contextlib.redirect_stdout(out):
        J.check()
    print("diferencias", out.getvalue().split()[-1])
    print(f"tiempo {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
