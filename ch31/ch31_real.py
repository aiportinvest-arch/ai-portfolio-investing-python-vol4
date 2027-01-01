"""31장 실제 자료로 돌려 보기.

엔진의 유일한 세금 자리(vi8.py:73-74)로 31.1절을 확인한다.

전통형 = 세전으로 모은 잔액 W 에서 인출 세율 tau 로 꺼냄.
로스형 = 납입 때 22%를 먼저 내므로 잔액이 0.78 x W, 인출 세율 0.
같은 2만 개 삶(씨앗 43,0,0,0, E 수준)과 원본의 생활비 S 를 쓴다.
원본은 읽기만 한다.
사용: DIGITAL_ROOT=<book8_digital_asset 폴더> python ch31_real.py
"""
import json
import os
import sys
import time
sys.stdout.reconfigure(encoding="utf-8")

sys.dont_write_bytecode = True
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV or not os.path.isdir(os.path.join(ROOT_ENV, "engine8")):
    print("원본 엔진이 없으면 out/ 의 출력을 읽으세요(DIGITAL_ROOT 미지정).")
    sys.exit(0)
sys.path.insert(0, os.path.join(ROOT_ENV, "engine8"))

import numpy as np  # noqa: E402
import core8 as C  # noqa: E402
import vh8 as H  # noqa: E402
import vi8 as V  # noqa: E402

N, CH, T_IN = 20000, 2000, 0.22
VARIANTS = [("전통형 0%(세금 없음)", 1.0, 0.0),
            ("전통형 12%", 1.0, 0.12),
            ("전통형 22%", 1.0, 0.22),
            ("전통형 32%", 1.0, 0.32),
            ("로스형(x0.78, 0%)", 1 - T_IN, 0.0)]
TRAD, ROTH = VARIANTS[2][0], VARIANTS[4][0]


def pad(s, n):
    """한글을 두 칸으로 세어 폭 n 에 맞춘다."""
    w = sum(2 if ord(c) > 0x2E80 else 1 for c in s)
    return s + " " * max(n - w, 0)


def main():
    t0 = time.time()
    n, LV, _ = V.level_returns()
    path = os.path.join(ROOT_ENV, "results8", "main_x", "X_vi.json")
    vi = json.loads(open(path, encoding="utf-8").read())
    S = vi["S"]
    IDX = C.sb_index(720, N, 6.0, C.rng_for(43, 0, 0, 0), total=n)
    print(f"생활비 S = {S:.4f}(저장값), 세후로 매달 {S / 12:.4f} 필요")
    for w in (0.0, 0.05):
        acc = {v[0]: [0, 0.0] for v in VARIANTS}
        maxdiff = 0.0
        for a in range(0, N, CH):
            r = H.port(LV["equal"][IDX[a:a + CH]], np.full(720, w))
            Wc = np.zeros(r.shape[0])
            for k in range(360):
                Wc = (Wc + 1.0 / 12.0) * (1 + r[:, k])
            out = {}
            for nm, scale, tau in VARIANTS:
                rr = r[:, 360:720]
                sh, _ = V.withdraw(Wc * scale, rr, "fixed", S, 0.0, tau, 360)
                out[nm] = sh
                acc[nm][0] += int((sh > 1e-12).any(1).sum())
                acc[nm][1] += float(sh.sum())
            d = float(np.abs(out[TRAD] - out[ROTH]).max())
            maxdiff = max(maxdiff, d)
        print(f"\n비트코인 {w * 100:g}%, E 수준, 2만 개 삶 — 이 판의 실행")
        print("  계좌                 부족 있는 삶  평균 누적 부족")
        for nm, _, _ in VARIANTS:
            p, cum = acc[nm][0] / N * 100, acc[nm][1] / N
            print(f"  {pad(nm, 20)}{p:>9.1f}%{cum:>12.3f}")
        print(f"  전통형 22%와 로스형의 월별 부족액 최대 차이: {maxdiff:.2e}")
        cellA = vi["A"]["equal"]["w0" if w == 0 else "w5"]
        p0 = cellA["i0_t0"]["p_short"] * 100
        p22 = cellA["i0_t22"]["p_short"] * 100
        print("  저장 결과(X_vi.json, 실험 A):")
        print(f"    세금 0% {p0:.1f}%, 세금 22% {p22:.1f}%")
    print(f"\n끝 ({time.time() - t0:.0f}초)")


if __name__ == "__main__":
    main()
