"""Chapter 32 exercise solutions: checked with the patterns and rows of
ch32_try.py (standard library)."""
import os
import re
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ch32_try as T  # noqa: E402


def main():
    print("Ex 1) Wordings that move the mixed Chapter 15 row to the"
          " 'Not shown'\n      button")
    for ev in (
        "Higher volatility at 4 of 8 weights; not shown below 5%",
        "Not shown below 5%; higher volatility at 4 of 8 weights",
        "Not shown at 4 of 8 weights (higher at the other 4)",
    ):
        print(f"  {ev:<57} -> {T.kind(ev)}")

    print("\nEx 2) A fourth type that collects guide sentences ('See')")
    rx_other = re.compile(r"^See ")
    out = {}
    for n, ev in T.ROWS:
        k = "other" if rx_other.search(ev) else T.kind(ev)
        out[k] = out.get(k, 0) + 1
    print("  Total:", out)

    print("\nEx 3) Testing facts first (made-up sentences of part 4)")
    for ev in ("Not shown below 5%; higher volatility at 5% and above",
               "Not shown; fact table, no test"):
        k = "facts" if T.RX_FACTS.search(ev) else T.kind(ev)
        print(f"  {ev:<54} -> {k}")

    print("\nEx 4) Rows left under each button, chapters 32 and 33")
    pick = [(n, ev) for n, ev in T.ROWS if n in (32, 33)]
    for f in ("verdict", "notshown", "facts"):
        left = [n for n, ev in pick if T.kind(ev) == f]
        print(f"  {f:<9} {len(left)} row(s) {left}")


if __name__ == "__main__":
    main()
