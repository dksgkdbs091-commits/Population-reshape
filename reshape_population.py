import glob, unicodedata
import pandas as pd

# 폴더에 있는 엑셀 중 결과 파일(…정리.xlsx)이 아닌 것을 원본으로 사용
src = [f for f in glob.glob("*.xlsx")
       if "정리" not in unicodedata.normalize("NFC", f)][0]
out = "연령분포자료_정리.xlsx"       # 결과 파일 경로
print("원본 파일:", src)

# 1) 2줄짜리 헤더(국가명/연도/변수 + 연령대)를 건너뛰고 읽기
raw = pd.read_excel(src, header=None, skiprows=2)
ages = pd.read_excel(src, header=None, nrows=2).iloc[1, 3:].tolist()  # '0-4' ~ '100+'
raw.columns = ["국가", "연도", "인구구분"] + ages

# 2) 병합 셀 때문에 비어 있는 국가·연도를 위 값으로 채우기
raw[["국가", "연도"]] = raw[["국가", "연도"]].ffill()

# 3) 총인구는 원본에서 수식이라 값이 비어 있을 수 있으므로 남+여로 다시 계산
sex = raw[raw["인구구분"].isin(["남성인구", "여성인구"])]
total = sex.groupby(["국가", "연도"], sort=False)[ages].sum().reset_index()
total["인구구분"] = "총인구"
wide = pd.concat([total, sex], ignore_index=True)

# 4) 가로(연령대 칼럼) → 세로(연령, 인구)로 변환
long = wide.melt(id_vars=["국가", "연도", "인구구분"], value_vars=ages,
                 var_name="연령", value_name="인구")

# 5) 원래 순서대로 정렬: 국가 → 연도 → 총/남/여 → 연령
long["국가"] = pd.Categorical(long["국가"], categories=raw["국가"].unique(), ordered=True)
long["인구구분"] = pd.Categorical(long["인구구분"], ["총인구", "남성인구", "여성인구"], ordered=True)
long["연령"] = pd.Categorical(long["연령"], categories=ages, ordered=True)
long = long.sort_values(["국가", "연도", "인구구분", "연령"]).reset_index(drop=True)
long["연도"] = long["연도"].astype(int)
long["인구"] = long["인구"].astype(int)

long.to_excel(out, index=False)
print(long.head(), "\n총 행 수:", len(long))
