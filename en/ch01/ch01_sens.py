"""Chapter 1, vary it: hash one design document with eight serializations.

Which of them give the published a7792827d4924c9b?

Source folder: DIGITAL_ROOT. Reads prereg/book8_design_spec_v1.json only.
"""

import hashlib
import itertools
import json
import os
import sys

ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV:
    print(
        "No original engine: read the output in out/. (DIGITAL_ROOT unset)"
    )
    sys.exit(0)
with open(
    os.path.join(ROOT_ENV, "prereg", "book8_design_spec_v1.json"),
    "rb",
) as fh:
    raw = fh.read()
spec = json.loads(raw.decode("utf-8"))
PUBLISHED = "a7792827d4924c9b"
print("Published design hash:", PUBLISHED)
print(
    f"{'sort_keys':10s}{'ensure_ascii':14s}{'separators':12s}{'hash':18s}match"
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
    "File bytes as they are:", hashlib.sha256(raw).hexdigest()[:16]
)
print(
    "Bytes plus one newline:",
    hashlib.sha256(raw + b"\n").hexdigest()[:16],
)
n_chars = len(json.dumps(spec, sort_keys=True, ensure_ascii=False))
print(
    "Top-level keys in design:",
    len(spec),
    " characters (serialized):",
    n_chars,
)
keys = sorted(spec)
for i in range(0, len(keys), 5):
    print(
        "Top keys:" if i == 0 else "         ",
        ", ".join(keys[i : i + 5]),
    )
