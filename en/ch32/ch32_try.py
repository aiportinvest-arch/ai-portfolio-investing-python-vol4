"""Chapter 32, try it yourself: run the appendix tab's row patterns on
the chapter-end tables of chapters 21-33.

The English patterns of build_digitallab.py:99-101 are copied as they
are. The row texts are the opening words of the 'What the evidence
says' cell of each chapter-end table of the main book. The order of the
tests is that of build_digitallab.py:168 (not shown, then facts, else
verdict). Standard library only.
"""
import re

RX_NOTSHOWN = re.compile(r"^Not shown", re.I)
RX_FACTS = re.compile(r"no test|^Fact table|^Scenario|^Description"
                      r"|^Arithmetic|^Disclosure", re.I)
ROWS = [
    (21, "Map and arithmetic, no test"), (22, "Fact table, no test"),
    (23, "Fact table, no test"), (24, "Scenario result, no test"),
    (25, "Scenario result, no test"), (26, "Scenario result, no test"),
    (27, "Scenario result, no test"), (28, "Sensitivity, no test"),
    (29, "Stress description, no test, no probability"),
    (30, "Matrix, no test"), (31, "Arithmetic, no test"),
    (32, "Map, no test"), (33, "See 33.1 and 33.2"),
]


def kind(ev, ns=RX_NOTSHOWN, fa=RX_FACTS, default="verdict"):
    if ns.search(ev):
        return "notshown"
    return "facts" if fa.search(ev) else default


def count(kinds):
    out = {}
    for k in kinds:
        out[k] = out.get(k, 0) + 1
    return out


def main():
    print("1) The site's patterns as they are")
    kinds = []
    for n, ev in ROWS:
        k = kind(ev)
        kinds.append(k)
        mark = "  <- Verdicts button" if k == "verdict" else ""
        print(f"  Ch {n} {ev:<44} -> {k}{mark}")
    print("  Total:", count(kinds))
    ev29 = ROWS[8][1]
    print("  Ch 29: matches 'no test'",
          bool(re.search("no test", ev29)), "/ starts 'Scenario'",
          bool(re.search("^Scenario", ev29)))

    print("\n2) If the default were facts instead of verdict")
    print("  Total:", count(kind(ev, default="facts")
                            for _, ev in ROWS))

    print("\n3) If 'no test' were tied to the start (^) as well")
    fa2 = re.compile("^(?:" + RX_FACTS.pattern + ")", re.I)
    print("  Total:", count(kind(ev, fa=fa2) for _, ev in ROWS))

    print("\n4) A finding and 'not shown' in one row (made-up text)")
    for ev in ("Higher volatility at 5% and above; not shown below 5%",
               "Not shown below 5%; higher volatility at 5% and above",
               "Fact table, no test; one cell below it not shown",
               "Not shown; fact table, no test"):
        print(f"  {ev:<54} -> {kind(ev)}")


if __name__ == "__main__":
    main()
