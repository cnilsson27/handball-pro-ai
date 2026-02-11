import streamlit as st
from supabase import create_client, Client
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import datetime
import time
import random
import json

# --- 1. KONFIGURATION & DESIGN ---
st.set_page_config(page_title="HANDBALL PRO VISUAL", page_icon="🔥", layout="wide")

st.markdown("""
<style>
    /* 1. GRUNDDESIGN */
    .stApp {
        background: linear-gradient(135deg, #0f172a 0%, #1e1b4b 100%);
        font-family: 'Inter', sans-serif;
        color: #f8fafc;
    }
    
    /* 2. KNAPPAR */
    .stButton>button {
        background: linear-gradient(90deg, #2563EB, #4F46E5);
        border: none; color: white; font-weight: 700; padding: 0.6rem 1.2rem;
        border-radius: 8px; width: 100%; transition: all 0.3s ease;
    }
    .stButton>button:hover {
        box-shadow: 0 0 15px rgba(37, 99, 235, 0.5); transform: scale(1.02);
    }
    
    /* 3. CONTAINERS */
    [data-testid="stVerticalBlock"] > [style*="flex-direction: column;"] > [data-testid="stVerticalBlock"] {
        background-color: rgba(30, 41, 59, 0.5);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 12px;
        padding: 15px;
        backdrop-filter: blur(10px);
    }

    /* 4. CHATT BUBBLOR */
    .chat-bubble-coach { 
        background: linear-gradient(90deg, #1e40af, #3b82f6); 
        padding: 10px 15px; border-radius: 15px 15px 2px 15px; 
        margin-bottom: 5px; text-align: right; margin-left: auto; max-width: 80%;
    }
    .chat-bubble-player { 
        background: #374151; padding: 10px 15px; border-radius: 15px 15px 15px 2px; 
        margin-bottom: 5px; text-align: left; margin-right: auto; max-width: 80%;
    }

    /* 5. SCOREBOARD */
    .scoreboard {
        font-family: 'Courier New', monospace; font-size: 4rem; font-weight: 900;
        text-align: center; background: #000; color: #22c55e;
        padding: 10px; border-radius: 10px; border: 4px solid #333;
        text-shadow: 0 0 10px #22c55e; margin-bottom: 20px;
    }
    
    /* 6. SKRIVBORD (Print) */
    @media print {
        .stSidebar, .stButton, .no-print { display: none !important; }
        .stApp { background: white !important; color: black !important; }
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

# --- 3. LOGIK: AI SESSION ARCHITECT (NU MED SYFTE & BILD-TYP) ---
def generate_smart_session_v2(user_prompt):
    user_prompt = user_prompt.lower()
    
    # Identifiera Ämne
    topic = "Handball General"
    img_type = "FullCourt" # Standardbild
    
    if "kant" in user_prompt or "v6" in user_prompt or "h6" in user_prompt: 
        topic = "Wing Shooting"
        img_type = "Wing"
    elif "m6" in user_prompt or "linje" in user_prompt: 
        topic = "Pivot Play"
        img_type = "Line"
    elif "niometer" in user_prompt or "skytte" in user_prompt: 
        topic = "Backcourt Shooting"
        img_type = "9M"
    elif "kontring" in user_prompt: 
        topic = "Fast Break"
        img_type = "FastBreak"
    elif "försvar" in user_prompt: 
        topic = "Aggressive Defense"
        img_type = "Defense"
    elif "målvakt" in user_prompt: 
        topic = "Goalkeeper"
        img_type = "Goal"
    
    # Bygg Passet (5 Block)
    plan = []
    
    # 1. Uppvärmning
    plan.append({
        "time": "00-15", "phase": "Uppvärmning", 
        "drill": f"Dynamic Warmup ({topic})",
        "desc": "Börja med generell cirkulation. Gå över till dynamisk rörlighet. Avsluta med grenspecifik aktivering.",
        "why": "Förbereda senor och muskler för hög belastning och minska skaderisken.",
        "coaching": "• Noggrannhet i rörelserna.\n• Öka pulsen successivt.",
        "img": "Warmup", # Bildtyp
        "video_q": f"handball dynamic warmup {topic}"
    })
    
    # 2. Teknik
    plan.append({
        "time": "15-35", "phase": "Teknik & Detalj", 
        "drill": f"{topic} Technical Drills",
        "desc": f"Isolerad teknikträning för {topic}. Ingen press från försvarare till en början.",
        "why": "Nöta in korrekt rörelsemönster så att det sitter i ryggmärgen under stress.",
        "coaching": "• Rätt armföring och fotarbete.\n• Hög koncentration.",
        "img": img_type, # Anpassad bild
        "video_q": f"handball technical training {topic} drills"
    })
    
    # 3. Spel
    plan.append({
        "time": "35-65", "phase": "Huvudmoment (Spel)", 
        "drill": f"Concept Play: {topic}",
        "desc": f"Applicera tekniken i spelmoment 4mot4 eller 6mot6. {user_prompt.capitalize()}.",
        "why": "Lära er fatta rätt beslut i matchliknande situationer och högt tempo.",
        "coaching": "• Stanna spelet vid bra aktioner.\n• Kräv matchtempo.",
        "img": "FullCourt", # Helplan
        "video_q": f"handball tactical training {topic}"
    })
    
    # 4. Fys
    phys_type = "Strength" if "styrka" in user_prompt else "Cardio"
    plan.append({
        "time": "65-80", "phase": "Fys & Puls", 
        "drill": f"High Intensity {phys_type}",
        "desc": "Korta intensiva intervaller (t.ex. Tabata eller Idioten).",
        "why": "Bygga pannben och orka hålla fokus sista 10 minuterna av matchen.",
        "coaching": "• Ingen teknik, bara vilja.\n• Peppa varandra.",
        "img": "Phys", # Fysbild
        "video_q": f"handball {phys_type} drill intervals"
    })
    
    # 5. Avslut
    plan.append({
        "time": "80-90", "phase": "Avslut", 
        "drill": "Samling & Nedvarvning",
        "desc": "Kort stretching och sammanfattning av passet.",
        "why": "Sänka pulsen och reflektera över vad vi lärt oss.",
        "coaching": "• Positivt avslut.",
        "img": "Warmup",
        "video_q": "handball team cooldown"
    })
    
    return plan

# --- BILD-GENERATOR (RITAR SMÅ TAKTIKBILDER) ---
def get_drill_diagram(img_type):
    """Skapar en liten taktisk skiss baserat på övningstyp"""
    fig = go.Figure()
    
    # Rita Planen (Halvplan för de flesta)
    fig.add_shape(type="rect", x0=0, y0=0, x1=20, y1=15, line=dict(color="rgba(255,255,255,0.2)", width=2)) # Ytterlinje
    fig.add_shape(type="circle", x0=10, y0=-6, x1=22, y1=6, line_color="#EF4444", line_width=2) # 6m (Simulerad)
    fig.add_shape(type="circle", x0=8, y0=-8, x1=24, y1=8, line_color="white", line_width=1, line_dash="dash") # 9m
    fig.add_shape(type="rect", x0=18.5, y0=-1.5, x1=20, y1=1.5, fillcolor="#FACC15") # Mål
    
    # Lägg till spelare beroende på typ
    if img_type == "Wing":
        # Fokus på kanten
        fig.add_trace(go.Scatter(x=[18, 16], y=[7, 5], mode='markers', marker=dict(size=15, color='#3B82F6'), name="Anfall"))
        fig.add_annotation(x=19, y=1, ax=18, ay=7, arrowcolor="white", arrowwidth=2) # Pil mot mål
        title = "Kantavslut / Vinkel"
        
    elif img_type == "Line":
        # Fokus på linjen
        fig.add_trace(go.Scatter(x=[16, 14], y=[0, 2], mode='markers', marker=dict(size=15, color='#3B82F6'), name="M6"))
        fig.add_trace(go.Scatter(x=[15], y=[0.5], mode='markers', marker=dict(size=15, color='#EF4444'), name="Försvar"))
        title = "Linjespel / Spärr"

    elif img_type == "9M":
        # Skytte utifrån
        fig.add_trace(go.Scatter(x=[10, 10, 10], y=[-4, 0, 4], mode='markers', marker=dict(size=15, color='#3B82F6')))
        fig.add_annotation(x=18, y=0, ax=10, ay=0, arrowcolor="white", arrowwidth=2)
        title = "Skytte 9M"

    elif img_type == "Defense":
        # 6-0 Uppställning
        y_pos = [-5, -3, -1, 1, 3, 5]
        fig.add_trace(go.Scatter(x=[15]*6, y=y_pos, mode='markers', marker=dict(size=15, color='#EF4444')))
        title = "Försvar (6-0)"

    elif img_type == "FastBreak":
        # Pilar framåt
        fig.add_trace(go.Scatter(x=[2, 8, 14], y=[0, 2, -2], mode='markers', marker=dict(size=15, color='#3B82F6')))
        fig.add_annotation(x=18, y=0, ax=2, ay=0, arrowcolor="#10B981", arrowwidth=3)
        title = "Kontring / Uppspel"
        
    elif img_type == "Phys":
        # Koner
        fig.add_trace(go.Scatter(x=[5, 10, 15], y=[0, 0, 0], mode='markers', marker=dict(symbol='triangle-up', size=20, color='#F59E0B')))
        title = "Fys / Löpning"
        
    else:
        # Uppvärmning / General
        title = "Övningsyta"

    fig.update_layout(
        xaxis=dict(visible=False, range=[0,20]), 
        yaxis=dict(visible=False, range=[-8,8]), 
        height=180, width=250, # Liten bild
        margin=dict(l=0,r=0,t=25,b=0), 
        paper_bgcolor="rgba(0,0,0,0)", 
        plot_bgcolor="rgba(0,0,0,0)",
        title=dict(text=title, font=dict(color="white", size=12), x=0.5),
        showlegend=False
    )
    return fig

# --- ÖVRIGA FUNKTIONER ---
def fetch_data(table):
    if not supabase: return []
    try: return supabase.table(table).select("*").execute().data
    except: return []

def save_attendance(date, attendance_data):
    if not supabase: return
    rows = [{"date": str(date), "player_name": name, "status": status} for name, status in attendance_data.items()]
    supabase.table("attendance").insert(rows).execute()

def get_player_stats():
    players = fetch_data("players")
    dates = pd.date_range(end=datetime.date.today(), periods=10).strftime("%Y-%m-%d").tolist()
    data = []
    if players:
        for p in players:
            for d in dates:
                data.append({"Datum": d, "Namn": p['name'], "Wellness": max(1, min(10, (p.get('wellness', 8) or 8) + random.randint(-2, 2))), "RPE": random.randint(3, 9)})
    return pd.DataFrame(data)

def generate_smart_week(match_day, focus):
    days = ["Mån", "Tis", "Ons", "Tor", "Fre", "Lör", "Sön"]
    idx = {"Mån":0, "Tis":1, "Ons":2, "Tor":3, "Fre":4, "Lör":5, "Sön":6, "Ingen match":-1}.get(match_day[:3])
    schedule = []
    for i, d in enumerate(days):
        intens = "Medel"; content = "Teknik"; css = "border-left: 5px solid #60A5FA;" 
        if idx != -1:
            if i == idx: intens="MATCH"; content="Samling & Match"; css="border-left: 5px solid #F59E0B;" 
            elif i == (idx-1)%7: intens="Låg"; content="Taktik & Aktivering"; css="border-left: 5px solid #10B981;" 
            elif i == (idx-2)%7 or i == (idx-3)%7: intens="Hög"; content=f"Fys + {focus}"; css="border-left: 5px solid #EF4444;" 
        schedule.append({"Dag": d, "Intensitet": intens, "Innehåll": content, "CSS": css})
    return schedule

def draw_court(tactic):
    fig = go.Figure()
    fig.add_shape(type="rect", x0=0, y0=0, x1=20, y1=15, line=dict(color="rgba(255,255,255,0.3)", width=2), fillcolor="rgba(255,255,255,0.05)")
    fig.add_shape(type="circle", x0=4, y0=-6, x1=16, y1=6, line_color="#EF4444", line_width=3)
    fig.add_shape(type="rect", x0=8.5, y0=-1, x1=11.5, y1=0, fillcolor="#FACC15")
    if tactic == "Växel":
        fig.add_trace(go.Scatter(x=[6, 10], y=[11, 12], mode='markers+text', text=['V9', 'M9'], textfont=dict(color='white'), marker=dict(size=30, color='#3B82F6')))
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
        <div style="background:rgba(17,24,39,0.95); padding:40px; border-radius:24px; border:1px solid #374151; text-align:center; box-shadow: 0 20px 50px rgba(0,0,0,0.5);">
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
        c1.metric("Närvaro", "88%")
        c2.metric("Skador", f"{skadade}")
        c3.metric("Form", "8.2")
        c4.metric("Nästa Match", "Lör")

    # --- 2. AI SESSION ARCHITECT (NU MED BILDER OCH SYFTE) ---
    elif menu == "📡 AI Session Architect":
        st.markdown("# AI Session Architect 🤖")
        st.info("Skriv vad du vill träna nedan. AI skapar ett pass med SYFTE, BILD och VIDEO.")

        user_input = st.text_area("Beskriv dina önskemål:", height=100)
        
        if st.button("🚀 GENERERA 90-MIN PROGRAM", type="primary", use_container_width=True):
            if user_input:
                with st.spinner("Analyserar... Ritar taktiktavlor..."):
                    time.sleep(1)
                    st.session_state['gen_pass_v2'] = generate_smart_session_v2(user_input)
            else:
                st.warning("Skriv något i rutan först!")

        if 'gen_pass_v2' in st.session_state:
            st.divider()
            
            if st.button("🖨️ Utskriftsvy (Ctrl+P)"): st.toast("Tryck Ctrl+P")

            for block in st.session_state['gen_pass_v2']:
                yt_search = block['video_q'].replace(" ", "+")
                yt_url = f"https://www.youtube.com/results?search_query={yt_search}"
                
                with st.container(border=True):
                    # Kolumnlayout: Tid/Fas | BILD | Detaljer
                    c1, c2, c3 = st.columns([1, 2, 4])
                    
                    with c1:
                        st.markdown(f"## {block['time']}")
                        st.caption("min")
                        st.markdown(f"**{block['phase']}**")
                    
                    with c2:
                        # HÄR RITAS BILDEN UPP!
                        fig = get_drill_diagram(block['img'])
                        st.plotly_chart(fig, config={'displayModeBar': False}, use_container_width=True)

                    with c3:
                        st.subheader(block['drill'])
                        
                        # NY SEKTION: SYFTE (The Why)
                        st.markdown(f"💡 **VARFÖR? (Syfte):**")
                        st.caption(f"{block['why']}")
                        
                        st.markdown(f"📝 **UTFÖRANDE:** {block['desc']}")
                        st.info(f"📢 **COACHING POINTS:**\n\n{block['coaching']}")
                        
                        st.link_button("▶️ Se Videoexempel", yt_url)

    # --- 3. KALENDER ---
    elif menu == "📅 Kalender & Närvaro":
        st.markdown("# Kalender")
        tab1, tab2 = st.tabs(["PLANERING", "NÄRVARO"])
        with tab1:
            c1, c2 = st.columns(2)
            match = c1.selectbox("Matchdag", ["Lördag", "Söndag", "Fredag"])
            foc = c2.selectbox("Fokus", ["Försvar", "Anfall"])
            if st.button("Skapa Vecka"): st.session_state['week_plan'] = generate_smart_week(match, foc)
            if 'week_plan' in st.session_state:
                cols = st.columns(7)
                for i, d in enumerate(st.session_state['week_plan']):
                    with cols[i]:
                        with st.container(border=True):
                            st.write(f"**{d['Dag']}**")
                            st.caption(d['Intensitet'])
                            st.write(d['Innehåll'])
        with tab2:
            st.write("Närvarokontroll")
            df = pd.DataFrame(fetch_data("players"))
            if not df.empty:
                df['Närvarande'] = True
                st.data_editor(df[['name','Närvarande']], use_container_width=True)
                st.button("Spara")

    # --- 4. LIVE MATCH ---
    elif menu == "🔴 Live Match":
        st.markdown("# Live Match")
        c1, c2, c3 = st.columns([1, 3, 1])
        with c2: st.markdown(f"<div class='scoreboard'>{st.session_state['home_score']} - {st.session_state['away_score']}</div>", unsafe_allow_html=True)
        with c3: 
            if st.button("DOM +1"): st.session_state['away_score']+=1; st.rerun()
            if st.button("VI +1"): st.session_state['home_score']+=1; st.rerun()
        pl = fetch_data("players")
        if pl:
            cols = st.columns(4)
            for i, p in enumerate(pl):
                with cols[i%4]:
                    if st.button(f"⚽ {p['name']}", key=f"g{i}"): st.session_state['home_score']+=1; st.rerun()

    # --- 5. STATISTIK ---
    elif menu == "📈 Statistik":
        st.markdown("# Statistik")
        data = pd.DataFrame({"Dag": ["Mån", "Tis", "Ons", "Tor", "Fre"], "Wellness": [8, 7, 6, 8, 9]})
        st.plotly_chart(px.line(data, x="Dag", y="Wellness", template="plotly_dark"), use_container_width=True)

    # --- 6. PERFORMANCE ---
    elif menu == "🏋️ Performance Center":
        st.markdown("# Performance Center")
        t1, t2 = st.tabs(["GYM", "FÖRSÄSONG"])
        with t1:
            if st.button("Skapa Maxstyrka"):
                st.table(pd.DataFrame([{"Övning":"Knäböj", "Set":"5x3"}, {"Övning":"Bänk", "Set":"5x3"}]))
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
        st.markdown(f"# Hej {st.session_state['user']} 👋")
        with st.form("s"):
            st.slider("Wellness", 1, 10, 8)
            if st.form_submit_button("Skicka"): st.success("Sparat!")

if __name__ == "__main__":
    if st.session_state['logged_in']:
        main_app()
    else:
        login_screen()
