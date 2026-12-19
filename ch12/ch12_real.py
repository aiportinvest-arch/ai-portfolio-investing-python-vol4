"""12장 실제 자료: 원래 책 한국어 원고(writing/ko_src/NN.md)의 장 끝 표를 읽어,
사이트 부록 탭과 같은 규칙으로 줄 종류(판정·입증 안 됨·사실)를 가르고 묶음별로 센다.
12장 사실표의 출처 종류(1차·2차·확인 못 함)도 센다. 파일은 읽기만 한다.

사이트는 EPUB 에서 표를 읽는다(build_digitallab.py:127-141, 표 가운데 마지막 것).
여기서는 같은 원고의 마크다운을 읽으므로, {{...}} 자리표시는 숫자가 채워지기 전 상태다.
"""

import os
import re
import sys

sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding="utf-8")
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV or not os.path.isdir(os.path.join(ROOT_ENV, "writing", "ko_src")):
    print(
        "원본 엔진이 없으면 out/ 의 출력을 읽으세요. (DIGITAL_ROOT ="
        " book8_digital_asset 폴더)"
    )
    sys.exit(0)
SRC = os.path.join(ROOT_ENV, "writing", "ko_src")

# build_digitallab.py:35-38, 99-101 (한국어) 를 옮김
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
RX_NOTSHOWN = re.compile(r"입증 안 됨")
RX_FACTS = re.compile(r"검정 없음|사실표|시나리오|서술")


def kind_of(ev):
    if RX_NOTSHOWN.search(ev):
        return "notshown"
    if RX_FACTS.search(ev):
        return "facts"
    return "verdict"


def md_tables(text):
    """마크다운 표를 (바로 앞 제목, 머리 줄, 본문 줄들) 로 돌려준다."""
    text = re.sub(r"\{\{[^}]*\}\}", "N", text)  # 자리표시 안의 | 가 칸을 나누지 않게
    out, heading, cur = [], "", []
    for line in text.split("\n") + [""]:
        if line.startswith("#"):
            heading = line.lstrip("#").strip()
        if line.startswith("|"):
            cur.append([c.strip() for c in line.strip().strip("|").split("|")])
            continue
        if cur:
            out.append((heading, cur[0], cur[2:]))
            cur = []
    return out


def check_site_code():
    """사이트 코드가 같은 폴더 묶음에 있으면, 옮긴 정규식·묶음이 그대로인지 글자로 대조한다."""
    p = os.path.join(
        os.path.dirname(os.path.abspath(ROOT_ENV)), "book8_web", "build_digitallab.py"
    )
    if not os.path.isfile(p):
        print("  사이트 코드가 없어 대조를 건너뜀")
        return
    s = open(p, encoding="utf-8").read()
    ok1 = '"ko": re.compile(r"입증 안 됨")' in s
    ok2 = '"ko": re.compile(r"검정 없음|사실표|시나리오|서술")' in s
    ok3 = '("latam", [11, 12, 13, 14, 23])' in s and '("korea", [34, 35, 36])' in s
    print(f"  build_digitallab.py 대조: 입증 안 됨 {ok1}, 사실 {ok2}, 묶음 {ok3}")


