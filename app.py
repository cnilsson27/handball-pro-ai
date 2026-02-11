import streamlit as st
from supabase import create_client, Client
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import datetime
import time
import random
import json

# --- 1. KONFIGURATION & ULTIMATE DESIGN ---
st.set_page_config(page_title="HANDBALL PRO ULTIMATE", page_icon="🔥", layout="wide")

st.markdown("""
<style>
    /* 1. BAKGRUND & FONT */
    .stApp {
        background: linear-gradient(135deg, #0f172a 0%, #1e1b4b 100%);
        font-family: 'Inter', sans-serif;
        color: #f8fafc;
    }
    
    /* 2. TITLAR & TEXT */
    h1, h2, h3 { font-weight: 800; letter-spacing: -0.5px; }
    h1 { 
        background: -webkit-linear-gradient(45deg, #60A5FA, #A78BFA); 
        -webkit-background-clip: text; 
        -webkit-text-fill-color: transparent; 
    }
    
    /* 3. GLASSMORPHISM CARDS (Modern UI) */
    .glass-card {
        background: rgba(30, 41, 59, 0.7);
        backdrop-filter: blur(12px);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 16px;
        padding: 24px;
        margin-bottom: 20px;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.2);
        transition: transform 0.2s;
    }
    .glass-card:hover { transform: translateY(-3px); border-color: rgba(96, 165, 250, 0.4); }
    
    /* Färgkodade kort */
    .card-red { border-left: 4px solid #EF4444; }
    .card-green { border-left: 4px solid #10B981; }
    .card-gold { border-left: 4px solid #F59E0B; }
    .card-blue { border-left: 4px solid #3B82F6; }

    /* 4. CHATT BUBBLOR */
    .chat-container { display: flex; flex-direction: column; gap: 10px; }
    .chat-bubble-coach { 
        align-self: flex-end; 
        background: linear-gradient(90deg, #1e40af, #3b82f6); 
        padding: 12px 18px; 
        border-radius: 18px 18px 2px 18px; 
        max-width: 70%; 
        box-shadow: 0 4px 10px rgba(0,0,0,0.2);
        text-align: right;
        margin-left: auto; /* Tvingar till höger */
    }
    .chat-bubble-player { 
        align-self: flex-start; 
        background: #374151; 
        padding: 12px 18px; 
        border-radius: 18px 18px 18px 2px; 
        max-width: 70%; 
        border: 1px solid #4B5563;
        text-align: left;
        margin-right: auto; /* Tvingar till vänster */
    }

    /* 5. MATCH SCOREBOARD */
    .scoreboard {
        font-family: 'Courier New', monospace;
        font-size: 5rem;
        font-weight: 900;
        text-align: center;
        background: #000;
        color: #22c55e;
        padding: 20px;
        border-radius: 12px;
        border: 4px solid #333;
        text-shadow: 0 0 15px #22c55e;
        margin-bottom: 20px;
    }

    /* 6. KNAPPAR */
    .stButton>button {
        background: linear-gradient(90deg, #2563EB, #4F46E5);
        border: none;
        color: white;
        font-weight: 700;
        padding: 0.8rem 1.2rem;
        border-radius: 10px;
        width: 100%;
        transition: all 0.3s ease;
    }
    .stButton>button:hover {
        box-shadow: 0 0 20px rgba(37, 99, 235, 0.5);
        transform: scale(1.02);
    }
    
    /* 7. PRINT MEDIA */
    @media print {
        .stSidebar, .stButton, .no-print { display: none !important; }
        .stApp { background: white !important; color: black !important; }
        .glass-card { background: white !important; border: 1px solid #ccc !important; box-shadow: none !important; color: black !important; }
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

# Initiera Session State (Alla variabler vi behöver)
if 'logged_in' not in st.session_state: st.session_state['logged_in'] = False
if 'role' not in st.session_state: st.session_state['role'] = None
if 'user' not in st.session_state: st.session_state['user'] = None
if 'chat_history' not in st.session_state: st.session_state['chat_history'] = [{"user":"System", "msg":"Välkommen till säsongen 2026! 🚀", "role":"system"}]
if 'match_log' not in st.session_state: st.session_state['match_log'] = []
if 'home_score' not in st.session_state: st.session_state['home_score'] = 0
if 'away_score' not in st.session_state: st.session_state['away_score'] = 0
if 'scouted_drills' not in st.session_state: st.session_state['scouted_drills'] = []

# --- 3. DATA & LOGIK (ALLA FUNKTIONER) ---

def fetch_data(table):
    if not supabase: return []
    try: return supabase.table(table).select("*").execute().data
    except: return []

# 1. NÄRVARO
def save_attendance(date, attendance_data):
    if not supabase: return
    rows = [{"date": str(date), "player_name": name, "status": status} for name, status in attendance_data.items()]
    supabase.table("attendance").insert(rows).execute()

# 2. STATISTIK
def get_player_stats():
    players = fetch_data("players")
    dates = pd.date_range(end=datetime.date.today(), periods=10).strftime("%Y-%m-%d").tolist()
    data = []
    if players:
        for p in players:
            for d in dates:
                data.append({"Datum": d, "Namn": p['name'], "Wellness": max(1, min(10, (p.get('wellness', 8) or 8) + random.randint(-2, 2))), "RPE": random.randint(3, 9)})
    return pd.DataFrame(data)

# 3. PERFORMANCE (FYS & FÖRSÄSONG)
def generate_gym_program(phase):
    if phase == "Uppbyggnad": prog = [{"Övning": "Knäböj", "Set": "4x10"}, {"Övning": "Bänkpress", "Set": "4x10"}, {"Övning": "Militärpress", "Set": "4x8"}]; foc = "Hypertrofi"
    elif phase == "Maxstyrka": prog = [{"Övning": "Tung Knäböj", "Set": "5x3"}, {"Övning": "Marklyft", "Set": "3x3"}, {"Övning": "Chins (Vikt)", "Set": "4x5"}]; foc = "Nervsystem"
    else: prog = [{"Övning": "Frivändning", "Set": "4x3"}, {"Övning": "Boxhopp", "Set": "5x3"}, {"Övning": "Kast med boll", "Set": "4x6"}]; foc = "Explosivitet"
    return prog, foc

def generate_preseason_plan(weeks):
    return [{"Vecka": i, "Fokus": "Grundfys & Volym" if i<weeks/3 else "Tung Styrka & Tröskel" if i<(weeks/3)*2 else "Explosivitet & Match"} for i in range(1, weeks+1)]

# 4. AI SESSION ARCHITECT (DETALJERAD + SCOUT)
def generate_detailed_session(style, focus):
    # Simulerad AI-Scout logik inuti planeraren
    db = {
        "GOG (DK)": {"Warmup": "Danish dynamic warmup", "Tech": "High speed passing", "Main": "Fast break concept", "Phys": "Interval running"},
        "Barca (ES)": {"Warmup": "Football handball", "Tech": "Pivot separation", "Main": "2vs2 screening", "Phys": "Core stability"},
        "Magdeburg (DE)": {"Warmup": "Physical contact warmup", "Tech": "1vs1 duels", "Main": "Crossing play aggressive", "Phys": "Contrast training"}
    }
    sel = db.get(style, db["GOG (DK)"])
    return [
        {"time":"00-15", "name":"Uppvärmning", "drill":f"{style} Warmup", "video":f"https://www.youtube.com/results?search_query=handball+{sel['Warmup'].replace(' ','+')}", "type":"Warmup"},
        {"time":"15-35", "name":"Teknik", "drill":f"{focus} Drills", "video":f"https://www.youtube.com/results?search_query=handball+{sel['Tech'].replace(' ','+')}", "type":"Tech"},
        {"time":"35-75", "name":"Huvudmoment", "drill":f"{style} {focus}", "video":f"https://www.youtube.com/results?search_query=handball+{sel['Main'].replace(' ','+')}", "type":"Main"},
        {"time":"75-90", "name":"Fys", "drill":"Tabata / Fys", "video":f"https://www.youtube.com/results?search_query=handball+{sel['Phys'].replace(' ','+')}", "type":"Phys"}
    ]

# 5. SMART VECKA (TAPERING)
def generate_smart_week(match_day, focus):
    days = ["Mån", "Tis", "Ons", "Tor", "Fre", "Lör", "Sön"]
    idx = {"Mån":0, "Tis":1, "Ons":2, "Tor":3, "Fre":4, "Lör":5, "Sön":6, "Ingen match":-1}.get(match_day[:3]) # Enkel matchning
    schedule = []
    for i, d in enumerate(days):
        intens = "Medel"; content = "Teknik"; css = "glass-card"
        if idx != -1:
            if i == idx: intens="MATCH"; content="Samling & Match"; css="glass-card card-gold"
            elif i == (idx-1)%7: intens="Låg"; content="Taktik & Aktivering"; css="glass-card card-green"
            elif i == (idx-2)%7 or i == (idx-3)%7: intens="Hög"; content=f"Fys + {focus} (Tufft)"; css="glass-card card-red"
        schedule.append({"Dag": d, "Intensitet": intens, "Innehåll": content, "CSS": css})
    return schedule

# 6. TAKTIK (PLOTLY)
def draw_court(tactic):
    fig = go.Figure()
    # Mörk plan
    fig.add_shape(type="rect", x0=0, y0=0, x1=20, y1=15, line=dict(color="rgba(255,255,255,0.3)", width=2), fillcolor="rgba(255,255,255,0.05)")
    fig.add_shape(type="circle", x0=4, y0=-6, x1=16, y1=6, line_color="#EF4444", line_width=3) # 6m
    fig.add_shape(type="rect", x0=8.5, y0=-1, x1=11.5, y1=0, fillcolor="#FACC15") # Mål
    
    if tactic == "Växel":
        fig.add_trace(go.Scatter(x=[6, 10], y=[11, 12], mode='markers+text', text=['V9', 'M9'], textfont=dict(color='white', size=14), marker=dict(size=30, color='#3B82F6')))
        fig.add_annotation(x=10, y=9, ax=6, ay=11, arrowcolor="#F59E0B", arrowwidth=3, arrowsize=1.5)
    
    fig.update_layout(xaxis=dict(visible=False, range=[0,20]), yaxis=dict(visible=False, range=[-2,16]), 
                      height=400, margin=dict(l=0,r=0,t=20,b=0), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
    return fig

# --- 4. LOGIN SCREEN ---
def login_screen():
    st.markdown("<br><br>", unsafe_allow_html=True)
    c1, c2, c3 = st.columns([1, 1, 1])
    with c2:
        st.markdown("""
        <div style="background:rgba(17,24,39,0.95); padding:40px; border-radius:24px; border:1px solid #374151; text-align:center; box-shadow: 0 20px 50px rgba(0,0,0,0.5);">
            <h1 style='font-size:3.5rem; margin-bottom:0;'>HANDBALL<span style='color:#3B82F6'>PRO</span></h1>
            <p style='color:#94A3B8; letter-spacing:3px; font-size:0.9rem; margin-bottom:30px;'>ULTIMATE EDITION</p>
        </div>
        """, unsafe_allow_html=True)
        
        tab1, tab2 = st.tabs(["🔒 COACH", "🏃 SPELARE"])
        with tab1:
            pwd = st.text_input("Lösenord", type="password")
            if st.button("LOGGA IN COACH", use_container_width=True):
                if pwd == "handboll2026": 
                    st.session_state['logged_in']=True; st.session_state['role']="Coach"; st.session_state['user']="Head Coach"
                    st.rerun()
        with tab2:
            players = fetch_data("players")
            if players:
                who = st.selectbox("Välj din profil", [p['name'] for p in players])
                if st.button("LOGGA IN SPELARE", use_container_width=True):
                    st.session_state['logged_in']=True; st.session_state['role']="Player"; st.session_state['user']=who; st.rerun()

# --- 5. HUVUDAPPLIKATIONEN ---
def main_app():
    # --- PROFFSIG SIDEBAR (MENYN SOM FUNKAR!) ---
    with st.sidebar:
        st.markdown(f"## 👋 {st.session_state['user']}")
        st.markdown(f"<span class='badge badge-green'>{st.session_state['role'].upper()}</span>", unsafe_allow_html=True)
        st.divider()
        
        # En enda meny för att undvika buggar
        if st.session_state['role'] == "Coach":
            menu_options = [
                "🏠 Dashboard", 
                "📅 Kalender & Närvaro", 
                "📡 AI Session Architect", 
                "🔴 Live Match Center", 
                "📈 Statistik & Analys", 
                "🏋️ Performance Center",
                "⚔️ Taktik & Video", 
                "💬 Team Hub", 
                "👥 Trupp & Data"
            ]
        else:
            menu_options = ["🏠 Min Status", "📅 Veckans Schema", "💬 Team Hub"]
            
        menu = st.radio("NAVIGERING", menu_options)
            
        st.divider()
        if st.button("LOGGA UT"): st.session_state['logged_in']=False; st.rerun()

    # --- VYER ---

    # 1. DASHBOARD
    if menu == "🏠 Dashboard" and st.session_state['role'] == "Coach":
        st.markdown("# Dashboard 🧠")
        
        # KPI KORT
        c1, c2, c3, c4 = st.columns(4)
        pl = fetch_data("players")
        skadade = len([p for p in pl if p.get('status') != 'Frisk'])
        
        c1.markdown(f"""<div class="glass-card card-blue"><h3>Närvaro</h3><h2>88%</h2><p>Snitt denna vecka</p></div>""", unsafe_allow_html=True)
        c2.markdown(f"""<div class="glass-card card-red"><h3>Skador</h3><h2>{skadade}</h2><p>Spelare borta</p></div>""", unsafe_allow_html=True)
        c3.markdown(f"""<div class="glass-card card-green"><h3>Form</h3><h2>8.2</h2><p>Wellness Index</p></div>""", unsafe_allow_html=True)
        c4.markdown(f"""<div class="glass-card card-gold"><h3>Match</h3><h2>Lör</h2><p>15:00 vs Sävehof</p></div>""", unsafe_allow_html=True)

        # AKTIVITETSFLÖDE
        st.markdown("### 📢 Senaste Nytt")
        st.info("💬 **Liam (V9):** 'Kommer sent till träningen, skola.' (10 min sen)")
        st.success("📡 **AI Scout:** Hittade 'Magdeburg 1vs1 Concept' (2 tim sen)")

    # 2. KALENDER & NÄRVARO
    elif menu == "📅 Kalender & Närvaro":
        st.markdown("# Kalender & Närvaro")
        tab1, tab2 = st.tabs(["📅 PLANERING", "✅ NÄRVARO"])
        
        with tab1:
            st.caption("Planera veckan med AI-stöd (Tapering)")
            c1, c2 = st.columns(2)
            match = c1.selectbox("Matchdag", ["Lördag", "Söndag", "Fredag"])
            foc = c2.selectbox("Fokus", ["Försvar", "Anfall"])
            if st.button("Generera Smart Vecka"):
                st.session_state['week_plan'] = generate_smart_week(match, foc)
            
            if 'week_plan' in st.session_state:
                cols = st.columns(7)
                for i, d in enumerate(st.session_state['week_plan']):
                    with cols[i]:
                        st.markdown(f"""<div class="{d['CSS']}" style="padding:10px; font-size:0.8rem; height:180px;"><b>{d['Dag']}</b><br>{d['Intensitet']}<hr>{d['Innehåll']}</div>""", unsafe_allow_html=True)
                st.button("🖨️ Skriv ut Vecka")

        with tab2:
            st.caption("Registrera vilka som är på träningen")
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

    # 3. AI SESSION ARCHITECT
    elif menu == "📡 AI Session Architect":
        st.markdown("# AI Session Architect 🤖")
        c1, c2 = st.columns([1, 2])
        with c1:
            with st.container(border=True):
                style = st.selectbox("Spelstil", ["GOG (DK)", "Barca (ES)", "Magdeburg (DE)"])
                focus = st.selectbox("Fokus", ["Kontring", "Försvar"])
                if st.button("Generera Pass"):
                    st.session_state['gen_pass'] = generate_detailed_session(style, focus)
        with c2:
            if 'gen_pass' in st.session_state:
                st.markdown(f"### Passförslag: {style}")
                if st.button("🖨️ Print View"): st.toast("Tryck Ctrl+P")
                for b in st.session_state['gen_pass']:
                    st.markdown(f"""
                    <div class="glass-card" style="padding:15px; margin-bottom:10px;">
                        <div style="display:flex; justify-content:space-between;">
                            <b>{b['time']} min: {b['name']}</b>
                            <span class="badge badge-green">{b['type']}</span>
                        </div>
                        <p style="color:#cbd5e1; margin:5px 0;">{b['drill']}</p>
                        <a href="{b['video']}" target="_blank" style="color:#60A5FA;">▶️ Videoinstruktion</a>
                    </div>""", unsafe_allow_html=True)

    # 4. LIVE MATCH
    elif menu == "🔴 Live Match Center":
        st.markdown("# Live Match Center")
        c1, c2, c3 = st.columns([1, 3, 1])
        with c2: st.markdown(f"<div class='scoreboard'>{st.session_state['home_score']} - {st.session_state['away_score']}</div>", unsafe_allow_html=True)
        with c3: 
            if st.button("DOM +1", use_container_width=True): st.session_state['away_score']+=1; st.rerun()
            if st.button("VI +1", use_container_width=True): st.session_state['home_score']+=1; st.rerun()
        
        pl = fetch_data("players")
        if pl:
            cols = st.columns(4)
            for i, p in enumerate(pl):
                with cols[i%4]:
                    with st.container(border=True):
                        st.markdown(f"**{p['name']}**")
                        c_a, c_b = st.columns(2)
                        if c_a.button("⚽", key=f"g{p['id']}"): st.session_state['home_score']+=1; st.rerun()
                        if c_b.button("❌", key=f"m{p['id']}"): pass

    # 5. STATISTIK
    elif menu == "📈 Statistik & Analys":
        st.markdown("# Statistik 📊")
        df_stats = get_player_stats()
        c1, c2 = st.columns(2)
        with c1:
            st.markdown("### Wellness Trend")
            fig = px.line(df_stats, x="Datum", y="Wellness", color="Namn", template="plotly_dark")
            st.plotly_chart(fig, use_container_width=True)
        with c2:
            st.markdown("### Belastning (RPE)")
            fig2 = px.bar(df_stats, x="Namn", y="RPE", template="plotly_dark")
            st.plotly_chart(fig2, use_container_width=True)

    # 6. PERFORMANCE
    elif menu == "🏋️ Performance Center":
        st.markdown("# Performance Center 💪")
        t1, t2 = st.tabs(["GYM PROGRAM", "FÖRSÄSONG"])
        with t1:
            ph = st.selectbox("Fas", ["Uppbyggnad", "Maxstyrka", "In-season"])
            if st.button("Skapa Gympass"):
                prog, txt = generate_gym_program(ph)
                st.info(txt)
                st.table(pd.DataFrame(prog))
        with t2:
            w = st.slider("Veckor", 4, 16, 12)
            if st.button("Generera Planering"):
                st.dataframe(pd.DataFrame(generate_preseason_plan(w)), use_container_width=True)

    # 7. TEAM HUB (CHATT)
    elif menu == "💬 Team Hub":
        st.markdown("# Team Chat 💬")
        st.markdown('<div class="chat-container">', unsafe_allow_html=True)
        for c in st.session_state['chat_history']:
            css = "chat-bubble-coach" if c.get('role')=="Coach" or c['user']=="Coach" else "chat-bubble-player"
            st.markdown(f"<div class='{css}'><b>{c['user']}</b><br>{c['msg']}</div>", unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
        
        with st.form("msg_form", clear_on_submit=True):
            txt = st.text_input("Skriv meddelande...")
            if st.form_submit_button("Skicka ✈️"):
                st.session_state['chat_history'].append({"user":st.session_state['user'], "msg":txt, "role":st.session_state['role']})
                st.rerun()

    # 8. TAKTIK
    elif menu == "⚔️ Taktik & Video":
        st.markdown("# Taktik & Video")
        t1, t2 = st.tabs(["DIGITAL TAVLA", "VIDEOARKIV"])
        with t1:
            s = st.selectbox("Spel", ["Växel", "Övergång"])
            st.plotly_chart(draw_court(s), use_container_width=True)
        with t2:
            st.info("Här laddar du upp filer till molnet.")
            st.file_uploader("Välj fil")

    # 9. ADMIN
    elif menu == "👥 Trupp & Data":
        st.markdown("# Admin")
        df = pd.DataFrame(fetch_data("players"))
        if not df.empty: st.data_editor(df, use_container_width=True)
        with st.expander("Lägg till spelare"):
            n = st.text_input("Namn"); p = st.text_input("Pos")
            if st.button("Spara"): supabase.table("players").insert({"name":n, "position":p}).execute(); st.rerun()

    # --- SPELARVYER ---
    elif menu == "🏠 Min Status":
        st.markdown(f"# Hej {st.session_state['user']} 👋")
        with st.form("stat"):
            w = st.slider("Wellness", 1, 10, 8); s = st.selectbox("Status", ["Frisk", "Skadad"])
            if st.form_submit_button("Rapportera"): 
                # Här skulle update-koden köras mot DB
                st.success("Tack!")

if __name__ == "__main__":
    if st.session_state['logged_in']:
        main_app()
    else:
        login_screen()
