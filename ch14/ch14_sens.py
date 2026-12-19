"""14장 바꿔 돌리기: '장의 마지막 표 = 장부' 가정과 그림 캡션 읽기를 세 언어 전자책의 모든 장에서 점검하고,
기준일을 바꾸면 14장 표의 '남은 날짜'가 어떻게 줄어드는지 센다.

환경 변수 DIGITAL_ROOT(book8_digital_asset), 선택 DIGITAL_WEB(book8_web). 읽기만 한다.
"""

import datetime as dt
import os
import re
import sys

sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding="utf-8")
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV or not os.path.isdir(ROOT_ENV):
    print(
        "환경 변수 DIGITAL_ROOT(book8_digital_asset 폴더)가 없습니다. 원본 엔진이 없으면 out/ 의 출력을 읽으세요."
    )
    sys.exit(0)
WEB = os.environ.get("DIGITAL_WEB") or os.path.join(
    os.path.dirname(os.path.abspath(ROOT_ENV)), "book8_web"
)
if not os.path.isfile(os.path.join(WEB, "build_digitallab.py")):
    print(
        "사이트 빌드 폴더(book8_web)가 없습니다. 원본이 없으면 out/ 의 출력을 읽으세요."
    )
    sys.exit(0)
sys.path.insert(0, WEB)

import build_digitallab as BL  # noqa: E402

LEDGER_HEAD = {"ko": "무엇을 비교했나", "en": "What was compared", "es": "Qué se comparó"}


def main():
    print("[A] 장마다 마지막 표가 장부 머리('무엇을 비교했나' 3열)로 시작하는가")
    for lang in ("ko", "en", "es"):
        z, ch = BL.load(lang)
        heads = {n: (c["ledger"][0] if c["ledger"] else []) for n, c in ch.items()}
        ok = [n for n, h in heads.items() if len(h) == 3]
        notab = [n for n, c in ch.items() if not c["tables"]]
        odd = [n for n, h in heads.items() if h and len(h) != 3]
        first = {
            plain0 for plain0 in (BL.plain(h[0]) for h in heads.values() if len(h) == 3)
        }
        print(
            f"    {lang}: 장 {len(ch)}개, 3열 장부 {len(ok)}개, 표 없는 장 {notab}, 3열이 아닌 마지막 표 {odd}"
        )
        print(f"        3열 장부 첫 칸의 글: {sorted(first)}")
        alt_site = sum(1 for c in ch.values() for a, b in c["imgs"] if b)
        tags = [
            t
            for n in z.namelist()
            if re.fullmatch(r"OEBPS/\d\d-00\.xhtml", n) and not n.endswith("00-00.xhtml")
            for t in re.findall(r"<img[^>]*>", z.read(n).decode("utf-8"))
        ]
        alt_real = sum(1 for t in tags if re.search(r'alt="[^"]+"', t))
        print(
            f"        그림 {len(tags)}개: 빌드 정규식이 읽은 캡션 {alt_site}개, 실제로 alt 가 있는 그림 {alt_real}개"
        )

    print("\n[B] 기준일을 바꾸면 14장 나라별 표에서 '아직 오지 않은 날짜'가 몇 개인가")
    z, ch = BL.load("ko")
    dates = sorted(
        {
            d
            for r in ch[14]["tables"][0][1:]
            for cell in r
            for d in re.findall(r"\d{4}-\d{2}-\d{2}", BL.plain(cell))
        }
    )
    for ref in ("2026-10-08", "2026-10-31", "2026-11-07", "2026-12-19"):
        R = dt.date.fromisoformat(ref)
        left = [d for d in dates if dt.date.fromisoformat(d) > R]
        print(f"    기준일 {ref}: 남은 날짜 {len(left)}개 {left}")


if __name__ == "__main__":
    main()
