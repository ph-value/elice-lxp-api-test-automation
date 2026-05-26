from src.load_data import load_team2_csv, load_team3_csv
from src.preprocess import clean_team2, clean_team3, merge_teams, save_processed

df2 = load_team2_csv()
# 전처리 전
#print("shape:", df2.shape)
#print()
#print("columns:", df2.columns.tolist())
#print()
#print(df2.head(10))

# 전처리 후
df2_api, df2_total = clean_team2(df2)

#print(df2_api["Label"].unique())  # Label이 깔끔해졌는지 확인
#print()
#print(f"API 행: {len(df2_api)}, TOTAL 행: {len(df2_total)}")


df3 = load_team3_csv()
#print(df3["Label"].unique())

df3_api, df3_total = clean_team3(df3)
#print(df3_api["Label"].unique())


merged = merge_teams(df2_api, df3_api)

print("shape:", merged.shape)
print()
print(merged[["team", "users", "Label", "Average"]].head(10)) # 상위 10팀

save_processed(merged, "merged_summary.csv")