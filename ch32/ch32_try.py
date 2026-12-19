"""32장 직접 해 볼 것: 부록 탭의 줄 분류 정규식을 21~36장 장 끝 표에 돌린다.

build_digitallab.py:99-100 의 한국어 식을 그대로 옮겼다. 줄 글은 원래 책
21~36장 장 끝 표의 '증거가 말하는 것' 칸에서 앞부분만 옮겼다.
판별 순서는 build_digitallab.py:168 과 같다(입증 안 됨 -> 사실 -> 나머지 판정).
표준 라이브러리만 쓴다.
"""
import re

RX_NOTSHOWN = re.compile(r"입증 안 됨")
RX_FACTS = re.compile(r"검정 없음|사실표|시나리오|서술")
ROWS = [
    (21, "지도와 산수이며 검정 없음"), (22, "사실표이며 검정 없음"),
    (23, "사실표이며 검정 없음"), (24, "시나리오 결과이며 검정 없음"),
    (25, "시나리오 결과이며 검정 없음"), (26, "시나리오 결과이며 검정 없음"),
    (27, "시나리오 결과이며 검정 없음"), (28, "민감도이며 검정 없음"),
    (29, "스트레스 서술이며 검정과 확률 없음"), (30, "매트릭스이며 검정 없음"),
    (31, "산수이며 검정 없음"), (32, "지도이며 검정 없음"),
    (33, "33.1과 33.2 참조"), (34, "사실표이며 검정 없음"),
    (35, "사실표이며 검정 없음"), (35, "8개 비중 모두 기본 판정"),
    (36, "사실표이며 검정 없음"), (36, "4개 통화 모두 기본 판정"),
]


def kind(ev, ns=RX_NOTSHOWN, fa=RX_FACTS, default="verdict"):
    if ns.search(ev):
        return "notshown"
    return "facts" if fa.search(ev) else default


def pad(s, n):
    """한글을 두 칸으로 세어 폭 n 에 맞춘다."""
    w = sum(2 if ord(c) > 0x2E80 else 1 for c in s)
    return s + " " * max(n - w, 0)


def count(kinds):
    out = {}
    for k in kinds:
        out[k] = out.get(k, 0) + 1
    return out


def main():
    print("1) 사이트의 식 그대로")
    kinds = []
    for n, ev in ROWS:
        k = kind(ev)
        kinds.append(k)
        mark = "  <- 판정·발견 단추에 보임" if k == "verdict" else ""
        print(f"  {n}장 {pad(ev, 34)} -> {k}{mark}")
    print("  합계:", count(kinds))
    ev29 = ROWS[8][1]
    print("  29장: '검정 없음' 일치", bool(re.search("검정 없음", ev29)),
          "/ '서술' 일치", bool(re.search("서술", ev29)))

    print("\n2) 기본값을 verdict 대신 facts 로 두면")
    print("  합계:", count(kind(ev, default="facts") for _, ev in ROWS))

    print("\n3) 영어 식처럼 첫머리(^)에 묶으면")
    ns2 = re.compile("^(?:" + RX_NOTSHOWN.pattern + ")")
    fa2 = re.compile("^(?:" + RX_FACTS.pattern + ")")
    print("  합계:", count(kind(ev, ns2, fa2) for _, ev in ROWS))

    print("\n4) 한 줄에 발견과 '입증 안 됨'이 함께 있으면(가상 문장)")
    for ev in ("5% 이상에서 변동성 더 높음, 5% 미만은 차이 입증 안 됨",
               "차이 입증 안 됨, 다만 5% 이상에서 변동성 더 높음",
               "사실표이며 검정 없음, 표 아래 한 칸은 입증 안 됨"):
        print(f"  {pad(ev, 50)} -> {kind(ev)}")


if __name__ == "__main__":
    main()
