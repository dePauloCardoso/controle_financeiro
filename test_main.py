import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from google.oauth2.service_account import Credentials
import gspread
from datetime import datetime, timedelta
import uuid
import calendar # Importar para o ajuste de dias em parcelas

# --- CSS Customizado para Liquid Glass e Tema Dark ---
st.markdown("""
<style>
    /* Variáveis de cor */
    :root {
        --bg-color: #1a1a1a; /* Fundo principal escuro */
        --card-bg-color: rgba(40, 40, 40, 0.6); /* Fundo do card com transparência */
        --card-border-color: rgba(80, 80, 80, 0.3); /* Borda do card */
        --text-color: #e0e0e0; /* Cor do texto principal */
        --primary-color: #be2e2e; /* Vermelho para destaque */
        --secondary-color: #4a4a4a; /* Cinza secundário */
        --success-color: #28a745; /* Verde para sucesso */
        --warning-color: #ffc107; /* Amarelo para aviso */
        --info-color: #17a2b8; /* Azul para informação */
        --danger-color: #dc3545; /* Vermelho para perigo */
        --shadow-color: rgba(0, 0, 0, 0.3); /* Sombra */
    }

    /* Fundo da página */
    body {
        background-color: var(--bg-color);
        color: var(--text-color);
    }
    .stApp {
        background-color: var(--bg-color);
        color: var(--text-color);
        padding-left: 1rem; /* Ajustar padding lateral */
        padding-right: 1rem; /* Ajustar padding lateral */
    }
    .main .block-container {
        padding-left: 1rem; /* Ajustar padding lateral */
        padding-right: 1rem; /* Ajustar padding lateral */
        padding-top: 1rem; /* Ajustar padding superior */
        padding-bottom: 1rem; /* Ajustar padding inferior */
    }

    /* Títulos */
    h1, h2, h3, h4, h5, h6 {
        color: var(--text-color);
        font-weight: 600;
    }

    /* Cards (Métricas, Subheader, etc.) */
    .stMetric, .stAlert, .stForm, .stExpander, .stTabs, .stPlotlyChart, .stDataFrame {
        background-color: var(--card-bg-color);
        border-radius: 12px;
        border: 1px solid var(--card-border-color);
        box-shadow: 0 8px 16px var(--shadow-color);
        backdrop-filter: blur(10px); /* Efeito de vidro */
        -webkit-backdrop-filter: blur(10px); /* Compatibilidade Safari */
        padding: 1.5rem;
        margin-bottom: 1rem;
        color: var(--text-color);
    }

    /* Ajuste para stMetric */
    .stMetric > div:first-child { /* Label */
        color: var(--text-color);
        font-size: 0.9rem;
        opacity: 0.8;
    }
    .stMetric > div:nth-child(2) { /* Value */
        color: var(--text-color);
        font-size: 1.8rem;
        font-weight: 700;
    }
    .stMetric > div:nth-child(3) { /* Delta */
        font-size: 1rem;
        font-weight: 500;
    }

    /* Botões */
    .stButton > button {
        background-color: var(--primary-color);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.6rem 1.2rem;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    .stButton > button:hover {
        background-color: #a32525; /* Tom mais escuro do vermelho */
        box-shadow: 0 4px 8px var(--shadow-color);
        transform: translateY(-2px);
    }
    .stButton > button:active {
        transform: translateY(0);
    }

    /* Inputs (text_input, number_input, selectbox, date_input, text_area) */
    .stTextInput > div > div > input,
    .stNumberInput > div > div > input,
    .stSelectbox > div > div > div > div > div > input,
    .stDateInput > div > div > input,
    .stTextArea > div > div > textarea {
        background-color: rgba(60, 60, 60, 0.7);
        color: var(--text-color);
        border: 1px solid var(--card-border-color);
        border-radius: 8px;
        padding: 0.5rem 1rem;
    }
    .stTextInput > div > div > input:focus,
    .stNumberInput > div > div > input:focus,
    .stSelectbox > div > div > div > div > div > input:focus,
    .stDateInput > div > div > input:focus,
    .stTextArea > div > div > textarea:focus {
        border-color: var(--primary-color);
        box-shadow: 0 0 0 0.2rem rgba(var(--primary-color-rgb), 0.25);
    }

    /* Sidebar */
    .stSidebar {
        background-color: var(--card-bg-color);
        border-right: 1px solid var(--card-border-color);
        box-shadow: 4px 0 8px var(--shadow-color);
        backdrop-filter: blur(10px);
        -webkit-backdrop-filter: blur(10px);
    }
    .stSidebar .stSelectbox > div > div > div > div > div > input {
        background-color: rgba(60, 60, 60, 0.7);
        color: var(--text-color);
        border: 1px solid var(--card-border-color);
    }
    .stSidebar .stButton > button {
        background-color: var(--secondary-color);
    }
    .stSidebar .stButton > button:hover {
        background-color: #6a6a6a;
    }

    /* Mensagens de info, sucesso, erro, warning */
    .stAlert > div {
        border-radius: 8px;
        padding: 1rem;
    }
    .stAlert.stAlert--info { background-color: rgba(23, 162, 184, 0.2); border-color: var(--info-color); color: var(--info-color); }
    .stAlert.stAlert--success { background-color: rgba(40, 167, 69, 0.2); border-color: var(--success-color); color: var(--success-color); }
    .stAlert.stAlert--warning { background-color: rgba(255, 193, 7, 0.2); border-color: var(--warning-color); color: var(--warning-color); }
    .stAlert.stAlert--error { background-color: rgba(220, 53, 69, 0.2); border-color: var(--danger-color); color: var(--danger-color); }

    /* Divisor */
    .stDivider {
        border-top: 1px solid var(--card-border-color);
        margin: 1.5rem 0;
    }

    /* Tabela (st.dataframe) */
    .stDataFrame {
        border: none; /* A borda já é do container pai */
        box-shadow: none;
        background-color: transparent;
        padding: 0;
    }
    /* Estilo das células da tabela */
    .stDataFrame .dataframe-container .data-grid-container .data-grid .cell {
        background-color: rgba(60, 60, 60, 0.4); /* Fundo das células */
        color: var(--text-color);
        border-bottom: 1px solid rgba(80, 80, 80, 0.2);
        border-right: 1px solid rgba(80, 80, 80, 0.2);
    }
    /* Estilo do cabeçalho da tabela */
    .stDataFrame .dataframe-container .data-grid-container .data-grid .header-cell {
        background-color: rgba(50, 50, 50, 0.7); /* Fundo do cabeçalho */
        color: var(--text-color);
        font-weight: bold;
        border-bottom: 1px solid var(--card-border-color);
        border-right: 1px solid rgba(80, 80, 80, 0.2);
    }
    /* Estilo da linha selecionada */
    .stDataFrame .dataframe-container .data-grid-container .data-grid .row-hover {
        background-color: rgba(80, 80, 80, 0.6);
    }
    /* Estilo da linha Saldo Acumulado na Projeção Mensal */
    .stDataFrame .dataframe-container .data-grid-container .data-grid .cell[data-row-key*="Saldo Acumulado"] {
        background-color: #1e293b !important; /* Fundo escuro */
        color: white !important;
        font-weight: bold !important;
    }
    /* Cores condicionais para Saldo Acumulado */
    .stDataFrame .dataframe-container .data-grid-container .data-grid .cell[data-row-key*="Saldo Acumulado"][data-value^="R$ -"] {
        color: var(--danger-color) !important; /* Vermelho para negativo */
    }
    .stDataFrame .dataframe-container .data-grid-container .data-grid .cell[data-row-key*="Saldo Acumulado"]:not([data-value^="R$ -"]) {
        color: var(--success-color) !important; /* Verde para positivo */
    }
    /* Cores condicionais para Saldo do Mês */
    .stDataFrame .dataframe-container .data-grid-container .data-grid .cell[data-row-key*="Saldo do Mês"][data-value^="R$ -"] {
        color: var(--danger-color) !important; /* Vermelho para negativo */
    }
    .stDataFrame .dataframe-container .data-grid-container .data-grid .cell[data-row-key*="Saldo do Mês"]:not([data-value^="R$ -"]) {
        color: var(--success-color) !important; /* Verde para positivo */
    }

</style>
""", unsafe_allow_html=True)

