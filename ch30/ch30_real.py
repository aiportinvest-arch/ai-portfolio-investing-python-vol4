"""30장 실제 자료로 돌려 보기.

엔진 코드가 없는 장이라 원고와 사이트 빌드 코드를 읽기만 한다.

1) build_digitallab.py 에서 GROUPS·RX_US·RX_KR 대입문만 ast 로 꺼내 실행한다
   (모듈 전체는 실행하지 않음: 파일을 쓰는 main 이 있다).
2) 원고 21장 제도 표(둘째 표)에 RX_US·RX_KR 를 적용해
   ⑥ 탭 나라 칩의 갈래를 본다.
3) 30장 매트릭스 칸을 낱말 규칙으로 자동으로 줄여
   ch30_try.py 의 값과 맞대 본다.
4) 29~32장 원고의 표 수와, 부록 탭 카드가 싣는 '마지막 표'를 확인한다.
사용: DIGITAL_ROOT=<book8_digital_asset 폴더> python ch30_real.py
      (사이트 코드는 그 옆 book8_web 폴더에서 읽는다)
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
    """파이썬 파일에서 이름이 names 인 대입문만 골라 실행한다.

    실행한 이름공간(dict)을 돌려준다.
    """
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


def md_tables(path):
    """마크다운 표를 [머리줄, 줄...] 목록으로(구분줄 제외)."""
    out, cur = [], []
    for line in open(path, encoding="utf-8").read().splitlines():
        if line.startswith("|"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if not all(re.fullmatch(r":?-{3,}:?", c) for c in cells):
                cur.append(cells)
        elif cur:
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    return out


RULES = [("닫힘", "닫힘"), ("자산 선택 없음", "닫힘"), ("달림", "달림"),
         ("이름 없음", "이름없음"), ("못 찾음", "이름없음"),
         ("조사 안 함", "조사안함"),
         ("계산 안 함", "조사안함"), ("열림", "열림"), ("있음", "열림"),
         ("시나리오", "열림"), ("이연", "열림"), ("세액공제", "열림")]
MANUAL = {  # ch30_try.py 의 M 과 같은 값(손으로 줄임)
    "미국 401(k)": ["열림", "달림", "달림", "열림", "열림"],
    "미국 IRA": ["열림", "달림", "달림", "열림", "열림"],
    "한국 DC·IRP": ["이름없음", "달림", "이름없음", "열림", "조사안함"],
    "칠레 AFP, 멕시코 Afore":
        ["이름없음", "닫힘", "해당없음", "열림", "조사안함"],
    "브라질 폐쇄형": ["닫힘", "해당없음", "해당없음", "열림", "해당없음"]}


def auto(cell, left):
    if cell in ("—", "-", ""):
        return "해당없음", "—"
    if cell.startswith("같음"):
        return left, "같음(왼쪽)"
    for kw, st in RULES:
        if kw in cell:
            return st, kw
    return "?", "규칙 없음"


def main():
    ns = pick(WEB, {"GROUPS", "RX_US", "RX_KR"})
    print("1) 부록 탭의 장 묶음(build_digitallab.py:35-38):")
    for k, nums in ns["GROUPS"]:
        run = len(nums) > 1 and nums == list(range(nums[0], nums[-1] + 1))
        if run:
            lab = f"{nums[0]}–{nums[-1]}"
        else:
            lab = ", ".join(map(str, nums))
        print(f"   {k:<7} {lab}장")
    t21 = md_tables(os.path.join(KO, "21.md"))[1]
    print(f"\n2) 원고 21장 둘째 표(머리줄 '{t21[0][0]}',"
          f" 줄 {len(t21) - 1}개)의 나라 갈래:")
    cnt = {}
    for r in t21[1:]:
        s = r[0]
        if ns["RX_US"].search(s):
            reg = "us"
        else:
            reg = "kr" if ns["RX_KR"].search(s) else "la"
        cnt[reg] = cnt.get(reg, 0) + 1
        print(f"   {s:<18} -> {reg}")
    print("   칩별 줄 수:", cnt)
    mat = md_tables(os.path.join(KO, "30.md"))[0]
    head = mat[0][1:]
    print(f"\n3) 30장 매트릭스({len(mat) - 1}관문 x {len(head)}계좌)"
          "를 낱말 규칙으로 줄이기:")
    diff, prev = 0, None
    for j, acct in enumerate(head):
        states, keys = [], []
        for i in range(1, len(mat)):
            st, kw = auto(mat[i][j + 1], prev[i - 1] if prev else None)
            states.append(st)
            keys.append(kw)
        prev = states
        man = MANUAL[acct]
        flag = [k for k in range(5) if states[k] != man[k]]
        diff += len(flag)
        print(f"   {acct}")
        print(f"     자동 {'/'.join(states)}")
        print(f"     걸린 낱말 {'/'.join(keys)}")
        if flag:
            hand = "/".join(man[k] for k in flag)
            gates = [k + 1 for k in flag]
            print(f"     손으로 줄인 값과 다른 관문: {gates} (손: {hand})")
    print(f"   손으로 줄인 값과 다른 칸: {diff}개 / 25칸")
    print("\n4) 원고 표 수와 부록 탭 카드가 싣는 표(마지막 표):")
    for n in (29, 30, 31, 32):
        tb = md_tables(os.path.join(KO, f"{n}.md"))
        print(f"   {n}장: 표 {len(tb)}개, 카드의 표 머리줄:")
        print("       " + " | ".join(tb[-1][0]))


if __name__ == "__main__":
    main()
