# analyze_tps.py
# TPS 분석 및 시각화
import pandas as pd
import matplotlib.pyplot as plt

plt.rcParams['font.family'] = 'Malgun Gothic'
plt.rcParams['axes.unicode_minus'] = False

def plot_tps(merged_summary):
    ax = plt.subplots(figsize=(8, 5))

    for team, group in merged_summary.groupby("team"):
        tps = group.groupby("users")["Throughput"].sum().reset_index()
        tps = tps.sort_values("users")
        ax.plot(tps["users"], tps["Throughput"], marker="o", label=team)

    ax.set_title("TPS 추이 (동시 사용자 수별)")
    ax.set_xlabel("동시 사용자 수 (명)")
    ax.set_ylabel("TPS (req/s)")
    ax.legend()

    plt.tight_layout()
    plt.savefig("output/tps_trend.png", dpi=150)
    plt.show(block=False)
    #plt.show()
    print("저장 완료: output/tps_trend.png")
