import streamlit as st
from supabase import create_client, Client
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import datetime
import time
import random
import json

# --- 1. KONFIGURATION & EXTREM DESIGN ---
st.set_page_config(page_title="HANDBALL PRO X", page_icon="🔥", layout="wide")

# CSS: Modern, Glassmorphism & Neon
st.markdown("""
<style>
    /* Bakgrund & Font */
    .stApp {
        background: linear-gradient(to bottom right, #0f172a, #1e1b4b);
        font-family: 'Inter', sans-serif;
        color: #f8fafc;
    }
    
    /* Titlar */
    h1, h2, h3 { font-weight: 800; letter-spacing: -1px; }
    h1 { background: -webkit-linear-gradient(45deg, #60A5FA, #A78BFA); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }

    /* Kort-design (Glassmorphism) */
    .glass-card {
        background: rgba(30, 41, 59, 0.7);
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 16px;
        padding: 24px;
        margin-bottom: 20px;
        box-shadow: 0 4px 30px rgba(0, 0, 0, 0.3);
        transition: transform 0.2s;
    }
    .glass-card:hover { transform: translateY(-2px); border-color: rgba(96, 165, 250, 0.5); }

    /* Specifika kort */
    .card-match { border-left: 5px solid #F59E0B; }
    .card-fys { border-left: 5px solid #EF4444; }
    .card-green { border-left: 5px solid #10B981; }

    /* Knappar */
    .stButton>button {
        background: linear-gradient(90deg, #2563EB, #4F46E5);
        color: white;
        border: none;
        border-radius: 8px;
        font-weight: 600;
        padding: 0.75rem 1rem;
        transition: all 0.3s ease;
    }
    .stButton>button:hover { box-shadow: 0 0 15px rgba(59, 130, 246, 0.6); }
    
    /* Login Box */
    .login-box {
        max-width: 400px;
        margin: 100px auto;
        padding: 40px;
        background: rgba(17, 24, 39, 0.9);
        border-radius: 20px;
        border: 1px solid #374151;
        text-align: center;
        box-shadow: 0 0 50px rgba(37, 99, 235, 0.2);
    }

    /* Scoreboard */
    .scoreboard {
        font-family: 'Courier New', monospace;
        font-size: 4rem;
        font-weight: 900;
        text-align: center;
        background: #000;
        color: #22c55e;
        padding: 20px;
        border-radius: 10px;
        border: 2px solid #333;
        text-shadow: 0 0 10px #22c55e;
    }
    
    /* Chatt */
    .chat-bubble-coach { background: #1e40af; padding: 10px 15px; border-radius: 15px 15px 0 15px; margin: 5px 0; text-align: right; float: right; clear: both; max-width: 70%; }
    .chat-bubble-player { background: #374151; padding: 10px 15px; border-radius: 15px 15px 15px 0; margin: 5px 0; text-align: left; float: left; clear: both; max-width: 70%; }
    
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
if 'chat_history' not in st.session_state: st.session_state['chat_history'] = [{"user":"Coach","msg":"Välkomna till nya säsongen! 🚀"}]
if 'match_log' not in st.session_state: st.session_state['match_log'] = []
if 'home_score' not in st.session_state: st.session_state['home_score'] = 0
if 'away_score' not in st.session_state: st.session_state['away_score'] = 0

# --- 3. DATA & LOGIK (ALLA FUNKTIONER TILLBAKA) ---

def fetch_data(table):
    if not supabase: return []
    try: return supabase.table(table).select("*").execute().data
    except: return []

# FYS-GENERATOR (TILLBAKA!)
def generate_gym_program(phase):
    program = []
    if phase == "Uppbyggnad":
        reps = "4x8-10 (Hypertrofi)"
        focus = "Bygga muskelmassa & Grundstyrka"
        exercises = ["Knäböj", "Bänkpress", "Marklyft", "Chins", "Militärpress"]
    elif phase == "Maxstyrka":
        reps = "5x3-5 (Tungt)"
        focus = "Nervsystem & Maxkraft"
        exercises = ["Tung Knäböj", "Smalbänk", "Frivändningar", "Tung Rodd"]
    else: # In-season
        reps = "3x4-6 (Explosivt)"
        focus = "Bibehålla styrka & Explosivitet"
        exercises = ["Boxhopp", "Squat Jumps", "Kast med medicinboll", "Enbensböj"]
    
    for ex in exercises:
        program.append({"Övning": ex, "Reps": reps, "Kategori": "Basövning"})
    return program, focus

# FÖRSÄSONG (TILLBAKA!)
def generate_preseason_plan(weeks):
    plan = []
    for w in range(1, weeks+1):
        if w <= weeks // 3: phase = "Grundfys (Löpning + Volym)"
        elif w <= (weeks // 3)*2: phase = "Tung Styrka & Tröskel"
        else: phase = "Explosivitet & Matchspel"
        plan.append({"Vecka": w, "Fokus": phase})
    return plan

# AI SESSION ARCHITECT (DETALJERAD)
def generate_detailed_session(style, focus):
    # Struktur
    blocks = [
        {"time": "00-15", "name": "Uppvärmning", "type": "Warmup"},
        {"time": "15-35", "name": "Teknik", "type": "Tech"},
        {"time": "35-75", "name": "Huvudmoment", "type": "Main"},
        {"time": "75-90", "name": "Fys & Avslut", "type": "Phys"}
    ]
    # Databas
    db = {
        "GOG": {"Warmup": "Danish flow warm-up", "Tech": "High speed passing", "Main": "Fast break concept", "Phys": "Interval running"},
        "Barca": {"Warmup": "Football handball", "Tech": "Pivot separation", "Main": "2vs2 screening", "Phys": "Core stability"},
        "Magdeburg": {"Warmup": "Physical contact", "Tech": "1vs1 duels", "Main": "Crossing play", "Phys": "Contrast training"}
    }
    sel = db.get(style, db["GOG"])
    res = []
    for b in blocks:
        query = f"handball {sel[b['type']]} {focus}"
        res.append({**b, "drill": sel[b['type']], "video": f"https://www.youtube.com/results?search_query={query.replace(' ','+')}"})
    return res

# TAKTIK (PLOTLY)
def draw_court(tactic):
    fig = go.Figure()
    fig.add_shape(type="rect", x0=0, y0=0, x1=20, y1=15, line=dict(color="rgba(255,255,255,0.5)", width=2), fillcolor="rgba(30,41,59,0.0)")
    fig.add_shape(type="circle", x0=4, y0=-6, x1=16, y1=6, line_color="#EF4444", line_width=2)
    fig.add_shape(type="rect", x0=8.5, y0=-1, x1=11.5, y1=0, fillcolor="#FACC15")
    
    # Exempelspelare
    if tactic == "Växel":
        fig.add_trace(go.Scatter(x=[6, 10], y=[11, 12], mode='markers+text', text=['V9', 'M9'], marker=dict(size=25, color='#3B82F6')))
        fig.add_annotation(x=10, y=9, ax=6, ay=11, arrowcolor="#F59E0B", arrowwidth=2, arrowsize=1.5)
        
    fig.update_layout(xaxis=dict(visible=False, range=[0,20]), yaxis=dict(visible=False, range=[-2,16]), 
                      height=400, margin=dict(l=0,r=0,t=10,b=0), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      font=dict(color="white"))
    return fig

# --- 4. LOGIN SYSTEM ---
def login_screen():
    st.markdown("<br><br>", unsafe_allow_html=True)
    c1, c2, c3 = st.columns([1, 1, 1])
    with c2:
        st.markdown("""
        <div class="login-box">
            <h1 style='font-size: 3rem;'>HANDBALL<br><span style='color:#60A5FA'>PRO X</span></h1>
            <p style='color:#94A3B8'>Elite Performance Platform</p>
        </div>
        """, unsafe_allow_html=True)
        
        tab_coach, tab_player = st.tabs(["🔒 COACH ACCESS", "🏃 PLAYER ACCESS"])
        
        with tab_coach:
            pwd = st.text_input("Lösenord", type="password", key="cpwd")
            if st.button("LOGGA IN COACH", use_container_width=True):
                if pwd == "handboll2026": # Lösenord
                    st.session_state['logged_in']=True; st.session_state['role']="Coach"; st.session_state['user']="Head Coach"
                    st.rerun()
        
        with tab_player:
            players = fetch_data("players")
            if players:
                who = st.selectbox("Välj din profil", [p['name'] for p in players])
                if st.button("LOGGA IN SPELARE", use_container_width=True):
                    st.session_state['logged_in']=True; st.session_state['role']="Player"; st.session_state['user']=who
                    st.rerun()

# --- 5. MAIN APPLICATION ---
def main_app():
    # --- SIDEBAR DESIGN ---
    with st.sidebar:
        st.markdown(f"## 👋 {st.session_state['user']}")
        st.markdown(f"<span style='color:#94A3B8; font-size:0.8em'>ROLL: {st.session_state['role'].upper()}</span>", unsafe_allow_html=True)
        st.divider()
        
        if st.session_state['role'] == "Coach":
            menu = st.radio("MENY", [
                "🏠 Dashboard", 
                "📡 AI Session Architect", 
                "🏋️ Performance Center", 
                "🔴 Live Match", 
                "⚔️ Taktik & Video",
                "💬 Team Hub",
                "👥 Trupp & Admin"
            ])
        else:
            menu = st.radio("MENY", ["🏠 Min Status", "📅 Veckans Pass", "💬 Team Hub"])
        
        st.divider()
        if st.button("LOGGA UT"):
            st.session_state['logged_in']=False; st.rerun()

    # --- VYER ---

    # 1. DASHBOARD
    if menu == "🏠 Dashboard" and st.session_state['role'] == "Coach":
        st.markdown("# Dashboard")
        
        # Snygga kort i grid
        c1, c2, c3, c4 = st.columns(4)
        pl = fetch_data("players")
        skadade = len([p for p in pl if p['status'] != 'Frisk'])
        
        c1.markdown(f"""<div class="glass-card card-match"><h3>Nästa Match</h3><h2 style='color:#F59E0B'>Lör 15:00</h2><p>vs Sävehof</p></div>""", unsafe_allow_html=True)
        c2.markdown(f"""<div class="glass-card card-fys"><h3>Skador</h3><h2 style='color:#EF4444'>{skadade} st</h2><p>Behöver rehab</p></div>""", unsafe_allow_html=True)
        c3.markdown(f"""<div class="glass-card card-green"><h3>Truppform</h3><h2 style='color:#10B981'>8.4</h2><p>Snitt Wellness</p></div>""", unsafe_allow_html=True)
        c4.markdown(f"""<div class="glass-card"><h3>Övningar</h3><h2>{len(fetch_data("drills"))}</h2><p>I databasen</p></div>""", unsafe_allow_html=True)
        
        st.subheader("Senaste Händelser")
        st.info("💬 Liam: 'Kommer sent till träningen idag.' (20 min sen)")

    # 2. AI SESSION ARCHITECT (DETALJERAD PLANERING)
    elif menu == "📡 AI Session Architect":
        st.markdown("# AI Session Architect 🧠")
        st.caption("Skapa detaljerade 90-minuterspass med ett klick.")
        
        with st.container(border=True):
            c1, c2 = st.columns(2)
            style = c1.selectbox("Spelstil", ["GOG", "Barca", "Magdeburg"])
            focus = c2.selectbox("Huvudfokus", ["Kontring", "Försvar", "Anfall"])
            if st.button("🚀 GENERERA PASS", use_container_width=True):
                st.session_state['gen_session'] = generate_detailed_session(style, focus)
        
        if 'gen_session' in st.session_state:
            st.markdown("---")
            for block in st.session_state['gen_session']:
                st.markdown(f"""
                <div class="glass-card">
                    <div style="display:flex; justify-content:space-between;">
                        <h3>{block['name']}</h3>
                        <span style="background:#333; padding:5px 10px; border-radius:5px;">{block['time']} min</span>
                    </div>
                    <p style="color:#94A3B8">Typ: {block['type']} | Drill: <b>{block['drill']}</b></p>
                    <a href="{block['video']}" target="_blank" style="color:#60A5FA;">▶️ Se Video</a>
                </div>
                """, unsafe_allow_html=True)

    # 3. PERFORMANCE CENTER (FYS & FÖRSÄSONG TILLBAKA!)
    elif menu == "🏋️ Performance Center":
        st.markdown("# Performance Center 💪")
        t1, t2 = st.tabs(["GYM PROGRAM", "FÖRSÄSONGSPLANERING"])
        
        with t1:
            st.subheader("Skapa Gympass")
            phase = st.selectbox("Säsongsfas", ["Uppbyggnad", "Maxstyrka", "In-season"])
            if st.button("Generera Fys"):
                prog, foc = generate_gym_program(phase)
                st.success(f"Fokus: {foc}")
                st.table(pd.DataFrame(prog))
        
        with t2:
            st.subheader("Planera Försäsong (Maj-Aug)")
            weeks = st.slider("Antal veckor", 4, 16, 12)
            if st.button("Skapa Block"):
                plan = generate_preseason_plan(weeks)
                st.dataframe(pd.DataFrame(plan), use_container_width=True)

    # 4. LIVE MATCH (IPAD LÄGE)
    elif menu == "🔴 Live Match":
        st.markdown("# Match Center Live")
        
        # Scoreboard
        c1, c2, c3 = st.columns([1, 3, 1])
        with c2: st.markdown(f"<div class='scoreboard'>{st.session_state['home_score']} - {st.session_state['away_score']}</div>", unsafe_allow_html=True)
        with c3: 
            if st.button("MOTSTÅNDARE +1"): st.session_state['away_score'] += 1; st.rerun()
        
        st.divider()
        st.subheader("Spelarlogg")
        pl = fetch_data("players")
        if pl:
            cols = st.columns(4)
            for i, p in enumerate(pl):
                with cols[i%4]:
                    with st.container(border=True):
                        st.markdown(f"**{p['name']}**")
                        b1, b2 = st.columns(2)
                        if b1.button("⚽", key=f"g{p['id']}"): 
                            st.session_state['home_score'] += 1; st.session_state['match_log'].append(f"MÅL: {p['name']}"); st.rerun()
                        if b2.button("❌", key=f"m{p['id']}"): 
                            st.session_state['match_log'].append(f"MISS: {p['name']}")

    # 5. TAKTIK & VIDEO
    elif menu == "⚔️ Taktik & Video":
        st.markdown("# Taktik & Analys")
        t1, t2 = st.tabs(["DIGITAL TAVLA", "VIDEOARKIV"])
        
        with t1:
            sel = st.selectbox("Ladda spel", ["Växel", "Övergång", "Japansk"])
            st.plotly_chart(draw_court(sel), use_container_width=True)
        
        with t2:
            st.subheader("Ladda upp egna klipp")
            st.file_uploader("Välj fil", type=['mp4'])
            st.info("Här visas klipp från Supabase Storage (kräver bucket setup).")

    # 6. TEAM HUB (CHATT TILLBAKA!)
    elif menu == "💬 Team Hub":
        st.markdown("# Team Chat")
        
        # Visa meddelanden
        chat_container = st.container(height=400)
        with chat_container:
            for c in st.session_state['chat_history']:
                css = "chat-bubble-coach" if c['user']=="Coach" else "chat-bubble-player"
                st.markdown(f"<div class='{css}'><b>{c['user']}</b><br>{c['msg']}</div>", unsafe_allow_html=True)
        
        # Skriv nytt
        with st.form("new_msg", clear_on_submit=True):
            txt = st.text_input("Meddelande...")
            if st.form_submit_button("Skicka ✈️"):
                st.session_state['chat_history'].append({"user": st.session_state['user'], "msg": txt})
                st.rerun()

    # 7. TRUPP & ADMIN
    elif menu == "👥 Trupp & Admin":
        st.markdown("# Trupp Admin")
        df = pd.DataFrame(fetch_data("players"))
        if not df.empty:
            st.dataframe(df[['name', 'position', 'status', 'wellness']], use_container_width=True)
        
        with st.expander("Lägg till spelare"):
            with st.form("add_p"):
                n = st.text_input("Namn"); p = st.text_input("Position")
                if st.form_submit_button("Lägg till"):
                    if supabase: supabase.table("players").insert({"name":n, "position":p}).execute(); st.rerun()

    # --- SPELARVYER ---
    elif menu == "🏠 Min Status":
        st.markdown(f"# Hej {st.session_state['user']} 👋")
        st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
        st.subheader("Hur mår kroppen?")
        with st.form("stat"):
            w = st.slider("Wellness (1-10)", 1, 10, 8)
            s = st.selectbox("Status", ["Frisk", "Känning", "Skadad"])
            if st.form_submit_button("Rapportera"):
                update_player_status(st.session_state['user'], w, s)
                st.success("Tack!")
        st.markdown("</div>", unsafe_allow_html=True)

if __name__ == "__main__":
    if st.session_state['logged_in']:
        main_app()
    else:
        login_screen()
