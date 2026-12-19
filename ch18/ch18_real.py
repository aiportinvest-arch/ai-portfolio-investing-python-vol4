"""18장 실제 자료로 돌려 보기: ce8.retire(V8 은퇴 시뮬레이션)를
같은 씨앗, 같은 인생 20,000개로 다시 돌려 저장 결과와 대조한다.

ce8.retire() 는 끝에서 results8 에 JSON 을 쓰므로 부르지 않는다.
그 본문(ce8.py:292-328)을 옮기고, 자료(ce8.panel), 재표집 지수
(core8.sb_index), 씨앗(core8.rng_for), 비용 상수는 원본 것을 쓴다.
인생은 2,000개씩 나눠 계산한다(서로 독립이라 결과가 같다).
[5]는 같은 인생으로 x8.retire_accounts(인출 세율, 잔액 비례 인출)를
다시 계산해 X_accounts.json 과 대조한다(그 함수도 파일을 쓰므로 부르지 않는다).
  환경 변수 DIGITAL_ROOT = book8_digital_asset 폴더
"""
import json
import os
import sys
import tempfile
import time

sys.dont_write_bytecode = True
os.environ.setdefault("NUMBA_CACHE_DIR",
                      os.path.join(tempfile.gettempdir(), "vol04_numba"))
ROOT = os.environ.get("DIGITAL_ROOT", "")
ENGINE = os.path.join(ROOT, "engine8")
if not ROOT or not os.path.isdir(ENGINE):
    print("DIGITAL_ROOT(book8_digital_asset 폴더)를 찾지 못했다.")
    print("원본 엔진이 없으면 out/ 의 출력을 읽으세요.")
    sys.exit(0)
sys.path.insert(0, ENGINE)

import numpy as np  # noqa: E402
import core8 as C  # noqa: E402
import ce8 as E  # noqa: E402

N, CHUNK = 20000, 2000
WEIGHTS = [0.0, 0.01, 0.02, 0.03, 0.05, 0.075, 0.10, 0.15]


def scenarios(X):
    """실질 수익 두 벌: 역사 그대로, 비트코인 월 평균을 주식 월 평균으로 옮긴 것."""
    infl = X[:, 3]
    real = (1 + X[:, [0, 1, 2, 4]]) / (1 + infl[:, None]) - 1  # 주식, 채권, 단기채, 비트코인
    sh = real.copy()
    sh[:, 3] = real[:, 3] - real[:, 3].mean() + real[:, 0].mean()
    return {"history": real, "equal_mean": sh}


def lag1(a):
    """한 달 늦춘 배열(첫 달은 0): 지난달 말에 표류한 비중."""
    return np.concatenate([np.zeros((a.shape[0], 1)), a[:, :-1]], 1)


def life(Z, w, rate=0.04, acc=360):
    """ce8.py:306-326 과 같은 계산.
    Z (m, 720, 4) -> 바닥남, 은퇴 시점 자산, 은퇴 직전 60개월 최대 낙폭."""
    m = Z.shape[0]
    te, tb, tc = 0.6 * (1 - w), 0.4 * (1 - w), w
    e, b, c = Z[..., 0], Z[..., 1], Z[..., 3]
    gross = te * e + tb * b + tc * c
    g1 = 1 + gross
    pe = lag1(te * (1 + e) / g1)
    pb = lag1(tb * (1 + b) / g1)
    pc = lag1(tc * (1 + c) / g1)
    cost = E.CO * (np.abs(te - pe) + np.abs(tb - pb)) + E.CC * np.abs(tc - pc)
    r = gross - cost
    W = np.zeros(m)
    ruin = np.zeros(m, bool)
    wd = w360 = None
    for t in range(Z.shape[1]):
        if t < acc:
            W = (W + 1.0 / 12.0) * (1 + r[:, t])
        else:
            if t == acc:
                w360 = W.copy()
                wd = rate / 12.0 * w360
            W = (W - wd) * (1 + r[:, t])
            ruin |= W <= 0
            W = np.where(ruin, 0.0, W)
    idxr = np.cumprod(1 + r[:, acc - 60:acc], 1)
    dd = (idxr / np.maximum.accumulate(idxr, 1) - 1).min(1)
    return ruin, w360, dd


