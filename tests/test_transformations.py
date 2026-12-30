import pytest
import pandas as pd

from src.ingest import transform_bcb_data, transform_ibge_data

def test_transform_bcb_data_invalid_date():
    data = [
        {
            "data": "99/99/2026",
            "valor": "0.5"
        }
    ]

    with pytest.raises(ValueError):
        transform_bcb_data(data)

def test_transform_bcb_data_invalid_value():
    data = [
        {
            "data": "01/01/2026",
            "valor": "abc"
        }
    ]

    with pytest.raises(ValueError):
        transform_bcb_data(data)

def test_transform_bcb_data_missing_columns():
    data = [
        {
            "date": "01/01/2026"
        },
        {
            "value": "0.5"
        }
    ]

    with pytest.raises(ValueError, match="Missing columns:"):
        transform_bcb_data(data)

def test_transform_bcb_data_empty():
    data = []
    with pytest.raises(ValueError, match="BCB returned no data"):
        transform_bcb_data(data)

def test_transform_bcb_data():

    data = [
        {
            "data": "01/01/2026",
            "valor": "0.5"
        },
        {
            "data": "02/01/2026",
            "valor": "0.6"
        }
    ]

    df = transform_bcb_data(data)

    assert isinstance(df, pd.DataFrame)
    assert len(df) == 2
    assert df["valor"].dtype == "float64"
    assert pd.api.types.is_datetime64_any_dtype(df["data"])

def test_transform_ibge_data_empty():
    data = []
    with pytest.raises(ValueError, match="IBGE returned no data - empty DataFrame"):
        transform_ibge_data(data)

def test_transform_ibge_data_heather_only():
    data = [
        {
            "V": "Valor",
            "D3C": "Mês (Código)",
            "D3N": "Mês",
            "D4C": "Variável (Código)",
            "D4N": "Variável"
        }
    ]

    with pytest.raises(ValueError, match="IBGE returned no data - empty DataFrame after header removal"):
        transform_ibge_data(data)

def test_transform_ibge_data_missing_columns():
    data = [
        {
            "V": "Valor",
            "D3C": "Mês (Código)",
            "D3N": "Mês",
            "D4C": "Variável (Código)"
        },
        {
            "V": "0.5",
            "D3C": "202601",
            "D3N": "janeiro 2026",
            "D4C": "7173"
        }
    ]

    with pytest.raises(ValueError, match="Missing columns:"):
            transform_ibge_data(data)

def test_transform_ibge_data_invalid_value():

    data = [
        {
            "V": "Valor",
            "D3C": "Mês (Código)",
            "D3N": "Mês",
            "D4C": "Variável (Código)",
            "D4N": "Variável"
        },
        {
            "V": "abc",
            "D3C": "202601",
            "D3N": "janeiro 2026",
            "D4C": "7173",
            "D4N": "Arroz"
        }
    ]

    with pytest.raises(ValueError):
        transform_ibge_data(data)

def test_transform_ibge_data_invalid_date():

    data = [
        {
            "V": "Valor",
            "D3C": "Mês (Código)",
            "D3N": "Mês",
            "D4C": "Variável (Código)",
            "D4N": "Variável"
        },
        {
            "V": "0.5",
            "D3C": "202613",
            "D3N": "mês inválido",
            "D4C": "7173",
            "D4N": "Arroz"
        }
    ]

    with pytest.raises(ValueError):
        transform_ibge_data(data)

def test_transform_ibge_data():

    data = [
        {
            "V": "Valor",
            "D3C": "Mês (Código)",
            "D3N": "Mês",
            "D4C": "Variável (Código)",
            "D4N": "Variável"
        },
        {
            "V": "0.5",
            "D3C": "202601",
            "D3N": "janeiro 2026",
            "D4C": "7173",
            "D4N": "Arroz"
        },
        {
            "V": "0.8",
            "D3C": "202602",
            "D3N": "fevereiro 2026",
            "D4C": "7173",
            "D4N": "Arroz"
        }
    ]

    df = transform_ibge_data(data)

    assert isinstance(df, pd.DataFrame)
    assert len(df) == 2
    assert df["variacao_percentual"].dtype == "float64"
    assert pd.api.types.is_datetime64_any_dtype(df["data"])
    assert df.iloc[0]["categoria"] == "Arroz"
    assert df.iloc[0]["data"] == pd.Timestamp("2026-01-01")