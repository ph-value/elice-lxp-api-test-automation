# cross_validation.py
# 교차 검증 및 임계점 도출
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from ..src.paths import OUTPUT_DIR

plt.rcParams['font.family'] = 'Malgun Gothic'
plt.rcParams['axes.unicode_minus'] = False

def save_figure(filename):
    OUTPUT_DIR.mkdir(exist_ok=True)
    path = OUTPUT_DIR / filename
    plt.savefig(path, dpi=150)
    print(f"저장 완료: {path}")

def plot_cross_validation(merged_summary):
    LABELS = ['Auth', '1. 과목 정보', '2. 시험 입장', '3. 시험 시작', '4. 시험 제출', '5. 재응시']
    USERS = [10, 30, 50, 70, 100]

    fig, axes = plt.subplots(2, 3, figsize=(16, 10))
    axes = axes.flatten()

    for i, label in enumerate(LABELS):
        ax = axes[i]
        for team, group in merged_summary.groupby("team"):
            sub = group[group["Label"] == label].sort_values("users")
            ax.plot(sub["users"], sub["Average"], marker="o", label=f"{team}")

        ax.axhline(y=500, color="orange", linestyle="--", alpha=0.7, label="Warning (500ms)")
        ax.axhline(y=1000, color="red", linestyle="--", alpha=0.7, label="Fail (1000ms)")
        ax.set_ylim(0, 1100)  # Y축 고정
        ax.set_yticks([0, 200, 400, 600, 800, 1000])
        ax.set_title(label)
        ax.set_xlabel("동시 사용자 수 (명)")
        ax.set_ylabel("평균 응답시간 (ms)")
        ax.legend(fontsize=8)

    plt.suptitle("2팀 vs 3팀 API별 평균 응답시간 교차 검증", fontsize=14, fontweight="bold")
    plt.tight_layout()
    save_figure("cross_validation.png")
    plt.close()


def plot_threshold_p95(merged_raw):
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    PREDICT_USERS = list(range(10, 1001, 10))

    for col, (team, group) in enumerate(merged_raw.groupby("team")):
        p95 = group.groupby("users")["response_time_ms"].quantile(0.95).reset_index()
        p95 = p95.sort_values("users")
        p95.columns = ["users", "p95"]

        coeffs = np.polyfit(p95["users"], p95["p95"], 1)
        slope, intercept = coeffs[0], coeffs[1]
        predicted = [slope * u + intercept for u in PREDICT_USERS]

        warn_users = (500 - intercept) / slope
        fail_users = (1000 - intercept) / slope

        # 위: 실측 구간 (0~100명)
        ax1 = axes[0][col]
        ax1.plot(p95["users"], p95["p95"], marker="o", label="P95 실측값", zorder=5)
        ax1.axhline(y=500, color="orange", linestyle="--", alpha=0.7, label="Warning (500ms)")
        ax1.axhline(y=1000, color="red", linestyle="--", alpha=0.7, label="Fail (1000ms)")
        ax1.set_title(f"{team} - P95 실측 구간 (0~100명)")
        ax1.set_xlabel("동시 사용자 수 (명)")
        ax1.set_ylabel("P95 응답시간 (ms)")
        ax1.set_xlim(0, 110)
        ax1.set_ylim(0, 600)
        ax1.legend(fontsize=8)

        # 아래: 예측 구간 (0~1000명)
        ax2 = axes[1][col]
        ax2.plot(p95["users"], p95["p95"], marker="o", label="P95 실측값", zorder=5)
        ax2.plot(PREDICT_USERS, predicted, linestyle="--", color="gray", label="예측 추세선")
        ax2.axhline(y=500, color="orange", linestyle="--", alpha=0.7, label="Warning (500ms)")
        ax2.axhline(y=1000, color="red", linestyle="--", alpha=0.7, label="Fail (1000ms)")

        if 0 < warn_users < 1000:
            ax2.axvline(x=warn_users, color="orange", linestyle=":", alpha=0.7)
            ax2.text(warn_users + 5, 520, f'Warning\n{warn_users:.0f}명', color="orange", fontsize=8)
        if 0 < fail_users < 1000:
            ax2.axvline(x=fail_users, color="red", linestyle=":", alpha=0.7)
            ax2.text(fail_users + 5, 1020, f'Fail\n{fail_users:.0f}명', color="red", fontsize=8)

        ax2.set_title(f"{team} - P95 임계점 예측 (0~1000명)")
        ax2.set_xlabel("동시 사용자 수 (명)")
        ax2.set_ylabel("P95 응답시간 (ms)")
        ax2.set_xlim(0, 1000)
        ax2.set_ylim(0, 1100)
        ax2.legend(fontsize=8)

    plt.suptitle("P95 기반 임계점 예측", fontsize=14, fontweight="bold")
    plt.tight_layout()
    save_figure("threshold_p95.png")
    plt.close()