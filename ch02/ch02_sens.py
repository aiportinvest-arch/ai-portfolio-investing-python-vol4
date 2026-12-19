"""2장 바꿔 돌리기: 등록 A0 가 약속했으나 원래 책이 실행하지 않은 점검.

(1) 암호자산 거래 비용 0.10%·0.50%(본 계산 0.20%)  (2) 평균 블록 12개월(본 계산 6)
(3) 평균 중심화(본 계산 중앙값).  Q2a, 첫 표본 S1_BTC, B=1999.
비용 점검은 본 계산과 같은 재표집 지수를 쓴다(짝지은 비교).
원본 경로는 DIGITAL_ROOT. 결과는 화면과 _work/ch02/sens.json 에만 쓴다.
"""
import json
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
B, SES = R.B_MAIN, R.QS["Q2a"]["sesoi"]
IDX6 = C.sb_index(len(X), B, 6.0, C.rng_for(1, 0, 0, 0))   # 본 계산의 S1_BTC 지수
IDX12 = C.sb_index(len(X), B, 12.0, C.rng_for(1, 0, 0, 0))


def run(ccost=C.CCOST, IDX=IDX6, centre="median"):
    P, names, pairs = Q.q2a_ports()
    P = P.copy()
    P[:, 6] = ccost
    d, D, names = Q.sharpe_stats((P, names, pairs), X, cal, IDX, 0)
    return names, d, C.judge(d, D, SES, centre=centre)


CASES = (("본 계산", {}), ("비용 0.10%", dict(ccost=0.001)),
         ("비용 0.50%", dict(ccost=0.005)), ("블록 12개월", dict(IDX=IDX12)),
         ("평균 중심화", dict(centre="mean")))
out = {}
print("%-10s%7s%8s%18s%7s%9s%8s%8s"
      % ("경우", "c", "w5_Q d", "구간", "라벨≠0", "근접 칸", "여유", "평균 d"))
for tag, kw in CASES:
    names, d, j = run(**kw)
    k5 = names.index("w5_Q")
    lo, hi = d - j["c"] * j["s"], d + j["c"] * j["s"]
    margin = np.abs(d) - j["c"] * j["s"] - SES
    out[tag] = {"names": names, "d": d.tolist(), "lo": lo.tolist(), "hi": hi.tolist(),
                "c": j["c"], "label": j["label"].tolist()}
    span = f"[{lo[k5]:+.3f}, {hi[k5]:+.3f}]"
    print("%-10s%7.3f%+8.3f%18s%5d%9s%+8.3f%+8.3f"
          % (tag, j["c"], d[k5], span, int((j["label"] != 0).sum()),
             names[int(np.argmax(margin))], margin.max(), d.mean()))
print("여유 = max(|d| - c*s - 잣대). 0 이상이면 판정이 붙는다. 평균 d 는 18칸 평균.")

# 비용이 샤프 차이를 얼마나 깎나: 주기별 평균
base = out["본 계산"]
for tag in ("비용 0.10%", "비용 0.50%"):
    for rb in ("M", "Q", "A"):
        idx = [i for i, n in enumerate(base["names"]) if n.endswith("_" + rb)]
        dd = np.mean([out[tag]["d"][i] - base["d"][i] for i in idx])
        print(f"  {tag} 대 0.20%, {rb} 주기 여섯 비중 평균 d 변화: {dd:+.4f}")
wdir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_work", "ch02")
os.makedirs(wdir, exist_ok=True)
with open(os.path.join(wdir, "sens.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh)
