import pandas as pd


def normalize_dataset(df):
    if df.empty:
        return df

    # Normalizar município (vem como dict)
    if "municipio" in df.columns:
        df["codigo_ibge"] = df["municipio"].apply(lambda x: x.get("codigoIBGE") if isinstance(x, dict) else None)
        df["municipio_nome"] = df["municipio"].apply(lambda x: x.get("nomeIBGE") if isinstance(x, dict) else None)
        df.drop(columns=["municipio"], inplace=True)

    #normalizando tipo 
    # Normalizar campo tipo (vem como dict)
    if "tipo" in df.columns:
        df["tipo_id"] = df["tipo"].apply(lambda x: x.get("id") if isinstance(x, dict) else None)
        df["tipo_descricao"] = df["tipo"].apply(lambda x: x.get("descricao") if isinstance(x, dict) else None)
        df["tipo_detalhado"] = df["tipo"].apply(lambda x: x.get("descricaoDetalhada") if isinstance(x, dict) else None)
        df.drop(columns=["tipo"], inplace=True)


    # Padronizar nomes
    rename_cols = {
        "valor": "valor_pago",
        "quantidadeBeneficiados": "beneficiarios",
    }

    df.rename(columns=rename_cols, inplace=True)

    # Garantir tipos
    if "valor_pago" in df.columns:
        df["valor_pago"] = pd.to_numeric(df["valor_pago"], errors="coerce")

    if "beneficiarios" in df.columns:
        df["beneficiarios"] = pd.to_numeric(df["beneficiarios"], errors="coerce")

    return df
