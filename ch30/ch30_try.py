"""30장 직접 해 볼 것: 다섯 관문의 사슬.

원래 책 30.1절 매트릭스를 상태 낱말로 줄였다.

칸을 낱말 하나로 줄이는 일은 이 판의 해석이다.
1) 계좌마다 처음 멈추는 관문(순서대로 읽기)과 사슬 전체 값(세 값 논리의 AND).
2) 가정 '닫힌 목록에서 이름 없음 = 닫힘'을 '이름 없음 = 모름'으로 바꿔 본다.
3) 버린 대안(관문마다 '열려 있을 가능성'을 곱함)이 고른 숫자에 따라 흔들리는 폭.
"""
import itertools

GATES = ["1. 법과 규제", "2. 계획 메뉴·금융회사", "3. 상품과 수탁",
         "4. 세금과 인출", "5. 비용과 위험"]
# 상태: 열림 / 닫힘 / 이름없음 / 달림 / 조사안함
#       해당없음(앞에서 멈춰 '—'로 둔 칸)
M = {
    "미국 401(k)": ["열림", "달림", "달림", "열림", "열림"],
    "미국 IRA": ["열림", "달림", "달림", "열림", "열림"],
    "한국 DC·IRP": ["이름없음", "달림", "이름없음", "열림", "조사안함"],
    "칠레·멕시코": ["이름없음", "닫힘", "해당없음", "열림", "조사안함"],
    "브라질 폐쇄형": ["닫힘", "해당없음", "해당없음", "열림", "해당없음"],
}
WORD = {"T": "열림", "F": "닫힘", "U": "모름"}


def value(state, name_missing_closed=True):
    """상태 낱말 -> 세 값(T 열림, F 닫힘, U 모름)."""
    if state == "열림":
        return "T"
    if state == "닫힘":
        return "F"
    if state == "이름없음":
        return "F" if name_missing_closed else "U"
    return "U"                        # 달림, 조사안함, 해당없음


def kleene_and(vals):
    """닫힘이 하나라도 있으면 F, 아니면 모름이 있으면 U, 모두 열림이면 T."""
    if "F" in vals:
        return "F"
    return "U" if "U" in vals else "T"


def pad(s, n):
    """한글을 두 칸으로 세어 폭 n 에 맞춘다."""
    w = sum(2 if ord(c) > 0x2E80 else 1 for c in s)
    return s + " " * max(n - w, 0)


def first_stop(states, name_missing_closed=True):
    for g, s in zip(GATES, states):
        if value(s, name_missing_closed) != "T":
            return g, s
    return None, None


def main():
    for closed in (True, False):
        if closed:
            print("원래 책의 가정: 닫힌 목록의 '이름 없음' = 닫힘")
        else:
            print("바꾼 가정: '이름 없음' = 모름")
        for acct, st in M.items():
            vals = [value(s, closed) for s in st]
            g, s = first_stop(st, closed)
            tf, n_open = "".join(vals), vals.count("T")
            chain = WORD[kleene_and(vals)]
            print(f"  {pad(acct, 13)} {tf}  열림 {n_open}/5, 사슬 {chain}")
            print(f"      처음 멈춤: {g} ({s})")
        ok = [a for a, st in M.items()
              if kleene_and([value(s, closed) for s in st]) == "T"]
        print("  다섯 관문이 모두 열린 계좌:", ", ".join(ok) if ok else "없음")
        print()
    print("미국 IRA 의 1관문을 '막는 근거를 못 찾음 = 모름'으로 읽으면:")
    st = ["조사안함"] + M["미국 IRA"][1:]
    chain = WORD[kleene_and([value(s) for s in st])]
    print("  처음 멈춤:", first_stop(st)[0], "/ 사슬:", chain)
    print()
    print("버린 대안: 관문마다 '열려 있을 가능성'을 곱하면")
    print("  (401(k), 1·4·5관문은 1)")
    print(f"  2관문 0.5, 3관문 0.5 -> 사슬 {1 * 0.5 * 0.5 * 1 * 1:.2f}")
    grid = [0.3, 0.5, 0.7, 0.9]
    pairs = itertools.product(grid, grid)
    prods = sorted(set(round(a * b, 3) for a, b in pairs))
    lo, hi = prods[0], prods[-1]
    print(f"  2·3관문을 {grid} 에서 고르면")
    print(f"  사슬은 {lo:.2f}~{hi:.2f}, {len(prods)}가지")
    print(f"  같은 본문을 읽고도 고른 숫자에 따라 {hi / lo:.1f}배 달라진다")


if __name__ == "__main__":
    main()
