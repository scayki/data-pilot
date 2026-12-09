# Data Pilot 📊💬

Painel analítico de vendas construído em **Python + Streamlit + Plotly**, integrado a um **agente conversacional com Function Calling (OpenRouter)**. A regra central da arquitetura é simples: **o Python calcula os números, a IA apenas interpreta e explica** — evitando alucinações numéricas.

---

## 🎯 O que o Data Pilot faz e origem dos dados

- **Camada de Preparação (`src/data_prep.py`):** Lê a base bruta `data/sales.csv`, converte datas, padroniza os status dos pedidos (`concluido` / `cancelado`), remove registros duplicados, calcula a coluna `receita` e exporta `data/sales_clean.csv` utilizando `;` como separador e `,` como separador decimal.
- **Painel de Vendas (`app.py`):** Exibe indicadores de pedidos concluídos (Receita Total, Pedidos, Ticket Médio, Clientes Únicos e Taxa de Cancelamento) com filtro dinâmico por categoria, além dos gráficos de **Receita por Mês** e **Top 5 Cidades que Mais Vendem**.
- **Conversa com os Dados (`src/agent.py`):** Permite fazer perguntas em linguagem natural em português. O modelo decide autonomamente qual função Python acionar e recebe o retorno exato antes de redigir a resposta.

---

## 🚀 Como instalar, configurar e rodar

1. **Clone o repositório e acesse a pasta:**
   ```bash
   git clone https://github.com/seu-usuario/data-pilot.git
   cd data-pilot
   ```

2. **Crie e ative um ambiente virtual:**
   ```bash
   python -m venv .venv
   # Linux/macOS:
   source .venv/bin/activate
   # Windows:
   .venv\Scripts\activate
   ```

3. **Instale as dependências:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure as variáveis de ambiente:**
   ```bash
   cp .env.example .env
   ```
   Abra o arquivo `.env` e preencha sua chave gratuita obtida em [openrouter.ai](https://openrouter.ai/):
   ```env
   OPENROUTER_API_KEY=sk-or-v1-...
   OPENROUTER_MODEL=openrouter/free
   ```

5. **Execute a limpeza dos dados (opcional, pois o app também gera automaticamente se não existir):**
   ```bash
   python -m src.data_prep
   ```

6. **Inicie a aplicação Streamlit:**
   ```bash
   streamlit run app.py
   ```

---

## 🛠️ Ferramentas disponíveis para o Agente

| Ferramenta | Descrição | Parâmetros |
| :--- | :--- | :--- |
| `calcular_receita_total` | Soma a receita de pedidos concluídos | `categoria`, `data_inicio`, `data_fim` |
| `contar_pedidos` | Conta pedidos únicos concluídos | `categoria`, `data_inicio`, `data_fim` |
| `calcular_ticket_medio` | Calcula `receita_total / pedidos` | `categoria`, `data_inicio`, `data_fim` |
| `contar_clientes_unicos` | Conta clientes distintos com pedidos concluídos | `categoria`, `data_inicio`, `data_fim` |
| `calcular_taxa_cancelamento` | Percentual de pedidos cancelados sobre o total | `categoria`, `data_inicio`, `data_fim` |
| `top_cidades_por_receita` *(Melhoria)* | Ranking das cidades com maior faturamento | `top_n`, `data_inicio`, `data_fim` |

### ✨ Melhoria Implementada
Foi adicionada a análise geográfica por cidade (`top_cidades_por_receita`), contemplando:
1. Um **gráfico de barras horizontais** no painel com as **5 cidades que mais vendem**.
2. Uma **ferramenta parametrizada no agente** capaz de responder tanto o ranking geral quanto recortes por intervalo de datas (`data_inicio` e `data_fim`).

---

## 📸 Evidências de Funcionamento

> *(Adicione aqui os prints da sua execução antes de submeter no GitHub)*
> - `docs/print-painel.png` — Visão geral dos cards, filtro por categoria e gráficos mensais/por cidade.
> - `docs/print-chat.png` — Pergunta em linguagem natural acionando a ferramenta e retornando o mesmo valor do painel.