# Configuração de autenticação
SCOPES = [
    'https://www.googleapis.com/auth/spreadsheets',
    'https://www.googleapis.com/auth/drive'
]

@st.cache_resource
def get_google_sheets():
    credentials = Credentials.from_service_account_info(
        st.secrets["gcp_service_account"],
        scopes=SCOPES
    )
    client = gspread.authorize(credentials)

    # Cole o ID da sua planilha aqui
    spreadsheet = client.open("Controle_Financeiro")

    return {
        'receitas': spreadsheet.worksheet("Receitas"),
        'despesas': spreadsheet.worksheet("Despesas"),
        'categorias': spreadsheet.worksheet("Categorias"),
        'formas_pagamento': spreadsheet.worksheet("Formas_Pagamento"),
        'cartoes': spreadsheet.worksheet("Cartoes")
    }

@st.cache_data(ttl=60)
def load_receitas():
    sheets = get_google_sheets()
    data = sheets['receitas'].get_all_records()
    df = pd.DataFrame(data)
    if not df.empty and len(df) > 0:
        df['Data'] = pd.to_datetime(df['Data'])
        df['Valor'] = pd.to_numeric(df['Valor'])
    return df

@st.cache_data(ttl=60)
def load_despesas():
    sheets = get_google_sheets()
    data = sheets['despesas'].get_all_records()
    df = pd.DataFrame(data)
    if not df.empty and len(df) > 0:
        df['Data'] = pd.to_datetime(df['Data'])
        df['Valor'] = pd.to_numeric(df['Valor'])
    return df

