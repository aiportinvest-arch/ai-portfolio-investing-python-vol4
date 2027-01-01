"""Capítulo 21, respuestas de los ejercicios (biblioteca estándar)."""
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")

# 1. 32% al ahorrar, 22% al retirar: 100 antes de impuestos, x2
print("1) tradicional", round(100 * 2 * (1 - 0.22), 1),
      "tipo Roth", round(100 * (1 - 0.32) * 2, 1))

# 2. 4.5% después de impuestos, 25% al retirar
print("2) tasa bruta", f"{0.045 / (1 - 0.25):.2%}")

# 3. mirar solo la parte del país en el nombre
#    (palabras en otros idiomas como escapes \u)
RX_US = re.compile(r"United States|\ubbf8\uad6d|Estados Unidos"
                   r"|401\(k\)|\bIRA\b")
RX_KR = re.compile(r"Korea|\ud55c\uad6d|Corea|\ud1f4\uc9c1"
                   r"|\bIRP\b|\bDC\b|\uc5f0\uae08\uc800\ucd95")
CTRY = {"Washington DC": "us", "United States": "us", "Estados Unidos": "us",
        "Korea": "kr", "Corea": "kr"}


def old(s):
    if RX_US.search(s):
        return "us"
    return "kr" if RX_KR.search(s) else "la"


def new(s):
    head = s.split("—")[0].strip()    # 'país — sistema'
    return CTRY.get(head, "la")


for s in ("Estados Unidos — 401(k)", "Corea — DC e IRP",
          "Washington DC — plan público", "Puerto Rico — IRA",
          "Uruguay — AFAP", "Colombia, Perú"):
    print(f"3) {s:<28} hoy {old(s)}  corregido {new(s)}")

# 4. qué pasa a ser tables[0] si se quita la tabla de Chile
ch23 = [["Fondo", "Acciones, mínimo", "Acciones, máximo"],
        ["Lo que se comparó", "Lo que dice la evidencia",
         "La vara en que se apoya este veredicto"]]
print("4) encabezado de tables[0] hoy:", ch23[0])
print("   sin la tabla de Chile:", ch23[1:][0])
