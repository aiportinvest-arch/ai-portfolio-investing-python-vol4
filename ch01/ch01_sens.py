"""1장 바꿔 돌리기: 설계 문서 하나를 직렬화 방식 여덟 가지로 해시한다.

공개된 a7792827d4924c9b 가 어느 방식에서만 나오는지 본다.

원본 경로는 DIGITAL_ROOT. prereg/book8_design_spec_v1.json 을 읽기만 한다.
"""
import hashlib
import itertools
import json
import os
import sys

ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV:
    print("원본 엔진이 없으면 out/ 의 출력을 읽으세요. (DIGITAL_ROOT 미설정)")
    sys.exit(0)
with open(os.path.join(ROOT_ENV, "prereg", "book8_design_spec_v1.json"), "rb") as fh:
    raw = fh.read()
spec = json.loads(raw.decode("utf-8"))
PUBLISHED = "a7792827d4924c9b"
print("공개된 설계 해시:", PUBLISHED)
print(f"{'sort_keys':10s}{'ensure_ascii':14s}{'구분자':12s}{'해시':18s}일치")
for sk, ea, sep in itertools.product((True, False), (False, True), ("기본", "촘촘")):
    kw = dict(sort_keys=sk, ensure_ascii=ea)
    if sep == "촘촘":
        kw["separators"] = (",", ":")
    h = hashlib.sha256(json.dumps(spec, **kw).encode("utf-8")).hexdigest()[:16]
    print(f"{str(sk):10s}{str(ea):14s}{sep:12s}{h:18s}{h == PUBLISHED}")
print()
print("파일 바이트 그대로:", hashlib.sha256(raw).hexdigest()[:16])
print("줄바꿈 하나 덧붙인 바이트:", hashlib.sha256(raw + b"\n").hexdigest()[:16])
n_chars = len(json.dumps(spec, sort_keys=True, ensure_ascii=False))
print("설계 문서의 최상위 키 수:", len(spec), " 문자 수(직렬화):", n_chars)
keys = sorted(spec)
for i in range(0, len(keys), 5):
    print("최상위 키:" if i == 0 else "          ", ", ".join(keys[i:i + 5]))
