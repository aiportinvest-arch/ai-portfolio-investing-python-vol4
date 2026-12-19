"""29장 그림: 저장 결과(X_vj.json)와 이 판의 민감도 결과(_work/ch29/sens.json)를 그린다.

사용: DIGITAL_ROOT 환경 변수(book8_digital_asset 폴더). 원본 폴더는 읽기만 한다.
"""
import json
import os
import sys

ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV:
    print("원본 엔진이 없으면 out/ 의 출력을 읽으세요(DIGITAL_ROOT 미지정).")
    sys.exit(0)
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
FIGS = os.path.join(HERE, "..", "figs")
FD = os.environ.get("FONT_DIR", "")          # NotoSansKR-400/700.ttf 가 있는 폴더
for w in ("400", "700"):
    if os.path.isfile(os.path.join(FD, f"NotoSansKR-{w}.ttf")):
        font_manager.fontManager.addfont(os.path.join(FD, f"NotoSansKR-{w}.ttf"))
plt.rcParams.update({"font.family": "Noto Sans KR", "font.size": 11, "axes.titlesize": 13.5, "axes.titleweight": "bold",
                     "axes.unicode_minus": False, "figure.dpi": 200})
BLUE, GRAY, RED, GREEN, OCHRE = "#1f4e9c", "#6b7280", "#c0392b", "#2e8b57", "#b8860b"

vj = json.load(open(os.path.join(ROOT_ENV, "results8", "main_x", "X_vj.json"), encoding="utf-8"))
sens = json.load(open(os.path.join(HERE, "..", "_work", "ch29", "sens.json"), encoding="utf-8"))

# 그림 29-1: 저장 결과, E 수준, 세금 0
rows = [("none", "btc", "충격 없음"), ("m300", "btc", "5년 전\n비트코인만"), ("m300", "joint", "5년 전\n주식 동반"),
        ("m366", "btc", "은퇴 첫해\n비트코인만"), ("m366", "joint", "은퇴 첫해\n주식 동반"), ("m480", "btc", "10년차\n비트코인만"), ("m480", "joint", "10년차\n주식 동반")]
v0 = [vj["shock"][a][b]["equal"]["w0"]["t0"]["p_short"] * 100 for a, b, _ in rows]
v5 = [vj["shock"][a][b]["equal"]["w5"]["t0"]["p_short"] * 100 for a, b, _ in rows]
fig, ax = plt.subplots(figsize=(6.4, 4.2))
x = range(len(rows))
ax.bar([i - 0.2 for i in x], v0, 0.4, color=GRAY, label="비트코인 0%")
ax.bar([i + 0.2 for i in x], v5, 0.4, color=BLUE, label="비트코인 5%")
for i, (a, b) in enumerate(zip(v0, v5)):
    ax.text(i - 0.2, a + 0.3, f"{a:.1f}", ha="center", fontsize=7.5, color=GRAY)
    ax.text(i + 0.2, b + 0.3, f"{b:.1f}", ha="center", fontsize=7.5, color=BLUE)
ax.set_xticks(list(x)); ax.set_xticklabels([r[2] for r in rows], fontsize=8)
ax.set_ylabel("부족이 있는 삶의 비중(%)"); ax.set_xlabel("충격 시점과 종류")
ax.set_title("정해진 시점의 손실: 비트코인이 주식만큼 벌 때")
ax.legend(frameon=False, fontsize=9); ax.set_ylim(0, 25)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout(); fig.savefig(os.path.join(FIGS, "ch29_1.png")); plt.close(fig)

# 그림 29-2: 충격 달을 옮김
m = sens["months"]; yrs = [(k - 360) / 12 for k in m]
fig, ax = plt.subplots(figsize=(6.4, 3.9))
ax.plot(yrs, [v * 100 for v in sens["B"]["joint_w5"]], "o-", color=RED, label="주식 동반, 비트코인 5%")
ax.plot(yrs, [v * 100 for v in sens["B"]["joint_w0"]], "s-", color=OCHRE, label="주식 동반, 비트코인 0%")
ax.plot(yrs, [v * 100 for v in sens["B"]["btc_w5"]], "^-", color=BLUE, label="비트코인만, 비트코인 5%")
ax.axhline(13.13, color=BLUE, lw=0.8, ls=":"); ax.axhline(9.51, color=GRAY, lw=0.8, ls=":")
ax.text(20.5, 12.65, "충격 없음 5%", fontsize=8, color=BLUE, ha="center"); ax.text(20.5, 9.65, "충격 없음 0%", fontsize=8, color=GRAY, ha="center"); ax.set_ylim(9, 22.5)
ax.axvline(0, color=GRAY, lw=0.8)
ax.set_xlabel("충격 시점(은퇴 시작부터 햇수, 음수는 은퇴 전)"); ax.set_ylabel("부족이 있는 삶의 비중(%)")
ax.set_title("충격이 언제 오느냐: 은퇴 즈음이 가장 아프다")
ax.legend(frameon=False, fontsize=8.5, loc="upper right", bbox_to_anchor=(1.0, 0.93)); ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout(); fig.savefig(os.path.join(FIGS, "ch29_2.png")); plt.close(fig)

# 그림 29-3: 크기·길이·비중
ws = [w * 100 for w in sens["weights"]]; A = sens["A"]; base = A["충격 없음"]
fig, ax = plt.subplots(figsize=(6.4, 3.9))
sty = [("BTC -50%", GREEN, "o"), ("BTC -70%", BLUE, "s"), ("BTC -90%", OCHRE, "^"), ("BTC -70% 석 달", "#5b3f8c", "D"), ("BTC -70%+주식 -20%", RED, "v")]
for nm, c, mk in sty:
    ax.plot(ws, [(a - b) * 100 for a, b in zip(A[nm], base)], marker=mk, color=c, label=nm)
ax.set_xlabel("비트코인 비중(%)"); ax.set_ylabel("충격 없음 대비 증가(%포인트)")
ax.set_title("은퇴 첫해 충격의 크기·길이·비중")
ax.legend(frameon=False, fontsize=8.5); ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout(); fig.savefig(os.path.join(FIGS, "ch29_3.png")); plt.close(fig)
print("그림 3장 저장: ch29_1.png ch29_2.png ch29_3.png")
