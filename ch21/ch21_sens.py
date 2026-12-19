"""21장 바꿔 돌리기: 저축 때·인출 때 세율, 기간, 과세 계좌의 과세 방식을 바꿔 세 계좌를 비교한다(표준 라이브러리, 설명용 가정)."""
import sys

sys.stdout.reconfigure(encoding="utf-8")

print("A) 전통형 ÷ 로스형 = (1 - 인출 때 세율) ÷ (1 - 저축 때 세율)  (기간·수익률과 무관)")
outs = (0.0, 0.12, 0.22, 0.32)
print("   저축\\인출 " + "".join(f"{t:>8.0%}" for t in outs))
for t_in in (0.12, 0.22, 0.32):
    print(f"   {t_in:>8.0%}  " + "".join(f"{(1 - t_out) / (1 - t_in):>8.3f}" for t_out in outs))

print("B) 연 5% 수익, 세율 22%(저축·인출·이익 모두): 세전 100 의 은퇴 때 쓸 수 있는 금액")
print("   기간   전통형   로스형   과세(끝에)  과세(해마다)")
for yrs in (10, 20, 30, 40):
    g = 1.05 ** yrs
    trad, roth = 100 * g * 0.78, 78 * g
    end = 78 + 78 * (g - 1) * 0.78
    yearly = 78 * (1 + 0.05 * 0.78) ** yrs
    print(f"   {yrs:>3}년  {trad:>7.1f}  {roth:>7.1f}  {end:>9.1f}  {yearly:>11.1f}")

print("C) 세후 지출률 3·4·5% 에 필요한 총인출률(세율 0·10·22·32%)")
for net in (0.03, 0.04, 0.05):
    print(f"   세후 {net:.0%}: " + ", ".join(f"{t:.0%}→{net / (1 - t):.2%}" for t in (0.0, 0.10, 0.22, 0.32)))
