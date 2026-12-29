"""Chapter 12, real data: read the chapter-end tables of the main
book's manuscript (writing/build_en), sort the rows with the site's
rule (verdict, not shown, facts) and count them by group. Also count
the source kinds in chapter 12's fact table. Read only.

The site reads the same tables from the EPUB (build_digitallab.py:
127-141, the last table of each chapter).
"""

import glob
import os
import re
import sys

sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding="utf-8")
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV or not os.path.isdir(
    os.path.join(ROOT_ENV, "writing", "build_en")
):
    print(
        "Without the original engine, read the saved output. (Set"
        " DIGITAL_ROOT to the book8_digital_asset folder.)"
    )
    sys.exit(0)
SRC = os.path.join(ROOT_ENV, "writing", "build_en")

# build_digitallab.py:35-38 and 99-101 (English), copied
GROUPS = [
    ("risk", [2, 3, 5, 15]),
    ("last", [16, 17, 19, 20]),
    ("rules", [4, 6, 7, 8, 9, 10]),
    ("latam", [11, 12, 13, 14, 23]),
    ("accts", [18, 21, 22, 24, 25]),
    ("spend", [26, 27, 28, 29]),
    ("law", [30, 31]),
    ("limits", [1, 32, 33]),
]
NOTSHOWN = r"^Not shown"
FACTS = r"no test|^Fact table|^Scenario|^Description|^Arithmetic|^Disclosure"
ENDS = ("What this comparison shows", "Verdict table")


def kind_of(ev, a=NOTSHOWN, b=FACTS):
    ev = ev.replace("*", "")
    if re.search(a, ev, re.I):
        return "notshown"
    if re.search(b, ev, re.I):
        return "facts"
    return "verdict"


def md_tables(n):
    """Tables of chapter n as (heading above, header row, body rows)."""
    path = glob.glob(os.path.join(SRC, "%02d_ch%02d.md" % (n, n)))[
        0
    ]
    out, heading, cur = [], "", []
    for line in open(path, encoding="utf-8").read().split("\n") + [
        ""
    ]:
        if line.startswith("#"):
            heading = line.lstrip("#").strip()
        if line.startswith("|"):
            cur.append(
                [
                    c.strip()
                    for c in line.strip().strip("|").split("|")
                ]
            )
            continue
        if cur:
            out.append((heading, cur[0], cur[2:]))
            cur = []
    return out


def check_site_code():
    """If the site code is next to the data, compare the copied rules."""
    p = os.path.join(
        os.path.dirname(os.path.abspath(ROOT_ENV)),
        "book8_web",
        "build_digitallab.py",
    )
    if not os.path.isfile(p):
        print("  site code not found; comparison skipped")
        return
    s = open(p, encoding="utf-8").read()
    ok1 = '"en": re.compile(r"%s", re.I)' % NOTSHOWN in s
    ok2 = '"en": re.compile(r"%s", re.I)' % FACTS in s
    ok3 = '("latam", [11, 12, 13, 14, 23])' in s
    print(
        f"  build_digitallab.py: not shown {ok1}, facts {ok2}, groups {ok3}"
    )


def main():
    print("Copied rules against the site code")
    check_site_code()
    cells = {
        n: [r[1] for r in md_tables(n)[-1][2]] for n in range(1, 34)
    }
    kinds = {n: [kind_of(e) for e in v] for n, v in cells.items()}
    print("Chapter-end (last) table: heading and row types")
    for n in range(1, 34):
        head, _, body = md_tables(n)[-1]
        mark = "" if head in ENDS else "  <- unexpected heading"
        print(
            f"  Ch {n:>2}: '{head}', rows {len(body)}:"
            f" {' '.join(kinds[n])}{mark}"
        )
    print(
        "Rows by group (verdict / not shown / facts) and cards left empty"
    )
    for g, nums in GROUPS:
        c = {
            k: sum(kinds[x].count(k) for x in nums)
            for k in ("verdict", "notshown", "facts")
        }
        empty = [x for x in nums if "verdict" not in kinds[x]]
        print(
            f"  {g:<7} {c['verdict']:>2} / {c['notshown']:>2} /"
            f" {c['facts']:>2}   empty {len(empty)}/{len(nums)} {empty}"
        )
    tot = {
        k: sum(v.count(k) for v in kinds.values())
        for k in ("verdict", "notshown", "facts")
    }
    print(
        f"  All {sum(tot.values())} rows: verdict {tot['verdict']},"
        f" not shown {tot['notshown']}, facts {tot['facts']}"
    )
    print("Rows typed 'verdict' (anything no pattern catches)")
    for n in range(1, 34):
        for e, k in zip(cells[n], kinds[n]):
            if k == "verdict":
                short = e if len(e) <= 56 else e[:53] + "..."
                print(f"  Ch {n:>2}: {short}")

    print("Chapter 12 fact table: source kind of each item")
    tabs = md_tables(12)
    fact = [
        t
        for t in tabs
        if t[1][:3] == ["Item", "What the sources say", "Status"]
    ][0]
    cnt = {}
    for r in fact[2]:
        st = r[2]
        k = (
            "primary"
            if st.startswith("primary")
            else (
                "secondary"
                if st.startswith("secondary")
                else "not confirmed"
            )
        )
        cnt[k] = cnt.get(k, 0) + 1
        print(f"  {k:<13} {r[0]}")
    print("  Total:", ", ".join(f"{k} {v}" for k, v in cnt.items()))
    src = [t for t in tabs if t[1][:2] == ["Claim", "Document"]][0]
    print(
        f"Chapter 12 source table: {len(src[2])} rows, read on"
        f" {sorted({r[3][:10] for r in src[2]})}"
    )


def sens():
    """Count again with altered rules (the site is not changed)."""
    ev = {
        n: [r[1] for r in md_tables(n)[-1][2]] for n in range(1, 34)
    }
    loose = "no test|fact table|scenario|description|arithmetic|disclosure"
    variants = [
        ("current rules", NOTSHOWN, FACTS),
        ("'not shown' anywhere", "not shown", FACTS),
        ("facts words anywhere", NOTSHOWN, loose),
        (
            "without '^Description'",
            NOTSHOWN,
            FACTS.replace("|^Description", ""),
        ),
    ]
    print(
        "Altered rules (verdict / not shown / facts, empty cards)"
    )
    for name, a, b in variants:
        ks = {
            n: [kind_of(e, a, b) for e in v] for n, v in ev.items()
        }
        c = [
            sum(v.count(k) for v in ks.values())
            for k in ("verdict", "notshown", "facts")
        ]
        empty = sum(1 for v in ks.values() if "verdict" not in v)
        print(
            f"  {name:<24} {c[0]:>2} / {c[1]:>2} / {c[2]:>2}   empty {empty}/33"
        )


if __name__ == "__main__":
    main()
    sens()
