import pandas as pd
import matplotlib.pyplot as plt
import koreanize_matplotlib  # 한글 글꼴(나눔고딕) 자동 설정

src = "인구분석결과.xlsx"      # analyze_population.py로 만든 분석 결과

dep = pd.read_excel(src, sheet_name="(2) 노년부양비")

COLORS = {2000: "#257de0", 2020: "#f47230"}   # 2000년 파랑, 2020년 주황
TEXT, SUB, GRID = "#191919", "#666666", "#e5e5e5"


def bar_compare(df, value_col, title, ylabel, out_png):
    # 국가 × 연도 표로 바꾸고, 2020년 값이 큰 나라부터 정렬
    t = df.pivot(index="국가", columns="연도", values=value_col)
    t = t.sort_values(2020, ascending=False)

    fig, ax = plt.subplots(figsize=(10, 5.5), dpi=150)
    x = range(len(t))
    w = 0.36                                     # 막대 두께
    for i, year in enumerate([2000, 2020]):
        pos = [p + (i - 0.5) * (w + 0.02) for p in x]
        bars = ax.bar(pos, t[year], width=w, color=COLORS[year], label=f"{year}년",
                      zorder=2)
        # 막대 끝에 값 표시 (글자는 검정 계열)
        ax.bar_label(bars, labels=[f"{v:.1f}" for v in t[year]],
                     padding=3, fontsize=8.5, color=TEXT)

    ax.set_xticks(list(x), t.index, fontsize=10, color=TEXT)
    ax.set_ylabel(ylabel, color=SUB)
    ax.set_title(title, loc="left", fontsize=14, fontweight="bold", color=TEXT, pad=14)
    ax.set_ylim(0, t.values.max() * 1.15)
    ax.yaxis.grid(True, color=GRID, zorder=0)
    ax.tick_params(axis="y", colors=SUB)
    ax.tick_params(axis="x", length=0)
    for s in ["top", "right", "left"]:
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color("#999999")
    ax.legend(frameon=False, loc="upper right", ncol=2)

    fig.tight_layout()
    fig.savefig(out_png)
    plt.close(fig)
    print("저장 완료:", out_png)


# 노령 부양비 그래프: 노년부양비(65세 이상 ÷ 15~64세 × 100)
bar_compare(dep, "노년부양비",
            "국가별 노년부양비: 2000년 vs 2020년",
            "생산연령인구 100명당 노인 수", "노년부양비_비교.png")