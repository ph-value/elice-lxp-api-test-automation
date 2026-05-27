from part2_load_analysis.analysis.analyze_stability import (
    plot_stddev,
    plot_error_rate,
    plot_p95_p99,
)
from part2_load_analysis.src.load_data import (
    load_team2_csv,
    load_team3_summary,
    load_team2_xml,
    load_team3_xlsx,
)
from part2_load_analysis.src.preprocess import (
    clean_team2,
    clean_team3,
    merge_teams,
    clean_raw,
)

df2 = load_team2_csv()
df3 = load_team3_summary()

df2_api, df2_total = clean_team2(df2)
df3_api, df3_total = clean_team3(df3)

merged_summary = merge_teams(df2_api, df3_api)

# P95/P99 계산은 개별 요청 단위 응답시간 데이터가 필요하므로
# CSV summary가 아닌 XML/XLSX Raw 데이터를 사용합니다.
df2_xml = load_team2_xml()
df3_xlsx = load_team3_xlsx()
merged_raw = clean_raw(df2_xml, df3_xlsx)

plot_stddev(merged_summary)
plot_error_rate(merged_summary)
plot_p95_p99(merged_raw)