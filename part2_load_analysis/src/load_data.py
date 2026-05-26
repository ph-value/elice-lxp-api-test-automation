import pandas as pd
import xml.etree.ElementTree as ET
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

def load_team2_xml():
    user_counts = [10, 30, 50, 70, 100]
    dfs = []

    for users in user_counts:
        path = BASE_DIR / "data" / "team2_results" / f"result{users}.xml"
        tree = ET.parse(path)
        root = tree.getroot()

        rows = []
        for sample in root.findall("httpSample"):
            rows.append({
                "label":            sample.get("lb"),
                "response_time_ms": int(sample.get("t")),
                "latency_ms":       int(sample.get("lt")),
                "connect_time_ms":  int(sample.get("ct")),
                "timestamp_ms":     int(sample.get("ts")),
                "success":          sample.get("s") == "true",
                "response_code":    sample.get("rc"),
            })

        df = pd.DataFrame(rows)
        df["users"] = users
        dfs.append(df)

    return pd.concat(dfs, ignore_index=True)


def load_team3_xlsx():
    user_counts = [10, 30, 50, 70, 100]
    dfs = []

    for users in user_counts:
        path = BASE_DIR / "data" / "team3_results" / f"test{users}.xlsx"
        df = pd.read_excel(path)

        # 필요한 컬럼만 추리고 이름 통일
        df = df[["lb", "t", "lt", "ct", "ts", "s", "rc"]].rename(columns={
            "lb": "label",
            "t":  "response_time_ms",
            "lt": "latency_ms",
            "ct": "connect_time_ms",
            "ts": "timestamp_ms",
            "s":  "success",
            "rc": "response_code",
        })

        df["users"] = users
        dfs.append(df)

    return pd.concat(dfs, ignore_index=True)

