"""24장 연습문제 풀이.

1·2·4번은 ch24_real_out.txt 와 ch24_sens_out.txt(실제 자료 2만 명의 결과)를 읽기만 한다.
3번은 ch24_try.py 의 가상 자료(정규분포로 만든 가짜 역사)를 쓴다. 실제 성과가 아니다.
"""
import os
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
TAX = [0.0, 0.05, 0.10, 0.15, 0.22, 0.25, 0.30, 0.32, 0.35, 0.40]

ruin = {}
for line in (HERE / "ch24_real_out.txt" if (HERE / "ch24_real_out.txt").exists() else HERE / "out" / "ch24_real_out.txt").read_text(encoding="utf-8").splitlines():
    m = re.match(r"\s+(history|equal_mean)\s+([\d.]+)%\s+([\d. ]+?)\s+은퇴", line)
    if m:
        v = [float(x) for x in m.group(3).split()]
        ruin[(m.group(1), float(m.group(2)))] = dict(zip((0.0, 0.10, 0.22, 0.32), v))
for line in (HERE / "ch24_sens_out.txt" if (HERE / "ch24_sens_out.txt").exists() else HERE / "out" / "ch24_sens_out.txt").read_text(encoding="utf-8").splitlines():
    m = re.match(r"\s+([\d. ]+?)\s+(history|equal_mean) (\d+)%$", line)
    if m:
        v = [float(x) for x in m.group(1).split()]
        ruin[(m.group(2), float(m.group(3)))].update(
            zip((0.05, 0.15, 0.25, 0.30, 0.35, 0.40), v))

# 비는 반올림 전 값(18장 저장 출력, 소수 둘째 자리)으로 계산
P18 = next(p for p in (HERE / "ch18_real_out.txt", HERE.parent / "ch18" / "out" / "ch18_real_out.txt",
                       HERE.parent / "ch18" / "ch18_real_out.txt") if p.exists())
m = re.search(r"history\s+0\.0%\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)",
              P18.read_text(encoding="utf-8"))
raw = dict(zip((0.0, 0.10, 0.22, 0.32), map(float, m.groups())))

print("1) 총인출은 1/(1-세율) 배, 바닥날 확률은 몇 배인가(비트코인 없음)")
for t in (0.10, 0.22, 0.32):
    r0 = ruin[("history", 0.0)]
    print(f"   세율 {t:.0%}: 총인출 ×{1 / (1 - t):.3f}, 바닥날 확률"
          f" {r0[0.0]:.1f}% → {r0[t]:.1f}% (×{raw[t] / raw[0.0]:.1f})")

print("2) 같은 세율 칸끼리: 비트코인 10% 가 바꾸는 폭(%p, 10% 칸 − 없음 칸)")
print("   세율   " + " ".join(f"{t:>5.0%}" for t in TAX))
for s in ("history", "equal_mean"):
    d = [ruin[(s, 10.0)][t] - ruin[(s, 0.0)][t] for t in TAX]
    print(f"   {s:<10}" + " ".join(f"{x:>+5.1f}" for x in d))

with open(os.devnull, "w", encoding="utf-8") as null:
    old, sys.stdout = sys.stdout, null
    sys.path.insert(0, str(HERE))
    import ch24_try as T  # noqa: E402  (모듈의 인쇄는 버린다)
    sys.stdout = old


def roth_life(hist, path, w, tau):
    """로스형: 세후 돈(1-세율)을 넣고, 전통형 저축자와 같은 세후 금액을 세금 없이 꺼낸다."""
    r = [0.6 * (1 - w) * hist[i][0] + 0.4 * (1 - w) * hist[i][1] + w * hist[i][2]
         for i in path]
    W = 0.0
    for t in range(360):
        W = (W + (1 - tau) / 12) * (1 + r[t])
    wd = 0.04 / 12 * W / (1 - tau)              # 전통형과 같은 세후 지출
    for t in range(360, 720):
        W = (W - wd) * (1 + r[t])
        if W <= 0:
            return True
    return False


print("3) 가상 자료 1,000명, 세율 22%: 전통형과 '같은 세후 지출'의 로스형")
for name, hist in (("history", T.HIST), ("equal_mean", T.EQUAL)):
    for w in (0.0, 0.10):
        trad = sum(T.life(hist, p, w, (0.22,))[1][0] for p in T.PATHS) / 10
        roth = sum(roth_life(hist, p, w, 0.22) for p in T.PATHS) / 10
        zero = sum(T.life(hist, p, w, (0.0,))[1][0] for p in T.PATHS) / 10
        print(f"   {name:<10} {w:>4.0%}: 전통형 {trad:>4.1f}%  로스형 {roth:>4.1f}%"
              f"  (세율 0 칸 {zero:.1f}%)")

print("4) 비트코인 없음, 바닥날 확률이 20% 를 넘는 세율(직선 보간)")
r0 = ruin[("history", 0.0)]
for a, b in zip(TAX, TAX[1:]):
    if r0[a] < 20 <= r0[b]:
        x = a + (20 - r0[a]) / (r0[b] - r0[a]) * (b - a)
        print(f"   {a:.0%}({r0[a]}%) 와 {b:.0%}({r0[b]}%) 사이, 약 {x:.1%}")
