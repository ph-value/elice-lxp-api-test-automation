# analyze_stability.py
# Std.Dev / P95 / P99 안정성 분석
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

def plot_stddev(merged_summary):
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))

    for ax, (team, group) in zip(axes, merged_summary.groupby("team")):
        for label, api_group in group.groupby("Label"):
            api_group = api_group.sort_values("users")
            ax.plot(api_group["users"], api_group["Std. Dev."], marker="o", label=label)

        ax.set_title(f"{team} - API별 Std.Dev 추이")
        ax.set_xlabel("동시 사용자 수 (명)")
        ax.set_ylabel("표준편차 (ms)")
        ax.legend(fontsize=8)

    plt.tight_layout()
    save_figure("stddev.png")
    plt.close()

def plot_error_rate(merged_summary):
    fig, ax = plt.subplots(figsize=(8, 5))

    for team, group in merged_summary.groupby("team"):
        err = group.groupby("users")["Error %"].mean().reset_index()
        err = err.sort_values("users")
        ax.plot(err["users"], err["Error %"], marker="o", label=team)

    ax.axhline(y=1, color="red", linestyle="--", alpha=0.7, label="기준선 (1%)")
    ax.set_title("Error Rate 추이")
    ax.set_xlabel("동시 사용자 수 (명)")
    ax.set_ylabel("Error Rate (%)")
    ax.legend()

    plt.tight_layout()
    save_figure("error_rate.png")
    plt.close()

def plot_p95_p99(merged_raw):
    fig, ax = plt.subplots(figsize=(10, 5))

    for team, group in merged_raw.groupby("team"):
        p95 = group.groupby("users")["response_time_ms"].quantile(0.95).reset_index()
        p99 = group.groupby("users")["response_time_ms"].quantile(0.99).reset_index()
        p95 = p95.sort_values("users")
        p99 = p99.sort_values("users")

        ax.plot(p95["users"], p95["response_time_ms"], marker="o", label=f"{team} P95")
        ax.plot(p99["users"], p99["response_time_ms"], marker="s", linestyle="--", label=f"{team} P99")

    ax.axhline(y=1000, color="red", linestyle="--", alpha=0.7, label="기준선 (1000ms)")
    ax.set_title("P95 / P99 응답시간 추이")
    ax.set_xlabel("동시 사용자 수 (명)")
    ax.set_ylabel("응답시간 (ms)")
    ax.legend()

    plt.tight_layout()
    save_figure("p95_p99.png")
    plt.close()