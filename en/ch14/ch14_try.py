"""Chapter 14, try it: (1) Brazil's resolution dates against a reference date,

Standard library only. Dates are from chapter 14 of the main book and its
Figure 14-1. The XHTML in (2) is a short mock chapter file.
"""

import datetime as dt
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")  # UTF-8 output with -I too

EVENTS = [
    ("2025-11-10", "Res. 519, 520 adopted (authorisation, business rules)"),
    ("2026-02-02", "Res. 519, 520 in force (519 art.28, 520 art.92)"),
    ("2026-04-30", "Res. 561 adopted (no virtual assets in eFX payments)"),
    ("2026-09-23", "Res. 589 adopted (ban date and scope changed)"),
    ("2026-10-01", "Res. 561 eFX part in force; res. 589 takes effect"),
    ("2026-10-30", "First ban date (replaced) / eFX registration due"),
    ("2026-11-06", "Ban on dealing with unauthorised providers (589)"),
]


def split(ref):
    ref = dt.date.fromisoformat(ref)
    for d, what in EVENTS:
        day = dt.date.fromisoformat(d)
        gap = (day - ref).days
        state = "past" if gap < 0 else ("today" if gap == 0 else f"{gap}d left")
        print(f"  {d}  {state:8s}  {what}")


# Same patterns as build_digitallab.table_rows (table -> rows -> cells)
def table_rows(xhtml):
    tbs = re.findall(r"<table.*?</table>", xhtml, re.S)
    out = []
    for tb in tbs:
        rows = [
            [
                re.sub(
                    r"\s+",
                    " ",
                    re.sub(r"<(?!/?(?:b|strong|i|em|sup|sub)\b)[^>]+>", "", c),
                ).strip()
                for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", r, re.S)
            ]
            for r in re.findall(r"<tr>(.*?)</tr>", tb, re.S)
        ]
        out.append(rows)
    return out


FAKE = """<html><body><h1>Chapter 14: Legal Routes</h1>
<table><tr><th>Country</th><th>Stage</th><th>Source status</th></tr>
<tr><td>Brazil: authorisation</td><td>In force 2026-02-02</td><td>primary</td></tr>
<tr><td>Mexico</td><td>In force</td><td><span class="x">primary in part</span></td></tr>
<tr><td>Colombia</td><td>Bill proposed</td><td>secondary</td></tr></table>
<p>Body text …</p>
<table><tr><th>Claim</th><th>Document</th></tr><tr><td>Brazil dates</td><td>Res. 519, 520</td></tr></table>
<table><tr><th>What was compared</th><th>What the evidence says</th><th>Yardstick</th></tr>
<tr><td>Legal routes in five countries</td><td><b>Fact table</b>; no test</td><td>Reference date 2026-10-08</td></tr></table>
<img src="images/fig_c14_brazil.png" alt="Figure 14-1. Brazil provider dates"/>
</body></html>"""


def main():
    for ref in ("2026-10-08", "2026-12-19"):
        print(f"[1] reference date {ref}")
        split(ref)
    a, b = dt.date(2026, 10, 30), dt.date(2026, 11, 6)
    print(f"  days by which res. 589 moved the ban date: {(b - a).days}")
    print(
        f"  res. 519/520, adoption to force: {(dt.date(2026, 2, 2) - dt.date(2025, 11, 10)).days} days"
    )
    print(
        f"  res. 561, adoption to eFX part in force: {(dt.date(2026, 10, 1) - dt.date(2026, 4, 30)).days} days"
    )

    print("\n[2] Reading tables from a mock chapter file (table_rows)")
    tbs = table_rows(FAKE)
    for i, t in enumerate(tbs):
        print(f"  table {i}: {len(t)} rows, header {t[0]}")
    led = tbs[-1]
    print(f"  ledger (last table) = table {len(tbs) - 1}: {led[1]}")
    print(f"  span tags removed, b tags kept: {tbs[0][2][2]!r}, {led[1][1]!r}")
    imgs = re.findall(
        r'<img[^>]*src="images/([^"]+)"[^>]*?(?:alt="([^"]*)")?[^>]*>', FAKE
    )
    print(f"  image: {imgs}")

    print("\n[3] Source status count (last cell of the country table)")
    cnt = {}
    for r in tbs[0][1:]:
        cnt[r[-1]] = cnt.get(r[-1], 0) + 1
    print("  " + ", ".join(f"{k}: {v} row(s)" for k, v in cnt.items()))


if __name__ == "__main__":
    main()
