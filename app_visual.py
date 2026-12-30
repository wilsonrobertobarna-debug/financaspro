from datetime import datetime, timedelta
from dateutil.relativedelta import relativedelta
from fpdf import FPDF
import gspread
from google.oauth2.service_account import Credentials
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import ssl
import streamlit as st
import streamlit.components.v1 as components
import urllib.parse
import urllib.request
import time
import os
from PIL import Image

PASTA_COMPROVANTES = r"C:\FinancasPro_V602\Comprovantes" if os.name == "nt" else "comprovantes"

def salvar_comprovante_leve(arquivo_anexo, id_lancamento, data_ref):
    if arquivo_anexo is None:
        return ""

    subpasta = data_ref.strftime("%Y-%m")
    diretorio_destino = os.path.join(PASTA_COMPROVANTES, subpasta)
    os.makedirs(diretorio_destino, exist_ok=True)

    nome_original = getattr(arquivo_anexo, "name", "") or ""
    extensao = os.path.splitext(nome_original)[1].lower()

    if extensao == ".pdf":
        nome_arquivo = f"ID_{id_lancamento}.pdf"
        caminho_completo = os.path.join(diretorio_destino, nome_arquivo)
        with open(caminho_completo, "wb") as f_out:
            f_out.write(arquivo_anexo.getbuffer())
        return f"{subpasta}/{nome_arquivo}"

    nome_arquivo = f"ID_{id_lancamento}.jpg"
    caminho_completo = os.path.join(diretorio_destino, nome_arquivo)

    img = Image.open(arquivo_anexo)
    if img.mode in ("RGBA", "P"):
        img = img.convert("RGB")

    largura_max = 900
    if img.width > largura_max:
        proporcao = largura_max / float(img.width)
        nova_altura = int(float(img.height) * proporcao)
        img = img.resize((largura_max, nova_altura), Image.Resampling.LANCZOS)

    img.save(caminho_completo, format="JPEG", quality=75, optimize=True)
    return f"{subpasta}/{nome_arquivo}"
st.markdown(
    """
    <style>
    /* Esconde apenas o desenho original (a bike/ícone) sem criar fundo preto */
    [data-testid="stStatusWidget"] svg,
    [data-testid="stStatusWidget"] img,
    [data-testid="stStatusWidget"] label {
        display: none !important;
    }

    /* Garante que o container fique 100% transparente */
    [data-testid="stStatusWidget"] {
        background: transparent !important;
        border: none !important;
        box-shadow: none !important;
    }

    /* Coloca APENAS a estrelinha brilhando no lugar */
    [data-testid="stStatusWidget"]::after {
        content: "✨";
        font-size: 24px;
        display: inline-block;
        animation: brilhoGemini 1.2s infinite alternate ease-in-out;
    }

    @keyframes brilhoGemini {
        0% {
            transform: scale(0.85) rotate(-5deg);
            opacity: 0.5;
            filter: drop-shadow(0 0 2px rgba(138, 180, 248, 0.4));
        }
        100% {
            transform: scale(1.2) rotate(10deg);
            opacity: 1;
            filter: drop-shadow(0 0 10px rgba(138, 180, 248, 0.95));
        }
    }
    </style>
    """,
    unsafe_allow_html=True
)

# ==========================================
# 🔔 FUNÇÃO DE ALARME PARA O CELULAR (CORRIGIDA)
# ==========================================
def enviar_alerta_financas(
    titulo, mensagem, prioridade="high", tags="bell,moneybag"
):
    topico_secreto = "financaspro_wilson_segredo_777_WFPYChe815mnD"
    url = f"https://ntfy.sh/{topico_secreto}"

    try:
        # Garante que o título e a mensagem sejam convertidos para bytes UTF-8 corretamente
        data_bytes = mensagem.encode("utf-8")
        
        # Removemos emojis do título do cabeçalho para evitar o erro do Windows
        titulo_limpo = titulo.encode("latin-1", "ignore").decode("latin-1")

        req = urllib.request.Request(
            url,
            data=data_bytes,
            headers={"Title": titulo_limpo, "Priority": prioridade, "Tags": tags},
            method="POST",
        )
        context = ssl._create_unverified_context()
        resposta = urllib.request.urlopen(req, context=context)
        return True, resposta.getcode()
    except Exception as e:
        return False, str(e)

# ==========================================
# 🧪 TESTE RÁPIDO DE ARRANCADA (DISPARA AO INICIAR)
# ==========================================
if 'teste_ntfy_executado' not in st.session_state:
    enviar_alerta_financas(
        titulo="FinancasPro - Teste de Arranque", 
        mensagem="Alô Wilson! O canal com o ntfy.sh está ativo e operando com sucesso!", 
        prioridade="high"
    )
    st.session_state['teste_ntfy_executado'] = True

# 2. Cria um "alvo" no topo
st.markdown('<a id="top"></a>', unsafe_allow_html=True)


# Seu CSS que você já tinha:
st.markdown(
    """
<style>
    [data-testid="stSidebarNav"] { display: none !important; }
    .block-container { padding-top: 2.2rem !important; }
    div.stSelectbox { margin-bottom: -1.5rem !important; }
    hr { margin-top: 0.2rem !important; margin-bottom: 0.5rem !important; }
    header[data-testid="stHeader"] { background: transparent; }
</style>
""",
    unsafe_allow_html=True,
)

