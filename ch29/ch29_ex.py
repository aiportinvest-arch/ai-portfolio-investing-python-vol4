"""29장 연습문제 풀이: ch29_try.py 의 함수(가상 자료)를 다시 써서 확인한다."""
import os
import random
import statistics
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ch29_try as T  # noqa: E402


def main():
    print("연습 1) 비트코인만 -70% = 비트코인 0%의 동반 하락(-12%)인 비중")
    w = 0.6 * 0.20 / 0.70                       # w x 0.70 = 0.6 x 0.20
    print(f"  w x 0.70 = 0.6 x 0.20 = 0.12 -> w = {w * 100:.1f}%")
    a5, a15 = 0.6 * 0.95 * 0.2 * 100, 0.6 * 0.85 * 0.2 * 100
    print(f"  같은 비중에서 동반이 더하는 몫 0.6(1-w) x 0.20:"
          f" 5% {a5:.1f}%p, 15% {a15:.1f}%p")

    rng = random.Random(T.SEED)
    hist = T.synth(rng)
    lives = 400
    paths = [[hist[i] for i in T.sb_index(rng)] for _ in range(lives)]
    S = 0.04 * statistics.median(T.save(T.port(p, 0.0)) for p in paths)

    def share(w, shocks):
        c = 0
        for p in paths:
            q = list(p)
            for m, col, val in shocks:
                x = list(q[m]); x[col] = val; q[m] = tuple(x)
            r = T.port(q, w)
            c += T.short_any(T.save(r), r, S)
        return c / lives

    print("\n연습 2) 가상 자료(삶 400개), 비중 5%: 은퇴 첫해 충격 크기")
    base = share(0.05, [])
    for size in (-0.5, -0.7, -0.9):
        v = share(0.05, [(366, 2, size)])
        print(f"  비트코인 {size * 100:.0f}%: {v * 100:.1f}%"
              f" (충격 없음 {base * 100:.1f}%)")
    v = share(0.05, [(366, 2, -0.7), (367, 2, -0.7), (368, 2, -0.7)])
    print(f"  석 달 연속 -70%: {v * 100:.1f}%")

    print("\n연습 3) '한 달이라도 모자람' = '잔액이 0이 됨'인가(비중 5%)")
    same = 0
    for p in paths:
        r = T.port(p, 0.05)
        W = T.save(r)
        need, months = S / 12, 0
        for t in range(360, 720):
            pay = min(need, W)
            if need - pay > 1e-12:
                months += 1
            W = (W - pay) * (1 + r[t])
        same += (months > 0) == (W <= 1e-12)
    print(f"  두 사건이 일치한 삶: {same}/{lives}")
    print("  이유: 잔액이 0이면 (0 - 0) x (1 + r) = 0, 다시 오르지 않는다.")


if __name__ == "__main__":
    main()
