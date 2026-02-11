import streamlit as st
from supabase import create_client, Client
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import datetime
import time
import random
import numpy as np # Nytt bibliotek för animering

# --- 1. KONFIGURATION & DESIGN ---
st.set_page_config(page_title="HANDBALL PRO ULTIMATE", page_icon="🔥", layout="wide")

st.markdown("""
<style>
    /* Grunddesign */
    .stApp { background: linear-gradient(135deg, #0f172a 0%, #1e1b4b 100%); color: #f8fafc; font-family: 'Inter', sans-serif; }
    
    /* Knappar */
    .stButton>button { background: linear-gradient(90deg, #2563EB, #4F46E5); border: none; color: white; border-radius: 8px; font-weight: bold; transition: 0.3s; }
    .stButton>button:hover { transform: scale(1.02); box-shadow: 0 0 15px rgba(59, 130, 246, 0.5); }
    
    /* Containers */
    [data-testid="stVerticalBlock"] > [style*="flex-direction: column;"] > [data-testid="stVerticalBlock"] {
        background: rgba(30, 41, 59, 0.5); border: 1px solid rgba(255,255,255,0.1); border-radius: 12px; padding: 15px; backdrop-filter: blur(10px);
    }

    /* Scoreboard */
    .scoreboard { font-family: 'Courier New', monospace; font-size: 4rem; font-weight: 900; text-align: center; background: #000; color: #22c55e; border: 4px solid #333; border-radius: 10px; margin-bottom: 20px; text-shadow: 0 0 10px #22c55e; }

    /* Chatt */
    .chat-bubble-coach { background: #1e40af; padding: 10px; border-radius: 15px 15px 0 15px; text-align: right; margin-left: auto; max-width: 80%; margin-bottom: 5px; }
    .chat-bubble-player { background: #374151; padding: 10px; border-radius: 15px 15px 15px 0; text-align: left; margin-right: auto; max-width: 80%; margin-bottom: 5px; }
    
    /* Video Embed */
    .video-container { position: relative; padding-bottom: 56.25%; height: 0; overflow: hidden; max-width: 100%; border-radius: 10px; border: 1px solid #444; }
    .video-container iframe { position: absolute; top: 0; left: 0; width: 100%; height: 100%; }
</style>
""", unsafe_allow_html=True)

# --- 2. BACKEND ---
@st.cache_resource
def init_connection():
    try:
        url = st.secrets["supabase"]["url"]
        key = st.secrets["supabase"]["key"]
        return create_client(url, key)
    except: return None

supabase = init_connection()

# State
if 'logged_in' not in st.session_state: st.session_state['logged_in'] = False
if 'role' not in st.session_state: st.session_state['role'] = None
if 'user' not in st.session_state: st.session_state['user'] = None
if 'chat_history' not in st.session_state: st.session_state['chat_history'] = [{"user":"System", "msg":"Välkommen till säsongen 2026!", "role":"system"}]
if 'match_log' not in st.session_state: st.session_state['match_log'] = []
if 'home_score' not in st.session_state: st.session_state['home_score'] = 0
if 'away_score' not in st.session_state: st.session_state['away_score'] = 0

