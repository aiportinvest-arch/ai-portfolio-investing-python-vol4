"""32장 실제 자료로 돌려 보기.

부록 탭이 장 끝 표의 줄을 세 종류로 가르는 정규식을 원고 1~36장 전체에 돌린다.
1) build_digitallab.py 에서 RX_NOTSHOWN·RX_FACTS·GROUPS 대입문만 ast 로 꺼낸다
   (모듈 전체는 실행하지 않음: 파일을 쓰는 main 이 있다).
2) 장마다 마지막 표(카드에 실리는 표)의 '증거' 칸에 한국어 식을 적용한다.
3) 묶음별로 세 단추(판정·발견, 입증 안 됨, 사실·시나리오·서술)에
   남는 줄 수를 센다.
4) 기본값 verdict 로 떨어진 줄을 모두 보이고, 영어 식처럼 첫머리(^)에
   묶으면 무엇이 바뀌는지 본다.
원고는 마크다운(ko_src)이라 화면이 읽는 EPUB 과 글자 차이가 있을 수 있다
(1~19장의 일부 칸은 {{count...}} 자리 표시이며 EPUB 에서 숫자로 채워진다).
사용: DIGITAL_ROOT=<book8_digital_asset 폴더> python ch32_real.py
"""
import ast
import os
import re
import sys
sys.stdout.reconfigure(encoding="utf-8")

sys.dont_write_bytecode = True
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
KO = os.path.join(ROOT_ENV or "", "writing", "ko_src")
if not ROOT_ENV or not os.path.isdir(KO):
    print("원본 엔진이 없으면 out/ 의 출력을 읽으세요(DIGITAL_ROOT 미지정).")
    sys.exit(0)
WEB = os.path.join(os.path.dirname(os.path.abspath(ROOT_ENV)), "book8_web",
                   "build_digitallab.py")


def pick(path, names):
    """파이썬 파일에서 이름이 names 인 대입문만 골라 실행한 이름공간."""
    tree = ast.parse(open(path, encoding="utf-8").read())
    body = [ast.Import(names=[ast.alias(name="re")])]
    for node in tree.body:
        if not isinstance(node, ast.Assign):
            continue
        tg = [t.id for t in node.targets if isinstance(t, ast.Name)]
        if any(t in names for t in tg):
            body.append(node)
    mod = ast.fix_missing_locations(ast.Module(body=body, type_ignores=[]))
    ns = {}
    exec(compile(mod, path, "exec"), ns)
    return ns


def last_table(path):
    """마지막 마크다운 표(머리줄 포함). 굵게·링크 표시는 걷어 낸다."""
    tabs, cur = [], []
    for line in open(path, encoding="utf-8").read().splitlines():
        if line.startswith("|"):
            safe = re.sub(r"\{\{[^}]*\}\}",   # 자리 표시 안의 '|' 는 칸 경계가 아니다
                          lambda m: m.group(0).replace("|", "\0"), line)
            cells = [c.strip().replace("\0", "|")
                     for c in safe.strip().strip("|").split("|")]
            if not all(re.fullmatch(r":?-{3,}:?", c) for c in cells):
                cells = [re.sub(r"\*\*|\*|`", "", c) for c in cells]
                cells = [re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", c)
                         for c in cells]
                cur.append(cells)
        elif cur:
            tabs.append(cur)
            cur = []
    if cur:
        tabs.append(cur)
    return tabs[-1] if tabs else []


def kind(ev, ns_rx, fa_rx):
    """build_digitallab.py:168 과 같은 순서.

    notshown, facts, 나머지는 verdict.
    """
    if ns_rx.search(ev):
        return "notshown"
    return "facts" if fa_rx.search(ev) else "verdict"


def main():
    ns = pick(WEB, {"RX_NOTSHOWN", "RX_FACTS", "GROUPS"})
    NS, FA = ns["RX_NOTSHOWN"]["ko"], ns["RX_FACTS"]["ko"]
    print("한국어 식(build_digitallab.py:99-100):")
    print("  notshown:", NS.pattern)
    print("  facts   :", FA.pattern)
    rows = {}
    for n in range(1, 37):
        tb = last_table(os.path.join(KO, f"{n:02d}.md"))
        rows[n] = [(r[0], r[1] if len(r) > 1 else "") for r in tb[1:]]
    print("\n1) 묶음별 줄 수(판정·발견 / 입증 안 됨 / 사실·시나리오·서술)")
    tot = {"verdict": 0, "notshown": 0, "facts": 0}
    for k, nums in ns["GROUPS"]:
        c = {"verdict": 0, "notshown": 0, "facts": 0}
        per = []
        for n in nums:
            kinds = [kind(ev, NS, FA) for _, ev in rows[n]]
            for x in kinds:
                c[x] += 1
            per.append(f"{n}:{len(kinds)}")
        for x in c:
            tot[x] += c[x]
        v, s, f = c["verdict"], c["notshown"], c["facts"]
        print(f"  {k:<7} {v:>3} {s:>3} {f:>3}"
              f"   (장:줄 {' '.join(per)})")
    v, s, f = tot["verdict"], tot["notshown"], tot["facts"]
    print(f"  합계    {v:>3} {s:>3} {f:>3}")

    print("\n2) 26~36장 각 줄의 분류(증거 칸 앞 22자)")
    for n in range(26, 37):
        for first, ev in rows[n]:
            print(f"  {n}장 {kind(ev, NS, FA):<8} {ev[:22]}")

    print("\n3) 1~36장에서 verdict(판정·발견)로 분류된 줄 전부")
    print("   (증거 칸 앞 30자)")
    for n in range(1, 37):
        for first, ev in rows[n]:
            if kind(ev, NS, FA) == "verdict":
                print(f"  {n:>2}장 {ev[:30]}")
    print("\n   '입증 안 됨'이 문장 가운데 있는 줄(첫머리가 아님):")
    for n in range(1, 37):
        for first, ev in rows[n]:
            m = NS.search(ev)
            if m and m.start() > 0:
                print(f"  {n:>2}장 [{m.start()}자째] {ev[:36]}")
                if ev[36:]:
                    print(f"        ...{ev[36:72]}")

    print("\n4) 한국어 식을 영어 식처럼 첫머리(^)에 묶으면 바뀌는 줄")
    NS2 = re.compile("^(?:" + NS.pattern + ")")
    FA2 = re.compile("^(?:" + FA.pattern + ")")
    moved = 0
    for n in range(1, 37):
        for first, ev in rows[n]:
            a, b = kind(ev, NS, FA), kind(ev, NS2, FA2)
            if a != b:
                moved += 1
                print(f"  {n}장 {a} -> {b} | {ev[:22]}")
    print(f"  바뀐 줄: {moved}개")


if __name__ == "__main__":
    main()
