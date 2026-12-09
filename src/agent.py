import json
import os
import pandas as pd
from dotenv import load_dotenv
from openai import OpenAI

from src.metrics import (
    calcular_receita_total,
    contar_pedidos,
    calcular_ticket_medio,
    contar_clientes_unicos,
    calcular_taxa_cancelamento,
    top_cidades_por_receita,
)

load_dotenv()

TOOLS_SCHEMA = [
    {
        "type": "function",
        "function": {
            "name": "calcular_receita_total",
            "description": "Calcula a receita total (faturamento) em reais dos pedidos concluídos. Pode filtrar por categoria e/ou intervalo de datas.",
            "parameters": {
                "type": "object",
                "properties": {
                    "categoria": {
                        "type": "string",
                        "description": "Nome da categoria (ex: Eletrônicos, Casa, Livros, Esportes) ou 'Todas'.",
                    },
                    "data_inicio": {
                        "type": "string",
                        "description": "Data inicial no formato YYYY-MM-DD.",
                    },
                    "data_fim": {
                        "type": "string",
                        "description": "Data final no formato YYYY-MM-DD.",
                    },
                },
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "contar_pedidos",
            "description": "Conta a quantidade total de pedidos concluídos. Pode filtrar por categoria e/ou intervalo de datas.",
            "parameters": {
                "type": "object",
                "properties": {
                    "categoria": {"type": "string", "description": "Categoria do produto."},
                    "data_inicio": {"type": "string", "description": "Data inicial (YYYY-MM-DD)."},
                    "data_fim": {"type": "string", "description": "Data final (YYYY-MM-DD)."},
                },
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "calcular_ticket_medio",
            "description": "Calcula o ticket médio (valor médio por pedido concluído) em reais.",
            "parameters": {
                "type": "object",
                "properties": {
                    "categoria": {"type": "string", "description": "Categoria do produto."},
                    "data_inicio": {"type": "string", "description": "Data inicial (YYYY-MM-DD)."},
                    "data_fim": {"type": "string", "description": "Data final (YYYY-MM-DD)."},
                },
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "contar_clientes_unicos",
            "description": "Conta quantos clientes únicos realizaram pedidos concluídos.",
            "parameters": {
                "type": "object",
                "properties": {
                    "categoria": {"type": "string", "description": "Categoria do produto."},
                    "data_inicio": {"type": "string", "description": "Data inicial (YYYY-MM-DD)."},
                    "data_fim": {"type": "string", "description": "Data final (YYYY-MM-DD)."},
                },
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "calcular_taxa_cancelamento",
            "description": "Calcula a taxa de cancelamento (%) considerando todos os pedidos registrados.",
            "parameters": {
                "type": "object",
                "properties": {
                    "categoria": {"type": "string", "description": "Categoria do produto."},
                    "data_inicio": {"type": "string", "description": "Data inicial (YYYY-MM-DD)."},
                    "data_fim": {"type": "string", "description": "Data final (YYYY-MM-DD)."},
                },
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "top_cidades_por_receita",
            "description": "Retorna o ranking das cidades que mais vendem (maior receita em pedidos concluídos), com opção de filtrar por período de datas.",
            "parameters": {
                "type": "object",
                "properties": {
                    "top_n": {
                        "type": "integer",
                        "description": "Quantidade de cidades no ranking (padrão: 5).",
                    },
                    "data_inicio": {
                        "type": "string",
                        "description": "Data inicial no formato YYYY-MM-DD.",
                    },
                    "data_fim": {
                        "type": "string",
                        "description": "Data final no formato YYYY-MM-DD.",
                    },
                },
            },
        },
    },
]

FUNCOES_MAP = {
    "calcular_receita_total": calcular_receita_total,
    "contar_pedidos": contar_pedidos,
    "calcular_ticket_medio": calcular_ticket_medio,
    "contar_clientes_unicos": contar_clientes_unicos,
    "calcular_taxa_cancelamento": calcular_taxa_cancelamento,
    "top_cidades_por_receita": top_cidades_por_receita,
}


def perguntar_ao_agente(pergunta: str, df: pd.DataFrame) -> tuple[str, list[str]]:
    api_key = os.getenv("OPENROUTER_API_KEY")
    model = os.getenv("OPENROUTER_MODEL", "openrouter/free")

    if not api_key:
        return (
            "Chave OPENROUTER_API_KEY não configurada. Copie o arquivo .env.example para .env e adicione sua chave.",
            [],
        )

    client = OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=api_key,
    )

    system_prompt = (
        "Você é o Data Pilot, um assistente de análise de vendas em português. "
        "NUNCA invente ou estime números. Sempre utilize as ferramentas fornecidas para obter os valores exatos "
        "calculados pelo Python e responda de forma clara, objetiva e em reais (R$)."
    )

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": pergunta},
    ]

    ferramentas_usadas = []

    try:
        response = client.chat.completions.create(
            model=model,
            messages=messages,
            tools=TOOLS_SCHEMA,
            tool_choice="auto",
        )

        msg = response.choices[0].message

        if msg.tool_calls:
            messages.append(msg)
            for tool_call in msg.tool_calls:
                nome_funcao = tool_call.function.name
                argumentos = json.loads(tool_call.function.arguments or "{}")
                ferramentas_usadas.append(f"{nome_funcao}({argumentos})")

                funcao_python = FUNCOES_MAP.get(nome_funcao)
                if funcao_python:
                    resultado = funcao_python(df, **argumentos)
                else:
                    resultado = {"erro": f"Ferramenta {nome_funcao} não encontrada."}

                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": json.dumps({"resultado": resultado}, ensure_ascii=False),
                    }
                )

            segunda_resposta = client.chat.completions.create(
                model=model,
                messages=messages,
            )
            return segunda_resposta.choices[0].message.content or "", ferramentas_usadas

        return msg.content or "Não foi possível gerar uma resposta.", ferramentas_usadas

    except Exception as exc:
        return (
            f"Falha ao consultar o modelo no OpenRouter ({exc}). "
            "Como modelos gratuitos têm limite de requisições, tente novamente em instantes.",
            ferramentas_usadas,
        )
