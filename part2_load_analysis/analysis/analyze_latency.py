# analyze_latency.py
# Latency 분석 및 시각화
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

def plot_latency_by_api(merged_summary):
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))

    for ax, (team, group) in zip(axes, merged_summary.groupby("team")):
        for label, api_group in group.groupby("Label"):
            api_group = api_group.sort_values("users")
            ax.plot(api_group["users"], api_group["Average"], marker="o", label=label)

        ax.axhline(y=500, color="orange", linestyle="--", alpha=0.7, label="Warning (500ms)")
        ax.axhline(y=1000, color="red", linestyle="--", alpha=0.7, label="Fail (1000ms)")
        ax.set_title(f"{team} - API별 평균 응답시간")
        ax.set_ylim(0, 1100)
        ax.set_yticks([0, 200, 400, 600, 800, 1000])
        ax.set_xlabel("동시 사용자 수 (명)")
        ax.set_ylabel("평균 응답시간 (ms)")
        ax.legend(fontsize=8)

    plt.tight_layout()
    save_figure("latency_by_api.png")
    plt.close()

def plot_latency_overall(merged_summary):
    fig, ax = plt.subplots(figsize=(8, 5))

    for team, group in merged_summary.groupby("team"):
        avg = group.groupby("users")["Average"].mean().reset_index()
        avg = avg.sort_values("users")
        ax.plot(avg["users"], avg["Average"], marker="o", label=team)

    ax.axhline(y=500, color="orange", linestyle="--", alpha=0.7, label="Warning (500ms)")
    ax.axhline(y=1000, color="red", linestyle="--", alpha=0.7, label="Fail (1000ms)")
    ax.set_title("전체 평균 응답시간 추이")
    ax.set_xlabel("동시 사용자 수 (명)")
    ax.set_ylabel("평균 응답시간 (ms)")
    ax.legend()

    plt.tight_layout()
    save_figure("latency_overall.png")
    plt.close()

def plot_latency_max(merged_summary):
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))

    for ax, (team, group) in zip(axes, merged_summary.groupby("team")):
        for label, api_group in group.groupby("Label"):
            api_group = api_group.sort_values("users")
            ax.plot(api_group["users"], api_group["Max"], marker="o", label=label)

        ax.axhline(y=2000, color="orange", linestyle="--", alpha=0.7, label="Warning (2000ms)")
        ax.axhline(y=5000, color="red", linestyle="--", alpha=0.7, label="Fail (5000ms)")
        ax.set_title(f"{team} - API별 Max 응답시간")
        ax.set_ylim(0, 1100)
        ax.set_yticks([0, 200, 400, 600, 800, 1000])
        ax.set_xlabel("동시 사용자 수 (명)")
        ax.set_ylabel("Max 응답시간 (ms)")
        ax.legend(fontsize=8)

    plt.tight_layout()
    save_figure("latency_max.png")
    plt.close()

def plot_bottleneck(merged_summary):
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))

    for ax, (team, group) in zip(axes, merged_summary.groupby("team")):
        df_100 = group[group["users"] == 100].groupby("Label")["Average"].mean()
        df_100 = df_100.sort_values(ascending=False)

        ax.bar(df_100.index, df_100.values)
        ax.axhline(y=500, color="orange", linestyle="--", alpha=0.7, label="Warning (500ms)")
        ax.axhline(y=1000, color="red", linestyle="--", alpha=0.7, label="Fail (1000ms)")
        ax.set_title(f"{team} - 병목 API 순위 (@100명)")
        ax.set_xlabel("API")
        ax.set_ylabel("평균 응답시간 (ms)")
        ax.set_ylim(0, 1100)
        ax.set_yticks([0, 200, 400, 600, 800, 1000])
        ax.tick_params(axis="x", rotation=30)
        ax.legend()

    plt.tight_layout()
    save_figure("bottleneck.png")
    plt.close()