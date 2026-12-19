"""14장 직접 해 볼 것: (1) 브라질 결의 날짜를 기준일 앞뒤로 가르기, (2) 장 파일의 '마지막 표 = 장부' 규칙 흉내.

표준 라이브러리만 쓴다. 날짜는 원래 책 14장 표와 그림 14-1(결의 원문 기준)에서 옮겨 적은 것이다(원래 책의 값).
(2)의 XHTML 은 설명용으로 만든 짧은 가짜 장 파일이다.
"""

import datetime as dt
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")  # python -I 로 돌려도 출력이 UTF-8 이 되게

EVENTS = [
    ("2025-11-10", "결의 519·520 의결(인가 절차, 영업 규칙)"),
    ("2026-02-02", "결의 519·520 시행(519 제28조, 520 제92조)"),
    ("2026-04-30", "결의 561 의결(eFX 결제에서 가상자산 사용 금지)"),
    ("2026-09-23", "결의 589 의결(금지일과 대상 변경)"),
    ("2026-10-01", "결의 561 eFX 조항 시행, 결의 589 효력"),
    ("2026-10-30", "결의 520 제91조의 처음 금지일(589로 대체) / eFX 서비스 등록 기한"),
    ("2026-11-06", "감독 대상 기관과 미인가 사업자 거래 금지(결의 589)"),
]


def split(ref):
    ref = dt.date.fromisoformat(ref)
    for d, what in EVENTS:
        day = dt.date.fromisoformat(d)
        gap = (day - ref).days
        state = "지남" if gap < 0 else ("오늘" if gap == 0 else f"{gap}일 남음")
        print(f"  {d}  {state:8s}  {what}")


# build_digitallab.table_rows 와 같은 정규식(표 -> 행 -> 칸, 굵게·기울임 따위 태그만 남김)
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


FAKE = """<html><body><h1>14장 다섯 나라의 합법적 경로</h1>
<table><tr><th>나라</th><th>단계</th><th>출처 상태</th></tr>
<tr><td>브라질 — 사업자 인가</td><td>2026-02-02 시행</td><td>1차</td></tr>
<tr><td>멕시코</td><td>시행 중</td><td><span class="x">일부 1차</span></td></tr>
<tr><td>콜롬비아</td><td>법안 제안</td><td>2차</td></tr></table>
<p>본문 …</p>
<table><tr><th>주장</th><th>문서</th></tr><tr><td>브라질 날짜</td><td>결의 519, 520</td></tr></table>
<table><tr><th>무엇을 비교했나</th><th>증거가 말하는 것</th><th>이 판정이 기대는 잣대</th></tr>
<tr><td>다섯 나라의 합법적 경로</td><td><b>사실표</b>, 검정 없음</td><td>기준일 2026-10-08</td></tr></table>
<img src="images/fig_c14_brazil.png" alt="그림 14-1. 브라질 사업자 날짜"/>
</body></html>"""


def main():
    for ref in ("2026-10-08", "2026-12-19"):
        print(f"[1] 기준일 {ref}")
        split(ref)
    a, b = dt.date(2026, 10, 30), dt.date(2026, 11, 6)
    print(f"  결의 589가 금지일을 늦춘 날수: {(b - a).days}")
    print(
        f"  결의 519·520 의결에서 시행까지: {(dt.date(2026, 2, 2) - dt.date(2025, 11, 10)).days}일"
    )
    print(
        f"  결의 561 의결에서 eFX 조항 시행까지: {(dt.date(2026, 10, 1) - dt.date(2026, 4, 30)).days}일"
    )

    print("\n[2] 가짜 장 파일에서 표 읽기(table_rows)")
    tbs = table_rows(FAKE)
    for i, t in enumerate(tbs):
        print(f"  표 {i}: {len(t)}행, 머리 {t[0]}")
    led = tbs[-1]
    print(f"  장부(마지막 표) = 표 {len(tbs) - 1}: {led[1]}")
    print(f"  span 태그는 지워지고 b 태그는 남는다: {tbs[0][2][2]!r}, {led[1][1]!r}")
    imgs = re.findall(
        r'<img[^>]*src="images/([^"]+)"[^>]*?(?:alt="([^"]*)")?[^>]*>', FAKE
    )
    print(f"  그림: {imgs}")

    print("\n[3] 출처 상태 세기(나라별 표의 마지막 칸)")
    cnt = {}
    for r in tbs[0][1:]:
        cnt[r[-1]] = cnt.get(r[-1], 0) + 1
    print("  " + ", ".join(f"{k} {v}줄" for k, v in cnt.items()))


if __name__ == "__main__":
    main()
