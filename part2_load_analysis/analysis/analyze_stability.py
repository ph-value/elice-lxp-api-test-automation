# analyze_stability.py
# Std.Dev / P95 / P99 안정성 분석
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

def plot_stddev(merged_summary):
    import numpy as np
    
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    LABELS = ['Auth', '1. 과목 정보', '2. 시험 입장', '3. 시험 시작', '4. 시험 제출', '5. 재응시']
    USERS = [10, 30, 50, 70, 100]

    matrices = {}
    for team, group in merged_summary.groupby("team"):
        matrix = []
        for label in LABELS:
            row = []
            for u in USERS:
                val = group[(group["Label"]==label) & (group["users"]==u)]["Std. Dev."]
                v = float(val.values[0]) if len(val) else np.nan
                row.append(np.nan if v == 0.0 else v)  # 0.0 → NaN
            matrix.append(row)
        matrices[team] = np.array(matrix)

    all_values = np.concatenate([matrix.ravel() for matrix in matrices.values()])
    vmin = np.floor(np.nanmin(all_values) / 10) * 10
    vmax = np.ceil(np.nanmax(all_values) / 10) * 10
    colorbar_ticks = np.arange(vmin, vmax + 10, 10)

    cmap = plt.cm.YlOrRd.copy()
    cmap.set_bad(color='lightgray')  # NaN은 회색

    for ax, (team, matrix) in zip(axes, matrices.items()):
        im = ax.imshow(matrix, cmap=cmap, aspect="auto", vmin=vmin, vmax=vmax)
        ax.set_xticks(range(len(USERS)))
        ax.set_xticklabels([f"{u}명" for u in USERS])
        ax.set_yticks(range(len(LABELS)))
        ax.set_yticklabels(LABELS)
        ax.set_title(f"{team} - API별 Std.Dev 히트맵")

        for i in range(len(LABELS)):
            for j in range(len(USERS)):
                v = matrix[i][j]
                if np.isnan(v):
                    ax.text(j, i, "N/A", ha="center", va="center", fontsize=9, color="gray")
                else:
                    ax.text(j, i, f"{v:.1f}", ha="center", va="center",
                            fontsize=9, color="white" if v > 40 else "black")

        plt.colorbar(im, ax=ax, label="표준편차 (ms)", ticks=colorbar_ticks)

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
