import streamlit as st
import pandas as pd
import s3fs
import os
import duckdb
import plotly.express as px
from dotenv import load_dotenv
from cleaner import clean_fraud_data

BASE_DIR = "/home/user/Mini-fraud-sentinel"
DB_PATH = os.path.join(BASE_DIR, "fraude_database.duckdb")

# Configurações do layout
load_dotenv()
st.set_page_config(page_title="Sentinel Fraud Monitor", layout="wide")

# --- Funções de Dados ---

@st.cache_resource
def get_fs():
    """Cria a conexão com o S3."""
    return s3fs.S3FileSystem(
        key=os.getenv("AWS_ACCESS_KEY_ID"),
        secret=os.getenv("AWS_SECRET_ACCESS_KEY")
    )

def load_data_from_s3():
    """Lê do S3, limpa e salva no DuckDB."""
    fs = get_fs()
    caminho = "mini-fraud-sentinel-bucket/transacoes_2026_*.parquet"
    arquivos = fs.glob(caminho)
    
    import pyarrow.dataset as ds
    dataset = ds.dataset(arquivos, filesystem=fs, format="parquet")
    df = dataset.to_table().to_pandas()
    
    # Aplica a limpeza
    df_limpo = clean_fraud_data(df)
    
    # Salva no DuckDB (Persistência)
    BASE_DIR = "/home/user/Mini-fraud-sentinel"
    db_path = os.path.join(BASE_DIR, "fraude_database.duckdb")
    
    con = duckdb.connect(db_path)
    
    # Verifica se a tabela já existe
    tabela_existe = con.execute("SELECT count(*) FROM information_schema.tables WHERE table_name = 'transacoes_limpas'").fetchone()[0]
    
    if tabela_existe == 0:
        # Se não existe, cria a primeira vez
        con.execute("CREATE TABLE transacoes_limpas AS SELECT * FROM df_limpo")
        print("Tabela criada pela primeira vez.")
    else:
        # Se já existe, apenas adiciona (Append) os novos dados
        con.execute("INSERT INTO transacoes_limpas SELECT * FROM df_limpo")
        print(f"Inseridas {len(df_limpo)} novas linhas na tabela existente.")
    
    con.close()

def get_data():
    """Tenta ler do DuckDB, se não houver, carrega do S3."""
    if not os.path.exists("fraude_database.duckdb"):
        return load_data_from_s3()
    
    con = duckdb.connect("fraude_database.duckdb", read_only=True)
    df = con.execute("SELECT * FROM transacoes_limpas").df()
    con.close()
    return df

# --- Interface do Dashboard ---

st.title("🛡️ Sentinel Fraud Monitor")
st.markdown("Dashboard de monitorização de transações financeiras.")

# Sidebar com controles
st.sidebar.header("Controles")

df = get_data()

# Filtros
categorias = df['categoria'].unique().tolist()
categoria_selecionada = st.sidebar.multiselect("Filtrar por Categoria:", categorias, default=categorias)

# Filtragem do dataframe
df_filtrado = df[df['categoria'].isin(categoria_selecionada)]

# KPIs
col1, col2, col3 = st.columns(3)
col1.metric("Total de Transações", len(df_filtrado))
col2.metric("Fraudes Detetadas", df_filtrado['fraude'].sum())
total_valor_fraude = df_filtrado[df_filtrado['fraude'] == True]['valor'].sum()
col3.metric("Volume Financeiro em Fraude", f"R$ {total_valor_fraude:,.2f}")

st.divider()

# Gráficos Profissionais (Plotly)
st.sidebar.markdown("---")
st.sidebar.header("Configurações Avançadas")
top_n = st.sidebar.slider("Número de Estados para o Treemap", min_value=5, max_value=20, value=10)

col_g1, col_g2 = st.columns(2)

#Grafico Treemap

with col_g1:
    st.subheader(f"Top {top_n} Estados (Volume de Fraude)")

    df_fraude = df_filtrado[df_filtrado['fraude'] == True]
    df_top_states = df_fraude.groupby('estado')['valor'].sum().nlargest(top_n).reset_index()
    
    fig_tree = px.treemap(
        df_top_states, 
        path=['estado'], 
        values='valor',
        color='valor',
        color_continuous_scale='RdBu_r',
        hover_data={'valor': ':.2f'}
    )
    fig_tree.update_layout(margin=dict(t=30, l=10, r=10, b=10))
    st.plotly_chart(fig_tree, use_container_width=True)

# Gráfico 2: Pizza/Donut
with col_g2:
    st.subheader("Distribuição por Categoria")
    cat_fraude = df_fraude.groupby('categoria')['id_transacao'].count().reset_index()

    fig_pie = px.pie(
        cat_fraude, 
        values='id_transacao', 
        names='categoria', 
        hole=0.5,
        color_discrete_sequence=px.colors.qualitative.Pastel
    )
    fig_pie.update_traces(textinfo='percent+label')
    st.plotly_chart(fig_pie, use_container_width=True)

# Tabela detalhada
st.subheader("Transações Suspeitas Recentes")
st.dataframe(df_fraude.sort_values(by='data_hora', ascending=False).head(20))