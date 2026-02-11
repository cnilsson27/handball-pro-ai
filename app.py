import streamlit as st
from supabase import create_client, Client
import pandas as pd
import datetime
import time
import random
import requests # Nytt bibliotek för att hämta hemsidor
# För riktig scraping behöver du: pip install beautifulsoup4
# from bs4 import BeautifulSoup 

# --- 1. KONFIGURATION & DESIGN ---
st.set_page_config(page_title="HANDBALL PRO AI", page_icon="🔥", layout="wide")

st.markdown("""
<style>
    .stApp { background: #0f172a; color: #f8fafc; font-family: 'Inter', sans-serif; }
    h1, h2, h3 { color: #fff; font-weight: 800; }
    .stat-box { background: #1e293b; padding: 20px; border-radius: 10px; border-left: 5px solid #EF4444; margin-bottom: 20px; }
    .drill-card { background: #1e293b; border: 1px solid #334155; padding: 20px; border-radius: 12px; margin-bottom: 20px; }
    .stButton>button { background: #2563EB; color: white; border: none; font-weight: bold; padding: 0.8rem; border-radius: 8px; width: 100%; transition: 0.3s; }
    .stButton>button:hover { background: #1d4ed8; transform: scale(1.01); }
    
    /* Player App Specifics */
    .player-card { background: #334155; border-radius: 15px; padding: 15px; margin-bottom: 15px; border-left: 5px solid #60A5FA; }
    
    /* Live Pulse Effect */
    @keyframes pulse {
        0% { box-shadow: 0 0 0 0 rgba(239, 68, 68, 0.7); }
        70% { box-shadow: 0 0 0 10px rgba(239, 68, 68, 0); }
        100% { box-shadow: 0 0 0 0 rgba(239, 68, 68, 0); }
    }
    .live-indicator {
        display: inline-block; width: 15px; height: 15px; background: #EF4444; border-radius: 50%;
        animation: pulse 2s infinite; margin-right: 10px;
    }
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
if 'role' not in st.session_state: st.session_state['role'] = None 
if 'shared_session' not in st.session_state: st.session_state['shared_session'] = None

if 'match_stats' not in st.session_state: 
    st.session_state['match_stats'] = {
        "technical_faults": 12,
        "missed_shots_wing": 8,
        "missed_shots_9m": 15,
        "defense_efficiency": "Low"
    }

# --- 3. DEN DATA-DRIVNA AI-MOTORN ---
def generate_data_driven_session(stats):
    """Analyserar matchdata och skapar ett 'Rehab-pass'."""
    session = []
    problems = []
    
    # Enkel AI-logik
    if stats['missed_shots_wing'] > 5: problems.append("Kantavslut")
    if stats['technical_faults'] > 10: problems.append("Passningssäkerhet")
    if stats['defense_efficiency'] == "Low": problems.append("Försvarssamarbete")
    
    main_focus = problems[0] if problems else "Generellt spel"
    
    # 1. Uppvärmning
    session.append({
        "time": "00-15", "type": "MENTAL UPPVÄRMNING",
        "title": "Fokus & Kommunikation",
        "desc": "Efter en match med många fel måste vi hitta lugnet.",
        "why": f"Vi hade {stats['technical_faults']} tekniska fel. Hitta tryggheten.",
        "video": "https://www.youtube.com/results?search_query=handball+passing+security+drills",
        "coach": "• Ögonkontakt innan pass."
    })
    
    # 2. Huvudfokus
    drill_title = "Grundträning"
    drill_desc = "Generell teknik."
    drill_vid = "https://www.youtube.com/results?search_query=handball+training"
    
    if main_focus == "Kantavslut":
        drill_title = "Kantskott: Vinkel & Ro"
        drill_desc = "Isolerad teknik från kanten."
        drill_vid = "https://www.youtube.com/results?search_query=handball+wing+shooting+technique"
    elif main_focus == "Försvarssamarbete":
        drill_title = "Försvar: Stöt & Säkra"
        drill_desc = "2 mot 2 i försvaret. Kommunikation."
        drill_vid = "https://www.youtube.com/results?search_query=handball+defense+collaboration"
        
    session.append({
        "time": "15-45", "type": "KORRIGERING",
        "title": drill_title, "desc": drill_desc,
        "why": f"Fokusområde: {main_focus}",
        "video": drill_vid, "coach": "• Kvalitet före fart."
    })
    
    return session, main_focus

# --- NY FUNKTION: IMPORT (FIL) ---
def parse_uploaded_file(uploaded_file):
    time.sleep(1.5) 
    return {
        "technical_faults": random.randint(5, 20),
        "missed_shots_wing": random.randint(2, 12),
        "missed_shots_9m": random.randint(5, 15),
        "defense_efficiency": "Low"
    }

# --- NY FUNKTION: LIVE URL SCRAPER (PROFIXIO) ---
def fetch_live_data(url):
    """
    Här skulle den riktiga web-scrapingen ske.
    Eftersom vi inte har en live-match just nu, simulerar vi en 'Live'-koppling.
    """
    # Exempel på hur man gör på riktigt:
    # response = requests.get(url)
    # soup = BeautifulSoup(response.text, 'html.parser')
    # score = soup.find('div', class_='match-score').text
    
    # SIMULERING FÖR DEMO:
    time.sleep(2) # Låtsas ladda från internet
    
    # Slumpa fram "Live"-data som om matchen pågår
    live_tech_faults = random.randint(8, 18)
    live_wing_miss = random.randint(3, 10)
    
    return {
        "technical_faults": live_tech_faults,
        "missed_shots_wing": live_wing_miss,
        "missed_shots_9m": random.randint(4, 12),
        "defense_efficiency": "Low" if live_tech_faults > 12 else "High",
        "live_score": f"{random.randint(20,30)} - {random.randint(20,30)}"
    }

# --- 4. HUVUDAPP ---
def main_app():
    
    # --- VY FÖR SPELARE (PLAYER APP) ---
    if st.session_state['role'] == "Player":
        st.title("📱 Min Handbollsapp")
        st.caption(f"Inloggad som: Spelare")
        
        if st.session_state['shared_session']:
            st.success("🔔 Coachen har skickat nytt material!")
            st.markdown("### 🎥 Kvällens Fokus")
            for block in st.session_state['shared_session']:
                with st.container():
                    st.markdown(f"<div class='player-card'>", unsafe_allow_html=True)
                    st.markdown(f"**{block['title']}**")
                    st.caption(block['why'])
                    st.link_button("▶️ Öppna Video", block['video'])
                    st.markdown("</div>", unsafe_allow_html=True)
        else:
            st.info("Inget nytt material.")
        
        if st.button("Logga ut"):
            st.session_state['logged_in'] = False
            st.rerun()
        return

    # --- VY FÖR COACH ---
    with st.sidebar:
        st.markdown("## 👋 Coach")
        menu = st.radio("MENY", ["🏠 Dashboard", "📡 AI Session Architect", "📊 Matchanalys", "🔴 Live Match"])
        st.divider()
        if st.button("Logga ut"):
            st.session_state['logged_in'] = False
            st.rerun()

    # --- DASHBOARD ---
    if menu == "🏠 Dashboard":
        st.title("Team Status")
        
        stats = st.session_state['match_stats']
        
        # Om vi har live-data, visa det snyggt
        if "live_score" in stats:
            st.markdown(f"""
            <div style="background:#1e293b; padding:15px; border-radius:10px; border: 2px solid #EF4444; text-align:center; margin-bottom:20px;">
                <span class="live-indicator"></span> <b style="color:#EF4444; font-size:1.2em;">LIVE FRÅN PROFIXIO</b>
                <h1 style="margin:0;">{stats['live_score']}</h1>
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown("### 📉 Analys")
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Tekniska Fel", stats['technical_faults'], "-3", delta_color="inverse")
        c2.metric("Missade Kant", stats['missed_shots_wing'], "-5", delta_color="inverse")
        c3.metric("Räddningar", "22%", "-10%")
        c4.metric("Anfall", "44%", "Lågt")
        
        st.markdown("---")
        
        st.info("💡 **AI-Analys:** Jag ser problem med statistiken. Vill du skapa ett pass?")
        
        if st.button("✨ Skapa 'Rehab-pass' baserat på data", type="primary"):
            st.session_state['auto_pass'], focus = generate_data_driven_session(st.session_state['match_stats'])
            st.success(f"Pass genererat med fokus: {focus}")
        
        if 'auto_pass' in st.session_state:
            st.markdown("### 📝 Passförslag")
            c_share1, c_share2 = st.columns([3, 1])
            with c_share2:
                if st.button("📲 Skicka till Spelare"):
                    st.session_state['shared_session'] = st.session_state['auto_pass']
                    st.toast("Skickat!", icon="✅")

            for block in st.session_state['auto_pass']:
                with st.container():
                    st.markdown(f"<div class='drill-card'>", unsafe_allow_html=True)
                    st.subheader(f"{block['time']} | {block['title']}")
                    st.caption(f"Fokus: {block['type']}")
                    st.write(block['desc'])
                    st.markdown(f"**Varför?** *{block['why']}*")
                    st.link_button("▶️ Se Video", block['video'])
                    st.markdown("</div>", unsafe_allow_html=True)

    # --- MATCHANALYS (MED LIVE URL) ---
    elif menu == "📊 Matchanalys":
        st.title("Data Import")
        
        tab1, tab2, tab3 = st.tabs(["✍️ Manuell", "📂 Fil-import", "🌐 Live Import (URL)"])
        
        # TAB 1: Manuell
        with tab1:
            st.write("Mata in manuellt.")
            with st.form("stats_form"):
                c1, c2 = st.columns(2)
                tf = c1.number_input("Tekniska Fel", 0, 50, st.session_state['match_stats']['technical_faults'])
                wm = c2.number_input("Missade Kant", 0, 50, st.session_state['match_stats']['missed_shots_wing'])
                if st.form_submit_button("Spara"):
                    st.session_state['match_stats'].update({"technical_faults": tf, "missed_shots_wing": wm})
                    st.toast("Sparat!")

        # TAB 2: Fil
        with tab2:
            st.markdown("### 📥 Ladda upp fil")
            uploaded_file = st.file_uploader("Välj fil (XPS/TA)", type=['csv', 'xml', 'json'])
            if uploaded_file and st.button("Analysera Fil"):
                with st.spinner("Tolkar data..."):
                    st.session_state['match_stats'] = parse_uploaded_file(uploaded_file)
                    st.success("Klar!")

        # TAB 3: LIVE URL (NYHET!)
        with tab3:
            st.markdown("### 🌐 Koppla mot Livescore")
            st.write("Klistra in länken till Profixio eller Förbundets livescore för att hämta data i realtid.")
            
            live_url = st.text_input("Match-URL:", placeholder="https://www.profixio.com/app/leagueid/match/...")
            
            if st.button("🔴 Hämta Live-data"):
                if live_url:
                    with st.spinner("Ansluter till matchserver..."):
                        # Här körs funktionen som 'skrapar' sidan
                        live_data = fetch_live_data(live_url)
                        st.session_state['match_stats'] = live_data
                        
                        st.success("Ansluten! Hämtade senaste statistiken.")
                        st.markdown(f"""
                        <div style="padding:15px; background:#1e293b; border-radius:10px; border:1px solid #334155;">
                            <h3>Live Status: {live_data['live_score']}</h3>
                            <p>Tekniska fel: <b>{live_data['technical_faults']}</b> | Missade kant: <b>{live_data['missed_shots_wing']}</b></p>
                            <small style='color:#EF4444;'>Data uppdateras inte automatiskt. Tryck på knappen igen för refresh.</small>
                        </div>
                        """, unsafe_allow_html=True)
                else:
                    st.warning("Klistra in en länk först.")

    # --- ÖVRIGA ---
    elif menu == "📡 AI Session Architect":
        st.title("AI Session Architect")
        st.write("Manuell planering.")
        st.text_input("Vad vill du träna?")
        st.button("Skapa")

    elif menu == "🔴 Live Match":
        st.title("Live")
        st.write("Egen live-rapportering.")

# --- LOGIN ---
def login_screen():
    st.markdown("<br><br><h1 style='text-align:center;'>HANDBALL PRO AI</h1>", unsafe_allow_html=True)
    col1, col2 = st.columns(2)
    with col1:
        if st.button("LOGGA IN (COACH)", use_container_width=True):
            st.session_state['role'] = "Coach"; st.session_state['logged_in'] = True; st.rerun()
    with col2:
        if st.button("LOGGA IN (SPELARE)", use_container_width=True):
            st.session_state['role'] = "Player"; st.session_state['logged_in'] = True; st.rerun()

if __name__ == "__main__":
    if st.session_state.get('logged_in'):
        main_app()
    else:
        login_screen()
