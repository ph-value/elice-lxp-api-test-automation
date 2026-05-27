from part2_load_analysis.analysis.analyze_latency import (
    plot_latency_by_api,
    plot_latency_overall,
    plot_latency_max,
    plot_bottleneck,
)
from part2_load_analysis.src.load_data import load_team2_csv, load_team3_summary
from part2_load_analysis.src.preprocess import clean_team2, clean_team3, merge_teams

df2 = load_team2_csv()
df3 = load_team3_summary()

df2_api, df2_total = clean_team2(df2)
df3_api, df3_total = clean_team3(df3)

merged_summary = merge_teams(df2_api, df3_api)

plot_latency_by_api(merged_summary)
plot_latency_overall(merged_summary)
plot_latency_max(merged_summary)
plot_bottleneck(merged_summary)