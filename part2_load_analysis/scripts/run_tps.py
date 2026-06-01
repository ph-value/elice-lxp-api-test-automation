from part2_load_analysis.analysis.analyze_tps import (
    plot_tps,
    plot_tps_efficiency,
    plot_tps_linearity,
)
from part2_load_analysis.src.load_data import load_team2_csv, load_team3_csv
from part2_load_analysis.src.preprocess import clean_team2, clean_team3, merge_teams
import pandas as pd

df2 = load_team2_csv()
df3 = load_team3_csv()

df2_api, df2_total = clean_team2(df2)
df3_api, df3_total = clean_team3(df3)

merged_summary = merge_teams(df2_api, df3_api)

# TOTAL 행 포함 (TPS 분석용)
merged_with_total = merge_teams(
    pd.concat([df2_api, df2_total], ignore_index=True),
    pd.concat([df3_api, df3_total], ignore_index=True)
)

plot_tps(merged_with_total)
plot_tps_linearity(merged_with_total)
plot_tps_efficiency(merged_with_total)