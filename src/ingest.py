
import pandas as pd
import requests


BASE_BCB = "https://api.bcb.gov.br/dados/serie/bcdata.sgs.{codigo}/dados"
BASE_IBGE = "https://apisidra.ibge.gov.br/values/t/7060/n1/all/v/63/p/last%2036/c315/all"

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
    response = requests.get(BASE_IBGE)
    print ("Fetch IBGE complete")
    return response.json()

def transform_bcb_data(data_fetch):

    df = pd.DataFrame(data_fetch)

    df["valor"] = pd.to_numeric(df["valor"])
    df["data"] = pd.to_datetime(
        df["data"],
        format="%d/%m/%Y",
        errors="raise")

    df.to_excel("bcb_data.xlsx", index=False)
    print ("BCB file saved")

    return df

def transform_ibge_data(data_fetch):
    df = pd.DataFrame(data_fetch)
        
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

    df.to_excel("ibge_data.xlsx", index=False)
    print ("IBGE file saved")

def main():

    data_fetch_bcb = fetch_bcb_series(
        codigo=432,
        dataInicial="01/01/2026",
        dataFinal="01/02/2026"
    )

    df_bcb = transform_bcb_data(data_fetch_bcb)

    # print (df)
    # print(df.head())
    # print(df.info())

    data_fetch_ibge = fetch_ibge_series()
    df_ibge = transform_ibge_data(data_fetch_ibge)

    print (df_ibge)

if __name__ == "__main__":
    main()
    
