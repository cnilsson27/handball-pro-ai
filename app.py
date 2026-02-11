import streamlit as st
from supabase import create_client, Client
import pandas as pd
import plotly.express as px
import datetime
import time
import random
import io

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
    
    /* Player App Specifics */
    .player-card { background: #334155; border-radius: 15px; padding: 15px; margin-bottom: 15px; border-left: 5px solid #60A5FA; }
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
if 'role' not in st.session_state: st.session_state['role'] = None # Coach eller Player
if 'shared_session' not in st.session_state: st.session_state['shared_session'] = None # Passet som skickas till spelarna

if 'match_stats' not in st.session_state: 
    # Simulerad data från "senaste matchen"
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
    """
    session = []
    
    # Analysera problemområden
    problems = []
    if stats['missed_shots_wing'] > 5: problems.append("Kantavslut")
    if stats['technical_faults'] > 10: problems.append("Passningssäkerhet")
    if stats['defense_efficiency'] == "Low": problems.append("Försvarssamarbete")
    
    main_focus = problems[0] if problems else "Generellt spel"
    
    # Bygg passet baserat på datan
    
    # 1. Uppvärmning
    session.append({
        "time": "00-15", "type": "MENTAL UPPVÄRMNING",
        "title": "Fokus & Kommunikation",
        "desc": "Efter en match med många fel måste vi hitta lugnet. Enkla passningsövningar utan studs.",
        "why": f"Vi hade {stats['technical_faults']} tekniska fel senast. Vi måste hitta tryggheten.",
        "video": "https://www.youtube.com/results?search_query=handball+passing+security+drills",
        "coach": "• Ögonkontakt innan pass.\n• Inga chanspassningar."
    })
    
    # 2. Huvudfokus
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
    
    # 3. Spel
    session.append({
        "time": "45-75", "type": "SPEL",
        "title": "Matchspel med Bonus",
        "desc": f"Spel på ett mål. {main_focus} ger dubbla poäng.",
        "why": "Tvinga fram situationer där vi måste göra rätt.",
        "video": "https://www.youtube.com/results?search_query=handball+conditioned+game",
        "coach": "• Beröm när de vågar göra det vi tränat på."
    })
    
    # 4. Fys
    session.append({
        "time": "75-90", "type": "FYS",
        "title": "Bålstabilitet & Skadeförebyggande",
        "desc": "Statisk träning och rörlighet.",
        "why": "Vi såg trötta ut sista kvarten.",
        "video": "https://www.youtube.com/results?search_query=handball+core+stability",
        "coach": "• Håll positionerna."
    })
    
    return session, main_focus

# --- NY FUNKTION: IMPORT AV DATA (XPS/TA) ---
def parse_uploaded_file(uploaded_file):
    """
    Simulerar tolkning av en fil från XPS, Profixio eller TA-systemet.
    I verkligheten skulle detta vara en XML/JSON/CSV-parser.
    """
    # Låtsas att vi läser filen och hittar statistik
    # Här skulle koden: pd.read_csv(uploaded_file) ligga
    time.sleep(1.5) # Simulerar analystid
    return {
        "technical_faults": random.randint(5, 20),
        "missed_shots_wing": random.randint(2, 12),
        "missed_shots_9m": random.randint(5, 15),
        "defense_efficiency": "Low"
    }

# --- 4. HUVUDAPP (LOGIK FÖR BÅDE COACH OCH SPELARE) ---
def main_app():
    
    # --- VY FÖR SPELARE (PLAYER APP) ---
    if st.session_state['role'] == "Player":
        st.title("📱 Min Handbollsapp")
        st.caption(f"Inloggad som: Spelare")
        
        if st.session_state['shared_session']:
            st.success("🔔 Coachen har skickat nytt material inför träningen!")
            st.markdown("### 🎥 Kvällens Fokus")
            st.info("Kolla igenom dessa klipp innan samlingen ikväll så vi sparar tid i hallen.")
            
            for block in st.session_state['shared_session']:
                # Visa bara video och "Varför" för spelaren
                with st.container():
                    st.markdown(f"<div class='player-card'>", unsafe_allow_html=True)
                    st.markdown(f"**{block['title']}**")
                    st.caption(block['why'])
                    st.link_button("▶️ Öppna Video", block['video'])
                    st.markdown("</div>", unsafe_allow_html=True)
        else:
            st.info("Inget nytt material från coachen än. Njut av vilodagen! 😴")
            
        if st.button("Logga ut"):
            st.session_state['logged_in'] = False
            st.rerun()
            
        return # STOPPA HÄR OM DET ÄR EN SPELARE

    # --- VY FÖR COACH (ADMIN) ---
    with st.sidebar:
        st.markdown("## 👋 Coach")
        menu = st.radio("MENY", ["🏠 Dashboard", "📡 AI Session Architect", "📊 Matchanalys", "🔴 Live Match"])
        st.divider()
        if st.button("Logga ut"):
            st.session_state['logged_in'] = False
            st.rerun()

    # --- DASHBOARD (DATA CENTER) ---
    if menu == "🏠 Dashboard":
        st.title("Team Status")
        
        st.markdown("### 📉 Analys: Senaste Matchen")
        
        c1, c2, c3, c4 = st.columns(4)
        stats = st.session_state['match_stats']
        c1.metric("Tekniska Fel", stats['technical_faults'], "-3 (Dåligt)", delta_color="inverse")
        c2.metric("Missade Kant", stats['missed_shots_wing'], "-5", delta_color="inverse")
        c3.metric("Räddningar", "22%", "-10%")
        c4.metric("Anfall", "44%", "Lågt")
        
        st.markdown("---")
        
        st.info("💡 **AI-Analys:** Jag ser problem med statistiken. Vill du skapa ett pass?")
        
        if st.button("✨ Skapa 'Rehab-pass' baserat på data", type="primary"):
            st.session_state['auto_pass'], focus = generate_data_driven_session(st.session_state['match_stats'])
            st.session_state['generated_focus'] = focus
            st.success(f"Pass genererat med fokus: {focus}")
        
        # Visa passet om det finns
        if 'auto_pass' in st.session_state:
            st.markdown("### 📝 Ditt Skräddarsydda Pass")
            
            # --- NY FUNKTION: DELA TILL SPELARE ---
            c_share1, c_share2 = st.columns([3, 1])
            with c_share1:
                st.write("Granska passet nedan.")
            with c_share2:
                if st.button("📲 Skicka till Spelar-appen"):
                    st.session_state['shared_session'] = st.session_state['auto_pass']
                    st.toast("Passet skickat till alla spelare!", icon="✅")
            # ---------------------------------------

            for block in st.session_state['auto_pass']:
                with st.container():
                    st.markdown(f"<div class='drill-card'>", unsafe_allow_html=True)
                    st.subheader(f"{block['time']} | {block['title']}")
                    st.caption(f"Fokus: {block['type']}")
                    st.write(block['desc'])
                    st.markdown(f"**Varför gör vi detta?** *{block['why']}*")
                    st.link_button("▶️ Se Video", block['video'])
                    st.markdown("</div>", unsafe_allow_html=True)

    # --- MATCHANALYS (IMPORT FUNKTION) ---
    elif menu == "📊 Matchanalys":
        st.title("Matchdata & Import")
        
        tab1, tab2 = st.tabs(["✍️ Manuell Inmatning", "📂 Importera Fil (XPS/TA)"])
        
        with tab1:
            st.write("Mata in statistik manuellt.")
            with st.form("stats_form"):
                c1, c2 = st.columns(2)
                tf = c1.number_input("Tekniska Fel", 0, 50, st.session_state['match_stats']['technical_faults'])
                wm = c2.number_input("Missade Kantskott", 0, 50, st.session_state['match_stats']['missed_shots_wing'])
                if st.form_submit_button("Spara & Analysera"):
                    st.session_state['match_stats']['technical_faults'] = tf
                    st.session_state['match_stats']['missed_shots_wing'] = wm
                    st.toast("Data uppdaterad!")

        with tab2:
            st.markdown("### 📥 Importera från XPS / Profixio / TA")
            st.write("Ladda upp din exportfil (CSV, XML, JSON) för att automatiskt fylla dashboarden.")
            
            uploaded_file = st.file_uploader("Välj fil", type=['csv', 'xml', 'json'])
            
            if uploaded_file is not None:
                if st.button("Analysera Fil"):
                    with st.spinner("Tolkar matchdata..."):
                        new_stats = parse_uploaded_file(uploaded_file)
                        st.session_state['match_stats'] = new_stats
                        st.success("Import klar! Dashboarden är uppdaterad med data från filen.")
            
            st.info("ℹ️ Stödjer exportformat från: XPS Network, Sideline Sports, Profixio, SHF TA-system.")

    # --- ÖVRIGA FLIKAR ---
    elif menu == "📡 AI Session Architect":
        st.title("AI Session Architect")
        st.write("Här kan du bygga pass manuellt.")
        st.text_input("Vad vill du träna?")
        st.button("Skapa")

    elif menu == "🔴 Live Match":
        st.title("Live")
        st.write("Matchklocka och enkel stats-inmatning.")

# --- LOGIN ---
def login_screen():
    st.markdown("<br><br><h1 style='text-align:center;'>HANDBALL PRO AI</h1>", unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("<h3 style='text-align:center'>För Coacher</h3>", unsafe_allow_html=True)
        st.markdown("Planera, Analysera, Dominera.")
        if st.button("LOGGA IN (COACH)", use_container_width=True):
            st.session_state['role'] = "Coach"
            st.session_state['logged_in'] = True
            st.rerun()

    with col2:
        st.markdown("<h3 style='text-align:center'>För Spelare</h3>", unsafe_allow_html=True)
        st.markdown("Dina läxor, Video & Utveckling.")
        if st.button("LOGGA IN (SPELARE)", use_container_width=True):
            st.session_state['role'] = "Player"
            st.session_state['logged_in'] = True
            st.rerun()

if __name__ == "__main__":
    if st.session_state.get('logged_in'):
        main_app()
    else:
        login_screen()
