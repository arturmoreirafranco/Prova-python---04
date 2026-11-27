from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


ARQUIVO_CSV = Path(__file__).with_name("numero_veiculos.csv")
CIDADES = ["Belo Horizonte", "Betim", "Contagem"]
COLUNAS_NECESSARIAS = {
    "ano",
    "mes",
    "id_municipio_nome",
    "tipo_veiculo",
    "quantidade",
}


@st.cache_data
def carregar_dados():
    if not ARQUIVO_CSV.exists():
        raise FileNotFoundError(
            f"Arquivo não encontrado: {ARQUIVO_CSV.name}. "
            "Coloque-o na mesma pasta que app.py."
        )

    dados = pd.read_csv(ARQUIVO_CSV)

    faltantes = COLUNAS_NECESSARIAS - set(dados.columns)
    if faltantes:
        raise ValueError(
            "O CSV não contém todas as colunas necessárias: "
            + ", ".join(sorted(faltantes))
        )

    dados["ano"] = pd.to_numeric(dados["ano"], errors="coerce")
    dados["mes"] = pd.to_numeric(dados["mes"], errors="coerce")
    dados["quantidade"] = pd.to_numeric(
        dados["quantidade"], errors="coerce"
    )
    dados["id_municipio_nome"] = (
        dados["id_municipio_nome"].astype("string").str.strip()
    )

    tratados = dados.loc[
        (dados["ano"] == 2025)
        & (dados["mes"] == 12)
        & (dados["id_municipio_nome"].isin(CIDADES)),
        ["id_municipio_nome", "tipo_veiculo", "quantidade"],
    ].copy()

    tratados = tratados.dropna(
        subset=["id_municipio_nome", "tipo_veiculo", "quantidade"]
    )
    tratados = tratados[tratados["quantidade"] > 0]

    # Garante uma linha por cidade e tipo de veículo.
    tratados = (
        tratados.groupby(
            ["id_municipio_nome", "tipo_veiculo"],
            as_index=False,
        )["quantidade"]
        .sum()
        .sort_values(["id_municipio_nome", "tipo_veiculo"])
    )

    return tratados


st.set_page_config(page_title="Frota de veículos", layout="wide")
st.title("Painel da frota de veículos")
st.header("Belo Horizonte, Betim e Contagem — dezembro de 2025")

try:
    dados = carregar_dados()
except (FileNotFoundError, ValueError, pd.errors.ParserError) as erro:
    st.error(f"Não foi possível carregar os dados: {erro}")
    st.stop()

visualizacao = st.sidebar.radio(
    "Escolha a visualização",
    ["Tabela", "Gráficos"],
)

if visualizacao == "Tabela":
    st.subheader("Frota por cidade e tipo de veículo")
    st.dataframe(dados, use_container_width=True, hide_index=True)
else:
    st.subheader("Distribuição da frota por cidade")

    for cidade in CIDADES:
        dados_cidade = dados[dados["id_municipio_nome"] == cidade]

        st.markdown(f"#### {cidade}")
        if dados_cidade.empty:
            st.info(f"Não há dados para {cidade} em dezembro de 2025.")
            continue

        figura = px.pie(
            dados_cidade,
            names="tipo_veiculo",
            values="quantidade",
            title=f"Frota de veículos — {cidade}",
        )
        st.plotly_chart(figura, use_container_width=True)

st.caption("Fonte dos dados: https://basedosdados.org/")