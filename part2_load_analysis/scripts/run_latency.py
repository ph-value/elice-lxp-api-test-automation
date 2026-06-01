from part2_load_analysis.analysis.analyze_latency import (
    plot_latency_by_api,
    plot_latency_overall,
    plot_latency_max,
    plot_bottleneck,
)
from part2_load_analysis.src.load_data import load_team2_csv, load_team3_csv
from part2_load_analysis.src.preprocess import clean_team2, clean_team3, merge_teams
import pandas as pd

df2 = load_team2_csv()
df3 = load_team3_csv()

df2_api, df2_total = clean_team2(df2)
df3_api, df3_total = clean_team3(df3)

merged_summary = merge_teams(df2_api, df3_api)

# TOTAL 행 포함 (plot_latency_overall용)
merged_with_total = merge_teams(
    pd.concat([df2_api, df2_total], ignore_index=True),
    pd.concat([df3_api, df3_total], ignore_index=True)
)

plot_latency_by_api(merged_summary)
plot_latency_overall(merged_with_total)  # TOTAL 행 기준
plot_latency_max(merged_summary)
plot_bottleneck(merged_summary)