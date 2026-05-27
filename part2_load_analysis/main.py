from part2_load_analysis.src.load_data import (
    load_team2_csv,
    load_team2_xml,
    load_team3_csv,
    load_team3_xlsx,
    load_team3_summary
)
from part2_load_analysis.src.preprocess import (
    clean_raw,
    clean_team2,
    clean_team3,
    merge_teams,
    save_processed,
)

# 요약 데이터 (CSV)
df2 = load_team2_csv()
df3 = load_team3_summary()

df2_api, df2_total = clean_team2(df2)
df3_api, df3_total = clean_team3(df3)

merged_summary = merge_teams(df2_api, df3_api)
save_processed(merged_summary, "merged_summary.csv")

# Raw 데이터 (XML / XLSX)
df2_xml  = load_team2_xml()
df3_xlsx = load_team3_xlsx()

merged_raw = clean_raw(df2_xml, df3_xlsx)
save_processed(merged_raw, "merged_raw.csv")

print("완료!")
print(f"  merged_summary: {merged_summary.shape}")
print(f"  merged_raw:     {merged_raw.shape}")

print("\n=== 2팀 TOTAL 지표 ===")
print(df2_total[["users", "Average", "Max", "Throughput", "Error %", "Std. Dev."]].sort_values("users").to_string(index=False))

print("\n=== 3팀 TOTAL 지표 ===")
print(df3_total[["users", "Average", "Max", "Throughput", "Error %", "Std. Dev."]].sort_values("users").to_string(index=False))