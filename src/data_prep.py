import os
import unicodedata
import pandas as pd


def _normalizar_texto(texto: str) -> str:
    if not isinstance(texto, str):
        return ""
    texto = texto.strip().lower()
    return "".join(
        c for c in unicodedata.normalize("NFD", texto)
        if unicodedata.category(c) != "Mn"
    )


def preparar_dados(
    caminho_bruto: str = "data/sales.csv",
    caminho_limpo: str = "data/sales_clean.csv",
) -> pd.DataFrame:
    df = pd.read_csv(caminho_bruto)

    # Converte datas
    df["data"] = pd.to_datetime(df["data"], errors="coerce")
    df = df.dropna(subset=["data"])

    # Padroniza status (ex: "Concluído", "CONCLUÍDO", "concluido" -> "concluido")
    df["status"] = df["status"].apply(_normalizar_texto)

    # Remove duplicados
    df = df.drop_duplicates()

    # Garante tipos numéricos e cria coluna de receita
    df["quantidade"] = pd.to_numeric(df["quantidade"], errors="coerce").fillna(0)
    df["preco_unitario"] = pd.to_numeric(df["preco_unitario"], errors="coerce").fillna(0.0)
    df["receita"] = (df["quantidade"] * df["preco_unitario"]).round(2)

    os.makedirs(os.path.dirname(caminho_limpo), exist_ok=True)
    df.to_csv(caminho_limpo, sep=";", decimal=",", index=False)
    return df


def carregar_dados_limpos(caminho_limpo: str = "data/sales_clean.csv") -> pd.DataFrame:
    if not os.path.exists(caminho_limpo):
        preparar_dados(caminho_limpo=caminho_limpo)
    df = pd.read_csv(caminho_limpo, sep=";", decimal=",")
    df["data"] = pd.to_datetime(df["data"])
    return df


if __name__ == "__main__":
    df_limpo = preparar_dados()
    print(f"Base limpa salva com sucesso! Total de registros: {len(df_limpo)}")
