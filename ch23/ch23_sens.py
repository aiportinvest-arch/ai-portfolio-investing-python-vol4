"""23장 바꿔 돌리기: 연금 밖 자산의 크기(5·10·20·30%)를 바꿔 비트코인 위험 몫을 잰다.

ch23_real.py 와 같은 자료·같은 식(x8.stat_vec). 펀드는 미국 주식·채권 섞음으로 대신한다.
환경 변수 DIGITAL_ROOT 에 book8_digital_asset 폴더를 지정한다.
"""
import os
import sys
import tempfile

sys.dont_write_bytecode = True
os.environ.setdefault("NUMBA_CACHE_DIR",
                      os.path.join(tempfile.gettempdir(), "vol04_numba"))
sys.stdout.reconfigure(encoding="utf-8")
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV or not os.path.isdir(os.path.join(ROOT_ENV, "engine8")):
    print("원본 엔진이 없으면 out/ 의 출력을 읽으세요.")
    sys.exit(0)
sys.path.insert(0, os.path.join(ROOT_ENV, "engine8"))

import numpy as np  # noqa: E402
import ce8 as E  # noqa: E402
import x8  # noqa: E402

X, cal, idx = E.panel()
eq, bd, tb, btc = X[:, 0], X[:, 1], X[:, 2], X[:, 4]


def share(e, out, q):
    w = out * q
    base = ((1 - out) * (e * eq + (1 - e) * bd) + out * (1 - q) * tb) / (1 - w)
    x8.W5 = w
    return x8.stat_vec(np.stack([base, base, btc, btc], -1))[4]


print("비트코인 분산 몫: 연금 밖 비율(행) × 연금 밖 중 비트코인 q(열)")
for f, e in (("A", 0.60), ("E", 0.025)):
    print(f"펀드 {f}(주식 {e:.1%})   q=10%   q=25%   q=50%   q=100%")
    for out in (0.05, 0.10, 0.20, 0.30):
        cells = "  ".join(f"{share(e, out, q):>6.1%}" for q in (0.10, 0.25, 0.50, 1.0))
        print(f"  연금 밖 {out:>4.0%}:     {cells}")
