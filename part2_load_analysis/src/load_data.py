import pandas as pd
import xml.etree.ElementTree as ET

from .paths import TEAM2_DATA_DIR, TEAM3_DATA_DIR

def load_team2_csv():
    user_counts = [10, 30, 50, 70, 100]
    dfs = []

    for users in user_counts:
        path = TEAM2_DATA_DIR / f"test{users}_result.csv"
        df = pd.read_csv(path)
        df["users"] = users
        dfs.append(df)

    return pd.concat(dfs, ignore_index=True)


def load_team3_csv():
    user_counts = [10, 30, 50, 70, 100]
    dfs = []

    for users in user_counts:
        path = TEAM3_DATA_DIR / f"summary{users}_data.csv"
        df = pd.read_csv(path)
        df["users"] = users
        dfs.append(df)

    return pd.concat(dfs, ignore_index=True)

def load_team2_xml():
    user_counts = [10, 30, 50, 70, 100]
    dfs = []

    for users in user_counts:
        path = TEAM2_DATA_DIR / f"result{users}.xml"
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
        path = TEAM3_DATA_DIR / f"test{users}.xlsx"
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

def load_team3_summary():
    """XLSX raw 데이터에서 직접 summary 계산"""
    user_counts = [10, 30, 50, 70, 100]
    label_map = {
        'Auth - Login':    'Auth',
        'API 1 - 과목 정보': '1. 과목 정보',
        'API 2 - 시험 입장': '2. 시험 입장',
        'API 3 - 시험 시작': '3. 시험 시작',
        'API 4 - 시험 제출': '4. 시험 제출',
        'API 5 - 재응시':   '5. 재응시',
    }
    dfs = []

    for users in user_counts:
        path = TEAM3_DATA_DIR / f"test{users}.xlsx"
        df = pd.read_excel(path)
        df = df[["lb", "t"]].rename(columns={"lb": "Label", "t": "Average"})
        df["Label"] = df["Label"].map(label_map).fillna(df["Label"])

        summary = df.groupby("Label")["Average"].agg(
            Average="mean",
            Min="min",
            Max="max",
        ).reset_index()
        summary["Std. Dev."] = df.groupby("Label")["Average"].std().values
        summary["# Samples"] = df.groupby("Label")["Average"].count().values
        summary["Error %"] = 0.0
        summary["Throughput"] = 0.0
        summary["users"] = users

        total = pd.DataFrame([{
            "Label":     "TOTAL",
            "Average":   df["Average"].mean(),
            "Min":       df["Average"].min(),
            "Max":       df["Average"].max(),
            "Std. Dev.": df["Average"].std(),
            "# Samples": len(df),
            "Error %":   0.0,
            "Throughput":0.0,
            "users":     users,
        }])

        dfs.append(pd.concat([summary, total], ignore_index=True))

    return pd.concat(dfs, ignore_index=True)