# --- 3. ANIMERAD TAKTIKMOTOR (PLOTLY) ---
def get_animated_drill(img_type):
    """
    Skapar en animerad plot som visar rörelse.
    """
    # Skapa frames för animation
    frames = []
    
    # Grundinställningar
    x_start, y_start = 0, 0
    x_end, y_end = 0, 0
    steps = 20 # Antal bildrutor
    
    if img_type == "Wing": # Kantinspring
        x_path = np.linspace(19, 16, steps)
        y_path = np.linspace(7, 2, steps)
        title = "Kantavslut (Inspring)"
    elif img_type == "Line": # M6 Spärr
        x_path = np.linspace(12, 14, steps)
        y_path = np.linspace(0, 0, steps) # Står stilla mest
        title = "M6 Spärr"
    elif img_type == "9M": # 9M Skytte
        x_path = np.linspace(12, 10, steps)
        y_path = np.linspace(-2, 0, steps)
        title = "Växel & Skytte"
    elif img_type == "FastBreak": # Kontring
        x_path = np.linspace(2, 18, steps)
        y_path = np.linspace(0, 0, steps)
        title = "Uppspel / Kontring"
    else: # Default (Uppvärmning)
        x_path = np.linspace(10, 10, steps)
        y_path = np.linspace(-5, 5, steps)
        title = "Rörelse"

    # Skapa Frames
    for i in range(steps):
        frames.append(go.Frame(data=[
            go.Scatter(x=[x_path[i]], y=[y_path[i]], mode='markers', marker=dict(color='#3B82F6', size=25, line=dict(width=2, color='white')))
        ]))

    # Grundbilden (Startläget)
    fig = go.Figure(
        data=[go.Scatter(x=[x_path[0]], y=[y_path[0]], mode='markers', marker=dict(color='#3B82F6', size=25))],
        layout=go.Layout(
            xaxis=dict(range=[0, 20], visible=False),
            yaxis=dict(range=[-8, 8], visible=False),
            title=dict(text=title, font=dict(color="white")),
            updatemenus=[dict(type="buttons", buttons=[dict(label="▶️ Spela", method="animate", args=[None, {"frame": {"duration": 50, "redraw": True}, "fromcurrent": True}])])],
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            height=250,
            margin=dict(l=0, r=0, t=30, b=0),
            showlegend=False
        ),
        frames=frames
    )
    
    # Rita planen (Statisk bakgrund)
    fig.add_shape(type="rect", x0=0, y0=0, x1=20, y1=15, line=dict(color="rgba(255,255,255,0.2)"))
    fig.add_shape(type="circle", x0=10, y0=-6, x1=22, y1=6, line_color="#EF4444", line_width=2)
    fig.add_shape(type="rect", x0=18.5, y0=-1.5, x1=20, y1=1.5, fillcolor="#FACC15")
    
    return fig

# --- 4. SMART SESSION LOGIK ---
def generate_smart_session_v3(user_prompt):
    user_prompt = user_prompt.lower()
    topic = "Handball"
    img = "General"
    video_id = "dQw4w9WgXcQ" # Default (RickRoll som placeholder, byt till riktiga IDn)

    if "kant" in user_prompt: 
        topic="Kantavslut"; img="Wing"; video_id="hW--r5l8iK4" # Exempel ID
    elif "linje" in user_prompt: 
        topic="Linjespel"; img="Line"; video_id="_Z7_vjO_t_o"
    elif "niometer" in user_prompt: 
        topic="Skytte"; img="9M"; video_id="P_q3B2G-2tM"
    elif "kontring" in user_prompt: 
        topic="Kontring"; img="FastBreak"; video_id="7g4gT12345" # Fake ID

    plan = []
    # Block 1: Uppvärmning
    plan.append({"time":"00-15", "phase":"Uppvärmning", "drill":f"Dynamic {topic}", "desc":"Puls och rörlighet.", "img":"General", "vid": "warmup_vid_id"})
    # Block 2: Teknik
    plan.append({"time":"15-35", "phase":"Teknik", "drill":f"{topic} Teknik", "desc":"Nöt detaljer utan press.", "img":img, "vid": video_id})
    # Block 3: Spel
    plan.append({"time":"35-65", "phase":"Spel", "drill":f"Spelval: {topic}", "desc":"6 mot 6 med fokus på ämnet.", "img":img, "vid": video_id})
    # Block 4: Fys
    plan.append({"time":"65-80", "phase":"Fys", "drill":"Intervaller", "desc":"Töm tanken.", "img":"FastBreak", "vid": "phys_vid_id"})
    
    return plan

# --- ÖVRIGA FUNKTIONER ---
def fetch_data(table):
    if not supabase: return []
    try: return supabase.table(table).select("*").execute().data
    except: return []

def save_attendance(date, attendance_data):
    if not supabase: return
    rows = [{"date": str(date), "player_name": n, "status": s} for n, s in attendance_data.items()]
    supabase.table("attendance").insert(rows).execute()

def generate_smart_week(match, focus):
    return [{"Dag": d, "Intensitet": "Hög" if i==2 else "Låg", "Innehåll": f"{focus}"} for i,d in enumerate(["Mån","Tis","Ons","Tor","Fre","Lör","Sön"])]

