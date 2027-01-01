"""Chapter 21, exercise answers (standard library)."""
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")

# 1. 32% when saving, 22% at withdrawal: pre-tax 100, doubling
print("1) traditional", round(100 * 2 * (1 - 0.22), 1),
      "Roth-type", round(100 * (1 - 0.32) * 2, 1))

# 2. 4.5% after tax, 25% withdrawal tax
print("2) gross rate", f"{0.045 / (1 - 0.25):.2%}")

# 3. look only at the country part of the name
#    (non-English words as \u escapes)
RX_US = re.compile(r"United States|\ubbf8\uad6d|Estados Unidos"
                   r"|401\(k\)|\bIRA\b")
RX_KR = re.compile(r"Korea|\ud55c\uad6d|Corea|\ud1f4\uc9c1"
                   r"|\bIRP\b|\bDC\b|\uc5f0\uae08\uc800\ucd95")
CTRY = {"Washington DC": "us", "United States": "us", "Estados Unidos": "us",
        "Korea": "kr", "Corea": "kr"}


def old(s):
    if RX_US.search(s):
        return "us"
    return "kr" if RX_KR.search(s) else "la"


def new(s):
    head = s.split("—")[0].strip()    # 'country — system'
    return CTRY.get(head, "la")


for s in ("United States — 401(k)", "Korea — DC and IRP",
          "Washington DC — public plan", "Puerto Rico — IRA",
          "Uruguay — AFAP", "Colombia, Peru"):
    print(f"3) {s:<28} now {old(s)}  fixed {new(s)}")

# 4. what tables[0] becomes if the Chile table is dropped
ch23 = [["Fund", "Equities, minimum", "Equities, maximum"],
        ["What was compared", "What the evidence says",
         "The yardstick this verdict relies on"]]
print("4) tables[0] header now:", ch23[0])
print("   without the Chile table:", ch23[1:][0])
