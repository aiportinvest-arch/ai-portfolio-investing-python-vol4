"""Chapter 32, run on real data.

Run the patterns that sort the appendix tab's chapter-end rows into
three types on all 33 chapters of the main book's manuscript.
1) Take only RX_NOTSHOWN, RX_FACTS and GROUPS out of
   build_digitallab.py with ast (the module is not run: its main writes
   files).
2) Apply the English patterns to the evidence cell of each chapter's
   last table (the one on the card).
3) Count, by group, the rows left under each of the three buttons.
4) Show every row that falls into the default verdict, and see what
   changes when the anchors (^) are changed.
The manuscript is Markdown (writing/build_en); the site reads the EPUB
of the same book.
Use: DIGITAL_ROOT=<book8_digital_asset folder> python ch32_real.py
"""
import ast
import glob
import os
import re
import sys
sys.stdout.reconfigure(encoding="utf-8")

sys.dont_write_bytecode = True
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
SRC = os.path.join(ROOT_ENV or "", "writing", "build_en")
if not ROOT_ENV or not os.path.isdir(SRC):
    print("Without the original engine, read the saved output"
          " (DIGITAL_ROOT is not set).")
    sys.exit(0)
WEB = os.path.join(os.path.dirname(os.path.abspath(ROOT_ENV)),
                   "book8_web", "build_digitallab.py")


def pick(path, names):
    """Run only the assignments to the given names; return them."""
    tree = ast.parse(open(path, encoding="utf-8").read())
    body = [ast.Import(names=[ast.alias(name="re")])]
    for node in tree.body:
        if not isinstance(node, ast.Assign):
            continue
        tg = [t.id for t in node.targets if isinstance(t, ast.Name)]
        if any(t in names for t in tg):
            body.append(node)
    mod = ast.fix_missing_locations(
        ast.Module(body=body, type_ignores=[]))
    ns = {}
    exec(compile(mod, path, "exec"), ns)
    return ns


def last_table(n):
    """Last Markdown table of chapter n, marks stripped."""
    path = glob.glob(os.path.join(SRC, "%02d_ch%02d.md" % (n, n)))[0]
    tabs, cur = [], []
    for line in open(path, encoding="utf-8").read().splitlines():
        if line.startswith("|"):
            cells = [c.strip() for c in
                     line.strip().strip("|").split("|")]
            if not all(re.fullmatch(r":?-{3,}:?", c) for c in cells):
                cells = [re.sub(r"\*\*|\*|`", "", c) for c in cells]
                cells = [re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", c)
                         for c in cells]
                cur.append(cells)
        elif cur:
            tabs.append(cur)
            cur = []
    if cur:
        tabs.append(cur)
    return tabs[-1] if tabs else []


def kind(ev, ns_rx, fa_rx):
    """Same order as build_digitallab.py:168.

    notshown, facts, else verdict.
    """
    if ns_rx.search(ev):
        return "notshown"
    return "facts" if fa_rx.search(ev) else "verdict"


def short(ev, n=50):
    return ev if len(ev) <= n else ev[:n - 3] + "..."


def main():
    ns = pick(WEB, {"RX_NOTSHOWN", "RX_FACTS", "GROUPS"})
    NS, FA = ns["RX_NOTSHOWN"]["en"], ns["RX_FACTS"]["en"]
    print("English patterns (build_digitallab.py:99-101):")
    print("  notshown:", NS.pattern)
    print("  facts   :", FA.pattern)
    rows = {}
    for n in range(1, 34):
        rows[n] = [(r[0], r[1] if len(r) > 1 else "")
                   for r in last_table(n)[1:]]
    print("\n1) Rows by group (verdict / not shown / facts)")
    tot = {"verdict": 0, "notshown": 0, "facts": 0}
    for k, nums in ns["GROUPS"]:
        nums = [n for n in nums if n in rows]
        if not nums:
            continue
        c = {"verdict": 0, "notshown": 0, "facts": 0}
        per = []
        for n in nums:
            kinds = [kind(ev, NS, FA) for _, ev in rows[n]]
            for x in kinds:
                c[x] += 1
            per.append(f"{n}:{len(kinds)}")
        for x in c:
            tot[x] += c[x]
        v, s, f = c["verdict"], c["notshown"], c["facts"]
        print(f"  {k:<7} {v:>3} {s:>3} {f:>3}"
              f"   (ch:rows {' '.join(per)})")
    v, s, f = tot["verdict"], tot["notshown"], tot["facts"]
    print(f"  total   {v:>3} {s:>3} {f:>3}")

    print("\n2) Type of each row, chapters 26-33")
    for n in range(26, 34):
        for first, ev in rows[n]:
            print(f"  Ch {n} {kind(ev, NS, FA):<8} {short(ev, 40)}")

    print("\n3) Every row typed verdict (Verdicts and findings)")
    for n in range(1, 34):
        for first, ev in rows[n]:
            if kind(ev, NS, FA) == "verdict":
                print(f"  Ch {n:>2} {short(ev, 56)}")
    print("\n   'not shown' inside a cell (not at the start):")
    for n in range(1, 34):
        for first, ev in rows[n]:
            m = re.search("not shown", ev, re.I)
            if m and m.start() > 0:
                print(f"  Ch {n:>2} [at {m.start()}]"
                      f" {kind(ev, NS, FA):<8} {short(ev, 40)}")

    print("\n4) Changing the anchors: rows that change type")
    NS_any = re.compile("not shown", re.I)
    FA_start = re.compile("^(?:" + FA.pattern + ")", re.I)
    for label, a, b in (("'no test' tied to the start too", NS,
                         FA_start),
                        ("'not shown' anywhere", NS_any, FA)):
        print(f"  {label}:")
        moved = 0
        for n in range(1, 34):
            for first, ev in rows[n]:
                x, y = kind(ev, NS, FA), kind(ev, a, b)
                if x != y:
                    moved += 1
                    print(f"    Ch {n:>2} {x} -> {y} | {short(ev, 34)}")
        print(f"    rows changed: {moved}")


if __name__ == "__main__":
    main()
