"""Chapter 8 sensitivity: change the anchor of the Korean 'not shown' pattern and the handling of the

'primary verdict' wording; reads the built index.html only, like ch08_real.py. The site is not changed.
"""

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
SITE = os.environ.get(
    "DIGITAL_SITE",
    os.path.join(
        os.path.dirname(os.path.abspath(ROOT_ENV)),
        "digitallab",
        "site",
    ),
)


NS = "\uc785\uc99d \uc548 \ub428"  # Korean "not shown"


def strip(s):
    return re.sub(
        r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", s))
    ).strip()


def read_rows(lang):
    s = open(
        os.path.join(SITE, lang, "index.html"), encoding="utf-8"
    ).read()
    out = []
    for sec in re.split(r'<section class="chap" id="c', s)[1:]:
        n = int(re.match(r"(\d+)", sec).group(1))
        for kind, body in re.findall(
            r'<tr data-kind="(\w+)">(.*?)</tr>', sec, re.S
        ):
            tds = re.findall(r"<td>(.*?)</td>", body, re.S)
            out.append(
                (n, kind, strip(tds[1]) if len(tds) > 1 else "")
            )
    return out


rows = read_rows("ko")
en_text, seen = {}, Counter()
for n, _, ev in read_rows("en"):
    en_text[(n, seen[n])] = ev
    seen[n] += 1
FACTS = re.compile(
    "\uac80\uc815 \uc5c6\uc74c|\uc0ac\uc2e4\ud45c|\uc2dc\ub098\ub9ac\uc624|\uc11c\uc220"
)
CASES = [
    ("as built (no anchor)", NS),
    ("^phrase (start only)", "^" + NS),
    ("phrase$ (end only)", NS + "$"),
    (
        "as built + 'primary' phrase",
        NS + "|\uae30\ubcf8 \ud310\uc815",
    ),
]
print(
    "46 rows of the ko page              facts  notshown  verdict  chapters classed verdict"
)
for label, pat in CASES:
    rx = re.compile(pat)
    ks = [
        (
            n,
            (
                "notshown"
                if rx.search(ev)
                else "facts" if FACTS.search(ev) else "verdict"
            ),
        )
        for n, _, ev in rows
    ]
    c = Counter(k for _, k in ks)
    vs = ",".join(str(n) for n, k in ks if k == "verdict")
    print(
        f"{label:30s} {c['facts']:5d} {c['notshown']:8d} {c['verdict']:8d}   {vs}"
    )

print(
    "\nRows the end anchor loses (the sentence does not end in the phrase); English text of the row"
)
pos = Counter()
for n, k, ev in rows:
    i = pos[n]
    pos[n] += 1
    if k == "notshown" and not ev.endswith(NS):
        print(f"  ch. {n:2d} \u2026{en_text[(n, i)][-48:]}")

print(
    "\nSpanish 'description' pattern: ^Solo descripci and ^Descripci"
)
es = read_rows("es")
for pat in (r"^Solo descripci", r"^Solo descripci|^Descripci"):
    rx = re.compile(pat, re.I)
    print(
        f"  {pat:30s} rows matched: {sum(1 for _, _, ev in es if rx.search(ev))}"
    )
