"""3장 바꿔 돌리기: 평균 블록 길이(3·6·12개월) x 잣대 배율(0.5·1·1.5)에서 판정 칸 수.

Q3, 첫 표본 S1_BTC, B=1999. 블록마다 씨앗 rng_for(3, 0, 0, 0) 의 첫 지수를 쓴다
(블록 6개월이 본 계산과 같은 지수). 원본 경로는 DIGITAL_ROOT. 파일을 쓰지 않는다.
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
B, SES = R.B_MAIN, R.QS["Q3"]["sesoi"]
with open(os.path.join(ROOT_ENV, "writing", "values", "results_values_plus.json"),
          encoding="utf-8") as fh:
    PH = json.load(fh)["ph"]["s2"]          # 원래 책 사후 점검이 저장한 판정 칸 수

print("블록  잣대배율   c     판정 칸                      w3 의 lo(d)  원래 책 사후 점검")
for L in (3.0, 6.0, 12.0):
    IDX = C.sb_index(len(X), B, L, C.rng_for(3, 0, 0, 0))
    d, D, names = Q.rm_stats(X, IDX)
    for k in (0.5, 1.0, 1.5):
        j = C.judge(d, D, SES * k)
        on = [n for n, l in zip(names, j["label"]) if l != 0]
        lo3 = d[3] - j["c"] * j["s"][3]
        key = f"b{int(L)}_x{str(k).replace('.', 'p')}"
        book = PH.get(key, {}).get("nondefault", "-" if key != "b6_x1p0" else 4)
        print(f"{L:4.0f}  {k:6.1f}  {j['c']:6.3f}  {len(on)} {','.join(on):26s}"
              f"{lo3:+8.3f}      {book}")
j = C.judge(*Q.rm_stats(X, C.sb_index(len(X), B, 6.0, C.rng_for(3, 0, 0, 0)))[:2], SES,
            centre="mean")
print("평균 중심화(블록 6, 잣대 1배): 판정 칸", int((j["label"] != 0).sum()),
      " c =", round(j["c"], 3))
