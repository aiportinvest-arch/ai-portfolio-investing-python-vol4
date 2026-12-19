"""1장 직접 해 볼 것: 계획 봉인(해시), 씨앗으로 고정한 재표집, 기대 칸 대조.

표준 라이브러리만 쓴다. 네트워크·파일 읽기 없음. 실제 엔진(core8·run8)을 부르지 않고
같은 생각을 처음부터 다시 적었다. 재표집 난수는 numpy 대신 random.Random 이라서
엔진과 같은 지수가 나오지는 않는다(같은 씨앗이면 같은 지수가 나온다는 성질만 보인다).
"""
import hashlib
import json
import random


# ---------------------------------------------------------------- 1. 봉인
def seal(spec):
    """엔진이 쓴 직렬화: 키 정렬, ensure_ascii=False, 기본 구분자 -> SHA-256 앞 16자리."""
    s = json.dumps(spec, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(s.encode("utf-8")).hexdigest()[:16]


plan = {
    "study": "작은 계획 예",
    "questions": {"Q2a": {"sesoi": 0.10, "metric": "연 샤프 비율 차이"},
                  "Q3": {"sesoi": 0.5, "metric": "위험 배수 - 2"}},
    "bootstrap": {"B": 1999, "mean_block_months": 6},
    "cost": {"crypto": 0.002, "stock_bond": 0.0002},
}
h0 = seal(plan)
print("1) 봉인")
print("   원래 계획           :", h0)

p1 = json.loads(json.dumps(plan)); p1["questions"]["Q2a"]["sesoi"] = 0.05
print("   잣대 0.10 -> 0.05   :", seal(p1), "같은가:", seal(p1) == h0)

p2 = {k: plan[k] for k in reversed(list(plan))}          # 키 순서만 바꿈
print("   키 순서만 바꿈       :", seal(p2), "같은가:", seal(p2) == h0)

s_ascii = json.dumps(plan, sort_keys=True, ensure_ascii=True)
s_tight = json.dumps(plan, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
print("   ensure_ascii=True   :", hashlib.sha256(s_ascii.encode()).hexdigest()[:16])
print("   구분자 (',',':')     :", hashlib.sha256(s_tight.encode()).hexdigest()[:16])

# 한 글자 차이로 몇 자리가 바뀌나(눈사태 효과)
diff = sum(a != b for a, b in zip(h0, seal(p1)))
print("   16자리 중 바뀐 자리 :", diff)

# ---------------------------------------------------------------- 2. 씨앗과 정상 부트스트랩
BASE_SEED = 20261008


def rng_for(q, s, world=0, rep=0):
    """엔진의 SeedSequence([BASE_SEED, q, s, world, rep]) 흉내: 다섯 수 -> 난수 생성기."""
    key = f"{BASE_SEED}-{q}-{s}-{world}-{rep}".encode()
    return random.Random(int.from_bytes(hashlib.sha256(key).digest()[:8], "big"))


def sb_index(n, L, rng):
    """정상(stationary) 부트스트랩 한 줄.

    매달 확률 1/L 로 새 블록을 열고, 새 블록은 임의 시작점, 끝에 닿으면 처음으로 돈다.
    """
    out = []
    for t in range(n):
        if t == 0 or rng.random() < 1.0 / L:
            pos = rng.randrange(n)
        else:
            pos = (pos + 1) % n
        out.append(pos)
    return out


print()
print("2) 씨앗")
a = sb_index(142, 6.0, rng_for(1, 0))[:8]
b = sb_index(142, 6.0, rng_for(1, 0))[:8]
c = sb_index(142, 6.0, rng_for(3, 0))[:8]
print("   Q2a(qi=1) 첫 여덟 위치:", a)
print("   같은 씨앗 다시        :", b, "같은가:", a == b)
print("   Q3(qi=3) 첫 여덟 위치 :", c)

# 블록 길이의 평균이 L 에 가까운지
rng = rng_for(1, 0, 0, 1)
runs, cur = [], 1
idx = sb_index(200000, 6.0, rng)
for i in range(1, len(idx)):
    if idx[i] == (idx[i - 1] + 1) % 200000:
        cur += 1
    else:
        runs.append(cur); cur = 1
print("   블록 길이 평균(목표 6):", round(sum(runs) / len(runs), 2), " 블록 수:", len(runs))

# ---------------------------------------------------------------- 3. 기대 칸
W6 = [0.01, 0.02, 0.03, 0.05, 0.075, 0.10]
W8 = [0.005, 0.01, 0.02, 0.03, 0.05, 0.075, 0.10, 0.15]
Q4_RULES = ["M", "A", "BAND25", "BAND50", "CAP150", "VOLT", "BH"]
TR_RULES = [f"{k}{L}" for k in ("MA", "TSMOM") for L in (3, 6, 9, 12)]
PAIRS5 = ["BTC-US_EQ", "BTC-US_BOND", "ETH-US_EQ", "ETH-US_BOND"]
wtag = lambda w: f"w{w * 100:g}"

names = {
    "Q2a": [f"{wtag(w)}_{rb}" for w in W6 for rb in ("M", "Q", "A")],
    "Q2b": [wtag(w) for w in W6],
    "Q3": [wtag(w) for w in W8],
    "Q4": [f"{r}_{wtag(w)}" for w in W6 for r in Q4_RULES],
    "Q5a": PAIRS5,
    "Q6a": [f"phase{k}" for k in (1, 2, 3, 4)],
    "Q6b": [f"BTC_{x}" for x in TR_RULES] + [f"ETH_{x}" for x in TR_RULES],
    "Q10": [f"{g}_{r}" for g in ("T0", "T1", "T2") for r in ("M", "Q", "A", "BAND50", "BH")],
}
samples = {"Q2a": ["S1_BTC", "S2"], "Q2b": ["S1_ETH", "S2"],
           "Q3": ["S1_BTC", "S2"], "Q4": ["S1_BTC", "S2"],
           "Q5a": ["S1_BTC"], "Q6a": ["S1_BTC"], "Q6b": ["S1"], "Q10": ["S1_BTC"]}
expected = [f"{q}/{s}/{n}" for q in names for s in samples[q] for n in names[q]]
s1 = [e for e in expected if "/S2/" not in e]
print()
print("3) 기대 칸")
print("   검정 칸(두 표본 합):", len(expected), " 첫 표본만:", len(s1),
      " 둘째 표본:", len(expected) - len(s1))
for q in names:
    print(f"   {q:4s} 칸 {len(names[q]):2d} x 표본 {len(samples[q])}")


def aggregate(got):
    exp = set(expected)
    missing, extra = sorted(exp - got), sorted(got - exp)
    if missing or extra:
        raise SystemExit(f"EXPECTED-CELL CHECK FAILED: missing {len(missing)} {missing[:1]}"
                         f" extra {len(extra)} {extra[:1]}")
    return len(exp)


got = set(expected)
print("   모두 있을 때      :", aggregate(got))
for label, g in (("하나 뺐을 때", got - {"Q3/S1_BTC/w5"}),
                 ("하나 더했을 때", got | {"Q3/S1_BTC/w20"}),
                 ("이름 하나 바꿨을 때", (got - {"Q4/S2/BH_w10"}) | {"Q4/S2/BH_w10b"})):
    try:
        aggregate(g)
    except SystemExit as e:
        print(f"   {label}:")
        print("      ", str(e))
