"""8장 실제 자료: 사이트 빌드 스크립트(build_digitallab.py)의 분류 정규식을 실행하지 않고 읽어 와,
빌드된 세 언어 index.html 의 장 끝 표 줄(data-kind)과 맞춰 본다. 언어마다 분류가 어떻게 갈리는지 센다.

빌드 스크립트는 import 하지 않는다(import 하면 다른 모듈과 전자책 파일을 찾는다). ast 로 소스를 읽어
RX_NOTSHOWN, RX_FACTS 의 정규식 문자열만 꺼낸다. 아무 파일도 쓰지 않는다.
환경 변수 DIGITAL_ROOT 에 book8_digital_asset 폴더를 지정한다. 사이트 소스(book8_web)와 빌드 결과
(digitallab/site)는 그 옆 폴더로 찾고, 다르면 DIGITAL_WEB, DIGITAL_SITE 로 지정한다.
"""

import ast
import html
import os
import re
import sys
from collections import Counter

sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding="utf-8")
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV or not os.path.isdir(os.path.join(ROOT_ENV, "engine8")):
    print(
        "환경 변수 DIGITAL_ROOT(book8_digital_asset 폴더)가 없다. 원본 엔진이 없으면 out/ 의 출력을 읽으세요."
    )
    sys.exit(0)
UP = os.path.dirname(os.path.abspath(ROOT_ENV))
WEB = os.environ.get("DIGITAL_WEB", os.path.join(UP, "book8_web"))
SITE = os.environ.get("DIGITAL_SITE", os.path.join(UP, "digitallab", "site"))
SRC = os.path.join(WEB, "build_digitallab.py")
if not (os.path.isfile(SRC) and os.path.isdir(SITE)):
    print("사이트 소스나 빌드 결과가 없다. 원본 엔진이 없으면 out/ 의 출력을 읽으세요.")
    sys.exit(0)

# 1) 정규식을 소스에서 꺼낸다: RX = {"en": re.compile(r"...", re.I), ...}
tree = ast.parse(open(SRC, encoding="utf-8").read())
RX = {}
for node in tree.body:
    if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") in (
        "RX_NOTSHOWN",
        "RX_FACTS",
    ):
        d = {}
        for k, v in zip(node.value.keys, node.value.values):
            pat = v.args[0].value
            flags = re.I if len(v.args) > 1 else 0
            d[k.value] = re.compile(pat, flags)
        RX[node.targets[0].id] = (d, node.lineno, node.end_lineno)
for nm, (d, a, b) in RX.items():
    print(f"{nm} (build_digitallab.py:{a}-{b})")
    for lg in ("ko", "en", "es"):
        print(f"  {lg}: {d[lg].pattern!r}  플래그 {'I' if d[lg].flags & re.I else '-'}")


def kind_of(lang, ev):
    """build_digitallab.py:168 과 같은 순서: notshown 먼저, 그다음 facts, 나머지는 verdict."""
    if RX["RX_NOTSHOWN"][0][lang].search(ev):
        return "notshown"
    if RX["RX_FACTS"][0][lang].search(ev):
        return "facts"
    return "verdict"


def strip(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", s))).strip()


# 2) 빌드된 index.html 에서 장별 줄을 읽는다
rows = {}
for lg in ("ko", "en", "es"):
    s = open(os.path.join(SITE, lg, "index.html"), encoding="utf-8").read()
    secs = re.split(r'<section class="chap" id="c', s)[1:]
    out = []
    for sec in secs:
        n = int(re.match(r"(\d+)", sec).group(1))
        for kind, body in re.findall(r'<tr data-kind="(\w+)">(.*?)</tr>', sec, re.S):
            tds = re.findall(r"<td>(.*?)</td>", body, re.S)
            out.append((n, kind, strip(tds[1]) if len(tds) > 1 else ""))
    rows[lg] = out
    c = Counter(k for _, k, _ in out)
    same = sum(1 for _, k, ev in out if kind_of(lg, ev) == k)
    print(
        f"\n{lg}: 장 {len(secs)}개, 표 줄 {len(out)}개 — facts {c['facts']}, "
        f"notshown {c['notshown']}, verdict {c['verdict']} / 정규식으로 다시 가른 결과와 같은 줄 {same}"
    )

# 3) 같은 장의 같은 순번 줄이 언어마다 어떻게 분류되는가
print("\n언어마다 분류가 다른 줄(장, 순번: ko / en / es)")
by = {lg: {} for lg in rows}
for lg, out in rows.items():
    cnt = Counter()
    for n, k, ev in out:
        by[lg][(n, cnt[n])] = (k, ev)
        cnt[n] += 1
keys = sorted(set(by["ko"]) | set(by["en"]) | set(by["es"]))
diff = 0
for key in keys:
    ks = [by[lg].get(key, ("없음", ""))[0] for lg in ("ko", "en", "es")]
    if len(set(ks)) > 1:
        diff += 1
        ev = {lg: by[lg].get(key, ("", ""))[1][:46] for lg in ("ko", "en", "es")}
        print(f"  {key[0]:2d}장 {key[1]}번: {' / '.join(ks)}")
        print(f"      ko '{ev['ko']}'")
        print(f"      en '{ev['en']}'")
        print(f"      es '{ev['es']}'")
print(f"다른 줄 {diff}개 / 줄 번호 합집합 {len(keys)}개")

# 3-1) 한국어 '판정·발견' 단추를 누르면 남는 줄
print(
    "ko '판정·발견'에 남는 줄: "
    + ", ".join(f"{n}장" for n, k, _ in rows["ko"] if k == "verdict")
)
print(
    "en 'Verdicts' 에 남는 줄: "
    + ", ".join(f"{n}장" for n, k, _ in rows["en"] if k == "verdict")
)

# 4) 한국어 notshown 정규식에는 앵커(^)가 없다: 문장 가운데 '입증 안 됨'
mid = [
    (n, ev)
    for n, k, ev in rows["ko"]
    if k == "notshown" and not ev.startswith("입증 안 됨")
]
print(
    f"\nko notshown 가운데 '입증 안 됨'이 문장 첫머리가 아닌 줄: {len(mid)}개 / 예: {mid[0][0]}장 "
    f"'{mid[0][1][:40]}'"
)
for test in (
    "입증 안 됨",
    "18칸 중 18칸에서 잣대 이상 차이 입증 안 됨",
    "Not shown in 18 of 18 cells",
    "In 18 of 18 cells: not shown",
):
    lg = "ko" if re.search(r"[가-힣]", test) else "en"
    print(f"  {lg} '{test}' -> {kind_of(lg, test)}")
