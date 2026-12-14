import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy import stats
import koreanize_matplotlib  # 한글 글꼴(나눔고딕) 자동 설정

src = "인구분석결과.xlsx"      # analyze_population.py로 만든 분석 결과
X, Y = "유소년(0-14세) 비율(%)", "노령(65세 이상) 비율(%)"

df = pd.read_excel(src, sheet_name="(1) 연령구조 비율")[["국가", "연도", X, Y]]


# 1) 통계량 계산: 피어슨 상관계수(r), 스피어만 순위상관, p값, 회귀식
def corr_stats(d, label):
    r, p = stats.pearsonr(d[X], d[Y])
    rho, p_s = stats.spearmanr(d[X], d[Y])
    reg = stats.linregress(d[X], d[Y])
    return {"구분": label, "표본 수(n)": len(d),
            "피어슨 r": round(r, 3), "피어슨 p값": round(p, 4),
            "결정계수 R²": round(r ** 2, 3),
            "스피어만 ρ": round(rho, 3), "스피어만 p값": round(p_s, 4),
            "회귀 기울기": round(reg.slope, 3), "회귀 절편": round(reg.intercept, 3)}


rows = [corr_stats(df, "전체(2000+2020)")]
for year in sorted(df["연도"].unique()):
    rows.append(corr_stats(df[df["연도"] == year], f"{year}년"))
result = pd.DataFrame(rows)

pd.set_option("display.width", 200)
print(result.to_string(index=False))

# 2) 산점도 + 회귀선
COLORS = {2000: "#257de0", 2020: "#f47230"}   # 2000년 파랑, 2020년 주황
TEXT, SUB, GRID = "#191919", "#666666", "#e5e5e5"

# 라벨이 겹치는 점만 위치 지정: (나라, 연도): (가로 이동, 세로 이동, 정렬)
LABEL_POS = {("미국", 2020): (-7, 0, "right"),
             ("포루투갈", 2000): (0, 10, "center"),
             ("몽골", 2000): (-7, 0, "right")}

fig, ax = plt.subplots(figsize=(8, 6), dpi=150)
for year, d in df.groupby("연도"):
    ax.scatter(d[X], d[Y], s=70, color=COLORS[year], label=f"{year}년",
               edgecolor="white", linewidth=1.5, zorder=3)
    # 점 옆에 나라 이름 (기본은 점 오른쪽, 겹치는 곳만 위치 지정)
    for _, row in d.iterrows():
        dx, dy, ha = LABEL_POS.get((row["국가"], year), (6, 0, "left"))
        ax.annotate(row["국가"], (row[X], row[Y]), xytext=(dx, dy), ha=ha, va="center",
                    textcoords="offset points", fontsize=8.5, color=TEXT)

all_ = result.iloc[0]
def p_fmt(p):
    return "p < 0.001" if p < 0.001 else f"p = {p:.3f}"
xs = np.linspace(df[X].min(), df[X].max(), 100)
ax.plot(xs, all_["회귀 기울기"] * xs + all_["회귀 절편"], color=SUB,
        linestyle="--", linewidth=1.5, zorder=2, label="회귀선(전체)")

ax.text(0.98, 0.97,
        f"피어슨 r = {all_['피어슨 r']:.3f} ({p_fmt(all_['피어슨 p값'])})\n"
        f"스피어만 ρ = {all_['스피어만 ρ']:.3f} ({p_fmt(all_['스피어만 p값'])})\n"
        f"R² = {all_['결정계수 R²']:.3f},  n = {all_['표본 수(n)']}",
        transform=ax.transAxes, ha="right", va="top", fontsize=9.5, color=TEXT,
        bbox=dict(boxstyle="round,pad=0.5", facecolor="white", edgecolor=GRID))

ax.set_xlabel("유소년(0-14세) 인구 비율 (%)", color=SUB)
ax.set_ylabel("노령(65세 이상) 인구 비율 (%)", color=SUB)
ax.set_title("유소년 비율과 노령 비율의 상관관계", loc="left", fontsize=14,
             fontweight="bold", color=TEXT, pad=12)
ax.grid(True, color=GRID, zorder=0)
ax.tick_params(colors=SUB)
for s in ["top", "right"]:
    ax.spines[s].set_visible(False)
for s in ["left", "bottom"]:
    ax.spines[s].set_color("#999999")
ax.legend(frameon=False, loc="lower left")

fig.tight_layout()
fig.savefig("상관분석_유소년_노령.png")
plt.close(fig)

# 3) 통계량 엑셀로 저장
with pd.ExcelWriter("상관분석결과.xlsx") as w:
    result.to_excel(w, sheet_name="통계량", index=False)
    df.to_excel(w, sheet_name="사용한 데이터", index=False)

print("\n저장 완료: 상관분석_유소년_노령.png, 상관분석결과.xlsx")