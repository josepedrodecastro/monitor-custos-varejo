
import pandas as pd
import requests
import json
from pathlib import Path

BASE_BCB = "https://api.bcb.gov.br/dados/serie/bcdata.sgs.{codigo}/dados"
BASE_IBGE = "https://apisidra.ibge.gov.br/values/t/7060/n1/all/v/63/p/last%2036/c315/all"

BASE_DIR = Path(__file__).resolve().parent.parent

def fetch_bcb_series(codigo, dataInicial, dataFinal):

    params={
        "formato":"json", 
        "dataInicial":dataInicial, 
        "dataFinal":dataFinal}

    response = requests.get(
        BASE_BCB.format(codigo=codigo),
        params=params,
        timeout=30
    )

    response.raise_for_status()
    print ("Fetch BCB complete")
    return response.json()

def fetch_ibge_series():
    response = requests.get(BASE_IBGE, timeout=30)
    response.raise_for_status()
    print ("Fetch IBGE complete")
    return response.json()

def transform_bcb_data(data_fetch):

    df = pd.DataFrame(data_fetch)

    if df.empty:
        raise ValueError("BCB returned no data")

    required_columns = ["data", "valor"]

    missing_columns = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(f"Missing columns: {missing_columns}")

    df["valor"] = pd.to_numeric(df["valor"], errors="raise")

    df["data"] = pd.to_datetime(
        df["data"],
        format="%d/%m/%Y",
        errors="raise"
    )

    return df

def transform_ibge_data(data_fetch):

    df = pd.DataFrame(data_fetch)

    if df.empty:
        raise ValueError("IBGE returned no data - empty DataFrame")

    # Remove first row and reset index
    df = df.iloc[1:].reset_index(drop=True)

    if df.empty:
        raise ValueError(
            "IBGE returned no data - empty DataFrame after header removal"
        )

    # Select relevant columns
    required_columns = ["V", "D3C", "D3N", "D4C", "D4N"]

    missing_columns = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(f"Missing columns: {missing_columns}")

    df = df[required_columns].copy()

    # Convert numeric data
    df["V"] = pd.to_numeric(df["V"], errors="raise")

    # Create date column
    df["data"] = pd.to_datetime(
        df["D3C"].astype(str),
        format="%Y%m",
        errors="raise"
    )

    # Rename columns
    df = df.rename(columns={
        "V": "variacao_percentual",
        "D3C": "periodo_codigo",
        "D3N": "periodo",
        "D4C": "categoria_codigo",
        "D4N": "categoria"
    })

    return df

def save_raw_json(data, file_path):
    file_path = BASE_DIR / file_path
    file_path.parent.mkdir(parents=True, exist_ok=True)

    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=4)
        
    print(f"Raw JSON saved: {file_path}")

def save_to_parquet(df, file_path):

    file_path = BASE_DIR / file_path
    file_path.parent.mkdir(parents=True, exist_ok=True)

    df.to_parquet(file_path, index=False)

    print(f"File saved: {file_path}")

def main():
    print("Project root:", BASE_DIR)

    # BCB
    data_fetch_bcb = fetch_bcb_series(
        codigo=432,
        dataInicial="01/01/2026",
        dataFinal="01/02/2026"
    )

    save_raw_json(data_fetch_bcb, "data/raw/bcb_432.json")

    df_bcb = transform_bcb_data(data_fetch_bcb)
    df_bcb["ingested_at"] = pd.Timestamp.now(tz="UTC")

    save_to_parquet(df_bcb, "data/staging/bcb_432.parquet")

    # IBGE
    data_fetch_ibge = fetch_ibge_series()

    save_raw_json(data_fetch_ibge, "data/raw/ibge_ipca.json")

    df_ibge = transform_ibge_data(data_fetch_ibge)
    df_ibge["ingested_at"] = pd.Timestamp.now(tz="UTC")

    save_to_parquet(df_ibge, "data/staging/ibge_ipca.parquet")


if __name__ == "__main__":
    main()
    