@st.cache_data(ttl=300)
def load_categorias():
    sheets = get_google_sheets()
    data = sheets['categorias'].get_all_records()
    return pd.DataFrame(data)

@st.cache_data(ttl=300)
def load_formas_pagamento():
    sheets = get_google_sheets()
    data = sheets['formas_pagamento'].get_all_records()
    df = pd.DataFrame(data)
    if not df.empty and 'Tipo_Pagamento' in df.columns:
        return df['Tipo_Pagamento'].tolist()
    return []

@st.cache_data(ttl=300)
def load_cartoes():
    sheets = get_google_sheets()
    data = sheets['cartoes'].get_all_records()
    df = pd.DataFrame(data)
    if not df.empty and 'Nome_Cartao' in df.columns:
        return df['Nome_Cartao'].tolist()
    return []

def add_receita(data, tipo_receita, categoria, valor, descricao):
    sheets = get_google_sheets()
    sheet = sheets['receitas']

    # Gera ID único
    receita_id = str(uuid.uuid4())[:8]

    nova_linha = [
        receita_id,
        data.strftime('%Y-%m-%d'),
        categoria,
        tipo_receita,
        valor,
        descricao
    ]

    sheet.append_row(nova_linha)
    st.cache_data.clear()

def add_despesa(data, categoria, forma_pagamento, cartao, valor_total, num_parcelas, descricao):
    sheets = get_google_sheets()
    sheet = sheets['despesas']

    # Gera ID do grupo de parcelas
    grupo_id = str(uuid.uuid4())[:8]

    # Calcula valor de cada parcela
    valor_parcela = valor_total / num_parcelas

    # Adiciona cada parcela
    for i in range(num_parcelas):
        despesa_id = str(uuid.uuid4())[:8]

        # CORREÇÃO: Adiciona meses corretamente ao invés de dias
        # Calcula o novo mês e ano
        mes_parcela = data.month + i
        ano_parcela = data.year

        # Ajusta ano se passar de 12 meses
        while mes_parcela > 12:
            mes_parcela -= 12
            ano_parcela += 1

        # Cria a data da parcela mantendo o mesmo dia
        # Se o dia não existir no mês (ex: 31 em fevereiro), usa o último dia do mês
        try:
            data_parcela = data.replace(year=ano_parcela, month=mes_parcela)
        except ValueError:
            # Dia não existe no mês (ex: 31/02), usa último dia do mês
            import calendar
            ultimo_dia = calendar.monthrange(ano_parcela, mes_parcela)[1]
            data_parcela = data.replace(year=ano_parcela, month=mes_parcela, day=ultimo_dia)

        # ORDEM CORRETA: ID | Data | Categoria | Forma_Pagamento | Cartao | Valor | Parcelas | Parcela_Atual | ID_Grupo_Parcelado | Descrição
        nova_linha = [
            despesa_id,                                      # ID
            data_parcela.strftime('%Y-%m-%d'),              # Data
            categoria,                                       # Categoria
            forma_pagamento,                                 # Forma_Pagamento
            cartao if cartao else "",                       # Cartao (vazio se não selecionado)
            round(valor_parcela, 2),                        # Valor
            num_parcelas,                                    # Parcelas
            i + 1,                                          # Parcela_Atual
            grupo_id,                                       # ID_Grupo_Parcelado
            f"{descricao} - Parcela {i+1}/{num_parcelas}"  # Descrição
        ]

        sheet.append_row(nova_linha)

    st.cache_data.clear()

def get_dados_mensais():
    df_receitas = load_receitas()
    df_despesas = load_despesas()

    # Se ambos estão vazios, retorna DataFrame vazio
    if (df_receitas.empty or len(df_receitas) == 0) and (df_despesas.empty or len(df_despesas) == 0):
        return pd.DataFrame()

    # Agrupa receitas por mês
    if not df_receitas.empty and len(df_receitas) > 0:
        df_receitas_temp = df_receitas.copy()
        df_receitas_temp['Mes'] = df_receitas_temp['Data'].dt.to_period('M')
        receitas_mensais = df_receitas_temp.groupby('Mes')['Valor'].sum()
    else:
        receitas_mensais = pd.Series(dtype=float)

    # Agrupa despesas por mês
    if not df_despesas.empty and len(df_despesas) > 0:
        df_despesas_temp = df_despesas.copy()
        df_despesas_temp['Mes'] = df_despesas_temp['Data'].dt.to_period('M')
        despesas_mensais = df_despesas_temp.groupby('Mes')['Valor'].sum()
    else:
        despesas_mensais = pd.Series(dtype=float)

    # Se ambas as séries estão vazias, retorna DataFrame vazio
    if receitas_mensais.empty and despesas_mensais.empty:
        return pd.DataFrame()

    # Combina dados
    df_mensal = pd.DataFrame({
        'Receitas': receitas_mensais,
        'Despesas': despesas_mensais
    }).fillna(0)

    df_mensal['Saldo'] = df_mensal['Receitas'] - df_mensal['Despesas']
    df_mensal.index = df_mensal.index.astype(str)

    return df_mensal.reset_index().rename(columns={'index': 'Mês'})

