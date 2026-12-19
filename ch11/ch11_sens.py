"""11장 민감도: 보유 기간, 예금 금리의 적용 시점, 가계 예금 금리(BADLAR 에서 뺀 값), 첫 시작 월 포함 여부를 바꾼다.
원본 폴더에는 쓰지 않는다. 창 계산은 ch11_real.windows(= latam8.py:158-166) 를 쓴다.
"""

import os
import sys

sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding="utf-8")
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV or not os.path.isdir(os.path.join(ROOT_ENV, "engine8")):
    print(
        "원본 엔진이 없으면 out/ 의 출력을 읽으세요. (환경 변수 DIGITAL_ROOT ="
        " book8_digital_asset 폴더)"
    )
    sys.exit(0)
sys.path.insert(0, os.path.join(ROOT_ENV, "engine8"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np  # noqa: E402
import latam8 as LA  # noqa: E402
from ch11_real import windows  # noqa: E402


def row(label, w):
    dep = np.array([x[1] for x in w])
    stb = np.array([x[2] for x in w])
    cash = np.array([x[3] for x in w])
    print(
        f"  {label:<34} 창 {len(w):>3}  예금 중앙 {np.median(dep) * 100:6.1f}% "
        f" 스테이블>예금 {np.mean(stb > dep) * 100:5.1f}%  현금>예금"
        f" {np.mean(cash > dep) * 100:5.1f}%  예금 실질<0"
        f" {np.mean(dep < 0) * 100:5.1f}%"
    )


def main():
    df = LA.panel11()
    print("(1) 보유 기간(손실 0, 비용 0.5%)")
    for h in (6, 12, 24, 36, 48):
        row(f"{h}개월", windows(df, h, 0.0, 0.005))
    print("(2) 예금 금리 적용 시점(12개월, 손실 0, 비용 0.5%)")
    row("책: 전월 말 금리를 다음 달에", windows(df, 12, 0.0, 0.005, lag=0))
    row("바꿈: 그달 말 금리를 그달에", windows(df, 12, 0.0, 0.005, lag=1))
    print("(3) 가계 예금 금리 = BADLAR − x%p (12개월, 손실 0, 비용 0.5%)")
    for hc in (0.0, 2.0, 5.0, 10.0):
        row(f"BADLAR − {hc:g}%p", windows(df, 12, 0.0, 0.005, haircut=hc))
    print("(4) 첫 시작 월(2016-12 말)을 넣으면(12개월, 손실 0, 비용 0.5%)")
    row("2017-01 말부터(책)", windows(df, 12, 0.0, 0.005))
    row("2016-12 말부터", windows(df, 12, 0.0, 0.005, skip0=False))
    print("(5) 페그 손실 x 접근 비용 격자(12개월): 스테이블>예금 비율")
    print("        비용  0%    0.5%    1%     3%     5%")
    for L in (0.0, 0.02, 0.05, 0.10, 0.20):
        vals = []
        for c in (0.0, 0.005, 0.01, 0.03, 0.05):
            w = windows(df, 12, L, c)
            vals.append(np.mean([x[2] > x[1] for x in w]) * 100)
        print(f"  손실 {L * 100:4.0f}% " + " ".join(f"{v:6.1f}" for v in vals))


if __name__ == "__main__":
    main()
