"""Chapter 8, real data: read the classification regexes of the site build script without running it and
match them against the chapter-table rows (data-kind) of the three built index.html pages.

The build script is not imported (that would need other modules and e-book files); ast reads the
source and takes only the RX_NOTSHOWN and RX_FACTS patterns. No file is written.
Set DIGITAL_ROOT to the book8_digital_asset folder. Site source (book8_web) and build output
(digitallab/site) are found next to it; otherwise set DIGITAL_WEB and DIGITAL_SITE.
"""

import ast
import html
import os
import re
import sys
from collections import Counter

sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding="utf-8")
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV or not os.path.isdir(
    os.path.join(ROOT_ENV, "engine8")
):
    print(
        "DIGITAL_ROOT (the book8_digital_asset folder) is not set. Without the engine, read the saved output in out/."
    )
    sys.exit(0)
UP = os.path.dirname(os.path.abspath(ROOT_ENV))
WEB = os.environ.get("DIGITAL_WEB", os.path.join(UP, "book8_web"))
SITE = os.environ.get(
    "DIGITAL_SITE", os.path.join(UP, "digitallab", "site")
)
SRC = os.path.join(WEB, "build_digitallab.py")
if not (os.path.isfile(SRC) and os.path.isdir(SITE)):
    print(
        "Site source or build output not found. Read the saved output in out/."
    )
    sys.exit(0)

# 1) take the patterns from the source: RX = {"en": re.compile(r"...", re.I), ...}
tree = ast.parse(open(SRC, encoding="utf-8").read())
RX = {}
for node in tree.body:
    if isinstance(node, ast.Assign) and getattr(
        node.targets[0], "id", ""
    ) in (
        "RX_NOTSHOWN",
        "RX_FACTS",
    ):
        d = {}
        for k, v in zip(node.value.keys, node.value.values):
            pat = v.args[0].value
            flags = re.I if len(v.args) > 1 else 0
            d[k.value] = re.compile(pat, flags)
        RX[node.targets[0].id] = (d, node.lineno, node.end_lineno)
for nm, (d, a, b) in RX.items():
    print(f"{nm} (build_digitallab.py:{a}-{b})")
    for lg in ("ko", "en", "es"):
        print(
            f"  {lg}: {ascii(d[lg].pattern)}  flag {'I' if d[lg].flags & re.I else '-'}"
        )


def kind_of(lang, ev):
    """Same order as build_digitallab.py:168: notshown first, then facts, else verdict."""
    if RX["RX_NOTSHOWN"][0][lang].search(ev):
        return "notshown"
    if RX["RX_FACTS"][0][lang].search(ev):
        return "facts"
    return "verdict"


NS = "\uc785\uc99d \uc548 \ub428"  # Korean "not shown"


def strip(s):
    return re.sub(
        r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", s))
    ).strip()


# 2) read the chapter rows of the built index.html
rows = {}
for lg in ("ko", "en", "es"):
    s = open(
        os.path.join(SITE, lg, "index.html"), encoding="utf-8"
    ).read()
    secs = re.split(r'<section class="chap" id="c', s)[1:]
    out = []
    for sec in secs:
        n = int(re.match(r"(\d+)", sec).group(1))
        for kind, body in re.findall(
            r'<tr data-kind="(\w+)">(.*?)</tr>', sec, re.S
        ):
            tds = re.findall(r"<td>(.*?)</td>", body, re.S)
            out.append(
                (n, kind, strip(tds[1]) if len(tds) > 1 else "")
            )
    rows[lg] = out
    c = Counter(k for _, k, _ in out)
    same = sum(1 for _, k, ev in out if kind_of(lg, ev) == k)
    print(
        f"\n{lg}: {len(secs)} chapters, {len(out)} table rows: facts {c['facts']}, "
        f"notshown {c['notshown']}, verdict {c['verdict']} / rows that the patterns class the same: {same}"
    )

# 3) how the same row of the same chapter is classed in each language
print("\nRows classed differently (chapter, row: ko / en / es)")
by = {lg: {} for lg in rows}
for lg, out in rows.items():
    cnt = Counter()
    for n, k, ev in out:
        by[lg][(n, cnt[n])] = (k, ev)
        cnt[n] += 1
keys = sorted(set(by["ko"]) | set(by["en"]) | set(by["es"]))
diff = 0
for key in keys:
    ks = [
        by[lg].get(key, ("none", ""))[0]
        for lg in ("ko", "en", "es")
    ]
    if len(set(ks)) > 1:
        diff += 1
        ev = {
            lg: by[lg].get(key, ("", ""))[1][:46]
            for lg in ("ko", "en", "es")
        }
        print(f"  ch. {key[0]:2d} row {key[1]}: {' / '.join(ks)}")
        print(f"      en '{ev['en']}'")
        print(f"      es '{ev['es']}'")
print(f"Different rows: {diff} of {len(keys)} row positions")

# 3-1) rows left when 'Verdicts and findings' is pressed
print(
    "ko page, left under 'verdict': "
    + ", ".join(
        f"ch. {n}" for n, k, _ in rows["ko"] if k == "verdict"
    )
)
print(
    "en page, left under 'verdict': "
    + ", ".join(
        f"ch. {n}" for n, k, _ in rows["en"] if k == "verdict"
    )
)

# 4) the Korean notshown pattern has no anchor (^): the phrase sits mid-sentence
mid = [
    (n, ev)
    for n, k, ev in rows["ko"]
    if k == "notshown" and not ev.startswith(NS)
]
print(
    f"\nko notshown rows where the 'not shown' phrase is not at the start: {len(mid)} / e.g. chapter "
    f"{mid[0][0]}, row text ends in the phrase: {mid[0][1].endswith(NS)}"
)
for test in (
    NS,
    "18\uce78 \uc911 18\uce78\uc5d0\uc11c \uc7a3\ub300 \uc774\uc0c1 \ucc28\uc774 "
    + NS,
    "Not shown in 18 of 18 cells",
    "In 18 of 18 cells: not shown",
):
    lg = "ko" if re.search("[\uac00-\ud7a3]", test) else "en"
    print(f"  {lg} {ascii(test)} -> {kind_of(lg, test)}")
