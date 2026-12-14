import pandas as pd

src = "연령분포자료_정리.xlsx"      # reshape_population.py로 만든 정리 파일
out = "인구분석결과.xlsx"

df = pd.read_excel(src)

# 연령 구간('0-4', '100+')의 시작 나이로 3개 연령집단 분류
start_age = df["연령"].astype(str).str.extract(r"(\d+)")[0].astype(int)
df["연령집단"] = pd.cut(start_age, bins=[-1, 14, 64, 200],
                     labels=["유소년(0-14세)", "생산연령(15-64세)", "노령(65세 이상)"])

# 국가·연도·인구구분별로 연령집단 인구 합계 (가로: 연령집단)
grp = (df.pivot_table(index=["국가", "연도", "인구구분"], columns="연령집단",
                      values="인구", aggfunc="sum", observed=True, sort=False))
grp["전체"] = grp.sum(axis=1)
total = grp.xs("총인구", level="인구구분")
male = grp.xs("남성인구", level="인구구분")
female = grp.xs("여성인구", level="인구구분")

# (1) 연령집단별 인구 구성비(%) = 집단 인구 / 전체 인구 × 100
share = total.copy()
for c in ["유소년(0-14세)", "생산연령(15-64세)", "노령(65세 이상)"]:
    share[c + " 비율(%)"] = (total[c] / total["전체"] * 100).round(2)

# (2) 노년부양비 = 65세 이상 인구 / 15~64세 인구 × 100
dep = pd.DataFrame({
    "생산연령인구(15-64세)": total["생산연령(15-64세)"],
    "노령인구(65세 이상)": total["노령(65세 이상)"],
    "노년부양비": (total["노령(65세 이상)"] / total["생산연령(15-64세)"] * 100).round(2),
})

# (3) 성비 = 남성 인구 / 여성 인구 × 100 (여성 100명당 남성 수)
sex = (male / female * 100).round(2)
sex.columns = [f"성비_{c}" for c in sex.columns]
sex = sex[["성비_전체", "성비_유소년(0-14세)", "성비_생산연령(15-64세)", "성비_노령(65세 이상)"]]
sex.insert(0, "남성인구", male["전체"])
sex.insert(1, "여성인구", female["전체"])

with pd.ExcelWriter(out) as w:
    share.reset_index().to_excel(w, sheet_name="(1) 연령구조 비율", index=False)
    dep.reset_index().to_excel(w, sheet_name="(2) 노년부양비", index=False)
    sex.reset_index().to_excel(w, sheet_name="(3) 성비", index=False)

pd.set_option("display.width", 200)
print("[(1) 연령구조 비율(%)]")
print(share.filter(like="비율").to_string(), "\n")
print("[(2) 노년부양비]")
print(dep["노년부양비"].to_string(), "\n")
print("[(3) 성비]")
print(sex["성비_전체"].to_string())
print("\n저장 완료:", out)