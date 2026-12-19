"""22장 연습문제 풀이 확인(표준 라이브러리). withdraw_rmd_one 은 ch22_try.py 의 것과 같다."""
import runpy
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
import contextlib, os  # noqa: E401
with open(os.devnull, "w", encoding="utf-8") as _n, contextlib.redirect_stdout(_n):          # ch22_try 의 출력은 숨기고 함수만 가져온다
    T = runpy.run_path(str(Path(__file__).with_name("ch22_try.py")))
ULT, one = T["ULT"], T["withdraw_rmd_one"]

# 1. 73세, 전년말 잔액 500,000달러
print(f"1) RMD = 500,000 / {ULT[73]} = {500000 / ULT[73]:,.2f}달러")
# 2. 그 금액을 놓쳤을 때
m = 500000 / ULT[73]
print(f"2) 소비세 25% = {0.25 * m:,.2f}달러, 2년 안에 바로잡으면 10% = {0.10 * m:,.2f}달러")
# 3. RMD 비율이 처음 5% 를 넘는 나이
age = next(a for a in sorted(ULT) if 1 / ULT[a] > 0.05)
print(f"3) {age}세(제수 {ULT[age]}, {1 / ULT[age]:.2%})")
# 4. 세금 0 이면 RMD 가 총자산을 바꾸지 않는가: 규칙 없음은 RMD 나이를 200 으로
for tau in (0.0, 0.22):
    a1, s1, *_ = one(80.0, 0.005, 3.2, tau, rmd_age=73)
    a0, s0, *_ = one(80.0, 0.005, 3.2, tau, rmd_age=200)
    print(f"4) 세율 {tau:.0%}: 규칙 있음 {a1 + s1:.2f}, 규칙 없음 {a0 + s0:.2f}, 차이 {a1 + s1 - a0 - s0:+.2f}")
