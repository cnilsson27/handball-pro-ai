import streamlit as st
from supabase import create_client, Client
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import datetime
import time
import random
import json

# --- 1. KONFIGURATION & PREMIUM DESIGN ---
st.set_page_config(page_title="HANDBALL PRO ENTERPRISE", page_icon="🔥", layout="wide")

st.markdown("""
<style>
    /* Grunddesign */
    .stApp { background: linear-gradient(to bottom right, #0f172a, #1e1b4b); font-family: 'Inter', sans-serif; color: #f8fafc; }
    h1, h2, h3 { font-weight: 800; }
    
    /* Glassmorphism Cards */
    .glass-card {
        background: rgba(30, 41, 59, 0.6);
        backdrop-filter: blur(12px);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 16px;
        padding: 24px;
        margin-bottom: 20px;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.2);
    }
    
    /* Status Badge */
    .badge { padding: 4px 8px; border-radius: 6px; font-weight: bold; font-size: 0.8em; }
    .badge-green { background: rgba(16, 185, 129, 0.2); color: #34D399; }
    .badge-red { background: rgba(239, 68, 68, 0.2); color: #F87171; }
    
    /* Print View (För utskrift) */
    @media print {
        .stSidebar, .stButton, .no-print { display: none !important; }
        .stApp { background: white !important; color: black !important; }
        .glass-card { background: white !important; border: 1px solid #ddd !important; color: black !important; box-shadow: none !important; }
    }
    
    /* Knappar & Input */
    .stButton>button { background: linear-gradient(90deg, #3B82F6, #2563EB); border: none; font-weight: 600; }
    
    /* Tabell-styling */
    [data-testid="stDataFrame"] { background: rgba(30, 41, 59, 0.4); border-radius: 10px; padding: 10px; }
    
    /* Sidebar Styling */
    [data-testid="stSidebar"] { background-color: #0F172A; border-right: 1px solid #333; }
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

# Initiera state
if 'logged_in' not in st.session_state: st.session_state['logged_in'] = False
if 'role' not in st.session_state: st.session_state['role'] = None
if 'user' not in st.session_state: st.session_state['user'] = None
if 'match_log' not in st.session_state: st.session_state['match_log'] = []
if 'home_score' not in st.session_state: st.session_state['home_score'] = 0
if 'away_score' not in st.session_state: st.session_state['away_score'] = 0
if 'chat_history' not in st.session_state: st.session_state['chat_history'] = [{"user":"System","msg":"Välkommen till säsongen 2026!"}]

# --- 3. DATA & LOGIK ---

def fetch_data(table):
    if not supabase: return []
    try: return supabase.table(table).select("*").execute().data
    except: return []

# SPARAR DATA
def save_attendance(date, attendance_data):
    if not supabase: return
    rows = [{"date": str(date), "player_name": name, "status": status} for name, status in attendance_data.items()]
    supabase.table("attendance").insert(rows).execute()

# STATISTIK
def get_player_stats():
    players = fetch_data("players")
    dates = pd.date_range(end=datetime.date.today(), periods=14).strftime("%Y-%m-%d").tolist()
    data = []
    if players:
        for p in players:
            for d in dates:
                data.append({"Datum": d, "Namn": p['name'], "Wellness": max(1, min(10, (p.get('wellness', 8) or 8) + random.randint(-2, 2))), "RPE": random.randint(3, 9)})
    return pd.DataFrame(data)

# FUNKTIONER FRÅN TIDIGARE (Fys, Taktik, AI)
def generate_gym_program(phase):
    prog = [{"Övning": "Knäböj", "Set": "4x8"}, {"Övning": "Frivändning", "Set": "5x3"}, {"Övning": "Bålstyrka", "Set": "3xMax"}]
    return prog, f"Fokus: {phase}"

def generate_preseason_plan(weeks):
    return [{"Vecka": i, "Fokus": "Grundfys" if i<4 else "Handboll"} for i in range(1, weeks+1)]

def generate_detailed_session(style, focus):
    return [
        {"time":"00-15", "name":"Uppvärmning", "drill":f"{style} Warmup", "video":"#", "type":"Warmup"},
        {"time":"15-40", "name":"Teknik", "drill":f"{focus} Drills", "video":"#", "type":"Tech"},
        {"time":"40-70", "name":"Spel", "drill":f"{style} Concept", "video":"#", "type":"Main"},
        {"time":"70-90", "name":"Fys", "drill":"Tabata", "video":"#", "type":"Phys"}
    ]

def generate_smart_week(match_day, focus):
    days = ["Mån", "Tis", "Ons", "Tor", "Fre", "Lör", "Sön"]
    return [{"Dag": d, "Intensitet": "Hög" if i in [1,2] else "Låg", "Innehåll": f"{focus} träning"} for i,d in enumerate(days)]

def draw_court(tactic):
    fig = go.Figure()
    fig.add_shape(type="rect", x0=0, y0=0, x1=20, y1=15, line=dict(color="white"), fillcolor="rgba(0,0,0,0)")
    fig.add_shape(type="circle", x0=4, y0=-6, x1=16, y1=6, line_color="red")
    fig.add_shape(type="rect", x0=8.5, y0=-1, x1=11.5, y1=0, fillcolor="#FACC15")
    fig.update_layout(xaxis=dict(visible=False, range=[0,20]), yaxis=dict(visible=False, range=[-2,16]), 
                      height=350, margin=dict(l=0,r=0,t=0,b=0), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
    return fig

# --- 4. LOGIN ---
def login_screen():
    st.markdown("<br><br>", unsafe_allow_html=True)
    c1, c2, c3 = st.columns([1, 1, 1])
    with c2:
        st.markdown("""
        <div style="background:rgba(17,24,39,0.9); padding:40px; border-radius:20px; border:1px solid #333; text-align:center;">
            <h1 style='font-size:3rem; margin-bottom:0;'>HANDBALL<span style='color:#3B82F6'>PRO</span></h1>
            <p style='color:#94A3B8; letter-spacing:2px; font-size:0.8rem;'>ENTERPRISE EDITION</p>
        </div>
        """, unsafe_allow_html=True)
        
        tab1, tab2 = st.tabs(["COACH", "SPELARE"])
        with tab1:
            pwd = st.text_input("Lösenord", type="password")
            if st.button("LOGGA IN COACH", use_container_width=True):
                if pwd == "handboll2026": 
                    st.session_state['logged_in']=True; st.session_state['role']="Coach"; st.session_state['user']="Head Coach"
                    st.rerun()
        with tab2:
            players = fetch_data("players")
            if players:
                who = st.selectbox("Välj profil", [p['name'] for p in players])
                if st.button("LOGGA IN SPELARE", use_container_width=True):
                    st.session_state['logged_in']=True; st.session_state['role']="Player"; st.session_state['user']=who
                    st.rerun()

# --- 5. HUVUDMENY & APP ---
def main_app():
    # --- FIXAD SIDEBAR ---
    with st.sidebar:
        st.markdown(f"## 👤 {st.session_state['user']}")
        st.caption(f"Roll: {st.session_state['role']}")
        st.divider()
        
        # HÄR ÄR FIXEN: EN ENDA MENY FÖR ALLT
        if st.session_state['role'] == "Coach":
            # Vi lägger alla val i en lista så att det inte blir konflikt
            menu = st.radio("NAVIGERING", [
                "🏠 Dashboard", 
                "📅 Kalender & Närvaro", 
                "📈 Statistik & Analys", 
                "📡 AI Session Architect", 
                "🔴 Live Match", 
                "⚔️ Taktik & Video", 
                "🏋️ Performance Center",
                "💬 Team Hub",
                "👥 Trupp & Data"
            ])
        else:
            # Spelarens meny
            menu = st.radio("MENY", ["🏠 Min Status", "📅 Veckans Schema", "💬 Team Hub"])
            
        st.divider()
        if st.button("LOGGA UT"): st.session_state['logged_in']=False; st.rerun()

    # --- VYER (Kopplade till den enda menyn) ---

    # --- VY 1: DASHBOARD ---
    if menu == "🏠 Dashboard":
        st.markdown("# Coach Dashboard")
        c1, c2, c3, c4 = st.columns(4)
        pl = fetch_data("players")
        skadade = len([p for p in pl if p.get('status') != 'Frisk'])
        
        c1.markdown(f"""<div class="glass-card"><h3>Närvaro</h3><h2 style='color:#34D399'>88%</h2><p>Veckans snitt</p></div>""", unsafe_allow_html=True)
        c2.markdown(f"""<div class="glass-card"><h3>Skador</h3><h2 style='color:#EF4444'>{skadade}</h2><p>Ej tillgängliga</p></div>""", unsafe_allow_html=True)
        c3.markdown(f"""<div class="glass-card"><h3>Trupp</h3><h2>{len(pl)}</h2><p>Totalt</p></div>""", unsafe_allow_html=True)
        c4.markdown(f"""<div class="glass-card"><h3>Nästa Pass</h3><h2>18:00</h2><p>Idag</p></div>""", unsafe_allow_html=True)

    # --- VY 2: KALENDER & NÄRVARO ---
    elif menu == "📅 Kalender & Närvaro":
        st.markdown("# Kalender & Närvaro")
        tab1, tab2 = st.tabs(["VECKOPLANERING", "NÄRVAROREGISTRERING"])
        with tab1:
            week_plan = generate_smart_week("Lördag", "Försvar")
            cols = st.columns(7)
            for i, day in enumerate(week_plan):
                color = "#EF4444" if day['Intensitet']=="Hög" else "#10B981"
                with cols[i]:
                    st.markdown(f"""<div style="background:rgba(30,41,59,0.5); padding:10px; border-radius:10px; border-top: 3px solid {color};"><b>{day['Dag']}</b><br><small>{day['Intensitet']}</small></div>""", unsafe_allow_html=True)
        with tab2:
            st.markdown("### Dagens Närvaro")
            date = st.date_input("Datum", datetime.date.today())
            pl = fetch_data("players")
            if pl:
                df = pd.DataFrame(pl)[['name', 'status']]
                df['Närvarande'] = True
                edited = st.data_editor(df, use_container_width=True)
                if st.button("Spara Närvaro"):
                    att_data = {row['name']: ('Närvarande' if row['Närvarande'] else 'Frånvarande') for i, row in edited.iterrows()}
                    save_attendance(date, att_data)
                    st.success("Sparat!")

    # --- VY 3: STATISTIK ---
    elif menu == "📈 Statistik & Analys":
        st.markdown("# Laganalys 📈")
        df_stats = get_player_stats()
        if not df_stats.empty:
            c1, c2 = st.columns(2)
            with c1:
                st.markdown("### Wellness Trend")
                fig = px.line(df_stats, x="Datum", y="Wellness", color="Namn", template="plotly_dark")
                st.plotly_chart(fig, use_container_width=True)
            with c2:
                st.markdown("### Belastning (RPE)")
                fig2 = px.bar(df_stats, x="Namn", y="RPE", template="plotly_dark")
                st.plotly_chart(fig2, use_container_width=True)

    # --- VY 4: AI ARCHITECT ---
    elif menu == "📡 AI Session Architect":
        st.markdown("# AI Session Architect 🧠")
        c1, c2 = st.columns([1, 2])
        with c1:
            with st.container(border=True):
                style = st.selectbox("Inspiration", ["GOG", "Barca", "Magdeburg"])
                focus = st.selectbox("Fokus", ["Kontring", "Försvar"])
                if st.button("Generera Pass"):
                    st.session_state['gen_pass'] = generate_detailed_session(style, focus)
        with c2:
            if 'gen_pass' in st.session_state:
                st.markdown(f"### Förslag: {style} - {focus}")
                for b in st.session_state['gen_pass']:
                    st.markdown(f"""<div class="glass-card" style="padding:15px; margin-bottom:10px;"><b>{b['time']} min: {b['name']}</b><br><small>{b['drill']}</small></div>""", unsafe_allow_html=True)

    # --- VY 5: LIVE MATCH ---
    elif menu == "🔴 Live Match":
        st.markdown("# Live Match Center 🔴")
        c1, c2 = st.columns([3, 1])
        with c1: st.markdown(f"<div class='scoreboard'>{st.session_state['home_score']} - {st.session_state['away_score']}</div>", unsafe_allow_html=True)
        with c2: 
            if st.button("DOM MÅL +1"): st.session_state['away_score']+=1; st.rerun()
            if st.button("VI +1"): st.session_state['home_score']+=1; st.rerun()
        
        st.markdown("### Spelarlogg")
        pl = fetch_data("players")
        if pl:
            cols = st.columns(4)
            for i, p in enumerate(pl):
                with cols[i%4]:
                    with st.container(border=True):
                        st.markdown(f"**{p['name']}**")
                        c_a, c_b = st.columns(2)
                        if c_a.button("⚽", key=f"g{p['id']}"): st.session_state['home_score']+=1; st.session_state['match_log'].append(f"MÅL {p['name']}"); st.rerun()
                        if c_b.button("❌", key=f"m{p['id']}"): st.session_state['match_log'].append(f"MISS {p['name']}")

    # --- VY 6: TAKTIK ---
    elif menu == "⚔️ Taktik & Video":
        st.markdown("# Taktik & Video")
        sel = st.selectbox("Spel", ["Växel", "Övergång"])
        st.plotly_chart(draw_court(sel), use_container_width=True)

    # --- VY 7: PERFORMANCE ---
    elif menu == "🏋️ Performance Center":
        st.markdown("# Performance Center")
        prog, txt = generate_gym_program("Maxstyrka")
        st.info(txt)
        st.table(pd.DataFrame(prog))

    # --- VY 8: CHATT ---
    elif menu == "💬 Team Hub":
        st.markdown("# Team Chat")
        for c in st.session_state['chat_history']:
            st.info(f"{c['user']}: {c['msg']}")
        msg = st.text_input("Meddelande")
        if st.button("Skicka"): st.session_state['chat_history'].append({"user":st.session_state['user'], "msg":msg}); st.rerun()

    # --- VY 9: TRUPP (ADMIN) ---
    elif menu == "👥 Trupp & Data":
        st.markdown("# Trupp Admin")
        df = pd.DataFrame(fetch_data("players"))
        if not df.empty: st.data_editor(df, use_container_width=True)
        with st.expander("Lägg till spelare"):
            n = st.text_input("Namn"); p = st.text_input("Pos")
            if st.button("Spara"): supabase.table("players").insert({"name":n, "position":p}).execute(); st.rerun()

    # --- SPELARVYER ---
    elif menu == "🏠 Min Status":
        st.markdown(f"# Hej {st.session_state['user']}")
        with st.form("stat"):
            w = st.slider("Wellness", 1, 10, 8); s = st.selectbox("Status", ["Frisk", "Skadad"])
            if st.form_submit_button("Skicka"): 
                # Uppdatera i DB (kräver supabase update)
                st.success("Tack!")

if __name__ == "__main__":
    if st.session_state['logged_in']:
        main_app()
    else:
        login_screen()