# Interface Principal
st.title("💰 Controle Financeiro Pessoal")

# Sidebar para navegação
menu = st.sidebar.selectbox(
    "Menu",
    ["📊 Dashboard", "📅 Projeção Mensal", "➕ Nova Receita", "➖ Nova Despesa", "📋 Histórico", "⚙️ Configurações"]
)

# Dashboard
if menu == "📊 Dashboard":
    st.header("Visão Geral")

    # Carrega dados
    df_receitas = load_receitas()
    df_despesas = load_despesas()
    df_mensal = get_dados_mensais()

    # Métricas do mês atual
    mes_atual = datetime.now().strftime('%Y-%m')

    col1, col2, col3 = st.columns(3)

    with col1:
        if not df_receitas.empty and len(df_receitas) > 0:
            receitas_mes = df_receitas[df_receitas['Data'].dt.strftime('%Y-%m') == mes_atual]['Valor'].sum()
        else:
            receitas_mes = 0
        st.metric("💵 Receitas (Mês Atual)", f"R$ {receitas_mes:,.2f}")

    with col2:
        if not df_despesas.empty and len(df_despesas) > 0:
            despesas_mes = df_despesas[df_despesas['Data'].dt.strftime('%Y-%m') == mes_atual]['Valor'].sum()
        else:
            despesas_mes = 0
        st.metric("💸 Despesas (Mês Atual)", f"R$ {despesas_mes:,.2f}")

    with col3:
        saldo_mes = receitas_mes - despesas_mes
        st.metric("💰 Saldo (Mês Atual)", f"R$ {saldo_mes:,.2f}",
                 delta=f"R$ {saldo_mes:,.2f}")

    # Gráfico de evolução mensal
    if not df_mensal.empty and len(df_mensal) > 0 and 'Mês' in df_mensal.columns:
        st.subheader("📈 Evolução Mensal")

        fig = go.Figure()

        fig.add_trace(go.Bar(
            name='Receitas',
            x=df_mensal['Mês'],
            y=df_mensal['Receitas'],
            marker_color='green'
        ))

        fig.add_trace(go.Bar(
            name='Despesas',
            x=df_mensal['Mês'],
            y=df_mensal['Despesas'],
            marker_color='red'
        ))

        fig.add_trace(go.Scatter(
            name='Saldo',
            x=df_mensal['Mês'],
            y=df_mensal['Saldo'],
            mode='lines+markers',
            line=dict(color='blue', width=3)
        ))

        fig.update_layout(
            barmode='group',
            height=400,
            xaxis_title="Mês",
            yaxis_title="Valor (R$)",
            hovermode='x unified'
        )

        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("📊 Adicione transações para visualizar os gráficos")

    # Gráficos de categorias e formas de pagamento
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("📊 Receitas por Categoria")
        if not df_receitas.empty and len(df_receitas) > 0 and 'Categoria' in df_receitas.columns:
            receitas_cat = df_receitas.groupby('Categoria')['Valor'].sum().reset_index()
            fig_rec = px.pie(receitas_cat, values='Valor', names='Categoria',
                            color_discrete_sequence=px.colors.sequential.Greens_r)
            st.plotly_chart(fig_rec, use_container_width=True)
        else:
            st.info("Nenhuma receita cadastrada ainda")

    with col2:
        st.subheader("📊 Despesas por Categoria")
        if not df_despesas.empty and len(df_despesas) > 0 and 'Categoria' in df_despesas.columns:
            despesas_cat = df_despesas.groupby('Categoria')['Valor'].sum().reset_index()
            fig_desp = px.pie(despesas_cat, values='Valor', names='Categoria',
                             color_discrete_sequence=px.colors.sequential.Reds_r)
            st.plotly_chart(fig_desp, use_container_width=True)
        else:
            st.info("Nenhuma despesa cadastrada ainda")

    # Despesas por cartão (apenas crédito)
    if not df_despesas.empty and len(df_despesas) > 0 and 'Cartao' in df_despesas.columns:
        despesas_credito = df_despesas[(df_despesas['Forma_Pagamento'] == 'Crédito') & (df_despesas['Cartao'] != '')]
        if not despesas_credito.empty and len(despesas_credito) > 0:
            st.subheader("💳 Despesas por Cartão de Crédito")
            despesas_cartao = despesas_credito.groupby('Cartao')['Valor'].sum().reset_index()
            fig_cartao = px.bar(despesas_cartao, x='Cartao', y='Valor',
                               color='Cartao',
                               color_discrete_sequence=px.colors.sequential.Blues)
            st.plotly_chart(fig_cartao, use_container_width=True)

