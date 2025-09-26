import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import json
import folium
from streamlit_folium import st_folium

# Configuração da página
st.set_page_config(
    page_title="Dashboard de Penetração de Mercado - Associados Regionais",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS customizado para melhorar o visual
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(90deg, #1f77b4, #ff7f0e);
        padding: 1rem;
        border-radius: 10px;
        margin-bottom: 2rem;
    }
    .main-header h1 {
        color: white;
        text-align: center;
        margin: 0;
    }
    .metric-card {
        background: white;
        padding: 1rem;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        border-left: 4px solid #1f77b4;
    }
    .sidebar .sidebar-content {
        background: #f8f9fa;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 2px;
    }
    .stTabs [data-baseweb="tab"] {
        height: 50px;
        padding-left: 20px;
        padding-right: 20px;
        background-color: #f0f2f6;
        border-radius: 10px 10px 0 0;
    }
    .stTabs [aria-selected="true"] {
        background-color: #1f77b4;
        color: white;
    }
</style>
""", unsafe_allow_html=True)

# Título principal com estilo
st.markdown("""
<div class="main-header">
    <h1>📊 Dashboard de Penetração de Mercado - Associados Regionais</h1>
    <p style="color: white; text-align: center; margin: 0;">Análise Detalhada de Médias Empresas por Município</p>
</div>
""", unsafe_allow_html=True)

# Carregar dados
@st.cache_data
def load_data():
    df = pd.read_pickle("processed_data.pkl")
    return df

@st.cache_data
def load_geojson_estados():
    with open("brasil_estados.geojson", "r") as f:
        return json.load(f)

@st.cache_data
def load_geojson_municipios():
    with open("brasil_municipios.geojson", "r") as f:
        return json.load(f)

try:
    df = load_data()
    geojson_estados = load_geojson_estados()
    geojson_municipios = load_geojson_municipios()
except FileNotFoundError:
    st.error("Arquivos de dados não encontrados. Execute o script de processamento primeiro.")
    st.stop()

# Sidebar com filtros aprimorada
st.sidebar.markdown("## 🔍 Filtros de Análise")

# Filtro UF
ufs_disponiveis = sorted(df["uf"].unique())
uf_selecionada = st.sidebar.multiselect(
    "🗺️ Estado (UF)",
    options=ufs_disponiveis,
    default=ufs_disponiveis[:5],
    help="Selecione os estados para análise"
)

# Filtrar dados baseado na UF selecionada
if uf_selecionada:
    df_filtrado = df[df["uf"].isin(uf_selecionada)]
else:
    df_filtrado = df

# Filtro Mesorregião IBGE
mesorregioes_disponiveis = sorted(df_filtrado["mesorregiao_ibge"].unique())
mesorregiao_selecionada = st.sidebar.multiselect(
    "🏘️ Mesorregião IBGE",
    options=mesorregioes_disponiveis,
    default=mesorregioes_disponiveis[:10] if len(mesorregioes_disponiveis) > 10 else mesorregioes_disponiveis,
    help="Selecione as mesorregiões para análise"
)

# Filtrar dados baseado na mesorregião selecionada
if mesorregiao_selecionada:
    df_filtrado = df_filtrado[df_filtrado["mesorregiao_ibge"].isin(mesorregiao_selecionada)]

# Filtro Município
municipios_disponiveis = sorted(df_filtrado["municipio"].unique())
municipio_selecionado = st.sidebar.multiselect(
    "🏙️ Município",
    options=municipios_disponiveis,
    default=municipios_disponiveis[:20] if len(municipios_disponiveis) > 20 else municipios_disponiveis,
    help="Selecione os municípios para análise"
)

# Filtrar dados baseado no município selecionado
if municipio_selecionado:
    df_filtrado = df_filtrado[df_filtrado["municipio"].isin(municipio_selecionado)]

# Filtro Associado Regional
associados_disponiveis = sorted(df_filtrado["associado_regional"].unique())
associado_selecionado = st.sidebar.multiselect(
    "🤝 Associado Regional",
    options=associados_disponiveis,
    default=associados_disponiveis,
    help="Selecione os associados para análise"
)

# Filtrar dados baseado no associado selecionado
if associado_selecionado:
    df_filtrado = df_filtrado[df_filtrado["associado_regional"].isin(associado_selecionado)]

# Filtro de faixa de faturamento
st.sidebar.markdown("### 💰 Faixa de Faturamento")
faixa_10_30 = st.sidebar.checkbox("💵 10M a 30M", value=True)
faixa_30_100 = st.sidebar.checkbox("💶 30M a 100M", value=True)
faixa_100_300 = st.sidebar.checkbox("💷 100M a 300M", value=True)
faixa_300_500 = st.sidebar.checkbox("💸 300M a 500M", value=True)

# Aplicar filtros de faixa de faturamento
if not (faixa_10_30 and faixa_30_100 and faixa_100_300 and faixa_300_500):
    condicoes = []
    if faixa_10_30:
        condicoes.append(df_filtrado["10m_a_30m"] > 0)
    if faixa_30_100:
        condicoes.append(df_filtrado["30m_a_100m"] > 0)
    if faixa_100_300:
        condicoes.append(df_filtrado["100m_a_300m"] > 0)
    if faixa_300_500:
        condicoes.append(df_filtrado["300m_a_500m"] > 0)
    
    if condicoes:
        condicao_final = condicoes[0]
        for condicao in condicoes[1:]:
            condicao_final = condicao_final | condicao
        df_filtrado = df_filtrado[condicao_final]

# Verificar se há dados após filtros
if df_filtrado.empty:
    st.warning("⚠️ Nenhum dado encontrado com os filtros selecionados. Ajuste os filtros.")
    st.stop()

# KPIs principais com ícones e estilo
st.markdown("## 📈 KPIs Principais")

col1, col2, col3, col4 = st.columns(4)

with col1:
    total_empresas = df_filtrado["empresas_neoway"].sum()
    st.metric(
        label="🏢 Total de Empresas",
        value=f"{total_empresas:,}",
        help="Quantidade total de empresas na região filtrada"
    )

with col2:
    total_empresas_associado = df_filtrado["empresas_associado"].sum()
    st.metric(
        label="🤝 Empresas Associado",
        value=f"{total_empresas_associado:,}",
        help="Quantidade de empresas atendidas pelos associados"
    )

with col3:
    penetracao_media = (total_empresas_associado / total_empresas * 100) if total_empresas > 0 else 0
    st.metric(
        label="📊 Penetração Média",
        value=f"{penetracao_media:.2f}%",
        help="Percentual de penetração de mercado"
    )

with col4:
    num_municipios = df_filtrado["municipio"].nunique()
    st.metric(
        label="🏙️ Municípios",
        value=f"{num_municipios:,}",
        help="Número de municípios na seleção"
    )

# Seção de análises
st.markdown("## 📊 Análises e Visualizações")

# Tabs para organizar as visualizações
tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "🏆 Ranking Associados", 
    "🗺️ Mapa por Estados", 
    "🏙️ Mapa Detalhado", 
    "🏭 Análise Setorial", 
    "📈 Evolução PIB", 
    "💰 Distribuição por Porte"
])

with tab1:
    st.markdown("### 🏆 Ranking dos Associados por Penetração")
    
    # Calcular ranking por associado
    ranking_associados = df_filtrado.groupby("associado_regional").agg({
        "empresas_neoway": "sum",
        "empresas_associado": "sum",
        "municipio": "nunique"
    }).reset_index()
    
    ranking_associados["penetracao_pct"] = (ranking_associados["empresas_associado"] / ranking_associados["empresas_neoway"] * 100)
    ranking_associados = ranking_associados.sort_values("penetracao_pct", ascending=False)
    
    # Adicionar ícones baseados na posição
    def get_ranking_icon(position):
        if position == 1:
            return "🥇"
        elif position == 2:
            return "🥈"
        elif position == 3:
            return "🥉"
        else:
            return "🏅"
    
    ranking_associados["posicao"] = range(1, len(ranking_associados) + 1)
    ranking_associados["icone"] = ranking_associados["posicao"].apply(get_ranking_icon)
    ranking_associados["associado_com_icone"] = ranking_associados["icone"] + " " + ranking_associados["associado_regional"]
    
    # Gráfico de barras com cores personalizadas
    fig_ranking = px.bar(
        ranking_associados,
        x="penetracao_pct",
        y="associado_com_icone",
        orientation="h",
        title="🏆 Penetração de Mercado por Associado Regional (%)",
        labels={"penetracao_pct": "Penetração (%)", "associado_com_icone": "Associado Regional"},
        color="penetracao_pct",
        color_continuous_scale="Viridis"
    )
    fig_ranking.update_layout(
        height=600,
        showlegend=False,
        title_font_size=16,
        title_x=0.5
    )
    st.plotly_chart(fig_ranking, use_container_width=True)
    
    # Tabela detalhada com ícones
    st.markdown("### 📋 Tabela Detalhada do Ranking")
    ranking_display = ranking_associados[["icone", "associado_regional", "empresas_neoway", "empresas_associado", "municipio", "penetracao_pct"]].copy()
    ranking_display.columns = ["🏅", "Associado Regional", "Total Empresas", "Empresas Associado", "Municípios", "Penetração (%)"]
    ranking_display["Penetração (%)"] = ranking_display["Penetração (%)"].round(2)
    st.dataframe(ranking_display, use_container_width=True, hide_index=True)

with tab2:
    st.markdown("### 🗺️ Mapa Interativo por Estados")
    
    # Preparar dados para o mapa por estados
    penetracao_uf = df_filtrado.groupby("uf").agg({
        "empresas_neoway": "sum",
        "empresas_associado": "sum"
    }).reset_index()
    penetracao_uf["penetracao_pct"] = (penetracao_uf["empresas_associado"] / penetracao_uf["empresas_neoway"] * 100)
    
    # Criar mapa coroplético com Plotly
    fig_mapa_estados = px.choropleth(
        penetracao_uf,
        geojson=geojson_estados,
        locations="uf",
        featureidkey="properties.SIGLA",
        color="penetracao_pct",
        hover_name="uf",
        hover_data={"empresas_neoway": True, "empresas_associado": True, "penetracao_pct": ":.2f"},
        color_continuous_scale="Viridis",
        title="🗺️ Penetração de Mercado por Estado (%)",
        labels={"penetracao_pct": "Penetração (%)"}
    )
    
    fig_mapa_estados.update_geos(
        fitbounds="locations",
        visible=False
    )
    
    fig_mapa_estados.update_layout(
        title_font_size=16,
        title_x=0.5,
        height=600
    )
    
    st.plotly_chart(fig_mapa_estados, use_container_width=True)
    
    # Gráfico de barras por estado
    st.markdown("### 📊 Penetração por Estado")
    fig_estados = px.bar(
        penetracao_uf.sort_values("penetracao_pct", ascending=True),
        x="penetracao_pct",
        y="uf",
        orientation="h",
        title="Penetração de Mercado por Estado (%)",
        labels={"penetracao_pct": "Penetração (%)", "uf": "Estado (UF)"},
        color="penetracao_pct",
        color_continuous_scale="Blues"
    )
    fig_estados.update_layout(height=400, showlegend=False)
    st.plotly_chart(fig_estados, use_container_width=True)

with tab3:
    st.markdown("### 🏙️ Mapa Detalhado por Municípios")
    
    # Preparar dados para o mapa por municípios
    df_municipios = df_filtrado.copy()
    df_municipios["cod_ibge_str"] = df_municipios["cod_ibge_municipio_num"].fillna(0).astype(int).astype(str) # Preenche NaN com 0 antes de converter para int
    
    # Calcular penetração por município
    penetracao_municipios = df_municipios.groupby(["cod_ibge_str", "municipio", "uf"]).agg({
        "empresas_neoway": "sum",
        "empresas_associado": "sum",
        "associado_regional": "first"
    }).reset_index()
    
    penetracao_municipios["penetracao_pct"] = (
        penetracao_municipios["empresas_associado"] / 
        penetracao_municipios["empresas_neoway"] * 100
    ).fillna(0)
    
    # Filtrar apenas municípios com dados
    penetracao_municipios = penetracao_municipios[penetracao_municipios["empresas_neoway"] > 0]
    
    # Criar mapa coroplético por municípios
    if len(penetracao_municipios) > 0:
        fig_mapa_municipios = px.choropleth(
            penetracao_municipios,
            geojson=geojson_municipios,
            locations="cod_ibge_str",
            featureidkey="properties.id",
            color="penetracao_pct",
            hover_name="municipio",
            hover_data={
                "uf": True,
                "empresas_neoway": True, 
                "empresas_associado": True, 
                "penetracao_pct": ":.2f",
                "associado_regional": True
            },
            color_continuous_scale="YlOrRd", # Alterado para YlOrRd
            title="🏙️ Penetração de Mercado por Município (%)",
            labels={"penetracao_pct": "Penetração (%)"}
        )
        
        fig_mapa_municipios.update_geos(
            fitbounds="locations",
            visible=False
        )
        
        fig_mapa_municipios.update_layout(
            title_font_size=16,
            title_x=0.5,
            height=700
        )
        
        st.plotly_chart(fig_mapa_municipios, use_container_width=True)
        
        # Estatísticas do mapa detalhado
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric(
                "🏙️ Municípios no Mapa",
                f"{len(penetracao_municipios):,}",
                help="Número de municípios com dados de penetração"
            )
        
        with col2:
            penetracao_max = penetracao_municipios["penetracao_pct"].max()
            municipio_max = penetracao_municipios.loc[penetracao_municipios["penetracao_pct"].idxmax(), "municipio"]
            st.metric(
                "🥇 Maior Penetração",
                f"{penetracao_max:.2f}%",
                help=f"Município: {municipio_max}"
            )
        
        with col3:
            penetracao_media_mun = penetracao_municipios["penetracao_pct"].mean()
            st.metric(
                "📊 Penetração Média",
                f"{penetracao_media_mun:.2f}%",
                help="Média entre todos os municípios"
            )
        
        # Top 15 municípios por penetração
        st.markdown("### 🏆 Top 15 Municípios por Penetração")
        top_municipios = penetracao_municipios.nlargest(15, "penetracao_pct")[
            ["municipio", "uf", "associado_regional", "empresas_neoway", "empresas_associado", "penetracao_pct"]
        ].copy()
        
        # Adicionar ícones para os top municípios
        top_municipios["posicao"] = range(1, len(top_municipios) + 1)
        top_municipios["icone"] = top_municipios["posicao"].apply(
            lambda x: f"{x}️⃣" if x <= 10 else "🏙️"
        )
        
        top_municipios_display = top_municipios[
            ["icone", "municipio", "uf", "associado_regional", "empresas_neoway", "empresas_associado", "penetracao_pct"]
        ].copy()
        top_municipios_display.columns = [
            "🏅", "Município", "UF", "Associado Regional", "Total Empresas", "Empresas Associado", "Penetração (%)"
        ]
        top_municipios_display["Penetração (%)"] = top_municipios_display["Penetração (%)"].round(2)
        st.dataframe(top_municipios_display, use_container_width=True, hide_index=True)
        
    else:
        st.warning("⚠️ Nenhum município encontrado com os filtros selecionados.")

with tab4:
    st.markdown("### 🏭 Análise Setorial")
    
    # Ramos de atividade com ícones
    ramos_atividade = {
        "agropecuaria": "🌾 Agropecuária",
        "comercio": "🛒 Comércio",
        "construcao_civil": "🏗️ Construção Civil",
        "industria": "🏭 Indústria",
        "servicos": "🔧 Serviços",
        "atacado": "📦 Atacado",
        "bens_de_capital": "⚙️ Bens de Capital",
        "bens_de_consumo": "🛍️ Bens de Consumo",
        "industria_da_construcao": "🏢 Indústria da Construção",
        "servicos_de_saude": "🏥 Serviços de Saúde",
        "varejo": "🏪 Varejo"
    }
    
    # Somar empresas por ramo de atividade
    dados_setoriais = {}
    for ramo, nome_icone in ramos_atividade.items():
        dados_setoriais[nome_icone] = df_filtrado[ramo].sum()
    
    # Criar DataFrame para visualização
    df_setorial = pd.DataFrame(list(dados_setoriais.items()), columns=["Ramo de Atividade", "Quantidade de Empresas"])
    df_setorial = df_setorial.sort_values("Quantidade de Empresas", ascending=False)
    
    # Gráfico de pizza
    fig_setorial = px.pie(
        df_setorial,
        values="Quantidade de Empresas",
        names="Ramo de Atividade",
        title="🥧 Distribuição de Empresas por Ramo de Atividade"
    )
    fig_setorial.update_layout(title_font_size=16, title_x=0.5)
    st.plotly_chart(fig_setorial, use_container_width=True)
    
    # Gráfico de barras
    fig_setorial_bar = px.bar(
        df_setorial,
        x="Quantidade de Empresas",
        y="Ramo de Atividade",
        orientation="h",
        title="📊 Quantidade de Empresas por Ramo de Atividade",
        labels={"Quantidade de Empresas": "Quantidade de Empresas", "Ramo de Atividade": "Ramo de Atividade"},
        color="Quantidade de Empresas",
        color_continuous_scale="Cividis_r"
    )
    fig_setorial_bar.update_layout(height=500, showlegend=False)
    st.plotly_chart(fig_setorial_bar, use_container_width=True)

with tab5:
    st.markdown("### 📈 Evolução do PIB Municipal")
    
    # Preparar dados para a evolução do PIB
    pib_cols = ["pib_2019", "pib_2020", "pib_2021"]
    pib_por_uf = df_filtrado.groupby("uf")[pib_cols].sum().reset_index()
    pib_por_uf_melted = pib_por_uf.melt(id_vars="uf", value_vars=pib_cols, var_name="Ano", value_name="PIB")
    pib_por_uf_melted["Ano"] = pib_por_uf_melted["Ano"].str.replace("pib_", "")
    
    # Gráfico de linhas da evolução do PIB
    fig_pib = px.line(
        pib_por_uf_melted,
        x="Ano",
        y="PIB",
        color="uf",
        title="📈 Evolução do PIB por Estado (2019-2021)",
        labels={"PIB": "PIB (em R$)", "Ano": "Ano", "uf": "Estado"}
    )
    fig_pib.update_layout(height=500, title_font_size=16, title_x=0.5)
    st.plotly_chart(fig_pib, use_container_width=True)
    
    # Variação percentual do PIB
    st.markdown("### 📊 Variação Percentual do PIB (2019-2021)")
    pib_por_uf["variacao_pct"] = ((pib_por_uf["pib_2021"] - pib_por_uf["pib_2019"]) / pib_por_uf["pib_2019"] * 100).fillna(0)
    
    fig_pib_var = px.bar(
        pib_por_uf.sort_values("variacao_pct", ascending=True),
        x="variacao_pct",
        y="uf",
        orientation="h",
        title="Variação Percentual do PIB por Estado (2019-2021)",
        labels={"variacao_pct": "Variação (%)", "uf": "Estado"},
        color="variacao_pct",
        color_continuous_scale="RdYlGn"
    )
    fig_pib_var.update_layout(height=400, showlegend=False)
    st.plotly_chart(fig_pib_var, use_container_width=True)

with tab6:
    st.markdown("### 💰 Distribuição por Porte de Empresa")
    
    # Preparar dados para distribuição por porte
    portes = {
        "10M a 30M": df_filtrado["10m_a_30m"].sum(),
        "30M a 100M": df_filtrado["30m_a_100m"].sum(),
        "100M a 300M": df_filtrado["100m_a_300m"].sum(),
        "300M a 500M": df_filtrado["300m_a_500m"].sum()
    }
    
    df_porte = pd.DataFrame(list(portes.items()), columns=["Faixa de Faturamento", "Quantidade de Empresas"])
    
    # Gráfico de pizza
    fig_porte_pie = px.pie(
        df_porte,
        values="Quantidade de Empresas",
        names="Faixa de Faturamento",
        title="🥧 Proporção de Empresas por Faixa de Faturamento"
    )
    fig_porte_pie.update_layout(title_font_size=16, title_x=0.5)
    st.plotly_chart(fig_porte_pie, use_container_width=True)
    
    # Gráfico de barras
    fig_porte_bar = px.bar(
        df_porte,
        x="Faixa de Faturamento",
        y="Quantidade de Empresas",
        title="📊 Quantidade de Empresas por Faixa de Faturamento",
        labels={"Quantidade de Empresas": "Quantidade de Empresas", "Faixa de Faturamento": "Faixa de Faturamento"},
        color="Quantidade de Empresas",
        color_continuous_scale="Teal"
    )
    fig_porte_bar.update_layout(height=400, showlegend=False)
    st.plotly_chart(fig_porte_bar, use_container_width=True)


