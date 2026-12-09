import streamlit as st
import plotly.express as px

from src.data_prep import carregar_dados_limpos
from src.metrics import (
    calcular_receita_total,
    contar_pedidos,
    calcular_ticket_medio,
    contar_clientes_unicos,
    calcular_taxa_cancelamento,
    receita_mensal,
    top_cidades_por_receita,
)
from src.agent import perguntar_ao_agente

st.set_page_config(page_title="Data Pilot | Painel de Vendas", page_icon="📊", layout="wide")

df = carregar_dados_limpos()

st.sidebar.title("📊 Data Pilot")
menu = st.sidebar.radio("Navegação", ["Painel de Vendas", "Conversa com os Dados"])

if menu == "Painel de Vendas":
    st.title("Painel de Vendas")

    categorias = ["Todas"] + sorted(df["categoria"].dropna().unique().tolist())
    categoria_selecionada = st.sidebar.selectbox("Filtrar por categoria", categorias)

    receita = calcular_receita_total(df, categoria_selecionada)
    pedidos = contar_pedidos(df, categoria_selecionada)
    ticket = calcular_ticket_medio(df, categoria_selecionada)
    clientes = contar_clientes_unicos(df, categoria_selecionada)
    cancelamento = calcular_taxa_cancelamento(df, categoria_selecionada)

    col1, col2, col3, col4, col5 = st.columns(5)
    col1.metric("Receita Total", f"R$ {receita:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))
    col2.metric("Pedidos Concluídos", pedidos)
    col3.metric("Ticket Médio", f"R$ {ticket:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))
    col4.metric("Clientes Únicos", clientes)
    col5.metric("Taxa de Cancelamento", f"{cancelamento:.1f}%".replace(".", ","))

    st.divider()

    col_graf1, col_graf2 = st.columns(2)

    with col_graf1:
        st.subheader("Receita por Mês")
        df_mes = receita_mensal(df, categoria_selecionada)
        fig_mes = px.line(
            df_mes,
            x="mes",
            y="receita",
            markers=True,
            labels={"mes": "Mês", "receita": "Receita (R$)"},
        )
        st.plotly_chart(fig_mes, use_container_width=True)

    with col_graf2:
        st.subheader("Top 5 Cidades que Mais Vendem")
        df_cidades = top_cidades_por_receita(df, top_n=5)
        fig_cidades = px.bar(
            df_cidades,
            x="receita",
            y="cidade",
            orientation="h",
            labels={"cidade": "Cidade", "receita": "Receita (R$)"},
        )
        fig_cidades.update_layout(yaxis={"categoryorder": "total ascending"})
        st.plotly_chart(fig_cidades, use_container_width=True)

else:
    st.title("💬 Conversa com os Dados")
    st.caption("O Python calcula as métricas exatas e a IA explica os resultados.")

    if "historico" not in st.session_state:
        st.session_state.historico = []

    for msg in st.session_state.historico:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if msg.get("tools"):
                st.caption(f"Ferramenta executada: {', '.join(msg['tools'])}")

    pergunta = st.chat_input("Ex: Qual a receita total? Quais são as 5 cidades que mais vendem em janeiro de 2026?")
    if pergunta:
        st.session_state.historico.append({"role": "user", "content": pergunta})
        with st.chat_message("user"):
            st.markdown(pergunta)

        with st.chat_message("assistant"):
            with st.spinner("Consultando métricas..."):
                resposta, tools_usadas = perguntar_ao_agente(pergunta, df)
                st.markdown(resposta)
                if tools_usadas:
                    st.caption(f"Ferramenta executada: {', '.join(tools_usadas)}")

        st.session_state.historico.append(
            {"role": "assistant", "content": resposta, "tools": tools_usadas}
        )