# Nova Receita
elif menu == "➕ Nova Receita":
    st.header("Adicionar Nova Receita")

    df_categorias = load_categorias()

    if not df_categorias.empty and len(df_categorias) > 0:
        categorias_receita = df_categorias[df_categorias['Tipo'] == 'Receita']['Nome_Categoria'].tolist()
    else:
        categorias_receita = []
        st.warning("⚠️ Configure as categorias na aba 'Categorias' do Google Sheets primeiro!")

    with st.form("form_receita"):
        col1, col2 = st.columns(2)

        with col1:
            data_receita = st.date_input("Data", value=datetime.now())
            tipo_receita = st.selectbox("Tipo", ["Fixa", "Variável"])

        with col2:
            if categorias_receita:
                categoria_receita = st.selectbox("Categoria", categorias_receita)
            else:
                categoria_receita = st.text_input("Categoria")
            valor_receita = st.number_input("Valor (R$)", min_value=0.0, format="%.2f")

        descricao_receita = st.text_area("Descrição")

        submitted = st.form_submit_button("💾 Salvar Receita", use_container_width=True)

        if submitted:
            if valor_receita > 0 and categoria_receita:
                add_receita(data_receita, tipo_receita, categoria_receita,
                           valor_receita, descricao_receita)
                st.success("✅ Receita adicionada com sucesso!")
                st.balloons()
            else:
                st.error("❌ Por favor, preencha o valor e a categoria da receita.")

# Nova Despesa
elif menu == "➖ Nova Despesa":
    st.header("Adicionar Nova Despesa")

    df_categorias = load_categorias()
    formas_pagamento = load_formas_pagamento()
    cartoes = load_cartoes()

    if not df_categorias.empty and len(df_categorias) > 0:
        categorias_despesa = df_categorias[df_categorias['Tipo'] == 'Despesa']['Nome_Categoria'].tolist()
    else:
        categorias_despesa = []
        st.warning("⚠️ Configure as categorias na aba 'Categorias' do Google Sheets primeiro!")

    with st.form("form_despesa"):
        col1, col2 = st.columns(2)

        with col1:
            data_despesa = st.date_input("Data", value=datetime.now())
            if categorias_despesa:
                categoria_despesa = st.selectbox("Categoria", categorias_despesa)
            else:
                categoria_despesa = st.text_input("Categoria")
            valor_total_despesa = st.number_input("Valor Total (R$)", min_value=0.0, format="%.2f")

        with col2:
            if formas_pagamento:
                forma_pagamento_despesa = st.selectbox("Forma de Pagamento", formas_pagamento)
            else:
                forma_pagamento_despesa = st.text_input("Forma de Pagamento")

            num_parcelas_despesa = st.number_input("Número de Parcelas", min_value=1, value=1)

            cartao_despesa = None
            if forma_pagamento_despesa == 'Crédito':
                if cartoes:
                    cartao_despesa = st.selectbox("Cartão", cartoes)
                else:
                    cartao_despesa = st.text_input("Cartão")

        descricao_despesa = st.text_area("Descrição")

        submitted = st.form_submit_button("💾 Salvar Despesa", use_container_width=True)

        if submitted:
            if valor_total_despesa > 0 and categoria_despesa and forma_pagamento_despesa:
                add_despesa(data_despesa, categoria_despesa, forma_pagamento_despesa,
                           cartao_despesa, valor_total_despesa, num_parcelas_despesa, descricao_despesa)
                st.success("✅ Despesa(s) adicionada(s) com sucesso!")
                st.balloons()
            else:
                st.error("❌ Por favor, preencha o valor, categoria e forma de pagamento da despesa.")

