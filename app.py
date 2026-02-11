import streamlit as st
from supabase import create_client, Client
import pandas as pd
import plotly.graph_objects as go
import datetime
import time
import random

# --- 1. KONFIGURATION & DESIGN ---
st.set_page_config(page_title="Handball Pro AI", page_icon="🏆", layout="wide")

# Avancerad CSS för Premium-känsla och Dark Mode
st.markdown("""
<style>
    .stApp { background-color: #0E1117; font-family: 'Helvetica Neue', sans-serif; }
    
    /* Login Box */
    .login-container { background-color: #1F2937; padding: 40px; border-radius: 15px; border: 1px solid #374151; text-align: center; }
    
    /* Dashboard Cards */
    .card { background-color: #1F2937; padding: 20px; border-radius: 10px; border-left: 5px solid #3B82F6; margin-bottom: 10px; }
    .card-red { border-left: 5px solid #EF4444; }
    .card-green { border-left: 5px solid #10B981; }
    .card-gold { border-left: 5px solid #F59E0B; }
    
    /* Match Center (iPad) */
    .scoreboard { font-size: 3rem; font-weight: 900; text-align: center; background: #111827; padding: 20px; border-radius: 15px; color: #60A5FA; border: 2px solid #374151; }
    
    /* AI Scout */
    .scout-badge { background-color: #8B5CF6; color: white; padding: 2px 6px; border-radius: 4px; font-size: 0.7em; }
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

# --- 3. SESSION STATE INIT ---
if 'logged_in' not in st.session_state: st.session_state['logged_in'] = False
if 'role' not in st.session_state: st.session_state['role'] = None
if 'match_log' not in st.session_state: st.session_state['match_log'] = []
if 'home_score' not in st.session_state: st.session_state['home_score'] = 0
if 'away_score' not in st.session_state: st.session_state['away_score'] = 0

# --- 4. FUNKTIONER (LOGIK) ---

def fetch_data(table):
    if not supabase: return []
    try: return supabase.table(table).select("*").execute().data
    except: return []

def add_drill_db(name, category, desc, url, source="Coach"):
    if not supabase: return
    supabase.table("drills").insert({"name": name, "category": category, "description": desc, "video_url": url, "source": source}).execute()

def update_player_status(name, wellness, status):
    supabase.table("players").update({"wellness": wellness, "status": status}).eq("name", name).execute()

# Taktiktavla (Plotly)
def draw_court(tactic_name):
    fig = go.Figure()
    # Plan
    fig.add_shape(type="rect", x0=0, y0=0, x1=20, y1=15, line=dict(color="white", width=2), fillcolor="#1F2937")
    fig.add_shape(type="circle", x0=4, y0=-6, x1=16, y1=6, line_color="red", line_width=2) # 6m
    fig.add_shape(type="circle", x0=1, y0=-9, x1=19, y1=9, line_color="white", line_dash="dash") # 9m
    # Mål
    fig.add_shape(type="rect", x0=8.5, y0=-1, x1=11.5, y1=0, fillcolor="#FACC15")
    
    # Spelare (Exempel för växel)
    if tactic_name == "Växel":
        fig.add_trace(go.Scatter(x=[6, 10], y=[11, 12], mode='markers+text', text=['V9', 'M9'], marker=dict(size=20, color='blue')))
        fig.add_annotation(x=10, y=9, ax=6, ay=11, showarrow=True, arrowcolor="orange") # Pil
        
    fig.update_layout(xaxis=dict(visible=False, range=[0,20]), yaxis=dict(visible=False, range=[-2,16]), 
                      margin=dict(l=0, r=0, t=30, b=0), height=400, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      title=f"Taktik: {tactic_name}")
    return fig

# Smart Planering (Tapering)
def generate_smart_week(match_day, focus):
    days = ["Måndag", "Tisdag", "Onsdag", "Torsdag", "Fredag", "Lördag", "Söndag"]
    match_idx = {"Måndag":0, "Tisdag":1, "Onsdag":2, "Torsdag":3, "Fredag":4, "Lördag":5, "Söndag":6, "Ingen match":-1}.get(match_day)
    
    schedule = []
    for i, day in enumerate(days):
        intensity = "Medel"
        content = "Teknik & Grundspel"
        css = "card"
        
        if i == match_idx:
            intensity = "MATCH"
            content = "Samling, Taktik, Matchspel"
            css = "card-gold"
        elif i == (match_idx - 1) % 7: # Dagen innan
            intensity = "Låg"
            content = "Förberedelse, Taktisk genomgång, Aktivering"
            css = "card-green"
        elif i == (match_idx - 2) % 7 or i == (match_idx - 3) % 7: # 2-3 dagar innan
            intensity = "Hög"
            content = f"Tuff Fys + {focus} i högt tempo"
            css = "card-red"
        elif match_idx != -1 and i == (match_idx + 1) % 7: # Dagen efter
            intensity = "Återhämtning"
            content = "Rörlighet, Videoanalys, Rehab"
            css = "card-green"
            
        schedule.append({"Dag": day, "Intensitet": intensity, "Innehåll": content, "CSS": css})
    return schedule

# AI Scout Simulator
def run_ai_scout():
    trends = ["GOG Kontring", "Magdeburg 1vs1", "Barca Linjespel", "Kielce Defense"]
    return f"{random.choice(trends)} 2026"

# --- 5. LOGIN SKÄRM ---
def login_screen():
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown("<h1 style='text-align: center; color: #60A5FA;'>HANDBALL PRO AI</h1>", unsafe_allow_html=True)
        st.markdown("<div class='login-container'>", unsafe_allow_html=True)
        
        tab1, tab2 = st.tabs(["COACH", "SPELARE"])
        with tab1:
            pwd = st.text_input("Lösenord", type="password")
            if st.button("Logga in (Coach)"):
                if pwd == "handboll2026": # Lösenordet
                    st.session_state['logged_in'] = True; st.session_state['role'] = "Coach"; st.session_state['user'] = "Coach"
                    st.rerun()
        with tab2:
            players = fetch_data("players")
            if players:
                p_names = [p['name'] for p in players]
                who = st.selectbox("Välj profil", p_names)
                if st.button("Logga in"):
                    st.session_state['logged_in'] = True; st.session_state['role'] = "Player"; st.session_state['user'] = who
                    st.rerun()
            else: st.warning("Inga spelare i databasen.")
        st.markdown("</div>", unsafe_allow_html=True)

# --- 6. HUVUDAPPEN (EFTER LOGIN) ---
def main_app():
    # SIDOMENY
    st.sidebar.title(f"Inloggad: {st.session_state['user']}")
    if st.sidebar.button("Logga ut"):
        st.session_state['logged_in'] = False; st.rerun()
    
    # Menyval baserat på roll
    if st.session_state['role'] == "Coach":
        menu = st.sidebar.radio("Meny", ["🏠 Dashboard", "📅 Planering (AI)", "🔴 Live Match Center", "⚔️ Taktik & Video", "📡 AI Scout", "📚 Databas"])
    else:
        menu = st.sidebar.radio("Meny", ["🏠 Min Status", "📅 Veckoschema"])

    # --- VYER ---
    
    # 1. DASHBOARD
    if menu == "🏠 Dashboard" and st.session_state['role'] == "Coach":
        st.title("Coach Dashboard")
        players = fetch_data("players")
        c1, c2, c3 = st.columns(3)
        risk = len([p for p in players if p['wellness'] < 5])
        c1.metric("Trupp Wellness", f"{risk} i riskzon", delta_color="inverse")
        c2.metric("Övningar", len(fetch_data("drills")))
        c3.metric("Senaste Match", "Vinst 28-25")

    # 2. PLANERING (DEN SMARTA)
    elif menu == "📅 Planering (AI)":
        st.title("Smart Kalender 🧠")
        c1, c2 = st.columns(2)
        match_day = c1.selectbox("Matchdag?", ["Lördag", "Söndag", "Fredag", "Ingen match"])
        focus = c2.selectbox("Fokus", ["Försvar", "Anfall", "Kontring"])
        
        if st.button("Generera Smart-Vecka"):
            plan = generate_smart_week(match_day, focus)
            
            st.write("---")
            # Visa kalenderkort
            cols = st.columns(4)
            cols2 = st.columns(4)
            all_cols = cols + cols2
            
            for i, day in enumerate(plan):
                with all_cols[i]:
                    st.markdown(f"""
                    <div class="{day['CSS']}">
                        <h3>{day['Dag']}</h3>
                        <b>{day['Intensitet']}</b><br>
                        <small>{day['Innehåll']}</small>
                    </div>
                    """, unsafe_allow_html=True)

    # 3. LIVE MATCH CENTER (IPAD)
    elif menu == "🔴 Live Match Center":
        st.title("Live Match Center")
        
        c1, c2, c3 = st.columns([1, 2, 1])
        with c1: 
            if st.button("MOTSTÅNDARE +1"): st.session_state['away_score'] += 1; st.rerun()
        with c2: st.markdown(f"<div class='scoreboard'>VI {st.session_state['home_score']} - {st.session_state['away_score']} DOM</div>", unsafe_allow_html=True)
        
        st.write("---")
        players = fetch_data("players")
        if players:
            # Action-knappar för spelare
            cols = st.columns(3)
            for i, p in enumerate(players):
                with cols[i % 3]:
                    st.markdown(f"**{p['name']}**")
                    b1, b2 = st.columns(2)
                    if b1.button("⚽ MÅL", key=f"g_{p['id']}"):
                        st.session_state['home_score'] += 1
                        st.session_state['match_log'].append(f"MÅL: {p['name']}")
                        st.rerun()
                    if b2.button("❌ MISS", key=f"m_{p['id']}"):
                        st.session_state['match_log'].append(f"MISS: {p['name']}")

        with st.expander("Logg"):
            st.write(st.session_state['match_log'])

    # 4. TAKTIK & VIDEO
    elif menu == "⚔️ Taktik & Video":
        st.title("Taktikrummet")
        t1, t2 = st.tabs(["Taktiktavla", "Videobibliotek"])
        with t1:
            val = st.selectbox("Visa spel", ["Växel", "Japansk", "Övergång"])
            st.plotly_chart(draw_court(val))
        with t2:
            st.info("Här visas videor från Supabase-databasen.")
            drills = fetch_data("drills")
            for d in drills:
                if d['video_url']: st.markdown(f"**{d['name']}**: [Länk]({d['video_url']})")

    # 5. AI SCOUT
    elif menu == "📡 AI Scout":
        st.title("AI Scout 📡")
        if st.button("Scanna Internet"):
            with st.spinner("Letar trender..."):
                time.sleep(1)
                fynd = run_ai_scout()
            st.success(f"Hittade: {fynd}")
            if st.button(f"Spara '{fynd}' till Databas"):
                add_drill_db(fynd, "Elite", "AI Scoutad", "https://youtube.com", "AI Scout")
                st.success("Sparad!")

    # 6. DATABAS & TRUPP (ADMIN)
    elif menu == "📚 Databas":
        st.title("Databas Admin")
        t1, t2 = st.tabs(["Övningar", "Spelare"])
        with t1:
            st.dataframe(pd.DataFrame(fetch_data("drills")))
            with st.form("new_drill"):
                n = st.text_input("Namn"); c = st.selectbox("Kat", ["Anfall", "Försvar"]); d = st.text_input("Beskrivning"); u = st.text_input("URL")
                if st.form_submit_button("Lägg till"): add_drill_db(n, c, d, u); st.rerun()
        with t2:
            st.dataframe(pd.DataFrame(fetch_data("players")))
            # Lägg till spelare kod här...

    # --- SPELARVYER ---
    elif menu == "🏠 Min Status":
        st.title(f"Hej {st.session_state['user']}")
        with st.form("stat"):
            w = st.slider("Wellness (1-10)", 1, 10, 8)
            s = st.selectbox("Status", ["Frisk", "Skadad"])
            if st.form_submit_button("Skicka"):
                update_player_status(st.session_state['user'], w, s)
                st.success("Tack!")

# --- 7. KÖR ---
if __name__ == "__main__":
    if st.session_state['logged_in']:
        main_app()
    else:
        login_screen()
