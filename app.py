import streamlit as st
from supabase import create_client, Client
import pandas as pd
import plotly.express as px
import datetime
import time
import random

# --- 1. KONFIGURATION & DESIGN ---
st.set_page_config(page_title="HANDBALL PRO AI", page_icon="🔥", layout="wide")

st.markdown("""
<style>
    .stApp { background: #0f172a; color: #f8fafc; font-family: 'Inter', sans-serif; }
    h1, h2, h3 { color: #fff; font-weight: 800; }
    .stat-box { background: #1e293b; padding: 20px; border-radius: 10px; border-left: 5px solid #EF4444; margin-bottom: 20px; }
    .drill-card { background: #1e293b; border: 1px solid #334155; padding: 20px; border-radius: 12px; margin-bottom: 20px; }
    .suggestion-box { background: rgba(16, 185, 129, 0.1); border: 1px solid #10B981; padding: 15px; border-radius: 8px; margin-bottom: 20px; }
    .stButton>button { background: #2563EB; color: white; border: none; font-weight: bold; padding: 0.8rem; border-radius: 8px; width: 100%; }
    .stButton>button:hover { background: #1d4ed8; }
</style>
""", unsafe_allow_html=True)

# --- 2. BACKEND & STATE ---
@st.cache_resource
def init_connection():
    try:
        url = st.secrets["supabase"]["url"]
        key = st.secrets["supabase"]["key"]
        return create_client(url, key)
    except: return None

supabase = init_connection()

if 'logged_in' not in st.session_state: st.session_state['logged_in'] = False
if 'match_stats' not in st.session_state: 
    # Simulerad data från "senaste matchen" (Detta är nyckeln!)
    st.session_state['match_stats'] = {
        "technical_faults": 12,
        "missed_shots_wing": 8,
        "missed_shots_9m": 15,
        "defense_efficiency": "Low"
    }

# --- 3. DEN DATA-DRIVNA AI-MOTORN ---
def generate_data_driven_session(stats):
    """
    Analyserar matchdata och skapar ett "Rehab-pass" för laget.
    Detta är vad Learn Handball och XPS INTE gör.
    """
    session = []
    
    # Analysera problemområden
    problems = []
    if stats['missed_shots_wing'] > 5: problems.append("Kantavslut")
    if stats['technical_faults'] > 10: problems.append("Passningssäkerhet")
    if stats['defense_efficiency'] == "Low": problems.append("Försvarssamarbete")
    
    main_focus = problems[0] if problems else "Generellt spel"
    
    # Bygg passet baserat på datan
    
    # 1. Uppvärmning (Mental återställning)
    session.append({
        "time": "00-15", "type": "MENTAL UPPVÄRMNING",
        "title": "Fokus & Kommunikation",
        "desc": "Efter en match med många fel måste vi hitta lugnet. Enkla passningsövningar utan studs.",
        "why": f"Vi hade {stats['technical_faults']} tekniska fel senast. Vi måste hitta tryggheten.",
        "video": "https://www.youtube.com/results?search_query=handball+passing+security+drills",
        "coach": "• Ögonkontakt innan pass.\n• Inga chanspassningar."
    })
    
    # 2. Huvudfokus (Korrigera största felet)
    if main_focus == "Kantavslut":
        drill = {
            "title": "Kantskott: Vinkel & Ro",
            "desc": "Isolerad teknik från kanten. Målvakten får inte 'tjuva'.",
            "why": f"Vi missade {stats['missed_shots_wing']} lägen från kanten. Vi måste våga hoppa inåt igen.",
            "video": "https://www.youtube.com/results?search_query=handball+wing+shooting+technique"
        }
    elif main_focus == "Försvarssamarbete":
        drill = {
            "title": "Försvar: Stöt & Säkra",
            "desc": "2 mot 2 i försvaret. Tydlig kommunikation om vem som stöter.",
            "why": "Vi släppte in för enkla mål. Ingen visste vem som skulle göra vad.",
            "video": "https://www.youtube.com/results?search_query=handball+defense+collaboration"
        }
    else:
        drill = {
            "title": "Säkerhet i Anfall",
            "desc": "Spelövning med passningstak.",
            "why": "Minska de tekniska felen.",
            "video": "https://www.youtube.com/results?search_query=handball+safe+passing"
        }
        
    session.append({
        "time": "15-45", "type": "KORRIGERING",
        "title": drill['title'],
        "desc": drill['desc'],
        "why": drill['why'],
        "video": drill['video'],
        "coach": "• Kvalitet före fart idag.\n• Gör det enkelt."
    })
    
    # 3. Spel (Tillämpning)
    session.append({
        "time": "45-75", "type": "SPEL",
        "title": "Matchspel med Bonus",
        "desc": f"Spel på ett mål. {main_focus} ger dubbla poäng.",
        "why": "Tvinga fram situationer där vi måste göra rätt.",
        "video": "https://www.youtube.com/results?search_query=handball+conditioned+game",
        "coach": "• Beröm när de vågar göra det vi tränat på."
    })
    
    # 4. Fys (Bestraffning/Härdning - Valfritt)
    session.append({
        "time": "75-90", "type": "FYS",
        "title": "Bålstabilitet & Skadeförebyggande",
        "desc": "Statisk träning och rörlighet.",
        "why": "Vi såg trötta ut sista kvarten.",
        "video": "https://www.youtube.com/results?search_query=handball+core+stability",
        "coach": "• Håll positionerna."
    })
    
    return session, main_focus

