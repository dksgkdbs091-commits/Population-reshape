import sys, unicodedata
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
import koreanize_matplotlib  # 한글 글꼴(나눔고딕) 자동 설정

src = "연령분포자료_정리.xlsx"      # reshape_population.py로 만든 정리 파일

COLORS = {"남성인구": "#257de0", "여성인구": "#f47230"}   # 남성 파랑, 여성 주황
TEXT, SUB, GRID = "#191919", "#666666", "#e5e5e5"

df = pd.read_excel(src)
df["국가"] = df["국가"].map(lambda s: unicodedata.normalize("NFC", s))
ages = list(dict.fromkeys(df["연령"]))          # '0-4' ~ '100+' (원래 순서)
countries = list(dict.fromkeys(df["국가"]))

# 1) 나라 지정: 실행할 때 적은 나라 이름, 없으면 직접 입력받기
names = sys.argv[1:]
if not names:
    print("나라 목록:", ", ".join(countries))
    names = input("그릴 나라를 입력하세요 (여러 개는 띄어쓰기): ").split()


def pyramid(country):
    d = df[(df["국가"] == country) & (df["인구구분"] != "총인구")]
    years = sorted(d["연도"].unique())

    # 나라 인구 규모에 맞춰 단위 자동 선택
    vmax = d["인구"].max()
    unit, div = ("만 명", 10000) if vmax >= 100000 else ("천 명", 1000) if vmax >= 1000 else ("명", 1)
    lim = vmax / div * 1.18

    fig, axes = plt.subplots(1, len(years), figsize=(6 * len(years), 7), dpi=150, sharey=True)
    if len(years) == 1:
        axes = [axes]

    for ax, year in zip(axes, years):
        t = d[d["연도"] == year].pivot(index="연령", columns="인구구분", values="인구").reindex(ages) / div
        y = range(len(ages))
        # 남성은 왼쪽(음수), 여성은 오른쪽(양수)
        ax.barh(y, -t["남성인구"], height=0.8, color=COLORS["남성인구"], label="남성", zorder=2)
        ax.barh(y, t["여성인구"], height=0.8, color=COLORS["여성인구"], label="여성", zorder=2)

        ax.set_xlim(-lim, lim)
        ax.axvline(0, color="#999999", linewidth=0.8, zorder=3)
        ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{abs(v):,.0f}"))
        ax.xaxis.grid(True, color=GRID, zorder=0)
        ax.set_yticks(list(y), ages, fontsize=8.5, color=TEXT)
        ax.tick_params(axis="x", colors=SUB, labelsize=8.5)
        ax.tick_params(axis="y", length=0)
        ax.set_xlabel(f"인구 ({unit})", color=SUB)
        ax.set_title(f"{year}년", fontsize=13, fontweight="bold", color=TEXT)
        for s in ["top", "right", "left"]:
            ax.spines[s].set_visible(False)
        ax.spines["bottom"].set_color("#999999")

        # 남성·여성 총인구를 위쪽에 표시
        tot_m, tot_f = t["남성인구"].sum(), t["여성인구"].sum()
        ax.text(-lim * 0.97, len(ages) - 0.2, f"남성 {tot_m:,.0f}{unit.replace(' 명', '')}명",
                ha="left", va="top", fontsize=9, color=TEXT)
        ax.text(lim * 0.97, len(ages) - 0.2, f"여성 {tot_f:,.0f}{unit.replace(' 명', '')}명",
                ha="right", va="top", fontsize=9, color=TEXT)

    axes[-1].legend(frameon=False, loc="lower right")
    fig.suptitle(f"{country} 인구피라미드", x=0.02, ha="left", fontsize=15,
                 fontweight="bold", color=TEXT)
    fig.tight_layout()

    out = f"인구피라미드_{country}.png"
    fig.savefig(out)
    plt.close(fig)
    print("저장 완료:", out)


for name in names:
    name = unicodedata.normalize("NFC", name)
    if name not in countries:
        print(f"'{name}'은(는) 자료에 없습니다. 가능한 나라: {', '.join(countries)}")
        continue
    pyramid(name)