# Histórico
elif menu == "📋 Histórico":
    st.header("Histórico de Transações")

    tab1, tab2 = st.tabs(["💵 Receitas", "💸 Despesas"])

    with tab1:
        df_receitas = load_receitas()
        if not df_receitas.empty and len(df_receitas) > 0:
            df_receitas_display = df_receitas.sort_values('Data', ascending=False).copy()
            df_receitas_display['Data'] = df_receitas_display['Data'].dt.strftime('%d/%m/%Y')
            df_receitas_display['Valor'] = df_receitas_display['Valor'].apply(lambda x: f"R$ {x:,.2f}")

            # Seleciona colunas para exibição
            colunas_exibir = ['Data', 'Categoria', 'Tipo_Receita', 'Valor', 'Descrição']
            colunas_disponiveis = [col for col in colunas_exibir if col in df_receitas_display.columns]

            st.dataframe(df_receitas_display[colunas_disponiveis], use_container_width=True, hide_index=True)

            # Totais
            st.metric("💰 Total de Receitas", f"R$ {df_receitas['Valor'].sum():,.2f}")
        else:
            st.info("Nenhuma receita cadastrada")

    with tab2:
        df_despesas = load_despesas()
        if not df_despesas.empty and len(df_despesas) > 0:
            df_despesas_display = df_despesas.sort_values('Data', ascending=False).copy()
            df_despesas_display['Data'] = df_despesas_display['Data'].dt.strftime('%d/%m/%Y')
            df_despesas_display['Valor'] = df_despesas_display['Valor'].apply(lambda x: f"R$ {x:,.2f}")

            # Seleciona colunas para exibição
            colunas_exibir = ['Data', 'Categoria', 'Forma_Pagamento', 'Cartao', 'Valor', 'Parcela_Atual', 'Parcelas', 'Descrição']
            colunas_disponiveis = [col for col in colunas_exibir if col in df_despesas_display.columns]

            st.dataframe(df_despesas_display[colunas_disponiveis], use_container_width=True, hide_index=True)

            # Totais
            col1, col2 = st.columns(2)
            with col1:
                st.metric("💸 Total de Despesas", f"R$ {df_despesas['Valor'].sum():,.2f}")

            with col2:
                if 'Forma_Pagamento' in df_despesas.columns:
                    despesas_credito = df_despesas[df_despesas['Forma_Pagamento'] == 'Crédito']['Valor'].sum()
                    st.metric("💳 Total em Crédito", f"R$ {despesas_credito:,.2f}")
        else:
            st.info("Nenhuma despesa cadastrada")

# Configurações
elif menu == "⚙️ Configurações":
    st.header("Configurações")

    st.subheader("📂 Categorias")

    df_categorias = load_categorias()

    if not df_categorias.empty and len(df_categorias) > 0:
        col1, col2 = st.columns(2)

        with col1:
            st.write("**Categorias de Receita:**")
            cat_receita = df_categorias[df_categorias['Tipo'] == 'Receita']['Nome_Categoria'].tolist()
            if cat_receita:
                for cat in cat_receita:
                    st.write(f"✅ {cat}")
            else:
                st.info("Nenhuma categoria de receita configurada")

        with col2:
            st.write("**Categorias de Despesa:**")
            cat_despesa = df_categorias[df_categorias['Tipo'] == 'Despesa']['Nome_Categoria'].tolist()
            if cat_despesa:
                for cat in cat_despesa:
                    st.write(f"✅ {cat}")
            else:
                st.info("Nenhuma categoria de despesa configurada")
    else:
        st.warning("⚠️ Nenhuma categoria configurada!")

    st.divider()

    # Formas de Pagamento e Cartões
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("💳 Formas de Pagamento")
        formas = load_formas_pagamento()
        if formas:
            for forma in formas:
                st.write(f"✅ {forma}")
        else:
            st.info("Configure na aba 'Formas_Pagamento'")

    with col2:
        st.subheader("💳 Cartões Cadastrados")
        cartoes = load_cartoes()
        if cartoes:
            for cartao in cartoes:
                st.write(f"✅ {cartao}")
        else:
            st.info("Configure na aba 'Cartoes'")

    st.divider()

    st.subheader("📊 Estrutura das Planilhas")

    with st.expander("📋 Estrutura da aba 'Receitas'"):
        st.code("""
ID | Data | Categoria | Tipo_Receita | Valor | Descrição
        """)

    with st.expander("📋 Estrutura da aba 'Despesas'"):
        st.code("""
ID | Data | Categoria | Forma_Pagamento | Cartao | Valor | Parcelas | Parcela_Atual | ID_Grupo_Parcelado | Descrição
        """)

    with st.expander("📋 Estrutura da aba 'Categorias'"):
        st.code("""
Tipo | Nome_Categoria
Receita | Salário
Receita | Freelance
Despesa | Alimentação
Despesa | Transporte
        """)

    with st.expander("📋 Estrutura da aba 'Formas_Pagamento'"):
        st.code("""
Tipo_Pagamento
PIX
Dinheiro
Débito
Crédito
        """)

    with st.expander("📋 Estrutura da aba 'Cartoes'"):
        st.code("""
Nome_Cartao
Nubank
Inter
Itaú
C6 Bank
Outro
        """)

    st.info("💡 Para adicionar ou editar, edite diretamente as abas no Google Sheets")

    st.divider()

    st.subheader("🔄 Atualizar Cache")
    if st.button("Limpar Cache e Recarregar Dados"):
        st.cache_data.clear()
        st.cache_resource.clear()
        st.success("✅ Cache limpo! Recarregando...")
        st.rerun()

