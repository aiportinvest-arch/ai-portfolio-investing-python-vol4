"""21장 실제 자료: 계좌 화면의 실제 코드(정규식·표 추출)를 실제 EPUB 세 권에 돌린다.

21~23장에는 engine8 계산이 없다. 계좌 화면(⑥)은 build_digitallab.py 가 EPUB 의
표를 읽어 만든다. 그 파일을 import 하지 않고(맨 위의 경로·출력 설정을 피하려고)
소스에서 RX_US·RX_KR·table_rows 정의만 ast 로 꺼내 실행한다. EPUB 은 읽기만 한다.

환경 변수 DIGITAL_ROOT 에 book8_digital_asset 폴더를 지정한다. 사이트 코드
(book8_web)와 EPUB(upload/…)은 그 상위 폴더에서 찾는다. 아무것도 쓰지 않는다.
"""
import ast
import os
import re
import sys
import zipfile
from pathlib import Path

sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding="utf-8")
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV or not os.path.isdir(os.path.join(ROOT_ENV, "engine8")):
    print("원본 엔진이 없으면 out/ 의 출력을 읽으세요.")
    sys.exit(0)
TOP = Path(ROOT_ENV).resolve().parent
WEB = TOP / "book8_web"


def pick(src_path, names):
    """소스에서 이름이 names 인 대입문·함수 정의만 골라 실행한 이름공간."""
    tree = ast.parse(src_path.read_text(encoding="utf-8"))
    keep = []
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name in names:
            keep.append(node)
        elif isinstance(node, ast.Assign) and any(
                isinstance(t, ast.Name) and t.id in names for t in node.targets):
            keep.append(node)
    ns = {"re": re}
    code = compile(ast.Module(body=keep, type_ignores=[]), str(src_path), "exec")
    exec(code, ns)
    return ns, [(n.lineno, n.end_lineno) for n in keep]


site, lines = pick(WEB / "build_digitallab.py", {"RX_US", "RX_KR", "table_rows"})
print("build_digitallab.py 에서 꺼낸 정의의 줄:", lines)
# EPUB 파일 이름은 build_digital_site.py 의 EPUB 사전에서 읽는다
bds = (WEB / "build_digital_site.py").read_text(encoding="utf-8")
pat = r'"(en|ko|es)": UP / "([^"]+)" / "([^"]+\.epub)"'
names = {k: (a, b) for k, a, b in re.findall(pat, bds)}
RX_US, RX_KR, table_rows = site["RX_US"], site["RX_KR"], site["table_rows"]


def plain(s):
    return re.sub(r"<[^>]+>", "", s).strip()


def region(s):
    return "us" if RX_US.search(s) else "kr" if RX_KR.search(s) else "la"


def tables(lang, n):
    d, f = names[lang]
    z = zipfile.ZipFile(TOP / "upload" / d / f)
    return table_rows(z.read("OEBPS/%02d-00.xhtml" % n).decode("utf-8"))


for lang in ("ko", "en", "es"):
    tb = {n: tables(lang, n) for n in (21, 22, 23)}
    print(f"\n[{lang}] 표 수: 21장 {len(tb[21])}, 22장 {len(tb[22])}, 23장 {len(tb[23])}")
    for n, i in ((21, 0), (21, 1), (22, 0), (23, 0)):
        head = " | ".join(plain(c) for c in tb[n][i][0])
        print(f"  {n}장 tables[{i}]: {head[:48]}")
    cnt = {"us": 0, "kr": 0, "la": 0}
    for r in tb[21][1][1:]:
        g = region(plain(r[0]))
        cnt[g] += 1
        print(f"    {plain(r[0])} → {g}")
    print("  지역별 줄 수:", cnt)

# 사이트를 캡처할 때 저장한 화면 글자(figs/txt)와 대조: 칩마다 보인 제도 줄
here = Path(__file__).resolve().parent.parent / "figs" / "txt"
if here.is_dir():
    print("\n캡처한 화면 글자와 대조(한국어):")
    body = [plain(r[0]) for r in tables("ko", 21)[1][1:]]
    for k in ("all", "us", "kr", "la"):
        txt = (here / f"t6_{k}.txt").read_text(encoding="utf-8")
        seen = [s for s in body if s in txt]
        want = [s for s in body if k == "all" or region(s) == k]
        print(f"  칩 {k}: 화면 {len(seen)}줄, 정규식 {len(want)}줄, 일치 {seen == want}")
