"""34장 실제 자료로 돌려 보기: 34.5절 표의 칸을 원본 함수로 다시 계산해 저장 결과와 맞춘다.

대상은 26장 실험 A·B(안정 소득 0%·50%)와 27장 보강(안정 소득 80%)이다.
원본 engine8 의 순수 함수(vi8.level_returns, vi8.withdraw, vh8.port,
core8.rng_for, core8.sb_index)만 쓰고, vi8.run·vk8.run 은 부르지 않는다
(결과 파일을 쓰기 때문). 삶 2만 명을 5,000명씩 나눠 계산한다.
삶끼리 독립이라 나눠도 값이 같다. 생활비 S 는 저장된 X_vi.json 의 값을 쓰고,
비트코인 없는 경로의 은퇴 시점 자산 중앙값 x 4% 로 다시 구해 대조한다.
원본 폴더는 환경 변수 DIGITAL_ROOT(book8_digital_asset). 원본에 쓰지 않는다.
"""
import json
import os
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True
DR = Path(os.environ.get("DIGITAL_ROOT", "_없음_"))
if not (DR / "engine8" / "vi8.py").is_file():
    print("원본 엔진이 없으면 out/ 의 출력을 읽으세요.")
    sys.exit(0)
HERE = Path(__file__).resolve().parent
os.environ.setdefault("NUMBA_CACHE_DIR", str(HERE.parent / "_work" / "ch34" / "numba_cache"))
sys.path.insert(0, str(DR / "engine8"))
import numpy as np  # noqa: E402
import core8 as C  # noqa: E402
import vh8 as H  # noqa: E402
import vi8 as V  # noqa: E402

t0 = time.time()
MX = DR / "results8" / "main_x"
vi = json.loads((MX / "X_vi.json").read_text(encoding="utf-8"))
vk = json.loads((MX / "X_vk.json").read_text(encoding="utf-8"))
S = vi["S"]
n, LV, e_hist = V.level_returns()
rng = C.rng_for(43, 0, 0, 0)
IDX = C.sb_index(720, V.N, 6.0, rng, total=n)
print(f"월 패널 {n}개월, 삶 {V.N}명 x 720개월, 생활비 S = {S:.4f}(저장값),"
      f" 역사의 월 초과 수익 {e_hist:.4f}")

CH = 5000
INC = {"i0": 0.0, "i50": 0.5, "i80": 0.8}
TAU = {"t0": 0.0, "t22": 0.22}
cnt = {}          # (실험, 수준, 비중, 소득, 세금) -> 부족이 있는 삶 수
w360_equal0 = []
for lv in ("below", "equal", "history"):
    for w in (0.0, 0.05):
        for a in range(0, V.N, CH):
            Z = LV[lv][IDX[a:a + CH]]
            r = H.port(Z, np.full(720, w))
            Wc = np.zeros(len(Z))
            for k in range(360):
                Wc = (Wc + 1.0 / 12.0) * (1 + r[:, k])
            if lv == "equal" and w == 0.0:
                w360_equal0.append(Wc.copy())
            for inm, I in INC.items():
                for tn, tau in TAU.items():
                    shA, _ = V.withdraw(Wc.copy(), r[:, 360:], "fixed",
                                        S, I * S, tau, 360)
                    shB, _ = V.withdraw(np.full(len(Z), V.W0_B), r[:, 360:], "fixed",
                                        S, I * S, tau, 360)
                    for e, sh in (("A", shA), ("B", shB)):
                        key = (e, lv, V.wtag(w), inm, tn)
                        cnt[key] = cnt.get(key, 0) + int((sh > 1e-12).any(1).sum())
S_re = V.S_RULE * float(np.median(np.concatenate(w360_equal0)))
print(f"S 다시 구함: {S_re:.6f}  저장값 {S:.6f}  차이 {abs(S_re - S):.2e}")


def saved(e, lv, w, inm, tn):
    if inm == "i80":
        return vk["i80"][e][lv][w][tn]["p_short"]
    if e == "A":
        return vi["A"][lv][w][inm + "_" + tn]["p_short"]
    return vi["B"][lv][w]["fixed_" + inm + "_" + tn]["p_short"]


print("\n부족이 있는 삶(2만 명 중 명, 비율)  다시 계산 / 저장값")
bad = 0
for e in ("A", "B"):
    for inm in INC:
        for tn in TAU:
            line = []
            for lv in ("below", "equal", "history"):
                for w in ("w0", "w5"):
                    m = cnt[(e, lv, w, inm, tn)]
                    head = f"{lv[0]}{w[1:]} {m:5d}명 {m / V.N * 100:6.3f}%"
                    if inm == "i80" and lv == "below":
                        line.append(head + "   (저장 없음)")
                        continue
                    sv = saved(e, lv, w, inm, tn)
                    ok = abs(m / V.N - sv) < 1e-12
                    bad += not ok
                    line.append(head + f" / {sv * 100:6.3f}%" + ("" if ok else " !"))
            print(f"실험 {e} 소득 {inm:3s} 세금 {tn:3s}")
            for x in line:
                print("   " + x)
print(f"\n저장값과 다른 칸: {bad}")
print("(b=덜 버는 수준, e=주식만큼, h=역사 그대로; 0/5=비트코인 비중 %)")
print(f"걸린 시간 {time.time() - t0:.0f}초")