# Projeção Mensal
elif menu == "📅 Projeção Mensal":
    st.header("Projeção Mensal - Receitas e Despesas Futuras")

    # Carrega dados
    df_receitas = load_receitas()
    df_despesas = load_despesas()

    # Define período de análise (próximos 12 meses a partir do mês atual)
    hoje = datetime.now()
    meses_futuros = 12

    # Cria lista de meses CORRETAMENTE
    lista_meses = []
    for i in range(meses_futuros):
        # Calcula o mês corretamente
        mes_atual = hoje.month + i
        ano_atual = hoje.year

        # Ajusta ano se passar de 12 meses
        while mes_atual > 12:
            mes_atual -= 12
            ano_atual += 1

        # Formata como YYYY-MM
        mes_str = f"{ano_atual}-{mes_atual:02d}"
        lista_meses.append(mes_str)

    # Prepara dados para a tabela transposta
    receitas_por_mes = {}
    despesas_por_mes = {}

    for mes in lista_meses:
        # Receitas do mês
        if not df_receitas.empty and len(df_receitas) > 0:
            receitas_mes = df_receitas[df_receitas['Data'].dt.strftime('%Y-%m') == mes]['Valor'].sum()
        else:
            receitas_mes = 0

        # Despesas do mês
        if not df_despesas.empty and len(df_despesas) > 0:
            despesas_mes = df_despesas[df_despesas['Data'].dt.strftime('%Y-%m') == mes]['Valor'].sum()
        else:
            despesas_mes = 0

        # Formata o mês para exibição
        mes_formatado = datetime.strptime(mes, '%Y-%m').strftime('%b/%Y')

        receitas_por_mes[mes_formatado] = receitas_mes
        despesas_por_mes[mes_formatado] = despesas_mes

    # Cria DataFrame transposto (meses como colunas) COM SALDO ACUMULADO
    df_projecao = pd.DataFrame({
        'Tipo': ['💵 Receitas', '💸 Despesas', '💰 Saldo do Mês', '📊 Saldo Acumulado'],
    })

    # Variável para acumular o saldo
    saldo_acumulado = 0

    # Adiciona cada mês como coluna
    for mes_formatado in receitas_por_mes.keys():
        receita = receitas_por_mes[mes_formatado]
        despesa = despesas_por_mes[mes_formatado]
        saldo_mes = receita - despesa
        saldo_acumulado += saldo_mes  # Acumula o saldo

        df_projecao[mes_formatado] = [receita, despesa, saldo_mes, saldo_acumulado]

    # Adiciona coluna de totais
    total_receitas = sum(receitas_por_mes.values())
    total_despesas = sum(despesas_por_mes.values())
    total_saldo_mes = total_receitas - total_despesas

    df_projecao['TOTAL'] = [
        total_receitas,
        total_despesas,
        total_saldo_mes,
        saldo_acumulado  # Saldo acumulado final
    ]

    # Métricas resumidas
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("💵 Total Receitas (12 meses)", f"R$ {total_receitas:,.2f}")

    with col2:
        st.metric("💸 Total Despesas (12 meses)", f"R$ {total_despesas:,.2f}")

    with col3:
        st.metric("💰 Saldo Total (12 meses)", f"R$ {total_saldo_mes:,.2f}")

    with col4:
        st.metric("📊 Saldo Acumulado Final", f"R$ {saldo_acumulado:,.2f}",
                 delta=f"R$ {saldo_acumulado:,.2f}")

    st.divider()

    # Tabela de projeção transposta
    st.subheader("📊 Tabela de Projeção Mensal")

    # Formata valores para exibição
    df_projecao_display = df_projecao.copy()

    # Formata todas as colunas numéricas
    for col in df_projecao_display.columns:
        if col != 'Tipo':
            df_projecao_display[col] = df_projecao_display[col].apply(lambda x: f"R$ {x:,.2f}")

    # Aplica estilo customizado com cores condicionais
    def style_table(row):
        styles = []
        for idx, val in enumerate(row):
            # Coluna Tipo (primeira coluna)
            if idx == 0:
                if row['Tipo'] == '📊 Saldo Acumulado':
                    styles.append('background-color: #1e293b; color: white; font-weight: bold')
                else:
                    styles.append('')
            else:
                # Colunas de valores
                if row['Tipo'] == '📊 Saldo Acumulado':
                    # Remove formatação para comparar
                    valor_str = str(val).replace('R$', '').replace('.', '').replace(',', '.').strip()
                    try:
                        valor = float(valor_str)
                        if valor >= 0:
                            styles.append('background-color: #1e293b; color: #10b981; font-weight: bold')  # Verde
                        else:
                            styles.append('background-color: #1e293b; color: #ef4444; font-weight: bold')  # Vermelho
                    except:
                        styles.append('background-color: #1e293b; color: white; font-weight: bold')
                elif row['Tipo'] == '💰 Saldo do Mês':
                    # Aplica cor no saldo do mês também
                    valor_str = str(val).replace('R$', '').replace('.', '').replace(',', '.').strip()
                    try:
                        valor = float(valor_str)
                        if valor >= 0:
                            styles.append('color: #10b981; font-weight: normal')  # Verde
                        else:
                            styles.append('color: #ef4444; font-weight: normal')  # Vermelho
                    except:
                        styles.append('')
                else:
                    styles.append('')
        return styles

    # Aplica o estilo
    styled_df = df_projecao_display.style.apply(style_table, axis=1)

    # Exibe tabela com estilo
    st.dataframe(
        styled_df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Tipo": st.column_config.TextColumn("", width="small"),
            "TOTAL": st.column_config.TextColumn("TOTAL", width="medium")
        }
    )

    st.info("💡 **Saldo Acumulado:** Soma progressiva dos saldos mensais. O saldo de cada mês se acumula para o próximo.")

    st.divider()

    # Gráfico de projeção
    st.subheader("📈 Gráfico de Projeção")

    # Prepara dados para o gráfico (sem a coluna TOTAL)
    meses_grafico = list(receitas_por_mes.keys())
    receitas_grafico = list(receitas_por_mes.values())
    despesas_grafico = list(despesas_por_mes.values())
    saldo_mes_grafico = [r - d for r, d in zip(receitas_grafico, despesas_grafico)]

    # Calcula saldo acumulado para o gráfico
    saldo_acumulado_grafico = []
    acumulado = 0
    for saldo in saldo_mes_grafico:
        acumulado += saldo
        saldo_acumulado_grafico.append(acumulado)

    fig = go.Figure()

    fig.add_trace(go.Scatter(
        name='Receitas',
        x=meses_grafico,
        y=receitas_grafico,
        mode='lines+markers',
        line=dict(color='green', width=3),
        marker=dict(size=8)
    ))

    fig.add_trace(go.Scatter(
        name='Despesas',
        x=meses_grafico,
        y=despesas_grafico,
        mode='lines+markers',
        line=dict(color='red', width=3),
        marker=dict(size=8)
    ))

    fig.add_trace(go.Scatter(
        name='Saldo do Mês',
        x=meses_grafico,
        y=saldo_mes_grafico,
        mode='lines+markers',
        line=dict(color='blue', width=2, dash='dash'),
        marker=dict(size=6)
    ))

    fig.add_trace(go.Scatter(
        name='Saldo Acumulado',
        x=meses_grafico,
        y=saldo_acumulado_grafico,
        mode='lines+markers',
        line=dict(color='purple', width=3),
        marker=dict(size=8),
        fill='tonexty',
        fillcolor='rgba(128, 0, 128, 0.1)'
    ))

    # Adiciona linha zero
    fig.add_hline(y=0, line_dash="dot", line_color="gray", opacity=0.5)

    fig.update_layout(
        height=500,
        xaxis_title="Mês",
        yaxis_title="Valor (R$)",
        hovermode='x unified',
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        )
    )

    st.plotly_chart(fig, use_container_width=True)

    # Detalhamento por categoria (opcional)
    with st.expander("🔍 Ver Detalhamento por Categoria"):
        col1, col2 = st.columns(2)

        with col1:
            st.write("**Receitas por Categoria (próximos 12 meses)**")
            if not df_receitas.empty and len(df_receitas) > 0:
                df_receitas_futuras = df_receitas[df_receitas['Data'] >= hoje]
                if not df_receitas_futuras.empty:
                    receitas_cat = df_receitas_futuras.groupby('Categoria')['Valor'].sum().reset_index()
                    receitas_cat = receitas_cat.sort_values('Valor', ascending=False)
                    receitas_cat['Valor'] = receitas_cat['Valor'].apply(lambda x: f"R$ {x:,.2f}")
                    st.dataframe(receitas_cat, use_container_width=True, hide_index=True)
                else:
                    st.info("Nenhuma receita futura cadastrada")
            else:
                st.info("Nenhuma receita cadastrada")

        with col2:
            st.write("**Despesas por Categoria (próximos 12 meses)**")
            if not df_despesas.empty and len(df_despesas) > 0:
                df_despesas_futuras = df_despesas[df_despesas['Data'] >= hoje]
                if not df_despesas_futuras.empty:
                    despesas_cat = df_despesas_futuras.groupby('Categoria')['Valor'].sum().reset_index()
                    despesas_cat = despesas_cat.sort_values('Valor', ascending=False)
                    despesas_cat['Valor'] = despesas_cat['Valor'].apply(lambda x: f"R$ {x:,.2f}")
                    st.dataframe(despesas_cat, use_container_width=True, hide_index=True)
                else:
                    st.info("Nenhuma despesa futura cadastrada")
            else:
                st.info("Nenhuma despesa cadastrada")