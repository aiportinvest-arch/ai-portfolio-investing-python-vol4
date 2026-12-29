"""Chapter 30, try it yourself: the chain of five gates.

The matrix of Section 30.1 of the main book reduced to status words.

Reducing a cell to one word is this edition's reading.
1) For each account, the first gate where it stops (reading in order)
   and the value of the whole chain (three-valued AND).
2) Change the assumption 'not named on a closed list = closed' into
   'not named = unknown'.
3) The rejected alternative (multiply a 'chance of being open' gate by
   gate) and how far it swings with the numbers picked.
"""
import itertools

GATES = ["1. Law and regulation", "2. Plan menu or provider",
         "3. Product and custody", "4. Tax and withdrawal",
         "5. Cost and risk"]
# status: open / closed / not named / depends / not surveyed
#         n/a (a '—' cell, stopped earlier)
M = {
    "US 401(k)": ["open", "depends", "depends", "open", "open"],
    "US IRA": ["open", "depends", "depends", "open", "open"],
    "Korea DC, IRP": ["not named", "depends", "not named", "open",
                      "not surveyed"],
    "Chile, Mexico": ["not named", "closed", "n/a", "open",
                      "not surveyed"],
    "Brazil closed": ["closed", "n/a", "n/a", "open", "n/a"],
}
WORD = {"T": "open", "F": "closed", "U": "unknown"}


def value(state, name_missing_closed=True):
    """Status word -> three values (T open, F closed, U unknown)."""
    if state == "open":
        return "T"
    if state == "closed":
        return "F"
    if state == "not named":
        return "F" if name_missing_closed else "U"
    return "U"                  # depends, not surveyed, n/a


def kleene_and(vals):
    """F if any is F; else U if any is U; T only if all are T."""
    if "F" in vals:
        return "F"
    return "U" if "U" in vals else "T"


def first_stop(states, name_missing_closed=True):
    for g, s in zip(GATES, states):
        if value(s, name_missing_closed) != "T":
            return g, s
    return None, None


def main():
    for closed in (True, False):
        if closed:
            print("Main book's assumption: 'not named' on a closed list"
                  " = closed")
        else:
            print("Changed assumption: 'not named' = unknown")
        for acct, st in M.items():
            vals = [value(s, closed) for s in st]
            g, s = first_stop(st, closed)
            tf, n_open = "".join(vals), vals.count("T")
            chain = WORD[kleene_and(vals)]
            print(f"  {acct:<13} {tf}  open {n_open}/5, chain {chain}")
            print(f"      first stop: {g} ({s})")
        ok = [a for a, st in M.items()
              if kleene_and([value(s, closed) for s in st]) == "T"]
        print("  Accounts open at all five gates:",
              ", ".join(ok) if ok else "none")
        print()
    print("Reading gate 1 of the US IRA as 'no bar found = unknown':")
    st = ["not surveyed"] + M["US IRA"][1:]
    chain = WORD[kleene_and([value(s) for s in st])]
    print("  first stop:", first_stop(st)[0], "/ chain:", chain)
    print()
    print("Rejected alternative: multiply a 'chance of being open'")
    print("  (401(k); gates 1, 4 and 5 set to 1)")
    print(f"  gate 2 0.5, gate 3 0.5 -> chain"
          f" {1 * 0.5 * 0.5 * 1 * 1:.2f}")
    grid = [0.3, 0.5, 0.7, 0.9]
    pairs = itertools.product(grid, grid)
    prods = sorted(set(round(a * b, 3) for a, b in pairs))
    lo, hi = prods[0], prods[-1]
    print(f"  gates 2 and 3 picked from {grid}")
    print(f"  the chain runs {lo:.2f} to {hi:.2f}, {len(prods)} values")
    print(f"  same texts read, yet {hi / lo:.1f} times apart by the"
          " numbers picked")


if __name__ == "__main__":
    main()
