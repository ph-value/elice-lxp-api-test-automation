# analyze_tps.py
# TPS 분석 및 시각화
import pandas as pd
import matplotlib.pyplot as plt

plt.rcParams['font.family'] = 'Malgun Gothic'
plt.rcParams['axes.unicode_minus'] = False

def plot_tps(merged_summary):
    fig, ax = plt.subplots(figsize=(8, 5))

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
    
def plot_tps_linearity(merged_summary):
    fig, ax = plt.subplots(figsize=(8, 5))

    for team, group in merged_summary.groupby("team"):
        tps = group.groupby("users")["Throughput"].sum().reset_index()
        tps = tps.sort_values("users")

        # 실측 TPS
        ax.plot(tps["users"], tps["Throughput"], marker="o", label=f"{team} 실측")

        # 이상적 선형 (10명 기준으로 비례 계산)
        base = tps[tps["users"] == 10]["Throughput"].values[0]
        tps["ideal"] = base * tps["users"] / 10
        ax.plot(tps["users"], tps["ideal"], marker="", linestyle="--", alpha=0.5, label=f"{team} 이상적")

    ax.set_title("TPS 선형 확장 여부")
    ax.set_xlabel("동시 사용자 수 (명)")
    ax.set_ylabel("TPS (req/s)")
    ax.legend()

    plt.tight_layout()
    plt.savefig("output/tps_linearity.png", dpi=150)
    plt.show(block=False)
    #plt.show()
    print("저장 완료: output/tps_linearity.png")
    
def plot_tps_efficiency(merged_summary):
    fig, ax = plt.subplots(figsize=(8, 5))

    for team, group in merged_summary.groupby("team"):
        tps = group.groupby("users")["Throughput"].sum().reset_index()
        tps = tps.sort_values("users")

        # 효율 계산 (10명 기준 대비 %)
        base = tps[tps["users"] == 10]["Throughput"].values[0]
        tps["efficiency"] = (tps["Throughput"] / (base * tps["users"] / 10)) * 100

        ax.plot(tps["users"], tps["efficiency"], marker="o", label=team)

        # 변곡점 표시 (효율이 가장 낮은 구간)
        min_idx = tps["efficiency"].idxmin()
        min_users = tps.loc[min_idx, "users"]
        min_eff = tps.loc[min_idx, "efficiency"]
        ax.annotate(
            f"변곡점\n{min_users}명 ({min_eff:.1f}%)",
            xy=(min_users, min_eff),
            xytext=(min_users + 5, min_eff - 10),
            arrowprops=dict(arrowstyle="->", color="red"),
            color="red",
            fontsize=9
        )

    ax.axhline(y=80, color="red", linestyle="--", alpha=0.7, label="80% 기준선")
    ax.set_title("TPS 선형 확장 효율 (%)")
    ax.set_xlabel("동시 사용자 수 (명)")
    ax.set_ylabel("효율 (%)")
    ax.legend()

    plt.tight_layout()
    plt.savefig("output/tps_efficiency.png", dpi=150)
    plt.show(block=False)
    print("저장 완료: output/tps_efficiency.png")