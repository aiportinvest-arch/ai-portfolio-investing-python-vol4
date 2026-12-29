"""Chapter 29 exercise solutions: reuse the functions of ch29_try.py
(synthetic data) to check them."""
import os
import random
import statistics
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ch29_try as T  # noqa: E402


def main():
    print("Ex 1) Weight where a bitcoin-only -70% equals the joint"
          " fall with\n      0% bitcoin (-12%)")
    w = 0.6 * 0.20 / 0.70                       # w x 0.70 = 0.6 x 0.20
    print(f"  w x 0.70 = 0.6 x 0.20 = 0.12 -> w = {w * 100:.1f}%")
    a5, a15 = 0.6 * 0.95 * 0.2 * 100, 0.6 * 0.85 * 0.2 * 100
    print(f"  Extra from stocks at the same weight 0.6(1-w) x 0.20:\n"
          f"  5% {a5:.1f} points, 15% {a15:.1f} points")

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

    print("\nEx 2) Synthetic data (400 lives), weight 5%: size of the"
          " first-year shock")
    base = share(0.05, [])
    for size in (-0.5, -0.7, -0.9):
        v = share(0.05, [(366, 2, size)])
        print(f"  bitcoin {size * 100:.0f}%: {v * 100:.1f}%"
              f" (no shock {base * 100:.1f}%)")
    v = share(0.05, [(366, 2, -0.7), (367, 2, -0.7), (368, 2, -0.7)])
    print(f"  -70% three months in a row: {v * 100:.1f}%")

    print("\nEx 3) Is 'short in at least one month' = 'balance ends at"
          " 0' (weight 5%)?")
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
    print(f"  Lives where the two events agree: {same}/{lives}")
    print("  Why: at balance 0, (0 - 0) x (1 + r) = 0; it never rises"
          " again.")


if __name__ == "__main__":
    main()