def main():
    print("사이트 코드와 옮긴 규칙 대조")
    check_site_code()
    kinds = {}
    print("장 끝 표(마지막 표)의 제목과 줄 종류")
    for n in range(1, 37):
        tabs = md_tables(
            open(os.path.join(SRC, "%02d.md" % n), encoding="utf-8").read()
        )
        head, hdr, body = tabs[-1]
        ks = [kind_of(r[1] if len(r) > 1 else "") for r in body]
        kinds[n] = ks
        mark = "" if head == "이 비교가 보여 주는 것" else "  <- 제목이 다름"
        print(
            f"  {n:>2}장 표 {len(tabs)}개, 마지막 표 '{head}', 줄 {len(body)}:"
            f" {' '.join(ks)}{mark}"
        )
    print("묶음별 줄 수(판정 / 입증 안 됨 / 사실)와 '판정·발견' 보기에서 빈 카드")
    for g, nums in GROUPS:
        c = {
            k: sum(kinds[x].count(k) for x in nums)
            for k in ("verdict", "notshown", "facts")
        }
        empty = [x for x in nums if "verdict" not in kinds[x]]
        print(
            f"  {g:<7} {str(nums):<22} {c['verdict']:>2} / {c['notshown']:>2} /"
            f" {c['facts']:>2}   빈 카드 {len(empty)}/{len(nums)} {empty}"
        )
    tot = {
        k: sum(v.count(k) for v in kinds.values())
        for k in ("verdict", "notshown", "facts")
    }
    print(
        f"  전체 줄 {sum(tot.values())}: 판정 {tot['verdict']}, 입증 안 됨"
        f" {tot['notshown']},"
        f" 사실 {tot['facts']}"
    )
    print("'판정'으로 분류된 줄의 둘째 칸(정규식에 걸리지 않으면 모두 판정이 된다)")
    for n in range(1, 37):
        tabs = md_tables(
            open(os.path.join(SRC, "%02d.md" % n), encoding="utf-8").read()
        )
        for r in tabs[-1][2]:
            if kind_of(r[1]) == "verdict":
                print(f"  {n:>2}장: {r[1]}")

    print("12장 사실표: 항목별 출처 종류")
    tabs = md_tables(open(os.path.join(SRC, "12.md"), encoding="utf-8").read())
    fact = [t for t in tabs if t[1][:3] == ["항목", "출처들이 말하는 것", "상태"]][0]
    cnt = {}
    for r in fact[2]:
        st = r[2]
        k = (
            "1차"
            if st.startswith("1차")
            else "2차" if st.startswith("2차") else "확인 못 함"
        )
        cnt[k] = cnt.get(k, 0) + 1
        print(f"  {k:<6} {r[0]}")
    print("  합계:", ", ".join(f"{k} {v}" for k, v in cnt.items()))
    src = [t for t in tabs if t[1][:2] == ["주장", "문서"]][0]
    print(
        f"12장 출처표: {len(src[2])}줄, 읽은 날 = {sorted({r[3][:10] for r in src[2]})}"
    )


def sens():
    """분류 규칙을 바꿔 세어 본다(사이트는 바꾸지 않는다)."""
    ev = {}
    for n in range(1, 37):
        tabs = md_tables(
            open(os.path.join(SRC, "%02d.md" % n), encoding="utf-8").read()
        )
        ev[n] = [r[1] for r in tabs[-1][2]]
    variants = [
        ("현재 규칙", r"입증 안 됨", r"검정 없음|사실표|시나리오|서술"),
        (
            "'기본 판정'도 입증 안 됨",
            r"입증 안 됨|기본 판정",
            r"검정 없음|사실표|시나리오|서술",
        ),
        (
            "영어판처럼 문장 첫머리만(^)",
            r"^입증 안 됨",
            r"^사실표|^시나리오|^서술|검정 없음",
        ),
        ("'서술' 빼기", r"입증 안 됨", r"검정 없음|사실표|시나리오"),
    ]
    print(
        "분류 규칙을 바꿔 세기(판정 / 입증 안 됨 / 사실, 판정·발견 보기에서 빈 카드 수)"
    )
    for name, a, b in variants:
        ra, rb = re.compile(a), re.compile(b)
        ks = {
            n: [
                "notshown" if ra.search(e) else "facts" if rb.search(e) else "verdict"
                for e in v
            ]
            for n, v in ev.items()
        }
        c = [
            sum(v.count(k) for v in ks.values())
            for k in ("verdict", "notshown", "facts")
        ]
        empty = sum(1 for v in ks.values() if "verdict" not in v)
        print(f"  {name:<24} {c[0]:>2} / {c[1]:>2} / {c[2]:>2}   빈 카드 {empty}/36")


if __name__ == "__main__":
    main()
    sens()