# --- 4. HUVUDAPP ---
def main_app():
    with st.sidebar:
        st.markdown("## 👋 Coach")
        menu = st.radio("MENY", ["🏠 Dashboard", "📡 AI Session Architect", "📊 Matchanalys", "🔴 Live Match"])

    # --- DASHBOARD (DATA CENTER) ---
    if menu == "🏠 Dashboard":
        st.title("Team Status")
        
        # Simulerad analys från "Senaste Matchen"
        st.markdown("### 📉 Analys: Senaste Matchen (vs Sävehof)")
        
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Tekniska Fel", "12", "-3 (Dåligt)", delta_color="inverse")
        c2.metric("Missade Kant", "8", "-5", delta_color="inverse")
        c3.metric("Räddningar", "22%", "-10%")
        c4.metric("Anfall", "44%", "Lågt")
        
        st.markdown("---")
        
        # DEN SMARTA KNAPPEN
        st.info("💡 **AI-Analys:** Jag ser att ni hade problem med kantskott och tekniska fel. Vill du skapa ett pass för att fixa detta?")
        if st.button("✨ Skapa 'Rehab-pass' baserat på data", type="primary"):
            st.session_state['auto_pass'], focus = generate_data_driven_session(st.session_state['match_stats'])
            st.session_state['generated_focus'] = focus
            st.success(f"Pass genererat med fokus: {focus}")
            # Vi visar passet direkt här eller hänvisar till Architect
            st.markdown("### 📝 Ditt Skräddarsydda Pass")
            for block in st.session_state['auto_pass']:
                with st.container():
                    st.markdown(f"<div class='drill-card'>", unsafe_allow_html=True)
                    st.subheader(f"{block['time']} | {block['title']}")
                    st.caption(f"Fokus: {block['type']}")
                    st.write(block['desc'])
                    st.markdown(f"**Varför gör vi detta?** *{block['why']}*")
                    st.link_button("▶️ Se Video", block['video'])
                    st.markdown("</div>", unsafe_allow_html=True)

    # --- AI ARCHITECT (MANUELL) ---
    elif menu == "📡 AI Session Architect":
        st.title("AI Session Architect")
        st.write("Här kan du bygga pass manuellt eller baserat på specifika önskemål.")
        # (Samma kod som förut för manuell generering...)
        prompt = st.text_input("Vad vill du träna?")
        if st.button("Skapa"):
            st.info("Använd Dashboarden för datadriven generering!")

    # --- MATCHANALYS (HÄR MATAR MAN IN DATA) ---
    elif menu == "📊 Matchanalys":
        st.title("Matchdata")
        st.write("Här matar du in statistik efter match (eller importerar från XML).")
        with st.form("stats_form"):
            c1, c2 = st.columns(2)
            tf = c1.number_input("Tekniska Fel", 0, 50, 12)
            wm = c2.number_input("Missade Kantskott", 0, 50, 8)
            if st.form_submit_button("Spara & Analysera"):
                st.session_state['match_stats']['technical_faults'] = tf
                st.session_state['match_stats']['missed_shots_wing'] = wm
                st.toast("Data sparad! Gå till Dashboard för att se AI-förslag.")

    # --- LIVE MATCH ---
    elif menu == "🔴 Live Match":
        st.title("Live")
        st.write("Matchklocka och enkel stats-inmatning.")

# --- LOGIN ---
def login_screen():
    st.button("LOGGA IN (Demo)", on_click=lambda: st.session_state.update({'logged_in': True}))

if __name__ == "__main__":
    if st.session_state.get('logged_in'):
        main_app()
    else:
        login_screen()
