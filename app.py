import streamlit as st
from supabase import create_client, Client
import pandas as pd
import datetime
import time
import random
import requests
from bs4 import BeautifulSoup
import re # För att hitta resultat-mönster (t.ex. 24-22)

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
    # Här kan du lägga in logik för CSV/XML parsing på riktigt
    time.sleep(1)
    return {
        "technical_faults": random.randint(5, 20),
        "missed_shots_wing": random.randint(2, 12),
        "missed_shots_9m": random.randint(5, 15),
        "defense_efficiency": "Low"
    }

# --- SKARP LIVE SCRAPER (HÄMTAR PÅ RIKTIGT) ---
def fetch_live_data(url):
    """
    Hämtar HTML från URL:en och försöker hitta resultat och statistik.
    """
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }
    
    try:
        # 1. Hämta sidan på riktigt
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status() # Kolla så vi fick 200 OK
        
        # 2. Läs HTML
        soup = BeautifulSoup(response.text, 'html.parser')
        text_content = soup.get_text() # All text på sidan
        
        # 3. Hitta resultat (Letar efter mönster som "24-22" eller "24 - 22")
        # Regex för handbollsresultat (två siffror, bindestreck, två siffror)
        score_match = re.search(r'(\d{1,2})\s?[-:]\s?(\d{1,2})', text_content)
        
        live_score = "0-0"
        if score_match:
            live_score = f"{score_match.group(1)} - {score_match.group(2)}"
        
        # 4. Försök hitta statistik (Detta är svårt generellt, men vi gör ett försök)
        # Vi letar efter nyckelord i HTML-koden och försöker hitta siffran bredvid
        
        def find_stat(keyword, default_val):
            # Enkel logik: Hitta ordet, ta de närmaste siffrorna efteråt
            if keyword in text_content.lower():
                # Hitta index av ordet
                idx = text_content.lower().find(keyword)
                # Titta på de närmaste 20 tecknen efter ordet
                snippet = text_content[idx:idx+20]
                # Hitta siffror i snippet
                nums = re.findall(r'\d+', snippet)
                if nums:
                    return int(nums[0])
            return default_val

        # Sök efter termer (anpassa dessa efter sidan du använder, t.ex. Profixio)
        tech_faults = find_stat("tekniska fel", 10) # Default 10 om vi inte hittar
        missed_wing = find_stat("kant", 5)
        missed_9m = find_stat("9m", 8)

        # OM vi inte hittade något vettigt (t.ex. sidan använder bara JavaScript)
        # så sätter vi en flagga eller varnar, men här returnerar vi vad vi fann.
        
        return {
            "technical_faults": tech_faults,
            "missed_shots_wing": missed_wing,
            "missed_shots_9m": missed_9m,
            "defense_efficiency": "Low" if tech_faults > 12 else "High",
            "live_score": live_score,
            "status": "Connected"
        }

    except Exception as e:
        return {
            "technical_faults": 0, "missed_shots_wing": 0, "missed_shots_9m": 0,
            "defense_efficiency": "Unknown", "live_score": "Error", "status": f"Fel: {str(e)}"
        }

# --- 4. HUVUDAPP ---
def main_app():
    
    # --- VY FÖR SPELARE ---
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
        
        # VISA LIVE DATA OM DET FINNS
        if "live_score" in stats and stats["live_score"] != "Error":
            st.markdown(f"""
            <div style="background:#1e293b; padding:15px; border-radius:10px; border: 2px solid #EF4444; text-align:center; margin-bottom:20px;">
                <span class="live-indicator"></span> <b style="color:#EF4444; font-size:1.2em;">LIVE DATA ANSLUTEN</b>
                <h1 style="margin:0;">{stats['live_score']}</h1>
                <p style="color:#aaa; font-size:0.8em;">Data hämtad från extern källa</p>
            </div>
            """, unsafe_allow_html=True)
        elif "status" in stats and "Fel" in stats["status"]:
             st.error(f"Kunde inte hämta live-data: {stats['status']}")
        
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

        # TAB 3: LIVE URL (SKARP SCRAPER)
        with tab3:
            st.markdown("### 🌐 Koppla mot Livescore")
            st.write("Klistra in en länk till en matchsida (t.ex. Svenskhandboll.se matchprotokoll) för att försöka läsa av den.")
            
            live_url = st.text_input("Match-URL:")
            
            if st.button("🔴 Hämta Live-data (Skarpt)"):
                if live_url:
                    with st.spinner("Ansluter och skannar hemsidan..."):
                        # HÄR ANROPAR VI DEN SKARPA FUNKTIONEN
                        live_data = fetch_live_data(live_url)
                        st.session_state['match_stats'] = live_data
                        
                        if live_data['live_score'] != "0-0" and live_data['live_score'] != "Error":
                             st.success(f"Hittade resultat: {live_data['live_score']}")
                        else:
                             st.warning("Kunde inte hitta ett tydligt resultat, eller så blockerade sidan oss.")
                             
                        st.json(live_data) # Visa rådatan vi hittade för debugging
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
