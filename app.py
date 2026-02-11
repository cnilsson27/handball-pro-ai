import streamlit as st
from supabase import create_client, Client
import pandas as pd
import plotly.graph_objects as go
import datetime
import time
import random
import json

# --- 1. KONFIGURATION & DESIGN ---
st.set_page_config(page_title="Handball Pro AI", page_icon="🏆", layout="wide")

st.markdown("""
<style>
    .stApp { background-color: #0E1117; font-family: 'Helvetica Neue', sans-serif; }
    
    /* Login & Containers */
    .login-container { background-color: #1F2937; padding: 40px; border-radius: 15px; border: 1px solid #374151; text-align: center; }
    
    /* Dashboard Cards */
    .card { background-color: #1F2937; padding: 20px; border-radius: 10px; border-left: 5px solid #3B82F6; margin-bottom: 10px; }
    .card-red { border-left: 5px solid #EF4444; }
    .card-green { border-left: 5px solid #10B981; }
    .card-gold { border-left: 5px solid #F59E0B; }
    
    /* Session Blocks (AI Architect) */
    .session-block { background-color: #1F2937; border-left: 4px solid #8B5CF6; padding: 15px; margin-bottom: 10px; border-radius: 5px; }
    .time-badge { background-color: #374151; color: #fff; padding: 2px 8px; border-radius: 4px; font-weight: bold; font-size: 0.8em; }
    
    /* Match Center (iPad) */
    .scoreboard { font-size: 3rem; font-weight: 900; text-align: center; background: #111827; padding: 20px; border-radius: 15px; color: #60A5FA; border: 2px solid #374151; }
    
    /* Knappar & Länkar */
    .stButton>button { width: 100%; font-weight: bold; border-radius: 8px; }
    a { text-decoration: none; color: #60A5FA; font-weight: bold; }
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
if 'generated_session' not in st.session_state: st.session_state['generated_session'] = None

# --- 4. FUNKTIONER (LOGIK) ---

def fetch_data(table):
    if not supabase: return []
    try: return supabase.table(table).select("*").execute().data
    except: return []

def add_drill_db(name, category, desc, url, source="Coach"):
    if not supabase: return
    supabase.table("drills").insert({"name": name, "category": category, "description": desc, "video_url": url, "source": source}).execute()

def update_player_status(name, wellness, status):
    if not supabase: return
    supabase.table("players").update({"wellness": wellness, "status": status}).eq("name", name).execute()

def save_full_session(date, focus, program_json):
    if not supabase: return
    # Konvertera programmet till JSON-sträng om det behövs
    supabase.table("training_sessions").insert({
        "date": str(date), "focus": focus, "intensity": "AI-Plan", "drills": program_json
    }).execute()

# --- AI SESSION ARCHITECT (DETALJERAD PLANERING) ---
def generate_ai_program(style, focus, duration):
    # Struktur
    structure = [
        {"block": "Uppvärmning", "tid": 15, "typ": "Warmup"},
        {"block": "Teknik", "tid": 20, "typ": "Tech"},
        {"block": "Huvudmoment", "tid": 40, "typ": "Main"},
        {"block": "Fys", "tid": 15, "typ": "Phys"}
    ]
    # Databas för stilar
    db = {
        "GOG (DK)": {"Warmup": "Danish dynamic warmup", "Tech": "High speed passing", "Main": "Fast break concept", "Phys": "Interval running"},
        "Barca (ES)": {"Warmup": "Football handball game", "Tech": "Pivot separation", "Main": "2vs2 screening play", "Phys": "Core stability"},
        "Magdeburg (DE)": {"Warmup": "Physical contact warmup", "Tech": "1vs1 duels", "Main": "Crossing play aggressive", "Phys": "Contrast training"}
    }
    selected = db.get(style, db["GOG (DK)"])
    
    prog = []
    curr = 0
    for p in structure:
        query = f"handball {selected[p['typ']]} {focus}"
        prog.append({
            "tid_start": curr, "tid_slut": curr + p['tid'],
            "titel": p['block'], "övning": selected[p['typ']], 
            "video": f"https://www.youtube.com/results?search_query={query.replace(' ','+')}"
        })
        curr += p['tid']
    return prog

# --- SMART VECKOPLANERING (TAPERING) ---
def generate_smart_week(match_day, focus):
    days = ["Måndag", "Tisdag", "Onsdag", "Torsdag", "Fredag", "Lördag", "Söndag"]
    idx = {"Måndag":0, "Tisdag":1, "Onsdag":2, "Torsdag":3, "Fredag":4, "Lördag":5, "Söndag":6, "Ingen match":-1}.get(match_day)
    schedule = []
    for i, d in enumerate(days):
        intens = "Medel"; content = "Teknik"; css = "card"
        if i == idx: intens="MATCH"; content="Samling & Match"; css="card-gold"
        elif i == (idx-1)%7: intens="Låg"; content="Taktik & Aktivering"; css="card-green"
        elif idx!=-1 and i==(idx-2)%7: intens="Hög"; content=f"Fys + {focus} (Tufft)"; css="card-red"
        schedule.append({"Dag": d, "Intensitet": intens, "Innehåll": content, "CSS": css})
    return schedule

# --- TAKTIKTAVLA (PLOTLY) ---
def draw_court(tactic):
    fig = go.Figure()
    fig.add_shape(type="rect", x0=0, y0=0, x1=20, y1=15, line=dict(color="white"), fillcolor="#1F2937")
    fig.add_shape(type="circle", x0=4, y0=-6, x1=16, y1=6, line_color="red")
    fig.add_shape(type="rect", x0=8.5, y0=-1, x1=11.5, y1=0, fillcolor="#FACC15")
    if tactic == "Växel":
        fig.add_trace(go.Scatter(x=[6, 10], y=[11, 12], mode='markers+text', text=['V9', 'M9'], marker=dict(size=15, color='blue')))
        fig.add_annotation(x=10, y=9, ax=6, ay=11, arrowcolor="orange")
    fig.update_layout(xaxis=dict(visible=False, range=[0,20]), yaxis=dict(visible=False, range=[-2,16]), height=350, margin=dict(l=0,r=0,t=30,b=0), title=f"Taktik: {tactic}")
    return fig

# --- 5. LOGIN SKÄRM ---
def login_screen():
    c1, c2, c3 = st.columns([1, 2, 1])
    with c2:
        st.markdown("<div class='login-container'><h1>HANDBALL PRO AI</h1>", unsafe_allow_html=True)
        t1, t2 = st.tabs(["COACH", "SPELARE"])
        with t1:
            if st.button("Logga in (Coach)"): # Förenklat för demo, lägg till lösenord om du vill
                st.session_state['logged_in']=True; st.session_state['role']="Coach"; st.rerun()
        with t2:
            players = fetch_data("players")
            if players:
                who = st.selectbox("Välj profil", [p['name'] for p in players])
                if st.button("Logga in"):
                    st.session_state['logged_in']=True; st.session_state['role']="Player"; st.session_state['user']=who; st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)

# --- 6. HUVUDMENY & APPLIKATION ---
def main_app():
    # Sidebar
    st.sidebar.image("https://cdn-icons-png.flaticon.com/512/33/33736.png", width=50)
    if st.sidebar.button("Logga ut"): st.session_state['logged_in']=False; st.rerun()
    
    if st.session_state['role'] == "Coach":
        menu = st.sidebar.radio("Coach Meny", ["🏠 Dashboard", "📡 AI Session Architect", "📅 Veckoplanering", "🔴 Live Match Center", "⚔️ Taktik & Video", "👥 Trupp & Admin"])
    else:
        menu = st.sidebar.radio("Spelar Meny", ["🏠 Min Status", "📅 Veckans Schema"])

    # --- VYER ---
    
    # 1. DASHBOARD
    if menu == "🏠 Dashboard" and st.session_state['role'] == "Coach":
        st.title("Coach Dashboard 🧠")
        pl = fetch_data("players"); dr = fetch_data("drills")
        c1, c2, c3 = st.columns(3)
        c1.metric("Trupp", len(pl)); c2.metric("Övningar", len(dr)); c3.metric("Nästa Match", "Lördag")
        
        # Visa senast skapade passet
        sess = fetch_data("training_sessions")
        if sess:
            last = sess[-1]
            st.info(f"Senast planerat: {last['date']} - {last['focus']}")

    # 2. AI SESSION ARCHITECT (DETALJERAT PASS)
    elif menu == "📡 AI Session Architect":
        st.title("AI Session Architect 📡")
        st.caption("Bygg ett detaljerat 90-minuters pass med inspiration från proffsen.")
        
        with st.form("ai_gen"):
            c1, c2 = st.columns(2)
            style = c1.selectbox("Stil", ["GOG (DK)", "Barca (ES)", "Magdeburg (DE)"])
            focus = c2.selectbox("Fokus", ["Kontring", "Försvar", "Anfall"])
            if st.form_submit_button("Generera Pass"):
                st.session_state['generated_session'] = generate_ai_program(style, focus, 90)
                st.session_state['meta'] = {"style": style, "focus": focus}
        
        if st.session_state['generated_session']:
            st.divider()
            meta = st.session_state['meta']
            st.subheader(f"Förslag: {meta['style']} - {meta['focus']}")
            
            prog = st.session_state['generated_session']
            for block in prog:
                st.markdown(f"""
                <div class="session-block">
                    <span class="time-badge">{block['tid_start']}-{block['tid_slut']} min</span>
                    <b style="font-size:1.1em; margin-left:10px;">{block['titel']}</b>
                    <br><small>AI-Val: {block['övning']}</small>
                    <br><a href="{block['video']}" target="_blank">▶️ Se Video</a>
                </div>
                """, unsafe_allow_html=True)
            
            if st.button("💾 Spara till Databas"):
                save_full_session(datetime.date.today(), meta['focus'], prog)
                st.success("Passet sparat!")

    # 3. VECKOPLANERING (TAPERING)
    elif menu == "📅 Veckoplanering":
        st.title("Smart Kalender (Vecka) 📅")
        c1, c2 = st.columns(2)
        match = c1.selectbox("Matchdag", ["Lördag", "Söndag", "Fredag"])
        foc = c2.selectbox("Veckofokus", ["Försvar", "Anfall"])
        if st.button("Skapa Vecka"):
            plan = generate_smart_week(match, foc)
            cols = st.columns(4); cols2 = st.columns(4); all_c = cols + cols2
            for i, d in enumerate(plan):
                with all_c[i]:
                    st.markdown(f"<div class='{d['CSS']}'><h3>{d['Dag']}</h3>{d['Intensitet']}<br><small>{d['Innehåll']}</small></div>", unsafe_allow_html=True)

    # 4. LIVE MATCH CENTER
    elif menu == "🔴 Live Match Center":
        st.title("Live Match Center 🔴")
        c1, c2 = st.columns([2, 1])
        with c1: st.markdown(f"<div class='scoreboard'>VI {st.session_state['home_score']} - {st.session_state['away_score']} DOM</div>", unsafe_allow_html=True)
        with c2: 
            if st.button("DOM MÅL +1"): st.session_state['away_score'] += 1; st.rerun()
        
        st.divider()
        pl = fetch_data("players")
        if pl:
            cols = st.columns(4)
            for i, p in enumerate(pl):
                with cols[i%4]:
                    st.write(f"**{p['name']}**")
                    if st.button("⚽", key=f"g{p['id']}"): 
                        st.session_state['home_score'] += 1; st.session_state['match_log'].append(f"MÅL: {p['name']}"); st.rerun()
                    if st.button("❌", key=f"m{p['id']}"): st.session_state['match_log'].append(f"MISS: {p['name']}")

    # 5. TAKTIK
    elif menu == "⚔️ Taktik & Video":
        st.title("Taktikrummet")
        sel = st.selectbox("Visa spel", ["Växel", "Japansk"])
        st.plotly_chart(draw_court(sel))

    # 6. TRUPP & ADMIN
    elif menu == "👥 Trupp & Admin":
        st.title("Truppen")
        df = pd.DataFrame(fetch_data("players"))
        if not df.empty:
            st.dataframe(df[['name', 'position', 'status', 'wellness']], use_container_width=True)
        
        st.divider()
        st.subheader("Lägg till Spelare")
        with st.form("new_p"):
            n = st.text_input("Namn"); p = st.text_input("Pos")
            if st.form_submit_button("Spara"):
                if supabase: supabase.table("players").insert({"name":n, "position":p}).execute(); st.rerun()

    # --- SPELAR VYER ---
    elif menu == "🏠 Min Status":
        st.title(f"Hej {st.session_state['user']}")
        with st.form("my_stat"):
            w = st.slider("Wellness", 1, 10, 8)
            s = st.selectbox("Status", ["Frisk", "Skadad"])
            if st.form_submit_button("Rapportera"):
                update_player_status(st.session_state['user'], w, s)
                st.success("Skickat!")

if __name__ == "__main__":
    if st.session_state['logged_in']:
        main_app()
    else:
        login_screen()
