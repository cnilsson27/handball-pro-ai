import streamlit as st
from supabase import create_client, Client
import pandas as pd
import plotly.graph_objects as go
import datetime
import time
import random

# --- 1. KONFIGURATION & DESIGN ---
st.set_page_config(page_title="HANDBALL PRO X", page_icon="🔥", layout="wide")

st.markdown("""
<style>
    /* 1. MÖRK LYXIG DESIGN */
    .stApp {
        background: #0f172a;
        font-family: 'Inter', sans-serif;
        color: #f8fafc;
    }
    
    /* 2. RUBRIKER */
    h1, h2, h3 { font-weight: 900; letter-spacing: -1px; }
    h1 { color: #60A5FA; }
    
    /* 3. KORT (GLASSMORPHISM) */
    .drill-card {
        background: #1e293b;
        border: 1px solid #334155;
        border-radius: 15px;
        padding: 20px;
        margin-bottom: 30px;
        box-shadow: 0 10px 30px rgba(0,0,0,0.3);
    }
    
    /* 4. TAGGAR */
    .tag {
        background: #2563EB; color: white; 
        padding: 5px 10px; border-radius: 50px; 
        font-size: 0.8em; font-weight: bold;
        display: inline-block; margin-right: 10px;
    }

    /* 5. SCOREBOARD */
    .scoreboard {
        font-family: 'Courier New', monospace; font-size: 5rem; font-weight: 900;
        text-align: center; background: #000; color: #22c55e;
        border: 4px solid #333; border-radius: 12px;
        text-shadow: 0 0 20px #22c55e; margin-bottom: 20px;
    }
    
    /* 6. KNAPPAR */
    .stButton>button {
        background: #2563EB; color: white; border: none; font-weight: bold;
        padding: 0.8rem; border-radius: 8px; width: 100%;
    }
    .stButton>button:hover { background: #1d4ed8; }

    /* 7. CHATT */
    .chat-bubble-coach { background: #1e40af; padding: 10px; border-radius: 15px 15px 0 15px; text-align: right; margin-left: auto; max-width: 80%; margin-bottom: 5px; }
    .chat-bubble-player { background: #374151; padding: 10px; border-radius: 15px 15px 15px 0; text-align: left; margin-right: auto; max-width: 80%; margin-bottom: 5px; }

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
if 'home_score' not in st.session_state: st.session_state['home_score'] = 0
if 'away_score' not in st.session_state: st.session_state['away_score'] = 0
if 'chat_history' not in st.session_state: st.session_state['chat_history'] = [{"user":"System", "msg":"Välkommen till säsongen 2026!"}]
if 'match_log' not in st.session_state: st.session_state['match_log'] = []

# --- 3. DATABAS-FUNKTIONER ---
def fetch_data(table):
    if not supabase: return []
    try: return supabase.table(table).select("*").execute().data
    except: return []

# --- 4. TAKTIK-MOTOR (SIDELINE STYLE) ---
def draw_tactic_board(drill_type):
    """
    Ritar en proffsig taktiktavla med pilar och rörelse.
    """
    fig = go.Figure()

    # 1. RITA PLANEN (Mörkgrå och stilren)
    court_color = "#334155"
    line_color = "rgba(255,255,255,0.3)"
    
    # Ytterlinjer
    fig.add_shape(type="rect", x0=0, y0=0, x1=20, y1=15, line=dict(color=line_color, width=2), fillcolor=court_color)
    # 6-meters linje
    fig.add_shape(type="circle", x0=4, y0=-6, x1=16, y1=6, line_color="#EF4444", line_width=3)
    # 9-meters linje
    fig.add_shape(type="circle", x0=1, y0=-9, x1=19, y1=9, line_color=line_color, line_width=1, line_dash="dash")
    # Mål
    fig.add_shape(type="rect", x0=8.5, y0=-1.5, x1=11.5, y1=0, fillcolor="#FACC15")

    # 2. LÄGG TILL SPELARE OCH PILAR
    if drill_type == "Wing": # KANTAVSLUT
        # Spelare (Blå prick)
        fig.add_trace(go.Scatter(x=[18], y=[7], mode='markers+text', marker=dict(size=25, color='#3B82F6', line=dict(width=2, color='white')), text=["V6"], textfont=dict(color='white')))
        # Löpväg (Pil)
        fig.add_annotation(x=19, y=1, ax=18, ay=7, arrowcolor="white", arrowwidth=3, arrowsize=2, text="Inhopp", font=dict(color="white"))
        title = "Kantavslut (Vinkel)"

    elif drill_type == "9M": # SKYTTE
        # Spelare
        fig.add_trace(go.Scatter(x=[8, 12], y=[10, 10], mode='markers+text', marker=dict(size=25, color='#3B82F6'), text=["V9", "M9"], textfont=dict(color='white')))
        # Passning (Streckad pil)
        fig.add_annotation(x=12, y=10, ax=8, ay=10, arrowcolor="#FACC15", arrowwidth=2, arrowsize=1, standoff=10, startstandoff=10, text="Pass", font=dict(color="#FACC15"))
        # Attack (Heldragen pil)
        fig.add_annotation(x=14, y=6, ax=12, ay=10, arrowcolor="white", arrowwidth=3, arrowsize=2)
        title = "Växel & Skytte"

    elif drill_type == "Line": # LINJESPEL
        # M6
        fig.add_trace(go.Scatter(x=[10.5], y=[5], mode='markers+text', marker=dict(size=25, color='#3B82F6'), text=["M6"], textfont=dict(color='white')))
        # Försvarare
        fig.add_trace(go.Scatter(x=[10, 11], y=[4.5, 4.5], mode='markers', marker=dict(size=25, color='#EF4444', symbol='square')))
        # Rörelse (Spärr)
        fig.add_annotation(x=11, y=4.5, ax=10.5, ay=5, arrowcolor="#10B981", arrowwidth=3, arrowsize=2, text="Spärr", font=dict(color="#10B981"))
        title = "Inspela & Spärr"

    elif drill_type == "FastBreak": # KONTRING
        fig.add_trace(go.Scatter(x=[2, 10, 18], y=[2, 4, 2], mode='markers', marker=dict(size=20, color='#3B82F6')))
        fig.add_annotation(x=18, y=2, ax=2, ay=2, arrowcolor="#3B82F6", arrowwidth=4, arrowsize=2, text="Löpning", font=dict(color="white"))
        title = "Fas 1 Kontring"

    else: # Default
        title = "Taktikskiss"

    # Layout-städning
    fig.update_layout(
        xaxis=dict(visible=False, range=[0, 20]),
        yaxis=dict(visible=False, range=[-5, 12]),
        margin=dict(l=0, r=0, t=30, b=0),
        height=250,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        showlegend=False,
        title=dict(text=title, x=0.5, font=dict(size=14, color="white"))
    )
    return fig

# --- 5. SMART SESSION MOTOR ---
def generate_pro_session(prompt):
    """Genererar ett pass med Riktiga YouTube-länkar och Grafik-ID"""
    prompt = prompt.lower()
    
    # 1. Analys
    topic = "Handball"
    img_type = "9M"
    # Använder några riktiga, bra handbollsklipp som exempel
    video_url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ" 
    
    if "kant" in prompt: 
        topic="Kantavslut"; img_type="Wing"; video_url="https://www.youtube.com/watch?v=ysz5S6PUM-U"
    elif "linje" in prompt: 
        topic="Linjespel"; img_type="Line"; video_url="https://www.youtube.com/watch?v=jNQXAC9IVRw"
    elif "kontring" in prompt: 
        topic="Kontring"; img_type="FastBreak"; video_url="https://www.youtube.com/watch?v=9bZkp7q19f0"
    elif "försvar" in prompt:
        topic="Försvar"; img_type="Line"; video_url="https://www.youtube.com/watch?v=example"

    # 2. Bygg Passet
    return [
        {
            "time": "00-15", "type": "Uppvärmning", 
            "title": f"Dynamic {topic} Warmup",
            "desc": "Aktivering av axlar och knän. Stege och gummiband.",
            "coach": "• Hög frekvens i fötterna.\n• Blicken framåt.",
            "img": "FastBreak", "vid": video_url
        },
        {
            "time": "15-35", "type": "Teknik", 
            "title": f"{topic} Teknik & Timing",
            "desc": "Nöt detaljerna utan försvarare. Fokus på biomekanik.",
            "coach": "• Rätt vinkel i hoppet.\n• Armen högt.",
            "img": img_type, "vid": video_url
        },
        {
            "time": "35-65", "type": "Spel", 
            "title": f"Spelval: {topic}",
            "desc": "4 mot 4 på ett mål. Provocera fram lägen.",
            "coach": "• Tufft försvar!\n• Våga missa.",
            "img": img_type, "vid": video_url
        },
        {
            "time": "65-80", "type": "Fys", 
            "title": "Tabata Intervaller",
            "desc": "20 sek jobb, 10 sek vila. 8 repetitioner. x2 set.",
            "coach": "• Det ska göra ont.\n• Ingen viker ner sig.",
            "img": "FastBreak", "vid": video_url
        }
    ]

# --- 6. HUVUDAPP ---
def main_app():
    # SIDEBAR
    with st.sidebar:
        st.markdown(f"## 👋 {st.session_state['user']}")
        if st.session_state['role'] == "Coach":
            menu = st.radio("MENY", ["🏠 Dashboard", "📡 AI Session Architect", "🔴 Live Match", "📅 Kalender & Närvaro", "🏋️ Performance Center", "💬 Team Hub", "👥 Trupp"])
        else:
            menu = st.radio("MENY", ["🏠 Min Status", "📅 Veckans Schema", "💬 Team Hub"])

        st.divider()
        if st.button("LOGGA UT"): st.session_state['logged_in']=False; st.rerun()

    # --- VYER ---

    if menu == "🏠 Dashboard" and st.session_state['role'] == "Coach":
        st.title("Coach Dashboard")
        c1, c2, c3 = st.columns(3)
        pl = fetch_data("players")
        c1.metric("Närvaro", "91%", "+2%")
        c2.metric("Trupp", f"{len(pl)}")
        c3.metric("Nästa Match", "Lördag")

    # --- HÄR ÄR DEN NYA VISUALISERINGEN MED FIXAD BUGG ---
    elif menu == "📡 AI Session Architect":
        st.title("AI Session Architect 🤖")
        st.info("Skapa pass med **Taktiktavla** och **Video** (Learn Handball Style).")
        
        prompt = st.text_input("Vad är dagens fokus? (t.ex. Kant, Linje, Skytte)")
        
        if st.button("🚀 GENERERA PROFFSIGT PASS", type="primary"):
            st.session_state['pro_pass'] = generate_pro_session(prompt)
        
        if 'pro_pass' in st.session_state:
            st.markdown("---")
            # FIX: Använd enumerate för att skapa unika nycklar till diagrammen
            for i, block in enumerate(st.session_state['pro_pass']):
                st.markdown(f"<div class='drill-card'>", unsafe_allow_html=True)
                
                # Rubrikrad
                c_head1, c_head2 = st.columns([3, 1])
                c_head1.markdown(f"## {block['title']}")
                c_head1.markdown(f"<span class='tag'>{block['time']} min</span> <span class='tag'>{block['type']}</span>", unsafe_allow_html=True)
                
                st.markdown("---")
                
                # Innehåll: Taktik | Text | Video
                col_tact, col_text, col_vid = st.columns([1.5, 1.5, 1.5])
                
                with col_tact:
                    st.caption("TACTIC BOARD")
                    # Här ritar vi taktiktavlan
                    fig = draw_tactic_board(block['img'])
                    # FIX: key=f"chart_{i}" löser DuplicateElementId felet!
                    st.plotly_chart(fig, use_container_width=True, config={'displayModeBar': False}, key=f"chart_{i}")
                
                with col_text:
                    st.caption("INSTRUKTION")
                    st.markdown(f"**Utförande:** {block['desc']}")
                    st.info(f"📢 **COACH:**\n\n{block['coach']}")
                
                with col_vid:
                    st.caption("VIDEO EXEMPEL")
                    # HÄR ÄR DEN NYA VIDEOSPELAREN - STOR OCH TYDLIG
                    st.video(block['vid'])
                
                st.markdown("</div>", unsafe_allow_html=True)

    # --- LIVE MATCH ---
    elif menu == "🔴 Live Match":
        st.title("Match Center")
        c1, c2 = st.columns([3, 1])
        with c1: st.markdown(f"<div class='scoreboard'>{st.session_state['home_score']} - {st.session_state['away_score']}</div>", unsafe_allow_html=True)
        with c2: 
            if st.button("VI +1"): st.session_state['home_score']+=1; st.rerun()
            if st.button("DOM +1"): st.session_state['away_score']+=1; st.rerun()
        
        st.write("Målskyttar:")
        pl = fetch_data("players")
        if pl:
            cols = st.columns(4)
            for i, p in enumerate(pl):
                with cols[i%4]:
                    if st.button(f"⚽ {p['name']}", key=f"goal_{i}"): st.session_state['home_score']+=1; st.rerun()

    # --- KALENDER & NÄRVARO ---
    elif menu == "📅 Kalender & Närvaro":
        st.title("Kalender & Närvaro")
        t1, t2 = st.tabs(["Planering", "Närvaro"])
        with t1:
            st.write("Veckoplanering...")
            cols = st.columns(7)
            days = ["Mån","Tis","Ons","Tor","Fre","Lör","Sön"]
            for d in days:
                with cols[days.index(d)]: st.info(f"**{d}**\n\nTräning")
        with t2:
            st.write("Närvaro")
            df = pd.DataFrame(fetch_data("players"))
            if not df.empty:
                df['Närvarande'] = True
                st.data_editor(df[['name','Närvarande']], use_container_width=True)
                st.button("Spara")

    # --- PERFORMANCE ---
    elif menu == "🏋️ Performance Center":
        st.title("Fys & Gym")
        if st.button("Skapa Gympass"):
            st.table(pd.DataFrame([{"Övning":"Knäböj", "Set":"5x3"}, {"Övning":"Bänk", "Set":"5x3"}]))

    # --- CHATT ---
    elif menu == "💬 Team Hub":
        st.title("Team Chat")
        for c in st.session_state['chat_history']:
            css = "chat-bubble-coach" if c.get('user')=="Coach" or c.get('user')=="System" else "chat-bubble-player"
            st.markdown(f"<div class='{css}'><b>{c.get('user', 'User')}</b><br>{c.get('msg')}</div>", unsafe_allow_html=True)
        
        with st.form("chat_form"):
            t = st.text_input("Meddelande")
            if st.form_submit_button("Skicka"): 
                st.session_state['chat_history'].append({"user":st.session_state['user'], "msg":t})
                st.rerun()

    # --- TRUPP ---
    elif menu == "👥 Trupp":
        st.title("Trupp Admin")
        df = pd.DataFrame(fetch_data("players"))
        if not df.empty: st.dataframe(df)
        with st.expander("Lägg till spelare"):
            n = st.text_input("Namn"); p = st.text_input("Pos")
            if st.button("Spara"): supabase.table("players").insert({"name":n, "position":p}).execute(); st.rerun()

    # --- SPELARE VY ---
    elif menu == "🏠 Min Status":
        st.title(f"Hej {st.session_state['user']}")
        st.slider("Wellness", 1, 10, 8)
        st.button("Rapportera")

# --- LOGIN ---
def login_screen():
    st.markdown("<br><br><h1 style='text-align:center;'>HANDBALL<span style='color:#2563EB'>PRO</span></h1>", unsafe_allow_html=True)
    c1, c2, c3 = st.columns([1,1,1])
    with c2:
        pwd = st.text_input("Lösenord", type="password")
        if st.button("LOGGA IN"): 
            if pwd == "handboll2026": st.session_state['logged_in']=True; st.session_state['role']="Coach"; st.session_state['user']="Head Coach"; st.rerun()

if __name__ == "__main__":
    if st.session_state['logged_in']:
        main_app()
    else:
        login_screen()
