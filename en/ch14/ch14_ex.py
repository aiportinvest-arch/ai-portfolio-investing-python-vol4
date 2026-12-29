"""Chapter 14 exercise check (standard library). Patterns as in the build."""

import datetime as dt
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")

print("[Ex.1] Dates past and still ahead on 2026-11-01")
ev = {
    "2026-10-01": "eFX part in force, 589 takes effect",
    "2026-10-30": "first ban date (replaced)",
    "2026-11-06": "ban on unauthorised providers",
}
R = dt.date(2026, 11, 1)
for d, w in ev.items():
    g = (dt.date.fromisoformat(d) - R).days
    print(f"  {d} {w}: {'past' if g < 0 else f'{g}d left'}")

print("\n[Ex.2] Without res. 589, how long in force on 2026-11-01?")
print(
    f"  first date 2026-10-30: {(R - dt.date(2026, 10, 30)).days} days in force "
    f"(under 589: {(dt.date(2026, 11, 6) - R).days} days left)"
)

print("\n[Ex.3] Read src and alt whatever the attribute order")
SITE = r'<img[^>]*src="images/([^"]+)"[^>]*?(?:alt="([^"]*)")?[^>]*>'
for tag in (
    '<img alt="Fig 1" src="images/a.png"/>',
    '<img src="images/a.png" alt="Fig 1"/>',
    '<img src="images/a.png"/>',
):
    m = re.search(SITE, tag)
    fx = (
        re.search(r'src="images/([^"]+)"', tag).group(1),
        (re.search(r'alt="([^"]*)"', tag) or [None, ""])[1],
    )
    print(f"  {tag}\n    build {m.groups()}  fixed {fx}")

print("\n[Ex.4] The appendix 'Show' classes (English patterns)")
NOT = re.compile(r"^Not shown", re.I)
FREE = re.compile(r"not shown", re.I)  # the same without ^
FACT = re.compile(
    r"no test|^Fact table|^Scenario|^Description|^Arithmetic|^Disclosure",
    re.I,
)


def kind(pattern, s):
    if pattern.search(s):
        return "notshown"
    return "facts" if FACT.search(s) else "verdict"


print("  with ^    without ^  sentence")
for s in (
    "Fact table; no test",
    "Not shown beyond the yardstick in 4 of 4",
    "Description only (ten pairs): volatility persisted, "
    "performance did not",
    "Higher in the second half for ether–stocks; not shown beyond "
    "the yardstick in the other 3",
    "Higher volatility at 4 of 8 weights (5% and above); not shown "
    "beyond the yardstick below 5%",
):
    print(f"  {kind(NOT, s):8s}  {kind(FREE, s):9s}  {s}")