# Configuração da página
st.set_page_config(
    page_title="Painel Wilson",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# CSS GLOBAL: Joga para o topo e elimina espaçamentos excessivos de uma vez
st.markdown("""
<style>
    /* Oculta o menu lateral padrão */
    [data-testid="stSidebarNav"] {
        display: none !important;
    }
    
    /* Respiro ideal no topo */
    .block-container {
        padding-top: 2.2rem !important;
    }
    
    /* Aproxima bem o menu da linha divisória */
    div.stSelectbox {
        margin-bottom: -1.5rem !important;
    }
    hr {
        margin-top: 0.2rem !important;
        margin-bottom: 0.5rem !important;
    }

    /* CONGELA O TOPO (Painel Wilson, menu e linha) */
    /* Fixa o cabeçalho principal do Streamlit no topo da página */
    header[data-testid="stHeader"] {
        background: transparent;
    }
    
    /* Cria uma barra flutuante fixa com fundo sólido para o seu menu e título */
    .st-emotion-cache-18ni7ap, [data-testid="stVerticalBlock"]:has(> div > div > label:contains("Navegue pelo sistema")) {
        position: sticky;
        top: 0px;
        z-index: 99999;
        background-color: var(--background-color, #0e1117);
        padding-top: 10px;
        padding-bottom: 5px;
    }
</style>
""", unsafe_allow_html=True)

# ========================================================
# 1. TELA DE LOGIN (COMPACTA E CENTRALIZADA)
# ========================================================
if 'login' not in st.session_state:
    st.session_state.login = False

if not st.session_state.login:
    _, col_login, _ = st.columns([1, 1.5, 1])
    
    with col_login:
        st.markdown("<br><br>", unsafe_allow_html=True)
        st.markdown("### 🔒 Acesso Seguro - Painel Wilson")
        senha = st.text_input("Digite sua senha:", type="password", key="senha_input")
        
        if st.button("🔓 Desbloquear", use_container_width=True):
            if senha == "Wilson123":
                st.session_state.login = True
                st.rerun()
            else:
                st.error("Senha Incorreta.")
                
    st.stop()

# ========================================================
# 2. TOPO DO SISTEMA (FIXO NO TOPO / STICKY)
# ========================================================
# ========================================================
# 2. TOPO DO SISTEMA (FIXO NATIVO NO TOPO)
# ========================================================

st.markdown("""
<style>
    /* Oculta o menu lateral padrão */
    [data-testid="stSidebarNav"] {
        display: none !important;
    }
    
    /* Respiro ideal no topo da página */
    .block-container {
        padding-top: 1rem !important;
    }
</style>
""", unsafe_allow_html=True)

# Cria um container fixo nativo para o topo
topo_container = st.container()

with topo_container:
    st.markdown("""
    <style>
        /* Trava o container nativo no topo da tela sem criar riscos pretos */
        [data-testid="stVerticalBlock"]:has(> div > div > label:contains("Navegue pelo sistema")) {
            position: sticky;
            top: 0px;
            z-index: 999999;
            background-color: var(--background-color, #0e1117);
            padding-top: 10px;
            padding-bottom: 5px;
        }
    </style>
    """, unsafe_allow_html=True)
    
    st.markdown("## 🎮 Painel Wilson")

    if 'page' not in st.session_state:
        st.session_state.page = "💰 Finanças & Bancos"

    menu_itens = [
        "💰 Finanças & Bancos",
        "📋 Pendências",
        "🐾 Milo & Bolt",
        "🚗 Meu Veículo",
        "📄 WhatsApp",
        "📋 Relatório PDF",
        "📊 Análises & Configurações"
    ]

    nova_pagina = st.selectbox("Navegue pelo sistema:", menu_itens, index=menu_itens.index(st.session_state.page))

    if nova_pagina != st.session_state.page:
        st.session_state.page = nova_pagina
        st.rerun()

    st.markdown("---")
# ========================================================
# 3. CONTEÚDO DAS PÁGINAS
# ========================================================
if st.session_state.page == "💰 Finanças & Bancos":
    pass

elif st.session_state.page == "📋 Pendências":
    pass

elif st.session_state.page == "🐾 Milo & Bolt":
    pass

elif st.session_state.page == "🚗 Meu Veículo":
    pass

elif st.session_state.page == "📄 WhatsApp":
    pass

elif st.session_state.page == "📋 Relatório PDF":
    pass

elif st.session_state.page == "📊 Análises & Configurações":
    pass

if not st.session_state.login:
    # Criamos 3 colunas: esquerda e direita são vazias, o centro é a caixa de login
    col1, col_centro, col2 = st.columns([1, 2, 1])
    
    with col_centro:
        st.markdown("<br><br><br>", unsafe_allow_html=True) # Espaçamento superior
        st.markdown("### 🔒 Acesso Seguro")
        senha = st.text_input("Digite sua senha:", type="password")
        
        if st.button("🔓 Desbloquear Sistema"):
            if senha == "Wilson123": # Troque aqui pela sua senha real
                st.session_state.login = True
                st.rerun()
            else:
                st.error("Senha incorreta, Wilson!")
        
        st.markdown("<br><br>", unsafe_allow_html=True)
    
    st.stop() # Bloqueia o carregamento do restante do código abaixo
   

# Definições iniciais de data
agora_br = datetime.now() - timedelta(hours=3)
hoje_br = agora_br.date()

# FUNÇÃO AJUSTADA: Nome correto e acesso global ao 'sh'
def atualizar_meta_sheets(nome):
    global sh 
    novo_valor = st.session_state[f"m_{nome}"]
    
    try:
        ws_meta = sh.worksheet("Meta")
        celula = ws_meta.find(nome)
        
        if celula:
            # 1. A "Paulada": Apaga a memória antiga usando o parâmetro 'nome' correto
            if f"m_{nome}" in st.session_state:
                del st.session_state[f"m_{nome}"]
            
            # 2. Atualiza na planilha
            ws_meta.update_cell(celula.row, 2, novo_valor)
            
            # 3. Força a atualização do DataFrame de controle (para o gráfico ler o valor novo)
            if 'df_metas_config' in st.session_state:
                st.session_state['df_metas_config'].loc[st.session_state['df_metas_config']['Nome da Meta'] == nome, 'Valor Alvo'] = novo_valor
            
            # 4. Recarrega (O toast vai rodar logo após o rerun se você tirar o rerun daqui, 
            # ou você pode usar o toast antes do rerun)
            st.rerun() 
            
    except Exception as e:
        st.error(f"Erro ao salvar no Sheets: {e}")

st.set_page_config(
    page_title="FinançasPro",
    layout="wide",
    initial_sidebar_state="collapsed" # Isso fará a barra vir fechada por padrão
)

# 2. CONEXÃO (LIGA O MOTOR)
@st.cache_resource
def conectar():
    creds_dict = st.secrets.get("connections", {}).get("gsheets")
    if not creds_dict:
        st.error("⚠️ Wilson, verifique os Secrets!")
        st.stop()
    try:
        pk = str(creds_dict["private_key"]).replace("\\n", "\n").strip()
        if pk.startswith('"') and pk.endswith('"'):
            pk = pk[1:-1]
        final_creds = {
            "type": creds_dict["type"],
            "project_id": creds_dict["project_id"],
            "private_key_id": creds_dict.get("private_key_id"),
            "private_key": pk,
            "client_email": creds_dict["client_email"],
            "token_uri": creds_dict["token_uri"],
        }
        return gspread.authorize(
            Credentials.from_service_account_info(
                final_creds,
                scopes=[
                    "https://www.googleapis.com/auth/spreadsheets",
                    "https://www.googleapis.com/auth/drive",
                ],
            )
        )
    except Exception as e:
        st.error(f"Erro na conexão: {e}")
        st.stop()


@st.cache_resource(ttl=300)
def obter_planilha_e_abas(_client):
    try:
        planilha = _client.open_by_key("147vDx908UMco7LByhOZjCGWCOoX8pEyAq-xG2BHaaU4")
        aba_base = planilha.get_worksheet(0)
        try:
            aba_bancos = planilha.worksheet("Bancos")
        except Exception:
            aba_bancos = None
        return planilha, aba_base, aba_bancos
    except Exception:
        return None, None, None


client = conectar()
sh, ws_base, ws_bancos = obter_planilha_e_abas(client)

# 3. BLOCO DE CARREGAMENTO (Sincroniza Sheets com Session State)
if "metas_iniciadas" not in st.session_state and sh is not None:
    try:
        df_metas = pd.DataFrame(sh.worksheet("Meta").get_all_records())
        for index, row in df_metas.iterrows():
            nome = row["Nome da Meta"]
            valor_raw = row["Valor Alvo"]
            try:
                valor = float(valor_raw) if str(valor_raw).strip() != "" else 0.0
            except Exception:
                valor = 0.0
            st.session_state[f"m_{nome}"] = valor
        st.session_state["metas_iniciadas"] = True
    except Exception as e:
        st.error(f"Erro na planilha: {e}")

# 4. ESTILIZAÇÃO
st.markdown(
    """
    <style>
    [data-testid='stMetricLabel'], [data-testid='stMetricValue'] {
        font-size: 1.1rem !important; font-weight: bold !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# FUNÇÕES DE CARREGAMENTO DIRETO
def carregar_dados_gs():
    _, aba_base, _ = obter_planilha_e_abas(client)
    if aba_base is None:
        return pd.DataFrame()

    dados = aba_base.get_all_values()
    if len(dados) <= 1:
        return pd.DataFrame()

    # 🛡️ Limpa os espaços invisíveis de todos os cabeçalhos da planilha (ex: "Km " vira "Km")
    cabecalhos_limpos = [str(c).strip() for c in dados[0]]

    df = pd.DataFrame(dados[1:], columns=cabecalhos_limpos)
    df["Linha_Sheets"] = range(2, len(df) + 2)

    if "ID" in df.columns:
        df["ID"] = pd.to_numeric(df["ID"], errors="coerce").fillna(0).astype(int)
    else:
        df["ID"] = range(1, len(df) + 1)

    def p_float(v):
        try:
            return float(str(v).replace("R$", "").replace(".", "").replace(",", ".").strip())
        except Exception:
            return 0.0

    df["V_Num"] = df["Valor"].apply(p_float)
    df["DT"] = pd.to_datetime(df["Vencimento"], dayfirst=True, errors="coerce")
    df["Mes_Ano"] = df["DT"].dt.strftime("%m/%y")

    # Garante que a coluna Banco existe e está limpa
    if "Banco" not in df.columns:
        df["Banco"] = "Dinheiro"

    return df
        
    # --- 🚗 BLINDAGEM DAS COLUNAS DE VEÍCULO (KM E LITROS) ---
    if 'Km' not in df.columns:
        df['Km'] = 0.0
    else:
        df['Km'] = pd.to_numeric(df['Km'].astype(str).str.replace('.', '', regex=False).str.replace(',', '.', regex=False), errors='coerce').fillna(0.0)

    if 'Litros' not in df.columns:
        df['Litros'] = 0.0
    else:
        df['Litros'] = pd.to_numeric(df['Litros'].astype(str).str.replace('.', '', regex=False).str.replace(',', '.', regex=False), errors='coerce').fillna(0.0)
    # ---------------------------------------------------------
        
    return df

 
def carregar_bancos_manual_gs():
    if ws_bancos:
        dados = ws_bancos.get_all_values()
        if len(dados) > 1:
            return pd.DataFrame(dados[1:], columns=dados[0])
    return pd.DataFrame()
    
    
# --- RELATÓRIO BANCÁRIO (OCULTO NA TELA INICIAL) ---
with st.expander("📊 Clique aqui para ver o Relatório Bancário Completo"):
    df = carregar_dados_gs()
    df_bancos = carregar_bancos_manual_gs()

    # 1. Ajuste de Datas e Valores na Planilha Principal
    df["DT"] = pd.to_datetime(df["DT"], errors="coerce")
    hoje = pd.Timestamp.today().normalize()
    df["V_Num"] = pd.to_numeric(df["V_Num"], errors="coerce").fillna(0)

    # Listas para guardar faturas e lançamentos prestes a vencer (janela de 3 dias)
    cartoes_perto_vencer = []
    contas_perto_vencer = []
    total_geral_prestes_vencer = 0.0

    if not df_bancos.empty:
        qtd_colunas = 4

        def formatar_moeda(valor, simbolo="R$"):
            try:
                val_formatado = (
                    f"{float(valor):,.2f}"
                    .replace(",", "X")
                    .replace(".", ",")
                    .replace("X", ".")
                )
                return f"{simbolo} {val_formatado}"
            except:
                return f"{simbolo} 0,00"

        # --- 1. VARREDURA DOS BANCOS E CARTÕES DE CRÉDITO ---
        for i in range(0, len(df_bancos), qtd_colunas):
            cols = st.columns(qtd_colunas)
            linha = df_bancos.iloc[i : i + qtd_colunas]

            for j, (index, row) in enumerate(linha.iterrows()):
                with cols[j]:
                    nome_banco = row.iloc[0] if len(row) > 0 else "Banco"
                    val_str = (
                        str(row.iloc[1])
                        .replace("R$", "")
                        .replace("US$", "")
                        .replace("€", "")
                        .replace(".", "")
                        .replace(",", ".")
                        .strip()
                        if len(row) > 1
                        else "0"
                    )
                    saldo_inicial = (
                        float(val_str) if val_str and val_str != "nan" else 0.0
                    )
                    tipo_c = (
                        str(row.iloc[2]).strip().upper() if len(row) > 2 else ""
                    )

                    # Coluna E (índice 4) -> Dia de Vencimento do Cartão
                    dia_venc_raw = str(row.iloc[4]).strip() if len(row) > 4 else ""

                    # Coluna F (índice 5) -> Moeda
                    moeda_banco = (
                        str(row.iloc[5]).strip().upper()
                        if len(row) > 5 and str(row.iloc[5]).strip()
                        else "BRL"
                    )

                    if moeda_banco == "USD":
                        simb_moeda = "US$"
                    elif moeda_banco == "EUR":
                        simb_moeda = "€"
                    else:
                        simb_moeda = "R$"

                    b_up = str(nome_banco).upper()

                    # --- CARTÃO DE CRÉDITO ---
                    if "CARTA" in tipo_c or "CART" in b_up:
                        limite_cartao = saldo_inicial

                        mask = (
                            (df["Banco"] == nome_banco)
                            & (df["Status"].str.upper() == "PENDENTE")
                            & (df["DT"].dt.month == hoje.month)
                            & (df["DT"].dt.year == hoje.year)
                        )

                        usado = df.loc[mask, "V_Num"].sum()

                        if usado > 0:
                            val_exibicao = (
                                f"-{formatar_moeda(usado, simb_moeda)} 🔴"
                            )

                            if dia_venc_raw.isdigit():
                                dia_venc = int(dia_venc_raw)
                                try:
                                    dt_vencimento = pd.Timestamp(
                                        year=hoje.year,
                                        month=hoje.month,
                                        day=dia_venc,
                                    )
                                    dias_restantes = (dt_vencimento - hoje).days

                                    if -30 <= dias_restantes <= 3:
                                        if dias_restantes == 0:
                                            status_prazo = "VENCE HOJE!"
                                        elif dias_restantes < 0:
                                            status_prazo = f"VENCIDA HÁ {abs(dias_restantes)} DIA(S)"
                                        else:
                                            status_prazo = f"Vence em {dias_restantes} dia(s)"

                                        cartoes_perto_vencer.append(
                                            f"• {nome_banco}: {formatar_moeda(usado, simb_moeda)} ({status_prazo})"
                                        )
                                        total_geral_prestes_vencer += usado
                                except Exception:
                                    pass
                        else:
                            val_exibicao = formatar_moeda(0, simb_moeda)

                        st.metric(
                            label=f"💳 {nome_banco} (Usado Mês)",
                            value=val_exibicao,
                        )

                    elif (
                        "REFEIÇÃO" in tipo_c
                        or "VR" in b_up
                        or "VA" in b_up
                        or "ALIMENTAÇÃO" in b_up
                    ):
                        saldo_vr = saldo_inicial
                        st.metric(
                            label=f"🍽️ {nome_banco}",
                            value=formatar_moeda(saldo_vr, simb_moeda),
                        )

                    elif (
                        "VEICULO" in tipo_c
                        or "BEM" in tipo_c
                        or "CROSS" in b_up
                        or "LEAD" in b_up
                        or "MOTO" in b_up
                    ):
                        saldo_bem = saldo_inicial
                        st.metric(
                            label=f"🚗 {nome_banco}",
                            value=formatar_moeda(saldo_bem, simb_moeda),
                        )

                    else:
                        filtro = (df["Banco"] == nome_banco) & (
                            (df["Status"].str.upper() == "PAGO")
                            | (df["Status"] == "")
                        )
                        df_banco_atual = df[filtro]

                        entradas = df_banco_atual[
                            df_banco_atual["Tipo"] != "Despesa"
                        ]["V_Num"].sum()
                        saidas = df_banco_atual[
                            df_banco_atual["Tipo"] == "Despesa"
                        ]["V_Num"].sum()

                        saldo_atual = saldo_inicial + entradas - saidas
                        icone = "💰" if "INVEST" in tipo_c else "🏦"
                        is_investimento = "INVEST" in tipo_c

                        val_fmt = formatar_moeda(saldo_atual, simb_moeda)

                        # Regra de cor para banco negativo
                        if not is_investimento and saldo_atual < 0:
                            cor_texto = "#d32f2f"  # Vermelho
                            alerta_extra = " 🔴"
                        else:
                            cor_texto = "inherit"  # Cor padrão
                            alerta_extra = ""

                        # Ajustado para 18px para ficar no tamanho ideal e harmonioso
                        st.markdown(
                            f"""
                            <div style="background-color: transparent; padding: 2px 0px; border-radius: 4px;">
                                <div style="font-size: 13px; color: gray; margin-bottom: 2px;">{icone} {nome_banco}</div>
                                <div style="font-size: 18px; font-weight: 600; color: {cor_texto};">
                                    {val_fmt}{alerta_extra}
                                </div>
                            </div>
                            """,
                            unsafe_allow_html=True
                        )
       
        # --- 2. VARREDURA DOS LANÇAMENTOS, BOLETOS E RECEITAS (DESPESAS E RECEITAS PENDENTES) ---
        # Filtra lançamentos com Status PENDENTE (Despesas e Receitas)
        mask_pendentes = (df["Status"].str.upper() == "PENDENTE")
        df_pendentes = df[mask_pendentes]

        receitas_perto_vencer = []
        
        for index_p, row_p in df_pendentes.iterrows():
            # Evita contabilizar novamente transações de cartão de crédito agrupadas
            banco_transacao = str(row_p.get("Banco", "")).upper()
            if "CARTA" in banco_transacao or "CART" in banco_transacao:
                continue

            dt_venc = row_p["DT"]
            if pd.notnull(dt_venc):
                dias_restantes = (dt_venc - hoje).days
                tipo_transacao = str(row_p.get("Tipo", "Despesa")).strip()

                # Regra dos 3 dias para lembretes
                if -30 <= dias_restantes <= 3:
                    valor_conta = row_p["V_Num"]

                    # Captura Beneficiário/Descrição
                    beneficiario = ""
                    if len(row_p) > 9 and str(row_p.iloc[9]).strip():
                        beneficiario = str(row_p.iloc[9]).strip()
                    elif "Descrição" in row_p and str(row_p["Descrição"]).strip():
                        beneficiario = str(row_p["Descrição"]).strip()
                    else:
                        beneficiario = "Lançamento Pendente"

                    if dias_restantes == 0:
                        status_prazo = "VENCE/RECEBE HOJE!"
                    elif dias_restantes < 0:
                        status_prazo = f"ATRASADO HÁ {abs(dias_restantes)} DIA(S)"
                    else:
                        status_prazo = f"Em {dias_restantes} dia(s)"

                    if tipo_transacao == "Despesa":
                        contas_perto_vencer.append(
                            f"• {beneficiario}: R$ {valor_conta:,.2f} ({status_prazo})"
                        )
                        total_geral_prestes_vencer += valor_conta
                    else:
                        # Receita a receber
                        receitas_perto_vencer.append(
                            f"• {beneficiario}: R$ {valor_conta:,.2f} ({status_prazo})"
                        )

        # 📲 DISPARO AUTOMÁTICO DE NOTIFICAÇÃO DE CONTAS E RECEITAS DO DIA VIA NTFY
        if 'ntfy_alertas_diarios_enviado' not in st.session_state:
            mensagens_alerta = []
            
            if contas_perto_vencer:
                mensagens_alerta.append("🔻 **CONTAS A PAGAR:**\n" + "\n".join(contas_perto_vencer))
            
            if receitas_perto_vencer:
                mensagens_alerta.append("🟢 **RECEITAS A RECEBER:**\n" + "\n".join(receitas_perto_vencer))

            if mensagens_alerta:
                texto_final_ntfy = "\n\n".join(mensagens_alerta)
                enviar_alerta_financas(
                    titulo="FinancasPro - Lembretes do Dia",
                    mensagem=texto_final_ntfy,
                    prioridade="high",
                    tags="moneybag,bell"
                )
            st.session_state['ntfy_alertas_diarios_enviado'] = True

# --- INÍCIO DA ABA: 💰 Finanças & Bancos (COM GRÁFICO DE METAS) ---
if "💰" in st.session_state.page:
    
  # =========================================================================
    # 🔔 VERIFICAÇÃO AUTOMÁTICA E NTFY DA RESERVA DE EMERGÊNCIA (COM PEELLS TOPO)
    # =========================================================================
    import datetime as dt_mod
    from datetime import datetime
    import pandas as pd
    import requests
    
    try:
        from dateutil.relativedelta import relativedelta
    except ImportError:
        relativedelta = None

    # 🛡️ Mês e ano de início oficial do controle solicitado (Novembro de 2026)
    MES_INICIO_CONTROLE = 11
    ANO_INICIO_CONTROLE = 2026

    # 🔍 CAPTURA CORRETA DO MÊS ATRAVÉS DO st.pills DO TOPO ("Jan", "Fev", ..., "Nov")
    mapa_meses_num = {
        "Jan": 1, "Fev": 2, "Mar": 3, "Abr": 4, "Mai": 5, "Jun": 6, 
        "Jul": 7, "Ago": 8, "Set": 9, "Out": 10, "Nov": 11, "Dez": 12
    }

    mes_selecionado_txt = st.session_state.get('pills_topo', 'Nov')
    mes_exibicao = mapa_meses_num.get(mes_selecionado_txt, 11)
    
    # Se você tiver um seletor de ano na tela, ele pega aqui. Se não, assume 2026 por padrão
    ano_exibicao = int(st.session_state.get('ano_selecionado', st.session_state.get('ano_filtro', 2026)))

    # 🛑 TRAVA ABSOLUTA: Só roda e calcula se a tela estiver exibindo Novembro/2026 em diante!
    periodo_valido_exibicao = True
    if ano_exibicao < ANO_INICIO_CONTROLE:
        periodo_valido_exibicao = False
    elif ano_exibicao == ANO_INICIO_CONTROLE and mes_exibicao < MES_INICIO_CONTROLE:
        periodo_valido_exibicao = False

    # Apenas executa a lógica se o mês exibido for igual ou posterior a Novembro/2026
    if periodo_valido_exibicao:

        # 2. Carrega os parâmetros atualizados salvos no Google Sheets ou no session_state
        try:
            ws_reserva_check = sh.worksheet("Reserva_Financeira")
            dados_res_check = ws_reserva_check.get_all_values()
            if len(dados_res_check) > 1:
                val_ap_raw = str(dados_res_check[1][1]).replace('R$', '').strip()
                if ',' in val_ap_raw and '.' in val_ap_raw:
                    val_ap_raw = val_ap_raw.replace('.', '').replace(',', '.')
                else:
                    val_ap_raw = val_ap_raw.replace(',', '.')
                    
                aporte_planejado = float(val_ap_raw) if val_ap_raw else 300.0
                banco_reserva = str(dados_res_check[1][2]).strip() if len(dados_res_check[1]) > 2 and dados_res_check[1][2] else "Invest Pag. Bank"
                dia_limite = int(float(str(dados_res_check[1][3]).replace(',', '.'))) if len(dados_res_check[1]) > 3 and dados_res_check[1][3] else 10
            else:
                aporte_planejado = float(st.session_state.get('reserva_aporte_mensal', 300.0))
                banco_reserva = st.session_state.get('reserva_banco_escolhido', 'Invest Pag. Bank')
                dia_limite = int(st.session_state.get('reserva_dia_vencimento', 10))
        except Exception:
            aporte_planejado = float(st.session_state.get('reserva_aporte_mensal', 300.0))
            banco_reserva = st.session_state.get('reserva_banco_escolhido', 'Invest Pag. Bank')
            dia_limite = int(st.session_state.get('reserva_dia_vencimento', 10))
        
        if aporte_planejado > 0 and banco_reserva:
            hoje_dt = datetime.now()
            mes_atual = hoje_dt.month
            ano_atual = hoje_dt.year
            dia_atual = hoje_dt.day

            exibir_alerta = False
            tipo_alerta = None
            falta_aportar = 0.0
            msg_ntfy = ""

            if relativedelta is not None:
                data_mes_anterior = hoje_dt - relativedelta(months=1)
                mes_anterior = data_mes_anterior.month
                ano_anterior = data_mes_anterior.year
            else:
                mes_anterior = 12 if mes_atual == 1 else mes_atual - 1
                ano_anterior = ano_atual - 1 if mes_atual == 1 else ano_atual

            try:
                # Garante o DataFrame base correto
                if 'df' in locals():
                    df_base_reserva = df.copy()
                elif 'df_lancamentos' in locals():
                    df_base_reserva = df_lancamentos.copy()
                else:
                    df_base_reserva = df_base.copy()

                col_dt = 'DT' if 'DT' in df_base_reserva.columns else ('Data' if 'Data' in df_base_reserva.columns else df_base_reserva.columns[0])
                df_base_reserva['DT_Res'] = pd.to_datetime(df_base_reserva[col_dt], errors='coerce')
                
                col_v = 'V_Num' if 'V_Num' in df_base_reserva.columns else ('Valor' if 'Valor' in df_base_reserva.columns else 'V_NUM')

                checar_mes_ant = (ano_anterior, mes_anterior) >= (ANO_INICIO_CONTROLE, MES_INICIO_CONTROLE)
                total_aportado_ant = aporte_planejado

                if checar_mes_ant:
                    filtro_mes_ant = (
                        (df_base_reserva['DT_Res'].dt.month == mes_anterior) & 
                        (df_base_reserva['DT_Res'].dt.year == ano_anterior) &
                        (df_base_reserva['Banco'].astype(str).str.strip().str.upper() == str(banco_reserva).strip().upper()) &
                        (df_base_reserva['Descrição'].astype(str).str.contains('reserva', case=False, na=False))
                    )
                    if 'Status' in df_base_reserva.columns:
                        filtro_mes_ant = filtro_mes_ant & ((df_base_reserva['Status'].str.upper() == 'PAGO') | (df_base_reserva['Status'] == ''))
                    total_aportado_ant = df_base_reserva[filtro_mes_ant][col_v].sum()

                filtro_mes_atual = (
                    (df_base_reserva['DT_Res'].dt.month == mes_atual) & 
                    (df_base_reserva['DT_Res'].dt.year == ano_atual) &
                    (df_base_reserva['Banco'].astype(str).str.strip().str.upper() == str(banco_reserva).strip().upper()) &
                    (df_base_reserva['Descrição'].astype(str).str.contains('reserva', case=False, na=False))
                )
                if 'Status' in df_base_reserva.columns:
                    filtro_mes_atual = filtro_mes_atual & ((df_base_reserva['Status'].str.upper() == 'PAGO') | (df_base_reserva['Status'] == ''))

                df_aportes_atual = df_base_reserva[filtro_mes_atual]
                total_aportado_mes = df_aportes_atual[col_v].sum()
                
                data_ultimo_aporte = None
                if not df_aportes_atual.empty:
                    data_ultimo_aporte = df_aportes_atual['DT_Res'].max()
                    
            except Exception:
                total_aportado_ant = aporte_planejado
                total_aportado_mes = 0.0
                data_ultimo_aporte = None
                checar_mes_ant = False

            falta_aportar_mes = max(0.0, aporte_planejado - total_aportado_mes)
            falta_aportar_ant = max(0.0, aporte_planejado - total_aportado_ant)

            # Regras de Negócio:
            if checar_mes_ant and total_aportado_ant < aporte_planejado:
                exibir_alerta = True
                tipo_alerta = "vermelho_atrasado"
                falta_aportar = falta_aportar_ant
                mes_ref = f"{mes_anterior:02d}/{ano_anterior}"
                texto_personalizado = f"🚨 **Atenção: Aporte da Reserva de {mes_ref} Pendente!**\n\nO mês anterior fechou sem a identificação total do aporte."
                msg_ntfy = f"Aporte de Reserva ({mes_ref}) pendente! Falta R$ {falta_aportar:,.2f} no banco {banco_reserva}."
            else:
                if total_aportado_mes >= aporte_planejado:
                    if data_ultimo_aporte is not None:
                        dias_desde_aporte = (hoje_dt - data_ultimo_aporte).days
                        if 0 <= dias_desde_aporte <= 3:
                            exibir_alerta = True
                            tipo_alerta = "verde"
                    else:
                        exibir_alerta = True
                        tipo_alerta = "verde"
                else:
                    if dia_atual <= dia_limite:
                        exibir_alerta = True
                        tipo_alerta = "azul"
                        falta_aportar = falta_aportar_mes
                        msg_ntfy = f"Lembrete: Aporte da Reserva de R$ {falta_aportar:,.2f} vence dia {dia_limite}/{mes_atual:02d} ({banco_reserva})."
                    else:
                        exibir_alerta = True
                        tipo_alerta = "vermelho_atual"
                        falta_aportar = falta_aportar_mes
                        msg_ntfy = f"ATENÇÃO: Aporte da Reserva atrasado! Falta R$ {falta_aportar:,.2f} no banco {banco_reserva}."

            # Exibição dos Alertas Visuais na tela
            if exibir_alerta:
                if tipo_alerta == "verde":
                    st.success(f"🎉 **Aporte do mês concluído!**\n\n• **Banco:** {banco_reserva}\n• **Planejado:** R$ {aporte_planejado:,.2f}\n• **Aportado:** R$ {total_aportado_mes:,.2f}")
                elif tipo_alerta == "azul":
                    st.info(f"⏳ **Aporte em andamento (Vencimento: Dia {dia_limite}):**\n\n• **Banco:** {banco_reserva}\n• **Aportado até agora:** R$ {total_aportado_mes:,.2f} / R$ {aporte_planejado:,.2f}\n• **Falta aportar:** R$ {falta_aportar:,.2f} até o dia {dia_limite}/{mes_atual:02d}.")
                elif tipo_alerta == "vermelho_atual":
                    st.warning(f"🚨 **Atenção: Aporte da Reserva Pendente!**\n\nO dia limite ({dia_limite}/{mes_atual:02d}) já passou.\n• **Banco:** {banco_reserva}\n• **Aportado:** R$ {total_aportado_mes:,.2f}\n• **Falta:** R$ {falta_aportar:,.2f}")
                elif tipo_alerta == "vermelho_atrasado":
                    st.error(f"{texto_personalizado}\n\n• **Banco:** {banco_reserva}\n• **Falta pagar:** R$ {falta_aportar:,.2f}")

                # 📲 DISPARO DO NTFY (Apenas no mês corrente real)
                  #if msg_ntfy and tipo_alerta in ["azul", "vermelho_atual", "vermelho_atrasado"] and mes_exibicao == mes_atual:
                    #if 'ntfy_disparado_hoje' not in st.session_state:
                        #try:
                            #TOPICO_NTFY = st.session_state.get('topico_ntfy', 'finançaspro_wilson')
                            #requests.post(
                                #f"https://ntfy.sh/{TOPICO_NTFY}",
                                #data=msg_ntfy.encode('utf-8'),
                                #headers={"Title": "FinançasPro - Alerta de Reserva", "Priority": "high"}
                            #)
                            #st.session_state['ntfy_disparado_hoje'] = True
                        #except Exception:
                            #pass
        
        # ==========================================
        # 🔔 ENVIAR NOTIFICAÇÃO CONSOLIDADA NO CELULAR (OCULTADO)
        # ==========================================
        # if "alerta_enviado_hoje" not in st.session_state:
        #     st.session_state["alerta_enviado_hoje"] = False
        #
        # if not st.session_state["alerta_enviado_hoje"] and (
        #     cartoes_perto_vencer or contas_perto_vencer
        # ):
        #     blocos_mensagem = []
        #
        #     if cartoes_perto_vencer:
        #         lista_cartoes = "\n".join(cartoes_perto_vencer)
        #         blocos_mensagem.append(f"💳 CARTÕES DE CRÉDITO:\n{lista_cartoes}")
        #
        #     if contas_perto_vencer:
        #         lista_contas = "\n".join(contas_perto_vencer)
        #         blocos_mensagem.append(f"📋 CONTAS E BOLETOS:\n{lista_contas}")
        #
        #     corpo_mensagem = "\n\n".join(blocos_mensagem)
        #     mensagem_alerta = (
        #         f"Olá Wilson! Lançamentos próximos do vencimento:\n\n"
        #         f"{corpo_mensagem}\n\n"
        #         f"-----------------------------\n"
        #         f"💰 Total Geral: R$ {total_geral_prestes_vencer:,.2f}"
        #     )
        #
        #     # Dispara a notificação
        #     enviar_alerta_financas(
        #         titulo="FinancasPro - Avisos de Vencimento",
        #         mensagem=mensagem_alerta,
        #         prioridade="high",
        #         tags="credit_card,warning,moneybag",
        #     )
        #
        #     st.session_state["alerta_enviado_hoje"] = True

# INICIALIZA O CACHE NA SESSÃO
if "df_base" not in st.session_state:
    st.session_state["df_base"] = carregar_dados_gs()
if "df_bancos_info" not in st.session_state:
    st.session_state["df_bancos_info"] = carregar_bancos_manual_gs()

df_base = st.session_state["df_base"]
df_bancos_info = st.session_state["df_bancos_info"]


def atualizar_sessao():
    st.session_state["df_base"] = carregar_dados_gs()
    st.session_state["df_bancos_info"] = carregar_bancos_manual_gs()


if "df_base" not in st.session_state:
    atualizar_sessao()

df_base = st.session_state["df_base"]
df_bancos_info = st.session_state["df_bancos_info"]

        
# CARREGA OS BANCOS DINAMICAMENTE DA PLANILHA OU USA OS PADRÕES
if not df_bancos_info.empty:
    bancos_disponiveis = [str(x) for x in df_bancos_info.iloc[:, 0].tolist() if str(x).strip() != ""]
else:
    bancos_disponiveis = ["Santander", "Itaú", "Inter", "Nubank", "Dinheiro", "Pix", "XP", "Mercado Pago", "PicPay", "PagBank", "CEF"]

from datetime import datetime

def m_fmt(n): return f"R$ {n:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')

# FUNÇÃO PARA OBTER O VALOR PENDENTE ATUAL
def get_valor_pendente(df):
    now = datetime.now()
    end_of_month = datetime(now.year, now.month, 1) + relativedelta(months=1, days=-1)
    df_p = df[(df['Status'] == 'Pendente') & (df['DT'].dt.date <= end_of_month.date())]
    return df_p['V_Num'].sum()


# 4. SIDEBAR - NAVEGAÇÃO
# Exibe o teu logótipo diretamente do repositório
st.sidebar.image("FinançasPro - Wilson.png", use_container_width=True)

if st.sidebar.button("🔄 Atualizar dados do Sheets"):
    atualizar_sessao()
    st.cache_data.clear()
    st.rerun()


if 'page' not in st.session_state:
    st.session_state.page = "💰 Finanças & Bancos"

menu_itens = [
    #"💰 Finanças & Bancos", 
    #"📋Pendências", 
    #"🐾 Milo & Bolt", 
    # "🚗 Meu Veículo",  <-- Colocando o # aqui dentro, o Python ignora só ele!
    #"📄 WhatsApp", 
    #"📋 Relatório PDF", 
    #"📊 Análises & Configurações"
]
    
for item in menu_itens:
    if st.sidebar.button(item, use_container_width=True):
        st.session_state.page = item
        st.rerun()
 
st.sidebar.divider()
aba = st.session_state.page



# BARRINHA 1: NOVO LANÇAMENTO
if "expander_lancamento_aberto" not in st.session_state:
    st.session_state.expander_lancamento_aberto = False

if "up_comp_novo_ver" not in st.session_state:
    st.session_state.up_comp_novo_ver = 0

# --- GATILHO DE LIMPEZA DO FORMULÁRIO (ATRIBUIÇÃO SEGURA) ---
if st.session_state.get('limpar_form_pendente', False):
    st.session_state['val_novo_lancamento'] = 0.0
    st.session_state['par_novo_lancamento'] = 1
    st.session_state['desc_novo_lancamento'] = ""
    st.session_state['bnfc_novo_texto'] = ""
    st.session_state['sb_bnfc_novo_lancamento'] = ""
    st.session_state['input_km_lancamento'] = 0.0
    st.session_state['input_litros_lancamento'] = 0.0
    st.session_state['cat_novo_lancamento'] = "Outros"
    st.session_state.up_comp_novo_ver += 1  # Limpa o comprovante após salvar
    st.session_state['limpar_form_pendente'] = False
# -------------------------------------------------------------


with st.sidebar.expander("🚀 Novo Lançamento", expanded=st.session_state.expander_lancamento_aberto):
    
    # 1. O Banco fica FORA do formulário
    f_bnc = st.selectbox("Banco", bancos_disponiveis, key="sb_banco_novo_lancamento")
    st.markdown("")
    
    # Data da Compra
    f_compra = st.date_input("🛍️ Data da Compra", value=hoje_br, format="DD/MM/YYYY", key="dt_compra_novo_lancamento")
    
    # --- CÁLCULO INTELIGENTE DO VENCIMENTO ---
    vencimento_calculado = hoje_br
    eh_cartao = False
    dia_fech = 0
    dia_venc = 0
    
    if not df_bancos_info.empty and f_bnc:
        try:
            bancos_coluna_0 = df_bancos_info.iloc[:, 0].astype(str).str.strip()
            banco_alvo = str(f_bnc).strip()
            banco_row = df_bancos_info[bancos_coluna_0 == banco_alvo]
            
            if not banco_row.empty:
                tipo_conta = str(banco_row.iloc[0, 2]).strip().lower()
                
                if "cartão" in tipo_conta or "cartao" in tipo_conta:
                    eh_cartao = True
                    dia_fech = int(banco_row.iloc[0, 3])
                    dia_venc = int(banco_row.iloc[0, 4])
                    
                    ano_alvo = f_compra.year
                    mes_alvo = f_compra.month
                    
                    if f_compra.day >= dia_fech:
                        mes_alvo += 1
                        if mes_alvo > 12:
                            mes_alvo = 1
                            ano_alvo += 1
                            
                    import calendar
                    ultimo_dia_mes = calendar.monthrange(ano_alvo, mes_alvo)[1]
                    dia_real_venc = min(dia_venc, ultimo_dia_mes)
                    
                    vencimento_calculado = f_compra.replace(year=ano_alvo, month=mes_alvo, day=dia_real_venc)
        except Exception:
            eh_cartao = False

    st.markdown("")
    if eh_cartao:
        st.markdown(f"📅 **Vencimento (Cartão - Fech: {dia_fech} / Venc: {dia_venc}):** `{vencimento_calculado.strftime('%d/%m/%Y')}`")
        t_dat = vencimento_calculado
    else:
        t_dat = st.date_input("📅 Data de Vencimento", value=hoje_br, format="DD/MM/YYYY", key="dt_vencimento_banco_comum")

    st.markdown("")

    # --- 🚗 CATEGORIA TAMBÉM FORA DO FORMULÁRIO (FIM DO LOOP E DA TELA ROSA) ---
    f_cat = st.selectbox("Categoria", ["Mercado", "Aluguel", "Luz/Água", "Assinatura", "Rendimento", "Aplicação", "Vale Alimentação", "Restaurante", "Celular", "Anuidade", "Seguro", "Internet", "Vestuário", "Salário", "Reembolso", "Moradia", "Saúde", "Taxas", "Depósito", "Plano Assistencial", "Transporte", "Previdência", "Outros", "Pet: Milo", "Pet: Bolt", "Milo & Bolt", "Veículo", "Combustível", "Educação", "Manutenção"], key="cat_novo_lancamento") 
    
    f_km = 0.0
    f_litros = 0.0
    cat_limpa = str(f_cat).strip().title()

    if cat_limpa in ["Combustível", "Manutenção", "Veículo"]:
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("⚙️ **Dados do Veículo**")
        
        col_km_f, col_lit_f = st.columns(2)
        with col_km_f:
            f_km = st.number_input("Quilometragem (Km)", min_value=0.0, step=1.0, format="%.0f", key="input_km_lancamento")
        with col_lit_f:
            if cat_limpa == "Combustível":
                f_litros = st.number_input("Litros", min_value=0.0, step=0.01, format="%.2f", key="input_litros_lancamento")
            else:
                f_litros = 0.0

    st.markdown("")

   # 2. Agora entra o formulário limpo apenas com os dados de valor, descrição e salvamento
    with st.form("f_novo"):
        f_val = st.number_input("Valor", min_value=-100000.0, value=0.0, step=0.01, format="%.2f", key="val_novo_lancamento")
        f_par = st.number_input("Parcelas", min_value=1, value=1, key="par_novo_lancamento")
        f_desc = st.text_input("📝 Descrição", key="desc_novo_lancamento")
        
        # --- BENEFICIÁRIO COM AUTOCOMPLETAR DA COLUNA J ---
        beneficiarios_unicos = []
        if not df_base.empty and 'Beneficiário' in df_base.columns:
            nomes_brutos = df_base['Beneficiário'].dropna().astype(str)
            unicos_dict = {}
            for n in nomes_brutos:
                n_limpo = n.strip()
                if n_limpo and n_limpo.lower() != 'nan':
                    chave = n_limpo.lower()
                    if chave not in unicos_dict:
                        unicos_dict[chave] = n_limpo
            beneficiarios_unicos = sorted(list(unicos_dict.values()))
        
        opcoes_beneficiario = [""] + beneficiarios_unicos
        f_bnfc = st.selectbox("👤 Beneficiário (Histórico)", options=opcoes_beneficiario, key="sb_bnfc_novo_lancamento")
        
        st.markdown("")
        f_bnfc_novo = st.text_input("Ou digite um novo Beneficiário:", key="bnfc_novo_texto")
        beneficiario_final = f_bnfc_novo.strip() if f_bnfc_novo.strip() else f_bnfc
        
        f_tip = st.selectbox("Tipo", ["Despesa", "Receita", "Rendimento"], key="tip_novo_lancamento")
        
        st.markdown("<br>", unsafe_allow_html=True)
        f_sta = st.selectbox("Status", ["Pago", "Pendente"], key="status_pagamento_novo_form")
        st.markdown("<br>", unsafe_allow_html=True)
        
        # --- 🔍 AVISO PREVENTIVO DE DUPLICIDADE (DENTRO DO FORM) ---
        # Aqui ele já avisa antes de você clicar em salvar se achar algo igual na base
        tem_duplicado = False
        if not df_base.empty:
            duplicado_teste = df_base[
                (df_base['V_Num'] == float(f_val)) & 
                (df_base['DT'].dt.date == t_dat) & 
                (df_base['Descrição'].astype(str).str.strip().str.lower() == f_desc.strip().lower())
            ]
            if not duplicado_teste.empty and f_val > 0:
                tem_duplicado = True
        
        confirma_dup = False
        if tem_duplicado:
            st.warning(f"⚠️ **Atenção:** Já existe um lançamento idêntico ({f_desc} - R$ {f_val:,.2f}) para hoje!")
            confirma_dup = st.checkbox("Sim, quero duplicar este lançamento mesmo assim", key="chk_confirma_dup")
        # -----------------------------------------------------------
        st.markdown("<br>", unsafe_allow_html=True)
        anexo_novo_mob = st.file_uploader(
            "📎 Anexar comprovante (opcional — JPG, PNG ou PDF)",
            type=["jpg", "jpeg", "png", "pdf"],
            key=f"up_comp_novo_mob_{st.session_state.up_comp_novo_ver}",
        )
        st.markdown("<br>", unsafe_allow_html=True)
        botao_salvar = st.form_submit_button("Salvar Lançamento")

    # 3. Processamento do salvamento fora/logo após o form
    if botao_salvar:
        if f_val == 0:
            st.warning("⚠️ O campo 'Valor' deve ser maior que zero!")
            st.stop()
        
        if not f_desc.strip():
            st.warning("⚠️ O campo 'Descrição' não pode ficar em branco!")
            st.stop()
            
        if not beneficiario_final.strip():
            st.warning("⚠️ Selecione um Beneficiário no histórico ou digite um novo no campo abaixo!")
            st.stop()
            
        # Se encontrou duplicado e o usuário NÃO marcou a caixa lá em cima, barra aqui de primeira
        if tem_duplicado and not confirma_dup:
            st.warning("❌ Marque a caixa de confirmação de duplicidade no formulário acima para prosseguir com o salvamento.")
            st.stop()
            
        # Caso contrário, segue o baile e salva no Google Sheets normalmente!
        st.success("✅ Lançamento processado com sucesso!")
            
        # --- LEITURA SEGURA DOS DADOS DA PLANILHA (EVITA GSPREAD EXCEPTION) ---
        try:
            raw_data = ws_base.get_all_values()
            if len(raw_data) > 1:
                import pandas as pd
                header = [str(c).strip() for c in raw_data[0]]
                rows = raw_data[1:]
                todos_dados = []
                for r in rows:
                    # Garante que a linha preenche todas as colunas do cabeçalho
                    padded_row = r + [''] * (len(header) - len(r))
                    todos_dados.append(dict(zip(header, padded_row)))
            else:
                todos_dados = []
        except Exception:
            todos_dados = []
            
        if todos_dados:
            import pandas as pd
            df_temp = pd.DataFrame(todos_dados)
            if 'ID' in df_temp.columns and not df_temp['ID'].isna().all():
                # Converte para numérico com segurança antes de achar o max
                df_temp['ID'] = pd.to_numeric(df_temp['ID'], errors='coerce').fillna(0)
                proximo_id = int(df_temp['ID'].max()) + 1
            else:
                proximo_id = 1
        else:
            proximo_id = 1

        v_str = f"{f_val:.2f}".replace('.', ',')
        f_compra_str = f_compra.strftime("%d/%m/%Y")
        
       # --- 📎 SALVA O COMPROVANTE UMA ÚNICA VEZ ANTES DO LOOP ---
        caminho_comp_novo = ""
        if anexo_novo_mob is not None:
            try:
                caminho_comp_novo = salvar_comprovante_leve(anexo_novo_mob, str(proximo_id), f_compra)
            except Exception as e:
                st.warning(f"⚠️ Lançamento salvo, mas não foi possível anexar o comprovante: {e}")
                caminho_comp_novo = ""

        v_str = f"{f_val:.2f}".replace('.', ',')
        f_compra_str = f_compra.strftime("%d/%m/%Y")
        
        for i in range(f_par):
            nova_data = t_dat + relativedelta(months=i)
            
            if f_par > 1:
                desc_com_parcela = f"{f_desc.strip()} {i+1}/{f_par}"
            else:
                desc_com_parcela = f_desc.strip()
            
            ws_base.append_row([
                nova_data.strftime("%d/%m/%Y"),
                v_str,
                desc_com_parcela,
                f_cat,
                f_tip,
                f_bnc,
                f_sta,
                f_compra_str,
                proximo_id + i,
                beneficiario_final,
                f_km,               # Salva o Km preenchido (col 11)
                f_litros,           # Salva os litros preenchidos (col 12)
                caminho_comp_novo,  # Mesmo comprovante em todas as parcelas (col 13)
            ])
        
        st.toast(f"✅ Lançamento {proximo_id} salvo!", icon="💰")
        
        st.session_state['limpar_form_pendente'] = True
        st.session_state.ignorar_duplicidade = False
        
        import time
        time.sleep(1.5)
        
        atualizar_sessao()
        st.rerun()


# --- BARRINHA DE NOTIFICAÇÕES ---
with st.sidebar.expander("📢 Central de Notificações"):
    st.markdown("Dispare avisos manuais de vencimentos ou pagamentos:")
    
    import urllib.parse

    # Botão de WhatsApp
    if st.button("💬 Gerar Link para o WhatsApp", key="btn_whats"):
        try:
            df_atual = carregar_dados_gs()
            
            if df_atual is not None and not df_atual.empty:
                import datetime
                hoje = datetime.date.today()
                
                if 'DT' in df_atual.columns:
                    df_hoje = df_atual[df_atual['DT'].dt.date == hoje]
                else:
                    df_hoje = pd.DataFrame()
                
                def formata_br(v):
                    try:
                        s = f"{float(v):,.2f}"
                        return s.replace(",", "X").replace(".", ",").replace("X", ".")
                    except:
                        return "0,00"

                # Monta a mensagem limpa em texto puro para o WhatsApp
                texto_whats = f"*FinançasPro - Extrato do Dia ({hoje.strftime('%d/%m/%Y')})*\n\n"
                texto_whats += "Olá, Wilson! Segue o extrato detalhado de hoje:\n\n"
                
                if not df_hoje.empty:
                    total_entradas = 0
                    total_saidas = 0
                    
                    for index, row in df_hoje.iterrows():
                        tipo_lanc = str(row.get('Tipo', row.get('Tipo de Lançamento', 'Despesa'))).strip().upper()
                        data_lanc = row.get('Vencimento', row.get('Data', 'Data não informada'))
                        beneficiario = row.get('Beneficiário', row.get('Favorecido', 'Não informado'))
                        descricao = row.get('Descrição', row.get('Historico', 'Sem descrição'))
                        valor = row.get('V_Num', 0)
                        
                        if 'RECEITA' in tipo_lanc or 'RENDIMENTO' in tipo_lanc:
                            total_entradas += valor
                        else:
                            total_saidas += valor
                        
                        texto_whats += f"• *[{tipo_lanc}]*\n"
                        texto_whats += f"  Data: {data_lanc}\n"
                        texto_whats += f"  Beneficiário: {beneficiario}\n"
                        texto_whats += f"  Descrição: {descricao}\n"
                        texto_whats += f"  Valor: R$ {formata_br(valor)}\n"
                        texto_whats += "----------------------------------------\n"
                    
                    texto_whats += f"\n*Total de Entradas:* R$ {formata_br(total_entradas)}\n"
                    texto_whats += f"*Total de Saídas:* R$ {formata_br(total_saidas)}\n"
                    texto_whats += f"*Total de registros:* {len(df_hoje)}\n"
                else:
                    texto_whats += "Nenhum lançamento registrado para hoje.\n"

                texto_whats += "\n_Mensagem gerada automaticamente pelo seu sistema FinançasPro._"
                
                # Codifica o texto para o link universal do WhatsApp
                texto_codificado = urllib.parse.quote(texto_whats)
                link_whatsapp = f"https://api.whatsapp.com/send?text={texto_codificado}"
                
                st.success("✅ Extrato gerado com sucesso!")
                
                # Exibe o botão verde bonito que abre o WhatsApp na hora
                st.markdown(
                    f'<a href="{link_whatsapp}" target="_blank"><button style="background-color:#25D366; color:white; border:none; padding:12px 20px; border-radius:5px; cursor:pointer; font-weight:bold; font-size:16px; width:100%;">🚀 Abrir no WhatsApp</button></a>',
                    unsafe_allow_html=True
                )
            else:
                st.warning("⚠️ Planilha vazia ou sem dados para enviar.")
                
        except Exception as e:
            st.error(f"❌ Erro ao gerar link do WhatsApp: {e}")
            
    st.markdown("---")
        
    # Botão de E-mail com Resumo Detalhado do Dia em HTML (Com Cores por Tipo)
    if st.button("📧 Enviar Resumo por E-mail", key="btn_email"):
        remetente = "wilsonrobertobarna@gmail.com"
        senha_app = "xbud ssyt bpwu ntrx"
        destinatario = "wilsonrobertobarna@gmail.com"
        
        try:
            df_atual = carregar_dados_gs()
            
            if df_atual is not None and not df_atual.empty:
                import datetime
                hoje = datetime.date.today()
                
                if 'DT' in df_atual.columns:
                    df_hoje = df_atual[df_atual['DT'].dt.date == hoje]
                else:
                    df_hoje = pd.DataFrame()
                
                def formata_br(v):
                    try:
                        s = f"{float(v):,.2f}"
                        return s.replace(",", "X").replace(".", ",").replace("X", ".")
                    except:
                        return "0,00"

                html_corpo = f"""
                <html>
                <body style="font-family: Arial, sans-serif; color: #333; line-height: 1.6;">
                    <h2 style="color: #1f4e78;">FinançasPro - Extrato do Dia ({hoje.strftime('%d/%m/%Y')})</h2>
                    <p>Olá, Wilson! Segue o extrato detalhado dos lançamentos de hoje:</p>
                    <hr style="border: none; border-top: 1px solid #ccc;">
                """
                
                if not df_hoje.empty:
                    total_entradas = 0
                    total_saidas = 0
                    
                    for index, row in df_hoje.iterrows():
                        tipo_lanc = str(row.get('Tipo', row.get('Tipo de Lançamento', 'Despesa'))).strip().lower()
                        data_lanc = row.get('Vencimento', row.get('Data', 'Data não informada'))
                        beneficiario = row.get('Beneficiário', row.get('Favorecido', 'Não informado'))
                        descricao = row.get('Descrição', row.get('Historico', 'Sem descrição'))
                        valor = row.get('V_Num', 0)
                        
                        # Separa a soma entre Entradas (Receita/Rendimento) e Saídas (Despesa)
                        if 'receita' in tipo_lanc or 'rendimento' in tipo_lanc:
                            total_entradas += valor
                        else:
                            total_saidas += valor
                        
                        # Define a cor e o texto do tipo
                        if 'receita' in tipo_lanc:
                            cor_tipo = "#27ae60"  # Verde
                            tipo_texto = "RECEITA"
                        elif 'rendimento' in tipo_lanc:
                            cor_tipo = "#2980b9"  # Azul
                            tipo_texto = "RENDIMENTO"
                        else:
                            cor_tipo = "#c0392b"  # Vermelho
                            tipo_texto = "DESPESA"
                        
                        html_corpo += f"""
                        <div style="margin-bottom: 15px; padding: 10px; background-color: #f9f9f9; border-left: 4px solid {cor_tipo};">
                            <span style="color: {cor_tipo}; font-weight: bold; font-size: 14px;">[{tipo_texto}]</span><br>
                            <b>Data:</b> {data_lanc}<br>
                            <b>Beneficiário:</b> {beneficiario}<br>
                            <b>Descrição:</b> {descricao}<br>
                            <b>Valor:</b> R$ {formata_br(valor)}
                        </div>
                        """
                    
                    html_corpo += f"""
                    <hr style="border: none; border-top: 1px solid #ccc;">
                    <p>
                        <b>Total de Entradas:</b> <span style="color: #27ae60;">R$ {formata_br(total_entradas)}</span><br>
                        <b>Total de Saídas:</b> <span style="color: #c0392b;">R$ {formata_br(total_saidas)}</span><br>
                        <b>Total de registros:</b> {len(df_hoje)}
                    </p>
                    """
                else:
                    html_corpo += "<p>Nenhum lançamento registrado para hoje.</p>"

                html_corpo += """
                    <br><p style="font-size: 12px; color: #7f8c8d;">Mensagem gerada automaticamente pelo seu sistema FinançasPro.</p>
                </body>
                </html>
                """
            else:
                html_corpo = "<p>Olá, Wilson! O sistema FinançasPro está operando, mas a planilha retornou vazia.</p>"

            assunto = f"FinançasPro - Extrato do Dia ({datetime.date.today().strftime('%d/%m/%Y')})"

            import smtplib
            from email.mime.text import MIMEText
            from email.mime.multipart import MIMEMultipart

            msg = MIMEMultipart()
            msg['From'] = remetente
            msg['To'] = destinatario
            msg['Subject'] = assunto
            msg.attach(MIMEText(html_corpo, 'html', 'utf-8'))

            servidor = smtplib.SMTP('smtp.gmail.com', 587)
            servidor.starttls()
            servidor.login(remetente, senha_app)
            servidor.sendmail(remetente, destinatario, msg.as_string())
            servidor.quit()
            
            st.sidebar.success("✅ E-mail com totais separados enviado com sucesso!")
        except Exception as e:
            st.sidebar.error(f"❌ Erro ao enviar e-mail: {e}")            
       
# --- BARRINHA 2: TRANSFERÊNCIA ---
with st.sidebar.expander("💸 Transferência", expanded=False):
    
    # GARANTE A DATA ATUAL NO FUSO DE SÃO PAULO USANDO NATIVO DO PYTHON
    from datetime import datetime
    from zoneinfo import ZoneInfo
    data_hoje_br = datetime.now(ZoneInfo("America/Sao_Paulo")).date()

    # Verifica se o gatilho de limpeza está ativo antes de desenhar os inputs
    if st.session_state.get("gatilho_limpar_transf", False):
        st.session_state["t_val_key"] = 0.0
        st.session_state["input_nota_transf"] = ""
        st.session_state["input_meses_transf"] = 1
        st.session_state["taxa_cambio_val"] = 1.0
        if bancos_disponiveis:
            st.session_state["transf_destino_select"] = bancos_disponiveis[0]
        st.session_state["gatilho_limpar_transf"] = False

    # ÚNICA definição de data com chave exclusiva para evitar conflito
    t_dat = st.date_input("Data Inicial", value=data_hoje_br, format="DD/MM/YYYY", key="t_dat_key")
    
    t_val = st.number_input("Valor", min_value=0.0, step=0.01, format="%.2f", key="t_val_key")
    t_orig = st.selectbox("Origem (Sai):", bancos_disponiveis, key="transf_origem_select")
    
    st.markdown("")
    t_dest = st.selectbox("Destino (Entra):", bancos_disponiveis, key="transf_destino_select")
    
    # --- LEITURA DA MOEDA DIRETO DA ABA DE BANCOS (Coluna F / Índice 5) ---
    try:
        dados_bancos = ws_bancos.get_all_values()
        dict_moedas_bancos = {}
        for linha in dados_bancos[1:]:  # Pula o cabeçalho
            if len(linha) >= 1:
                nome_banco = linha[0]
                moeda_banco = linha[5].strip().upper() if len(linha) > 5 and linha[5].strip() else "BRL"
                dict_moedas_bancos[nome_banco] = moeda_banco
    except:
        dict_moedas_bancos = {}

    moeda_origem = dict_moedas_bancos.get(t_orig, "BRL")
    moeda_destino = dict_moedas_bancos.get(t_dest, "BRL")

    # Variáveis padrão
    t_valor_final = t_val
    t_taxa = 1.0

    # Se as moedas forem diferentes, gerencia o câmbio
    if moeda_origem != moeda_destino:
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown(f"💱 **Câmbio Detectado: {moeda_origem} ➔ {moeda_destino}**")
        
        if "taxa_cambio_val" not in st.session_state:
            st.session_state["taxa_cambio_val"] = 1.0

        t_taxa = st.number_input("Taxa de Câmbio", min_value=0.0001, format="%.4f", key="taxa_cambio_val")
        
        if moeda_origem == "BRL" and moeda_destino != "BRL":
            t_valor_final = t_val / t_taxa if t_taxa > 0 else t_val
        elif moeda_origem != "BRL" and moeda_destino == "BRL":
            t_valor_final = t_val * t_taxa
        else:
            t_valor_final = t_val * t_taxa if moeda_origem == "BRL" else t_val / t_taxa

        st.info(f"💡 Valor convertido calculado para o destino: **{t_valor_final:.2f} {moeda_destino}**")
    
    st.markdown("")
    t_desc = st.text_input("Nota", key="input_nota_transf")
    
    st.markdown("")
    t_meses = st.number_input("Repetir por quantos meses? (1 = Única)", min_value=1, max_value=60, step=1, key="input_meses_transf")
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    if st.button("TRANSFERIR", key="btn_executar_transferencia_sidebar"):
        if t_orig == t_dest: 
            st.error("Escolha bancos diferentes!")
        else:
            import pandas as pd
            from dateutil.relativedelta import relativedelta
            
            todos_dados = ws_base.get_all_records()
            if todos_dados:
                df_temp = pd.DataFrame(todos_dados)
                if 'ID' in df_temp.columns and not df_temp['ID'].isna().all():
                    proximo_id = int(df_temp['ID'].max()) + 1
                else:
                    proximo_id = 1
            else:
                proximo_id = 1
            
            for i in range(t_meses):
                data_atual = t_dat + relativedelta(months=i)
                
                v_str_orig = f"{t_val:.2f}".replace('.', ',')
                v_str_dest = f"{t_valor_final:.2f}".replace('.', ',')
                d_str = data_atual.strftime("%d/%m/%Y")
                
                # --- REGRA INTELIGENTE DE STATUS ---
                if data_atual > data_hoje_br or t_meses > 1:
                    status_transf = "Pendente"
                else:
                    status_transf = "Pago"
                
                # --- MONTAGEM AUTOMÁTICA DA DESCRIÇÃO (Origem ➔ Destino) ---
                base_desc = f"TR: {t_orig} ➔ {t_dest}"
                if t_desc and t_desc.strip():
                    base_desc += f" - {t_desc.strip()}"

                if t_meses > 1:
                    desc_transf = f"TR ({i+1}/{t_meses}): {base_desc[4:]}"
                else:
                    desc_transf = base_desc
                
                id_transferencia = proximo_id
                proximo_id += 1 
                
                ws_base.append_row([d_str, v_str_orig, desc_transf, "Transferência", "Despesa", t_orig, status_transf, d_str, id_transferencia, "Titular"])
                ws_base.append_row([d_str, v_str_dest, desc_transf, "Transferência", "Receita", t_dest, status_transf, d_str, id_transferencia, "Titular"])
            
            if t_meses > 1:
                st.toast(f"✅ {t_meses} transferências recorrentes geradas com ID único!", icon="💰")
            else:
                st.toast("✅ Transferência sincronizada com ID único!", icon="💰")
            
            st.session_state["gatilho_limpar_transf"] = True
            atualizar_sessao()
            st.rerun()
           

  

# --- BARRINHA 3: AJUSTE / EXCLUSÃO ---
# Controla a abertura do expander para não fechar sozinho após o rerun
if "abrir_expander" not in st.session_state:
    st.session_state["abrir_expander"] = False

import re
import unicodedata


def _normalizar_texto_chave(txt: str) -> str:
    s = unicodedata.normalize("NFKD", str(txt or "")).encode("ascii", "ignore").decode("utf-8")
    return re.sub(r"\s+", " ", s.strip().lower())


def _extrair_parcela_info(desc: str):
    """Retorna (desc_base, parc_atual, parc_total) se houver padrão X/Y, senão (desc_norm, None, None)."""
    texto = str(desc or "")
    m = re.search(r"(\d+)\s*/\s*(\d+)", texto)
    desc_sem_parc = re.sub(r"\s*\(?\d+\s*/\s*\d+\)?\s*", " ", texto).strip()
    base = _normalizar_texto_chave(desc_sem_parc or texto)
    if m:
        return base, int(m.group(1)), int(m.group(2))
    return base, None, None


def _parse_valor_br(val_str) -> float:
    s = str(val_str or "").replace("R$", "").replace(".", "").replace(",", ".").strip()
    try:
        return round(float(s), 2)
    except Exception:
        return 0.0


def _parse_data_br(dt_str):
    try:
        return datetime.strptime(str(dt_str or "").strip(), "%d/%m/%Y")
    except Exception:
        return datetime.max


def _assinatura_parcela_row(row_values, item_fallback=None):
    desc = row_values[2] if len(row_values) > 2 else (item_fallback.get("Descrição", "") if item_fallback else "")
    banco = row_values[5] if len(row_values) > 5 else (item_fallback.get("Banco", "") if item_fallback else "")
    valor_num = _parse_valor_br(
        row_values[1] if len(row_values) > 1 else (item_fallback.get("V_Num", 0) if item_fallback else 0)
    )
    base, p_atual, p_total = _extrair_parcela_info(desc)
    return (base, _normalizar_texto_chave(banco), f"{valor_num:.2f}", p_total), p_atual, p_total


with st.sidebar.expander("⚙️ Ajustar Lançamento", expanded=st.session_state["abrir_expander"]):
    if not df_base.empty:
        # Inicializa o valor selecionado no session_state se não existir
        if "selectbox_ajuste_val" not in st.session_state:
            st.session_state["selectbox_ajuste_val"] = ""

        # Monta a lista com ID, Vencimento, Descrição, Beneficiário, Categoria, Tipo e Valor
        lista_edit = {}
        for _, r in df_base.iloc[::-1].iterrows():
            benef = r.get("Beneficiário", r.get("Beneficiario", "N/D"))
            cat = r.get("Categoria", "N/D")
            tipo = r.get("Tipo", "N/D")
            label = (
                f"ID {r['ID']} | {r['Vencimento']} | {r['Descrição']} | "
                f"Benef: {benef} | Cat: {cat} ({tipo}) | R$ {r['Valor']}"
            )
            lista_edit[label] = r

        opcoes_selectbox = [""] + list(lista_edit.keys())

        # Garante que o valor salvo no state é válido nas opções atuais, senão reseta para ""
        current_val = st.session_state["selectbox_ajuste_val"]
        if current_val not in opcoes_selectbox:
            current_val = ""
            st.session_state["selectbox_ajuste_val"] = ""

        def abrir_gaveta():
            st.session_state["abrir_expander"] = True

        # O selectbox lê e escreve direto no session_state
        escolha = st.selectbox(
            "Selecione para Alterar/Excluir:",
            opcoes_selectbox,
            index=opcoes_selectbox.index(current_val) if current_val in opcoes_selectbox else 0,
            key="selectbox_ajuste_val",
            on_change=abrir_gaveta,
        )

        if escolha:
            item = lista_edit[escolha]
            item_id = item["ID"]

            # Conversão segura da data
            venc_bruto = item.get("Vencimento", "")
            try:
                data_atual_dt = datetime.strptime(str(venc_bruto).strip(), "%d/%m/%Y")
            except Exception:
                data_atual_dt = datetime.today()

            # Identifica se é uma transferência
            tipo_atual_str = str(item.get("Tipo", "")).capitalize()
            desc_atual_str = str(item.get("Descrição", ""))
            eh_transf = (
                ("Transferência" in tipo_atual_str)
                or ("TR:" in desc_atual_str)
                or ("TR (" in desc_atual_str)
            )

            # Beneficiário atual do item (para transferência, usa "Titular" se estiver vazio)
            benef_item_bruto = str(item.get("Beneficiário", item.get("Beneficiario", ""))).strip()
            if benef_item_bruto in ("", "N/D", "nan", "None"):
                benef_item_bruto = "Titular" if eh_transf else ""

            # Coleta todos os beneficiários únicos já cadastrados na base
            beneficiarios_existentes = []
            if "Beneficiário" in df_base.columns:
                beneficiarios_existentes = (
                    df_base["Beneficiário"].dropna().astype(str).str.strip().unique().tolist()
                )
            elif "Beneficiario" in df_base.columns:
                beneficiarios_existentes = (
                    df_base["Beneficiario"].dropna().astype(str).str.strip().unique().tolist()
                )

            beneficiarios_existentes = sorted(
                [b for b in beneficiarios_existentes if b and b != "N/D"]
            )
            val_benef_atual = "" if eh_transf else benef_item_bruto

            if val_benef_atual and val_benef_atual not in beneficiarios_existentes:
                beneficiarios_existentes.insert(0, val_benef_atual)

            if not beneficiarios_existentes:
                beneficiarios_existentes = [val_benef_atual if val_benef_atual else "Geral"]

            try:
                idx_benef = (
                    beneficiarios_existentes.index(val_benef_atual)
                    if val_benef_atual in beneficiarios_existentes
                    else 0
                )
            except (ValueError, TypeError):
                idx_benef = 0

            status_opcoes = ["Pago", "Pendente"]
            index_status = (
                status_opcoes.index(item["Status"]) if item["Status"] in status_opcoes else 0
            )

            comp_atual_str = str(item.get("Comprovante", "") or "").strip()
            if comp_atual_str.lower() in ("nan", "none"):
                comp_atual_str = ""

            container_edicao = st.container()
            with container_edicao:
                # --- CAMPOS DINÂMICOS CONFORME O TIPO DE LANÇAMENTO ---
                if eh_transf:
                    benef_transf_exibicao = benef_item_bruto or "Titular"

                    st.info(
                        f"🔄 **Editando Transferência**\n\n"
                        f"*{item.get('Descrição', '')}*\n"
                        f"* De: **{item.get('Banco', '')}** | Beneficiário: **{benef_transf_exibicao}** | "
                        f"Valor original: **R$ {item.get('Valor', '')}**"
                    )

                    st.markdown("")
                    ed_dat = st.date_input(
                        "Alterar Vencimento:",
                        value=data_atual_dt,
                        format="DD/MM/YYYY",
                        key=f"ed_dat_{item_id}",
                    )

                    st.markdown("")
                    ed_val = st.number_input(
                        "Alterar Valor:",
                        value=float(item["V_Num"]),
                        step=0.01,
                        format="%.2f",
                        key=f"ed_val_{item_id}",
                    )

                    ed_desc = item["Descrição"]
                    ed_benef = benef_transf_exibicao
                    val_cat = str(item.get("Categoria", ""))
                    val_tipo = str(item.get("Tipo", ""))
                    val_bnc = str(item.get("Banco", ""))
                    ed_cat, ed_tipo, ed_bnc = val_cat, val_tipo, val_bnc
                    ed_sta = item.get("Status", "Pago")

                else:
                    st.markdown("")
                    ed_dat = st.date_input(
                        "Alterar Vencimento:",
                        value=data_atual_dt,
                        format="DD/MM/YYYY",
                        key=f"ed_dat_{item_id}",
                    )

                    st.markdown("")
                    ed_val = st.number_input(
                        "Alterar Valor:",
                        value=float(item["V_Num"]),
                        step=0.01,
                        format="%.2f",
                        key=f"ed_val_{item_id}",
                    )

                    st.markdown("")
                    ed_desc = st.text_input(
                        "Alterar Descrição:",
                        value=item["Descrição"],
                        key=f"ed_desc_{item_id}",
                    )

                    st.markdown("")
                    ed_benef = st.selectbox(
                        "Alterar Beneficiário:",
                        beneficiarios_existentes,
                        index=idx_benef,
                        key=f"ed_benef_{item_id}",
                    )

                    # --- CATEGORIA COM PESQUISA ---
                    categorias_existentes = sorted(
                        [
                            c
                            for c in df_base["Categoria"].dropna().astype(str).str.strip().unique().tolist()
                            if c and c != "N/D"
                        ]
                    )
                    val_cat_atual = str(item.get("Categoria", "")).strip()
                    if val_cat_atual and val_cat_atual not in categorias_existentes:
                        categorias_existentes.insert(0, val_cat_atual)
                    if not categorias_existentes:
                        categorias_existentes = [val_cat_atual if val_cat_atual else "Geral"]
                    try:
                        idx_cat = (
                            categorias_existentes.index(val_cat_atual)
                            if val_cat_atual in categorias_existentes
                            else 0
                        )
                    except (ValueError, TypeError):
                        idx_cat = 0

                    st.markdown("")
                    ed_cat = st.selectbox(
                        "Alterar Categoria:",
                        categorias_existentes,
                        index=idx_cat,
                        key=f"ed_cat_{item_id}",
                    )

                    # --- TIPO COM PESQUISA ---
                    tipos_existentes = sorted(
                        [
                            t
                            for t in df_base["Tipo"].dropna().astype(str).str.strip().unique().tolist()
                            if t and t != "N/D"
                        ]
                    )
                    val_tipo_atual = str(item.get("Tipo", "")).strip()
                    if val_tipo_atual and val_tipo_atual not in tipos_existentes:
                        tipos_existentes.insert(0, val_tipo_atual)
                    if not tipos_existentes:
                        tipos_existentes = [val_tipo_atual if val_tipo_atual else "Despesa"]
                    try:
                        idx_tipo = (
                            tipos_existentes.index(val_tipo_atual)
                            if val_tipo_atual in tipos_existentes
                            else 0
                        )
                    except (ValueError, TypeError):
                        idx_tipo = 0

                    st.markdown("")
                    ed_tipo = st.selectbox(
                        "Alterar Tipo:",
                        tipos_existentes,
                        index=idx_tipo,
                        key=f"ed_tipo_{item_id}",
                    )

                    # --- BANCO COM PESQUISA ---
                    bancos_existentes = []
                    try:
                        df_b_temp = carregar_bancos_manual_gs()
                        if not df_b_temp.empty:
                            bancos_existentes = sorted(
                                df_b_temp.iloc[:, 0].dropna().astype(str).str.strip().unique().tolist()
                            )
                    except Exception:
                        pass

                    if not bancos_existentes and "Banco" in df_base.columns:
                        bancos_existentes = sorted(
                            df_base["Banco"].dropna().astype(str).str.strip().unique().tolist()
                        )

                    val_bnc_atual = str(item.get("Banco", "")).strip()
                    if val_bnc_atual and val_bnc_atual not in bancos_existentes:
                        bancos_existentes.insert(0, val_bnc_atual)
                    if not bancos_existentes:
                        bancos_existentes = [val_bnc_atual if val_bnc_atual else "Geral"]
                    try:
                        idx_bnc = (
                            bancos_existentes.index(val_bnc_atual)
                            if val_bnc_atual in bancos_existentes
                            else 0
                        )
                    except (ValueError, TypeError):
                        idx_bnc = 0

                    st.markdown("")
                    ed_bnc = st.selectbox(
                        "Alterar Banco:",
                        bancos_existentes,
                        index=idx_bnc,
                        key=f"ed_bnc_{item_id}",
                    )

                    st.markdown("")
                    ed_sta = st.selectbox(
                        "Status:",
                        status_opcoes,
                        index=index_status,
                        key=f"ed_sta_{item_id}",
                    )

                # --- 📎 COMPROVANTE (ANEXAR / SUBSTITUIR / REMOVER) ---
                st.markdown("<br>", unsafe_allow_html=True)
                if comp_atual_str:
                    st.caption(f"📎 Comprovante atual: `{comp_atual_str}`")
                else:
                    st.caption("Este lançamento ainda não tem comprovante anexado.")

                up_ver_ed = st.session_state.get(f"up_comp_ed_ver_{item_id}", 0)
                anexo_ed_mob = st.file_uploader(
                    "📎 Anexar ou substituir comprovante",
                    type=["jpg", "jpeg", "png", "pdf"],
                    key=f"up_comp_ed_mob_{item_id}_{up_ver_ed}",
                )

                remover_comp_ed = False
                if comp_atual_str:
                    remover_comp_ed = st.checkbox(
                        "🗑️ Remover comprovante atual ao salvar",
                        key=f"chk_rm_comp_ed_{item_id}",
                    )

                # --- 🔁 PARCELADOS: PROPAGAÇÃO (DESCRIÇÃO + COMPROVANTE) E EXCLUSÃO FINAL ---
                propagar_serie = False
                qtd_ultimas_excluir = 0
                _, parc_atual_orig, parc_total_orig = _extrair_parcela_info(desc_atual_str)
                eh_parcelado = parc_total_orig is not None and parc_total_orig > 1

                if not eh_transf and eh_parcelado:
                    st.markdown("")
                    propagar_serie = st.checkbox(
                        "🔁 Propagar Descrição e Comprovante (em todas as parcelas)",
                        value=True,
                        key=f"chk_prop_serie_{item_id}",
                    )
                    qtd_ultimas_excluir = st.number_input(
                        "Excluir últimas N parcelas (0 = só esta)",
                        min_value=0,
                        max_value=99,
                        value=0,
                        step=1,
                        key=f"num_del_ult_{item_id}",
                    )
                st.markdown("<br>", unsafe_allow_html=True)
                col_ed1, col_ed2 = st.columns(2)

                submitted_atualizar = col_ed1.button("💾 ATUALIZAR", key=f"btn_upd_{item_id}")
                submitted_excluir = col_ed2.button("🚨 EXCLUIR", key=f"btn_del_{item_id}")

                if submitted_atualizar:
                    id_alvo = int(float(item_id))
                    todos_registros = ws_base.get_all_values()
                    linhas_para_atualizar = []
                    linha_alvo_idx = None

                    for idx_linha, row_values in enumerate(todos_registros[1:], start=2):
                        try:
                            if len(row_values) >= 9:
                                row_id = int(float(row_values[8]))
                                if row_id == id_alvo:
                                    linha_alvo_idx = idx_linha
                                    if idx_linha not in linhas_para_atualizar:
                                        linhas_para_atualizar.append(idx_linha)

                                if eh_transf and len(row_values) >= 3:
                                    if row_values[2] == item.get("Descrição", ""):
                                        if idx_linha not in linhas_para_atualizar:
                                            val_limpo_row = _parse_valor_br(row_values[1])
                                            if val_limpo_row == round(float(item.get("V_Num", 0)), 2):
                                                linhas_para_atualizar.append(idx_linha)
                        except Exception:
                            pass

                    if linha_alvo_idx is None:
                        linha_alvo_idx = int(float(item.get("linha_planilha", id_alvo)))
                        if linha_alvo_idx not in linhas_para_atualizar:
                            linhas_para_atualizar.append(linha_alvo_idx)

                    # Assinatura interna baseada nos dados ORIGINAIS antes de sobrescrever
                    row_alvo_orig = (
                        todos_registros[linha_alvo_idx - 1]
                        if linha_alvo_idx - 1 < len(todos_registros)
                        else []
                    )
                    chave_orig, p_atual_orig, p_total_orig = _assinatura_parcela_row(
                        row_alvo_orig, item
                    )
                    data_alvo_orig = _parse_data_br(
                        row_alvo_orig[0] if len(row_alvo_orig) > 0 else venc_bruto
                    )

                    linhas_propagacao_desc_comp = set()
                    if (not eh_transf) and propagar_serie and p_total_orig:
                        for idx_linha, row_values in enumerate(todos_registros[1:], start=2):
                            chave_row, _, _ = _assinatura_parcela_row(row_values)
                            if chave_row == chave_orig:
                                linhas_propagacao_desc_comp.add(idx_linha)

                        linhas_propagacao_desc_comp.add(linha_alvo_idx)

                    novo_comp_salvo = ""
                    if anexo_ed_mob is not None:
                        try:
                            novo_comp_salvo = salvar_comprovante_leve(
                                anexo_ed_mob, str(id_alvo), ed_dat
                            )
                        except Exception as e:
                            st.warning(
                                f"⚠️ Alterações salvas, mas não foi possível anexar o comprovante: {e}"
                            )
                            novo_comp_salvo = ""

                    # 1) Atualiza o lançamento selecionado (mantendo regras originais)
                    for linha_id in linhas_para_atualizar:
                        row_atual = todos_registros[linha_id - 1]
                        orig_cat = row_atual[3] if len(row_atual) > 3 else ""
                        orig_tipo = row_atual[4] if len(row_atual) > 4 else ""
                        orig_banco = row_atual[5] if len(row_atual) > 5 else ""
                        orig_benef = (
                            row_atual[9].strip() if len(row_atual) > 9 and row_atual[9] else ""
                        )
                        orig_comp = (
                            row_atual[12].strip() if len(row_atual) > 12 and row_atual[12] else ""
                        )

                        ws_base.update_cell(linha_id, 1, f"'{ed_dat.strftime('%d/%m/%Y')}")
                        v_str_ed = f"'{ed_val:.2f}".replace(".", ",")
                        ws_base.update_cell(linha_id, 2, v_str_ed)
                        ws_base.update_cell(linha_id, 3, ed_desc)

                        if eh_transf:
                            benef_final_transf = orig_benef or ed_benef or "Titular"
                            ws_base.update_cell(linha_id, 4, orig_cat)
                            ws_base.update_cell(linha_id, 5, orig_tipo)
                            ws_base.update_cell(linha_id, 6, orig_banco)
                            ws_base.update_cell(linha_id, 10, benef_final_transf)
                            comp_final_linha = (
                                novo_comp_salvo
                                if novo_comp_salvo
                                else ("" if remover_comp_ed else orig_comp)
                            )
                        else:
                            ws_base.update_cell(linha_id, 4, ed_cat)
                            ws_base.update_cell(linha_id, 5, ed_tipo)
                            ws_base.update_cell(linha_id, 6, ed_bnc)
                            ws_base.update_cell(linha_id, 10, ed_benef)
                            if novo_comp_salvo:
                                comp_final_linha = novo_comp_salvo
                            elif remover_comp_ed:
                                comp_final_linha = ""
                            else:
                                comp_final_linha = orig_comp

                        ws_base.update_cell(linha_id, 7, ed_sta)
                        ws_base.update_cell(linha_id, 13, comp_final_linha)

                    # 2) Propaga APENAS Descrição e Comprovante nas parcelas irmãs da assinatura
                    for linha_id in sorted(linhas_propagacao_desc_comp):
                        if linha_id in linhas_para_atualizar:
                            continue
                        row_irm = todos_registros[linha_id - 1]
                        desc_irm = row_irm[2] if len(row_irm) > 2 else ""
                        orig_comp_irm = (
                            row_irm[12].strip() if len(row_irm) > 12 and row_irm[12] else ""
                        )

                        _, p_irm, p_tot_irm = _extrair_parcela_info(desc_irm)
                        _, p_novo, _ = _extrair_parcela_info(ed_desc)
                        if p_irm and p_tot_irm and not p_novo:
                            nova_desc_irm = f"{ed_desc.strip()} {p_irm}/{p_tot_irm}"
                        else:
                            nova_desc_irm = ed_desc

                        ws_base.update_cell(linha_id, 3, nova_desc_irm)

                        if novo_comp_salvo:
                            ws_base.update_cell(linha_id, 13, novo_comp_salvo)
                        elif remover_comp_ed:
                            ws_base.update_cell(linha_id, 13, "")
                        else:
                            ws_base.update_cell(linha_id, 13, orig_comp_irm)

                    st.session_state[f"up_comp_ed_ver_{item_id}"] = up_ver_ed + 1
                    st.toast("✅ Atualização sincronizada com segurança!", icon="💰")
                    st.session_state["abrir_expander"] = True
                    atualizar_sessao()
                    st.rerun()

                if submitted_excluir:
                    id_alvo = int(float(item_id))
                    todos_registros = ws_base.get_all_values()
                    linhas_para_excluir = []

                    if (not eh_transf) and int(qtd_ultimas_excluir) > 0:
                        row_alvo_orig = None
                        for idx_linha, row_values in enumerate(todos_registros[1:], start=2):
                            try:
                                if len(row_values) >= 9 and int(float(row_values[8])) == id_alvo:
                                    row_alvo_orig = row_values
                                    break
                            except Exception:
                                pass

                        chave_orig, _, _ = _assinatura_parcela_row(row_alvo_orig or [], item)
                        candidatos_serie = []
                        for idx_linha, row_values in enumerate(todos_registros[1:], start=2):
                            chave_row, p_atual_row, _ = _assinatura_parcela_row(row_values)
                            if chave_row == chave_orig:
                                dt_row = _parse_data_br(
                                    row_values[0] if len(row_values) > 0 else ""
                                )
                                ordem_key = (
                                    p_atual_row if p_atual_row is not None else 9999,
                                    dt_row,
                                    idx_linha,
                                )
                                candidatos_serie.append((ordem_key, idx_linha))

                        candidatos_serie.sort(key=lambda x: x[0])
                        if candidatos_serie:
                            ultimas = [
                                idx for _, idx in candidatos_serie[-int(qtd_ultimas_excluir) :]
                            ]
                            linhas_para_excluir.extend(ultimas)
                        else:
                            linhas_para_excluir.append(
                                int(float(item.get("linha_planilha", id_alvo)))
                            )
                    else:
                        for idx_linha, row_values in enumerate(todos_registros[1:], start=2):
                            try:
                                if len(row_values) >= 9:
                                    row_id = int(float(row_values[8]))
                                    if row_id == id_alvo:
                                        linhas_para_excluir.append(idx_linha)

                                    if eh_transf and len(row_values) >= 3:
                                        if row_values[2] == item.get("Descrição", ""):
                                            if idx_linha not in linhas_para_excluir:
                                                val_limpo_row = _parse_valor_br(row_values[1])
                                                if val_limpo_row == round(
                                                    float(item.get("V_Num", 0)), 2
                                                ):
                                                    linhas_para_excluir.append(idx_linha)
                            except Exception:
                                pass

                    if linhas_para_excluir:
                        for linha_id in sorted(set(linhas_para_excluir), reverse=True):
                            try:
                                ws_base.delete_rows(linha_id)
                            except Exception:
                                pass

                    st.toast("✅ Lançamento excluído com sucesso!", icon="💰")
                    st.session_state["abrir_expander"] = True
                    atualizar_sessao()
                    st.rerun()


# --- INÍCIO DA ABA: 💰 Finanças & Bancos (COM GRÁFICO DE METAS) ---
if "💰" in st.session_state.page:
    import plotly.graph_objects as go
    
    st.markdown("""<style>.block-container { padding-top: 0rem; padding-bottom: 0rem; }</style>""", unsafe_allow_html=True)
    st.subheader("🛡️ FinançasPro Wilson")

    st.markdown("""
    <style>
    /* Aumenta o tamanho da fonte e a área de clique das setas de navegação */
    div[class*="st-key-btn_mes_ant"] button p,
    div[class*="st-key-btn_mes_prox"] button p,
    div[class*="st-key-btn_cart_ant"] button p,
    div[class*="st-key-btn_cart_prox"] button p {
        font-size: 24px !important;
        font-weight: bold !important;
        line-height: 1 !important;
    }

    div[class*="st-key-btn_mes_ant"] button,
    div[class*="st-key-btn_mes_prox"] button,
    div[class*="st-key-btn_cart_ant"] button,
    div[class*="st-key-btn_cart_prox"] button {
        min-height: 44px !important;
        padding: 4px 10px !important;
    }
    </style>
    """, unsafe_allow_html=True)
    
# 1. BARRINHA DE MESES (TOPO)
    meses_abreviados = [
        "Jan", "Fev", "Mar", "Abr", "Mai", "Jun", 
        "Jul", "Ago", "Set", "Out", "Nov", "Dez"
    ]
# 1. BARRINHA DE MESES COM SETAS LATERAIS (◀ JAN ... DEZ ▶) + ANO AUTOMÁTICO
    from datetime import datetime, timezone, timedelta

    fuso_br = timezone(timedelta(hours=-3))
    agora_br = datetime.now(fuso_br)

    meses_abreviados = [
        "Jan", "Fev", "Mar", "Abr", "Mai", "Jun",
        "Jul", "Ago", "Set", "Out", "Nov", "Dez"
    ]
    mes_map = {
        "Jan": "01", "Fev": "02", "Mar": "03", "Abr": "04", "Mai": "05", "Jun": "06",
        "Jul": "07", "Ago": "08", "Set": "09", "Out": "10", "Nov": "11", "Dez": "12"
    }

    default_ano = agora_br.year
    default_mes_idx = agora_br.month - 1

    if "ano_nav" not in st.session_state:
        st.session_state["ano_nav"] = default_ano
    if "mes_idx_nav" not in st.session_state:
        st.session_state["mes_idx_nav"] = default_mes_idx
    if "pills_topo" not in st.session_state:
        st.session_state["pills_topo"] = meses_abreviados[st.session_state["mes_idx_nav"]]
    if "pills_cartoes" not in st.session_state:
        st.session_state["pills_cartoes"] = st.session_state["pills_topo"]

    def _voltar_mes():
        m_idx = st.session_state["mes_idx_nav"]
        a_val = st.session_state["ano_nav"]
        if m_idx == 0:
            st.session_state["mes_idx_nav"] = 11
            st.session_state["ano_nav"] = a_val - 1
        else:
            st.session_state["mes_idx_nav"] = m_idx - 1
        novo_rotulo = meses_abreviados[st.session_state["mes_idx_nav"]]
        st.session_state["pills_topo"] = novo_rotulo
        st.session_state["pills_cartoes"] = novo_rotulo

    def _avancar_mes():
        m_idx = st.session_state["mes_idx_nav"]
        a_val = st.session_state["ano_nav"]
        if m_idx == 11:
            st.session_state["mes_idx_nav"] = 0
            st.session_state["ano_nav"] = a_val + 1
        else:
            st.session_state["mes_idx_nav"] = m_idx + 1
        novo_rotulo = meses_abreviados[st.session_state["mes_idx_nav"]]
        st.session_state["pills_topo"] = novo_rotulo
        st.session_state["pills_cartoes"] = novo_rotulo

    def _ao_clicar_mes():
        clicado = st.session_state.get("pills_topo")
        if clicado in meses_abreviados:
            st.session_state["mes_idx_nav"] = meses_abreviados.index(clicado)
            st.session_state["pills_cartoes"] = clicado
        else:
            # Se desmarcar o pill, mantém o mês atual marcado
            st.session_state["pills_topo"] = meses_abreviados[st.session_state["mes_idx_nav"]]

    col_esq, col_meio, col_dir = st.columns([1, 10, 1], vertical_alignment="center")

    with col_esq:
        st.button("◀", key="btn_mes_ant", on_click=_voltar_mes, use_container_width=True)

    with col_meio:
        mes_atual = st.pills(
            f"Período ({meses_abreviados[st.session_state['mes_idx_nav']]}/{st.session_state['ano_nav']}):",
            meses_abreviados,
            selection_mode="single",
            key="pills_topo",
            on_change=_ao_clicar_mes
        )

    with col_dir:
        st.button("▶", key="btn_mes_prox", on_click=_avancar_mes, use_container_width=True)

    if not mes_atual or mes_atual not in meses_abreviados:
        mes_atual = meses_abreviados[st.session_state["mes_idx_nav"]]

    ano_sel_int = int(st.session_state["ano_nav"])
    mes_sel_int = int(mes_map[mes_atual])

    st.session_state["ano_selecionado"] = str(ano_sel_int)
    st.session_state["mes_selecionado"] = mes_atual

    filtro_chave_4d = f"{mes_sel_int:02d}/{ano_sel_int:04d}"
    filtro_chave_2d = f"{mes_sel_int:02d}/{str(ano_sel_int)[-2:]}"
    rotulos_compativeis = {filtro_chave_4d, filtro_chave_2d}

    if not df_base.empty:
        df_m = df_base[df_base["Mes_Ano"].astype(str).str.strip().isin(rotulos_compativeis)].copy()
        
        # --- IDENTIFICAÇÃO DE BANCOS EM MOEDA ESTRANGEIRA ---
        bancos_estrangeiros = []
        if "df_bancos_info" in locals() and not df_bancos_info.empty:
            for _, r_b in df_bancos_info.iterrows():
                linha_txt = " ".join([str(val) for val in r_b.values]).upper()
                if any(moeda in linha_txt for moeda in ["USD", "US$", "EUR", "€", "DÓLAR", "DOLAR"]):
                    bancos_estrangeiros.append(str(r_b.iloc[0]).strip())

        # Isola no painel principal APENAS o que NÃO é de banco estrangeiro (focando no Real/BRL)
        if bancos_estrangeiros:
            df_m_br = df_m[~df_m['Banco'].isin(bancos_estrangeiros)].copy()
        else:
            df_m_br = df_m.copy()

        df_m_limpo = df_m_br[(df_m_br['Categoria'] != 'Transferência') & (df_m_br['Status'] == 'Pago')]
        
        # 3. CÁLCULOS (Agora rodando 100% seguros em Reais)
        receita_total = df_m_limpo[df_m_limpo['Tipo'] == 'Receita']['V_Num'].sum()
        gasto_total = df_m_limpo[df_m_limpo['Tipo'] == 'Despesa']['V_Num'].sum()
        rendimento = df_m_limpo[df_m_limpo['Tipo'] == 'Rendimento']['V_Num'].sum()
        
        # Separando o pendente em Contas a Pagar e Contas a Receber
        contas_a_pagar = df_m_br[(df_m_br['Status'] == 'Pendente') & (df_m_br['Tipo'] == 'Despesa')]['V_Num'].sum()
        contas_a_receber = df_m_br[(df_m_br['Status'] == 'Pendente') & (df_m_br['Tipo'] == 'Receita')]['V_Num'].sum()
        
        saldo_geral = (receita_total + rendimento) - gasto_total

        # 4. EXIBIÇÃO DO SALDO
        cor_saldo = "#2ecc71" if saldo_geral >= 0 else "#e74c3c"
        st.markdown(f"""
            <div style="text-align: center; background-color: #f8f9fb; padding: 15px; border-radius: 10px; border-left: 5px solid {cor_saldo};">
                <p style="margin: 0; font-size: 1rem; color: #666; font-weight: bold;">SALDO DISPONÍVEL</p>
                <h1 style="margin: 0; color: {cor_saldo}; font-size: 2.5rem;">R$ {saldo_geral:,.2f}</h1>
            </div>
        """, unsafe_allow_html=True)
    
       # 🚦 SEMÁFORO DO MÊS (Considerando o compromisso real: Gastos pagos + A Pagar)
        gasto_comprometido = gasto_total + abs(contas_a_pagar)
        receita_total_prevista = receita_total + contas_a_receber

        if receita_total_prevista > 0:
            percentual_gasto = (gasto_comprometido / receita_total_prevista) * 100
        else:
            percentual_gasto = 100 if gasto_comprometido > 0 else 0

        if gasto_comprometido > receita_total_prevista and receita_total_prevista > 0:
            semaforo_html = "<span style='font-size: 1.1rem; font-weight: bold; color: #e74c3c;'>🔴 Vermelho (Compromissos maiores que as receitas)</span>"
        elif percentual_gasto >= 80:
            semaforo_html = "<span style='font-size: 1.1rem; font-weight: bold; color: #f39c12;'>🟡 Amarelo (Atenção aos compromissos - 80%+)</span>"
        else:
            semaforo_html = "<span style='font-size: 1.1rem; font-weight: bold; color: #2ecc71;'>🟢 Verde (Tudo sob controle)</span>"
    
        st.markdown(f"""
            <div style="background-color: #f8f9fb; padding: 10px 15px; border-radius: 8px; border: 1px solid #e1e4e8; text-align: center; margin-top: 10px; margin-bottom: 15px;">
                <p style="margin: 0; font-size: 0.75rem; color: #666; font-weight: bold;">STATUS DO MÊS</p>
                <div style="margin-top: 4px;">{semaforo_html}</div>
            </div>
        """, unsafe_allow_html=True)

        # Atualizado para 5 colunas para caber tudo limpinho
        c1, c2, c3, c4, c5 = st.columns(5)
        c1.metric("📈 Receita", f"R$ {receita_total:,.2f}")
        c2.metric("📉 Gasto", f"R$ {gasto_total:,.2f}")
        c3.metric("💰 Rendimento", f"R$ {rendimento:,.2f}")
        c4.metric("🔴 A Pagar", f"R$ {abs(contas_a_pagar):,.2f}")
        c5.metric("🟢 A Receber", f"R$ {contas_a_receber:,.2f}")
        st.divider()

       # --- ITEM 3 BLINDADO: PREVISÃO DE FIM DE MÊS (PROJEÇÃO) ---
        from datetime import datetime, timezone, timedelta
        
        # Fuso horário fixo de Brasília (UTC-3) usando apenas recursos nativos do Python
        fuso_br = timezone(timedelta(hours=-3))
        agora_br = datetime.now(fuso_br)
        
        ano_atual = agora_br.year
        gasto_atual_mes = df_m_limpo[df_m_limpo['Tipo'] == 'Despesa']['V_Num'].sum()
        
        dia_hoje = agora_br.day
        total_dias_mes = pd.Timestamp(ano_sel_int, mes_sel_int, 1).days_in_month
        if agora_br.year == ano_sel_int and agora_br.month == mes_sel_int:
            dias_base = max(dia_hoje, 1)
        else:
            dias_base = total_dias_mes
            
        media_diaria = gasto_atual_mes / dias_base
        projecao_total = media_diaria * total_dias_mes

        cp1, cp2, cp3 = st.columns(3)
        cp1.metric("🔮 Projeção Fim do Mês", f"R$ {projecao_total:,.2f}")
        cp2.metric("📊 Média Diária", f"R$ {media_diaria:,.2f}")
        cp3.metric("📅 Dias do Mês", f"{dias_base} / {total_dias_mes} dias")
        st.divider()
        

      # 5. GRÁFICOS DE APOIO (Pizza e Fluxo)
        g1, g2 = st.columns(2)
        
        with g1:
            st.write("### 🍕 Gastos por Categoria")
            df_p = df_m_limpo[df_m_limpo['Tipo'] == 'Despesa'].groupby('Categoria')['V_Num'].sum().reset_index()
            if not df_p.empty:
                st.plotly_chart(
                    px.pie(df_p, values='V_Num', names='Categoria', hole=0.4), 
                    use_container_width=True,
                    config={
                        'staticPlot': True,
                        'displayModeBar': False
                    }
                )
        
        with g2:
           with g2:
            st.write("### 📊 Fluxo Mensal (3 Meses)")

            # Cálculo dos 3 meses a partir do mês selecionado
            # Gera os 3 meses anteriores até o (ano_sel_int, mes_sel_int) atual
            janela_ym = []
            a_tmp, m_tmp = ano_sel_int, mes_sel_int
            for _ in range(3):
                janela_ym.append((a_tmp, m_tmp))
                if m_tmp == 1:
                    m_tmp, a_tmp = 12, a_tmp - 1
                else:
                    m_tmp -= 1
            janela_ym.reverse()

            mapa_rotulo_ym = {
                f"{m_j:02d}/{a_j:04d}": f"{m_j:02d}/{str(a_j)[-2:]}"
                for a_j, m_j in janela_ym
            }
            for a_j, m_j in janela_ym:
                r2 = f"{m_j:02d}/{str(a_j)[-2:]}"
                mapa_rotulo_ym[r2] = r2

            ordem_ym_map = {
                f"{m_j:02d}/{str(a_j)[-2:]}": a_j * 100 + m_j
                for a_j, m_j in janela_ym
            }
            rotulos_ordenados = [f"{m_j:02d}/{str(a_j)[-2:]}" for a_j, m_j in janela_ym]

            mes_ano_raw = df_base["Mes_Ano"].astype(str).str.strip()
            df_fluxo = df_base[mes_ano_raw.isin(mapa_rotulo_ym.keys())].copy()

            # 🔒 EXCLUI AS TRANSFERÊNCIAS NORMAIS, MAS MANTÉM AS PENDENTES
            if not df_fluxo.empty:
                if "Categoria" in df_fluxo.columns and "Status" in df_fluxo.columns:
                    is_transf = (
                        df_fluxo["Categoria"]
                        .astype(str)
                        .str.lower()
                        .str.normalize("NFKD")
                        .str.encode("ascii", errors="ignore")
                        .str.decode("utf-8")
                        .str.contains("transferencia", na=False)
                    )
                    is_pendente = (
                        df_fluxo["Status"]
                        .astype(str)
                        .str.lower()
                        .str.contains("pendente", na=False)
                    )
                    df_fluxo = df_fluxo[(~is_transf) | (is_pendente)]

            if not df_fluxo.empty:
                df_fluxo["Periodo_Ord"] = (
                    df_fluxo["Mes_Ano"].astype(str).str.strip().map(mapa_rotulo_ym)
                )
                df_fluxo["_ym_ord"] = df_fluxo["Periodo_Ord"].map(ordem_ym_map)

                # Prepara os dados para o gráfico
                df_f = (
                    df_fluxo.groupby(["Periodo_Ord", "_ym_ord", "Tipo"], as_index=False)["V_Num"]
                    .sum()
                    .sort_values(["_ym_ord", "Tipo"])
                )
            else:
                df_f = pd.DataFrame(columns=["Periodo_Ord", "_ym_ord", "Tipo", "V_Num"])

            if not df_f.empty:
                fig_fluxo = px.bar(
                    df_f,
                    x="Periodo_Ord",
                    y="V_Num",
                    color="Tipo",
                    barmode="group",
                    category_orders={"Periodo_Ord": rotulos_ordenados},
                    color_discrete_map={
                        "Receita": "#2ecc71",
                        "Despesa": "#e74c3c",
                        "Rendimento": "#3498db",
                    },
                    text_auto=".2s",
                )
                fig_fluxo.update_xaxes(
                    type="category",
                    categoryorder="array",
                    categoryarray=rotulos_ordenados,
                    title="",
                )
                fig_fluxo.update_layout(
                    height=350,
                    margin=dict(t=30, b=10, l=0, r=0),
                    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
                )

                st.plotly_chart(
                    fig_fluxo,
                    use_container_width=True,
                    config={
                        "staticPlot": True,
                        "displayModeBar": False,
                    },
                )
            else:
                st.info("Aguardando dados para o período...")
                        
        
# 6. NOVO: GRÁFICO DE METAS
        st.subheader("🎯 Metas vs Realizado (Despesas)")
        
        df_metas_graph = df_m[(df_m['Tipo'] == 'Despesa') & (df_m['Categoria'] != 'Transferência')].groupby('Categoria')['V_Num'].sum().reset_index()
        
        if not df_metas_graph.empty:
            # Pega a meta direto do session_state (mesmo padrão dos inputs de configuração)
            df_metas_graph['Meta'] = df_metas_graph['Categoria'].apply(lambda cat: st.session_state.get(f"m_{cat}", 0.0))

            # 2. Desenha o gráfico
            fig_m = go.Figure()
            fig_m.add_trace(go.Bar(x=df_metas_graph['Categoria'], y=df_metas_graph['V_Num'], name='Realizado', marker_color='#e74c3c'))
            fig_m.add_trace(go.Bar(x=df_metas_graph['Categoria'], y=df_metas_graph['Meta'], name='Meta Estipulada', marker_color='#2ecc71', opacity=0.4))
            
            fig_m.update_layout(barmode='group', height=350, margin=dict(t=30, b=10, l=0, r=0))
            
            # Exibe travado para rolar lisinho no celular
            st.plotly_chart(
                fig_m, 
                use_container_width=True,
                config={
                    'staticPlot': True,
                    'displayModeBar': False
                }
            )

          # 🚨 3. ALERTAS DE METAS ULTRAPASSADAS
            df_estouradas = df_metas_graph[
                (df_metas_graph['Meta'] > 0) & 
                (df_metas_graph['V_Num'] > df_metas_graph['Meta'])
            ]

            if not df_estouradas.empty:
                for _, linha in df_estouradas.iterrows():
                    cat = linha['Categoria']
                    gasto = float(linha['V_Num'])
                    meta = float(linha['Meta'])
                    excedente = gasto - meta
                    percentual = (gasto / meta) * 100

                    st.error(
                        f"🚨 **Alerta de Teto:** A categoria **{cat}** ultrapassou a meta!  \n"
                        f"📊 Gastos: **R$ {gasto:,.2f}** | Meta: **R$ {meta:,.2f}** "
                        f"({percentual:.0f}% - Excedente: **R$ {excedente:,.2f}**)"
                    )
        else:
            st.info(f"O gráfico está vazio. Verifique se existem lançamentos do tipo 'Despesa' em {mes_atual}.")        
    
     # =========================================================================
    # 💳 CONTROLE E GRÁFICO DE CARTÕES DE CRÉDITO (SINCRONIZADO + SETAS)
    # =========================================================================
    st.markdown("---")
    st.subheader("💳 Metas vs Realizado (Cartões de Crédito)")

    meses_abreviados_cartao = [
        "Jan", "Fev", "Mar", "Abr", "Mai", "Jun",
        "Jul", "Ago", "Set", "Out", "Nov", "Dez"
    ]

    mes_map_cartao = {
        "Jan": "01", "Fev": "02", "Mar": "03", "Abr": "04", "Mai": "05", "Jun": "06",
        "Jul": "07", "Ago": "08", "Set": "09", "Out": "10", "Nov": "11", "Dez": "12"
    }

    if "ano_nav" not in st.session_state:
        st.session_state["ano_nav"] = agora_br.year
    if "mes_idx_nav" not in st.session_state:
        st.session_state["mes_idx_nav"] = agora_br.month - 1
    if "pills_cartoes" not in st.session_state:
        st.session_state["pills_cartoes"] = meses_abreviados_cartao[st.session_state["mes_idx_nav"]]

    def _voltar_mes_cartao():
        m_idx = st.session_state["mes_idx_nav"]
        a_val = st.session_state["ano_nav"]
        if m_idx == 0:
            st.session_state["mes_idx_nav"] = 11
            st.session_state["ano_nav"] = a_val - 1
        else:
            st.session_state["mes_idx_nav"] = m_idx - 1
        novo_rotulo = meses_abreviados_cartao[st.session_state["mes_idx_nav"]]
        st.session_state["pills_cartoes"] = novo_rotulo
        st.session_state["pills_topo"] = novo_rotulo

    def _avancar_mes_cartao():
        m_idx = st.session_state["mes_idx_nav"]
        a_val = st.session_state["ano_nav"]
        if m_idx == 11:
            st.session_state["mes_idx_nav"] = 0
            st.session_state["ano_nav"] = a_val + 1
        else:
            st.session_state["mes_idx_nav"] = m_idx + 1
        novo_rotulo = meses_abreviados_cartao[st.session_state["mes_idx_nav"]]
        st.session_state["pills_cartoes"] = novo_rotulo
        st.session_state["pills_topo"] = novo_rotulo

    def sync_cartoes():
        clicado_c = st.session_state.get("pills_cartoes")
        if clicado_c in meses_abreviados_cartao:
            st.session_state["mes_idx_nav"] = meses_abreviados_cartao.index(clicado_c)
            st.session_state["pills_topo"] = clicado_c
        else:
            st.session_state["pills_cartoes"] = meses_abreviados_cartao[st.session_state["mes_idx_nav"]]

    c_esq_c, c_meio_c, c_dir_c = st.columns([1, 10, 1], vertical_alignment="center")

    with c_esq_c:
        st.button("◀", key="btn_cart_ant", on_click=_voltar_mes_cartao, use_container_width=True)

    with c_meio_c:
        mes_escolhido_cartao = st.pills(
            f"Período dos Cartões ({meses_abreviados_cartao[st.session_state['mes_idx_nav']]}/{st.session_state['ano_nav']}):",
            meses_abreviados_cartao,
            selection_mode="single",
            key="pills_cartoes",
            on_change=sync_cartoes
        )

    with c_dir_c:
        st.button("▶", key="btn_cart_prox", on_click=_avancar_mes_cartao, use_container_width=True)

    if not mes_escolhido_cartao or mes_escolhido_cartao not in mes_map_cartao:
        mes_escolhido_cartao = meses_abreviados_cartao[st.session_state["mes_idx_nav"]]
    else:
        st.session_state["mes_idx_nav"] = meses_abreviados_cartao.index(mes_escolhido_cartao)

    ano_cartao_int = int(st.session_state["ano_nav"])
    mes_cartao_int = int(mes_map_cartao[mes_escolhido_cartao])

    mm_cartao = f"{mes_cartao_int:02d}"
    ano_4d_cartao = f"{ano_cartao_int:04d}"
    ano_2d_cartao = str(ano_cartao_int)[-2:]
    filtros_mes_cartao = [f"{mm_cartao}/{ano_4d_cartao}", f"{mm_cartao}/{ano_2d_cartao}"]

    if "df_base" in locals() and not df_base.empty:
        df_base_cartoes = df_base.copy()
        mask_periodo = pd.Series(False, index=df_base_cartoes.index)

        if "Mes_Ano" in df_base_cartoes.columns:
            mask_periodo = mask_periodo | df_base_cartoes["Mes_Ano"].astype(str).str.strip().isin(filtros_mes_cartao)

        if "Vencimento" in df_base_cartoes.columns:
            dt_venc = pd.to_datetime(df_base_cartoes["Vencimento"], dayfirst=True, errors="coerce")
            mask_periodo = mask_periodo | ((dt_venc.dt.month == mes_cartao_int) & (dt_venc.dt.year == ano_cartao_int))

        df_m_cartoes = df_base_cartoes[mask_periodo].copy()
    else:
        df_m_cartoes = pd.DataFrame()

    coluna_banco = next(
        (col for col in ["Nome do Banco", "Banco", "Instituição", "Conta"] if col in df_m_cartoes.columns),
        None
    )
    coluna_valor = "V_Num" if "V_Num" in df_m_cartoes.columns else next(
        (col for col in ["Valor", "V_Num"] if col in df_m_cartoes.columns),
        None
    )

    mapeamento_cartoes = {
        "Mastercard - Inter": ["cartao mastercard - inter"],
        "Mastercard - 8112": ["8112"],
        "Visa Gold - 0132": ["0132", "visa golden 0132"],
        "Visa - Mercado Pago": ["mercado pago", "mercadopago", "visa mercado pago"],
        "Itau Gold": ["cartao itau gold", "itau gold"]
    }

    lista_cartoes_controle = list(mapeamento_cartoes.keys())
    dados_cartoes_calculados = []
    status_cartoes_mes = {}

    def _norm_cartao(serie):
        return (
            serie.astype(str)
            .str.strip()
            .str.lower()
            .str.normalize("NFKD")
            .str.encode("ascii", errors="ignore")
            .str.decode("utf-8")
        )

    if coluna_banco and coluna_valor and not df_m_cartoes.empty:
        serie_banco_norm = _norm_cartao(df_m_cartoes[coluna_banco])

        for nome_oficial, termo_busca in mapeamento_cartoes.items():
            if isinstance(termo_busca, (list, tuple)):
                termos_lista = [str(t).strip() for t in termo_busca if str(t).strip()]
            else:
                termos_lista = [str(termo_busca).strip()]

            termos_norm = [_norm_cartao(pd.Series([t])).iloc[0] for t in termos_lista if t]
            if not termos_norm:
                termos_norm = [_norm_cartao(pd.Series([nome_oficial])).iloc[0]]

            nome_norm = _norm_cartao(pd.Series([nome_oficial])).iloc[0]

            if "8112" in nome_oficial or any("8112" in tn for tn in termos_norm):
                mask_banco = serie_banco_norm.str.contains(r"\b8112\b", case=False, regex=True, na=False)
            elif "0132" in nome_oficial or any("0132" in tn for tn in termos_norm):
                mask_banco = (
                    serie_banco_norm.str.contains(r"\b0132\b", case=False, regex=True, na=False)
                    & (~serie_banco_norm.str.contains(r"mercado\s*pago|mercadopago", case=False, regex=True, na=False))
                )
            elif "inter" in nome_norm or any("inter" in tn for tn in termos_norm):
                mask_banco = (
                    serie_banco_norm.str.contains(r"\binter\b", case=False, regex=True, na=False)
                    & serie_banco_norm.str.contains(r"cartao", case=False, regex=True, na=False)
                    & (~serie_banco_norm.str.contains(r"pendencia|boleto|emprestimo|conta|pix", case=False, regex=True, na=False))
                )
            elif "mercado pago" in nome_norm or "mercadopago" in nome_norm or any("mercado" in tn for tn in termos_norm):
                mask_banco = (
                    serie_banco_norm.str.contains(r"mercado\s*pago|mercadopago", case=False, regex=True, na=False)
                    & serie_banco_norm.str.contains(r"cartao|visa", case=False, regex=True, na=False)
                    & (~serie_banco_norm.str.contains(
                        r"\b0132\b|invest|cdb|cofrinho|poupanca|conta|emprestimo|boleto",
                        case=False,
                        regex=True,
                        na=False,
                    ))
                )
            elif "itau" in nome_norm or any("itau" in tn for tn in termos_norm):
                mask_banco = (
                    serie_banco_norm.str.contains(r"\bitau\b", case=False, regex=True, na=False)
                    & serie_banco_norm.str.contains(r"cartao|gold", case=False, regex=True, na=False)
                    & (~serie_banco_norm.str.contains(
                        r"prev|invest|cofrinho|cdb|fabiana|wilson|vinicius|pendencia|boleto|emprestimo|conta|poupanca",
                        case=False,
                        regex=True,
                        na=False,
                    ))
                )
            else:
                padrao_ou = "|".join(termos_norm)
                mask_banco = serie_banco_norm.str.contains(padrao_ou, case=False, regex=True, na=False)

            if "Descrição" in df_m_cartoes.columns:
                mask_banco = mask_banco & (~df_m_cartoes["Descrição"].astype(str).str.contains("Pagamento|Fatura|Pgto|cartão de credito|Transferência|Transf", case=False, na=False))

            if "Categoria" in df_m_cartoes.columns:
                mask_banco = mask_banco & (~df_m_cartoes["Categoria"].astype(str).str.contains("Transferência|Transf", case=False, na=False))

            sub_df = df_m_cartoes[mask_banco].copy()

            if not sub_df.empty:
                valores_raw = pd.to_numeric(sub_df[coluna_valor], errors="coerce").fillna(0.0)
                valores_abs = valores_raw.abs()
                eh_negativo_planilha = valores_raw < 0

                col_tipo = next((c for c in ["Tipo", "Movimento", "Operação"] if c in sub_df.columns), None)
                if col_tipo:
                    eh_receita = sub_df[col_tipo].astype(str).str.strip().str.lower().str.contains(
                        r"receit|crédit|credit|estorn|reembols|abat|devol",
                        regex=True,
                        na=False,
                    )
                else:
                    eh_receita = pd.Series(False, index=sub_df.index)

                colunas_desc = [c for c in ["Descrição", "Categoria"] if c in sub_df.columns]
                if colunas_desc:
                    texto_desc = sub_df[colunas_desc].astype(str).agg(" ".join, axis=1).str.lower()
                    eh_credito_texto = texto_desc.str.contains(
                        r"\bestorn|\breembols|\bdevol|\babat|\bcredito\b|\bcrédito\b",
                        regex=True,
                        na=False,
                    )
                else:
                    eh_credito_texto = pd.Series(False, index=sub_df.index)

                eh_abatimento = eh_receita | eh_credito_texto | eh_negativo_planilha
                valores_liquidos = valores_abs.where(~eh_abatimento, -valores_abs)
                gasto_total = float(valores_liquidos.sum())
            else:
                valores_liquidos = pd.Series(dtype=float)
                eh_abatimento = pd.Series(dtype=bool)
                gasto_total = 0.0

           
            dados_cartoes_calculados.append({"Nome do Banco": nome_oficial, "V_Num": gasto_total})

            if not sub_df.empty:
                coluna_status = next((col for col in ["Status", "Situação", "Estado"] if col in sub_df.columns), None)
                if coluna_status:
                    status_valores = sub_df[coluna_status].astype(str).str.strip().str.lower()
                    todos_pagos = all(status_valores.str.contains("pag", na=False)) and len(status_valores) > 0
                    status_cartoes_mes[nome_oficial] = "Pago" if todos_pagos else "Pendente"
                else:
                    status_cartoes_mes[nome_oficial] = "Pendente"
            else:
                status_cartoes_mes[nome_oficial] = "Pendente"
    # =========================================================================
    # 💳 RENDERIZAÇÃO DO GRÁFICO DE CARTÕES (COM VALORES ABREVIADOS EM 'k')
    # =========================================================================
    df_cartoes_graph = pd.DataFrame(dados_cartoes_calculados)

    if "dict_metas_cartoes" not in st.session_state:
        st.session_state["dict_metas_cartoes"] = {}

    dict_metas = st.session_state["dict_metas_cartoes"]

    if not dict_metas:
        try:
            ws_metas = sh.worksheet("Metas_Cartoes")
            dados_metas = ws_metas.get_all_values()
            if len(dados_metas) > 1:
                for linha in dados_metas[1:]:
                    if len(linha) >= 2:
                        c_nome = str(linha[0]).strip()
                        c_val_str = str(linha[1]).strip().replace("R$", "").replace(" ", "")
                        if "," in c_val_str and "." in c_val_str:
                            c_val_str = c_val_str.replace(".", "").replace(",", ".")
                        elif "," in c_val_str:
                            c_val_str = c_val_str.replace(",", ".")
                        try:
                            dict_metas[c_nome] = float(c_val_str)
                        except Exception:
                            pass
        except Exception:
            pass

    df_cartoes_graph["Meta"] = df_cartoes_graph["Nome do Banco"].map(dict_metas).fillna(0.0)

    if not df_cartoes_graph.empty:
        def formata_valor_k(valor):
            if valor >= 1000 or valor <= -1000:
                return f"{valor/1000:.1f}k".replace(".0k", "k")
            return f"{valor:.0f}"

        y_realizado = [max(0.0, float(val)) for val in df_cartoes_graph["V_Num"]]
        textos_realizado = [formata_valor_k(val) for val in y_realizado]
        textos_meta = [formata_valor_k(val) for val in df_cartoes_graph["Meta"]]

        fig_cartoes = go.Figure()

        fig_cartoes.add_trace(go.Bar(
            x=df_cartoes_graph["Nome do Banco"],
            y=y_realizado,
            name="Realizado",
            marker_color="#e74c3c",
            text=textos_realizado,
            textposition="auto"
        ))

        fig_cartoes.add_trace(go.Bar(
            x=df_cartoes_graph["Nome do Banco"],
            y=df_cartoes_graph["Meta"],
            name="Meta Estipulada",
            marker_color="#2ecc71",
            opacity=0.4,
            text=textos_meta,
            textposition="auto"
        ))

        fig_cartoes.update_layout(
            barmode="group",
            height=380,
            margin=dict(t=40, b=10, l=0, r=0)
        )

        st.plotly_chart(
            fig_cartoes,
            use_container_width=True,
            config={
                "staticPlot": True,
                "displayModeBar": False
            }
        )

    st.markdown("##### 🚦 Status de Utilização dos Cartões")
    cols_status = st.columns(len(lista_cartoes_controle))

    hoje_dt = pd.Timestamp.today().normalize()
    dia_hoje = hoje_dt.day
    mes_atual_str = meses_abreviados_cartao[hoje_dt.month - 1]
    ano_atual_int = hoje_dt.year

    dias_fechamento_map = {
        "mastercard - inter": 14,
        "inter": 14,
        "mastercard - 8112": 15,
        "8112": 15,
        "visa gold - 0132": 5,
        "0132": 5,
        "visa gold": 5,
        "visa - mercado pago": 18,
        "mercado pago": 18,
        "itau gold": 19,
        "itau": 19
    }

    for idx, row in df_cartoes_graph.iterrows():
        cartao_nome = row["Nome do Banco"]
        gasto_real = row["V_Num"]
        meta_teto = row["Meta"]

        cartao_limpo = _norm_cartao(pd.Series([cartao_nome])).iloc[0]
        dia_fechamento = 15

        for chave, dia_fch in dias_fechamento_map.items():
            if chave in cartao_limpo:
                dia_fechamento = dia_fch
                break

        status_bruto = str(status_cartoes_mes.get(cartao_nome, "")).strip().lower()

        if "pago" in status_bruto and "nao" not in status_bruto and "não" not in status_bruto:
            status_fatura = "Pago"
            cor_status = "#2e7d32"
            emoji_status = "✅"
        elif ano_cartao_int == ano_atual_int and mes_escolhido_cartao == mes_atual_str and dia_hoje >= dia_fechamento:
            status_fatura = "Fechada"
            cor_status = "#e65100"
            emoji_status = "🔒"
        else:
            status_fatura = "Aberta"
            cor_status = "#1976d2"
            emoji_status = "🔓"

        if meta_teto > 0:
            percentual = (gasto_real / meta_teto) * 100
        else:
            percentual = 0.0 if gasto_real == 0 else 100.0

        if percentual <= 80:
            bolinha = "🟢"
            status_txt = "OK"
        elif percentual <= 100:
            bolinha = "🟡"
            status_txt = "Atenção"
        else:
            bolinha = "🔴"
            status_txt = "Tô na lona"

        with cols_status[idx % len(cols_status)]:
            st.metric(
                label=cartao_nome,
                value=f"R$ {gasto_real:,.2f}",
                delta=f"{bolinha} {percentual:.1f}% da meta ({status_txt})"
            )
            st.markdown(
                f"<div style='font-size: 12px; margin-top: -10px; margin-bottom: 10px; color: {cor_status}; font-weight: bold;'>"
                f"{emoji_status} Fatura {status_fatura}"
                f"</div>",
                unsafe_allow_html=True
            )

# --- COMPARATIVO MENSAL EFICIENTE (AJUSTADO PARA 3 MESES COM VIRADA DE ANO) ---
    st.subheader("🔄 Comparativo: 3 Meses (Retrasado, Anterior e Atual)")

    modo_visao = st.radio(
        "Modo de Visualização do Comparativo:",
        ["Visão Geral (Por Categoria)", "Visão Detalhada (Desmembrar Categoria Específica)"],
        horizontal=True,
        key="radio_modo_visao_comparativo"
    )

    mes_map_num = {
        "Jan": 1, "Fev": 2, "Mar": 3, "Abr": 4, "Mai": 5, "Jun": 6,
        "Jul": 7, "Ago": 8, "Set": 9, "Out": 10, "Nov": 11, "Dez": 12
    }
    nomes_meses_inv = {v: k for k, v in mes_map_num.items()}

    _data_ref = globals().get("agora_br_cartoes") or datetime.now()
    _rotulo_padrao = globals().get("mes_atual_rotulo_br") or nomes_meses_inv.get(_data_ref.month, "Dez")
    _pill_val = st.session_state.get("pills_topo")
    mes_base_comp = _pill_val if _pill_val in mes_map_num else _rotulo_padrao

    mes_atual_num = mes_map_num.get(mes_base_comp, _data_ref.month)
    ano_base_comp = int(st.session_state.get("ano_nav", st.session_state.get("ano_selecionado", _data_ref.year)))

    janela_comp = []
    a_c, m_c = ano_base_comp, mes_atual_num
    for _ in range(3):
        janela_comp.append((a_c, m_c))
        if m_c == 1:
            m_c, a_c = 12, a_c - 1
        else:
            m_c -= 1
    janela_comp.reverse()

    (ano_retrasado_num, mes_retrasado_num), (ano_anterior_num, mes_anterior_num), (ano_atual_num, mes_atual_num) = janela_comp

    df_comp = df_base.copy()
    if not df_comp.empty:
        if "Beneficiário" in df_comp.columns:
            df_comp["Beneficiário"] = df_comp["Beneficiário"].astype(str).str.strip().str.title()
        if "Categoria" in df_comp.columns:
            df_comp["Categoria"] = df_comp["Categoria"].astype(str).str.strip().str.title()

        df_comp["Vencimento"] = pd.to_datetime(df_comp["Vencimento"], dayfirst=True, errors="coerce")

        mask_janela = pd.Series(False, index=df_comp.index)
        for a_j, m_j in janela_comp:
            mask_janela = mask_janela | ((df_comp["Vencimento"].dt.year == a_j) & (df_comp["Vencimento"].dt.month == m_j))

        df_comp = df_comp[mask_janela].copy()
        if "Tipo" in df_comp.columns:
            df_comp = df_comp[df_comp["Tipo"] == "Despesa"]

    if modo_visao == "Visão Detalhada (Desmembrar Categoria Específica)" and not df_comp.empty:
        categorias_disponiveis = sorted(df_comp["Categoria"].dropna().unique().tolist())

        if categorias_disponiveis:
            cat_selecionada = st.selectbox(
                "📂 Selecione a Categoria para Detalhar:",
                categorias_disponiveis,
                key="select_cat_detalhe_comp"
            )
            df_comp = df_comp[df_comp["Categoria"] == cat_selecionada]
        else:
            st.info("Nenhuma categoria encontrada para o período.")

        if not df_comp.empty:
            df_agrupado = df_comp.groupby(["Beneficiário", df_comp["Vencimento"].dt.month], as_index=False)["V_Num"].sum()
            df_pivot = df_agrupado.pivot_table(
                index="Beneficiário",
                columns="Vencimento",
                values="V_Num",
                aggfunc="sum"
            ).fillna(0)
        else:
            df_pivot = pd.DataFrame()
    elif not df_comp.empty:
        df_agrupado = df_comp.groupby(["Categoria", df_comp["Vencimento"].dt.month], as_index=False)["V_Num"].sum()
        df_pivot = df_agrupado.pivot_table(
            index="Categoria",
            columns="Vencimento",
            values="V_Num",
            aggfunc="sum"
        ).fillna(0)
    else:
        df_pivot = pd.DataFrame()

    if df_pivot.empty:
        indice_nome = "Beneficiário" if modo_visao == "Visão Detalhada (Desmembrar Categoria Específica)" else "Categoria"
        df_pivot = pd.DataFrame(columns=[mes_retrasado_num, mes_anterior_num, mes_atual_num])
        df_pivot.index.name = indice_nome

    for m in [mes_retrasado_num, mes_anterior_num, mes_atual_num]:
        if m not in df_pivot.columns:
            df_pivot[m] = 0.0

    col_retrasado_nome = f"{nomes_meses_inv[mes_retrasado_num]}/{str(ano_retrasado_num)[-2:]}"
    col_anterior_nome = f"{nomes_meses_inv[mes_anterior_num]}/{str(ano_anterior_num)[-2:]}"
    col_atual_nome = f"{nomes_meses_inv[mes_atual_num]}/{str(ano_atual_num)[-2:]}"

    df_pivot = df_pivot.rename(columns={
        mes_retrasado_num: col_retrasado_nome,
        mes_anterior_num: col_anterior_nome,
        mes_atual_num: col_atual_nome
    })

    df_pivot = df_pivot[[col_retrasado_nome, col_anterior_nome, col_atual_nome]]

    df_pivot["Var. Retr.➔Ant. (%)"] = (
        (df_pivot[col_anterior_nome] - df_pivot[col_retrasado_nome]) / df_pivot[col_retrasado_nome]
    ).replace([float("inf"), -float("inf")], 0).fillna(0) * 100

    df_pivot["Var. Ant.➔Atual (%)"] = (
        (df_pivot[col_atual_nome] - df_pivot[col_anterior_nome]) / df_pivot[col_anterior_nome]
    ).replace([float("inf"), -float("inf")], 0).fillna(0) * 100

    formatacao = {
        col_retrasado_nome: "{:.2f}",
        col_anterior_nome: "{:.2f}",
        col_atual_nome: "{:.2f}",
        "Var. Retr.➔Ant. (%)": "{:.2f}%",
        "Var. Ant.➔Atual (%)": "{:.2f}%"
    }

    st.dataframe(df_pivot.style.format(formatacao), use_container_width=True)
    # --- FILTRO DE ALERTA: PENDÊNCIAS DO PERÍODO ---
    st.subheader("🔔 Monitor de Pendências do Período")

    rotulos_pend_compativeis = {
        f"{mes_atual_num:02d}/{ano_atual_num:04d}",
        f"{mes_atual_num:02d}/{str(ano_atual_num)[-2:]}"
    }
    rotulo_pend_visual = f"{nomes_meses_inv[mes_atual_num]}/{str(ano_atual_num)[-2:]}"

    df_pendente_mes = (
        df_base[
            (df_base["Status"].astype(str).str.lower() == "pendente") &
            (df_base["Mes_Ano"].astype(str).str.strip().isin(rotulos_pend_compativeis))
        ].copy()
        if not df_base.empty else pd.DataFrame()
    )

    if not df_pendente_mes.empty:
        df_pendente_mes = df_pendente_mes.sort_values(by="Vencimento", ascending=True)

        st.warning(f"⚠️ Atenção: Você tem {len(df_pendente_mes)} lançamento(s) pendente(s) em {rotulo_pend_visual}!")

        col_id_real = next((c for c in ["ID", "Id", "id", "Código", "Codigo"] if c in df_pendente_mes.columns), None)
        col_ben_real = next((c for c in ["Beneficiário", "Beneficiario", "Favorecido"] if c in df_pendente_mes.columns), None)

        if col_id_real:
            def formata_id_pend(val):
                if pd.isna(val) or str(val).strip() == "" or str(val).strip().lower() == "nan":
                    return ""
                try:
                    f = float(val)
                    return str(int(f)) if f.is_integer() else str(val).strip()
                except:
                    return str(val).strip()

            df_pendente_mes["ID_Exibicao"] = df_pendente_mes[col_id_real].apply(formata_id_pend)
        else:
            df_pendente_mes["ID_Exibicao"] = ""

        if col_ben_real:
            df_pendente_mes["Beneficiário_Exibicao"] = df_pendente_mes[col_ben_real].fillna("").astype(str).str.strip()
        else:
            df_pendente_mes["Beneficiário_Exibicao"] = ""

        colunas_exibir = ["ID_Exibicao", "Tipo", "Vencimento", "Beneficiário_Exibicao", "Descrição", "Banco", "Valor", "Categoria"]
        colunas_disponiveis = [col for col in colunas_exibir if col in df_pendente_mes.columns]

        df_mostrar = df_pendente_mes[colunas_disponiveis].copy()

        renomear_cols = {}
        if "ID_Exibicao" in df_mostrar.columns:
            renomear_cols["ID_Exibicao"] = "ID"
        if "Beneficiário_Exibicao" in df_mostrar.columns:
            renomear_cols["Beneficiário_Exibicao"] = "Beneficiário"
        if renomear_cols:
            df_mostrar = df_mostrar.rename(columns=renomear_cols)

        def colorir_tipo(val):
            val_str = str(val).lower()
            if "receita" in val_str or "entrada" in val_str:
                return "color: #27ae60; font-weight: bold;"
            elif "despesa" in val_str or "saída" in val_str or "saida" in val_str:
                return "color: #c0392b; font-weight: bold;"
            return ""

        if "Tipo" in df_mostrar.columns:
            df_estilizado = df_mostrar.style.map(colorir_tipo, subset=["Tipo"])
            st.dataframe(df_estilizado, use_container_width=True, hide_index=True)
        else:
            st.dataframe(df_mostrar, use_container_width=True, hide_index=True)
    else:
        st.success(f"✅ Tudo limpo! Nenhuma pendência para {rotulo_pend_visual}.")
        
        
    # =================================================================v
    # --- AQUI COMEÇA O WILSONBOT (Logo abaixo do gráfico de cartões) ---
    # =================================================================v
    st.subheader("🤖 Consultor WilsonBot")
    
    # Analisa o mês atual (utilizando o seu dataframe filtrado do mês)
    if 'df_m' in locals() and not df_m.empty:
        df_atual = df_m
    else:
        df_atual = df_base.copy() # Fallback de segurança caso o df_m não esteja no escopo
        
    filtro_exclusao = (df_atual['Tipo'] == 'Despesa') & (~df_atual['Categoria'].isin(['Transferência']))
    total_gasto = df_atual[filtro_exclusao]['V_Num'].sum()
    
    # Analisa a média dos últimos 3 meses usando a coluna Mes_Ano ou a data
    df_despesas_totais = df_base[df_base['Tipo'] == 'Despesa'].copy()
    
    if 'Mes_Ano' in df_despesas_totais.columns and not df_despesas_totais.empty:
        meses_passados = df_despesas_totais.groupby('Mes_Ano')['V_Num'].sum().tail(3).mean()
    else:
        # Caso a coluna Mes_Ano não exista diretamente, criamos ela na hora com segurança
        df_despesas_totais['DT_Temp'] = pd.to_datetime(df_despesas_totais['DT'], format='%d/%m/%Y', errors='coerce')
        df_despesas_totais['Mes_Ano_Temp'] = df_despesas_totais['DT_Temp'].dt.to_period('M')
        meses_passados = df_despesas_totais.groupby('Mes_Ano_Temp')['V_Num'].sum().tail(3).mean()

    # Se a média vier vazia ou NaN, evitamos erro definindo 0
    if pd.isna(meses_passados):
        meses_passados = 0.0

    if total_gasto > meses_passados and meses_passados > 0:
        st.warning(f"⚠️ **Atenção, Wilson!** Seus gastos este mês estão R$ {(total_gasto - meses_passados):,.2f} acima da sua média dos últimos 3 meses.")
    else:
        st.success("✅ **Parabéns!** Seus gastos estão controlados e abaixo da sua média recente.")

    # Identifica o maior vilão (Excluindo Transferências e Ajustes)
    categorias_para_ignorar = ['Transferência', 'Ajuste']
    df_filtrado = df_atual[(df_atual['Tipo'] == 'Despesa') & (~df_atual['Categoria'].isin(categorias_para_ignorar))]
    
    df_vilao = df_filtrado.groupby('Categoria')['V_Num'].sum()
    
    if not df_vilao.empty:
        maior_gasto = df_vilao.idxmax()
        valor_maior = df_vilao.max()
        st.info(f"💡 **Dica de Ouro:** Sua categoria de maior gasto este mês é '{maior_gasto}', totalizando R$ {valor_maior:,.2f}. Considere revisar esses custos para o próximo mês!")
    else:
        st.info("💡 **Dica de Ouro:** Tudo certo! Não foram detectadas despesas recorrentes além de transferências internas.")

    st.divider()

    
    # 7. TABELA FINAL (APENAS PAGOS/RECEBIDOS - ORDENADO POR VENCIMENTO E ID)
    st.write("---")
    st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)
    st.subheader("🔍 Lançamentos do Mês e Consulta Histórica")
    st.markdown("<div style='height: 14px;'></div>", unsafe_allow_html=True)

    # Base completa (se disponível no escopo) para permitir buscar meses/anos anteriores sem pesar na abertura
    _df_base_hist = None
    if "df_base_gs" in locals() and isinstance(df_base_gs, pd.DataFrame) and not df_base_gs.empty:
        _df_base_hist = df_base_gs.copy()
    elif "df_base_gs" in globals() and isinstance(globals()["df_base_gs"], pd.DataFrame) and not globals()["df_base_gs"].empty:
        _df_base_hist = globals()["df_base_gs"].copy()
    elif "carregar_dados_gs" in globals():
        try:
            _df_base_hist = carregar_dados_gs()
        except Exception:
            _df_base_hist = None

    _df_mes_atual = df_m_br.copy() if ("df_m_br" in locals() and isinstance(df_m_br, pd.DataFrame)) else pd.DataFrame()

    # Lista de períodos (MM/YYYY) disponíveis na base completa
    opcoes_periodo = ["Mês atual (padrão)"]
    _datas_hist = pd.Series(dtype="datetime64[ns]")

    if _df_base_hist is not None and not _df_base_hist.empty:
        _col_dt_h = next((c for c in ["Vencimento", "Data da Compra", "Data"] if c in _df_base_hist.columns), None)
        if _col_dt_h:
            _datas_hist = pd.to_datetime(_df_base_hist[_col_dt_h], dayfirst=True, errors="coerce")
            _periodos_validos = sorted(
                _datas_hist.dropna().dt.strftime("%m/%Y").unique().tolist(),
                key=lambda x: (int(x.split("/")[1]), int(x.split("/")[0])),
                reverse=True,
            )
            opcoes_periodo.extend(_periodos_validos)
            opcoes_periodo.append("Todos os períodos")

    # Respiro seguro entre abas/cabeçalho e os filtros no celular
    st.markdown(
        """
        <style>
        @media (max-width: 768px) {
            div[data-testid="stTextInput"] label,
            div[data-testid="stSelectbox"] label {
                margin-top: 8px !important;
                margin-bottom: 4px !important;
                padding-top: 2px !important;
                line-height: 1.3 !important;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    col_p1, col_p2, col_p3 = st.columns([2, 1, 2])
    with col_p1:
        periodo_escolhido = st.selectbox(
            "📅 Mês / Ano",
            options=opcoes_periodo,
            index=0,
            key="sb_filtro_mes_ano_hist",
        )
    with col_p2:
        dia_escolhido = st.selectbox(
            "📆 Dia",
            options=["Todos"] + [f"{d:02d}" for d in range(1, 32)],
            index=0,
            key="sb_filtro_dia_hist",
        )
    with col_p3:
        termo_busca = st.text_input(
            "🔎 Buscar",
            placeholder="Produto, descrição ou local",
            key="txt_busca_lancamento_hist",
        )

    _usando_consulta_hist = (
        periodo_escolhido != "Mês atual (padrão)"
        or dia_escolhido != "Todos"
        or bool(termo_busca.strip())
    )

    if _usando_consulta_hist and _df_base_hist is not None and not _df_base_hist.empty:
        df_exibicao = _df_base_hist.copy()
        _col_dt_ex = next((c for c in ["Vencimento", "Data da Compra", "Data"] if c in df_exibicao.columns), None)
        _dt_series = pd.to_datetime(df_exibicao[_col_dt_ex], dayfirst=True, errors="coerce") if _col_dt_ex else pd.Series(pd.NaT, index=df_exibicao.index)

        if periodo_escolhido not in ("Mês atual (padrão)", "Todos os períodos"):
            df_exibicao = df_exibicao[_dt_series.dt.strftime("%m/%Y") == periodo_escolhido]
            _dt_series = _dt_series.loc[df_exibicao.index]

        if dia_escolhido != "Todos":
            df_exibicao = df_exibicao[_dt_series.dt.strftime("%d") == dia_escolhido]

        if termo_busca.strip():
            _t = termo_busca.strip().lower()
            _cols_texto = [c for c in ["Descrição", "Descricao", "Beneficiário", "Beneficiario", "Favorecido", "Categoria", "Banco"] if c in df_exibicao.columns]
            if _cols_texto:
                _mascara_txt = pd.Series(False, index=df_exibicao.index)
                for _c in _cols_texto:
                    _mascara_txt = _mascara_txt | df_exibicao[_c].fillna("").astype(str).str.lower().str.contains(_t, regex=False)
                df_exibicao = df_exibicao[_mascara_txt]
    else:
        df_exibicao = _df_mes_atual.copy()

    if not df_exibicao.empty:
        # 1. FILTRA APENAS STATUS PAGO/RECEBIDO
        col_status_ex = next((c for c in df_exibicao.columns if c.upper() == "STATUS"), None)

        if col_status_ex:
            df_exibicao = df_exibicao[
                df_exibicao[col_status_ex].astype(str).str.upper().str.strip().isin(["PAGO", "RECEBIDO", "LIQUIDADO", "OK"])
            ]
        else:
            df_exibicao = df_exibicao.iloc[0:0]

        # 2. ORDENAÇÃO POR VENCIMENTO E DESEMPATE PELO ID (Mais recentes no topo)
        cols_ordenacao = []
        ordem_crescente = []
        cols_temp = []

        if "Vencimento" in df_exibicao.columns:
            df_exibicao["DT_ORDEM"] = pd.to_datetime(df_exibicao["Vencimento"], format="%d/%m/%Y", errors="coerce")
            cols_ordenacao.append("DT_ORDEM")
            ordem_crescente.append(False)
            cols_temp.append("DT_ORDEM")

        if "ID" in df_exibicao.columns:
            df_exibicao["ID_num"] = pd.to_numeric(df_exibicao["ID"], errors="coerce")
            cols_ordenacao.append("ID_num")
            ordem_crescente.append(False)
            cols_temp.append("ID_num")

        if cols_ordenacao:
            df_exibicao = df_exibicao.sort_values(
                by=cols_ordenacao,
                ascending=ordem_crescente,
                na_position="last",
            )
            df_exibicao = df_exibicao.drop(columns=cols_temp)

        # 3. BUSCA SEGURA DA COLUNA BENEFICIÁRIO
        col_ben_ex = next((c for c in ["Beneficiário", "Beneficiario", "Favorecido"] if c in df_exibicao.columns), None)
        if col_ben_ex:
            df_exibicao["Beneficiário_Exibicao"] = df_exibicao[col_ben_ex].fillna("").astype(str).str.strip()
        else:
            df_exibicao["Beneficiário_Exibicao"] = ""

        colunas_exibir = ["ID", "Vencimento", "Beneficiário_Exibicao", "Descrição", "Valor", "Categoria", "Banco", "Status", "Tipo"]
        colunas_disponiveis = [col for col in colunas_exibir if col in df_exibicao.columns]

        if not df_exibicao.empty:
            if _usando_consulta_hist:
                st.caption(f"Mostrando **{len(df_exibicao)}** registro(s) encontrado(s) na consulta.")

            df_final_mes = df_exibicao[colunas_disponiveis].rename(columns={"Beneficiário_Exibicao": "Beneficiário"})
            st.dataframe(
                df_final_mes,
                use_container_width=True,
                hide_index=True,
            )

            # --- 📎 VISUALIZAR OU ANEXAR COMPROVANTE DEPOIS ---
            st.markdown("#### 📎 Comprovante do Lançamento")

            def _rotulo_lancamento(idx_linha):
                linha = df_exibicao.loc[idx_linha]
                id_val = str(linha.get("ID", "")).strip()
                venc_val = str(linha.get("Vencimento", "")).strip()
                desc_val = str(linha.get("Descrição", "")).strip()
                val_str = str(linha.get("Valor", "")).strip()
                comp_val = str(linha.get("Comprovante", "")).strip() if "Comprovante" in df_exibicao.columns else ""
                icone = "📎" if comp_val and comp_val.lower() != "nan" else "➕"
                return f"{icone} ID {id_val} | {venc_val} | {desc_val} | R$ {val_str}"

            idx_escolhido = st.selectbox(
                "Escolha o lançamento para ver ou anexar comprovante:",
                options=df_exibicao.index.tolist(),
                format_func=_rotulo_lancamento,
                key="sb_comprovante_lancamento_mes",
            )

            linha_sel = df_exibicao.loc[idx_escolhido]
            id_sel = str(linha_sel.get("ID", "")).strip()
            comp_atual = str(linha_sel.get("Comprovante", "")).strip() if "Comprovante" in df_exibicao.columns else ""
            if comp_atual.lower() == "nan":
                comp_atual = ""

            data_ref_anexo = hoje_br if "hoje_br" in locals() else datetime.now().date()
            for col_dt in ["Data da Compra", "Vencimento"]:
                if col_dt in linha_sel and str(linha_sel[col_dt]).strip():
                    dt_parse = pd.to_datetime(linha_sel[col_dt], format="%d/%m/%Y", errors="coerce")
                    if pd.notna(dt_parse):
                        data_ref_anexo = dt_parse.date()
                        break

            if comp_atual:
                caminho_disco = os.path.join(PASTA_COMPROVANTES, comp_atual.replace("/", os.sep))
                if os.path.exists(caminho_disco):
                    ext = os.path.splitext(caminho_disco)[1].lower()
                    if ext == ".pdf":
                        with open(caminho_disco, "rb") as f_pdf:
                            st.download_button(
                                label=f"📄 Abrir / Baixar PDF ({os.path.basename(caminho_disco)})",
                                data=f_pdf.read(),
                                file_name=os.path.basename(caminho_disco),
                                mime="application/pdf",
                                key=f"dl_pdf_{id_sel}",
                            )
                    else:
                        st.image(caminho_disco, caption=f"Comprovante — ID {id_sel}", use_container_width=True)
                else:
                    st.warning(f"⚠️ Caminho registrado na planilha (`{comp_atual}`), mas o arquivo não foi encontrado em `{PASTA_COMPROVANTES}`.")

                if st.button("🗑️ Remover Comprovante", key=f"btn_remover_comp_{id_sel}"):
                    try:
                        if os.path.exists(caminho_disco):
                            os.remove(caminho_disco)

                        cabecalho_ws = ws_base.row_values(1)
                        col_comp_idx = cabecalho_ws.index("Comprovante") + 1 if "Comprovante" in cabecalho_ws else 13
                        col_id_idx = cabecalho_ws.index("ID") + 1 if "ID" in cabecalho_ws else 9

                        todas_linhas = ws_base.get_all_values()
                        atualizou = False
                        for num_linha in range(2, len(todas_linhas) + 1):
                            linha_ws = todas_linhas[num_linha - 1]
                            id_ws = str(linha_ws[col_id_idx - 1]).strip() if len(linha_ws) >= col_id_idx else ""
                            if id_ws == id_sel:
                                ws_base.update_cell(num_linha, col_comp_idx, "")
                                atualizou = True

                        if atualizou:
                            st.toast(f"🗑️ Comprovante removido do ID {id_sel}!", icon="🗑️")
                            time.sleep(1.0)
                            if "atualizar_sessao" in globals():
                                atualizar_sessao()
                            st.rerun()
                        else:
                            st.error(f"❌ Não encontrei o ID {id_sel} na planilha para limpar o comprovante.")
                    except Exception as e:
                        st.error(f"❌ Erro ao remover o comprovante: {e}")
            else:
                st.caption("Este lançamento ainda não tem comprovante anexado.")

            novo_anexo_tardio = st.file_uploader(
                "Anexar ou substituir comprovante (JPG, PNG ou PDF)",
                type=["jpg", "jpeg", "png", "pdf"],
                key=f"up_comprovante_tardio_{id_sel}",
            )

            if novo_anexo_tardio is not None:
                if st.button("💾 Salvar Comprovante", key=f"btn_salvar_comp_{id_sel}"):
                    caminho_rel = salvar_comprovante_leve(novo_anexo_tardio, id_sel, data_ref_anexo)

                    try:
                        cabecalho_ws = ws_base.row_values(1)
                        col_comp_idx = cabecalho_ws.index("Comprovante") + 1 if "Comprovante" in cabecalho_ws else 13
                        col_id_idx = cabecalho_ws.index("ID") + 1 if "ID" in cabecalho_ws else 9

                        todas_linhas = ws_base.get_all_values()
                        atualizou = False
                        for num_linha in range(2, len(todas_linhas) + 1):
                            linha_ws = todas_linhas[num_linha - 1]
                            id_ws = str(linha_ws[col_id_idx - 1]).strip() if len(linha_ws) >= col_id_idx else ""
                            if id_ws == id_sel:
                                ws_base.update_cell(num_linha, col_comp_idx, caminho_rel)
                                atualizou = True

                        if atualizou:
                            st.toast(f"✅ Comprovante salvo no ID {id_sel}!", icon="📎")
                            time.sleep(1.0)
                            if "atualizar_sessao" in globals():
                                atualizar_sessao()
                            st.rerun()
                        else:
                            st.error(f"❌ Não encontrei o ID {id_sel} na planilha para gravar o caminho.")
                    except Exception as e:
                        st.error(f"❌ Erro ao atualizar a planilha: {e}")
        else:
            st.info("Nenhum lançamento pago encontrado para este filtro.")
    elif _usando_consulta_hist:
        st.info("Nenhum lançamento encontrado com esse mês/ano, dia ou palavra-chave.")
    else:
        st.warning("A base de dados está vazia para este mês.")
        

elif "Pendências" in aba:
    st.title("📋 Lançamentos Pendentes")

    # --- CORREÇÃO DE FUSO HORÁRIO (BRASÍLIA - UTC-3) ---
    from datetime import datetime, timezone, timedelta

    fuso_br = timezone(timedelta(hours=-3))
    agora_br = datetime.now(fuso_br)
    hoje_br = agora_br.date()

    def _calcular_liquido_linhas(df_linhas):
        if df_linhas is None or df_linhas.empty:
            return 0.0
        valores_abs = pd.to_numeric(df_linhas["V_Num"], errors="coerce").fillna(0.0).abs()
        colunas_texto = [c for c in ["Tipo", "Movimento", "Operação", "Categoria", "Descrição"] if c in df_linhas.columns]
        if colunas_texto:
            texto_comb = df_linhas[colunas_texto].astype(str).agg(" ".join, axis=1).str.lower()
            eh_credito = texto_comb.str.contains(
                r"crédit|credit|estorn|reembols|descont|bonif|abat|devol",
                regex=True,
                na=False,
            )
        else:
            eh_credito = pd.Series(False, index=df_linhas.index)
        valores_liquidos = valores_abs.where(~eh_credito, -valores_abs)
        return float(valores_liquidos.sum())

    # --- FILTROS UNIFICADOS ---
    c1, c2, c3, c4 = st.columns(4)
    filtro_banco = c1.multiselect("Banco/Cartão:", sorted(bancos_disponiveis), key="banco_pend")

    # Cria uma lista limpa e ordenada com os beneficiários que existem nos dados pendentes
    lista_beneficiarios = sorted(
        df_base[df_base["Status"].astype(str).str.strip().str.lower() == "pendente"]["Beneficiário"]
        .dropna()
        .unique()
        .tolist()
    )
    filtro_beneficiario = c2.multiselect("Beneficiário:", lista_beneficiarios, key="benef_pend_multi")

    busca_desc = c3.text_input("Descrição:", key="desc_pend")

    # Usa a data local de Brasília (início do mês até hoje)
    periodo = c4.date_input("Período:", (hoje_br.replace(day=1), hoje_br), format="DD/MM/YYYY", key="data_pend")

    # --- PROCESSAMENTO ---
    df_v = df_base[df_base["Status"].astype(str).str.strip().str.lower() == "pendente"].copy()
    df_v["Data_Formatada"] = pd.to_datetime(df_v["Vencimento"], dayfirst=True, errors="coerce")
    df_v = df_v.dropna(subset=["Data_Formatada"])

    if filtro_banco:
        df_v = df_v[df_v["Banco"].isin(filtro_banco)]
    if filtro_beneficiario:
        df_v = df_v[df_v["Beneficiário"].isin(filtro_beneficiario)]
    if busca_desc:
        df_v = df_v[df_v["Descrição"].str.contains(busca_desc, case=False, na=False)]

    if isinstance(periodo, tuple) and len(periodo) == 2:
        df_v = df_v[(df_v["Data_Formatada"].dt.date >= periodo[0]) & (df_v["Data_Formatada"].dt.date <= periodo[1])]

    # --- EXIBIÇÃO ---
    st.write(f"### Lançamentos Encontrados: {len(df_v)}")

    if df_v is not None and not df_v.empty:
        df_work = df_v.copy()

        # Busca segura da coluna Beneficiário
        col_ben_v = next(
            (c for c in ["Beneficiário", "Beneficiario", "Favorecido", "BENEFICIÁRIO", "BENEFICIARIO", "FAVORECIDO"] if c in df_work.columns),
            None,
        )
        if col_ben_v:
            df_work["Beneficiário"] = df_work[col_ben_v].fillna("").astype(str).str.strip()
        else:
            df_work["Beneficiário"] = ""

        # Formata Valor usando m_fmt
        if "V_Num" in df_work.columns and "m_fmt" in globals():
            df_work["Valor"] = df_work["V_Num"].apply(m_fmt)
        elif "V_Num" in df_work.columns and "m_fmt" in locals():
            df_work["Valor"] = df_work["V_Num"].apply(m_fmt)
        elif "Valor" in df_work.columns:
            df_work["Valor"] = df_work["Valor"].fillna("").astype(str)

        # Ordem oficial das colunas (usa apenas as disponíveis em df_work)
        ordem_v = [
            "ID", "Vencimento", "Beneficiário", "Descrição",
            "Valor", "Categoria", "Banco", "Status", "Tipo"
        ]
        cols_v = [c for c in ordem_v if c in df_work.columns]
        df_display = df_work[cols_v].copy()

        st.dataframe(
            df_display.iloc[::-1],
            use_container_width=True,
            hide_index=True,
            column_config={
                "ID": st.column_config.NumberColumn("ID", width=55),
                "Vencimento": st.column_config.TextColumn("Vencimento", width=85),
                "Beneficiário": st.column_config.TextColumn("Beneficiário", width="medium"),
                "Descrição": st.column_config.TextColumn("Descrição", width=180),
                "Valor": st.column_config.TextColumn("Valor", width="small"),
                "Categoria": st.column_config.TextColumn("Categoria", width="medium"),
                "Banco": st.column_config.TextColumn("Banco", width="small"),
                "Status": st.column_config.TextColumn("Status", width="small"),
                "Tipo": st.column_config.TextColumn("Tipo", width="small"),
            },
        )
    else:
        st.info("Nenhum lançamento encontrado para os critérios selecionados.")

    # ==========================================
    # --- CONFERÊNCIA RÁPIDA DE SALDOS ---
    # ==========================================
    st.markdown("---")
    st.markdown("### 📊 Saldos dos Bancos na Tela de Pendências")

    df_bancos_resumo = carregar_bancos_manual_gs()
    if not df_bancos_resumo.empty and not df_v.empty:
        if isinstance(periodo, tuple) and len(periodo) == 2:
            data_inicio = pd.Timestamp(periodo[0])
            data_limite = pd.Timestamp(periodo[1])
        else:
            data_inicio = pd.Timestamp(hoje_br)
            data_limite = pd.Timestamp(hoje_br)

        df_v_aux = df_v.copy()
        df_v_aux["Venc_DT"] = pd.to_datetime(df_v_aux["Vencimento"], dayfirst=True, errors="coerce")

        mask_periodo_pendente = (
            (df_v_aux["Venc_DT"] >= data_inicio)
            & (df_v_aux["Venc_DT"] <= data_limite)
            & (df_v_aux["Status"].astype(str).str.upper() == "PENDENTE")
        )

        df_pendentes_periodo = df_v_aux[mask_periodo_pendente]
        todos_os_bancos_cadastrados = df_bancos_resumo.iloc[:, 0].dropna().unique()

        if filtro_banco and len(filtro_banco) > 0 and set(filtro_banco) != set(todos_os_bancos_cadastrados):
            bancos_alvo = [filtro_banco] if isinstance(filtro_banco, str) else filtro_banco
        else:
            bancos_alvo = df_pendentes_periodo["Banco"].dropna().unique()

        df_bancos_filtrado = df_bancos_resumo[df_bancos_resumo.iloc[:, 0].isin(bancos_alvo)]

        if not df_bancos_filtrado.empty:
            bancos_lista = list(df_bancos_filtrado.iterrows())

            for i in range(0, len(bancos_lista), 4):
                bloco = bancos_lista[i : i + 4]
                cols_resumo = st.columns(len(bloco))

                for j, (idx_b, row_b) in enumerate(bloco):
                    b_nome = row_b.iloc[0] if len(row_b) > 0 else "Banco"
                    b_val_str = (
                        str(row_b.iloc[1])
                        .replace("R$", "")
                        .replace("US$", "")
                        .replace("€", "")
                        .replace(".", "")
                        .replace(",", ".")
                        .strip()
                        if len(row_b) > 1
                        else "0"
                    )
                    b_saldo_ini = float(b_val_str) if b_val_str and b_val_str != "nan" else 0.0
                    b_tipo = str(row_b.iloc[2]).strip().upper() if len(row_b) > 2 else ""
                    b_up = str(b_nome).upper()

                    if "CARTA" in b_tipo or "CART" in b_up:
                        mask_cart = df_pendentes_periodo["Banco"] == b_nome
                        usado_cart = _calcular_liquido_linhas(df_pendentes_periodo.loc[mask_cart])
                        lbl_txt = f"💳 {b_nome} (Usado)"
                        val_txt = f"-R$ {usado_cart:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
                    else:
                        filtro_cc = df_base["Banco"] == b_nome
                        df_cc_atual = df_base[filtro_cc].copy()
                        df_cc_atual["Vencimento_DT"] = pd.to_datetime(df_cc_atual["Vencimento"], dayfirst=True, errors="coerce")
                        df_cc_filtrado = df_cc_atual[df_cc_atual["Vencimento_DT"] <= data_limite]

                        ent = df_cc_filtrado[df_cc_filtrado["Tipo"].str.upper().isin(["RECEITA", "TRANSFERÊNCIA"])]["V_Num"].sum()
                        sai = df_cc_filtrado[df_cc_filtrado["Tipo"].str.upper() == "DESPESA"]["V_Num"].sum()

                        saldo_final = b_saldo_ini + ent - sai
                        lbl_txt = f"🏦 {b_nome}"
                        val_txt = f"R$ {saldo_final:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

                    with cols_resumo[j]:
                        st.metric(label=lbl_txt, value=val_txt)
        else:
            st.info("Nenhum banco com pendências no período selecionado.")
    else:
        st.info("Nenhum banco com pendências no período selecionado.")

    st.markdown("---")
   
    # --- SELEÇÃO DE BANCO (APENAS PARA CARTÃO) E BOTÃO DE BAIXA ---
    if not df_v.empty:
        tem_cartao_nas_pendencias = False
        if "Banco" in df_v.columns:
            for b_item in df_v["Banco"].astype(str).str.upper():
                if "CARTA" in b_item or "CART" in b_item or "CRÉD" in b_item or "CRED" in b_item:
                    tem_cartao_nas_pendencias = True
                    break

        if tem_cartao_nas_pendencias:
            c_data, c_banco_pag = st.columns(2)
            with c_data:
                nova_data = st.date_input(
                    "Data de pagamento para baixa:",
                    hoje_br,
                    format="DD/MM/YYYY",
                    key="data_baixa_pend",
                )
            with c_banco_pag:
                bancos_pagamento_disponiveis = (
                    sorted(bancos_disponiveis)
                    if "bancos_disponiveis" in locals() and bancos_disponiveis
                    else []
                )
                banco_origem_pagamento = st.selectbox(
                    "🏦 Banco para quitar/pagar:",
                    [""] + bancos_pagamento_disponiveis,
                    key="banco_origem_pagamento_pend",
                )
        else:
            nova_data = st.date_input(
                "Data de pagamento para baixa:",
                hoje_br,
                format="DD/MM/YYYY",
                key="data_baixa_pend",
            )
            banco_origem_pagamento = ""

    st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)
    if st.button("✅ BAIXAR SELECIONADOS", key="btn_baixa_final"):
        tem_cartao_nas_pendencias = False
        if not df_v.empty and "Banco" in df_v.columns:
            for b_item in df_v["Banco"].astype(str).str.upper():
                if "CARTA" in b_item or "CART" in b_item or "CRÉD" in b_item or "CRED" in b_item:
                    tem_cartao_nas_pendencias = True
                    break

        if tem_cartao_nas_pendencias and not banco_origem_pagamento:
            st.error("🚨 **Atenção, Wilson!** Você está baixando faturas de **Cartão de Crédito**, mas esqueceu de selecionar o **Banco** de onde vai sair o dinheiro para pagar! Selecione o banco pagador acima para continuar. 💳❌")
        else:
            try:
                headers = ws_base.row_values(1)
                idx_status = headers.index("Status") + 1 if "Status" in headers else headers.index("STATUS") + 1

                if "Vencimento" in headers:
                    idx_venc = headers.index("Vencimento") + 1
                elif "VENCIMENTO" in headers:
                    idx_venc = headers.index("VENCIMENTO") + 1
                else:
                    idx_venc = [i + 1 for i, h in enumerate(headers) if "VENC" in h.upper()][0]

                sucessos = 0
                for idx_df, row in df_v.iterrows():
                    linha_sheets = int(idx_df) + 2
                    ws_base.update_cell(linha_sheets, idx_status, "Pago")
                    ws_base.update_cell(linha_sheets, idx_venc, f"'{nova_data.strftime('%d/%m/%Y')}")
                    sucessos += 1

                # --- TRANSFERÊNCIA AUTOMÁTICA PELO VALOR LÍQUIDO (APENAS CARTÕES) ---
                if banco_origem_pagamento and not df_v.empty:
                    df_v_cartoes = df_v[
                        df_v["Banco"].astype(str).str.upper().str.contains(
                            r"CARTA|CART|CRÉD|CRED", regex=True, na=False
                        )
                    ]
                    linhas_liquidas = []
                    for banco_nome, grp_banco in df_v_cartoes.groupby("Banco"):
                        liquida_b = _calcular_liquido_linhas(grp_banco)
                        linhas_liquidas.append({"Banco": banco_nome, "V_Liquido": liquida_b})
                    soma_por_cartao = pd.DataFrame(linhas_liquidas)

                    try:
                        raw_data_id = ws_base.get_all_values()
                        header_id = [str(c).strip() for c in raw_data_id[0]]
                        idx_id_col = header_id.index("ID") if "ID" in header_id else -1

                        max_id = 1
                        if idx_id_col != -1 and len(raw_data_id) > 1:
                            ids_existentes = []
                            for r in raw_data_id[1:]:
                                if len(r) > idx_id_col and r[idx_id_col].strip():
                                    try:
                                        ids_existentes.append(int(float(r[idx_id_col])))
                                    except:
                                        pass
                            if ids_existentes:
                                max_id = max(ids_existentes) + 1
                    except:
                        max_id = 9999

                    data_str_fmt = nova_data.strftime("%d/%m/%Y")

                    for idx_c, row_c in soma_por_cartao.iterrows():
                        cartao_destino = row_c["Banco"]
                        valor_total_fatura = row_c["V_Liquido"]

                        if valor_total_fatura <= 0:
                            continue

                        val_str_fmt = f"{valor_total_fatura:.2f}".replace(".", ",")

                        # 1. Lançamento de SAÍDA (Débito) no Banco escolhido
                        ws_base.append_row([
                            data_str_fmt,
                            val_str_fmt,
                            f"Pgto Fatura {cartao_destino}",
                            "Transferência",
                            "Despesa",
                            banco_origem_pagamento,
                            "Pago",
                            data_str_fmt,
                            max_id,
                            "Titular",
                            "", "",
                        ])
                        max_id += 1

                        # 2. Lançamento de ENTRADA (Crédito) no Cartão
                        ws_base.append_row([
                            data_str_fmt,
                            val_str_fmt,
                            "Recebimento Pgto Fatura",
                            "Transferência",
                            "Recebimento",
                            cartao_destino,
                            "Pago",
                            data_str_fmt,
                            max_id,
                            "Titular",
                            "", "",
                        ])
                        max_id += 1

                st.toast(f"✅ {sucessos} itens baixados com sucesso!", icon="💰")
                if "atualizar_sessao" in globals():
                    atualizar_sessao()
                st.rerun()

            except Exception as e:
                st.error(f"⚠️ Ocorreu um erro ao processar a baixa na planilha: {e}")
    else:
        st.info("Nenhum lançamento encontrado neste período.")

    # --- BLOCO INFERIOR DE PENDÊNCIAS ---
    c1, c2, c3 = st.columns(3)
    s_bnc = c1.multiselect("Filtrar Banco/Cartão:", sorted(bancos_disponiveis), key="banco_aviso")
    b_desc = c2.text_input("Buscar Descrição:", key="busca_desc_aviso")
    periodo = c3.date_input("Período:", (datetime.now().replace(day=1), datetime.now()), format="DD/MM/YYYY", key="data_aviso")

    df_v = df_base[df_base["Status"] == "Pendente"].copy()
    df_v["Data_Formatada"] = pd.to_datetime(df_v["Vencimento"], dayfirst=True, errors="coerce")
    df_v = df_v.dropna(subset=["Data_Formatada"])

    if s_bnc:
        df_v = df_v[df_v["Banco"].isin(s_bnc)]
    if b_desc:
        df_v = df_v[df_v["Descrição"].str.contains(b_desc, case=False, na=False)]

    if isinstance(periodo, tuple) and len(periodo) == 2:
        df_v = df_v[
            (df_v["Data_Formatada"].dt.date >= periodo[0])
            & (df_v["Data_Formatada"].dt.date <= periodo[1])
        ]

    st.write(f"Total de itens encontrados: {len(df_v)}")

    colunas_exibicao = ["ID", "Vencimento", "Tipo", "Valor", "Descrição", "Categoria", "Banco", "Status"]
    df_v_display = df_v[colunas_exibicao].copy()
    df_v_display["Valor"] = df_v["V_Num"].apply(m_fmt)

    st.dataframe(df_v_display.iloc[::-1], use_container_width=True, hide_index=True)

   
elif "🐾" in aba:
    st.title("🐾 Gestão Milo & Bolt")
    
    # --- BLINDAGEM DE SEGURANÇA PARA A VARIÁVEL MES_ATUAL ---
    if 'mes_atual' not in locals():
        if 'filtro_mes' in locals():
            mes_atual = filtro_mes
        elif 'df_base' in locals() and not df_base.empty and 'Mes_Ano' in df_base.columns:
            mes_atual = df_base['Mes_Ano'].iloc[-1]  # Pega o último mês disponível
        else:
            from datetime import datetime
            mes_atual = datetime.now().strftime("%m/%Y")  # Fallback de emergência
            
    # --- FILTRO BLINDADO DOS PETS (SEM VAZAR "MERCADO" NEM SUBSTRINGS COMO "TAPETE") ---
    cat_s = df_base['Categoria'].fillna('').astype(str).str.strip()
    desc_s = df_base['Descrição'].fillna('').astype(str).str.strip()

    mask_cat_pet = cat_s.str.contains(r'(?i)\bpet\b|milo|bolt', regex=True, na=False)
    mask_desc_pet = desc_s.str.contains(r'(?i)\bpet\b|\bmilo\b|\bbolt\b', regex=True, na=False)
    mask_mercado = cat_s.str.contains(r'(?i)^mercado$', regex=True, na=False)

    df_pet = df_base[(mask_cat_pet | mask_desc_pet) & (~mask_mercado)].copy()
    
    if not df_pet.empty:
        # Filtra os dados com segurança
        df_pet_mes = df_pet[(df_pet['Mes_Ano'] == mes_atual) & (df_pet['Status'].str.lower() == 'pago')]
        gasto_total_mes = df_pet_mes['V_Num'].sum()
        
        cat_pet = df_pet['Categoria'].fillna('').astype(str)
        desc_pet = df_pet['Descrição'].fillna('').astype(str)

        df_milo = df_pet[
            desc_pet.str.contains(r'(?i)\bmilo\b', regex=True, na=False) | 
            cat_pet.str.contains(r'(?i)\bmilo\b', regex=True, na=False)
        ]
        df_bolt = df_pet[
            desc_pet.str.contains(r'(?i)\bbolt\b', regex=True, na=False) | 
            cat_pet.str.contains(r'(?i)\bbolt\b', regex=True, na=False)
        ]
        
        m_milo = df_milo[(df_milo['Mes_Ano'] == mes_atual) & (df_milo['Status'].str.lower() == 'pago')]['V_Num'].sum()
        m_bolt = df_bolt[(df_bolt['Mes_Ano'] == mes_atual) & (df_bolt['Status'].str.lower() == 'pago')]['V_Num'].sum()
        
        c_p1, c_p2, c_p3 = st.columns(3)
        c_p1.metric("📈 Gasto Total (Mês)", m_fmt(gasto_total_mes))
        c_p2.metric("🐶 Com o Milo (Mês)", m_fmt(m_milo))
        c_p3.metric("🐕 Com o Bolt (Mês)", m_fmt(m_bolt))
        
        st.divider()
        st.subheader("📋 Controle de Saúde e Ração")
        c_v1, c_v2 = st.columns(2)
        with c_v1:
            st.markdown("**💊 Vacinas, Vermífugos e Veterinário**")
            st.info("💡 *Dica: Ao lançar na descrição, coloque o nome do pet (ex: Vacina V10 Milo).*")
        with c_v2:
            st.markdown("**🛍️ Controle de Ração e PetShop**")
            st.info("💡 *Dica: Use a categoria 'Pet: Milo' ou 'Pet: Bolt' para facilitar a separação!*")
            
        # =========================================================================
        # 🐾 PRONTUÁRIO DE SAÚDE & ANIVERSÁRIOS (DATAS FIXAS E CÁLCULO EXATO)
        # =========================================================================
        st.markdown("##### 📅 Prontuário de Saúde & Aniversários")
        
        col_milo, col_bolt = st.columns(2)
        hoje = pd.Timestamp.today().normalize()
        
        # --- DADOS DO MILO ---
        nasc_milo = pd.to_datetime("2025-08-11")
        vac_milo_ult = pd.to_datetime("2026-11-05")
        vac_milo_prox = pd.to_datetime("2027-11-05")
        
        diff_milo = (hoje.year - nasc_milo.year) * 12 + (hoje.month - nasc_milo.month)
        if hoje.day < nasc_milo.day:
            diff_milo -= 1
        milo_anos = max(0, diff_milo // 12)
        milo_meses_rest = max(0, diff_milo % 12)
        txt_idade_milo = f"{milo_anos} ano{'s' if milo_anos > 1 else ''} e {milo_meses_rest} meses" if milo_anos > 0 else f"{milo_meses_rest} meses"
        if milo_anos > 0 and milo_meses_rest == 0:
            txt_idade_milo = f"{milo_anos} ano{'s' if milo_anos > 1 else ''}"
        
        # --- DADOS DO BOLT ---
        nasc_bolt = pd.to_datetime("2021-03-11")
        vac_bolt_ult = pd.to_datetime("2026-03-26")
        vac_bolt_prox = pd.to_datetime("2027-03-26")
        
        diff_bolt = (hoje.year - nasc_bolt.year) * 12 + (hoje.month - nasc_bolt.month)
        if hoje.day < nasc_bolt.day:
            diff_bolt -= 1
        bolt_anos = max(0, diff_bolt // 12)
        bolt_meses_rest = max(0, diff_bolt % 12)
        txt_idade_bolt = f"{bolt_anos} anos e {bolt_meses_rest} meses" if bolt_anos > 0 else f"{bolt_meses_rest} meses"
        if bolt_anos > 0 and bolt_meses_rest == 0:
            txt_idade_bolt = f"{bolt_anos} anos"
        
        # CARD MILO
        with col_milo:
            with st.container(border=True):
                st.markdown("### 🐶 Milo")
                st.write(f"🎂 **Nascimento:** 11/08/2025")
                st.info(f"💡 **Idade atual:** {txt_idade_milo}")
                st.markdown("---")
                st.markdown("**💉 Controle de Vacinação:**")
                st.write(f"✅ **Última Dose:** {vac_milo_ult.strftime('%d/%m/%Y')}")
                st.write(f"⏳ **Próxima Dose:** {vac_milo_prox.strftime('%d/%m/%Y')}")
                
                dias_milo = (vac_milo_prox - hoje).days
                if dias_milo > 30:
                    st.success(f"🟢 Vacinas em dia! (Faltam {dias_milo} dias para a próxima dose)")
                elif dias_milo >= 0:
                    st.warning(f"🟡 Atenção: Próxima dose em {dias_milo} dias!")
                else:
                    st.error(f"🔴 Vacina atrasada há {abs(dias_milo)} dias!")

        # CARD BOLT
        with col_bolt:
            with st.container(border=True):
                st.markdown("### 🐕 Bolt")
                st.write(f"🎂 **Nascimento:** 11/03/2021")
                st.info(f"💡 **Idade atual:** {txt_idade_bolt}")
                st.markdown("---")
                st.markdown("**💉 Controle de Vacinação:**")
                st.write(f"✅ **Última Dose:** {vac_bolt_ult.strftime('%d/%m/%Y')}")
                st.write(f"⏳ **Próxima Dose:** {vac_bolt_prox.strftime('%d/%m/%Y')}")
                
                dias_bolt = (vac_bolt_prox - hoje).days
                if dias_bolt > 30:
                    st.success(f"🟢 Vacinas em dia! (Faltam {dias_bolt} dias para a próxima dose)")
                elif dias_bolt >= 0:
                    st.warning(f"🟡 Atenção: Próxima dose em {dias_bolt} dias!")
                else:
                    st.error(f"🔴 Vacina atrasada há {abs(dias_bolt)} dias!")

        st.divider()
        
        st.subheader("🔍 Lançamentos dos Meninos")
        
        c_f1, c_f2 = st.columns([1, 2])
        pet_escolha = c_f1.radio("Filtrar por Pet:", ["Todos", "Milo", "Bolt"], horizontal=True)
        
        df_show = df_pet.copy()
        if pet_escolha == "Milo":
            df_show = df_milo
        elif pet_escolha == "Bolt":
            df_show = df_bolt

        if df_show is not None and not df_show.empty:
            df_work = df_show.copy()

            # Busca segura da coluna Beneficiário
            col_ben_pet = next(
                (c for c in ['Beneficiário', 'Beneficiario', 'Favorecido', 'BENEFICIÁRIO', 'BENEFICIARIO', 'FAVORECIDO'] if c in df_work.columns),
                None
            )
            if col_ben_pet:
                df_work['Beneficiário'] = df_work[col_ben_pet].fillna('').astype(str).str.strip()
            else:
                df_work['Beneficiário'] = ''

            # Formata Valor usando m_fmt se disponível
            if 'V_Num' in df_work.columns and 'm_fmt' in globals():
                df_work['Valor'] = df_work['V_Num'].apply(m_fmt)
            elif 'V_Num' in df_work.columns and 'm_fmt' in locals():
                df_work['Valor'] = df_work['V_Num'].apply(m_fmt)
            elif 'Valor' in df_work.columns:
                df_work['Valor'] = df_work['Valor'].fillna('').astype(str)

            # Sequência oficial das colunas (inclui Banco se existir no DataFrame)
            ordem_pet = [
                'ID', 'Vencimento', 'Beneficiário', 'Descrição',
                'Valor', 'Categoria', 'Banco', 'Status', 'Tipo'
            ]
            cols_pet = [c for c in ordem_pet if c in df_work.columns]
            df_show_display = df_work[cols_pet].copy()

            st.dataframe(
                df_show_display.iloc[::-1],
                use_container_width=True,
                hide_index=True,
                column_config={
                    "ID": st.column_config.NumberColumn("ID", width=55),
                    "Vencimento": st.column_config.TextColumn("Vencimento", width=85),
                    "Beneficiário": st.column_config.TextColumn("Beneficiário", width="medium"),
                    "Descrição": st.column_config.TextColumn("Descrição", width=180),
                    "Valor": st.column_config.TextColumn("Valor", width="small"),
                    "Categoria": st.column_config.TextColumn("Categoria", width="medium"),
                    "Banco": st.column_config.TextColumn("Banco", width="small"),
                    "Status": st.column_config.TextColumn("Status", width="small"),
                    "Tipo": st.column_config.TextColumn("Tipo", width="small"),
                }
            )
        else:
            st.info("Nenhum lançamento encontrado para esse filtro.")
    else:
        st.info("Nenhum lançamento encontrado para os meninos ainda. Faça um lançamento usando a categoria Pet!")

    
elif "🚗" in aba:
    # --- BLINDAGEM DE SEGURANÇA PARA A VARIÁVEL MES_ATUAL ---
    if 'mes_atual' not in locals():
        if 'filtro_mes' in locals():
            mes_atual = filtro_mes
        elif 'df_base' in locals() and not df_base.empty and 'Mes_Ano' in df_base.columns:
            mes_atual = df_base['Mes_Ano'].iloc[-1]
        else:
            from datetime import datetime
            mes_atual = datetime.now().strftime("%m/%Y")

    # =========================================================================
    # ⚙️ MEMÓRIA DE CONFIGURAÇÃO DO VEÍCULO (SESSION STATE)
    # =========================================================================
    if 'car_config' not in st.session_state:
        st.session_state.car_config = {
            "modelo": "VW/T CROSS TSI ADA",
            "placa": "DKU8J28",
            "renavam": "01238747016",
            "ano": "2020/2021",
            "cor": "Branca",
            "combustivel": "Álcool / Gasolina",
            "venc_seguro": "21/11/2026",
            "seguradora": "Porto Seguro"
        }

    cfg = st.session_state.car_config

    # TÍTULO DINÂMICO QUE ACOMPANHA O MODELO DO CARRO
    st.title(f"🚗 Central Tática Veicular • {cfg['modelo']}")

    # Botão expansível para editar os dados direto no formulário
    with st.expander("🛠️ Configurações e Alteração de Dados do Veículo"):
        with st.form("form_edicao_carro"):
            st.markdown("### ✏️ Atualizar Ficha Técnica & Seguro")
            f_mod = st.text_input("Modelo", value=st.session_state.car_config["modelo"])
            f_pla = st.text_input("Placa", value=st.session_state.car_config["placa"])
            f_ren = st.text_input("RENAVAM", value=st.session_state.car_config["renavam"])
            f_ano = st.text_input("Ano", value=st.session_state.car_config["ano"])
            f_cor = st.text_input("Cor", value=st.session_state.car_config["cor"])
            f_com = st.text_input("Combustível", value=st.session_state.car_config["combustivel"])
            f_seg = st.text_input("Seguradora", value=st.session_state.car_config["seguradora"])
            #f_vseg = st.text_input("Vencimento do Seguro (DD/MM/AAAA)", value=st.session_state.car_config["venc_seguro"])
            
            btn_salvar = st.form_submit_button("💾 Salvar Alterações")
            if btn_salvar:
                st.session_state.car_config["modelo"] = f_mod
                st.session_state.car_config["placa"] = f_pla
                st.session_state.car_config["renavam"] = f_ren
                st.session_state.car_config["ano"] = f_ano
                st.session_state.car_config["cor"] = f_cor
                st.session_state.car_config["combustivel"] = f_com
                st.session_state.car_config["seguradora"] = f_seg
                #.session_state.car_config["venc_seguro"] = f_vseg
                st.success("✅ Dados do veículo e seguro atualizados com sucesso!")
                st.rerun()

    # =========================================================================
    # 🛡️ LÓGICA AUTOMÁTICA DE SEGURO A PARTIR DOS LANÇAMENTOS (GATILHO: "PAGO")
    # =========================================================================
    def resolver_seguro_veiculo(df_lanc, data_ref_hoje, venc_fallback):
        """
        Regras:
        1. Filtra lançamentos ligados ao seguro do veículo (excluindo seguro de cartão).
        2. Enquanto houver parcela com status != 'pago' (ex.: 'Pendente'), o próximo
           vencimento fica travado na parcela pendente mais antiga.
        3. Assim que uma parcela vira 'Pago', ela sai da fila de pendentes e o
           sistema passa a apontar para a próxima pendente.
        4. Se não houver mais parcelas pendentes:
           - Se a última parcela registrada ainda não venceu -> apólice em vigência até ela.
           - Se a última parcela já venceu e não há nova renovação lançada -> alerta vermelho!
        """
        if df_lanc is None or len(df_lanc) == 0:
            return {
                "data_exibicao": venc_fallback,
                "rotulo_data": "Vencimento / Renovação",
                "status_tipo": "fallback",
                "mensagem": f"Sem lançamentos encontrados. Referência atual: {venc_fallback.strftime('%d/%m/%Y')}.",
            }

        df_seg = df_lanc.copy()

        col_data = next(
            (c for c in ["Vencimento", "Data", "Data Vencimento", "data"] if c in df_seg.columns),
            None,
        )
        col_status = next(
            (c for c in ["Status", "Situação", "Situacao", "status"] if c in df_seg.columns),
            None,
        )
        col_desc = next(
            (c for c in ["Descrição", "Descricao", "Histórico", "Historico", "Lancamento"] if c in df_seg.columns),
            None,
        )
        col_cat = next(
            (c for c in ["Categoria", "categoria"] if c in df_seg.columns),
            None,
        )

        if not col_data or not col_status:
            return {
                "data_exibicao": venc_fallback,
                "rotulo_data": "Vencimento / Renovação",
                "status_tipo": "fallback",
                "mensagem": f"Colunas de data/status não identificadas. Referência: {venc_fallback.strftime('%d/%m/%Y')}.",
            }

       # Filtra APENAS lançamentos de seguro do veículo (exclui previdência, vida/familiar, cartão etc.)
        desc_lower = df_seg[col_desc].astype(str).str.lower() if col_desc else pd.Series("", index=df_seg.index)
        cat_lower = df_seg[col_cat].astype(str).str.lower() if col_cat else pd.Series("", index=df_seg.index)
        texto_combinado = desc_lower + " " + cat_lower

        palavras_excluir = r"previd[êe]ncia|familiar|vida|residencial|celular|cart[ãa]o|sa[úu]de|odonto"
        tem_exclusao = texto_combinado.str.contains(palavras_excluir, regex=True, na=False)

        tem_seguro = texto_combinado.str.contains(r"\bseguro\b", regex=True, na=False)
        tem_contexto_veiculo = texto_combinado.str.contains(
            r"ve[íi]culo|auto|carro|t-?cross|porto|ap[óo]lice", regex=True, na=False
        )

        mask_seguro = ~tem_exclusao & (tem_seguro | (cat_lower.str.contains(r"ve[íi]culo|auto", regex=True, na=False) & tem_seguro))
        if not mask_seguro.any():
            mask_seguro = ~tem_exclusao & tem_seguro & tem_contexto_veiculo

        df_seg = df_seg[mask_seguro].copy()
        if df_seg.empty:
            return {
                "data_exibicao": venc_fallback,
                "rotulo_data": "Vencimento / Renovação",
                "status_tipo": "fallback",
                "mensagem": f"Nenhum lançamento de seguro encontrado. Referência: {venc_fallback.strftime('%d/%m/%Y')}.",
            }

        df_seg["_dt"] = pd.to_datetime(df_seg[col_data], dayfirst=True, errors="coerce").dt.normalize()
        df_seg = df_seg.dropna(subset=["_dt"]).sort_values("_dt")
        df_seg["_status_norm"] = df_seg[col_status].astype(str).str.strip().str.lower()

        if df_seg.empty:
            return {
                "data_exibicao": venc_fallback,
                "rotulo_data": "Vencimento / Renovação",
                "status_tipo": "fallback",
                "mensagem": f"Datas de seguro inválidas na planilha. Referência: {venc_fallback.strftime('%d/%m/%Y')}.",
            }

        # 1) Parcelas ainda NÃO pagas (só avança quando viram 'pago')
        pendentes = df_seg[df_seg["_status_norm"] != "pago"].sort_values("_dt")

        if not pendentes.empty:
            prox_parc = pendentes.iloc[0]
            dt_prox = prox_parc["_dt"]
            dias_restantes = (dt_prox - data_ref_hoje).days
            desc_parc = str(prox_parc[col_desc]) if col_desc else "Parcela do Seguro"

            if dias_restantes > 15:
                return {
                    "data_exibicao": dt_prox,
                    "rotulo_data": f"Próxima Parcela ({desc_parc})",
                    "status_tipo": "ok",
                    "mensagem": f"🟢 Parcela em dia ({desc_parc}). Vence em {dias_restantes} dias ({dt_prox.strftime('%d/%m/%Y')}).",
                }
            elif dias_restantes >= 0:
                return {
                    "data_exibicao": dt_prox,
                    "rotulo_data": f"Próxima Parcela ({desc_parc})",
                    "status_tipo": "alerta",
                    "mensagem": f"🟡 Atenção: {desc_parc} vence em {dias_restantes} dia(s) ({dt_prox.strftime('%d/%m/%Y')}).",
                }
            else:
                return {
                    "data_exibicao": dt_prox,
                    "rotulo_data": f"Próxima Parcela ({desc_parc})",
                    "status_tipo": "atrasado",
                    "mensagem": f"🔴 Parcela em aberto/atrasada há {abs(dias_restantes)} dia(s) ({dt_prox.strftime('%d/%m/%Y')}). Dê a baixa após o pagamento para avançar.",
                }

        # 2) Todas as parcelas registradas estão como 'Pago' -> avalia vigência / renovação
        ultima_paga = df_seg.iloc[-1]
        dt_fim_vigencia = ultima_paga["_dt"]
        dias_para_fim = (dt_fim_vigencia - data_ref_hoje).days

        if dias_para_fim > 30:
            return {
                "data_exibicao": dt_fim_vigencia,
                "rotulo_data": "Vigência / Última Parcela Paga",
                "status_tipo": "ok",
                "mensagem": f"🟢 Seguro quitado e vigente até {dt_fim_vigencia.strftime('%d/%m/%Y')} (faltam {dias_para_fim} dias).",
            }
        elif dias_para_fim >= 0:
            return {
                "data_exibicao": dt_fim_vigencia,
                "rotulo_data": "Vigência / Última Parcela Paga",
                "status_tipo": "alerta",
                "mensagem": f"🟡 Parcelas pagas. Cobertura vai até {dt_fim_vigencia.strftime('%d/%m/%Y')} ({dias_para_fim} dia(s)) — lance a renovação quando fechar.",
            }
        else:
            return {
                "data_exibicao": dt_fim_vigencia,
                "rotulo_data": "Vigência Encerrada",
                "status_tipo": "sem_renovacao",
                "mensagem": f"🔴 Vigência encerrada há {abs(dias_para_fim)} dia(s) ({dt_fim_vigencia.strftime('%d/%m/%Y')}) e não há nova renovação lançada!",
            }

    def obter_mes_licenciamento_sp(placa_str):
        numeros = [char for char in str(placa_str) if char.isdigit()]
        if not numeros:
            return 10, "31/10"
        ultimo_digito = int(numeros[-1])
        mapa_sp = {
            1: (7, "31/07"), 2: (8, "31/08"), 3: (9, "30/09"), 4: (10, "31/10"),
            5: (11, "30/11"), 6: (11, "30/11"), 7: (12, "31/12"), 8: (10, "31/10"),
            9: (12, "31/12"), 0: (12, "31/12"),
        }
        return mapa_sp.get(ultimo_digito, (10, "31/10"))

    hoje_veiculo = pd.Timestamp.today().normalize()
    mes_lic, dia_mes_lic = obter_mes_licenciamento_sp(cfg["placa"])
    ano_lic = (
        hoje_veiculo.year
        if (hoje_veiculo.month < mes_lic or (hoje_veiculo.month == mes_lic and hoje_veiculo.day <= 31))
        else hoje_veiculo.year + 1
    )
    data_lic_formatada = f"{dia_mes_lic}/{ano_lic}"

    try:
        seguro_ultima_parc = pd.to_datetime(cfg["venc_seguro"], dayfirst=True).normalize()
    except Exception:
        seguro_ultima_parc = pd.to_datetime("2026-11-21").normalize()

    df_base_seguro = locals().get("df_base") if "df_base" in locals() else globals().get("df_base")
    info_seguro = resolver_seguro_veiculo(df_base_seguro, hoje_veiculo, seguro_ultima_parc)

    # =========================================================================
    # 🚘 FICHA TÉCNICA & CALENDÁRIO DE OBRIGAÇÕES
    # =========================================================================
    st.markdown("##### 📄 Ficha Técnica & Vencimentos Oficiais")

    c_f1, c_f2 = st.columns(2)

    with c_f1:
        with st.container(border=True):
            st.markdown(f"### 🚘 {cfg['modelo']}")
            st.write(f"📋 **Modelo:** {cfg['modelo']}")
            st.write(f"🔢 **Placa:** `{cfg['placa']}` | **Renavam:** `{cfg['renavam']}`")
            st.write(f"🎨 **Ano:** {cfg['ano']} | **Cor:** {cfg['cor']}")
            st.write(f"⛽ **Combustível:** {cfg['combustivel']}")

    with c_f2:
        with st.container(border=True):
            st.markdown("### 🛡️ Calendário de Obrigações")

            st.write("📄 **IPVA:** Vencimento no Mês de **Janeiro**")
            st.write(f"📄 **Licenciamento (Final {cfg['placa'][-1]}):** Vencimento em **{data_lic_formatada}**")
            st.write(
                f"🛡️ **Seguro ({cfg['seguradora']}) — {info_seguro['rotulo_data']}:** "
                f"**{info_seguro['data_exibicao'].strftime('%d/%m/%Y')}**"
            )

            if info_seguro["status_tipo"] == "ok":
                st.success(info_seguro["mensagem"])
            elif info_seguro["status_tipo"] == "alerta":
                st.warning(info_seguro["mensagem"])
            else:
                st.error(info_seguro["mensagem"])

    st.divider()    
    
    # =========================================================================
    # ⛽ RECOMENDAÇÃO DE COMBUSTÍVEL
    # =========================================================================
    c1, c2, c3 = st.columns([1, 1, 2])
    alc = c1.number_input("Preço Álcool", value=0.0, step=0.01)
    gas = c2.number_input("Preço Gasolina", value=0.0, step=0.01)
    if alc > 0 and gas > 0:
        if (alc / gas) <= 0.7:
            c3.success("💡 RECOMENDAÇÃO: ABASTEÇA COM ÁLCOOL!")
        else:
            c3.warning("💡 RECOMENDAÇÃO: ABASTEÇA COM GASOLINA!")
        
    st.divider()
    
    # =========================================================================
    # ⚙️ CONTROLE DE TROCA DE ÓLEO
    # =========================================================================
    st.subheader("⚙️ Controle de Troca de Óleo")
    
    km_auto_detectada = 0
    km_ultima_troca = 0

    if not df_base.empty and 'Km' in df_base.columns:
        try:
            df_km = df_base.copy()
            df_km['Km_num'] = pd.to_numeric(df_km['Km'], errors='coerce').fillna(0)
            
            # 1. Maior Km geral (último abastecimento ou lançamento com Km)
            kms_validos = df_km[df_km['Km_num'] > 0]['Km_num']
            if not kms_validos.empty:
                km_auto_detectada = int(kms_validos.max())

            # 2. Último Km onde houve lançamento de Troca de Óleo
            # Ajuste os nomes das colunas abaixo se na sua planilha forem diferentes (ex: 'Categoria', 'Descricao', 'Subcategoria')
            colunas_texto = [c for c in ['Categoria', 'Subcategoria', 'Descricao', 'Descrição', 'Beneficiario', 'Beneficiário'] if c in df_km.columns]
            if colunas_texto:
                mascara_oleo = pd.Series(False, index=df_km.index)
                for col in colunas_texto:
                    mascara_oleo = mascara_oleo | df_km[col].astype(str).str.contains(
                        r'troca de [oó]leo|troca [oó]leo', case=False, regex=True, na=False
                    )
                
                trocas_validas = df_km[mascara_oleo & (df_km['Km_num'] > 0)]['Km_num']
                if not trocas_validas.empty:
                    km_ultima_troca = int(trocas_validas.max())
        except:
            pass

    km1, km2, km3 = st.columns(3)
    km_atual = km1.number_input("Quilometragem Atual (km)", value=km_auto_detectada, step=500)
    km_oleo = km2.number_input("Km Última Troca de Óleo", value=km_ultima_troca, step=500)
    limite_oleo = km3.number_input("Limite de Troca (km rodados)", value=10000, step=1000)
    
    if km_atual > 0 and km_oleo > 0:
        km_rodados = km_atual - km_oleo
        if km_rodados >= limite_oleo:
            st.error(f"🚨 ALERTA: Passou do limite para trocar o óleo! Rodou {km_rodados:,} km desde a última troca.")
        else:
            st.info(f"👍 Óleo em dia! Você rodou {km_rodados:,} km. Faltam {limite_oleo - km_rodados:,} km para a próxima troca.")
    elif km_atual > 0 and km_oleo == 0:
        st.warning("⚠️ Nenhuma troca de óleo com Km registrado encontrada nos lançamentos.")
            
    st.divider()
    
    # =========================================================================
    # ⛽ CÁLCULO DE CONSUMO (MANUAL)
    # =========================================================================
    st.subheader("⛽ Cálculo de Consumo (Manual)")
    st.info("💡 **Atenção:** Digite a quantidade em **Litros** e a distância em **Quilômetros** para cálculo rápido.")
    
    c_cons1, c_cons2, c_cons3 = st.columns(3)
    litros_man = c_cons1.number_input("Litros Abastecidos", value=0.0, step=0.5, format="%.1f", key="litros_manual")
    distancia = c_cons2.number_input("Distância Percorrida (km)", value=0, step=10, format="%d", key="distancia_manual")
    
    if litros_man > 0:
        consumo = distancia / litros_man
        c_cons3.metric(label="Consumo Médio", value=f"{consumo:.2f} km/l")
    else:
        c_cons3.warning("Aguardando dados...")
        
    st.divider()


    # =========================================================================
    # 📊 HISTÓRICO E LANÇAMENTOS DO VEÍCULO
    # =========================================================================
    st.subheader("📊 Histórico e Lançamentos do Veículo")

    if not df_base.empty:
        df_veiculo = df_base.copy()

        if 'Km' not in df_veiculo.columns:
            df_veiculo['Km'] = 0.0
        if 'Litros' not in df_veiculo.columns:
            df_veiculo['Litros'] = 0.0

        df_veiculo['Categoria_Clean'] = df_veiculo['Categoria'].astype(str).str.strip().str.title()
        
        # Pega combustível, veículo, manutenção e transporte (pedágios)
        df_veiculo = df_veiculo[df_veiculo['Categoria_Clean'].isin(["Combustível", "Veículo", "Manutenção", "Transporte"])].copy()

        if not df_veiculo.empty:
            col_filtro1, col_filtro2 = st.columns(2)
            
            with col_filtro1:
                tipos_disponiveis = ["Todos", "Combustível", "Manutenção", "Veículo", "Transporte"]
                filtro_escolhido = st.selectbox("🔍 Filtrar por Categoria:", tipos_disponiveis, key="filtro_aba_veiculo")

            with col_filtro2:
                busca_texto = st.text_input("🔎 Buscar por Veículo/Descrição (ex: Tcross, Pedágio):", "", key="busca_veiculo_texto")

            if filtro_escolhido != "Todos":
                df_veiculo = df_veiculo[df_veiculo['Categoria_Clean'] == filtro_escolhido]

            if busca_texto:
                df_veiculo = df_veiculo[df_veiculo['Descrição'].astype(str).str.contains(busca_texto, case=False, na=False)]

            df_veiculo['Vencimento'] = pd.to_datetime(df_veiculo['Vencimento'], dayfirst=True, errors='coerce')
            
            def converter_para_float(val):
                if pd.isna(val):
                    return 0.0
                val_str = str(val).strip()
                if not val_str or val_str.lower() == 'nan':
                    return 0.0
                if ',' in val_str:
                    val_str = val_str.replace('.', '').replace(',', '.')
                try:
                    return float(val_str)
                except:
                    return 0.0

            df_veiculo['Km'] = df_veiculo['Km'].apply(converter_para_float)
            df_veiculo['Litros'] = df_veiculo['Litros'].apply(converter_para_float)
            df_veiculo['V_Num'] = df_veiculo['V_Num'].apply(converter_para_float)

            # Ordena por Km para o cálculo correto do consumo (hodômetro sequencial)
            df_veiculo = df_veiculo.sort_values(by='Km', ascending=True).reset_index(drop=True)

            df_veiculo['Km_Valido'] = df_veiculo['Km'].apply(lambda x: x if x > 0 else pd.NA)
            df_veiculo['Km_Valido'] = df_veiculo['Km_Valido'].ffill()
            df_veiculo['Km_Rodados'] = df_veiculo['Km_Valido'].diff()

            def calcula_km_l(row):
                km_rod = row['Km_Rodados']
                litros = row['Litros']
                if pd.notna(km_rod) and km_rod > 0 and pd.notna(litros) and litros > 0:
                    return km_rod / litros
                return 0.0

            df_veiculo['Km/L'] = df_veiculo.apply(calcula_km_l, axis=1)
            
            df_veiculo['Preço/Litro'] = df_veiculo.apply(
                lambda row: row['V_Num'] / row['Litros'] if row['Litros'] > 0 else 0.0, 
                axis=1
            )
            
            # --- ORDENAÇÃO INTELIGENTE (Último lançamento no topo + Hoje + Categoria + Vencimento) ---
            hoje = pd.to_datetime('today').normalize()
            df_veiculo['E_Hoje'] = df_veiculo['Vencimento'].dt.normalize() == hoje

            # Guardamos a posição original da linha para saber qual foi o último cadastrado
            df_veiculo['Index_Original'] = df_veiculo.index

            df_veiculo = df_veiculo.sort_values(
                by=['Index_Original', 'E_Hoje', 'Categoria', 'Vencimento'], 
                ascending=[False, False, True, False]
            ).reset_index(drop=True)

            # --- BUSCA INTELIGENTE DE COLUNAS ID E BENEFICIÁRIO ---
            col_id_real = next((c for c in ['ID', 'Id', 'id', 'Código', 'Codigo'] if c in df_veiculo.columns), None)
            col_ben_real = next((c for c in ['Beneficiário', 'Beneficiario', 'Favorecido'] if c in df_veiculo.columns), None)

            if col_id_real:
                def formata_id(val):
                    if pd.isna(val) or str(val).strip() == "" or str(val).strip().lower() == "nan":
                        return ""
                    try:
                        f = float(val)
                        return str(int(f)) if f.is_integer() else str(val).strip()
                    except:
                        return str(val).strip()

                df_veiculo['ID_Exibicao'] = df_veiculo[col_id_real].apply(formata_id)
            else:
                df_veiculo['ID_Exibicao'] = ""

            if col_ben_real:
                df_veiculo['Beneficiário_Exibicao'] = df_veiculo[col_ben_real].fillna("").astype(str).str.strip()
            else:
                df_veiculo['Beneficiário_Exibicao'] = ""

            df_veiculo['Vencimento'] = df_veiculo['Vencimento'].dt.strftime('%d/%m/%Y')
            df_veiculo['Valor_Formatado'] = df_veiculo['V_Num'].apply(m_fmt)

            def formata_litros_inteligente(valor):
                try:
                    val_float = float(valor)
                    if pd.isna(val_float) or val_float == 0:
                        return ""
                    if val_float.is_integer():
                        return f"{int(val_float)} L"
                    return f"{val_float:.2f} L".replace('.', ',')
                except:
                    return str(valor)

            if 'Litros' in df_veiculo.columns:
                df_veiculo['Litros_Exibicao'] = df_veiculo['Litros'].apply(formata_litros_inteligente)
            else:
                df_veiculo['Litros_Exibicao'] = ""

            colunas_exibir = [
                'ID_Exibicao',
                'Vencimento',
                'Categoria',
                'Beneficiário_Exibicao',
                'Descrição',
                'Valor_Formatado',
                'Km',
                'Km_Rodados',
                'Litros_Exibicao',
                'Km/L',
                'Preço/Litro',
                'Banco'
            ]
            colunas_exibir_disponiveis = [col for col in colunas_exibir if col in df_veiculo.columns]
            
            df_exibicao = df_veiculo[colunas_exibir_disponiveis].copy()

            renomear_cols = {}
            if 'ID_Exibicao' in df_exibicao.columns:
                renomear_cols['ID_Exibicao'] = 'ID'
            if 'Beneficiário_Exibicao' in df_exibicao.columns:
                renomear_cols['Beneficiário_Exibicao'] = 'Beneficiário'
            if renomear_cols:
                df_exibicao = df_exibicao.rename(columns=renomear_cols)

            formatos_tabela = {
                'Km': "{:,.0f} km",
                'Km_Rodados': "{:,.0f} km",
                'Km/L': "{:.2f} Km/L",
                'Preço/Litro': "R$ {:.2f}"
            }

            if not df_exibicao.empty:
                st.dataframe(df_exibicao.style.format(formatos_tabela, na_rep="-"), use_container_width=True, hide_index=True)
            else:
                st.info("Nenhum lançamento encontrado com esses filtros.")
        else:
            st.info("Nenhum lançamento de veículo encontrado na base.") 
            

elif "📄" in aba:
    st.title("📄 Relatório WhatsApp")
    
    # Trava a data de início no primeiro dia do mês atual
    primeiro_dia_mes = hoje_br.replace(day=1)
    
    c1, c2 = st.columns(2)
    d_ini = c1.date_input("Início", primeiro_dia_mes, format="DD/MM/YYYY", key="zap_d1")
    d_fim = c2.date_input("Fim", hoje_br, format="DD/MM/YYYY", key="zap_d2")
    
    saldos_txt = ""
    
    # Subtotais separados por Moeda
    sub_contas_invest_brl = 0.0
    sub_contas_invest_usd = 0.0
    sub_contas_invest_eur = 0.0
    
    sub_cartoes_brl = 0.0
    sub_vr_brl = 0.0
    sub_bens_veiculos_brl = 0.0
    sub_bens_veiculos_usd = 0.0
    sub_bens_veiculos_eur = 0.0
    
    # Funções de formatação de moeda
    def m_fmt_usd(n): return f"U$ {n:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')
    def m_fmt_eur(n): return f"€ {n:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')

    # 1. LOOP PELOS BANCOS E ATIVOS
    # 1. LOOP PELOS BANCOS E ATIVOS
    for b in sorted(bancos_disponiveis):
        valor_b = 0.0      
        tipo_c = ""
        moeda_b = "BRL"  # Padrão Real
        dia_fech_d = 1    
        dia_venc_e = 10   
        
        if not df_bancos_info.empty:
            for _, row in df_bancos_info.iterrows():
                if str(row.iloc[0]).strip().upper() == str(b).strip().upper():
                    try:
                        # Leitura e limpeza segura de valores com Regex
                        import re
                        raw_val = str(row.iloc[1]).strip()
                        clean_val = re.sub(r'[^\d,.-]', '', raw_val)
                        
                        if ',' in clean_val and '.' in clean_val:
                            clean_val = clean_val.replace('.', '').replace(',', '.')
                        elif ',' in clean_val:
                            clean_val = clean_val.replace(',', '.')
                        
                        valor_b = float(clean_val) if clean_val else 0.0
                        
                        tipo_c = str(row.iloc[2]).strip().upper()
                        
                        # Tenta ler a moeda (Coluna F / Índice 5)
                        if len(row) >= 6:
                            m_raw = str(row.iloc[5]).strip().upper()
                            if m_raw in ["USD", "EUR", "BRL"]:
                                moeda_b = m_raw
                        
                        if len(row) >= 4:
                            f_raw = str(row.iloc[3]).replace('R$', '').strip()
                            dia_fech_d = int(float(f_raw)) if f_raw and f_raw != 'nan' else 1
                            
                        if len(row) >= 5:
                            ven_raw = str(row.iloc[4]).replace('R$', '').strip()
                            dia_venc_e = int(float(ven_raw)) if ven_raw and ven_raw != 'nan' else 10
                    except: pass
                    break

        b_up = b.upper()
        
        # --- CARTÕES DE CRÉDITO ---
        if "CARTA" in tipo_c or "CART" in b_up:
            limite_cartao = valor_b
            mask = (df_base['Banco'] == b) & \
                   (df_base['Status'].str.upper() == 'PENDENTE') & \
                   (pd.to_datetime(df_base['Vencimento'], errors='coerce', dayfirst=True).dt.date <= d_fim)

            usado = df_base.loc[mask, 'V_Num'].sum()
            dispo = limite_cartao - usado
            
            # ATENÇÃO: Só soma no subtotal BRL se a moeda do cartão for Real
            if moeda_b == "BRL":
                sub_cartoes_brl += usado
            
            usado_fmt = f"{m_fmt(usado)} 🔴" if usado > 0 else m_fmt(0)
            saldos_txt += f"💳 {b}: Limite: {m_fmt(limite_cartao)} | Usado: {usado_fmt} | Disp: {m_fmt(dispo)} (Venc: {dia_venc_e})\n"
        
        # --- VEÍCULOS E BENS ---
        elif "VEICULO" in tipo_c or "BEM" in tipo_c or "CROSS" in b_up or "LEAD" in b_up or "MOTO" in b_up:
            saldo_bem = valor_b
            if moeda_b == "USD":
                sub_bens_veiculos_usd += saldo_bem
                saldos_txt += f"🚗 {b}: {m_fmt_usd(saldo_bem)}\n"
            elif moeda_b == "EUR":
                sub_bens_veiculos_eur += saldo_bem
                saldos_txt += f"🚗 {b}: {m_fmt_eur(saldo_bem)}\n"
            else:
                sub_bens_veiculos_brl += saldo_bem
                saldos_txt += f"🚗 {b}: {m_fmt(saldo_bem)}\n"

        # --- CONTAS CORRENTES E INVESTIMENTOS ---
        else:
            saldo_inicial = valor_b
            mov_paga = df_base[(df_base['Banco'] == b) & (df_base['Status'].str.upper() == 'PAGO')]
            rec_b = mov_paga[mov_paga['Tipo'].str.upper().str.contains('RECEITA|REND', na=False)]['V_Num'].sum()
            des_b = mov_paga[mov_paga['Tipo'].str.upper() == 'DESPESA']['V_Num'].sum()
            s_final = saldo_inicial + rec_b - des_b
            
            icone = "💰" if "INVEST" in tipo_c else "🏦"
            if moeda_b == "USD":
                sub_contas_invest_usd += s_final
                saldos_txt += f"{icone} {b}: {m_fmt_usd(s_final)}\n"
            elif moeda_b == "EUR":
                sub_contas_invest_eur += s_final
                saldos_txt += f"{icone} {b}: {m_fmt_eur(s_final)}\n"
            else:
                sub_contas_invest_brl += s_final
                saldos_txt += f"{icone} {b}: {m_fmt(s_final)}\n"

    # Patrimônios Totais Separados por Moeda
    patrimonio_brl = sub_contas_invest_brl + sub_vr_brl + sub_bens_veiculos_brl - sub_cartoes_brl
    patrimonio_usd = sub_contas_invest_usd + sub_bens_veiculos_usd
    patrimonio_eur = sub_contas_invest_eur + sub_bens_veiculos_eur

    # Identifica quais bancos são estrangeiros para isolar dos cálculos em Reais
    bancos_estrangeiros_zap = []
    if not df_bancos_info.empty:
        for _, row_b in df_bancos_info.iterrows():
            if len(row_b) >= 6:
                m_val = str(row_b.iloc[5]).strip().upper()
                if m_val in ["USD", "EUR"]:
                    bancos_estrangeiros_zap.append(str(row_b.iloc[0]).strip())

# 2. RESUMO DO PERÍODO ORIGINAL (Excluindo Bancos Estrangeiros)
    df_base['DT_ONLY'] = pd.to_datetime(df_base['DT']).dt.date
    df_per = df_base[(df_base['DT_ONLY'] >= d_ini) & (df_base['DT_ONLY'] <= d_fim)].copy()

    # Remove transações de bancos estrangeiros do resumo em Reais
    if bancos_estrangeiros_zap:
        df_per = df_per[~df_per['Banco'].isin(bancos_estrangeiros_zap)]

    if not df_per.empty:
        df_per['T_UP'] = df_per['Tipo'].astype(str).str.upper().str.strip()
        df_per['C_UP'] = df_per['Categoria'].astype(str).str.upper().str.strip()
        
        mask_rend = (df_per['T_UP'].str.contains('REND', na=False)) | (df_per['C_UP'].str.contains('REND', na=False))
        rend_v = df_per[mask_rend & (df_per['Status'] == 'Pago')]['V_Num'].sum()
        
        filtro_transf = df_per['C_UP'].isin(['TRANSFERÊNCIA', 'TRANSFERENCIA'])
        
        rec_v = df_per[(df_per['T_UP'] == 'RECEITA') & (df_per['Status'] == 'Pago') & (~filtro_transf)]['V_Num'].sum()
        des_v = df_per[(df_per['T_UP'] == 'DESPESA') & (df_per['Status'] == 'Pago') & (~filtro_transf)]['V_Num'].sum()
        sobra = rec_v - des_v

        val_pendente = df_per[(df_per['T_UP'] == 'DESPESA') & (df_per['Status'].str.upper() == 'PENDENTE') & (~filtro_transf)]['V_Num'].sum()
    else:
        rec_v = des_v = rend_v = sobra = val_pendente = 0.0

    # 3. MONTAGEM DO TEXTO DO RELATÓRIO
     # 3. MONTAGEM DO TEXTO DO RELATÓRIO
    # Calculando separadamente o que é a pagar e o que é a receber para o relatório
    if not df_per.empty:
        pagar_pendente = df_per[(df_per['Status'].str.upper() == 'PENDENTE') & (df_per['T_UP'] == 'DESPESA')]['V_Num'].sum()
        receber_pendente = df_per[(df_per['Status'].str.upper() == 'PENDENTE') & (df_per['T_UP'] == 'RECEITA')]['V_Num'].sum()
    else:
        pagar_pendente = receber_pendente = 0.0

    relat = f"RELATÓRIO WILSON & FABIANA\n"
    relat += f"Período: {d_ini.strftime('%d/%m/%Y')} a {d_fim.strftime('%d/%m/%Y')}\n"
    relat += f"========================================\n"
    relat += f"REC: {m_fmt(rec_v)} | REND: {m_fmt(rend_v)} (Info)\n"
    relat += f"DES: {m_fmt(des_v)} | SOBRA: {m_fmt(sobra)}\n"
    relat += f"🔴 A Pagar: {m_fmt(abs(pagar_pendente))}\n"
    relat += f"🟢 A Receber: {m_fmt(receber_pendente)}\n"
    relat += f"========================================\n\n"
    relat += f"SALDOS E CONTAS:\n{saldos_txt}\n"
    relat += f"----------------------------------------\n"
    relat += f"📊 Subtotal Contas & Invest. (BRL): {m_fmt(sub_contas_invest_brl)}\n"
    if sub_contas_invest_usd > 0: relat += f"📊 Subtotal Contas & Invest. (USD): {m_fmt_usd(sub_contas_invest_usd)}\n"
    if sub_contas_invest_eur > 0: relat += f"📊 Subtotal Contas & Invest. (EUR): {m_fmt_eur(sub_contas_invest_eur)}\n"
    relat += f"💳 Subtotal Cartões Usados: {m_fmt(sub_cartoes_brl)}\n"
    relat += f"🚗 Subtotal T-Cross + Moto Lead (BRL): {m_fmt(sub_bens_veiculos_brl)}\n"
    if sub_bens_veiculos_usd > 0: relat += f"🚗 Subtotal Bens (USD): {m_fmt_usd(sub_bens_veiculos_usd)}\n"
    if sub_bens_veiculos_eur > 0: relat += f"🚗 Subtotal Bens (EUR): {m_fmt_eur(sub_bens_veiculos_eur)}\n"
    relat += f"========================================\n"
    relat += f"💎 PATRIMÔNIO TOTAL:\n"
    relat += f"🇧🇷 Real: {m_fmt(patrimonio_brl)}\n"
    if patrimonio_usd > 0: relat += f"🇺🇸 Dólar: {m_fmt_usd(patrimonio_usd)}\n"
    if patrimonio_eur > 0: relat += f"🇪🇺 Euro: {m_fmt_eur(patrimonio_eur)}"
    
    st.text_area("Copiar Relatório para o WhatsApp", relat, height=380)

    # ==========================================
    # BOTÃO PARA ABRIR O WHATSAPP COM O TEXTO
    # ==========================================
    import urllib.parse
    import streamlit.components.v1 as components

    # Codifica o texto do relatório para a URL do WhatsApp funcionar perfeitamente com quebras de linha e acentos
    relat_encoded = urllib.parse.quote(relat)
    
    html_botao_whatsapp = f"""
    <div style="margin-top: 10px; margin-bottom: 20px;">
        <a href="https://api.whatsapp.com/send?text={relat_encoded}" target="_blank" style="
            display: block;
            background-color: #25D366;
            color: white;
            padding: 12px 20px;
            border: none;
            border-radius: 5px;
            font-size: 16px;
            font-weight: bold;
            text-align: center;
            text-decoration: none;
            cursor: pointer;
            box-shadow: 0 2px 4px rgba(0,0,0,0.2);">
            💬 Enviar Relatório no WhatsApp
        </a>
    </div>
    """
    components.html(html_botao_whatsapp, height=60)


    
    # ==========================================
    # 4. NOVA SEÇÃO: BUSCA E ENVIO DE LANÇAMENTO ESPECÍFICO
    # ==========================================
    st.markdown("---")
    st.subheader("🔍 Buscar Lançamento Específico para Enviar no WhatsApp")

    # Sistema de controle de versão/reset para os filtros (evita o erro do Streamlit)
    if "reset_busca" not in st.session_state:
        st.session_state["reset_busca"] = 0

    col_b1, col_b2, col_b3 = st.columns(3)
    
    # Usamos o contador no sufixo da key para forçar o reset limpo dos inputs
    r_id = st.session_state["reset_busca"]
    
    bs_ini = col_b1.date_input("Início (Busca)", primeiro_dia_mes, format="DD/MM/YYYY", key=f"bus_d1_{r_id}")
    bs_fim = col_b2.date_input("Fim (Busca)", hoje_br, format="DD/MM/YYYY", key=f"bus_d2_{r_id}")
    
    # Coleta lista de beneficiários únicos
    beneficiarios_busca = ["Todos"]
    if 'Beneficiário' in df_base.columns:
        beneficiarios_busca += sorted([b for b in df_base['Beneficiário'].dropna().astype(str).str.strip().unique() if b and b != 'N/D'])
    elif 'Beneficiario' in df_base.columns:
        beneficiarios_busca += sorted([b for b in df_base['Beneficiario'].dropna().astype(str).str.strip().unique() if b and b != 'N/D'])
    
    sel_beneficiario = col_b3.selectbox("Filtrar Beneficiário", beneficiarios_busca, key=f"bus_benef_{r_id}")

    # Lista de categorias padrão
    lista_cat_busca = ["Todas", "Mercado", "Aluguel", "Luz/Água", "Assinatura", "Rendimento", "Aplicação", 
                       "Vale Alimentação", "Restaurante", "Celular", "Anuidade", "Seguro", "Internet", 
                       "Vestuário", "Salário", "Reembolso", "Moradia", "Saúde", "Taxas", "Depósito", 
                       "Plano Assistencial", "Transporte", "Previdência", "Outros", "Pet: Milo", 
                       "Pet: Bolt", "Milo & Bolt", "Veículo", "Combustível", "Manutenção", "Transferência"]
    
    sel_categoria = st.selectbox("Filtrar Categoria", lista_cat_busca, key=f"bus_cat_{r_id}")

    # Botão para limpar a busca, sumir com o card e resetar os filtros
    st.write("")
    if st.button("🔄 Limpar Busca e Filtros", key="btn_limpar_busca"):
        st.session_state["reset_busca"] += 1  # Incrementa o ID para recriar os widgets limpos
        st.rerun()

    # Filtra o dataframe com base nos critérios escolhidos
    df_busca_lanc = df_base[(df_base['DT_ONLY'] >= bs_ini) & (df_base['DT_ONLY'] <= bs_fim)].copy()

    if sel_beneficiario != "Todos":
        if 'Beneficiário' in df_busca_lanc.columns:
            df_busca_lanc = df_busca_lanc[df_busca_lanc['Beneficiário'].astype(str).str.strip() == sel_beneficiario]
        elif 'Beneficiario' in df_busca_lanc.columns:
            df_busca_lanc = df_busca_lanc[df_busca_lanc['Beneficiario'].astype(str).str.strip() == sel_beneficiario]

    if sel_categoria != "Todas":
        df_busca_lanc = df_busca_lanc[df_busca_lanc['Categoria'].astype(str).str.strip() == sel_categoria]

    if not df_busca_lanc.empty:
        # Monta um dicionário para o selectbox com os detalhes do lançamento
        lista_lanc_encontrar = {}
        for _, r in df_busca_lanc.iloc[::-1].iterrows():
            benef = r.get('Beneficiário', r.get('Beneficiario', 'N/D'))
            cat = r.get('Categoria', 'N/D')
            tipo = r.get('Tipo', 'N/D')
            label_lanc = f"ID {r['ID']} | {r['Vencimento']} | {r['Descrição']} | Benef: {benef} | Cat: {cat} ({tipo}) | R$ {r['Valor']}"
            lista_lanc_encontrar[label_lanc] = r

        st.write("")
        opcoes_select = ["Selecione um lançamento..."] + list(lista_lanc_encontrar.keys())
        escolha_lanc = st.selectbox("Selecione o Lançamento para Enviar:", opcoes_select, key=f"select_lanc_especifico_{r_id}")

        if escolha_lanc and escolha_lanc != "Selecione um lançamento...":
            item_esp = lista_lanc_encontrar[escolha_lanc]
            
            # Monta o card formatado específico do lançamento
            benef_esp = item_esp.get('Beneficiário', item_esp.get('Beneficiario', 'N/D'))
            card_lanc = f"📌 *LANÇAMENTO - WILSON & FABIANA*\n"
            card_lanc += f"========================================\n"
            card_lanc += f"📝 *Descrição:* {item_esp['Descrição']}\n"
            card_lanc += f"💰 *Valor:* R$ {item_esp['Valor']}\n"
            card_lanc += f"📅 *Vencimento:* {item_esp['Vencimento']}\n"
            card_lanc += f"🏦 *Banco:* {item_esp['Banco']}\n"
            card_lanc += f"🏷️ *Categoria:* {item_esp.get('Categoria', 'N/D')}\n"
            card_lanc += f"👤 *Beneficiário:* {benef_esp}\n"
            card_lanc += f"📋 *Tipo:* {item_esp.get('Tipo', 'N/D')} | *Status:* {item_esp['Status']}\n"
            card_lanc += f"========================================\n"

            st.write("") 
            st.text_area("Card do Lançamento para Copiar", card_lanc, height=200, key=f"txt_card_esp_{r_id}")

            link_zap_lanc = f"https://wa.me/?text={urllib.parse.quote(card_lanc)}"
            st.markdown(f'[📲 Enviar este Lançamento para o WhatsApp]({link_zap_lanc})', unsafe_allow_html=True)
    else:
        st.write("")
        st.info("Nenhum lançamento encontrado com os filtros selecionados no período.")
      


if aba == "📋 Relatório PDF":
    st.markdown("### 📋 Emissão de Relatório Financeiro")

    # -------------------------------------------------------------------------
    # 1. FILTROS DA TELA (Com chaves exclusivas e espaçamentos blindados)
    # -------------------------------------------------------------------------
    col_rel1, col_rel2 = st.columns(2)
    with col_rel1:
        opcoes_banco_rel = ["Todos"] + list(bancos_disponiveis)
        banco_relatorio = st.selectbox("Filtrar Banco:", opcoes_banco_rel, key="sb_rel_banco")
        
    with col_rel2:
        # Espaço dedicado para baixar um pouquinho a legenda e o seletor de Período
        st.markdown("<div style='height: 2px;'></div>", unsafe_allow_html=True)
        
        hoje_atual = datetime.now()
        primeiro_dia_mes = hoje_atual.replace(day=1)
        if hoje_atual.month == 12:
            ultimo_dia_mes = hoje_atual.replace(year=hoje_atual.year + 1, month=1, day=1) - timedelta(days=1)
        else:
            ultimo_dia_mes = hoje_atual.replace(month=hoje_atual.month + 1, day=1) - timedelta(days=1)

        periodo_pdf = st.date_input("Período do Relatório:", [primeiro_dia_mes, ultimo_dia_mes], format="DD/MM/YYYY", key="dt_rel_periodo")

    # Respiro seguro entre a linha 1 e a linha 2
    st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)

    col_rel3, col_rel4, col_rel5 = st.columns(3)
    with col_rel3:
            busca_desc = st.text_input("🔍 Pesquisar por Descrição:", "", key="txt_rel_desc").strip()
            
    with col_rel4:
        # Puxa os beneficiários únicos da coluna correspondente para formar a lista
        beneficiarios_unicos = []
        df_temp = df_base if 'df_base' in locals() else df_report
        
        col_ben = next((c for c in df_temp.columns if 'BENEFICIÁRIO' in c.upper() or 'BENEFICIARIO' in c.upper()), None)
        if col_ben and not df_temp.empty:
            nomes_brutos = df_temp[col_ben].dropna().astype(str)
            unicos_dict = {}
            for n in nomes_brutos:
                n_limpo = n.strip()
                if n_limpo and n_limpo.lower() != 'nan':
                    chave = n_limpo.lower()
                    if chave not in unicos_dict:
                        unicos_dict[chave] = n_limpo
            beneficiarios_unicos = sorted(list(unicos_dict.values()))

        opcoes_benef = ["Todos"] + beneficiarios_unicos
        
        busca_benef_select = st.selectbox("👤 Filtrar Beneficiário:", options=opcoes_benef, key="sb_beneficiario_rel")
        busca_benef = "" if busca_benef_select == "Todos" else busca_benef_select
        
    with col_rel5:
            # Espaço dedicado empurrando a legenda do Status para baixo
            st.markdown("<div style='height: 2px;'></div>", unsafe_allow_html=True)
            busca_status = st.selectbox("📌 Filtrar Status:", ["Todos", "Pago", "Pendente"], key="sb_rel_status")

    # Respiro seguro antes dos filtros de Categoria e Tipo da última linha
    st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)

    col_rel6, col_rel7 = st.columns(2)
    with col_rel6:
        categorias_disponiveis = sorted(df_base['Categoria'].dropna().unique()) if 'Categoria' in df_base.columns else []
        opcoes_cat_rel = ["Todas"] + list(categorias_disponiveis)
        busca_categoria = st.selectbox("📂 Filtrar Categoria:", opcoes_cat_rel, key="sb_rel_categoria")

    with col_rel7:
        # Espaço dedicado empurrando a legenda do Tipo para baixo
        st.markdown("<div style='height: 2px;'></div>", unsafe_allow_html=True)
        if 'Tipo' in df_base.columns:
            tipos_brutos = df_base['Tipo'].dropna().unique()
            tipos_disponiveis = sorted([t for t in tipos_brutos if 'TRANSFERÊNCIA' not in str(t).upper() and 'TRANSFERENCIA' not in str(t).upper()])
        else:
            tipos_disponiveis = []
        opcoes_tipo_rel = ["Todos"] + list(tipos_disponiveis)
        busca_tipo = st.selectbox("🏷️ Filtrar Tipo:", opcoes_tipo_rel, key="sb_rel_tipo")
        st.markdown("---")

    
   # Botão para processar e gerar o documento / visualizar
    if st.button("📄 Gerar PDF", key="btn_gerar_pdf"):
        try:
            if isinstance(periodo_pdf, (list, tuple)):
                if len(periodo_pdf) == 2:
                    b_ini, b_fim = periodo_pdf[0], periodo_pdf[1]
                else:
                    b_ini = b_fim = periodo_pdf[0]
            else:
                b_ini = b_fim = periodo_pdf

            # 🛡️ Função auxiliar para limpar setinhas/emojis e evitar erro de encoding no PDF
            def limpar_texto_para_pdf(texto):
                if not isinstance(texto, str):
                    texto = str(texto)
                texto = texto.replace('➔', '->').replace('•', '-')
                return texto.encode('latin-1', 'ignore').decode('latin-1')

            # ========================================================
            # INICIALIZAÇÃO DO PDF
            # ========================================================
            from fpdf import FPDF
            pdf = FPDF(orientation='P', unit='mm', format='A4')
            pdf.set_margins(left=8, top=10, right=8)
            pdf.add_page()

            # ========================================================
            # CAPTURA E FILTRAGEM COMPLETA DOS DADOS (PDF)
            # ========================================================
            df_report = df_base.copy()

            col_banco_df = next((c for c in df_report.columns if c.upper() in ['BANCO', 'CONTA']), None)
            col_data_df = next((c for c in df_report.columns if c.upper() in ['VENCIMENTO', 'DATA', 'DT']), None)
            col_desc_df = next((c for c in df_report.columns if c.upper() in ['DESCRIÇÃO', 'DESCRICAO', 'NOTA']), None)
            col_status_df = next((c for c in df_report.columns if c.upper() in ['STATUS']), None)
            col_compra_df = next((c for c in df_report.columns if c.upper() in ['COMPRA', 'DATA COMPRA', 'DT COMPRA']), None)

            banco_nome = "Todos os Bancos"
            if banco_relatorio != "Todos" and col_banco_df:
                banco_nome = banco_relatorio

            eh_cartao_geral = "CARTAO" in str(banco_nome).upper() or "CARTÃO" in str(banco_nome).upper()

            if eh_cartao_geral and col_data_df:
                col_filtro_ativo = col_data_df
            else:
                col_filtro_ativo = col_data_df if col_data_df else df_report.columns[0]

            df_report['DT_FILTRO'] = pd.to_datetime(df_report[col_filtro_ativo], format="%d/%m/%Y", errors='coerce')

            t_ini = pd.to_datetime(b_ini)
            t_fim = pd.to_datetime(b_fim)

            # Aplica os filtros
            df_report = df_report[(df_report['DT_FILTRO'] >= t_ini) & (df_report['DT_FILTRO'] <= t_fim)]

            if banco_relatorio != "Todos" and col_banco_df:
                df_report = df_report[df_report[col_banco_df].str.upper().str.strip() == str(banco_nome).upper()]

            if busca_desc and col_desc_df:
                df_report = df_report[df_report[col_desc_df].astype(str).str.contains(busca_desc, case=False, na=False)]

            if busca_benef:
                col_benef_nome = df_report.columns[9]  # Coluna J
                df_report = df_report[df_report[col_benef_nome].astype(str).str.contains(busca_benef, case=False, na=False)]

            if busca_status != "Todos" and col_status_df:
                df_report = df_report[df_report[col_status_df].str.upper().str.strip() == str(busca_status).upper()]

            # Filtro de Categoria
            if busca_categoria != "Todas" and 'Categoria' in df_report.columns:
                df_report = df_report[df_report['Categoria'].str.upper().str.strip() == str(busca_categoria).upper()]

            # Aplica Tipo no PDF
            if 'busca_tipo' in locals() and busca_tipo != "Todos" and 'Tipo' in df_report.columns:
                df_report = df_report[df_report['Tipo'].str.upper().str.strip() == str(busca_tipo).upper()]

            # BLINDAGEM INTELIGENTE DO PDF: Só oculta transferências se Categoria E Tipo estiverem em "Todos"
            modo_geral_pdf = (
                busca_categoria == "Todos" and 
                (not 'busca_tipo' in locals() or busca_tipo == "Todos")
            )
            if modo_geral_pdf and 'Categoria' in df_report.columns:
                df_report = df_report[~df_report['Categoria'].str.upper().str.contains("TRANSFERÊNCIA|TRANSFERENCIA", na=False)]

            # ========================================================
            # ORDENAÇÃO INTELIGENTE
            # ========================================================
            if banco_relatorio == "Todos":
                def pega_data_ordenacao(row):
                    b_linha = str(row.get(col_banco_df, '')).upper()
                    if ("CARTAO" in b_linha or "CARTÃO" in b_linha) and col_compra_df:
                        return row.get(col_compra_df, row.get(col_data_df))
                    else:
                        return row.get(col_data_df)
                
                df_report['DT_ORDEM_TEMP'] = df_report.apply(pega_data_ordenacao, axis=1)
                df_report['DT_ORDEM'] = pd.to_datetime(df_report['DT_ORDEM_TEMP'], format="%d/%m/%Y", errors='coerce')
            else:
                if eh_cartao_geral and col_compra_df:
                    df_report['DT_ORDEM'] = pd.to_datetime(df_report[col_compra_df], format="%d/%m/%Y", errors='coerce')
                else:
                    df_report['DT_ORDEM'] = pd.to_datetime(df_report[col_filtro_ativo], format="%d/%m/%Y", errors='coerce')

            df_report = df_report.sort_values(by='DT_ORDEM')

            # ========================================================
            # 3. BUSCA DO SALDO DE ABERTURA - REGRA INTELIGENTE
            # ========================================================
            base_inicial = 0.0
            
            eh_relatorio_de_banco_especifico = (banco_relatorio != "Todos" and banco_relatorio != "" and banco_relatorio is not None)

            if eh_relatorio_de_banco_especifico:
                try:
                    saldo_sistema_abril = 0.0
                    try:
                        ws_bancos = sh.worksheet("Bancos")
                        dados_bancos = ws_bancos.get_all_values()
                        df_bancos_cad = pd.DataFrame(dados_bancos[1:], columns=dados_bancos[0])
                        
                        col_banco_cad = [c for c in df_bancos_cad.columns if 'BANCO' in c.upper()][0]
                        col_saldo_cad = [c for c in df_bancos_cad.columns if 'SALDO' in c.upper()][0]
                        
                        linha_banco = df_bancos_cad[df_bancos_cad[col_banco_cad].str.upper().str.strip() == banco_nome.upper()]
                        if not linha_banco.empty:
                            val_cru = str(linha_banco.iloc[0][col_saldo_cad]).strip()
                            import re
                            val_limpo = re.sub(r'[^\d.,-]', '', val_cru)
                            if '.' in val_limpo and ',' in val_limpo:
                                val_limpo = val_limpo.replace('.', '').replace(',', '.')
                            elif ',' in val_limpo:
                                val_limpo = val_limpo.replace(',', '.')
                            saldo_sistema_abril = float(val_limpo)
                    except:
                        saldo_sistema_abril = 0.0

                    df_historico = df_base.copy()
                    col_data_h = next((c for c in df_historico.columns if c.upper() in ['VENCIMENTO', 'DATA', 'DT']), None)
                    col_banco_h = next((c for c in df_historico.columns if c.upper() in ['BANCO', 'CONTA']), None)
                    
                    if col_data_h:
                        df_historico['DT_HIST'] = pd.to_datetime(df_historico[col_data_h], format="%d/%m/%Y", errors='coerce')
                    else:
                        df_historico['DT_HIST'] = pd.to_datetime(df_historico.index, errors='coerce')
                    
                    if col_banco_h:
                        df_historico = df_historico[df_historico[col_banco_h].str.upper().str.strip() == str(banco_nome).upper()]
                    
                    if eh_cartao_geral:
                        t_ini_mes_ant = (t_ini - pd.DateOffset(months=1)).replace(day=1)
                        t_fim_mes_ant = t_ini - pd.Timedelta(days=1)
                        df_antes_do_periodo = df_historico[(df_historico['DT_HIST'] >= t_ini_mes_ant) & (df_historico['DT_HIST'] <= t_fim_mes_ant)]
                    else:
                        df_antes_do_periodo = df_historico[df_historico['DT_HIST'] < t_ini]
                    
                    saldo_acumulado_passado = 0.0
                    for _, r_pass in df_antes_do_periodo.iterrows():
                        val_p_cru = r_pass.get('V_Num', r_pass.get('Valor', 0))
                        
                        if isinstance(val_p_cru, str):
                            import re
                            val_p_limpo = re.sub(r'[^\d.,-]', '', val_p_cru).strip()
                            if '.' in val_p_limpo and ',' in val_p_limpo:
                                val_p_limpo = val_p_limpo.replace('.', '').replace(',', '.')
                            elif ',' in val_p_limpo:
                                val_p_limpo = val_p_limpo.replace(',', '.')
                            val_p = pd.to_numeric(val_p_limpo, errors='coerce')
                        else:
                            val_p = pd.to_numeric(val_p_cru, errors='coerce')
                            
                        if pd.isna(val_p): val_p = 0.0
                        
                        tipo_p = str(r_pass.get('Tipo', '')).upper().strip()
                        if "DESPESA" in tipo_p or "GASTO" in tipo_p:
                            saldo_acumulado_passado -= val_p
                        else:
                            saldo_acumulado_passado += val_p
                    
                    if eh_cartao_geral:
                        base_inicial = saldo_acumulado_passado
                    else:
                        base_inicial = saldo_sistema_abril + saldo_acumulado_passado
                except:
                    base_inicial = 0.0
            else:
                base_inicial = 0.0

            saldo_anterior = base_inicial

            # ========================================================
            # 4. CÁLCULO DOS LANÇAMENTOS E SALDO ACUMULADO
            # ========================================================
            corrente = saldo_anterior 
            saldos_lista = []

            for _, r in df_report.iterrows():
                val = pd.to_numeric(r.get('V_Num', r.get('Valor', 0)), errors='coerce')
                if pd.isna(val): val = 0
                
                tipo_check = str(r.get('Tipo', '')).upper().strip()
                if "DESPESA" in tipo_check or "GASTO" in tipo_check:
                    corrente -= val
                else:
                    corrente += val
                saldos_lista.append(corrente)
            
            df_report['Saldo_Acum'] = saldos_lista

            # ========================================================
            # 5. MONTAGEM DO CABEÇALHO DO PDF
            # ========================================================
            pdf.set_font("Arial", 'B', 12)
            pdf.cell(200, 10, txt="RELATORIO DE LANCAMENTOS - FINANCASPRO", ln=1, align="C")
            
            val_benef = str(locals().get('busca_benef', 'Todos')).strip()
            if val_benef and val_benef.upper() != "TODOS" and val_benef != "---":
                pdf.set_font("Arial", 'B', 10)
                pdf.cell(200, 6, txt=limpar_texto_para_pdf(f"BENEFICIARIO: {val_benef.upper()}"), ln=1, align="L")
            
            pdf.ln(2)
            pdf.set_font("Arial", '', 10)
            p_inicio = pd.to_datetime(b_ini).strftime('%d/%m/%Y')
            p_fim = pd.to_datetime(b_fim).strftime('%d/%m/%Y')
            
            pdf.set_font("Arial", 'B', 10)
            pdf.cell(200, 6, txt=limpar_texto_para_pdf(f"BANCO / CARTAO: {str(banco_nome).upper()}"), ln=1, align="L")
        
            if eh_cartao_geral:
                dt_fim_obj = pd.to_datetime(b_fim)
                dia_venc = "20"
                try:
                    for var_name, var_val in list(locals().items()) + list(globals().items()):
                        if isinstance(var_val, pd.DataFrame) and 'Nome do Banco' in var_val.columns and 'Dia de Vencimento' in var_val.columns:
                            banco_busca = str(banco_nome).upper().strip()
                            match = var_val[var_val['Nome do Banco'].astype(str).str.upper().str.strip() == banco_busca]
                            if match.empty:
                                match = var_val[var_val['Nome do Banco'].astype(str).str.upper().str.contains(banco_busca, na=False)]
                            if not match.empty:
                                val_venc = match['Dia de Vencimento'].values[0]
                                if pd.notna(val_venc):
                                    dia_venc = str(int(float(val_venc))).zfill(2)
                                    break
                except Exception:
                    pass

                data_vencimento_fatura = f"{dia_venc}/{dt_fim_obj.strftime('%m/%Y')}"
                pdf.cell(200, 6, txt=f"FATURA COM VENCIMENTO EM: {data_vencimento_fatura}", ln=1, align="L")
            else:
                pdf.cell(200, 6, txt=f"PERIODO DO RELATORIO: {p_inicio} ate {p_fim}", ln=1, align="L")
            
            txt_saldo_ini = f"R$ {saldo_anterior:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')
            pdf.cell(200, 6, txt=f"SALDO ANTERIOR / ABERTURA: {txt_saldo_ini}", ln=1, align="L")
            pdf.ln(5)
            
            # --- TÍTULO DA COLUNA ---
            nome_coluna_data_pdf = "Dt Compra" if eh_cartao_geral else "Dt Venc"

            pdf.set_font("Arial", 'B', 8)
            pdf.cell(18, 7, nome_coluna_data_pdf, 1)
            pdf.cell(14, 7, "Tipo", 1)
            pdf.cell(26, 7, "Categoria", 1)
            pdf.cell(32, 7, "Beneficiario", 1)
            pdf.cell(38, 7, "Descricao", 1)
            pdf.cell(20, 7, "Valor", 1)
            pdf.cell(26, 7, "Saldo Acum.", 1)
            pdf.cell(20, 7, "Status", 1)
            pdf.ln()

            # ========================================================
            # 6. LOOP DE IMPRESSÃO DAS LINHAS NO PDF
            # ========================================================
            if not df_report.empty:
                col_benef_real = df_report.columns[9] if len(df_report.columns) > 9 else 'Beneficiario'
                col_desc_real = next((c for c in df_report.columns if c.upper() in ['DESCRIÇÃO', 'DESCRICAO', 'NOTA']), None)

            pdf.set_font("Arial", '', 8)
            for index, row in df_report.iterrows():
                b_linha_atual = str(row.get(col_banco_df, '')).upper()
                is_cartao_linha = "CARTAO" in b_linha_atual or "CARTÃO" in b_linha_atual
                
                if is_cartao_linha and col_compra_df:
                    data_str = str(row.get(col_compra_df, '---'))
                else:
                    data_str = str(row.get(col_data_df, '---'))
                
                tipo_str = str(row.get('Tipo', '---')).strip()[:6]
                cat_val = limpar_texto_para_pdf(str(row.get('Categoria', 'Geral'))[:14])
                
                desc_base = str(row.get(col_benef_real, row.get('Beneficiario', 'Sem nome'))).strip()
                p_atual = row.get('_parc_atual', 1)
                p_total = row.get('_parc_total', 1)
                
                if int(p_total) > 1:
                    benef_val = limpar_texto_para_pdf(f"{desc_base} {int(p_atual)}/{int(p_total)}"[:16])
                else:
                    benef_val = limpar_texto_para_pdf(desc_base[:16])

                if col_desc_real:
                    desc_val = limpar_texto_para_pdf(str(row.get(col_desc_real, '')).strip()[:20])
                else:
                    desc_val = ""

                valor_val = pd.to_numeric(row.get('V_Num', row.get('Valor', 0)), errors='coerce')
                if pd.isna(valor_val): valor_val = 0.0
                saldo_val = row.get('Saldo_Acum', 0.0)
                status_val = str(row.get('Status', '-'))[:10]
                
                if "DESPESA" in tipo_str.upper() or "GASTO" in tipo_str.upper() or valor_val < 0:
                    texto_valor = f"- R$ {abs(valor_val):,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')
                    cor_valor = (255, 0, 0)
                else:
                    texto_valor = f"R$ {valor_val:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')
                    cor_valor = (0, 0, 0)

                texto_saldo = f"R$ {saldo_val:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')
                cor_saldo = (255, 0, 0) if saldo_val < 0 else (0, 0, 0)

                pdf.cell(18, 6, data_str, 1)
                pdf.cell(14, 6, tipo_str, 1)
                pdf.cell(26, 6, cat_val, 1)
                pdf.cell(32, 6, benef_val, 1)
                pdf.cell(38, 6, desc_val, 1)
                
                pdf.set_text_color(*cor_valor)
                pdf.cell(20, 6, texto_valor, 1)
                
                pdf.set_text_color(*cor_saldo)
                pdf.cell(26, 6, texto_saldo, 1)
                
                pdf.set_text_color(0, 0, 0)
                pdf.cell(20, 6, status_val, 1)
                pdf.ln()

            pdf_output = pdf.output(dest='S')
            if isinstance(pdf_output, str):
                pdf_output = pdf_output.encode('latin-1')
                
            st.download_button(
                label="📥 Baixar PDF",
                data=pdf_output,
                file_name="relatorio_financaspro.pdf",
                mime="application/pdf"
            )
            st.success(f"PDF pronto! Relatório atualizado.")

        except Exception as e:
            st.error(f"Erro ao gerar o PDF: {e}")
   

    # =========================================================================
    # 7. EXIBIÇÃO DA TABELA NA TELA COM OS MESMOS FILTROS (VISUAL LIMPO)
    # =========================================================================
    st.markdown("### 🔍 Lançamentos Filtrados")

    df_tela = df_base.copy()
    
    col_data_df = next((c for c in df_tela.columns if c.upper() in ['VENCIMENTO', 'DATA', 'DT']), None)
    col_banco_df = next((c for c in df_tela.columns if c.upper() in ['BANCO', 'CONTA']), None)
    col_desc_df = next((c for c in df_tela.columns if c.upper() in ['DESCRIÇÃO', 'DESCRICAO', 'NOTA']), None)
    col_status_df = next((c for c in df_tela.columns if c.upper() in ['STATUS']), None)
    col_benef_df = next((c for c in df_tela.columns if c.upper() in ['BENEFICIÁRIO', 'BENEFICIARIO', 'FAVORECIDO']), None)

    # Aplica Data na tela
    if col_data_df:
        df_tela['DT_FILTRO'] = pd.to_datetime(df_tela[col_data_df], format="%d/%m/%Y", errors='coerce')
        if isinstance(periodo_pdf, (list, tuple)) and len(periodo_pdf) == 2:
            df_tela = df_tela[
                (df_tela['DT_FILTRO'] >= pd.to_datetime(periodo_pdf[0])) & 
                (df_tela['DT_FILTRO'] <= pd.to_datetime(periodo_pdf[1]))
            ]

    # Aplica Banco na tela
    if banco_relatorio != "Todos" and col_banco_df:
        df_tela = df_tela[df_tela[col_banco_df].astype(str).str.upper().str.strip() == str(banco_relatorio).upper().strip()]

    # Aplica Descrição na tela
    if busca_desc and col_desc_df:
        df_tela = df_tela[df_tela[col_desc_df].astype(str).str.contains(busca_desc, case=False, na=False)]

    # Aplica Beneficiário na tela (busca segura pelo nome da coluna)
    if busca_benef and col_benef_df:
        df_tela = df_tela[df_tela[col_benef_df].astype(str).str.contains(busca_benef, case=False, na=False)]

    # Aplica Status na tela
    if busca_status != "Todos" and col_status_df:
        df_tela = df_tela[df_tela[col_status_df].astype(str).str.upper().str.strip() == str(busca_status).upper().strip()]

    # Aplica Categoria na tela
    if 'busca_categoria' in locals() and busca_categoria != "Todas" and 'Categoria' in df_tela.columns:
        df_tela = df_tela[df_tela['Categoria'].astype(str).str.upper().str.strip() == str(busca_categoria).upper().strip()]

    # Aplica Tipo na tela
    if 'busca_tipo' in locals() and busca_tipo != "Todos" and 'Tipo' in df_tela.columns:
        df_tela = df_tela[df_tela['Tipo'].astype(str).str.upper().str.strip() == str(busca_tipo).upper().strip()]

    # BLINDAGEM INTELIGENTE DA TELA: Só oculta transferências se Categoria E Tipo estiverem em "Todos"
    modo_geral_tela = (
        ('busca_categoria' in locals() and busca_categoria == "Todos") and 
        ('busca_tipo' in locals() and busca_tipo == "Todos")
    )
    if modo_geral_tela and 'Categoria' in df_tela.columns:
        df_tela = df_tela[~df_tela['Categoria'].astype(str).str.upper().str.contains("TRANSFERÊNCIA|TRANSFERENCIA", na=False)]

    # --- PADRONIZAÇÃO DE BENEFICIÁRIO, ORDENAÇÃO E COLUNAS (PADRÃO LANÇAMENTOS DO MÊS) ---
    col_ben_pad = next(
        (c for c in ['Beneficiário', 'Beneficiario', 'Favorecido', 'BENEFICIÁRIO', 'BENEFICIARIO', 'FAVORECIDO'] if c in df_tela.columns),
        None
    )
    if col_ben_pad:
        df_tela['Beneficiário_Padrao'] = df_tela[col_ben_pad].fillna('').astype(str).str.strip()
    else:
        df_tela['Beneficiário_Padrao'] = ''

    cols_ord = []
    asc_ord = []
    cols_temp = []

    if 'Vencimento' in df_tela.columns:
        df_tela['_DT_ORD'] = pd.to_datetime(df_tela['Vencimento'], format='%d/%m/%Y', errors='coerce')
        cols_ord.append('_DT_ORD')
        asc_ord.append(True)
        cols_temp.append('_DT_ORD')

    if 'ID' in df_tela.columns:
        df_tela['_ID_ORD'] = pd.to_numeric(df_tela['ID'], errors='coerce')
        cols_ord.append('_ID_ORD')
        asc_ord.append(True)
        cols_temp.append('_ID_ORD')

    if cols_ord:
        df_tela = df_tela.sort_values(by=cols_ord, ascending=asc_ord, na_position='last')
        df_tela = df_tela.drop(columns=cols_temp)

    ordem_oficial = [
        'ID', 'Vencimento', 'Beneficiário_Padrao', 'Descrição',
        'Valor', 'Categoria', 'Banco', 'Status', 'Tipo'
    ]
    cols_existentes = [c for c in ordem_oficial if c in df_tela.columns]
    df_tela_limpo = df_tela[cols_existentes].rename(columns={'Beneficiário_Padrao': 'Beneficiário'})

    # Exibe os dados e os totais logo abaixo
    if not df_tela_limpo.empty:
        st.dataframe(
            df_tela_limpo,
            use_container_width=True,
            hide_index=True,
            column_config={
                "ID": st.column_config.NumberColumn("ID", width=55),
                "Vencimento": st.column_config.TextColumn("Vencimento", width=85),
                "Beneficiário": st.column_config.TextColumn("Beneficiário", width="medium"),
                "Descrição": st.column_config.TextColumn("Descrição", width=180),
                "Valor": st.column_config.TextColumn("Valor", width="small"),
                "Categoria": st.column_config.TextColumn("Categoria", width="medium"),
                "Banco": st.column_config.TextColumn("Banco", width="small"),
                "Status": st.column_config.TextColumn("Status", width="small"),
                "Tipo": st.column_config.TextColumn("Tipo", width="small"),
            }
        )
        
        # --- CÁLCULO IDÊNTICO AO PDF PARA O SALDO ANTERIOR / ABERTURA ---
        saldo_anterior = 0.0
        eh_relatorio_de_banco_especifico = (banco_relatorio != "Todos" and banco_relatorio != "" and banco_relatorio is not None)
        
        if eh_relatorio_de_banco_especifico and isinstance(periodo_pdf, (list, tuple)) and len(periodo_pdf) == 2:
            try:
                t_ini = pd.to_datetime(periodo_pdf[0])
                banco_nome_tela = banco_relatorio
                eh_cartao_tela = "CARTAO" in str(banco_nome_tela).upper() or "CARTÃO" in str(banco_nome_tela).upper()
                
                saldo_sistema_abril = 0.0
                if not eh_cartao_tela:
                    try:
                        ws_bancos = sh.worksheet("Bancos")
                        dados_bancos = ws_bancos.get_all_values()
                        df_bancos_cad = pd.DataFrame(dados_bancos[1:], columns=dados_bancos[0])
                        
                        col_banco_cad = [c for c in df_bancos_cad.columns if 'BANCO' in c.upper()][0]
                        col_saldo_cad = [c for c in df_bancos_cad.columns if 'SALDO' in c.upper()][0]
                        
                        linha_banco = df_bancos_cad[df_bancos_cad[col_banco_cad].astype(str).str.upper().str.strip() == str(banco_nome_tela).upper().strip()]
                        if not linha_banco.empty:
                            val_cru = str(linha_banco.iloc[0][col_saldo_cad]).strip()
                            import re
                            val_limpo = re.sub(r'[^\d.,-]', '', val_cru)
                            if '.' in val_limpo and ',' in val_limpo:
                                val_limpo = val_limpo.replace('.', '').replace(',', '.')
                            elif ',' in val_limpo:
                                val_limpo = val_limpo.replace(',', '.')
                            saldo_sistema_abril = float(val_limpo)
                    except Exception:
                        saldo_sistema_abril = 0.0

                df_historico = df_base.copy()
                col_data_h = next((c for c in df_historico.columns if c.upper() in ['VENCIMENTO', 'DATA', 'DT']), None)
                col_banco_h = next((c for c in df_historico.columns if c.upper() in ['BANCO', 'CONTA']), None)
                
                if col_data_h:
                    df_historico['DT_HIST'] = pd.to_datetime(df_historico[col_data_h], format="%d/%m/%Y", errors='coerce')
                else:
                    df_historico['DT_HIST'] = pd.to_datetime(df_historico.index, errors='coerce')
                
                if col_banco_h:
                    df_historico = df_historico[df_historico[col_banco_h].astype(str).str.upper().str.strip() == str(banco_nome_tela).upper().strip()]
                
                if eh_cartao_tela:
                    t_ini_mes_ant = (t_ini - pd.DateOffset(months=1)).replace(day=1)
                    t_fim_mes_ant = t_ini - pd.Timedelta(days=1)
                    df_antes_do_periodo = df_historico[(df_historico['DT_HIST'] >= t_ini_mes_ant) & (df_historico['DT_HIST'] <= t_fim_mes_ant)]
                else:
                    df_antes_do_periodo = df_historico[df_historico['DT_HIST'] < t_ini]
                
                saldo_acumulado_passado = 0.0
                for _, r_pass in df_antes_do_periodo.iterrows():
                    val_p_cru = r_pass.get('V_Num', r_pass.get('Valor', 0))
                    
                    if isinstance(val_p_cru, str):
                        import re
                        val_p_limpo = re.sub(r'[^\d.,-]', '', val_p_cru).strip()
                        if '.' in val_p_limpo and ',' in val_p_limpo:
                            val_p_limpo = val_p_limpo.replace('.', '').replace(',', '.')
                        elif ',' in val_p_limpo:
                            val_p_limpo = val_p_limpo.replace(',', '.')
                        val_p = pd.to_numeric(val_p_limpo, errors='coerce')
                    else:
                        val_p = pd.to_numeric(val_p_cru, errors='coerce')
                        
                    if pd.isna(val_p):
                        val_p = 0.0
                    
                    tipo_p = str(r_pass.get('Tipo', '')).upper().strip()
                    if "DESPESA" in tipo_p or "GASTO" in tipo_p:
                        saldo_acumulado_passado -= val_p
                    else:
                        saldo_acumulado_passado += val_p
                
                if eh_cartao_tela:
                    base_inicial = saldo_acumulado_passado
                else:
                    base_inicial = saldo_sistema_abril + saldo_acumulado_passado
                
                saldo_anterior = base_inicial
            except Exception:
                saldo_anterior = 0.0

        # --- CÁLCULO DOS TOTAIS DA TELA USANDO A MESMA REGRA DO PDF ---
        df_calc_tela = df_report.copy() if 'df_report' in locals() else df_tela.copy()
        
        total_receitas_tela = 0.0
        total_despesas_tela = 0.0
        
        for _, row_t in df_calc_tela.iterrows():
            val_t = pd.to_numeric(row_t.get('V_Num', row_t.get('Valor', 0)), errors='coerce')
            if pd.isna(val_t):
                val_t = 0.0
            
            tipo_t = str(row_t.get('Tipo', '')).upper().strip()
            if "DESPESA" in tipo_t or "GASTO" in tipo_t:
                total_despesas_tela += abs(val_t)
            else:
                total_receitas_tela += val_t

        saldo_final_tela = saldo_anterior + total_receitas_tela - total_despesas_tela
        
        def fmt_real(v):
            return f"R$ {v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
        
        st.markdown("---")
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("🏦 Saldo Anterior", fmt_real(saldo_anterior))
        c2.metric("➕ Entradas / Receitas", fmt_real(total_receitas_tela))
        c3.metric("➖ Despesas / Saídas", fmt_real(total_despesas_tela))
        c4.metric("💰 Saldo Final", fmt_real(saldo_final_tela))
    else:
        st.info("Nenhum lançamento encontrado para os filtros aplicados.")

# =========================================================================
# NOVA ABA: 📊 ANÁLISES & CONFIGURAÇÕES
# =========================================================================
if aba == "📊 Análises & Configurações":
    st.markdown("## 📊 Painel de Análises & Configurações")
    st.subheader("⚙️ Configurações e Testes do Sistema")
    
    # O botão fica guardado aqui dentro com segurança!
    if st.button("🔔 Testar Som no Celular"):
        sucesso, resultado = enviar_alerta_financas(
            titulo="🚨 FinançasPro - Teste!",
            mensagem="Wilson, o alarme do FinançasPro foi disparado do computador!",
            prioridade="high",
            tags="bell,moneybag",
        )

        if sucesso:
            st.success(f"✅ Enviado com sucesso! (HTTP: {resultado}). Veja o celular.")
        else:
            st.error(f"❌ Erro no envio: {resultado}")

    # =========================================================================
    # 💰 PAINEL DE RESERVA FINANCEIRA (SIMPLES E AUTOMÁTICO)
    # =========================================================================
    st.markdown("---")
    st.subheader("🎯 Planejamento de Reserva Financeira")
    st.write("Acompanhe o progresso da sua segurança financeira com base nos seus lançamentos.")

    # Tenta carregar ou criar a aba 'Reserva_Financeira' no Google Sheets
    try:
        ws_reserva = sh.worksheet("Reserva_Financeira")
    except:
        ws_reserva = sh.add_worksheet(title="Reserva_Financeira", rows="10", cols="5")
        ws_reserva.append_row(["Meta_Reserva", "Aporte_Mensal", "Banco", "Dia_Limite"])
        ws_reserva.append_row(["0.0", "300.00", "Invest Pag. Bank", "10"])

    # Pega os dados da aba de reserva
    dados_reserva = ws_reserva.get_all_values()
    meta_atual = 0.0

    if len(dados_reserva) > 1:
        try:
            val_meta_raw = str(dados_reserva[1][0]).replace('R$', '').strip()
            if ',' in val_meta_raw and '.' in val_meta_raw:
                val_meta_raw = val_meta_raw.replace('.', '').replace(',', '.')
            else:
                val_meta_raw = val_meta_raw.replace(',', '.')
            meta_atual = float(val_meta_raw)
        except:
            meta_atual = 0.0

    # =========================================================================
    # 🆕 NOVO BLOCO: CADASTRO DE APORTE DA RESERVA DE EMERGÊNCIA (FIXO NO GOOGLE SHEETS)
    # =========================================================================
    st.markdown("### 🛡️ Nova Reserva de Emergência")
    
    # 1. Carrega a lista dos bancos disponíveis no seu sistema
    lista_bancos_disponiveis = []
    try:
        if 'df_bancos_info' in locals() and not df_bancos_info.empty:
            lista_bancos_disponiveis = df_bancos_info.iloc[:, 0].dropna().unique().tolist()
    except:
        pass
    
    if not lista_bancos_disponiveis:
        lista_bancos_disponiveis = ["Nubank", "Inter", "Sofisa", "Invest Pag. Bank", "Outro"]

    # 2. Lê os valores salvos na aba Reserva_Financeira (se já existirem na planilha)
    aporte_salvo = 300.00
    banco_salvo = lista_bancos_disponiveis[0] if lista_bancos_disponiveis else "Nubank"
    dia_salvo = 10

    if len(dados_reserva) > 1:
        try:
            # 🛡️ TRATAMENTO SEGURO DE CONVERSÃO DECIMAL (EVITA 3000.00)
            if len(dados_reserva[1]) > 1 and dados_reserva[1][1]:
                val_raw = str(dados_reserva[1][1]).replace('R$', '').strip()
                if ',' in val_raw and '.' in val_raw:
                    val_raw = val_raw.replace('.', '').replace(',', '.')
                else:
                    val_raw = val_raw.replace(',', '.')
                aporte_salvo = float(val_raw)
                
            if len(dados_reserva[1]) > 2 and dados_reserva[1][2]:
                banco_salvo = str(dados_reserva[1][2]).strip()
                
            if len(dados_reserva[1]) > 3 and dados_reserva[1][3]:
                dia_salvo = int(float(str(dados_reserva[1][3]).replace(',', '.')))
        except:
            aporte_salvo = 300.00

    # 3. Formulário de Cadastro e Alteração
    with st.form("form_nova_reserva_emergencia"):
        col_ne1, col_ne2, col_ne3 = st.columns(3)
        
        with col_ne1:
            nova_reserva_valor = st.number_input(
                "Valor do Aporte Mensal (R$):",
                value=float(aporte_salvo),
                step=50.0,
                format="%.2f"
            )
            
        with col_ne2:
            idx_banco = lista_bancos_disponiveis.index(banco_salvo) if banco_salvo in lista_bancos_disponiveis else 0
            banco_escolhido = st.selectbox(
                "Banco de Aplicação:",
                options=lista_bancos_disponiveis,
                index=idx_banco
            )
            
        with col_ne3:
            dia_limite_aporte = st.number_input(
                "Dia Limite / Vencimento:",
                min_value=1,
                max_value=31,
                value=int(dia_salvo)
            )
            
        salvar_nova_reserva = st.form_submit_button("💾 Salvar Parâmetros da Reserva de Emergência")
        
        if salvar_nova_reserva:
            # Garante que a meta anterior seja mantida
            meta_para_salvar = f"{meta_atual:.2f}"
            
            # 🛡️ Formata o valor fixo com duas casas decimais e ponto (ex: "300.00")
            aporte_para_salvar = f"{nova_reserva_valor:.2f}"
            
            # Grava FIXO nas colunas A2:D2 da planilha
            ws_reserva.update(
                range_name='A2:D2',
                values=[[meta_para_salvar, aporte_para_salvar, str(banco_escolhido), str(dia_limite_aporte)]]
            )
            
            # Salva também na memória para atualização imediata na tela
            st.session_state['reserva_aporte_mensal'] = nova_reserva_valor
            st.session_state['reserva_banco_escolhido'] = banco_escolhido
            st.session_state['reserva_dia_vencimento'] = dia_limite_aporte
            
            st.toast(f"✅ Configurações salvas e FIXADAS no banco de dados! Banco: {banco_escolhido}", icon="🛡️")
            st.rerun()
    st.markdown("---")
    
   # =========================================================================
    # 💰 PAINEL DE RESERVA FINANCEIRA (SIMPLES E AUTOMÁTICO)
    # =========================================================================
    st.markdown("---")
    st.subheader("🎯 Planejamento de Reserva Financeira")
    st.write("Acompanhe o progresso da sua segurança financeira com base nos seus lançamentos.")

    # Tenta carregar ou criar a aba 'Reserva_Financeira' no Google Sheets
    try:
        ws_reserva = sh.worksheet("Reserva_Financeira")
    except:
        ws_reserva = sh.add_worksheet(title="Reserva_Financeira", rows="10", cols="5")
        ws_reserva.append_row(["Meta_Reserva"])
        ws_reserva.append_row(["0.0"])

    # Pega os dados da aba de reserva
    dados_reserva = ws_reserva.get_all_values()
    meta_atual = 0.0

    if len(dados_reserva) > 1:
        try:
            meta_atual = float(str(dados_reserva[1][0]).replace('R$', '').replace('.', '').replace(',', '.').strip())
        except:
            meta_atual = 0.0

   # --- FUNÇÃO DE CONVERSÃO SEGURA ---
    def converter_valor_br_seguro(val):
        if pd.isna(val):
            return 0.0
        if isinstance(val, (int, float)):
            return float(val)
        
        try:
            val_str = str(val).replace('R$', '').replace('r$', '').strip()
            if not val_str:
                return 0.0
            
            if '.' in val_str and ',' in val_str:
                val_str = val_str.replace('.', '').replace(',', '.')
            elif ',' in val_str:
                val_str = val_str.replace(',', '.')
            elif val_str.count('.') > 1:
                val_str = val_str.replace('.', '')
                
            return float(val_str)
        except:
            return 0.0

    # Inicializadores dos totais
    guardado_atual = 0.0            # Investimentos BRL
    saldo_outras_brl = 0.0          # Contas Correntes BRL
    saldo_veiculos_brl = 0.0        # Veículos BRL
    total_invest_usd = 0.0          # Investimentos USD
    total_invest_eur = 0.0          # Investimentos EUR
    saldo_outras_usd = 0.0
    saldo_outras_eur = 0.0

    try:
        if 'df_bancos_info' in locals() and not df_bancos_info.empty:
            for idx, row in df_bancos_info.iterrows():
                try:
                    nome_banco = row.iloc[0] if len(row) > 0 else ''
                    if not nome_banco or str(nome_banco) == 'nan':
                        continue
                    
                    val_str = str(row.iloc[1]).replace('R$', '').replace('US$', '').replace('€', '').replace('.', '').replace(',', '.').strip() if len(row) > 1 else '0'
                    saldo_inicial = float(val_str) if val_str and val_str != 'nan' else 0.0
                    tipo_c = str(row.iloc[2]).strip().upper() if len(row) > 2 else ''
                    moeda_banco = str(row.iloc[5]).strip().upper() if len(row) > 5 and str(row.iloc[5]).strip() else "BRL"
                    b_up = str(nome_banco).upper()

                    # Ignora cartões de crédito para o cálculo de saldo patrimonial
                    if "CARTA" in tipo_c or "CART" in b_up:
                        continue

                    # Identifica Veículos / Bens
                    if "VEICULO" in tipo_c or "BEM" in tipo_c or "CROSS" in b_up or "LEAD" in b_up or "MOTO" in b_up:
                        if moeda_banco == "BRL":
                            saldo_veiculos_brl += saldo_inicial
                        continue

                    # Identifica Vale Refeição
                    if "REFEIÇÃO" in tipo_c or "VR" in b_up or "VA" in b_up or "ALIMENTAÇÃO" in b_up:
                        continue

                    # Calcula o saldo atualizado com base nos lançamentos
                    filtro = (df_base['Banco'] == nome_banco) & ((df_base['Status'].str.upper() == 'PAGO') | (df_base['Status'] == ''))
                    df_banco_atual = df_base[filtro]
                    
                    entradas = df_banco_atual[df_banco_atual['Tipo'] != 'Despesa']['V_Num'].sum()
                    saidas = df_banco_atual[df_banco_atual['Tipo'] == 'Despesa']['V_Num'].sum()
                    
                    saldo_atual = saldo_inicial + entradas - saidas

                    # Separação exata baseada na regra de tipo
                    is_investimento = "INVEST" in tipo_c or "POUP" in tipo_c or "PREV" in tipo_c

                    if moeda_banco == "USD":
                        if is_investimento:
                            total_invest_usd += saldo_atual
                        else:
                            saldo_outras_usd += saldo_atual
                    elif moeda_banco == "EUR":
                        if is_investimento:
                            total_invest_eur += saldo_atual
                        else:
                            saldo_outras_eur += saldo_atual
                    else: # BRL
                        if is_investimento:
                            guardado_atual += saldo_atual
                        else:
                            saldo_outras_brl += saldo_atual

                except Exception as ex:
                    pass

        subtotal_contas_invest_brl = guardado_atual + saldo_outras_brl
        subtotal_invest_usd_geral = total_invest_usd + saldo_outras_usd
        subtotal_invest_eur_geral = total_invest_eur + saldo_outras_eur
    except Exception as e:
        st.error(f"Erro ao calcular os saldos: {e}")

    # =========================================================================
    # 🎯 LEITURA E FORMULÁRIO DA META TOTAL DA RESERVA (VERSÃO LIMPA)
    # =========================================================================
    meta_atual = 0.0
    if 'dados_reserva' in locals() and len(dados_reserva) > 1:
        if len(dados_reserva[1]) > 0 and dados_reserva[1][0]:
            val_meta_raw = str(dados_reserva[1][0]).replace('R$', '').strip()
            if ',' in val_meta_raw and '.' in val_meta_raw:
                val_meta_raw = val_meta_raw.replace('.', '').replace(',', '.')
            else:
                val_meta_raw = val_meta_raw.replace(',', '.')
            try:
                meta_atual = float(val_meta_raw)
            except:
                meta_atual = 0.0

    # Formulário para Salvar/Alterar a Meta
    with st.form("form_reserva_financeira"):
        nova_meta_input = st.number_input(
            "Definir Meta Total da Reserva (R$):",
            value=float(meta_atual),
            step=1000.0,
            format="%.2f"
        )
        salvar_reserva = st.form_submit_button("💾 Salvar Meta")
        
        if salvar_reserva:
            try:
                meta_para_salvar = f"{nova_meta_input:.2f}"
                
                aporte_p = f"{aporte_salvo:.2f}" if 'aporte_salvo' in locals() else "300.00"
                banco_p = str(banco_salvo) if 'banco_salvo' in locals() else "Nubank"
                dia_p = str(dia_salvo) if 'dia_salvo' in locals() else "10"

                ws_reserva.update(
                    range_name='A2:D2',
                    values=[[meta_para_salvar, aporte_p, banco_p, dia_p]]
                )
                
                st.toast("✅ Meta da reserva salva com sucesso!", icon="🎯")
                st.rerun()
            except Exception as ex:
                st.error(f"⚠️ Erro ao salvar meta: {ex}")

    # Exibição de Métricas e Progresso Visual
    if meta_atual > 0:
        progresso = min(guardado_atual / meta_atual, 1.0)
        percentual_reserva = (guardado_atual / meta_atual) * 100
    else:
        progresso = 0.0
        percentual_reserva = 0.0

    col_m1, col_m2, col_m3 = st.columns(3)
    col_m1.metric("🎯 Meta Alvo", f"R$ {meta_atual:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))
    col_m2.metric("💰 Apenas Investimentos", f"R$ {guardado_atual:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))
    col_m3.metric("📈 Conclusão da Meta", f"{percentual_reserva:.1f}%")

    st.progress(progresso, text=f"Progresso da Reserva: {percentual_reserva:.1f}% concluído")

    # =========================================================================
    # 🔍 PAINEL DE CONFERÊNCIA POR MOEDA (Espelho do WhatsApp)
    # =========================================================================
    with st.expander("📊 Conferência de Subtotais por Moeda (Espelho do WhatsApp)", expanded=True):
        col_w1, col_w2, col_w3 = st.columns(3)
        with col_w1:
            st.metric("🇧🇷 Subtotal Contas & Invest. (BRL)", f"R$ {subtotal_contas_invest_brl:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))
            st.caption(f"• Investimentos BRL: R$ {guardado_atual:,.2f}\n• Contas Correntes BRL: R$ {saldo_outras_brl:,.2f}")
        with col_w2:
            st.metric("🇺🇸 Subtotal Contas & Invest. (USD)", f"U$ {subtotal_invest_usd_geral:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))
        with col_w3:
            st.metric("🇪🇺 Subtotal Contas & Invest. (EUR)", f"€ {subtotal_invest_eur_geral:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))
        
        st.markdown(f"🚗 **Subtotal T-Cross + Moto Lead (BRL):** R$ {saldo_veiculos_brl:,.2f}")

    st.divider()
    

    # =========================================================================
    # 1. GRÁFICO: EVOLUÇÃO DO SALDO ACUMULADO
    # =========================================================================
    st.subheader("📈 Evolução do Saldo Acumulado")

    # Certifique-se de que o df_base não está vazio
    if 'df_base' in locals() and not df_base.empty:
        import plotly.express as px

        # CONVERSÃO ESSENCIAL: Garante que DT seja data e V_Num seja número
        if not pd.api.types.is_datetime64_any_dtype(df_base['DT']):
            df_base['DT'] = pd.to_datetime(df_base['DT'], format='%d/%m/%Y', errors='coerce')
        df_base['V_Num'] = pd.to_numeric(df_base['V_Num'], errors='coerce').fillna(0)

        hoje = pd.Timestamp.today().normalize()
        tipos_positivos = ['Receita', 'Rendimento']
        tipos_negativos = ['Despesa', 'Gasto', 'Saída']

        # Filtra apenas o que está PAGO, com data válida até HOJE e em tipos de receita/despesa
        df_base_pago = df_base[
            (df_base['Status'] == 'Pago') &
            (df_base['DT'].notna()) &
            (df_base['DT'] <= hoje) &
            (df_base['Tipo'].isin(tipos_positivos + tipos_negativos))
        ].copy()

        if not df_base_pago.empty:
            df_base_pago['Valor_Com_Sinal'] = df_base_pago.apply(
                lambda x: x['V_Num'] if x['Tipo'] in tipos_positivos else -x['V_Num'],
                axis=1
            )

            # Agrupa por data real (DT) e calcula a soma cumulativa
            df_saldo_dia = (
                df_base_pago.groupby('DT', as_index=False)['Valor_Com_Sinal']
                .sum()
                .sort_values('DT')
            )
            df_saldo_dia['Saldo_Acumulado'] = df_saldo_dia['Valor_Com_Sinal'].cumsum()

            # Cria o gráfico mantendo o layout congelado
            fig_acum = px.line(
                df_saldo_dia,
                x='DT',
                y='Saldo_Acumulado',
                title="Progresso do Patrimônio Acumulado no Tempo",
                markers=True
            )

            fig_acum.update_layout(height=350, margin=dict(l=20, r=20, t=50, b=20))
            fig_acum.update_xaxes(title="Data", tickformat="%d/%m/%Y")
            fig_acum.update_yaxes(title="Saldo (R$)")

            # TRAVA O GRÁFICO (CONGELADO): Remove interações de zoom, pan e toque
            st.plotly_chart(
                fig_acum,
                use_container_width=True,
                config={
                    'staticPlot': True,
                    'displayModeBar': False
                }
            )
        else:
            st.info("Não há lançamentos marcados como 'Pago' até a data de hoje para exibir o gráfico.")
    else:
        st.warning("A base de dados está vazia.")

    st.divider()
    
    # 2. COMPARATIVO: MÊS ATUAL VS MÊS ANTERIOR
    # Tratamento de segurança para evitar erro de dados vazios ou corrompidos
    df_pagos = df_base[df_base['Status'] == 'Pago'].copy()
    df_pagos = df_pagos[df_pagos['Mes_Ano'].notna()]
    meses_unicos = sorted(df_pagos['Mes_Ano'].astype(str).unique())

    # Pegamos os dois últimos meses da lista
    if len(meses_unicos) >= 2:
        mes_ant = meses_unicos[-2]
        mes_atual = meses_unicos[-1]
    elif len(meses_unicos) == 1:
        mes_ant = None
        mes_atual = meses_unicos[0]
    else:
        mes_ant, mes_atual = None, None

    with st.expander(f"📊 Comparativo de Sobra Mensal ({mes_ant or 'N/A'} vs. {mes_atual or 'Atual'})", expanded=False):
        if mes_atual:
  
            # Filtra os dados dinamicamente
            df_m1 = df_base[(df_base['Mes_Ano'] == mes_ant) & (df_base['Categoria'] != 'Transferência') & (df_base['Status'] == 'Pago')] if mes_ant else None
            df_m2 = df_base[(df_base['Mes_Ano'] == mes_atual) & (df_base['Categoria'] != 'Transferência') & (df_base['Status'] == 'Pago')]
            
            # Função para calcular sobra
            def calcular_sobra(df):
                if df is None or df.empty: return 0.0
                rec = df[df['Tipo'].isin(['Receita', 'Rendimento'])]['V_Num'].sum()
                desp = df[df['Tipo'] == 'Despesa']['V_Num'].sum()
                return rec - desp

            sobra_m1 = calcular_sobra(df_m1)
            sobra_m2 = calcular_sobra(df_m2)
            
            var_valor = sobra_m2 - sobra_m1
            var_pct = ((sobra_m2 - sobra_m1) / abs(sobra_m1) * 100) if sobra_m1 != 0 else 0.0
            
            c_c1, c_c2, c_c3 = st.columns(3)
            c_c1.metric(f"Sobra de {mes_ant or '---'}", m_fmt(sobra_m1))
            c_c2.metric(f"Sobra de {mes_atual}", m_fmt(sobra_m2))
            c_c3.metric("Variação Líquida", m_fmt(var_valor), delta=f"{var_pct:.1f}%")
        else:
            st.write("Sem dados suficientes para o comparativo.")

    st.divider()
  
   
    # =====================================================================
    # 🔮 MÓDULO 2: FLUXO DE CAIXA FUTURO (PREVISÃO 30, 60 E 90 DIAS)
    # =====================================================================
    st.subheader("🔮 Previsão de Fluxo de Caixa Futuro")
    
    dias_projecao = st.radio(
        "Selecione a janela de previsão:", 
        [30, 60, 90], 
        horizontal=True,
        key="radio_fluxo_futuro"
    )
    
    hoje_dt = pd.Timestamp.today().normalize()
    limite_dt = hoje_dt + pd.Timedelta(days=dias_projecao)

    # Garante a existência do DataFrame principal
    if 'df_base' in locals() and not df_base.empty:
        # Prepara datas e status
        df_base['DT_Proj'] = pd.to_datetime(df_base['DT'], errors='coerce')
        
        # Filtra lançamentos pendentes dentro da janela escolhida
        mask_futuro = (
            (df_base['Status'].astype(str).str.upper() == 'PENDENTE') & 
            (df_base['DT_Proj'] >= hoje_dt) & 
            (df_base['DT_Proj'] <= limite_dt)
        )
        df_futuro = df_base[mask_futuro].sort_values('DT_Proj')

        rec_futura = df_futuro[df_futuro['Tipo'].isin(['Receita', 'Rendimento'])]['V_Num'].sum()
        desp_futura = df_futuro[df_futuro['Tipo'] == 'Despesa']['V_Num'].sum()
        resultado_projetado = rec_futura - desp_futura

        f1, f2, f3 = st.columns(3)
        f1.metric(f"Receitas a Receber ({dias_projecao}d)", m_fmt(rec_futura))
        f2.metric(f"Despesas a Pagar ({dias_projecao}d)", m_fmt(desp_futura))
        f3.metric("Saldo Projetado", m_fmt(resultado_projetado), delta=m_fmt(resultado_projetado))

        if not df_futuro.empty:
            st.markdown(f"**📋 Lançamentos Pendentes Próximos {dias_projecao} Dias:**")
            
            # Seleciona e limpa colunas para exibição bonita
            cols_exibicao = [c for c in ['Vencimento', 'Descrição', 'Tipo', 'V_Num', 'Banco'] if c in df_futuro.columns]
            st.dataframe(
                df_futuro[cols_exibicao],
                use_container_width=True,
                hide_index=True
            )
        else:
            st.success(f"🎉 Nenhum lançamento pendente encontrado para os próximos {dias_projecao} dias!")
    else:
        st.info("Carregue os dados da planilha para visualizar o Fluxo de Caixa Futuro.")

    st.divider()

   
    # =========================================================================
    # 💳 MÓDULO: COMPARATIVO TRIMESTRAL DE CARTÕES (PERÍODO ESCOLHIDO)
    # =========================================================================
    st.subheader("💳 Evolução de Gastos por Cartão (Comparativo 3 Meses)")
    st.write("") # Respiro abaixo do título

    if 'df_base' in locals() and not df_base.empty:
        # 1. Descobre automaticamente todos os cartões cadastrados na aba Bancos
        nomes_reais_cartoes = []
        if 'df_bancos_info' in locals() and not df_bancos_info.empty:
            for _, row_b in df_bancos_info.iterrows():
                nome_b = str(row_b.iloc[0]).strip() if len(row_b) > 0 else ""
                tipo_b = str(row_b.iloc[2]).strip().upper() if len(row_b) > 2 else ""
                if nome_b and nome_b != "nan":
                    if "CARTA" in tipo_b or "CART" in nome_b.upper() or "MASTER" in nome_b.upper() or "VISA" in nome_b.upper() or "GOLD" in nome_b.upper():
                        nomes_reais_cartoes.append(nome_b)

        if not nomes_reais_cartoes:
            nomes_reais_cartoes = [
                "Mastercard - Inter",
                "Mastercard - 8112",
                "Visa Gold - 0132",
                "Visa - Mercado Pago",
                "Itau Gold"
            ]

        df_cartoes = df_base.copy()
        df_cartoes['DT_Cartao'] = pd.to_datetime(df_cartoes['DT'], errors='coerce')
        df_cartoes = df_cartoes.dropna(subset=['DT_Cartao'])

        df_cartoes['Banco_Limpo'] = df_cartoes['Banco'].astype(str).str.strip()
        df_cartoes['Tipo_Limpo'] = df_cartoes['Tipo'].astype(str).str.strip().str.upper()
        
        # Garante a criação da coluna Ano_Mes exigida pelos filtros e gráficos
        df_cartoes['Ano_Mes'] = df_cartoes['DT_Cartao'].dt.to_period('M')

        # Filtra apenas despesas (ignora transferências)
        df_cartoes = df_cartoes[df_cartoes['Tipo_Limpo'] == 'DESPESA']
        if 'Categoria' in df_cartoes.columns:
            df_cartoes = df_cartoes[~df_cartoes['Categoria'].astype(str).str.contains('Transferência|Transf', case=False, na=False)]

        # Cria lista combinando os meses lançados + os meses do ano atual
        hoje_periodo = pd.Timestamp.today().to_period('M')
        meses_lancados = set(df_cartoes['Ano_Mes'].unique())
        for offset in range(-2, 2):
            meses_lancados.add(hoje_periodo + offset)

        periodos_disponiveis = sorted(list(meses_lancados), reverse=True)
        lista_meses_str = [p.strftime('%m/%Y') for p in periodos_disponiveis]

        if len(lista_meses_str) >= 1:
            mes_alvo_1 = (hoje_periodo - 2).strftime('%m/%Y') # 09/2026
            mes_alvo_2 = (hoje_periodo - 1).strftime('%m/%Y') # 10/2026
            mes_alvo_3 = hoje_periodo.strftime('%m/%Y')       # 11/2026

            idx_p1 = lista_meses_str.index(mes_alvo_1) if mes_alvo_1 in lista_meses_str else 0
            idx_p2 = lista_meses_str.index(mes_alvo_2) if mes_alvo_2 in lista_meses_str else 0
            idx_p3 = lista_meses_str.index(mes_alvo_3) if mes_alvo_3 in lista_meses_str else 0

            # BLOCO 1: FILTROS BEM ESPAÇADOS
            with st.container(border=True):
                cartao_selecionado = st.selectbox(
                    "Selecione o Cartão:",
                    ["Todos os Cartões"] + nomes_reais_cartoes,
                    key="sel_analise_cartao_trimestre_v2"
                )

                st.write("") 

                col_f1, col_f2, col_f3 = st.columns(3, gap="medium")
                with col_f1:
                    mes_c1 = st.selectbox("1º Mês:", lista_meses_str, index=idx_p1, key="sel_cartao_m1_auto")
                with col_f2:
                    mes_c2 = st.selectbox("2º Mês:", lista_meses_str, index=idx_p2, key="sel_cartao_m2_auto")
                with col_f3:
                    mes_c3 = st.selectbox("3º Mês:", lista_meses_str, index=idx_p3, key="sel_cartao_m3_auto")

            st.write("") 

            # Filtra pelo cartão selecionado
            if cartao_selecionado == "Todos os Cartões":
                cartoes_upper = [c.upper() for c in nomes_reais_cartoes]
                df_filtrado_c = df_cartoes[df_cartoes['Banco_Limpo'].str.upper().isin(cartoes_upper)].copy()
            else:
                df_filtrado_c = df_cartoes[df_cartoes['Banco_Limpo'].str.upper() == cartao_selecionado.upper()].copy()

            df_filtrado_c['Mes_Str'] = df_filtrado_c['Ano_Mes'].dt.strftime('%m/%Y')

            meses_escolhidos = [mes_c1, mes_c2, mes_c3]
            valores_meses = [
                df_filtrado_c[df_filtrado_c['Mes_Str'] == m_str]['V_Num'].sum()
                for m_str in meses_escolhidos
            ]

            val_m2 = valores_meses[1]
            val_m3 = valores_meses[2]
            diff_mes = val_m3 - val_m2
            media_3m = sum(valores_meses) / 3.0

            # BLOCO 2: CARDS DE RESUMO SEPARADOS E COM BORDA
            col_k1, col_k2, col_k3 = st.columns(3, gap="medium")
            with col_k1:
                with st.container(border=True):
                    st.metric(f"Fatura ({mes_c3})", m_fmt(val_m3), delta=f"{m_fmt(diff_mes)} vs {mes_c2}", delta_color="inverse")
            with col_k2:
                with st.container(border=True):
                    st.metric("Média (3 Meses)", m_fmt(media_3m))

            metas_ref = st.session_state.get('dict_metas_cartoes', {})
            meta_cartao_alvo = 0.0
            if metas_ref:
                if cartao_selecionado == "Todos os Cartões":
                    meta_cartao_alvo = sum(metas_ref.values())
                else:
                    meta_cartao_alvo = metas_ref.get(cartao_selecionado, 0.0)

            with col_k3:
                with st.container(border=True):
                    if meta_cartao_alvo > 0:
                        saldo_meta = meta_cartao_alvo - val_m3
                        st.metric("Meta Definida", m_fmt(meta_cartao_alvo), delta=f"{m_fmt(saldo_meta)} disponível")
                    else:
                        st.metric("Total no Trimestre", m_fmt(sum(valores_meses)))

            st.write("") 

            # BLOCO 3: GRÁFICO EM CONTAINER PRÓPRIO
            import plotly.graph_objects as go
            fig_cartao = go.Figure()

            fig_cartao.add_trace(go.Bar(
                x=meses_escolhidos,
                y=valores_meses,
                text=[m_fmt(v) for v in valores_meses],
                textposition='outside',
                cliponaxis=False,
                marker_color='#3498db',
                name='Gasto Mensal'
            ))

            if meta_cartao_alvo > 0:
                fig_cartao.add_hline(
                    y=meta_cartao_alvo,
                    line_dash="dash",
                    line_color="#e74c3c",
                    annotation_text=f"Meta: {m_fmt(meta_cartao_alvo)}",
                    annotation_position="top left"
                )

            maior_valor = max(max(valores_meses), meta_cartao_alvo) if valores_meses else meta_cartao_alvo
            max_y = maior_valor * 1.28 if maior_valor > 0 else 100.0

            fig_cartao.update_layout(
                title=dict(
                    text=f"Comparativo Trimestral — {cartao_selecionado}",
                    font=dict(size=15),
                    x=0.02,
                ),
                yaxis=dict(range=[0, max_y], title="Valor (R$)", fixedrange=True),
                xaxis=dict(title=f"{mes_c1}, {mes_c2} e {mes_c3}", type="category", fixedrange=True),
                template="plotly_dark",
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                height=380,
                dragmode=False,
                margin=dict(l=12, r=12, t=60, b=28),
            )

            config_cartao = {
                "displayModeBar": False,
                "scrollZoom": False,
                "doubleClick": False,
            }

            with st.container(border=True):
                st.plotly_chart(fig_cartao, use_container_width=True, config=config_cartao)

            # =========================================================================
            # 📂 DETALHAMENTO POR CATEGORIA NO TRIMESTRE SELECIONADO
            # =========================================================================
            st.markdown("---")
            st.subheader(f"📂 Detalhamento por Categoria ({mes_c1}, {mes_c2} e {mes_c3})")

            # Filtra o DataFrame apenas para os 3 meses selecionados nos seletores
            df_trimestre_cat = df_filtrado_c[df_filtrado_c['Mes_Str'].isin(meses_escolhidos)].copy()

            if not df_trimestre_cat.empty and 'Categoria' in df_trimestre_cat.columns:
                # Agrupa por categoria somando os valores
                df_cat_resumo = df_trimestre_cat.groupby('Categoria')['V_Num'].sum().reset_index()
                df_cat_resumo = df_cat_resumo.sort_values(by='V_Num', ascending=False)

                total_trimestre = df_cat_resumo['V_Num'].sum()
                df_cat_resumo['% do Total'] = (df_cat_resumo['V_Num'] / total_trimestre * 100) if total_trimestre > 0 else 0.0

                # Formata a coluna de valor para exibição amigável
                df_cat_resumo['Valor Formatado'] = df_cat_resumo['V_Num'].apply(m_fmt)
                df_cat_resumo['% Formatado'] = df_cat_resumo['% do Total'].apply(lambda x: f"{x:.1f}%")

                col_tabela, col_grafico = st.columns([1.2, 1], gap="medium")

                with col_tabela:
                    with st.container(border=True):
                        st.markdown("**Resumo por Categoria (Trimestre)**")
                        # Exibe tabela limpa sem o índice bruto
                        st.dataframe(
                            df_cat_resumo[['Categoria', 'Valor Formatado', '% Formatado']],
                            hide_index=True,
                            use_container_width=True
                        )

                with col_grafico:
                    with st.container(border=True):
                        # Gráfico de Rosca (Donut) das Categorias
                        fig_pizza = go.Figure(go.Pie(
                            labels=df_cat_resumo['Categoria'],
                            values=df_cat_resumo['V_Num'],
                            hole=0.4,
                            textinfo='label+percent'
                        ))
                        fig_pizza.update_layout(
                            title="Distribuição (%)",
                            template="plotly_dark",
                            plot_bgcolor='rgba(0,0,0,0)',
                            paper_bgcolor='rgba(0,0,0,0)',
                            height=320,
                            margin=dict(l=10, r=10, t=40, b=10),
                            showlegend=False
                        )
                        st.plotly_chart(fig_pizza, use_container_width=True)
            else:
                st.info("Nenhum lançamento encontrado para as categorias no período selecionado.")
        else:
            st.info("Não há datas válidas de lançamento para montar o filtro de meses.")

    st.divider()

     # 3. DATAFRAME: BANCOS E CARTÕES
    st.subheader("🏦 Informações de Contas e Cartões")
    if not df_bancos_info.empty:
        st.dataframe(df_bancos_info, use_container_width=True, hide_index=True)
    else:
        st.info("ℹ️ Preencha a aba 'Bancos' no Google Sheets para visualizar os dados.")
        
    st.divider() 
    
    
 # 4. FORMULÁRIO: CONFIGURAR METAS E LIMITES DE CARTÃO
    with st.expander("🎯 Configurar Metas e Limites de Cartões", expanded=False):
        # --- PARTE 1: METAS POR CATEGORIA ---
        st.markdown("### 📊 Metas por Categoria")
        if 'df_metas_config' not in st.session_state:
            try:
                st.session_state['df_metas_config'] = pd.DataFrame(sh.worksheet("Meta").get_all_records())
            except:
                st.session_state['df_metas_config'] = pd.DataFrame(columns=['Nome da Meta', 'Valor Alvo'])
        
        df_metas = st.session_state['df_metas_config']
        cols_meta = st.columns(3)
        
        for index, row in df_metas.iterrows():
            nome = row['Nome da Meta']
            valor_raw = row.get('Valor Alvo', 0)
        
            try:
                if isinstance(valor_raw, str):
                    valor_raw = valor_raw.replace('R$', '').replace('.', '').replace(',', '.')
                valor_alvo = float(valor_raw) if str(valor_raw).strip() != '' else 0.0
            except:
                valor_alvo = 0.0 

            cols_meta[index % 3].number_input(
                f"Meta: {nome}", 
                value=float(st.session_state.get(f"m_{nome}", valor_alvo)), 
                key=f"m_{nome}",
                on_change=atualizar_meta_sheets, 
                args=(nome,) 
            )

        # --- DIVISÓRIA VISUAL ---
        st.markdown("---")

        # =========================================================================
        # 💳 CARREGAMENTO OBRIGATÓRIO DIRETAMENTE DO GOOGLE SHEETS
        # =========================================================================
        cartoes_dados = [
            {"nome": "Mastercard - Inter", "limite_banco": 19300.0},
            {"nome": "Mastercard - 8112", "limite_banco": 27100.0},
            {"nome": "Visa Gold - 0132", "limite_banco": 22600.0},
            {"nome": "Visa - Mercado Pago", "limite_banco": 5600.0},
            {"nome": "Itau Gold", "limite_banco": 8330.0}
        ]

        padroes_iniciais = {
            "Mastercard - Inter": 4000.0,
            "Mastercard - 8112": 600.0,
            "Visa Gold - 0132": 1000.0,
            "Visa - Mercado Pago": 1200.0,
            "Itau Gold": 2000.0
        }
        # Inicializa a sessão com os padrões se não existir
        if 'dict_metas_cartoes' not in st.session_state:
            st.session_state['dict_metas_cartoes'] = padroes_iniciais.copy()

        # Cria a base com os valores atuais da sessão
        dict_metas_reais = st.session_state['dict_metas_cartoes'].copy()

        # FORÇA A LEITURA DA PLANILHA EM TODA EXECUÇÃO
        ws_metas = None
        try:
            ws_metas = sh.worksheet("Metas_Cartoes")
            dados_metas = ws_metas.get_all_values()
            
            if len(dados_metas) > 1:
                for linha in dados_metas[1:]:
                    if len(linha) >= 2:
                        c_nome = str(linha[0]).strip()
                        c_val_str = str(linha[1]).strip()
                        
                        c_val_str = c_val_str.replace('R$', '').replace(' ', '')
                        if ',' in c_val_str and '.' in c_val_str:
                            c_val_str = c_val_str.replace('.', '').replace(',', '.')
                        elif ',' in c_val_str:
                            c_val_str = c_val_str.replace(',', '.')
                            
                        try:
                            c_val = float(c_val_str)
                        except:
                            c_val = 0.0
                        
                        if c_nome in padroes_iniciais and c_val > 0:
                            dict_metas_reais[c_nome] = c_val
        except Exception:
            try:
                ws_metas = sh.add_worksheet(title="Metas_Cartoes", rows="10", cols="2")
                ws_metas.append_row(["Cartao", "Meta"])
            except:
                pass

        # Atualiza a sessão com os dados consolidados da planilha
        st.session_state['dict_metas_cartoes'] = dict_metas_reais.copy()

       # =========================================================================
        # 💳 DESENHA OS INPUTS COM CHAVE DINÂMICA (ZERA O CACHE DO F5)
        # =========================================================================
        st.markdown("### 💳 Controle de Gastos por Cartão")
        
        for item in cartoes_dados:
            nome_cartao = item["nome"]
            limite_oficial = item["limite_banco"]
            
            st.markdown(f"**{nome_cartao}** *(Limite Total no Banco: R$ {limite_oficial:,.2f})*")
            
            c1, c2 = st.columns(2)
            
            # Pega o valor oficial que veio do Google Sheets
            valor_atual = float(st.session_state['dict_metas_cartoes'].get(nome_cartao, 0.0))
            
            # CRIANDO UMA CHAVE ÚNICA BASEADA NO VALOR PARA MATAR O CACHE DO F5
            # Isso obriga o Streamlit a destruir o widget antigo e criar um novo com o valor real da planilha
            key_widget = f"input_meta_{nome_cartao}_{valor_atual}"
            
            novo_valor = c1.number_input(
                f"Meta de Gasto (Teto)", 
                value=valor_atual,
                min_value=0.0,
                step=100.0,
                key=key_widget
            )
            
            # Atualiza a sessão com o valor atual do input
            st.session_state['dict_metas_cartoes'][nome_cartao] = novo_valor
            
            c2.text_input(
                "Limite Oficial Cadastrado",
                value=f"R$ {limite_oficial:,.2f}",
                disabled=True,
                key=f"info_limite_{nome_cartao}_{valor_atual}"
            )
            st.markdown("")

        # Botão de Salvamento
        if st.button("💾 Salvar Metas dos Cartões na Planilha", type="primary"):
            try:
                if ws_metas is None:
                    ws_metas = sh.worksheet("Metas_Cartoes")
                
                lista_para_atualizar = [["Cartao", "Meta"]]
                for item in cartoes_dados:
                    c_nome = item["nome"]
                    c_val = st.session_state['dict_metas_cartoes'].get(c_nome, 0.0)
                    lista_para_atualizar.append([c_nome, c_val])
                
                ws_metas.clear()
                ws_metas.update('A1', lista_para_atualizar)
                
                st.success("Metas salvas com sucesso na planilha e aplicadas no gráfico!")
                st.rerun()
            except Exception as e:
                st.error(f"Erro ao salvar no Google Sheets: {e}")
# -------------------------------------------------------------------------
# BOTÃO SUPREMO: VOLTAR AO TOPO (Via Componente HTML do Streamlit)
# -------------------------------------------------------------------------
# Botão flutuante redondo minimalista
st.markdown(
    """
    <style>
    .scroll-top-btn {
        position: fixed;
        bottom: 80px; /* ajusta para não encobrir a tarja preta */
        right: 20px;
        width: 45px;
        height: 45px;
        background-color: #4CAF50;
        color: white;
        border: none;
        border-radius: 50%;
        cursor: pointer;
        box-shadow: 0px 4px 6px rgba(0,0,0,0.3);
        font-size: 20px;
        text-align: center;
        line-height: 45px;
        transition: background-color 0.3s ease;
        z-index: 9999;
        opacity: 0.7; /* discreto */
    }
    .scroll-top-btn:hover {
        background-color: #388E3C;
        opacity: 1;
    }
    </style>

    <a href="#top">
        <button class="scroll-top-btn">⬆️</button>
    </a>
    """,
    unsafe_allow_html=True
)



