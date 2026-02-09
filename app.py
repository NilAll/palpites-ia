import streamlit as st
import google.generativeai as genai
from duckduckgo_search import DDGS

# --- CONFIGURAÇÃO DA PÁGINA ---
st.set_page_config(page_title="AI Bet Predictor", page_icon="⚽", layout="centered")

st.markdown("""
    <style>
    .stApp { background-color: #0e1117; color: white; }
    .card { background-color: #1f2937; padding: 20px; border-radius: 10px; border: 1px solid #374151; margin-bottom: 20px; }
    h1 { color: #3b82f6; text-align: center; }
    .stat-box { font-size: 0.9em; color: #9ca3af; margin-top: 5px; }
    </style>
""", unsafe_allow_html=True)

st.title("⚽ Palpites com IA (Automático)")

# --- BARRA LATERAL (API KEY) ---
with st.sidebar:
    st.header("Configuração")
    api_key = st.text_input("Cole sua Gemini API Key:", type="password")
    st.caption("A chave não é salva. Obtenha em: aistudio.google.com/app/apikey")

# --- FUNÇÕES ---
def search_team_stats(team_name):
    """Busca resultados recentes usando DuckDuckGo (Burlar bloqueios)"""
    try:
        results = DDGS().text(f"{team_name} últimos jogos resultados futebol flashscore", max_results=5)
        text_data = "\n".join([r['body'] for r in results])
        return text_data
    except Exception as e:
        return f"Erro ao buscar dados: {e}"

def get_ai_prediction(home, away, home_data, away_data, key):
    genai.configure(api_key=key)
    model = genai.GenerativeModel('gemini-1.5-flash')
    
    prompt = f"""
    Atue como um analista de dados esportivos profissional.
    
    JOGO: {home} (Casa) x {away} (Fora)
    
    DADOS ENCONTRADOS NA WEB (Raw Data):
    ---
    TIME CASA ({home}): {home_data}
    ---
    TIME FORA ({away}): {away_data}
    ---
    
    TAREFA:
    1. Identifique nos textos os placares mais recentes (ignore notícias irrelevantes).
    2. Calcule mentalmente a média de gols feitos e sofridos.
    3. Use a lógica de Poisson para prever gols.
    
    SAÍDA ESPERADA (Responda APENAS neste formato):
    
    ## 📊 Análise: {home} x {away}
    
    **Status Recente:**
    * **{home}:** [Resumo curto: ex: Vem de 3 vitórias, ataque forte]
    * **{away}:** [Resumo curto: ex: Defesa vazada, perdeu as últimas]
    
    **Probabilidades Estimadas (IA):**
    * Over 1.5 Gols: **[X]%**
    * Over 2.5 Gols: **[X]%**
    * Ambos Marcam: **[Sim/Não]**
    
    ### 🎯 VEREDITO FINAL:
    [Dê o palpite mais seguro aqui, ex: APOSTAR EM OVER 2.5]
    """
    
    response = model.generate_content(prompt)
    return response.text

# --- INTERFACE PRINCIPAL ---
col1, col2 = st.columns(2)
with col1:
    home_team = st.text_input("Time da Casa", placeholder="Ex: Flamengo")
with col2:
    away_team = st.text_input("Time Visitante", placeholder="Ex: Palmeiras")

if st.button("🔍 Analisar Jogo Agora", type="primary"):
    if not api_key:
        st.error("⚠️ Você precisa colocar a Chave API na barra lateral!")
    elif not home_team or not away_team:
        st.warning("Preencha os dois times.")
    else:
        with st.status("🤖 A IA está trabalhando...", expanded=True) as status:
            st.write(f"🌐 Rastreando dados de {home_team}...")
            data_h = search_team_stats(home_team)
            
            st.write(f"🌐 Rastreando dados de {away_team}...")
            data_a = search_team_stats(away_team)
            
            st.write("🧠 Processando estatísticas no Gemini...")
            try:
                prediction = get_ai_prediction(home_team, away_team, data_h, data_a, api_key)
                status.update(label="Análise Completa!", state="complete", expanded=False)
                
                st.markdown(f"<div class='card'>{prediction}</div>", unsafe_allow_html=True)
            except Exception as e:
                st.error(f"Erro na IA: {e}")