"""Capítulo 1, variación: el hash de un documento de diseño con ocho
serializaciones. ¿Cuáles dan el a7792827d4924c9b publicado?

Carpeta de origen: DIGITAL_ROOT. Solo lee prereg/book8_design_spec_v1.json.
"""

import hashlib
import itertools
import json
import os
import sys
sys.stdout.reconfigure(encoding="utf-8")

ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV:
    print(
        "Falta el motor original: lea la salida en out/. (sin DIGITAL_ROOT)"
    )
    sys.exit(0)
with open(
    os.path.join(ROOT_ENV, "prereg", "book8_design_spec_v1.json"),
    "rb",
) as fh:
    raw = fh.read()
spec = json.loads(raw.decode("utf-8"))
PUBLISHED = "a7792827d4924c9b"
print("Hash publicado del diseño:", PUBLISHED)
print(
    f"{'sort_keys':10s}{'ensure_ascii':14s}{'separators':12s}{'hash':18s}igual"
)
for sk, ea, sep in itertools.product(
    (True, False), (False, True), ("default", "tight")
):
    kw = dict(sort_keys=sk, ensure_ascii=ea)
    if sep == "tight":
        kw["separators"] = (",", ":")
    h = hashlib.sha256(
        json.dumps(spec, **kw).encode("utf-8")
    ).hexdigest()[:16]
    print(
        f"{str(sk):10s}{str(ea):14s}{sep:12s}{h:18s}{h == PUBLISHED}"
    )
print()
print(
    "Bytes del archivo tal cual:", hashlib.sha256(raw).hexdigest()[:16]
)
print(
    "Bytes más un salto de línea:",
    hashlib.sha256(raw + b"\n").hexdigest()[:16],
)
n_chars = len(json.dumps(spec, sort_keys=True, ensure_ascii=False))
print(
    "Claves de primer nivel:",
    len(spec),
    " caracteres (serializado):",
    n_chars,
)
keys = sorted(spec)
for i in range(0, len(keys), 5):
    print(
        "Claves:" if i == 0 else "       ",
        ", ".join(keys[i : i + 5]),
    )
