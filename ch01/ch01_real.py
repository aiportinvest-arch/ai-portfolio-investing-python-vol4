"""1장 실제 자료로: 봉인 해시 재계산, 엔진 코드 지문, 표본 길이, 기대 칸, 저장된 라벨.

원본 폴더(book8_digital_asset)는 환경 변수 DIGITAL_ROOT 로 받는다. 읽기만 한다.
run8.py 의 main/null/repro 는 부르지 않는다(파일을 쓴다). aggregate 는 읽기만 한다.
"""
import collections
import glob
import hashlib
import json
import os
import re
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

import run8 as R          # noqa: E402  (core8·questions8·tax8 도 함께 읽힌다)
import latam8 as L        # noqa: E402


def load(*parts):
    with open(os.path.join(ROOT_ENV, *parts), encoding="utf-8") as fh:
        return json.load(fh)


def short(h):
    return hashlib.sha256(h).hexdigest()[:16]


VALUES = load("writing", "values", "results_values_plus.json")
reg = VALUES["meta"]["reg"]

# ---------------------------------------------------------------- 1. 봉인 해시 재계산
print("1) 등록 문서 해시 재계산 (키 정렬·ensure_ascii=False·기본 구분자, 앞 16자리)")
files = {"design": "book8_design_spec_v1.json", "A": "book8_addendum_A_v1.json",
         "A0": "book8_addendum_A0_v1.json", "A2": "book8_addendum_A2_v1.json",
         "B": "book8_addendum_B_v1.json", "B2": "book8_addendum_B2_v1.json",
         "TC": "book8_value_TC_v1.json", "TC2": "book8_value_TC2_v1.json"}
print(f"   {'문서':6s} {'재계산':16s}  {'책 meta':16s}  일치   파일 바이트 해시")
for k, f in files.items():
    with open(os.path.join(ROOT_ENV, "prereg", f), "rb") as fh:
        raw = fh.read()
    spec = json.loads(raw.decode("utf-8"))
    h = short(json.dumps(spec, sort_keys=True, ensure_ascii=False).encode("utf-8"))
    book = reg.get(k)
    same = "-" if book is None else str(h == book)
    print(f"   {k:6s} {h}  {book or '(없음)':16s}  {same:5s}  {short(raw)}")

# ---------------------------------------------------------------- 2. 엔진 코드 지문
print()
print("2) 지금 engine8 코드 지문 대 등록 B2 의 code_sha256_now")
b2 = load("prereg", "book8_addendum_B2_v1.json")
a1 = load("prereg", "book8_addendum_A_v1.json")
for name, want in sorted(b2["code_sha256_now"].items()):
    p = os.path.join(ROOT_ENV, "engine8", name)
    with open(p, "rb") as fh:
        now = hashlib.sha256(fh.read()).hexdigest()
    inA = a1["code_sha256"].get(name, "")
    note = "  <- A 뒤에 바뀜" if inA and inA != want else ""
    print(f"   {name:22s} 일치 {now == want!s:5s}  B2 {want[:12]}"
          f"  등록 A 때 {inA[:12] or '(없음)':12s}{note}")

# ---------------------------------------------------------------- 3. 질문표와 표본
print()
print("3) run8.QS 와 표본 길이")
for q, v in R.QS.items():
    print(f"   {q:4s} qi={v['qi']:2d} 잣대={v['sesoi']:<7g} 표본={v['samples']}")
p = R.panel()
for sn in R.SAMPLES:
    X, cal, idx = R.sample(sn, p)
    print(f"   {sn:7s} {idx[0]:%Y-%m}~{idx[-1]:%Y-%m}  {len(X)}개월"
          f"  첫 달 지수 {cal[0]} (0=1월)")
stress = int(R.sample("S1_BTC", p)[0][:, 5].sum())
print("   스트레스 달(주식 고점 대비 -10% 이하) S1_BTC 안:", stress)

# ---------------------------------------------------------------- 4. 기대 칸 대조
print()
print("4) 기대 칸 대조 (results8/main 을 읽기만 한다)")
e8, e13 = R.expected_cells(), L.expected()
print("   run8.expected_cells():", len(e8), " latam8.expected():", len(e13),
      " 합:", len(e8) + len(e13))
try:
    print("   run8.aggregate('main') ->", R.aggregate("main"))
except SystemExit as ex:
    msg = str(ex)
    print("   run8.aggregate('main') 멈춤:", " ".join(re.sub(r"\[[^\]]*\]", "", msg).split()))
    print("      더 있는 첫 칸:", msg.split("extra")[1].split("'")[1])
print("   latam8.aggregate('main') ->", L.aggregate("main"))
base = os.path.join(ROOT_ENV, "results8", "main")
got = set()
for f in glob.glob(os.path.join(base, "*", "*", "*.json")):
    got.add(os.path.relpath(f, base)[:-5].replace("\\", "/"))
exp = set(e8) | set(e13)
print("   두 목록 합 대 폴더:", len(exp), "대", len(got),
      " 빠짐", len(exp - got), " 더 있음", len(got - exp))
cnt = sorted(collections.Counter(c.split("/")[0] for c in got).items())
print("   묶음별:", ", ".join(f"{k} {n}" for k, n in cnt[:7]))
print("          ", ", ".join(f"{k} {n}" for k, n in cnt[7:]))

# ---------------------------------------------------------------- 5. 저장된 라벨
print()
print("5) 저장된 최종 라벨(첫 표본 파일의 final_label)")
tot = collections.Counter()
for q in list(R.QS) + ["Q13"]:
    first = R.QS[q]["samples"][0] if q in R.QS else "S_L2016"
    up = dn = n = 0
    for f in glob.glob(os.path.join(base, q, first, "*.json")):
        with open(f, encoding="utf-8") as fh:
            r = json.load(fh)
        lab = r.get("final_label", r.get("label", 0))
        n += 1; up += lab > 0; dn += lab < 0
    tot["n"] += n; tot["up"] += up; tot["dn"] += dn
    bk = VALUES["count"][q]
    print(f"   {q:4s} 칸 {n:3d}  위 {up}  아래 {dn}"
          f"   책 count: 칸 {bk['cells']} 위 {bk['up']} 아래 {bk['down']}")
s1 = VALUES["meta"]["cells"]["s1tests"]
print(f"   합: 칸 {tot['n']}  위 {tot['up']}  아래 {tot['dn']}   (책 meta s1tests = {s1})")

# ---------------------------------------------------------------- 6. 귀무 수락 시험 기록
print()
print("6) 귀무 수락 시험(저장된 기록): 거짓 판정이 하나라도 난 합성 역사의 최대 비율")
for q, v in sorted(VALUES["null"].items()):
    lim = {500: 33, 1000: 62}.get(v["R"])
    print(f"   {q:4s} R={v['R']:4d}  최대 {v['max_k']:2d}건 = {v['max_rate']:.3f}"
          f"  통과 한도 {lim}건")
nm = VALUES.get("nullmax", {})
print("   nullmax:", {k: (round(x, 4) if isinstance(x, float) else x) for k, x in nm.items()})
