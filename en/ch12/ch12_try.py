"""Chapter 12, try it: count the dates in the fact table, recompute a
reported survey margin, apply the appendix tab's grouping rule.

Standard library only. Dates and survey figures are those in the fact
table of chapter 12 of the main book. The bitcoin law's start is only
"September 2021" there, so day 1 is assumed.
"""

import datetime as dt
import math
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")

BASE = dt.date(2026, 10, 8)  # reference date used here
EVENTS = [
    (dt.date(2021, 9, 1), "Bitcoin law in force (Sep 2021)"),
    (dt.date(2025, 1, 29), "2025 amendment passed (55 to 2)"),
    (dt.date(2025, 2, 26), "IMF programme approved (40 months)"),
    (dt.date(2026, 10, 1), "2nd and 3rd reviews completed"),
]


def add_months(d, m):
    y, mo = divmod(d.month - 1 + m, 12)
    return dt.date(d.year + y, mo + 1, d.day)


def months_between(a, b):
    """Whole months completed from a to b."""
    m = (b.year - a.year) * 12 + (b.month - a.month)
    return m - (1 if b.day < a.day else 0)


print("1) Fact-table dates counted to " + BASE.isoformat())
for d, what in EVENTS:
    print(f"  {d}  {what:<34} {(BASE - d).days:>5} days ago")
eff0 = EVENTS[2][0]
eff1 = add_months(eff0, 40)
done = months_between(eff0, BASE)
print(
    f"  Programme end (approval + 40 months): {eff1}, {done} months"
    f" gone, {40 - done} left"
)
print(
    f"  Amendment to IMF approval: {(eff0 - EVENTS[1][0]).days} days"
)

print(
    "2) Reported survey: 8.1% use, sample 1,266, margin 2.75 points"
)
n = 1266
for p, why in ((0.081, "reported use"), (0.5, "most cautious 50%")):
    moe = 1.96 * math.sqrt(p * (1 - p) / n)
    print(f"  95% margin at p={p:.1%} ({why}): ±{moe * 100:.2f} pp")
lo, hi = 0.081 - 0.0275, 0.081 + 0.0275
print(f"  Reported ±2.75 pp applied as is: {lo:.1%} to {hi:.1%}")
for prev in (0.257, 0.21, 0.12, 0.075):
    d = 0.081 - prev
    se = math.sqrt(0.081 * 0.919 / n + prev * (1 - prev) / n)
    print(
        f"  8.1% vs {prev:.1%}: gap {d * 100:+.1f} pp, standard error at"
        f" equal sample size {se * 100:.2f} pp"
    )

print("3) Chapter groups of the appendix tab (build_digitallab.py)")
# The site list has a ninth group (chapters 34-36); the English page
# drops it.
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


def nr(nums):
    if nums == list(range(nums[0], nums[-1] + 1)) and len(nums) > 1:
        return str(nums[0]) + "–" + str(nums[-1])
    return ", ".join(str(x) for x in nums)


for k, v in GROUPS:
    print(f"  {k:<7} Chapter {nr(v)}")
all_n = sorted(x for _, v in GROUPS for x in v)
print(
    f"  chapters in groups: {len(all_n)}, missing:"
    f" {sorted(set(range(1, 34)) - set(all_n))}"
)

print("4) Row type from the second cell of the chapter-end table")
RX_NOTSHOWN = re.compile(r"^Not shown", re.I)
RX_FACTS = re.compile(
    r"no test|^Fact table|^Scenario|^Description|^Arithmetic"
    r"|^Disclosure",
    re.I,
)
SAMPLES = [
    "Fact table; no test",
    "Not shown beyond the yardstick in all 15 cells",
    "Scenario results under the official rate; no test",
    "Higher for ether–stocks; not shown beyond the yardstick in 3",
    "See 33.1 and 33.2",
    "Not shown; fact table (made-up sentence)",
]
for s in SAMPLES:
    kind = (
        "notshown"
        if RX_NOTSHOWN.search(s)
        else "facts" if RX_FACTS.search(s) else "verdict"
    )
    print(f"  {kind:<8}  {s}")
