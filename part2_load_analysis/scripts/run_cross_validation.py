from part2_load_analysis.analysis.cross_validation import plot_cross_validation, plot_threshold_p95
from part2_load_analysis.src.load_data import load_team2_csv, load_team3_summary
from part2_load_analysis.src.preprocess import clean_team2, clean_team3, merge_teams
from part2_load_analysis.src.paths import PROJECT_DIR
import pandas as pd

df2 = load_team2_csv()
df3 = load_team3_summary()

df2_api, df2_total = clean_team2(df2)
df3_api, df3_total = clean_team3(df3)

merged_summary = merge_teams(df2_api, df3_api)
merged_raw = pd.read_csv(PROJECT_DIR / "output" / "merged_raw.csv")

plot_cross_validation(merged_summary)
plot_threshold_p95(merged_raw)