"""21장 연습문제 풀이 확인(표준 라이브러리)."""
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")

# 1. 저축 때 32%, 인출 때 22%: 세전 100, 두 배
print("1) 전통형", round(100 * 2 * (1 - 0.22), 1), "로스형", round(100 * (1 - 0.32) * 2, 1))

# 2. 세후 4.5%, 인출 세율 25%
print("2) 총인출률", f"{0.045 / (1 - 0.25):.2%}")

# 3. 정규식이 국가 이름 앞부분만 보게 고치기
RX_US = re.compile(r"United States|미국|Estados Unidos|401\(k\)|\bIRA\b")
RX_KR = re.compile(r"Korea|한국|Corea|퇴직|\bIRP\b|\bDC\b|연금저축")
old = lambda s: "us" if RX_US.search(s) else "kr" if RX_KR.search(s) else "la"
CTRY = {"Washington DC": "us", "미국": "us", "United States": "us", "Estados Unidos": "us", "한국": "kr", "Korea": "kr", "Corea": "kr"}


def new(s):
    head = s.split("—")[0].strip()          # '나라 — 제도' 의 앞부분
    return CTRY.get(head, "la")


for s in ("미국 — 401(k)", "한국 — DC·IRP", "Washington DC — public plan", "Puerto Rico — IRA", "Uruguay — AFAP", "콜롬비아·페루"):
    print(f"3) {s:<28} 지금 {old(s)}  고친 뒤 {new(s)}")

# 4. 23장에서 칠레 표가 빠지면 tables[0] 이 무엇이 되나
ch23 = [["펀드", "주식 최소", "주식 최대"], ["무엇을 비교했나", "증거가 말하는 것", "판정이 기대는 잣대"]]
print("4) 지금 tables[0] 머리글:", ch23[0])
print("   칠레 표가 빠지면:", ch23[1:][0])
