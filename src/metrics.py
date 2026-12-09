from typing import Optional
import pandas as pd


def _filtrar_periodo(
    df: pd.DataFrame,
    data_inicio: Optional[str] = None,
    data_fim: Optional[str] = None,
) -> pd.DataFrame:
    filtrado = df.copy()
    if data_inicio:
        filtrado = filtrado[filtrado["data"] >= pd.to_datetime(data_inicio)]
    if data_fim:
        filtrado = filtrado[filtrado["data"] <= pd.to_datetime(data_fim)]
    return filtrado


def _concluidos(df: pd.DataFrame) -> pd.DataFrame:
    return df[df["status"] == "concluido"]


def calcular_receita_total(
    df: pd.DataFrame,
    categoria: Optional[str] = None,
    data_inicio: Optional[str] = None,
    data_fim: Optional[str] = None,
) -> float:
    base = _concluidos(_filtrar_periodo(df, data_inicio, data_fim))
    if categoria and categoria.lower() != "todas":
        base = base[base["categoria"].str.lower() == categoria.lower()]
    return round(float(base["receita"].sum()), 2)


def contar_pedidos(
    df: pd.DataFrame,
    categoria: Optional[str] = None,
    data_inicio: Optional[str] = None,
    data_fim: Optional[str] = None,
) -> int:
    base = _concluidos(_filtrar_periodo(df, data_inicio, data_fim))
    if categoria and categoria.lower() != "todas":
        base = base[base["categoria"].str.lower() == categoria.lower()]
    return int(base["pedido_id"].nunique())


def calcular_ticket_medio(
    df: pd.DataFrame,
    categoria: Optional[str] = None,
    data_inicio: Optional[str] = None,
    data_fim: Optional[str] = None,
) -> float:
    receita = calcular_receita_total(df, categoria, data_inicio, data_fim)
    pedidos = contar_pedidos(df, categoria, data_inicio, data_fim)
    if pedidos == 0:
        return 0.0
    return round(receita / pedidos, 2)


def contar_clientes_unicos(
    df: pd.DataFrame,
    categoria: Optional[str] = None,
    data_inicio: Optional[str] = None,
    data_fim: Optional[str] = None,
) -> int:
    base = _concluidos(_filtrar_periodo(df, data_inicio, data_fim))
    if categoria and categoria.lower() != "todas":
        base = base[base["categoria"].str.lower() == categoria.lower()]
    return int(base["cliente"].nunique())


def calcular_taxa_cancelamento(
    df: pd.DataFrame,
    categoria: Optional[str] = None,
    data_inicio: Optional[str] = None,
    data_fim: Optional[str] = None,
) -> float:
    base = _filtrar_periodo(df, data_inicio, data_fim)
    if categoria and categoria.lower() != "todas":
        base = base[base["categoria"].str.lower() == categoria.lower()]
    total = base["pedido_id"].nunique()
    if total == 0:
        return 0.0
    cancelados = base[base["status"] == "cancelado"]["pedido_id"].nunique()
    return round((cancelados / total) * 100, 2)


def receita_mensal(
    df: pd.DataFrame,
    categoria: Optional[str] = None,
) -> pd.DataFrame:
    base = _concluidos(df).copy()
    if categoria and categoria.lower() != "todas":
        base = base[base["categoria"].str.lower() == categoria.lower()]
    base["mes"] = base["data"].dt.to_period("M").astype(str)
    agrupado = (
        base.groupby("mes", as_index=False)["receita"]
        .sum()
        .sort_values("mes")
    )
    agrupado["receita"] = agrupado["receita"].round(2)
    return agrupado


def top_cidades_por_receita(
    df: pd.DataFrame,
    top_n: int = 5,
    data_inicio: Optional[str] = None,
    data_fim: Optional[str] = None,
) -> list[dict]:
    """Melhoria: Ranking das cidades que mais geram receita em pedidos concluídos, com filtro opcional de datas."""
    base = _concluidos(_filtrar_periodo(df, data_inicio, data_fim))
    ranking = (
        base.groupby("cidade", as_index=False)["receita"]
        .sum()
        .sort_values("receita", ascending=False)
        .head(int(top_n))
    )
    ranking["receita"] = ranking["receita"].round(2)
    return ranking.to_dict(orient="records")
