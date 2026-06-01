import pandas as pd
from .paths import OUTPUT_DIR

def clean_team2(df):
    # Label에서 "Thread Group:" 제거
    df["Label"] = df["Label"].str.replace("Thread Group:", "", regex=False)
    
    # Error % 문자열 → 숫자 변환
    df["Error %"] = df["Error %"].str.replace("%", "").astype(float)


    # TOTAL 행 분리
    df_total = df[df["Label"] == "TOTAL"].copy()
    df_api   = df[df["Label"] != "TOTAL"].copy()

    return df_api, df_total

def clean_team3(df):
    label_map = {
        "Auth - Login":    "Auth",
        "API 1 - 과목 정보": "1. 과목 정보",
        "API 2 - 시험 입장": "2. 시험 입장",
        "API 3 - 시험 시작": "3. 시험 시작",
        "API 4 - 시험 제출": "4. 시험 제출",
        "API 5 - 재응시":   "5. 재응시",
    }
    df["Label"] = df["Label"].map(label_map).fillna(df["Label"])

    df["Error %"] = pd.to_numeric(
    df["Error %"].astype(str).str.replace("%", ""), errors="coerce"
    )
        
    df["Std. Dev."] = pd.to_numeric(
    df["Std. Dev."].astype(str).str.replace("%", ""), errors="coerce"
    )
    
    df_total = df[df["Label"] == "TOTAL"].copy()
    df_api   = df[df["Label"] != "TOTAL"].copy()

    return df_api, df_total

def merge_teams(df2_api, df3_api):
    # 팀 구분 컬럼 추가
    df2_api["team"] = "team2"
    df3_api["team"] = "team3"

    # 하나로 합치기
    merged = pd.concat([df2_api, df3_api], ignore_index=True)

    return merged

def save_processed(df, filename):
    OUTPUT_DIR.mkdir(exist_ok=True)
    path = OUTPUT_DIR / filename
    df.to_csv(path, index=False)
    print(f"저장 완료: {path}")
    
    
def clean_raw(df2_xml, df3_xlsx):
    # 3팀 label 통일
    label_map = {
        "Auth - Login":    "Auth",
        "API 1 - 과목 정보": "1. 과목 정보",
        "API 2 - 시험 입장": "2. 시험 입장",
        "API 3 - 시험 시작": "3. 시험 시작",
        "API 4 - 시험 제출": "4. 시험 제출",
        "API 5 - 재응시":   "5. 재응시",
    }
    df3_xlsx["label"] = df3_xlsx["label"].map(label_map).fillna(df3_xlsx["label"])

    # 팀 구분 컬럼 추가 후 병합
    df2_xml["team"]  = "team2"
    df3_xlsx["team"] = "team3"

    merged_raw = pd.concat([df2_xml, df3_xlsx], ignore_index=True)
    return merged_raw