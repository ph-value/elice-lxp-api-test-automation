from part2_load_analysis.analysis.analyze_stability import (
    plot_stddev,
    plot_error_rate,
    plot_p95_p99,
)
from part2_load_analysis.src.load_data import load_team2_csv, load_team3_summary
from part2_load_analysis.src.preprocess import clean_team2, clean_team3, merge_teams
import pandas as pd

from part2_load_analysis.src.paths import PROJECT_DIR

df2 = load_team2_csv()
df3 = load_team3_summary()

df2_api, df2_total = clean_team2(df2)
df3_api, df3_total = clean_team3(df3)

merged_summary = merge_teams(df2_api, df3_api)
merged_raw = pd.read_csv(PROJECT_DIR / "output" / "merged_raw.csv")

plot_stddev(merged_summary)
plot_error_rate(merged_summary)
plot_p95_p99(merged_raw)