# --- 5. LOGIN ---
def login_screen():
    st.markdown("<br><br>", unsafe_allow_html=True)
    c1, c2, c3 = st.columns([1, 1, 1])
    with c2:
        st.markdown("<h1 style='text-align:center;'>HANDBALL<span style='color:#3B82F6'>PRO</span></h1>", unsafe_allow_html=True)
        pwd = st.text_input("Lösenord", type="password")
        if st.button("LOGGA IN"): 
            if pwd == "handboll2026": st.session_state['logged_in']=True; st.session_state['role']="Coach"; st.session_state['user']="Head Coach"; st.rerun()

# --- 6. MAIN APP ---
def main_app():
    with st.sidebar:
        st.markdown(f"## 👋 {st.session_state['user']}")
        menu = st.radio("MENY", ["🏠 Dashboard", "📅 Kalender", "📡 AI Session Architect", "🔴 Live Match", "🏋️ Performance", "⚔️ Taktik", "💬 Team Hub", "👥 Admin"])
        if st.button("LOGGA UT"): st.session_state['logged_in']=False; st.rerun()

    if menu == "🏠 Dashboard":
        st.title("Dashboard")
        c1, c2, c3 = st.columns(3)
        c1.metric("Närvaro", "92%"); c2.metric("Form", "8.5"); c3.metric("Nästa Match", "Lördag")

    elif menu == "📡 AI Session Architect":
        st.title("AI Session Architect (The Sideline Killer) 🤖")
        st.info("Genererar pass med Animerade Övningar och Inbäddad Video.")
        
        prompt = st.text_input("Vad vill du träna? (t.ex. 'Kant', 'Niometer', 'Kontring')")
        if st.button("Generera Visualiserat Pass"):
            st.session_state['viz_pass'] = generate_smart_session_v3(prompt)
        
        if 'viz_pass' in st.session_state:
            st.divider()
            for i, block in enumerate(st.session_state['viz_pass']):
                with st.container(border=True):
                    c1, c2, c3 = st.columns([1, 2, 2])
                    
                    # Kolumn 1: Info
                    with c1:
                        st.markdown(f"## {block['time']}")
                        st.caption(block['phase'])
                        st.markdown(f"**{block['drill']}**")
                        st.write(block['desc'])
                    
                    # Kolumn 2: ANIMATION
                    with c2:
                        st.caption("🔹 TAKTIK (Klicka Play)")
                        fig = get_animated_drill(block['img'])
                        st.plotly_chart(fig, use_container_width=True, key=f"anim_{i}")
                    
                    # Kolumn 3: VIDEO (Inbäddad)
                    with c3:
                        st.caption("🎬 INSTRUKTION")
                        # Fejkade videor för demo (du byter IDn i funktionen)
                        # Detta bäddar in YouTube direkt i rutan!
                        st.markdown(f"""
                        <div class="video-container">
                            <iframe src="https://www.youtube.com/embed/{block['vid']}" frameborder="0" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" allowfullscreen></iframe>
                        </div>
                        """, unsafe_allow_html=True)

    elif menu == "🔴 Live Match":
        st.title("Live Match")
        c1, c2 = st.columns([3,1])
        with c1: st.markdown(f"<div class='scoreboard'>{st.session_state['home_score']} - {st.session_state['away_score']}</div>", unsafe_allow_html=True)
        with c2: 
            if st.button("VI +1"): st.session_state['home_score']+=1; st.rerun()
            if st.button("DOM +1"): st.session_state['away_score']+=1; st.rerun()

    elif menu == "📅 Kalender":
        st.title("Kalender")
        if st.button("Generera Vecka"): 
            w = generate_smart_week("Lördag", "Anfall")
            cols = st.columns(7)
            for i, d in enumerate(w):
                with cols[i]: st.info(f"**{d['Dag']}**\n\n{d['Innehåll']}")
                
    elif menu == "💬 Team Hub":
        st.title("Chatt")
        for c in st.session_state['chat_history']:
            st.write(f"{c['user']}: {c['msg']}")
        msg = st.text_input("Meddelande")
        if st.button("Skicka"): st.session_state['chat_history'].append({"user":"Coach", "msg":msg}); st.rerun()

    elif menu == "👥 Admin":
        st.title("Trupp")
        df = pd.DataFrame(fetch_data("players"))
        if not df.empty: st.dataframe(df)

if __name__ == "__main__":
    if st.session_state['logged_in']:
        main_app()
    else:
        login_screen()
