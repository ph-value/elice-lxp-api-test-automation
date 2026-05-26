import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).parent.parent  # src/ → part2_load_analysis/

def load_team2_csv():
    user_counts = [10, 30, 50, 70, 100]
    dfs = []

    for users in user_counts:
        path = BASE_DIR / "data" / "team2_results" / f"test{users}_result.csv"
        df = pd.read_csv(path)
        df["users"] = users
        dfs.append(df)

    return pd.concat(dfs, ignore_index=True)


def load_team3_csv():
    user_counts = [10, 30, 50, 70, 100]
    dfs = []

    for users in user_counts:
        path = BASE_DIR / "data" / "team3_results" / f"summary{users}_data.csv"
        df = pd.read_csv(path)
        df["users"] = users
        dfs.append(df)

    return pd.concat(dfs, ignore_index=True)