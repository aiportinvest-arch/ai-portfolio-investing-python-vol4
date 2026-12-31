"""30장 연습문제 풀이.

ch30_try.py 의 사슬 함수와 사이트의 나라 정규식으로 확인한다.
"""
import os
import re
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ch30_try as T  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")

# build_digitallab.py:189-190 을 그대로 옮김
RX_US = re.compile(r"United States|미국|Estados Unidos"
                   r"|401\(k\)|\bIRA\b")
RX_KR = re.compile(r"Korea|한국|Corea|퇴직|\bIRP\b|\bDC\b|연금저축")


def stop_and_chain(st):
    vals = [T.value(s) for s in st]
    return T.first_stop(st)[0], T.WORD[T.kleene_and(vals)]


def main():
    print("연습 1) 한국 시행령의 열거에 가상자산이 들어가 1관문이 열린다면")
    st = ["열림"] + T.M["한국 DC·IRP"][1:]
    print("  처음 멈춤 / 사슬:", *stop_and_chain(st))
    st2 = ["열림", "달림", "열림", "열림", "조사안함"]
    print("  국내 상장 현물 펀드까지 생긴다면:", *stop_and_chain(st2))

    print("\n연습 2) 미국 401(k)를 '모두 열림'으로: 바뀌어야 할 관문 수")
    st = T.M["미국 401(k)"]
    need = [T.GATES[i] for i, s in enumerate(st) if T.value(s) != "T"]
    print(f"  {len(need)}개: {need}")

    print("\n연습 3) 처음 멈춘 칸과 사슬 값이 다른 계좌(이름 없음 = 모름)")
    for acct, st in T.M.items():
        vals = [T.value(s, False) for s in st]
        first = next(v for v in vals if v != "T")
        chain = T.kleene_and(vals)
        if first != chain:
            a, b = T.WORD[first], T.WORD[chain]
            print(f"  {acct}: 처음 멈춘 칸 {a}, 사슬 {b}")

    print("\n연습 4) 원고 표에 줄이 더해지면 나라 칩이 어디로 보내나")
    rows = ("일본 — iDeCo", "홍콩 — MPF", "Korea — IRP",
            "미국 — 403(b)", "한국 — ISA")
    for row in rows:
        if RX_US.search(row):
            reg = "us"
        else:
            reg = "kr" if RX_KR.search(row) else "la"
        print(f"  {row:<14} -> {reg}")


if __name__ == "__main__":
    main()
