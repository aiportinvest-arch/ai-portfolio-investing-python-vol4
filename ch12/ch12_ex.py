"""12장 연습문제 풀이 확인(표준 라이브러리만)."""

import datetime as dt
import math
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")

print("문제 1  확대신용(2025-02-26 승인, 40개월)이 2027-06-30 에 몇 달 지났나")
a, b = dt.date(2025, 2, 26), dt.date(2027, 6, 30)
m = (b.year - a.year) * 12 + (b.month - a.month) - (1 if b.day < a.day else 0)
print(f"  {m}개월 지남, {40 - m}개월 남음")

print("문제 2  p=50% 에서 95% 오차를 ±2%p 로 줄이려면 표본이 몇 명이어야 하나")
n = math.ceil((1.96 * 0.5 / 0.02) ** 2)
print(f"  n = {n}명, 1,266명의 {n / 1266:.2f}배")
print(
    "  n=1266 에서 p=8.1% 의 99% 오차:"
    f" ±{2.576 * math.sqrt(0.081 * 0.919 / 1266) * 100:.2f}%p"
)


def nr(nums):
    if nums == list(range(nums[0], nums[-1] + 1)) and len(nums) > 1:
        return str(nums[0]) + "–" + str(nums[-1])
    return ", ".join(str(x) for x in nums)


print("문제 3  nr 의 출력")
for nums in ([11, 12, 13, 14, 23], [11, 12, 13, 14], [30, 31], [33], [12, 11]):
    print(f"  {nums} -> '{nr(nums)}'")

print("문제 4  '기본 판정' 을 입증 안 됨 쪽에 넣으면")
old = re.compile(r"입증 안 됨")
new = re.compile(r"입증 안 됨|기본 판정")
facts = re.compile(r"검정 없음|사실표|시나리오|서술")
rows = {
    35: ["사실표이며 검정 없음", "8개 비중 모두 기본 판정"],
    34: ["사실표이며 검정 없음"],
    36: ["사실표이며 검정 없음", "4개 통화 모두 기본 판정"],
}
for name, rx in (("현재", old), ("바꾼 뒤", new)):
    ks = {
        k: [
            "notshown" if rx.search(e) else "facts" if facts.search(e) else "verdict"
            for e in v
        ]
        for k, v in rows.items()
    }
    vis = [k for k, v in ks.items() if "verdict" in v]
    print(f"  {name}: {ks} -> '판정·발견' 보기에서 줄이 보이는 장 {sorted(vis)}")
