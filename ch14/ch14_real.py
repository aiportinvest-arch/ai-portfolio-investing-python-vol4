"""14장 실제 자료: 사이트 빌드(build_digitallab.load)가 한국어 전자책에서 14장의 표·장부·그림을 어떻게 읽는지 본다.

환경 변수 DIGITAL_ROOT 에 book8_digital_asset 폴더를 지정한다. 사이트 빌드 폴더는 DIGITAL_WEB 으로 주고,
없으면 DIGITAL_ROOT 옆의 book8_web 을 쓴다. 읽기만 한다(빌드 함수 main 은 부르지 않는다).
"""

import datetime as dt
import os
import re
import sys

sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding="utf-8")
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV or not os.path.isdir(ROOT_ENV):
    print(
        "환경 변수 DIGITAL_ROOT(book8_digital_asset 폴더)가 없습니다. 원본 엔진이 없으면 out/ 의 출력을 읽으세요."
    )
    sys.exit(0)
WEB = os.environ.get("DIGITAL_WEB") or os.path.join(
    os.path.dirname(os.path.abspath(ROOT_ENV)), "book8_web"
)
if not os.path.isfile(os.path.join(WEB, "build_digitallab.py")):
    print(
        "사이트 빌드 폴더(book8_web)가 없습니다. 원본이 없으면 out/ 의 출력을 읽으세요."
    )
    sys.exit(0)
sys.path.insert(0, WEB)

import build_digitallab as BL  # noqa: E402

REF = dt.date(2026, 10, 8)  # 원래 책 14장의 기준일


def main():
    z, ch = BL.load("ko")
    c = ch[14]
    print(
        f"[1] {c['title']}: 표 {len(c['tables'])}개, 행 수 {[len(t) for t in c['tables']]}"
    )
    for i, t in enumerate(c["tables"]):
        print(f"    표 {i}: 열 {len(t[0])}개, 첫 열 '{t[0][0]}', 마지막 열 '{t[0][-1]}'")

    print("\n[2] 나라별 표(표 0): 행 이름 / 단계 / 출처 상태")
    rows = c["tables"][0][1:]
    for r in rows:
        print(
            f"    {BL.plain(r[0]):28s} | {BL.plain(r[2])[:34]:34s} | {BL.plain(r[5])[:30]}"
        )

    print(f"\n[3] 나라별 표에 적힌 날짜를 기준일 {REF} 앞뒤로 가르기")
    seen = {}
    for r in rows:
        for cell in r:
            for d in re.findall(r"\d{4}-\d{2}-\d{2}", BL.plain(cell)):
                seen.setdefault(d, set()).add(BL.plain(r[0]).split(" — ")[0])
    for d in sorted(seen):
        gap = (dt.date.fromisoformat(d) - REF).days
        print(
            f"    {d}  {'지남' if gap < 0 else f'{gap}일 남음':8s}  {', '.join(sorted(seen[d]))}"
        )
    print(
        f"    날짜 {len(seen)}개, 기준일 뒤 "
        f"{sum((dt.date.fromisoformat(d) - REF).days > 0 for d in seen)}개"
    )

    print("\n[4] 장부(마지막 표)와 부록 탭의 '보기' 분류")
    for r in c["ledger"][1:]:
        ev = BL.plain(r[1])
        kind = (
            "notshown"
            if BL.RX_NOTSHOWN["ko"].search(ev)
            else "facts" if BL.RX_FACTS["ko"].search(ev) else "verdict"
        )
        print(f"    {r}  -> data-kind={kind}")
    grp = [k for k, nums in BL.GROUPS if 14 in nums]
    print(f"    14장이 들어가는 부록 묶음: {grp} ({BL.TXT['ko']['ltabs'][grp[0]]})")

    print("\n[5] 그림: 빌드의 정규식이 alt(캡션)를 읽는가")
    s = z.read("OEBPS/14-00.xhtml").decode("utf-8")
    tags = re.findall(r"<img[^>]*>", s)
    for t in tags:
        print(f"    전자책의 img 태그: 속성 순서 {re.findall(r'(\w+)=', t)}")
    print(f"    load() 결과 imgs: {c['imgs']}  (alt 가 빈 문자열)")
    fixed = [
        (
            re.search(r'src="images/([^"]+)"', t).group(1),
            (re.search(r'alt="([^"]*)"', t) or [None, ""])[1],
        )
        for t in tags
    ]
    print(
        "    속성 순서와 무관하게 읽으면: "
        + ", ".join(f"({a}, '{b[:16]}…' {len(b)}자)" for a, b in fixed)
    )

    print("\n[6] 원고 원본(ko_src/14.md)의 나라별 표와 행 수 대조")
    md = open(
        os.path.join(ROOT_ENV, "writing", "ko_src", "14.md"), encoding="utf-8"
    ).read()
    mrows = [
        ln
        for ln in md.splitlines()
        if re.match(r"\| (브라질|멕시코|콜롬비아|칠레|페루)", ln) and ln.count("|") == 7
    ]  # 6열 표만
    print(
        f"    원고 행 {len(mrows)}개, 전자책 행 {len(rows)}개, 같은가 {len(mrows) == len(rows)}"
    )


if __name__ == "__main__":
    main()
