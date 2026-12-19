"""32장 연습문제 풀이: ch32_try.py 의 식과 줄로 확인한다(표준 라이브러리)."""
import os
import re
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ch32_try as T  # noqa: E402


def main():
    print("연습 1) 35장 줄의 뜻을 지키며 '입증 안 됨' 단추로 옮기는 말투")
    for ev in ("8개 비중 모두 기본 판정",
               "8개 비중 모두 잣대 이상 차이 입증 안 됨(기본 판정)",
               "기본 판정: 8개 비중 모두 입증 안 됨"):
        print(f"  {T.pad(ev, 46)} -> {T.kind(ev)}")

    print("\n연습 2) 넷째 종류를 두어 '참조'와 '기본 판정'을 따로 모으면")
    rx_other = re.compile(r"참조|기본 판정")
    out = {}
    for n, ev in T.ROWS:
        k = "other" if rx_other.search(ev) else T.kind(ev)
        out[k] = out.get(k, 0) + 1
    print("  합계:", out)

    print("\n연습 3) 판별 순서를 바꿔 facts 를 먼저 보면(4번 가상 문장)")
    for ev in ("5% 이상에서 변동성 더 높음, 5% 미만은 차이 입증 안 됨",
               "사실표이며 검정 없음, 표 아래 한 칸은 입증 안 됨"):
        k = "facts" if T.RX_FACTS.search(ev) else T.kind(ev)
        print(f"  {T.pad(ev, 50)} -> {k}")

    print("\n연습 4) 한국·동아시아 묶음(34~36장)에서 단추마다 남는 줄")
    korea = [(n, ev) for n, ev in T.ROWS if n >= 34]
    for f in ("verdict", "notshown", "facts"):
        left = [n for n, ev in korea if T.kind(ev) == f]
        print(f"  {f:<9} {len(left)}줄 {left}")


if __name__ == "__main__":
    main()
