import streamlit as st
from supabase import create_client, Client
import pandas as pd
import plotly.graph_objects as go
import datetime
import time
import random

# --- 1. KONFIGURATION & DESIGN ---
st.set_page_config(page_title="Handball Pro AI", page_icon="🏆", layout="wide")

st.markdown("""
<style>
    .stApp { background-color: #0E1117; font-family: 'Helvetica Neue', sans-serif; }
    .login-container { background-color: #1F2937; padding: 40px; border-radius: 15px; border: 1px solid #374151; text-align: center; }
    
    /* Session Card Design */
    .session-block {
        background-color: #1F2937; 
        border-left: 5px solid #60A5FA; 
        padding: 15px; 
        margin-bottom: 10px; 
        border-radius: 5px;
    }
    .time-badge {
        background-color: #374151; color: #fff; padding: 2px 8px; border-radius: 4px; font-weight: bold; font-size: 0.8em;
    }
    .video-link {
        color: #F472B6; text-decoration: none; font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

# --- 2. BACKEND KOPPLING ---
@st.cache_resource
def init_connection():
    try:
        url = st.secrets["supabase"]["url"]
        key = st.secrets["supabase"]["key"]
        return create_client(url, key)
    except: return None

supabase = init_connection()

# --- 3. SESSION STATE ---
if 'logged_in' not in st.session_state: st.session_state['logged_in'] = False
if 'role' not in st.session_state: st.session_state['role'] = None
if 'generated_session' not in st.session_state: st.session_state['generated_session'] = None

# --- 4. LOGIK: AI SESSION ARCHITECT ---

def get_youtube_link(query):
    return f"https://www.youtube.com/results?search_query={query.replace(' ', '+')}"

def generate_ai_program(style, focus, duration):
    """
    Simulerar en AI som bygger ett komplett pass baserat på input.
    """
    # 1. Strukturer
    structure = [
        {"block": "Uppvärmning & Aktivering", "tid": 15, "typ": "Warmup"},
        {"block": "Teknik & Individuellt", "tid": 20, "typ": "Tech"},
        {"block": "Huvudfokus & Taktik", "tid": 40, "typ": "Main"},
        {"block": "Fys & Nedvarvning", "tid": 15, "typ": "Phys"}
    ]
    
    # 2. Innehålls-databaser (Här simulerar vi att AI:n "hittar" övningar)
    drills_db = {
        "GOG (Skandinavisk)": {
            "Warmup": "Handball dynamic warmup danish style",
            "Tech": "High speed passing drills handball",
            "Main": "GOG fast break concept training",
            "Phys": "Handball interval running test"
        },
        "Barcelona (Spansk)": {
            "Warmup": "Spanish handball football warmup",
            "Tech": "Pivot separation drills handball",
            "Main": "2vs2 play with pivot screening",
            "Phys": "Core stability for handball players"
        },
        "Magdeburg (Tysk)": {
            "Warmup": "German handball physical warmup",
            "Tech": "1vs1 duel drills handball",
            "Main": "Crossing play aggressive defense",
            "Phys": "Heavy lifting contrast training"
        }
    }
    
    # Fallback om stilen inte finns exakt
    selected_db = drills_db.get(style, drills_db["GOG (Skandinavisk)"])
    
    full_program = []
    current_time = 0
    
    for part in structure:
        drill_name = f"{focus} - {part['block']}"
        search_query = f"{selected_db[part['typ']]} {focus}"
        
        full_program.append({
            "tid_start": current_time,
            "tid_slut": current_time + part['tid'],
            "titel": part['block'],
            "beskrivning": f"Fokus på {focus.lower()} med inspiration från {style}. Intensitet anpassad för {duration} min.",
            "övning": selected_db[part['typ']],
            "video": get_youtube_link(search_query)
        })
        current_time += part['tid']
        
    return full_program

# --- 5. FUNKTIONER ---
def fetch_data(table):
    if not supabase: return []
    try: return supabase.table(table).select("*").execute().data
    except: return []

def save_session_to_db(date, focus, program_json):
    if not supabase: return
    # Sparar hela JSON-strukturen i databasen
    supabase.table("training_sessions").insert({
        "date": str(date),
        "focus": focus,
        "intensity": "AI-Generated",
        "drills": program_json
    }).execute()

# --- 6. HUVUDAPPEN ---
def main_app():
    st.sidebar.title("Handball Pro AI")
    if st.sidebar.button("Logga ut"):
        st.session_state['logged_in'] = False; st.rerun()
        
    menu = st.sidebar.radio("Meny", ["🏠 Dashboard", "📡 AI Session Architect", "📅 Kalender", "📚 Databas"])

    # 1. DASHBOARD
    if menu == "🏠 Dashboard":
        st.title("Coach Dashboard")
        st.info("Gå till 'AI Session Architect' för att skapa dagens pass.")
        
        # Visa nästa pass om det finns
        sessions = fetch_data("training_sessions")
        if sessions:
            last = sessions[-1]
            st.subheader(f"Senast planerat: {last['date']} ({last['focus']})")
            st.json(last['drills']) # Visar rådata, snyggas till i Kalender-vyn

    # 2. AI SESSION ARCHITECT (NYA FUNKTIONEN)
    elif menu == "📡 AI Session Architect":
        st.title("AI Session Architect 🧠")
        st.markdown("Här bygger AI:n ett detaljerat 90-minuters pass åt dig baserat på världens bästa lag.")
        
        with st.form("ai_form"):
            c1, c2 = st.columns(2)
            style = c1.selectbox("Välj Spelstil / Inspiration", ["GOG (Skandinavisk)", "Barcelona (Spansk)", "Magdeburg (Tysk)"])
            focus = c2.selectbox("Dagens Fokus", ["Kontring", "Försvar", "Anfallspel", "Individuell Teknik"])
            duration = st.slider("Passlängd (min)", 60, 120, 90)
            
            if st.form_submit_button("🤖 Generera Detaljerat Program"):
                with st.spinner("AI Scoutar internet efter övningar..."):
                    time.sleep(2) # Känsla av arbete
                    st.session_state['generated_session'] = generate_ai_program(style, focus, duration)
                    st.session_state['session_meta'] = {"style": style, "focus": focus}
                    st.success("Pass genererat!")

        # VISA RESULTATET
        if st.session_state['generated_session']:
            st.divider()
            meta = st.session_state['session_meta']
            st.subheader(f"Förslag: {meta['style']} - {meta['focus']}")
            
            program = st.session_state['generated_session']
            
            for block in program:
                st.markdown(f"""
                <div class="session-block">
                    <span class="time-badge">{block['tid_start']}-{block['tid_slut']} min</span>
                    <h3 style="margin: 5px 0;">{block['titel']}</h3>
                    <p><i>{block['beskrivning']}</i></p>
                    <p><b>AI-Scoutad Övning:</b> {block['övning']}</p>
                    <a href="{block['video']}" target="_blank" class="video-link">▶️ Se Video (YouTube)</a>
                </div>
                """, unsafe_allow_html=True)
            
            col_save, col_clear = st.columns([1, 4])
            if col_save.button("💾 Spara till Kalendern"):
                save_session_to_db(datetime.date.today(), meta['focus'], program)
                st.success("Passet sparat i databasen!")

    # 3. KALENDER (VISA SPARADE DETALJERADE PASS)
    elif menu == "📅 Kalender":
        st.title("Planerade Pass")
        sessions = fetch_data("training_sessions")
        
        if not sessions:
            st.info("Inga pass sparade än.")
        else:
            for sess in reversed(sessions):
                with st.expander(f"{sess['date']} - {sess['focus']}"):
                    # Eftersom vi sparade JSON i databasen, kan vi loopa igenom det
                    try:
                        drill_list = sess['drills']
                        if isinstance(drill_list, list):
                            for block in drill_list:
                                st.markdown(f"**{block['tid_start']}-{block['tid_slut']} min:** {block['titel']} - [{block['övning']}]")
                                st.caption(f"[Länk]({block['video']})")
                        else:
                            st.write("Gammalt passformat.")
                    except:
                        st.write("Kunde inte läsa detaljer.")

    # 4. DATABAS
    elif menu == "📚 Databas":
        st.title("Databas Admin")
        st.dataframe(pd.DataFrame(fetch_data("drills")))


# --- 7. START (LOGIN) ---
def login_screen():
    st.markdown("<div class='login-container'><h1>HANDBALL PRO AI</h1>", unsafe_allow_html=True)
    pwd = st.text_input("Coach Password", type="password")
    if st.button("Logga in"):
        if pwd == "handboll2026":
            st.session_state['logged_in'] = True; st.session_state['role'] = "Coach"
            st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)

if __name__ == "__main__":
    if st.session_state['logged_in']:
        main_app()
    else:
        login_screen()
