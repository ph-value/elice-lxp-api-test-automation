# analyze_tps.py
# TPS 분석 및 시각화
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from ..src.paths import OUTPUT_DIR

plt.rcParams['font.family'] = 'Malgun Gothic'
plt.rcParams['axes.unicode_minus'] = False

#plt.style.use('seaborn-v0_8-muted')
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
    prop_cycle = plt.rcParams['axes.prop_cycle']
    colors_list = [p['color'] for p in prop_cycle]
    colors = {"team2": colors_list[0], "team3": colors_list[1]}
    
    for team, group in merged_summary.groupby("team"):
        tps = group.groupby("users")["Throughput"].sum().reset_index()
        tps = tps.sort_values("users")
        
        base = tps[tps["users"] == 10]["Throughput"].values[0]

        if base == 0:
            continue

        tps["efficiency"] = (tps["Throughput"] / (base * tps["users"] / 10)) * 100
        
        x = tps["users"] + offsets[team]
        ax.bar(x, tps["efficiency"], width=width, alpha=0.6, 
               color=colors[team], label=f"{team} 효율")
        ax.plot(tps["users"], tps["efficiency"], marker="o", 
                color=colors[team], linewidth=2)

    ax.axhline(y=80, color="red", linestyle="--", alpha=0.7, label="80% 기준선")
    ax.set_title("TPS 선형 확장 효율 (%)")
    ax.set_xlabel("동시 사용자 수 (명)")
    ax.set_ylabel("효율 (%)")
    ax.legend()

    plt.tight_layout()
    save_figure("tps_efficiency.png")
    plt.close()