"""8장 민감도: 한국어 '입증 안 됨' 정규식의 앵커와 '기본 판정' 처리를 바꾸면 46줄의 분류가 어떻게 바뀌는가.

ch08_real.py 와 같은 방법으로 빌드된 index.html 을 읽기만 한다. 사이트는 고치지 않는다.
"""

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
SITE = os.environ.get(
    "DIGITAL_SITE",
    os.path.join(os.path.dirname(os.path.abspath(ROOT_ENV)), "digitallab", "site"),
)


def strip(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", s))).strip()


def read_rows(lang):
    s = open(os.path.join(SITE, lang, "index.html"), encoding="utf-8").read()
    out = []
    for sec in re.split(r'<section class="chap" id="c', s)[1:]:
        n = int(re.match(r"(\d+)", sec).group(1))
        for kind, body in re.findall(r'<tr data-kind="(\w+)">(.*?)</tr>', sec, re.S):
            tds = re.findall(r"<td>(.*?)</td>", body, re.S)
            out.append((n, kind, strip(tds[1]) if len(tds) > 1 else ""))
    return out


rows = read_rows("ko")
FACTS = re.compile(r"검정 없음|사실표|시나리오|서술")
CASES = [
    ("지금(입증 안 됨, 앵커 없음)", r"입증 안 됨"),
    ("^입증 안 됨(첫머리만)", r"^입증 안 됨"),
    ("입증 안 됨$(끝만)", r"입증 안 됨$"),
    ("지금 + '기본 판정'도 notshown", r"입증 안 됨|기본 판정"),
]
print("한국어 46줄의 분류                     facts  notshown  verdict  verdict 로 간 장")
for label, pat in CASES:
    rx = re.compile(pat)
    ks = [
        (n, "notshown" if rx.search(ev) else "facts" if FACTS.search(ev) else "verdict")
        for n, _, ev in rows
    ]
    c = Counter(k for _, k in ks)
    vs = ",".join(str(n) for n, k in ks if k == "verdict")
    print(f"{label:30s} {c['facts']:5d} {c['notshown']:8d} {c['verdict']:8d}   {vs}")

print("\n끝 앵커에서 notshown 을 잃는 줄(문장 끝이 '입증 안 됨'이 아닌 줄)")
for n, k, ev in rows:
    if k == "notshown" and not ev.endswith("입증 안 됨"):
        print(f"  {n:2d}장 …{ev[-34:]}")

print("\n스페인어 '서술' 정규식: ^Solo descripci 와 ^Descripci")
es = read_rows("es")
for pat in (r"^Solo descripci", r"^Solo descripci|^Descripci"):
    rx = re.compile(pat, re.I)
    print(f"  {pat:30s} 걸리는 줄 {sum(1 for _, _, ev in es if rx.search(ev))}개")
