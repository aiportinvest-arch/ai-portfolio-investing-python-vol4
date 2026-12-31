"""Chapter 30 exercise solutions.

Checked with the chain functions of ch30_try.py and the site's country
patterns.
"""
import os
import re
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ch30_try as T  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")

# the English and Spanish words of build_digitallab.py:189-190
RX_US = re.compile(r"United States|Estados Unidos|401\(k\)|\bIRA\b")
RX_KR = re.compile(r"Korea|Corea|\bIRP\b|\bDC\b")


def stop_and_chain(st):
    vals = [T.value(s) for s in st]
    return T.first_stop(st)[0], T.WORD[T.kleene_and(vals)]


def main():
    print("Ex 1) If crypto-assets enter Korea's decree list and gate 1"
          " opens")
    st = ["open"] + T.M["Korea DC, IRP"][1:]
    print("  first stop / chain: %s / %s" % stop_and_chain(st))
    st2 = ["open", "depends", "open", "open", "not surveyed"]
    print("  with a Korean-listed spot fund too: %s / %s"
          % stop_and_chain(st2))

    print("\nEx 2) Gates that must change for the US 401(k) to be"
          " 'all open'")
    st = T.M["US 401(k)"]
    need = [T.GATES[i] for i, s in enumerate(st) if T.value(s) != "T"]
    print(f"  {len(need)}: {need}")

    print("\nEx 3) Accounts where the first stop and the chain differ\n"
          "      ('not named' = unknown)")
    for acct, st in T.M.items():
        vals = [T.value(s, False) for s in st]
        first = next(v for v in vals if v != "T")
        chain = T.kleene_and(vals)
        if first != chain:
            a, b = T.WORD[first], T.WORD[chain]
            print(f"  {acct}: first stop {a}, chain {b}")

    print("\nEx 4) Where the country chips send added rows")
    rows = ("Japan \u2014 iDeCo", "Hong Kong \u2014 MPF",
            "Korea \u2014 IRP", "United States \u2014 403(b)",
            "Korea \u2014 ISA")
    for row in rows:
        if RX_US.search(row):
            reg = "us"
        else:
            reg = "kr" if RX_KR.search(row) else "la"
        print(f"  {row:<24} -> {reg}")


if __name__ == "__main__":
    main()
