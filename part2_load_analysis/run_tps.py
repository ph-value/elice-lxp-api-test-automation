from src.load_data import *
from src.preprocess import *
from src.analyze_tps import *
import matplotlib.pyplot as plt

df2 = load_team2_csv()
df3 = load_team3_csv()

df2_api, df2_total = clean_team2(df2)
df3_api, df3_total = clean_team3(df3)

merged_summary = merge_teams(df2_api, df3_api)

plot_tps(merged_summary)
plot_tps_linearity(merged_summary)
plot_tps_efficiency(merged_summary)

plt.show()