"""4장 바꿔 돌리기: 등록 A0 가 Q4 에도 약속한 점검(비용 0.10%·0.50%, 평균 블록 12개월).

Q4, 첫 표본 S1_BTC, B=1999, 첫 12개월 제외(warm=12). 비용 점검은 본 계산과 같은
재표집 지수를 쓴다. 원본 경로는 DIGITAL_ROOT. 파일을 쓰지 않는다.
"""
import os
import sys
import tempfile

sys.dont_write_bytecode = True
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV or not os.path.isdir(os.path.join(ROOT_ENV, "engine8")):
    print("원본 엔진이 없으면 out/ 의 출력을 읽으세요. (DIGITAL_ROOT 미설정)")
    sys.exit(0)
os.environ.setdefault("NUMBA_CACHE_DIR",
                      os.path.join(tempfile.gettempdir(), "vol04_numba_cache"))
sys.path.insert(0, os.path.join(ROOT_ENV, "engine8"))

import numpy as np          # noqa: E402
import core8 as C           # noqa: E402
import questions8 as Q      # noqa: E402
import run8 as R            # noqa: E402

X, cal, _ = R.sample("S1_BTC")
B, SES = R.B_MAIN, R.QS["Q4"]["sesoi"]
IDX6 = C.sb_index(len(X), B, 6.0, C.rng_for(4, 0, 0, 0))     # 본 계산의 S1_BTC 지수
IDX12 = C.sb_index(len(X), B, 12.0, C.rng_for(4, 0, 0, 0))


def run(ccost=C.CCOST, IDX=IDX6):
    P, names, pairs = Q.q4_ports()
    P = P.copy()
    P[:, 6] = ccost
    d, D, names = Q.sharpe_stats((P, names, pairs), X, cal, IDX, warm=12)
    return names, d, C.judge(d, D, SES)


print("%-10s%7s%5s%6s%17s%18s"
      % ("경우", "c", "라벨", "0배제", "M_w5 구간", "M_w3 구간"))
for tag, kw in (("본 계산", {}), ("비용 0.10%", dict(ccost=0.001)),
                ("비용 0.50%", dict(ccost=0.005)), ("블록 12개월", dict(IDX=IDX12))):
    names, d, j = run(**kw)
    lo, hi = d - j["c"] * j["s"], d + j["c"] * j["s"]
    ex0 = int(((hi < 0) | (lo > 0)).sum())
    cells = []
    for k in ("M_w5", "M_w3"):
        i = names.index(k)
        cells.append(f"[{lo[i]:+.3f}, {hi[i]:+.3f}]")
    marg = np.abs(d) - j["c"] * j["s"] - SES
    print("%-12s%7.3f%5d%6d%19s%19s"
          % (tag, j["c"], int((j["label"] != 0).sum()), ex0, cells[0], cells[1]))
    print("    잣대까지의 여유(가장 좋은 칸): %+.3f" % marg.max())
    if tag in ("비용 0.10%", "비용 0.50%"):
        m = [d[names.index(f"M_{Q.wtag(w)}")] for w in Q.W6]
        print("    매월 규칙 여섯 비중의 d:", " ".join(f"{x:+.3f}" for x in m))
