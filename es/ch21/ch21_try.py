"""Capítulo 21, pruébelo: aritmética de tres cuentas, la tasa bruta para
4% después de impuestos y los patrones de región del sitio.

Solo biblioteca estándar. No lee archivos ni la red.
Cifras de la sección 21.2 (100 antes de impuestos, se duplica, 22%).
"""
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")  # -I ignores PYTHONIOENCODING


# ---- 1. tres formas de ahorrar los mismos 100 antes de impuestos
def traditional(pre, growth, t_out):
    """Tradicional (diferida): entra todo y todo tributa al salir."""
    return pre * growth * (1 - t_out)


def roth(pre, growth, t_in):
    """Tipo Roth: impuesto primero, sin impuesto al salir."""
    return pre * (1 - t_in) * growth


def taxable_end(pre, growth, t_in, t_gain):
    """Gravable: entra dinero ya gravado; la ganancia tributa al final."""
    base = pre * (1 - t_in)
    gain = base * (growth - 1)
    return base + gain * (1 - t_gain)


def taxable_yearly(pre, r, years, t_in, t_gain):
    """Gravable con impuesto cada año (se come el interés compuesto)."""
    w = pre * (1 - t_in)
    for _ in range(years):
        w *= 1 + r * (1 - t_gain)
    return w


print("1) 100 antes de impuestos, se duplica, impuesto de 22%")
print(f"   tradicional {traditional(100, 2, 0.22):.1f},"
      f" tipo Roth {roth(100, 2, 0.22):.1f},"
      f" gravable (al final) "
      f"{taxable_end(100, 2, 0.22, 0.22):.2f}")

print("2) 22% al ahorrar, otra tasa al retirar")
for t_out in (0.12, 0.22, 0.32):
    print(f"   al retirar {t_out:.0%}:"
          f" tradicional {traditional(100, 2, t_out):.0f},"
          f" tipo Roth {roth(100, 2, 0.22):.0f}")

print("3) plazos más largos (2x, 4x, 8x): brecha con la cuenta gravable")
for g in (2, 4, 8):
    a, c = roth(100, g, 0.22), taxable_end(100, g, 0.22, 0.22)
    print(f"   {g}x: tipo Roth {a:.1f}, gravable {c:.1f},"
          f" brecha {a - c:.1f} ({(a - c) / a:.1%})")

print("4) impuesto cada año: 7.2% por 10 años (cerca de 2x), 22%")
g10 = 1.072 ** 10
end_tax = taxable_end(100, g10, 0.22, 0.22)
yr_tax = taxable_yearly(100, 0.072, 10, 0.22, 0.22)
print(f"   una vez al final {end_tax:.1f}, cada año {yr_tax:.1f},"
      f" tipo Roth {roth(100, g10, 0.22):.1f}")

# ---- 2. tasa bruta de retiro que deja 4% después de impuestos
print("5) tasa bruta desde una cuenta diferida para 4% neto"
      " = 4% / (1 - t)")
for tau in (0.0, 0.10, 0.22, 0.32):
    gross = 0.04 / (1 - tau)
    print(f"   impuesto {tau:>4.0%}: bruta {gross:.2%},"
          f" de ello impuesto {gross - 0.04:.2%}")

# ---- 3. los patrones de región del sitio
#   (build_digitallab.py:189-190; las palabras en otros idiomas van
#    como escapes \u, que coinciden con el mismo texto)
RX_US = re.compile(r"United States|\ubbf8\uad6d|Estados Unidos"
                   r"|401\(k\)|\bIRA\b")
RX_KR = re.compile(r"Korea|\ud55c\uad6d|Corea|\ud1f4\uc9c1"
                   r"|\bIRP\b|\bDC\b|\uc5f0\uae08\uc800\ucd95")


def region(name):
    if RX_US.search(name):
        return "us"
    return "kr" if RX_KR.search(name) else "la"


rows = ["Estados Unidos — 401(k)", "Estados Unidos — IRA",
        "Corea — DC e IRP", "Chile — AFP", "México — Afore",
        "Colombia, Perú", "Brasil — entidades cerradas de pensiones"]
print("6) siete nombres de sistema -> data-region")
for r in rows:
    print(f"   {r} → {region(r)}")

tricky = ["Washington DC — plan público", "Puerto Rico — IRA",
          "Coreano-estadounidense 401(k)", "IRAN — pensión",
          "Brasil — PGBL", "Fondo IRP", "Canadá — RRSP"]
print("7) nombres inventados (donde fallan los patrones)")
for r in tricky:
    print(f"   {r} → {region(r)}")

# ---- 4. imitar el filtro de botones (applyReg en merge_dl.py)
table = [(r, region(r)) for r in rows]
for pick in ("all", "us", "kr", "la"):
    shown = [r for r, g in table if pick == "all" or g == pick]
    print(f"8) botón {pick}: filas visibles {len(shown)}")

# aria-pressed: botones dentro de la caja contra los movidos afuera
in_box = {"all": True, "us": False, "kr": False, "la": False}
in_side = dict(in_box)
pick = "kr"
for k in in_box:          # applyReg solo cambia los de la caja
    in_box[k] = (k == pick)
print("9) estado pulsado tras hacer clic en kr")
print("   botones dentro de la caja:",
      [k for k, v in in_box.items() if v])
print("   botones en el panel lateral:",
      [k for k, v in in_side.items() if v])
