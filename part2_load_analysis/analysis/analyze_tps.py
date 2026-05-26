# analyze_tps.py
# TPS 분석 및 시각화
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from ..src.paths import OUTPUT_DIR

plt.rcParams['font.family'] = 'Malgun Gothic'
plt.rcParams['axes.unicode_minus'] = False


def save_figure(filename):
    OUTPUT_DIR.mkdir(exist_ok=True)
    path = OUTPUT_DIR / filename
    plt.savefig(path, dpi=150)
    print(f"저장 완료: {path}")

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
    save_figure("tps_trend.png")
    plt.close()
    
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
    save_figure("tps_linearity.png")
    plt.close()
    
def plot_tps_efficiency(merged_summary):
    fig, ax = plt.subplots(figsize=(10, 5))
    
    width = 3
    offsets = {"team2": -width/2, "team3": width/2}
    colors = {"team2": "#1f77b4", "team3": "#ff7f0e"}
    
    for team, group in merged_summary.groupby("team"):
        tps = group.groupby("users")["Throughput"].sum().reset_index()
        tps = tps.sort_values("users")
        
        base = tps[tps["users"] == 10]["Throughput"].values[0]
        tps["efficiency"] = (tps["Throughput"] / (base * tps["users"] / 10)) * 100
        
        x = tps["users"] + offsets[team]
        # 막대
        ax.bar(x, tps["efficiency"], width=width, alpha=0.6, 
               color=colors[team], label=f"{team} 효율")
        # 꺾은선
        ax.plot(tps["users"], tps["efficiency"], marker="o", 
                color=colors[team], linewidth=2)

        # 변곡점 표시
        for i in range(1, len(tps)):
            if tps["efficiency"].iloc[i] < tps["efficiency"].iloc[i-1]:
                inflection_users = tps["users"].iloc[i]
                inflection_eff = tps["efficiency"].iloc[i]
                ax.annotate(
                    f"변곡점\n{inflection_users}명 ({inflection_eff:.1f}%)",
                    xy=(inflection_users, inflection_eff),
                    xytext=(inflection_users + 5, inflection_eff - 10),
                    arrowprops=dict(arrowstyle="->", color="red"),
                    color="red",
                    fontsize=9
                )
                break

    ax.axhline(y=80, color="red", linestyle="--", alpha=0.7, label="80% 기준선")
    ax.set_title("TPS 선형 확장 효율 (%)")
    ax.set_xlabel("동시 사용자 수 (명)")
    ax.set_ylabel("효율 (%)")
    ax.legend()

    plt.tight_layout()
    save_figure("tps_efficiency.png")
    plt.close()
