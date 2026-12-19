"""21장 직접 해 볼 것: 세 계좌의 산수, 세후 4%를 위한 총인출률, 사이트 지역 정규식.

표준 라이브러리만 쓴다. 파일·네트워크를 읽지 않는다.
숫자는 21.2절의 설명용 가정(세전 100, 두 배, 세율 22%)이다.
"""
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")   # -I 로 돌리면 PYTHONIOENCODING 이 무시된다


# ------------------------------------------------ 1. 같은 세전 100을 저축하는 세 방법
def traditional(pre, growth, t_out):
    """전통형(이연): 세전 전액을 넣고, 꺼낼 때 전액에 세금."""
    return pre * growth * (1 - t_out)


def roth(pre, growth, t_in):
    """로스형: 넣기 전에 세금을 내고, 꺼낼 때는 세금 없음."""
    return pre * (1 - t_in) * growth


def taxable_end(pre, growth, t_in, t_gain):
    """과세 계좌: 세후 금액을 넣고, 끝에 이익에만 세금."""
    base = pre * (1 - t_in)
    gain = base * (growth - 1)
    return base + gain * (1 - t_gain)


def taxable_yearly(pre, r, years, t_in, t_gain):
    """과세 계좌: 해마다 그해 이익에 세금(세금이 복리를 깎는 경우)."""
    w = pre * (1 - t_in)
    for _ in range(years):
        w *= 1 + r * (1 - t_gain)
    return w


print("1) 세전 100, 은퇴까지 두 배, 세율 22%")
print(f"   전통형 {traditional(100, 2, 0.22):.1f}, 로스형 {roth(100, 2, 0.22):.1f},"
      f" 과세 계좌(끝에 이익 과세) {taxable_end(100, 2, 0.22, 0.22):.2f}")

print("2) 저축 때 22%, 인출 때 세율이 다르면")
for t_out in (0.12, 0.22, 0.32):
    print(f"   인출 때 {t_out:.0%}: 전통형 {traditional(100, 2, t_out):.0f},"
          f" 로스형 {roth(100, 2, 0.22):.0f}")

print("3) 기간이 길어지면(두 배, 네 배, 여덟 배) 과세 계좌와의 간격")
for g in (2, 4, 8):
    a, c = roth(100, g, 0.22), taxable_end(100, g, 0.22, 0.22)
    print(f"   {g}배: 로스형 {a:.1f}, 과세 계좌 {c:.1f},"
          f" 차이 {a - c:.1f} ({(a - c) / a:.1%})")

print("4) 해마다 과세하면: 연 7.2%로 10년(약 두 배), 이익세 22%")
g10 = 1.072 ** 10
end_tax = taxable_end(100, g10, 0.22, 0.22)
yr_tax = taxable_yearly(100, 0.072, 10, 0.22, 0.22)
print(f"   끝에 한 번 {end_tax:.1f}, 해마다 {yr_tax:.1f},"
      f" 로스형 {roth(100, g10, 0.22):.1f}")

# ------------------------------------------------ 2. 세후 4%를 쓰려는 총인출률
print("5) 세후 4%를 쓰려는 이연 계좌의 총인출률 = 4% / (1 - 세율)")
for tau in (0.0, 0.10, 0.22, 0.32):
    gross = 0.04 / (1 - tau)
    print(f"   세율 {tau:>4.0%}: 총인출 {gross:.2%}, 그중 세금 {gross - 0.04:.2%}")

# ------------------------------------------------ 3. 사이트의 지역 정규식
#   (build_digitallab.py:189-190 그대로)
RX_US = re.compile(r"United States|미국|Estados Unidos|401\(k\)|\bIRA\b")
RX_KR = re.compile(r"Korea|한국|Corea|퇴직|\bIRP\b|\bDC\b|연금저축")


def region(name):
    return "us" if RX_US.search(name) else "kr" if RX_KR.search(name) else "la"


rows = ["미국 — 401(k)", "미국 — IRA", "한국 — DC·IRP", "칠레 — AFP",
        "멕시코 — Afore", "콜롬비아·페루", "브라질 — 폐쇄형 연금 기관"]
print("6) 일곱 제도 이름 → data-region")
for r in rows:
    print(f"   {r} → {region(r)}")

tricky = ["Washington DC — public plan", "Puerto Rico — IRA", "한국계 미국인 401(k)",
          "IRAN — pension", "Brasil — PGBL", "연금저축펀드", "Canada — RRSP"]
print("7) 일부러 만든 이름(정규식의 약점 보기)")
for r in tricky:
    print(f"   {r} → {region(r)}")

# ------------------------------------------------ 4. 칩 필터 흉내(merge_dl.py 의 applyReg)
table = [(r, region(r)) for r in rows]
for pick in ("all", "us", "kr", "la"):
    shown = [r for r, g in table if pick == "all" or g == pick]
    print(f"8) 칩 {pick}: 보이는 줄 {len(shown)}개")

# 칩 단추가 표 상자(dl-acc) 안에 있을 때와 사이드바로 옮겨졌을 때 aria-pressed 갱신
in_box = {"all": True, "us": False, "kr": False, "la": False}
in_side = dict(in_box)
pick = "kr"
for k in in_box:                      # applyReg 는 상자 안 단추만 고친다
    in_box[k] = (k == pick)
print("9) kr 을 누른 뒤 눌림 표시")
print("   상자 안 단추:", [k for k, v in in_box.items() if v])
print("   사이드바 단추:", [k for k, v in in_side.items() if v])
