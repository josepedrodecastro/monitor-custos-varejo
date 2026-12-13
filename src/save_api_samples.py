import requests
import pandas as pd
url = "https://apisidra.ibge.gov.br/values/t/7060/n1/all/v/63/p/last%2036/c315/all"

try:
    response = requests.get(url,timeout=30)
    response.raise_for_status()

    df = pd.DataFrame(response.json())

    # remove first row
    df = df.iloc[1:].copy()

    # Select relevant columns
    columns = ["V", "D3C", "D3N", "D4C", "D4N"]
    df = df[columns].copy()

    # Convert data columns
    df["V"] = pd.to_numeric(df["V"], errors="raise")
    df["D3C"] = pd.to_numeric(df["D3C"], errors="raise")
    df["D4C"] = pd.to_numeric(df["D4C"], errors="raise")

    # Create date column
    df["data"] = pd.to_datetime(
        df["D3C"].astype(str),
        format="%Y%m"
    )  

    # Rename columns
    df = df.rename(columns={
    "V": "variacao_percentual",
    "D3C": "periodo_codigo",
    "D3N": "periodo",
    "D4C": "categoria_codigo",
    "D4N": "categoria"
    })



    df.to_excel("test_clean_data.xlsx", index=False)

    # print("Success: ", response.json())
except requests.exceptions.Timeout:
    print("Time out")
except requests.exceptions.RequestException as e:
    print("Request failed: ", e)


