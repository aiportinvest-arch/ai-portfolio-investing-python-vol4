"""36장 민감도: 현지 통화 변동성 차이는 환율 변동의 크기와 상관에 얼마나 기대나.

(1) 환율 변화를 0·2·4·8배로 키운다(13장의 큰 환율 변동 나라를 흉내 낸 '만약' 계산).
(2) 환율 변화의 순서를 섞어 비트코인과의 상관만 없앤다(200번 평균).
(3) 평균 블록 길이 3·6·12개월, (4) 앞 절반·뒤 절반 표본에서 판정기를 다시 돌린다.
등록한 판정은 블록 6, 125개월, 환율 1배 하나뿐이다. DIGITAL_ROOT 필요.
"""
import os
import sys
from pathlib import Path

sys.dont_write_bytecode = True
DR = Path(os.environ.get("DIGITAL_ROOT", "_없음_"))
if not (DR / "engine8" / "ke8.py").is_file():
    print("원본 엔진이 없으면 out/ 의 출력을 읽으세요.")
    sys.exit(0)
HERE = Path(__file__).resolve().parent
os.environ.setdefault("NUMBA_CACHE_DIR", str(HERE.parent / "_work" / "ch36" / "numba_cache"))
sys.path.insert(0, str(DR / "engine8"))
import numpy as np  # noqa: E402
import core8 as C  # noqa: E402
import ke8 as K  # noqa: E402

X = K.panel1().to_numpy(float)
n = len(X)


def judge(Y, L=6.0, B=K.B_MAIN):
    rng = C.rng_for(K.Q1, 0, 0, 0)
    d, D = K.stats(1, Y, C.sb_index(len(Y), B, L, rng))
    j = C.judge(d, D, K.SESOI1)
    return d * 100, (d - j["c"] * j["s"]) * 100, (d + j["c"] * j["s"]) * 100, j["label"]


print("(1)(2) 환율 변화 배수별. 칸 = 차이 %p [구간], 판정 라벨")
print("  배수 " + "".join(f"{c:>21s}" for c in K.CUR))
for k in (0, 1, 2, 4, 8):
    Y = X.copy()
    Y[:, 1:] = k * X[:, 1:]
    d, lo, hi, lab = judge(Y)
    cells = "".join(f" {d[i]:+5.1f}[{lo[i]:+5.1f},{hi[i]:+5.1f}]{lab[i]:+d}" for i in range(4))
    print(f"  x{k:<3d}" + cells)
rs = np.random.default_rng(7)
acc = []
for _ in range(200):
    Y = X.copy()
    Y[:, 1:] = X[rs.permutation(n)][:, 1:]
    acc.append(K.vol_diff(Y) * 100)
print("  순서 섞기(점추정만, 200회 평균) " + "  ".join(
    f"{c} {v:+.2f}" for c, v in zip(K.CUR, np.mean(acc, 0))))

print("\n(3)(4) 판정기 다시 돌리기(환율 1배). 칸 = 차이 %p [구간]. *는 등록값")
for lab_, Y, L in (("블록 3", X, 3.0), ("블록 6*", X, 6.0), ("블록 12", X, 12.0),
                   ("앞 62개월", X[:62], 6.0), ("뒤 63개월", X[62:], 6.0)):
    d, lo, hi, lab = judge(Y, L)
    nb = int(((lo > -2) & (hi < 2)).sum())
    cells = " ".join(f"{d[i]:+.2f}[{lo[i]:+.1f},{hi[i]:+.1f}]" for i in range(4))
    print(f"  {lab_:8s} {cells} 판정{int((lab != 0).sum())} 띠안{nb}")
