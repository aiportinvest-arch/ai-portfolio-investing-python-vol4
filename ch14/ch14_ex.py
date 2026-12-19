"""14장 연습문제 풀이 확인(표준 라이브러리만). 정규식은 build_digitallab.py 의 것을 옮겨 적었다."""

import datetime as dt
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")

print("[문제 1] 기준일 2026-11-01 에 지난 날짜와 남은 날짜")
ev = {
    "2026-10-01": "eFX 조항 시행·589 효력",
    "2026-10-30": "처음 금지일(대체됨)",
    "2026-11-06": "미인가 사업자 거래 금지",
}
R = dt.date(2026, 11, 1)
for d, w in ev.items():
    g = (dt.date.fromisoformat(d) - R).days
    print(f"  {d} {w}: {'지남' if g < 0 else f'{g}일 남음'}")

print("\n[문제 2] 결의 589 가 없었다면 2026-11-01 에 금지는 시행된 지 며칠이 지났나")
print(
    f"  처음 금지일 2026-10-30 기준: 시행 뒤 {(R - dt.date(2026, 10, 30)).days}일 지남(589 아래에서는 아직 "
    f"{(dt.date(2026, 11, 6) - R).days}일 남음)"
)

print("\n[문제 3] 속성 순서와 무관하게 src 와 alt 를 읽기")
SITE = r'<img[^>]*src="images/([^"]+)"[^>]*?(?:alt="([^"]*)")?[^>]*>'
for tag in (
    '<img alt="그림 1" src="images/a.png"/>',
    '<img src="images/a.png" alt="그림 1"/>',
    '<img src="images/a.png"/>',
):
    m = re.search(SITE, tag)
    fx = (
        re.search(r'src="images/([^"]+)"', tag).group(1),
        (re.search(r'alt="([^"]*)"', tag) or [None, ""])[1],
    )
    print(f"  {tag:42s} 빌드 정규식 {m.groups()}  고친 읽기 {fx}")

print("\n[문제 4] 부록 탭 '보기' 분류(한국어 정규식)")
NOT = re.compile(r"입증 안 됨")
FACT = re.compile(r"검정 없음|사실표|시나리오|서술")
for ev_ in (
    "사실표, 검정 없음",
    "4칸 모두 잣대 이상 차이 입증 안 됨",
    "서술만(열 쌍): 변동성은 이어졌고 성과는 이어지지 않음",
    "이더–주식은 후반에 더 높음, 나머지 3쌍은 잣대 이상 차이 입증 안 됨",
    "8개 비중 가운데 4개(5% 이상)에서 변동성 더 높음, 5% 미만은 잣대 이상 차이 입증 안 됨",
):
    kind = "notshown" if NOT.search(ev_) else "facts" if FACT.search(ev_) else "verdict"
    print(f"  {kind:8s} <- {ev_}")
