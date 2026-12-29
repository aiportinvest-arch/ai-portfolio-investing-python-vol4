"""Chapter 12 exercise check (standard library only)."""

import datetime as dt
import math
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")

print("Ex 1  programme (2025-02-26, 40 months) on 2027-06-30")
a, b = dt.date(2025, 2, 26), dt.date(2027, 6, 30)
m = (
    (b.year - a.year) * 12
    + (b.month - a.month)
    - (1 if b.day < a.day else 0)
)
print(f"  {m} months gone, {40 - m} months left")

print("Ex 2  sample for a 95% margin of ±2 pp at p=50%")
n = math.ceil((1.96 * 0.5 / 0.02) ** 2)
print(f"  n = {n}, {n / 1266:.2f} times 1,266")
print(
    "  99% margin at n=1266, p=8.1%:"
    f" ±{2.576 * math.sqrt(0.081 * 0.919 / 1266) * 100:.2f} pp"
)


def nr(nums):
    if nums == list(range(nums[0], nums[-1] + 1)) and len(nums) > 1:
        return str(nums[0]) + "–" + str(nums[-1])
    return ", ".join(str(x) for x in nums)


print("Ex 3  output of nr")
for nums in (
    [11, 12, 13, 14, 23],
    [11, 12, 13, 14],
    [30, 31],
    [33],
    [12, 11],
):
    print(f"  {nums} -> '{nr(nums)}'")

print("Ex 4  RX_NOTSHOWN without the ^ anchor")
old = re.compile(r"^Not shown", re.I)
new = re.compile(r"not shown", re.I)
facts = re.compile(
    r"no test|^Fact table|^Scenario|^Description", re.I
)
# first words of the second cell in the four risk-group chapters
NS = "Not shown beyond the yardstick"
rows = {
    2: [NS, NS],
    3: [
        "More than twice its weight; not shown at the smaller ones"
    ],
    5: [NS],
    15: [
        NS,
        "Higher for ether; not shown in 3",
        "Higher volatility; not shown",
    ],
}
for name, rx in (("now", old), ("changed", new)):
    ks = {
        k: [
            (
                "notshown"
                if rx.search(e)
                else "facts" if facts.search(e) else "verdict"
            )
            for e in v
        ]
        for k, v in rows.items()
    }
    vis = [k for k, v in ks.items() if "verdict" in v]
    print(
        f"  {name}: chapters with rows left in the verdict view {sorted(vis)}"
    )
