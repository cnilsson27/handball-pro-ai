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
    
    /* 3. GLASSMORPHISM CARDS */
    .glass-card {
        background: rgba(30, 41, 59, 0.7);
        backdrop-filter: blur(12px);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 16px;
        padding: 24px;
        margin-bottom: 20px;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.2);
    }
    
    /* Session Timeline Design (NY!) */
    .timeline-block {
        border-left: 4px solid #3B82F6;
        background: rgba(255,255,255,0.05);
        margin-left: 20px;
        padding: 15px;
        position: relative;
        margin-bottom: 15px;
        border-radius: 0 10px 10px 0;
    }
    .timeline-time {
        position: absolute;
        left: -85px;
        top: 15px;
        font-weight: bold;
        color: #60A5FA;
        width: 60px;
        text-align: right;
    }
    .timeline-dot {
        position: absolute;
        left: -6px;
        top: 20px;
        width: 8px;
        height: 8px;
        background: #60A5FA;
        border-radius: 50%;
        box-shadow: 0 0 10px #60A5FA;
    }

    /* 4. CHATT BUBBLOR */
    .chat-container { display: flex; flex-direction: column; gap: 10px; }
    .chat-bubble-coach { 
        align-self: flex-end; 
        background: linear-gradient(90deg, #1e40af, #3b82f6); 
        padding: 12px 18px; border-radius: 18px 18px 2px 18px; 
        max-width: 70%; text-align: right; margin-left: auto;
    }
    .chat-bubble-player { 
        align-self: flex-start; 
        background: #374151; 
        padding: 12px 18px; border-radius: 18px 18px 18px 2px; 
        max-width: 70%; text-align: left; margin-right: auto;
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

    /* 6. KNAPPAR & PRINT */
    .stButton>button {
        background: linear-gradient(90deg, #2563EB, #4F46E5);
        border: none; color: white; font-weight: 700; padding: 0.8rem 1.2rem;
        border-radius: 10px; width: 100%; transition: all 0.3s ease;
    }
    @media print {
        .stSidebar, .stButton, .no-print { display: none !important; }
        .stApp { background: white !important; color: black !important; }
        .glass-card { background: white !important; border: 1px solid #ccc !important; box-shadow: none !important; color: black !important; }
        .timeline-time { color: black !important; }
        .timeline-block { border-left: 4px solid black !important; background: #eee !important; color: black !important; }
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
if 'user' not in st.session_state: st.session_state['user'] = None
if 'chat_history' not in st.session_state: st.session_state['chat_history'] = [{"user":"System", "msg":"Välkommen till säsongen 2026! 🚀", "role":"system"}]
if 'match_log' not in st.session_state: st.session_state['match_log'] = []
if 'home_score' not in st.session_state: st.session_state['home_score'] = 0
if 'away_score' not in st.session_state: st.session_state['away_score'] = 0

# --- 3. DATA & LOGIK (UPPDATERAD AI MOTOR) ---

def fetch_data(table):
    if not supabase: return []
    try: return supabase.table(table).select("*").execute().data
    except: return []

# DEN NYA SMARTA MOTOR (ANALYZER)
def generate_smart_session_v2(user_prompt):
    """
    PRO VERSION: Genererar detaljerade instruktioner, coach-tips och YouTube-sökord.
    """
    user_prompt = user_prompt.lower()
    
    # 1. Identifiera Fokus & Skapa Kontext
    topic = "Handball General"
    if "kant" in user_prompt or "v6" in user_prompt or "h6" in user_prompt: topic = "Wing Shooting"
    elif "m6" in user_prompt or "linje" in user_prompt: topic = "Pivot Play"
    elif "niometer" in user_prompt or "skytte" in user_prompt: topic = "Backcourt Shooting"
    elif "kontring" in user_prompt: topic = "Fast Break"
    elif "försvar" in user_prompt: topic = "Aggressive Defense"
    elif "målvakt" in user_prompt: topic = "Goalkeeper"
    
    # 2. Bygg Passet (90 min)
    plan = []
    
    # BLOCK 1: Uppvärmning
    plan.append({
        "time": "00-15",
        "phase": "Uppvärmning & Aktivering",
        "drill": f"Dynamic Warmup ({topic})",
        "desc": "Börja med generell cirkulation (löpning). Gå över till dynamisk rörlighet för axlar och höfter. Avsluta med grenspecifik aktivering: Gummiband för axlar och snabba fötter i stege.",
        "coaching": "• Noggrannhet i rörelserna.\n• Öka pulsen successivt.\n• Fokusera på 'Prehab' för axlarna.",
        "video_q": f"handball dynamic warmup {topic}"
    })
    
    # BLOCK 2: Teknik
    plan.append({
        "time": "15-35",
        "phase": "Teknik & Detaljer",
        "drill": f"{topic} Technical Drills",
        "desc": f"Isolerad teknikträning för {topic}. Ingen försvarare till en början, fokusera på korrekt utförande, timing och biomekanik. Jobba med många repetitioner.",
        "coaching": "• Rätt armföring och fotarbete.\n• Hög koncentration varje repetition.\n• Ge individuell feedback.",
        "video_q": f"handball technical training {topic} drills"
    })
    
    # BLOCK 3: Huvudmoment (Spel)
    plan.append({
        "time": "35-65",
        "phase": "Huvudmoment (Spel)",
        "drill": f"Concept Play: {topic}",
        "desc": f"Applicera tekniken i spelmoment. Kör 4 mot 4 eller 6 mot 6 på ett mål. {user_prompt.capitalize()}. Provocera fram situationer där de måste använda det vi tränat på.",
        "coaching": "• Stanna spelet när de gör rätt (positiv förstärkning).\n• Kräv matchtempo i besluten.\n• Acceptera tekniska fel, men inte felbeslut.",
        "video_q": f"handball tactical training {topic}"
    })
    
    # BLOCK 4: Fys
    phys_type = "Strength" if "styrka" in user_prompt else "Cardio"
    plan.append({
        "time": "65-80",
        "phase": "Fys & Puls",
        "drill": f"High Intensity {phys_type}",
        "desc": "Korta intensiva intervaller. Antingen Tabata (20s jobb/10s vila) eller klassiska 'Idioten'. Syftet är att tömma glykogendepåerna och träna pannbenet.",
        "coaching": "• Ingen teknik, bara vilja.\n• Peppa varandra högljutt.\n• Ingen får ge upp.",
        "video_q": f"handball {phys_type} drill intervals"
    })
    
    # BLOCK 5: Avslut
    plan.append({
        "time": "80-90",
        "phase": "Nedvarvning",
        "drill": "Stretching & Samling",
        "desc": "Kort stretching och sammanfattning av passet. Vad gjorde vi bra idag?",
        "coaching": "• Positivt avslut.\n• Påminn om nästa träning.",
        "video_q": "handball team cooldown"
    })
    
    return plan
# (Behåll de andra funktionerna som de är)
def generate_smart_week(match_day, focus):
    days = ["Mån", "Tis", "Ons", "Tor", "Fre", "Lör", "Sön"]
    idx = {"Mån":0, "Tis":1, "Ons":2, "Tor":3, "Fre":4, "Lör":5, "Sön":6, "Ingen match":-1}.get(match_day[:3])
    schedule = []
    for i, d in enumerate(days):
        intens = "Medel"; content = "Teknik"; css = "glass-card"
        if idx != -1:
            if i == idx: intens="MATCH"; content="Samling & Match"; css="glass-card card-gold"
            elif i == (idx-1)%7: intens="Låg"; content="Taktik & Aktivering"; css="glass-card card-green"
            elif i == (idx-2)%7 or i == (idx-3)%7: intens="Hög"; content=f"Fys + {focus} (Tufft)"; css="glass-card card-red"
        schedule.append({"Dag": d, "Intensitet": intens, "Innehåll": content, "CSS": css})
    return schedule

def draw_court(tactic):
    fig = go.Figure()
    fig.add_shape(type="rect", x0=0, y0=0, x1=20, y1=15, line=dict(color="rgba(255,255,255,0.3)", width=2), fillcolor="rgba(255,255,255,0.05)")
    fig.add_shape(type="circle", x0=4, y0=-6, x1=16, y1=6, line_color="#EF4444", line_width=3)
    fig.add_shape(type="rect", x0=8.5, y0=-1, x1=11.5, y1=0, fillcolor="#FACC15")
    if tactic == "Växel":
        fig.add_trace(go.Scatter(x=[6, 10], y=[11, 12], mode='markers+text', text=['V9', 'M9'], textfont=dict(color='white', size=14), marker=dict(size=30, color='#3B82F6')))
        fig.add_annotation(x=10, y=9, ax=6, ay=11, arrowcolor="#F59E0B", arrowwidth=3, arrowsize=1.5)
    fig.update_layout(xaxis=dict(visible=False, range=[0,20]), yaxis=dict(visible=False, range=[-2,16]), height=400, margin=dict(l=0,r=0,t=20,b=0), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
    return fig

def generate_gym_program(phase):
    if phase == "Uppbyggnad": prog = [{"Övning": "Knäböj", "Set": "4x10"}, {"Övning": "Bänkpress", "Set": "4x10"}]; foc = "Hypertrofi"
    elif phase == "Maxstyrka": prog = [{"Övning": "Tung Knäböj", "Set": "5x3"}, {"Övning": "Marklyft", "Set": "3x3"}]; foc = "Nervsystem"
    else: prog = [{"Övning": "Frivändning", "Set": "4x3"}, {"Övning": "Boxhopp", "Set": "5x3"}]; foc = "Explosivitet"
    return prog, foc

def generate_preseason_plan(weeks):
    return [{"Vecka": i, "Fokus": "Grundfys & Volym" if i<weeks/3 else "Tung Styrka" if i<(weeks/3)*2 else "Explosivitet"} for i in range(1, weeks+1)]

# --- 4. LOGIN ---
def login_screen():
    st.markdown("<br><br>", unsafe_allow_html=True)
    c1, c2, c3 = st.columns([1, 1, 1])
    with c2:
        st.markdown("""
        <div style="background:rgba(17,24,39,0.95); padding:40px; border-radius:24px; border:1px solid #374151; text-align:center;">
            <h1 style='font-size:3.5rem; margin-bottom:0;'>HANDBALL<span style='color:#3B82F6'>PRO</span></h1>
            <p style='color:#94A3B8; letter-spacing:3px; font-size:0.9rem; margin-bottom:30px;'>ULTIMATE EDITION</p>
        </div>
        """, unsafe_allow_html=True)
        tab1, tab2 = st.tabs(["🔒 COACH", "🏃 SPELARE"])
        with tab1:
            pwd = st.text_input("Lösenord", type="password")
            if st.button("LOGGA IN COACH", use_container_width=True):
                if pwd == "handboll2026": st.session_state['logged_in']=True; st.session_state['role']="Coach"; st.session_state['user']="Head Coach"; st.rerun()
        with tab2:
            players = fetch_data("players")
            if players:
                who = st.selectbox("Välj profil", [p['name'] for p in players])
                if st.button("LOGGA IN", use_container_width=True): st.session_state['logged_in']=True; st.session_state['role']="Player"; st.session_state['user']=who; st.rerun()

# --- 5. MAIN APP ---
def main_app():
    with st.sidebar:
        st.markdown(f"## 👋 {st.session_state['user']}")
        if st.session_state['role'] == "Coach":
            menu = st.radio("MENY", ["🏠 Dashboard", "📅 Kalender & Närvaro", "📡 AI Session Architect", "🔴 Live Match", "📈 Statistik", "🏋️ Performance Center", "⚔️ Taktik & Video", "💬 Team Hub", "👥 Trupp & Data"])
        else:
            menu = st.radio("MENY", ["🏠 Min Status", "📅 Veckans Schema", "💬 Team Hub"])
        st.divider()
        if st.button("LOGGA UT"): st.session_state['logged_in']=False; st.rerun()

    # --- 1. DASHBOARD ---
    if menu == "🏠 Dashboard" and st.session_state['role'] == "Coach":
        st.markdown("# Dashboard 🧠")
        c1, c2, c3, c4 = st.columns(4)
        pl = fetch_data("players")
        skadade = len([p for p in pl if p.get('status') != 'Frisk'])
        c1.markdown(f"""<div class="glass-card card-blue"><h3>Närvaro</h3><h2>88%</h2></div>""", unsafe_allow_html=True)
        c2.markdown(f"""<div class="glass-card card-red"><h3>Skador</h3><h2>{skadade}</h2></div>""", unsafe_allow_html=True)
        c3.markdown(f"""<div class="glass-card card-green"><h3>Form</h3><h2>8.2</h2></div>""", unsafe_allow_html=True)
        c4.markdown(f"""<div class="glass-card card-gold"><h3>Nästa Match</h3><h2>Lör</h2></div>""", unsafe_allow_html=True)
        st.info("💡 **Tips:** Använd 'AI Session Architect' för att planera dagens pass.")

    # --- 2. AI SESSION ARCHITECT (DEN NYA SMARTA MOTOR!) ---
    # --- 2. AI SESSION ARCHITECT ---
    elif menu == "📡 AI Session Architect":
        st.markdown("# AI Session Architect 🤖")
        st.markdown("""
        <div class="glass-card">
            <h3>Vad vill du träna idag?</h3>
            <p style="color:#aaa;">Skriv fritt, t.ex: <i>'Vi behöver träna på kantskott och snabba uppspel, men avsluta med tung fys.'</i></p>
        </div>
        """, unsafe_allow_html=True)

        user_input = st.text_area("Beskriv dina önskemål:", height=100)
        
        if st.button("🚀 GENERERA DETALJERAT PROGRAM", use_container_width=True):
            if user_input:
                with st.spinner("AI Scoutar YouTube och skriver instruktioner..."):
                    time.sleep(1.5)
                    st.session_state['gen_pass_v2'] = generate_smart_session_v2(user_input)
            else:
                st.warning("Skriv något i rutan först!")

        if 'gen_pass_v2' in st.session_state:
            st.markdown("---")
            st.subheader("Ditt Skräddarsydda Pass")
            
            # Print-knapp
            if st.button("🖨️ Öppna Utskriftsvy"): st.toast("Tryck Ctrl+P (Cmd+P) för att skriva ut")

            for block in st.session_state['gen_pass_v2']:
                # Skapa sök-url
                search_query = block['video_q'].replace(" ", "+")
                youtube_url = f"https://www.youtube.com/results?search_query={search_query}"
                
                # HTML för varje kort
                html_code = f"""
                <div style="margin-bottom: 20px; padding: 20px; background: rgba(30, 41, 59, 0.7); border-radius: 15px; border-left: 5px solid #3B82F6; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
                    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px;">
                        <h3 style="margin: 0; color: white;">{block['phase']}</h3>
                        <span style="background: #3B82F6; color: white; padding: 4px 10px; border-radius: 10px; font-weight: bold; font-size: 0.9em;">{block['time']} min</span>
                    </div>
                    
                    <p style="font-size: 1.1em; color: #E2E8F0; font-weight: bold; margin-bottom: 5px;">
                        📌 Övning: {block['drill']}
                    </p>
                    
                    <p style="color: #CBD5E1; margin-bottom: 15px;">
                        {block['desc']}
                    </p>
                    
                    <div style="background: rgba(0,0,0,0.2); padding: 15px; border-radius: 8px; margin-bottom: 15px; border-left: 3px solid #F59E0B;">
                        <b style="color: #F59E0B; display: block; margin-bottom: 5px;">📢 COACHING POINTS:</b>
                        <div style="color: #94A3B8; white-space: pre-line;">{block['coaching']}</div>
                    </div>

                    <a href="{youtube_url}" target="_blank" style="text-decoration: none;">
                        <div style="background: #EF4444; color: white; text-align: center; padding: 10px; border-radius: 8px; font-weight: bold; transition: background 0.3s;">
                            ▶️ SE PÅ YOUTUBE
                        </div>
                    </a>
                </div>
                """
                st.markdown(html_code, unsafe_allow_html=True)


    # --- 3. KALENDER ---
    elif menu == "📅 Kalender & Närvaro":
        st.markdown("# Kalender & Närvaro")
        tab1, tab2 = st.tabs(["📅 PLANERING", "✅ NÄRVARO"])
        with tab1:
            c1, c2 = st.columns(2)
            match = c1.selectbox("Matchdag", ["Lördag", "Söndag", "Fredag"])
            foc = c2.selectbox("Fokus", ["Försvar", "Anfall"])
            if st.button("Generera Smart Vecka"): st.session_state['week_plan'] = generate_smart_week(match, foc)
            if 'week_plan' in st.session_state:
                cols = st.columns(7)
                for i, d in enumerate(st.session_state['week_plan']):
                    with cols[i]: st.markdown(f"<div class='{d['CSS']}' style='font-size:0.8em; padding:10px;'><b>{d['Dag']}</b><br>{d['Intensitet']}<hr>{d['Innehåll']}</div>", unsafe_allow_html=True)
        with tab2:
            st.caption("Närvarokontroll")
            df = pd.DataFrame(fetch_data("players"))
            if not df.empty:
                df['Närvarande'] = True
                st.data_editor(df[['name','Närvarande']], use_container_width=True)
                st.button("Spara")

    # --- 4. LIVE MATCH ---
    elif menu == "🔴 Live Match Center":
        st.markdown("# Live Match")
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
                    if st.button(f"⚽ {p['name']}", key=f"g{i}"): st.session_state['home_score']+=1; st.rerun()

    # --- 5. STATISTIK ---
    elif menu == "📈 Statistik":
        st.markdown("# Statistik")
        st.caption("Wellness & Belastning över tid")
        # Fake data för demo
        data = pd.DataFrame({"Dag": ["Mån", "Tis", "Ons", "Tor", "Fre"], "Wellness": [8, 7, 6, 8, 9]})
        st.plotly_chart(px.line(data, x="Dag", y="Wellness", template="plotly_dark"), use_container_width=True)

    # --- 6. PERFORMANCE ---
    elif menu == "🏋️ Performance Center":
        st.markdown("# Performance Center")
        t1, t2 = st.tabs(["GYM", "FÖRSÄSONG"])
        with t1:
            ph = st.selectbox("Fas", ["Uppbyggnad", "Maxstyrka", "Explosivitet"])
            if st.button("Skapa"):
                p, f = generate_gym_program(ph)
                st.info(f)
                st.table(pd.DataFrame(p))
        with t2:
            w = st.slider("Veckor", 4, 16, 12)
            if st.button("Generera"): st.dataframe(pd.DataFrame(generate_preseason_plan(w)), use_container_width=True)

    # --- 7. TAKTIK ---
    elif menu == "⚔️ Taktik & Video":
        st.markdown("# Taktik")
        s = st.selectbox("Spel", ["Växel", "Övergång"])
        st.plotly_chart(draw_court(s), use_container_width=True)
        st.file_uploader("Ladda upp videoanalys")

    # --- 8. CHATT ---
    elif menu == "💬 Team Hub":
        st.markdown("# Team Chat")
        for c in st.session_state['chat_history']:
            css = "chat-bubble-coach" if c.get('role')=="Coach" or c['user']=="Coach" or c['user']=="System" else "chat-bubble-player"
            st.markdown(f"<div class='{css}'><b>{c['user']}</b><br>{c['msg']}</div>", unsafe_allow_html=True)
        with st.form("chat"):
            t = st.text_input("Meddelande")
            if st.form_submit_button("Skicka"): st.session_state['chat_history'].append({"user":st.session_state['user'], "msg":t, "role":st.session_state['role']}); st.rerun()

    # --- 9. ADMIN ---
    elif menu == "👥 Trupp & Data":
        st.markdown("# Admin")
        df = pd.DataFrame(fetch_data("players"))
        if not df.empty: st.data_editor(df, use_container_width=True)
        with st.expander("Lägg till spelare"):
            n = st.text_input("Namn"); p = st.text_input("Pos")
            if st.button("Spara"): supabase.table("players").insert({"name":n, "position":p}).execute(); st.rerun()

    # --- SPELARE ---
    elif menu == "🏠 Min Status":
        st.markdown(f"# Hej {st.session_state['user']}")
        with st.form("s"):
            st.slider("Wellness", 1, 10, 8)
            if st.form_submit_button("Skicka"): st.success("Sparat!")

if __name__ == "__main__":
    if st.session_state['logged_in']:
        main_app()
    else:
        login_screen()