TAUS = {"t0": 0.0, "t10": 0.10, "t22": 0.22, "t32": 0.32}


def accounts(Z, w):
    """x8.py:182-216(retire_accounts)과 같은 계산. 인출 세율별 바닥남과
    '남은 돈 25% 미만', 잔액 비례 인출의 최소 인출 비율을 돌려준다."""
    m = Z.shape[0]
    te, tb, tc = 0.6 * (1 - w), 0.4 * (1 - w), w
    e, b, c = Z[..., 0], Z[..., 1], Z[..., 3]
    gross = te * e + tb * b + tc * c
    g1 = 1 + gross
    pe = lag1(te * (1 + e) / g1)
    pb = lag1(tb * (1 + b) / g1)
    pc = lag1(tc * (1 + c) / g1)
    r = gross - (E.CO * (np.abs(te - pe) + np.abs(tb - pb)) + E.CC * np.abs(tc - pc))
    W = np.zeros(m)
    for t in range(360):
        W = (W + 1.0 / 12.0) * (1 + r[:, t])
    w360 = W.copy()
    out = {}
    for tn, tau in TAUS.items():
        wd = 0.04 / 12.0 * w360 / (1.0 - tau)   # 세후 4%를 쓰려면 세전으로 더 뺀다
        Wf = w360.copy()
        ruin = np.zeros(m, bool)
        for t in range(360, 720):
            Wf = (Wf - wd) * (1 + r[:, t])
            ruin |= Wf <= 0
            Wf = np.where(ruin, 0.0, Wf)
        out["ruin_" + tn] = ruin
        out["left_lt25_" + tn] = Wf < 0.25 * w360
    Wp = w360.copy()
    spend = np.zeros((m, 30))
    for k in range(30):                          # 해마다 연초 잔액 / 남은 연수
        a = Wp / (30 - k)
        spend[:, k] = a
        for mm in range(12):
            Wp = np.maximum((Wp - a / 12.0) * (1 + r[:, 360 + 12 * k + mm]), 0.0)
    out["min_ratio"] = (spend / spend[:, [0]]).min(1)
    return out


def run(R4, IDX, w, rate=0.04):
    """인생 전체를 CHUNK 씩 돌려 이어 붙인다."""
    out = [life(R4[IDX[i:i + CHUNK]], w, rate) for i in range(0, len(IDX), CHUNK)]
    return [np.concatenate([o[k] for o in out]) for k in range(3)]


