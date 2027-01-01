"""Capítulo 18 con datos reales: repite ce8.retire (la simulación V8 de
jubilación) con la misma semilla y las mismas 20,000 vidas y compara

con lo guardado. ce8.retire() escribe un JSON al final, así que no se
llama: su cuerpo (ce8.py:292-328) se reproduce aquí, con los datos
(ce8.panel), el índice de remuestreo (core8.sb_index), la semilla
(core8.rng_for) y los costos originales. Las vidas corren de 2,000 en
2,000 (son independientes). La parte [5] hace lo mismo con
x8.retire_accounts (impuesto, retiro según saldo) y compara con
X_accounts.json.
  DIGITAL_ROOT = carpeta book8_digital_asset
"""
import json
import os
import sys
import tempfile
import time
sys.stdout.reconfigure(encoding="utf-8")

sys.dont_write_bytecode = True
os.environ.setdefault("NUMBA_CACHE_DIR",
                      os.path.join(tempfile.gettempdir(), "vol04_numba"))
ROOT = os.environ.get("DIGITAL_ROOT", "")
ENGINE = os.path.join(ROOT, "engine8")
if not ROOT or not os.path.isdir(ENGINE):
    print("No se encontró DIGITAL_ROOT (carpeta book8_digital_asset).")
    print("Sin el motor original, lea la salida guardada.")
    sys.exit(0)
sys.path.insert(0, ENGINE)

import numpy as np  # noqa: E402
import core8 as C  # noqa: E402
import ce8 as E  # noqa: E402

N, CHUNK = 20000, 2000
WEIGHTS = [0.0, 0.01, 0.02, 0.03, 0.05, 0.075, 0.10, 0.15]


def scenarios(X):
    """Dos juegos de rendimientos reales: como en la historia y con la
    media mensual de bitcoin movida a la de las acciones."""
    infl = X[:, 3]
    real = (1 + X[:, [0, 1, 2, 4]]) / (1 + infl[:, None]) - 1  # EQ,BD,TB,BTC
    sh = real.copy()
    sh[:, 3] = real[:, 3] - real[:, 3].mean() + real[:, 0].mean()
    return {"history": real, "equal_mean": sh}


def lag1(a):
    """Desplaza un mes (el primero es 0): pesos desviados el mes anterior."""
    return np.concatenate([np.zeros((a.shape[0], 1)), a[:, :-1]], 1)


def life(Z, w, rate=0.04, acc=360):
    """Mismo cálculo que ce8.py:306-326.
    Z (m, 720, 4) -> ruina, riqueza al jubilarse, peor caída final."""
    m = Z.shape[0]
    te, tb, tc = 0.6 * (1 - w), 0.4 * (1 - w), w
    e, b, c = Z[..., 0], Z[..., 1], Z[..., 3]
    gross = te * e + tb * b + tc * c
    g1 = 1 + gross
    pe = lag1(te * (1 + e) / g1)
    pb = lag1(tb * (1 + b) / g1)
    pc = lag1(tc * (1 + c) / g1)
    cost = E.CO * (np.abs(te - pe) + np.abs(tb - pb)) + E.CC * np.abs(tc - pc)
    r = gross - cost
    W = np.zeros(m)
    ruin = np.zeros(m, bool)
    wd = w360 = None
    for t in range(Z.shape[1]):
        if t < acc:
            W = (W + 1.0 / 12.0) * (1 + r[:, t])
        else:
            if t == acc:
                w360 = W.copy()
                wd = rate / 12.0 * w360
            W = (W - wd) * (1 + r[:, t])
            ruin |= W <= 0
            W = np.where(ruin, 0.0, W)
    idxr = np.cumprod(1 + r[:, acc - 60:acc], 1)
    dd = (idxr / np.maximum.accumulate(idxr, 1) - 1).min(1)
    return ruin, w360, dd


TAUS = {"t0": 0.0, "t10": 0.10, "t22": 0.22, "t32": 0.32}


def accounts(Z, w):
    """Igual que x8.py:182-216 (retire_accounts): ruina y 'queda menos de
    25%' por impuesto, menor razón de gasto con retiros según saldo."""
    m = Z.shape[0]
    te, tb, tc = 0.6 * (1 - w), 0.4 * (1 - w), w
    e, b, c = Z[..., 0], Z[..., 1], Z[..., 3]
    gross = te * e + tb * b + tc * c
    g1 = 1 + gross
    pe = lag1(te * (1 + e) / g1)
    pb = lag1(tb * (1 + b) / g1)
    pc = lag1(tc * (1 + c) / g1)
    r = gross - (E.CO * (np.abs(te - pe) + np.abs(tb - pb)) + E.CC * np.abs(tc - pc))
    W = np.zeros(m)
    for t in range(360):
        W = (W + 1.0 / 12.0) * (1 + r[:, t])
    w360 = W.copy()
    out = {}
    for tn, tau in TAUS.items():
        wd = 0.04 / 12.0 * w360 / (1.0 - tau)   # bruto para 4% neto
        Wf = w360.copy()
        ruin = np.zeros(m, bool)
        for t in range(360, 720):
            Wf = (Wf - wd) * (1 + r[:, t])
            ruin |= Wf <= 0
            Wf = np.where(ruin, 0.0, Wf)
        out["ruin_" + tn] = ruin
        out["left_lt25_" + tn] = Wf < 0.25 * w360
    Wp = w360.copy()
    spend = np.zeros((m, 30))
    for k in range(30):                  # anual: saldo / años que faltan
        a = Wp / (30 - k)
        spend[:, k] = a
        for mm in range(12):
            Wp = np.maximum((Wp - a / 12.0) * (1 + r[:, 360 + 12 * k + mm]), 0.0)
    out["min_ratio"] = (spend / spend[:, [0]]).min(1)
    return out


