"""Chapter 30, run on real data.

No engine code stands behind this chapter, so it only reads the book's
manuscript and the site build code.

1) Take only the GROUPS, RX_US and RX_KR assignments out of
   build_digitallab.py with ast and run them (the module itself is not
   run: its main writes files).
2) Apply RX_US and RX_KR to the second table of chapter 21 of the
   manuscript to see where the country chips of tab 6 send each row.
3) Reduce the chapter 30 matrix automatically by keyword rules and
   compare with the values of ch30_try.py.
4) Check the number of tables in chapters 29-32 and the 'last table'
   that the appendix card carries.
Use: DIGITAL_ROOT=<book8_digital_asset folder> python ch30_real.py
     (the site code is read from the book8_web folder next to it)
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
    """Run only the assignments to the given names in a Python file.

    Returns the namespace (dict).
    """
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


def md_tables(n):
    """Markdown tables of chapter n as [header, row...] lists."""
    path = glob.glob(os.path.join(SRC, "%02d_ch%02d.md" % (n, n)))[0]
    out, cur = [], []
    for line in open(path, encoding="utf-8").read().splitlines():
        if line.startswith("|"):
            cells = [c.strip().replace("**", "")
                     for c in line.strip().strip("|").split("|")]
            if not all(re.fullmatch(r":?-{3,}:?", c) for c in cells):
                cur.append(cells)
        elif cur:
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    return out


RULES = [("Closed", "closed"), ("no asset choice", "closed"),
         ("Depends", "depends"), ("Not named", "not named"),
         ("No bar found", "not named"), ("fund found", "not named"),
         ("not surveyed", "not surveyed"),
         ("Not computed", "not surveyed"), ("Open", "open"),
         ("exist", "open"), ("scenario", "open"),
         ("Deferred", "open"), ("Credit", "open")]
MANUAL = {  # same values as M in ch30_try.py (reduced by hand)
    "United States 401(k)":
        ["open", "depends", "depends", "open", "open"],
    "United States IRA":
        ["open", "depends", "depends", "open", "open"],
    "Korea DC, IRP":
        ["not named", "depends", "not named", "open", "not surveyed"],
    "Chile AFP, Mexico Afore":
        ["not named", "closed", "n/a", "open", "not surveyed"],
    "Brazil closed entities":
        ["closed", "n/a", "n/a", "open", "n/a"]}


def auto(cell, left):
    if cell in ("\u2014", "-", ""):
        return "n/a", "\u2014"
    if cell.startswith("Same"):
        return left, "Same (as left)"
    for kw, st in RULES:
        if kw in cell:
            return st, kw
    return "?", "no rule"


def main():
    ns = pick(WEB, {"GROUPS", "RX_US", "RX_KR"})
    print("1) Chapter groups of the appendix tab"
          " (build_digitallab.py:35-38):")
    chapters = {int(os.path.basename(p)[:2])
                for p in glob.glob(os.path.join(SRC, "*_ch*.md"))}
    for k, nums in ns["GROUPS"]:
        nums = [n for n in nums if n in chapters]
        if not nums:
            print(f"   {k:<7} (no chapter here: dropped)")
            continue
        run = (len(nums) > 1
               and nums == list(range(nums[0], nums[-1] + 1)))
        if run:
            lab = f"{nums[0]}\u2013{nums[-1]}"
        else:
            lab = ", ".join(map(str, nums))
        print(f"   {k:<7} chapters {lab}")
    t21 = md_tables(21)[1]
    print(f"\n2) Chapter 21, second table (header '{t21[0][0]}',"
          f" {len(t21) - 1} rows):\n   country of each row")
    cnt = {}
    for r in t21[1:]:
        s = r[0]
        if ns["RX_US"].search(s):
            reg = "us"
        else:
            reg = "kr" if ns["RX_KR"].search(s) else "la"
        cnt[reg] = cnt.get(reg, 0) + 1
        print(f"   {s:<34} -> {reg}")
    print("   Rows per chip:", cnt)
    mat = md_tables(30)[0]
    head = mat[0][1:]
    print(f"\n3) Chapter 30 matrix ({len(mat) - 1} gates x"
          f" {len(head)} accounts)\n   reduced by keyword rules:")
    diff, prev = 0, None
    for j, acct in enumerate(head):
        states, keys = [], []
        for i in range(1, len(mat)):
            st, kw = auto(mat[i][j + 1], prev[i - 1] if prev else None)
            states.append(st)
            keys.append(kw)
        prev = states
        man = MANUAL[acct]
        flag = [k for k in range(5) if states[k] != man[k]]
        diff += len(flag)
        print(f"   {acct}")
        print(f"     auto {' / '.join(states)}")
        print(f"     hit  {' / '.join(keys)}")
        if flag:
            hand = ", ".join(man[k] for k in flag)
            gates = [k + 1 for k in flag]
            print(f"     differs from hand reading at gate(s) {gates}"
                  f" (hand: {hand})")
    print(f"   Cells differing from the hand reading: {diff} of 25")
    print("\n4) Tables per chapter and the table the appendix card"
          " carries\n   (the last one):")
    for n in (29, 30, 31, 32):
        tb = md_tables(n)
        print(f"   Chapter {n}: {len(tb)} tables; card table header:")
        print("       " + " | ".join(tb[-1][0]))


if __name__ == "__main__":
    main()
