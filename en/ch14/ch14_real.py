"""Chapter 14, real data: how build_digitallab.load reads chapter 14.

Set DIGITAL_ROOT to book8_digital_asset. The site build folder is DIGITAL_WEB,
or book8_web next to DIGITAL_ROOT. Read only (main is not called).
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

REF = dt.date(2026, 10, 8)  # reference date of chapter 14


def main():
    z, ch = BL.load("en")
    c = ch[14]
    print(
        f"[1] {c['title']}: {len(c['tables'])} tables, rows {[len(t) for t in c['tables']]}"
    )
    for i, t in enumerate(c["tables"]):
        print(f"    table {i}: {len(t[0])} cols, first '{t[0][0]}', last '{t[0][-1]}'")

    print("\n[2] Country table (table 0): row / stage / source status")
    rows = c["tables"][0][1:]
    for r in rows:
        print(
            f"    {BL.plain(r[0])[:30]:30s} | {BL.plain(r[2])[:16]:16s} | {BL.plain(r[5])[:16]}"
        )

    print(f"\n[3] Dates in the country table, before/after {REF}")
    seen = {}
    for r in rows:
        for cell in r:
            for d in re.findall(r"\d{4}-\d{2}-\d{2}", BL.plain(cell)):
                seen.setdefault(d, set()).add(BL.plain(r[0]).split(" — ")[0])
    for d in sorted(seen):
        gap = (dt.date.fromisoformat(d) - REF).days
        print(
            f"    {d}  {'past' if gap < 0 else f'{gap}d left':8s}  {', '.join(sorted(seen[d]))}"
        )
    print(
        f"    {len(seen)} dates, after the reference date: "
        f"{sum((dt.date.fromisoformat(d) - REF).days > 0 for d in seen)}"
    )

    print("\n[4] Ledger (last table) and the appendix 'Show' class")
    for r in c["ledger"][1:]:
        ev = BL.plain(r[1])
        kind = (
            "notshown"
            if BL.RX_NOTSHOWN["en"].search(ev)
            else "facts" if BL.RX_FACTS["en"].search(ev) else "verdict"
        )
        print(f"    {r}  -> data-kind={kind}")
    grp = [k for k, nums in BL.GROUPS if 14 in nums]
    print(f"    appendix group holding chapter 14: {grp} ({BL.TXT['en']['ltabs'][grp[0]]})")

    print("\n[5] Figures: does the build's pattern read alt (the caption)?")
    s = z.read("OEBPS/14-00.xhtml").decode("utf-8")
    tags = re.findall(r"<img[^>]*>", s)
    for t in tags:
        print(f"    img tag in the e-book: attribute order {re.findall(r'(\w+)=', t)}")
    print(f"    load() result imgs: {c['imgs']}  (alt is an empty string)")
    fixed = [
        (
            re.search(r'src="images/([^"]+)"', t).group(1),
            (re.search(r'alt="([^"]*)"', t) or [None, ""])[1],
        )
        for t in tags
    ]
    print(
        "    read independently of attribute order: "
        + ", ".join(f"({a}, '{b[:16]}…' {len(b)} chars)" for a, b in fixed)
    )

    print("\n[6] Row count against the manuscript (build_en/14_ch14.md)")
    md = open(
        os.path.join(ROOT_ENV, "writing", "build_en", "14_ch14.md"), encoding="utf-8"
    ).read()
    mrows = [
        ln
        for ln in md.splitlines()
        if re.match(r"\| (Brazil|Mexico|Colombia|Chile|Peru)", ln) and ln.count("|") == 7
    ]  # six-column table only
    print(
        f"    manuscript {len(mrows)}, e-book {len(rows)}, same {len(mrows) == len(rows)}"
    )


if __name__ == "__main__":
    main()