if __name__ == "__main__":
    t0 = time.time()
    X, cal, idx = E.panel()
    n = len(X)
    S = scenarios(X)
    print(f"[1] 표본 {n}개월 {idx[0]:%Y-%m}~{idx[-1]:%Y-%m}, 모든 수익은 실질 수익")
    print("    시나리오   연 평균(월 평균x12): 주식  채권  단기채  비트코인"
          " | 연 변동성: 주식  비트코인")
    for nm, R4 in S.items():
        mu = R4.mean(0) * 12 * 100
        sd = R4.std(0, ddof=1) * np.sqrt(12) * 100
        print(f"    {nm:10s} {mu[0]:5.2f}% {mu[1]:5.2f}% {mu[2]:5.2f}% {mu[3]:6.2f}%"
              f" | {sd[0]:4.1f}% {sd[3]:5.1f}%")
    rh, re_ = S["history"][:, 3], S["equal_mean"][:, 3]
    rho = np.corrcoef(rh, S["history"][:, 0])[0, 1]
    print(f"    두 시나리오의 비트코인 차이: 매달 {(rh - re_)[0] * 100:.3f}%p 일정")
    print(f"    표준편차 같음({rh.std():.6f} = {re_.std():.6f}), 주식과 상관 {rho:.4f}")

    rng = C.rng_for(43, 0, 0, 0)
    IDX = C.sb_index(720, N, E.L_BLOCK, rng, total=n)
    jumps = (IDX[:, 1:] != (IDX[:, :-1] + 1) % n).sum(1)
    nb = 1 + jumps.mean()
    print(f"[2] 재표집 지수 {IDX.shape}, 한 인생의 평균 블록 수 {nb:.0f}개"
          f"(평균 길이 약 {720 / nb:.1f}개월)")
    print(f"    한 인생에서 원래 한 달이 평균 {720 / n:.2f}번 나온다")

    path = os.path.join(ROOT, "results8", "main_c", "V8_retire.json")
    with open(path, encoding="utf-8") as f:
        saved = json.load(f)
    print("[3] 인생 20,000개 다시 계산")
    print("    시나리오   비중  바닥남  은퇴 시점 자산(하위10%, 중앙)"
          "  은퇴 직전 낙폭(평균, 30% 초과)")
    worst = 0.0
    for sname, R4 in S.items():
        for w in WEIGHTS:
            ru, wl, dd = run(R4, IDX, w)
            rec = {"ruin": ru.mean(), "w360_p10": np.quantile(wl, 0.10),
                   "w360_med": np.median(wl), "dd_mean": dd.mean(),
                   "dd_gt30": (dd < -0.30).mean(), "dd_p10": np.quantile(dd, 0.10)}
            sv = saved[sname][E.wtag(w)]
            worst = max(worst, max(abs(rec[k] - sv[k]) for k in rec))
            print(f"    {sname:10s} {w * 100:4.1f}% {rec['ruin'] * 100:5.2f}%"
                  f"  {rec['w360_p10']:6.1f} {rec['w360_med']:6.1f}"
                  f"  {rec['dd_mean'] * 100:6.1f}% {rec['dd_gt30'] * 100:5.1f}%")
    print(f"    저장 V8_retire.json 과 최대 차이 {worst:.1e}")
    print("[4] 참고: 매달 1/12씩 360개월 = 넣은 돈 합계 30.0(실질).")
    print("    수익 0이면 은퇴 시점 자산 30, 4% 인출 = 연 1.2")
    path = os.path.join(ROOT, "results8", "main_x", "X_accounts.json")
    with open(path, encoding="utf-8") as f:
        xs = json.load(f)
    print("[5] 인출 세율별 바닥남(%)과 남은 돈 25% 미만(%), 잔액 비례 인출")
    print("    열: 바닥남(세율 0/10/22/32%) | 25% 미만(세율 0/10/22/32%)"
          " | 최소 인출 비율 하위10%")
    worst = 0.0
    for sname, R4 in S.items():
        for w in WEIGHTS:
            parts = [accounts(R4[IDX[i:i + CHUNK]], w) for i in range(0, N, CHUNK)]
            a = {k: np.concatenate([p[k] for p in parts]) for k in parts[0]}
            rec = {k: float(v.mean()) for k, v in a.items() if k != "min_ratio"}
            rec["prop_min_ratio_p10"] = float(np.quantile(a["min_ratio"], 0.10))
            sv = xs[sname][E.wtag(w)]
            worst = max(worst, max(abs(rec[k] - sv[k]) for k in rec))
            r1 = " ".join(f"{rec['ruin_' + t] * 100:5.2f}" for t in TAUS)
            r2 = " ".join(f"{rec['left_lt25_' + t] * 100:5.2f}" for t in TAUS)
            print(f"    {sname:10s} {w * 100:4.1f}%  {r1}   {r2}"
                  f"   {rec['prop_min_ratio_p10']:.3f}")
    print(f"    저장 X_accounts.json 과 최대 차이 {worst:.1e}")
    print(f"실행 시간 {time.time() - t0:.0f}초")