def run(R4, IDX, w, rate=0.04):
    """Corre las vidas de CHUNK en CHUNK y concatena."""
    out = [life(R4[IDX[i:i + CHUNK]], w, rate) for i in range(0, len(IDX), CHUNK)]
    return [np.concatenate([o[k] for o in out]) for k in range(3)]


if __name__ == "__main__":
    t0 = time.time()
    X, cal, idx = E.panel()
    n = len(X)
    S = scenarios(X)
    print(f"[1] muestra de {n} meses, {idx[0]:%Y-%m} a {idx[-1]:%Y-%m}, reales")
    print("    escenario  media anual(x12): acc.   bonos letras  bitcoin"
          " | volatilidad: acc. bitcoin")
    for nm, R4 in S.items():
        mu = R4.mean(0) * 12 * 100
        sd = R4.std(0, ddof=1) * np.sqrt(12) * 100
        print(f"    {nm:10s} {mu[0]:5.2f}% {mu[1]:5.2f}% {mu[2]:5.2f}% {mu[3]:6.2f}%"
              f" | {sd[0]:4.1f}% {sd[3]:5.1f}%")
    rh, re_ = S["history"][:, 3], S["equal_mean"][:, 3]
    rho = np.corrcoef(rh, S["history"][:, 0])[0, 1]
    print(f"    brecha de bitcoin entre escenarios: {(rh - re_)[0] * 100:.3f} pts cada mes")
    print(f"    misma desv. ({rh.std():.6f} = {re_.std():.6f}), corr. con acciones {rho:.4f}")

    rng = C.rng_for(43, 0, 0, 0)
    IDX = C.sb_index(720, N, E.L_BLOCK, rng, total=n)
    jumps = (IDX[:, 1:] != (IDX[:, :-1] + 1) % n).sum(1)
    nb = 1 + jumps.mean()
    print(f"[2] índice {IDX.shape}, bloques medios por vida {nb:.0f}"
          f" (largo medio cerca de {720 / nb:.1f} meses)")
    print(f"    cada mes original aparece {720 / n:.2f} veces por vida")

    path = os.path.join(ROOT, "results8", "main_c", "V8_retire.json")
    with open(path, encoding="utf-8") as f:
        saved = json.load(f)
    print("[3] recálculo de 20,000 vidas")
    print("    escenario  peso   ruina  riqueza al jubilarse(pct 10, mediana)"
          "  caída final(media, >30%)")
    worst = 0.0
    for sname, R4 in S.items():
        for w in WEIGHTS:
            ru, wl, dd = run(R4, IDX, w)
            rec = {"ruin": ru.mean(), "w360_p10": np.quantile(wl, 0.10),
                   "w360_med": np.median(wl), "dd_mean": dd.mean(),
                   "dd_gt30": (dd < -0.30).mean(), "dd_p10": np.quantile(dd, 0.10)}
            sv = saved[sname][E.wtag(w)]
            worst = max(worst, max(abs(rec[k] - sv[k]) for k in rec))
            print(f"    {sname:10s} {w * 100:4.1f}% {rec['ruin'] * 100:5.2f}%"
                  f"  {rec['w360_p10']:6.1f} {rec['w360_med']:6.1f}"
                  f"  {rec['dd_mean'] * 100:6.1f}% {rec['dd_gt30'] * 100:5.1f}%")
    print(f"    diferencia máx. con V8_retire.json {worst:.1e}")
    print("[4] Nota: 1/12 al mes por 360 meses = 30.0 aportado (real).")
    print("    Sin rendimiento la riqueza es 30; su 4% = 1.2 al año")
    path = os.path.join(ROOT, "results8", "main_x", "X_accounts.json")
    with open(path, encoding="utf-8") as f:
        xs = json.load(f)
    print("[5] ruina (%) y queda <25% (%) por impuesto; retiros según saldo")
    print("    ruina (imp. 0/10/22/32%) | queda <25% (0/10/22/32%)"
          " | menor razón de retiro, pct 10")
    worst = 0.0
    for sname, R4 in S.items():
        for w in WEIGHTS:
            parts = [accounts(R4[IDX[i:i + CHUNK]], w) for i in range(0, N, CHUNK)]
            a = {k: np.concatenate([p[k] for p in parts]) for k in parts[0]}
            rec = {k: float(v.mean()) for k, v in a.items() if k != "min_ratio"}
            rec["prop_min_ratio_p10"] = float(np.quantile(a["min_ratio"], 0.10))
            sv = xs[sname][E.wtag(w)]
            worst = max(worst, max(abs(rec[k] - sv[k]) for k in rec))
            r1 = " ".join(f"{rec['ruin_' + t] * 100:5.2f}" for t in TAUS)
            r2 = " ".join(f"{rec['left_lt25_' + t] * 100:5.2f}" for t in TAUS)
            print(f"    {sname:10s} {w * 100:4.1f}%  {r1}   {r2}"
                  f"   {rec['prop_min_ratio_p10']:.3f}")
    print(f"    diferencia máx. con X_accounts.json {worst:.1e}")
    print(f"tiempo {time.time() - t0:.0f} s")
