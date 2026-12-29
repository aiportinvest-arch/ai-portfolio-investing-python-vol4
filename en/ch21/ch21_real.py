"""Chapter 21, real files: run the account screen's own code (the
region patterns and the table extractor) on the three EPUB editions.

Chapters 21-23 use no engine8 calculation. Screen 6 is built by
build_digitallab.py from tables in the EPUB. This script does not
import that file (its top lines set paths and output); it takes only
RX_US, RX_KR and table_rows out of the source with ast. The EPUBs
are read only.

Set DIGITAL_ROOT to the book8_digital_asset folder. The site code
(book8_web) and the EPUBs (upload/...) are found next to it.
Nothing is written.
"""
import ast
import os
import re
import sys
import zipfile
from pathlib import Path

sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding="utf-8")
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV or not os.path.isdir(
        os.path.join(ROOT_ENV, "engine8")):
    print("Without the original engine, read the saved output.")
    sys.exit(0)
TOP = Path(ROOT_ENV).resolve().parent
WEB = TOP / "book8_web"


def pick(src_path, names):
    """Run only the named assignments and functions of a source."""
    tree = ast.parse(src_path.read_text(encoding="utf-8"))
    keep = []
    for node in tree.body:
        if (isinstance(node, ast.FunctionDef)
                and node.name in names):
            keep.append(node)
        elif isinstance(node, ast.Assign) and any(
                isinstance(t, ast.Name) and t.id in names
                for t in node.targets):
            keep.append(node)
    ns = {"re": re}
    mod = ast.Module(body=keep, type_ignores=[])
    exec(compile(mod, str(src_path), "exec"), ns)
    return ns, [(n.lineno, n.end_lineno) for n in keep]


site, lines = pick(WEB / "build_digitallab.py",
                   {"RX_US", "RX_KR", "table_rows"})
print("lines taken from build_digitallab.py:", lines)
# EPUB file names come from the EPUB dict in build_digital_site.py
bds = (WEB / "build_digital_site.py").read_text(encoding="utf-8")
pat = r'"(en|ko|es)": UP / "([^"]+)" / "([^"]+\.epub)"'
names = {k: (a, b) for k, a, b in re.findall(pat, bds)}
RX_US, RX_KR = site["RX_US"], site["RX_KR"]
table_rows = site["table_rows"]


def plain(s):
    return re.sub(r"<[^>]+>", "", s).strip()


def region(s):
    if RX_US.search(s):
        return "us"
    return "kr" if RX_KR.search(s) else "la"


def tables(lang, n):
    d, f = names[lang]
    z = zipfile.ZipFile(TOP / "upload" / d / f)
    return table_rows(z.read("OEBPS/%02d-00.xhtml" % n)
                      .decode("utf-8"))


for lang in ("ko", "en", "es"):
    tb = {n: tables(lang, n) for n in (21, 22, 23)}
    print(f"\n[{lang}] tables: ch21 {len(tb[21])},"
          f" ch22 {len(tb[22])}, ch23 {len(tb[23])}")
    shown = lang != "ko"      # ko: counts only
    if shown:
        for n, i in ((21, 0), (21, 1), (22, 0), (23, 0)):
            head = " | ".join(plain(c) for c in tb[n][i][0])
            print(f"  ch{n} tables[{i}]: {head[:48]}")
    cnt = {"us": 0, "kr": 0, "la": 0}
    for r in tb[21][1][1:]:
        g = region(plain(r[0]))
        cnt[g] += 1
        if shown:
            print(f"    {plain(r[0])} → {g}")
    print("  rows per region:", cnt)

# compare with the screen text saved when the site was captured
here = Path(__file__).resolve().parent.parent / "figs" / "txt"
if here.is_dir():
    print("\ncompare with captured screen text (English):")
    body = [plain(r[0]) for r in tables("en", 21)[1][1:]]
    for k in ("all", "us", "kr", "la"):
        txt = (here / f"t6_{k}.txt").read_text(encoding="utf-8")
        seen = [s for s in body if s in txt]
        want = [s for s in body if k == "all" or region(s) == k]
        print(f"  chip {k}: screen {len(seen)} rows,"
              f" pattern {len(want)} rows, same {seen == want}")
