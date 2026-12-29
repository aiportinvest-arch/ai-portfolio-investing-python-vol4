"""Chapter 14 reruns: test 'last table = ledger' and caption reading in every
chapter of three e-books, and count dates still ahead as the date changes.

Set DIGITAL_ROOT (optional DIGITAL_WEB). Read only.
"""

import datetime as dt
import os
import re
import sys

sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding="utf-8")
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV or not os.path.isdir(ROOT_ENV):
    print(
        "DIGITAL_ROOT (the book8_digital_asset folder) is not set. Read the saved output."
    )
    sys.exit(0)
WEB = os.environ.get("DIGITAL_WEB") or os.path.join(
    os.path.dirname(os.path.abspath(ROOT_ENV)), "book8_web"
)
if not os.path.isfile(os.path.join(WEB, "build_digitallab.py")):
    print(
        "The site build folder (book8_web) is missing. Read the saved output."
    )
    sys.exit(0)
sys.path.insert(0, WEB)

import build_digitallab as BL  # noqa: E402

LEDGER_HEAD = {"en": "What was compared", "es": "Qué se comparó"}


def main():
    print("[A] Does each chapter's last table have the 3-column ledger header?")
    for lang in ("ko", "en", "es"):
        z, ch = BL.load(lang)
        heads = {n: (c["ledger"][0] if c["ledger"] else []) for n, c in ch.items()}
        ok = [n for n, h in heads.items() if len(h) == 3]
        notab = [n for n, c in ch.items() if not c["tables"]]
        odd = [n for n, h in heads.items() if h and len(h) != 3]
        first = {
            plain0 for plain0 in (BL.plain(h[0]) for h in heads.values() if len(h) == 3)
        }
        print(
            f"    {lang}: {len(ch)} chapters, {len(ok)} 3-col ledgers, no table {notab}, other last table {odd}"
        )
        print(f"        first header cell: {sorted(first) if lang != 'ko' else f'{len(first)} wording'}")
        alt_site = sum(1 for c in ch.values() for a, b in c["imgs"] if b)
        tags = [
            t
            for n in z.namelist()
            if re.fullmatch(r"OEBPS/\d\d-00\.xhtml", n) and not n.endswith("00-00.xhtml")
            for t in re.findall(r"<img[^>]*>", z.read(n).decode("utf-8"))
        ]
        alt_real = sum(1 for t in tags if re.search(r'alt="[^"]+"', t))
        print(
            f"        {len(tags)} figures: captions read by the build {alt_site}, with alt {alt_real}"
        )

    print("\n[B] Dates in the country table still ahead of a reference date")
    z, ch = BL.load("en")
    dates = sorted(
        {
            d
            for r in ch[14]["tables"][0][1:]
            for cell in r
            for d in re.findall(r"\d{4}-\d{2}-\d{2}", BL.plain(cell))
        }
    )
    for ref in ("2026-10-08", "2026-10-31", "2026-11-07", "2026-12-19"):
        R = dt.date.fromisoformat(ref)
        left = [d for d in dates if dt.date.fromisoformat(d) > R]
        print(f"    reference {ref}: {len(left)} dates left {left}")


if __name__ == "__main__":
    main()
