"""12장 직접 해 볼 것: 사실표의 날짜 세기, 보도된 조사 오차 다시 계산, 부록 탭 묶음 규칙.

표준 라이브러리만 쓴다. 날짜와 조사 수치는 원래 책 12장 사실표에 적힌 값을 그대로 옮겼다.
비트코인법 시행일은 표에 '2021년 9월'로만 있어 1일로 두었다(가정).
"""

import datetime as dt
import math
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")

BASE = dt.date(2026, 10, 8)  # 원래 책의 기준일
EVENTS = [
    (dt.date(2021, 9, 1), "비트코인법 시행(2021년 9월, 일자는 1일로 둠)"),
    (dt.date(2025, 1, 29), "2025년 개정 통과(55 대 2)"),
    (dt.date(2025, 2, 26), "IMF 확대신용 승인(40개월)"),
    (dt.date(2026, 10, 1), "2·3차 점검 완료"),
]


def add_months(d, m):
    y, mo = divmod(d.month - 1 + m, 12)
    return dt.date(d.year + y, mo + 1, d.day)


def months_between(a, b):
    """a 에서 b 까지 다 채운 달 수."""
    m = (b.year - a.year) * 12 + (b.month - a.month)
    return m - (1 if b.day < a.day else 0)


print("1) 사실표의 날짜를 기준일 " + BASE.isoformat() + " 로 센다")
for d, what in EVENTS:
    print(f"  {d}  {what:<34} 기준일까지 {(BASE - d).days:>5}일")
eff0 = EVENTS[2][0]
eff1 = add_months(eff0, 40)
done = months_between(eff0, BASE)
print(f"  확대신용 끝(승인 + 40개월): {eff1}, 지난 달 {done}개, 남은 달 {40 - done}개")
print(f"  개정 통과에서 IMF 승인까지 {(eff0 - EVENTS[1][0]).days}일")

print("2) 보도된 조사: 사용 8.1%, 표본 1,266명, 오차 2.75%포인트")
n = 1266
for p, why in ((0.081, "보도된 사용률"), (0.5, "가장 보수적인 50%")):
    moe = 1.96 * math.sqrt(p * (1 - p) / n)
    print(f"  p={p:.1%} ({why}) 로 계산한 95% 오차: ±{moe * 100:.2f}%p")
lo, hi = 0.081 - 0.0275, 0.081 + 0.0275
print(f"  보도된 ±2.75%p 를 그대로 붙이면 {lo:.1%} ~ {hi:.1%}")
for prev in (0.257, 0.21, 0.12, 0.075):
    d = 0.081 - prev
    se = math.sqrt(0.081 * 0.919 / n + prev * (1 - prev) / n)
    print(
        f"  8.1% 와 {prev:.1%} 의 차이 {d * 100:+.1f}%p, 같은 표본 크기라면 표준오차"
        f" {se * 100:.2f}%p"
    )

print("3) 부록 탭의 장 묶음 규칙(build_digitallab.py:35-38, 145-147 를 옮김)")
GROUPS = [
    ("risk", [2, 3, 5, 15]),
    ("last", [16, 17, 19, 20]),
    ("rules", [4, 6, 7, 8, 9, 10]),
    ("latam", [11, 12, 13, 14, 23]),
    ("accts", [18, 21, 22, 24, 25]),
    ("spend", [26, 27, 28, 29]),
    ("law", [30, 31]),
    ("limits", [1, 32, 33]),
    ("korea", [34, 35, 36]),
]


def nr(nums):
    if nums == list(range(nums[0], nums[-1] + 1)) and len(nums) > 1:
        return str(nums[0]) + "–" + str(nums[-1])
    return ", ".join(str(x) for x in nums)


for lang in ("ko", "en"):
    ch = set(range(1, 37)) if lang == "ko" else set(range(1, 34))
    groups = [(k, [x for x in nums if x in ch]) for k, nums in GROUPS]
    groups = [
        (k, nums) for k, nums in groups if nums and (k != "korea" or lang == "ko")
    ]
    print(f"  {lang}: " + " | ".join(k + " " + nr(v) for k, v in groups))
all_n = sorted(x for _, v in GROUPS for x in v)
print(
    f"  묶음에 든 장 {len(all_n)}개, 빠진 장 {sorted(set(range(1, 37)) - set(all_n))}"
)

print(
    "4) 장 끝 표의 둘째 칸으로 줄 종류를 가르는 규칙(build_digitallab.py:99-101 의"
    " 한국어 정규식)"
)
RX_NOTSHOWN = re.compile(r"입증 안 됨")
RX_FACTS = re.compile(r"검정 없음|사실표|시나리오|서술")
SAMPLES = [
    "사실표, 검정 없음",
    "15칸 모두 잣대 이상 차이 입증 안 됨",
    "공식 환율 아래의 시나리오 결과, 검정 없음",
    "8개 비중 모두 기본 판정",
    "33.1과 33.2 참조",
    "사실표에서 입증 안 됨으로 바뀐 줄(가상의 문장)",
]
for s in SAMPLES:
    kind = (
        "notshown"
        if RX_NOTSHOWN.search(s)
        else "facts" if RX_FACTS.search(s) else "verdict"
    )
    print(f"  {kind:<8}  {s}")
