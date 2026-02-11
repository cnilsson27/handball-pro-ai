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
    /* 1. MÖRK PRO DESIGN */
    .stApp { background: #0f172a; font-family: 'Inter', sans-serif; color: #f8fafc; }
    
    /* 2. RUBRIKER & TAGGAR */
    h1, h2 { font-weight: 900; letter-spacing: -0.5px; color: #fff; }
    h3 { color: #60A5FA; font-weight: 800; }
    .tag { background: #2563EB; color: white; padding: 4px 10px; border-radius: 4px; font-size: 0.75em; font-weight: bold; text-transform: uppercase; }
    .tag-time { background: #334155; color: #94A3B8; margin-left: 10px; }

    /* 3. ÖVNINGSKORT (CONTAINER) */
    .drill-container {
        background-color: #1e293b;
        border: 1px solid #334155;
        border-radius: 12px;
        padding: 25px;
        margin-bottom: 30px;
        box-shadow: 0 4px 20px rgba(0,0,0,0.4);
    }

    /* 4. SEKTIONER I KORTET */
    .section-title { color: #94A3B8; font-size: 0.8em; font-weight: bold; text-transform: uppercase; margin-bottom: 5px; display: block; }
    .highlight-box { background: rgba(59, 130, 246, 0.1); border-left: 3px solid #3B82F6; padding: 10px; margin: 10px 0; border-radius: 0 8px 8px 0; }
    
    /* 5. KNAPPAR */
    .stButton>button { background: #2563EB; color: white; border: none; font-weight: bold; padding: 0.8rem; border-radius: 8px; width: 100%; }
    .stButton>button:hover { background: #1d4ed8; }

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

# --- 3. DEN NYA TAKTIK-MOTORN (VISUELLT STÖD) ---
def draw_tactic_board(drill_type):
    """Genererar en taktiktavla baserat på övningstyp."""
    fig = go.Figure()

    # Planen (Mörkgrå & Proffsig)
    line_col = "rgba(255,255,255,0.4)"
    fig.add_shape(type="rect", x0=0, y0=0, x1=20, y1=15, line=dict(color=line_col, width=2), fillcolor="#334155")
    fig.add_shape(type="circle", x0=10, y0=-6, x1=22, y1=6, line_color="#EF4444", line_width=2) # 6m
    fig.add_shape(type="circle", x0=8, y0=-8, x1=24, y1=8, line_color=line_col, line_width=1, line_dash="dash") # 9m
    fig.add_shape(type="rect", x0=18.5, y0=-1.5, x1=20, y1=1.5, fillcolor="#FACC15") # Mål

    # Dynamiska element
    if drill_type == "Wing": # KANT
        fig.add_trace(go.Scatter(x=[18, 16], y=[7, 5], mode='markers+text', marker=dict(size=20, color='#3B82F6', line=dict(width=2, color='white')), text=["V6",""], textfont=dict(color='white')))
        fig.add_annotation(x=19, y=1, ax=18, ay=7, arrowcolor="white", arrowwidth=2, arrowsize=2, text="Inhopp")
        
    elif drill_type == "9M": # SKYTTE
        fig.add_trace(go.Scatter(x=[8, 12], y=[8, 8], mode='markers+text', marker=dict(size=20, color='#3B82F6'), text=["V9","M9"], textfont=dict(color='white')))
        fig.add_annotation(x=14, y=5, ax=12, ay=8, arrowcolor="white", arrowwidth=2, arrowsize=2)
        fig.add_annotation(x=12, y=8, ax=8, ay=8, arrowcolor="#FACC15", arrowwidth=2, arrowsize=1, text="Växel")

    elif drill_type == "Line": # LINJE
        fig.add_trace(go.Scatter(x=[15], y=[2], mode='markers', marker=dict(size=20, color='#3B82F6'))) # M6
        fig.add_trace(go.Scatter(x=[14.5], y=[1.5], mode='markers', marker=dict(size=20, color='#EF4444', symbol='square'))) # Försvar
        fig.add_annotation(x=15.5, y=1, ax=15, ay=2, arrowcolor="#10B981", arrowwidth=2, text="Spärr")

    elif drill_type == "FastBreak": # KONTRING
        fig.add_trace(go.Scatter(x=[2, 10, 18], y=[0, 3, -1], mode='markers', marker=dict(size=18, color='#3B82F6')))
        fig.add_annotation(x=18, y=-1, ax=2, ay=0, arrowcolor="#3B82F6", arrowwidth=3, arrowsize=2, text="Fas 1")

    # FIXAT: Här var felet tidigare (plot_bgcolor="rgba(0,0,0,0)")
    fig.update_layout(
        xaxis=dict(visible=False, range=[0,20]), 
        yaxis=dict(visible=False, range=[-6,10]), 
        margin=dict(l=0,r=0,t=0,b=0), 
        height=250, 
        paper_bgcolor="rgba(0,0,0,0)", 
        plot_bgcolor="rgba(0,0,0,0)", 
        showlegend=False
    )
    return fig

# --- 4. DEN DETALJERADE "HJÄRNAN" (AI GENERATOR) ---
def generate_ultimate_session(user_input):
    """
    Här skapar vi passet. Detaljerat, strukturerat och med RIKTIGT innehåll.
    """
    prompt = user_input.lower()
    
    # 1. Identifiera tema
    theme = "General"
    if "kant" in prompt: theme = "Wing"
    elif "niometer" in prompt or "skytte" in prompt: theme = "9M"
    elif "linje" in prompt: theme = "Line"
    elif "kontring" in prompt: theme = "FastBreak"
    elif "försvar" in prompt: theme = "Defense"

    # 2. Databas med "Learn Handball"-kvalitet på innehållet
    # Vi använder riktiga (eller representativa) YouTube-länkar
    content_db = {
        "Wing": {
            "warmup": {"name": "Målvaktsuppvärmning (Kant)", "vid": "https://www.youtube.com/watch?v=ysz5S6PUM-U"},
            "tech": {
                "name": "Kantskott: Upphopp & Vinkel", 
                "vid": "https://www.youtube.com/watch?v=ysz5S6PUM-U",
                "desc": "Isolerad träning från kanten utan försvarare. Spelarna står på led och får passning från M9.",
                "why": "För att öva in rätt teknik i upphoppet (satsa utåt) och landa säkert.",
                "how": "1. Starta i hörnet.\n2. Explosiv satsning ut i banan.\n3. Hoppa inåt mot 7-meterslinjen (inte mot mål).\n4. Håll armen högt.",
                "coach": "• Satsa 100% i löpningen.\n• Titta på målvakten innan skott.\n• Landa på ytterfoten."
            },
            "game": {"name": "Kantövergång i Spel", "vid": "https://www.youtube.com/watch?v=ysz5S6PUM-U"},
            "img": "Wing"
        },
        "9M": {
            "warmup": {"name": "Passningsfyrkant", "vid": "https://www.youtube.com/watch?v=P_q3B2G-2tM"},
            "tech": {
                "name": "Skytte: Växel & Hoppskott", 
                "vid": "https://www.youtube.com/watch?v=P_q3B2G-2tM",
                "desc": "Växelspel mellan V9 och M9 som avslutas med hoppskott över zonförsvar (koner).",
                "why": "Skapa timing i växeln och få skytten i fart mot mål.",
                "how": "1. M9 attackerar mitt, släpper till V9.\n2. V9 kommer i båge.\n3. 3-stegsrytm och explosivt hopp.",
                "coach": "• Få bollen i luften om möjligt.\n• Armen bakåt tidigt ('Ladda bössan')."
            },
            "game": {"name": "3 mot 2 Övertal", "vid": "https://www.youtube.com/watch?v=P_q3B2G-2tM"},
            "img": "9M"
        },
        # (Fallback för andra teman...)
        "General": {
            "warmup": {"name": "Generell Uppvärmning", "vid": "https://www.youtube.com/watch?v=x43p3p4x33k"},
            "tech": {"name": "Passning & Mottagning", "vid": "https://www.youtube.com/watch?v=x43p3p4x33k", "desc":"Grundläggande teknik.", "why":"Basen i handboll.", "how":"Spring.", "coach":"• Fokus."},
            "game": {"name": "Spel 6 mot 6", "vid": "https://www.youtube.com/watch?v=x43p3p4x33k"},
            "img": "FastBreak"
        }
    }
    
    # Hämta data baserat på tema (fallback till General om det saknas)
    data = content_db.get(theme, content_db["General"])
    
    # 3. Bygg schemat (Tid, Fas, Data)
    session = []
    
    # Block 1
    session.append({
        "time": "00-15", "type": "UPPVÄRMNING", "img": "FastBreak",
        "title": data['warmup']['name'],
        "video": data['warmup']['vid'],
        "desc": "Puls, rörlighet och aktivering av axlar med gummiband.",
        "why": "Förbereda kroppen och minska skaderisk.",
        "how": "1. Löpning 5 min.\n2. Dynamisk rörlighet.\n3. Passningar i par.",
        "coach": "• Få upp värmen.\n• Noggrannhet i passningarna."
    })
    
    # Block 2 (Huvudteknik - Detaljerat)
    session.append({
        "time": "15-40", "type": "TEKNIK", "img": data['img'],
        "title": data['tech']['name'],
        "video": data['tech']['vid'],
        "desc": data['tech']['desc'],
        "why": data['tech']['why'],
        "how": data['tech']['how'],
        "coach": data['tech']['coach']
    })
    
    # Block 3
    session.append({
        "time": "40-70", "type": "SPEL", "img": "FastBreak",
        "title": f"Spelmoment: {theme}",
        "video": data['game']['vid'],
        "desc": "Spel 4 mot 4 eller 6 mot 6 på ett mål. Fokusera på att använda tekniken vi precis tränat på.",
        "why": "Överföra teknik till matchsituation med beslutsfattande.",
        "how": "Dela upp laget. Anfallarna får poäng om de gör mål via den tränade rörelsen.",
        "coach": "• Blås av vid bra prestationer (beröm).\n• Kräv matchtempo."
    })
    
    # Block 4
    session.append({
        "time": "70-90", "type": "FYS", "img": "FastBreak",
        "title": "Högintensiva Intervaller",
        "video": "https://www.youtube.com/watch?v=x43p3p4x33k", # Generisk fys-video
        "desc": "Tabata (20 sek arbete, 10 sek vila) x 8 repetitioner. Övning: 'Burpees' eller 'Linjelöpning'.",
        "why": "Bygga mjölksyratålighet och pannben.",
        "how": "Körs i grupp. Alla startar samtidigt.",
        "coach": "• Ingen fuskar.\n• Peppa varandra!"
    })

    return session

# --- 5. HUVUDAPPLIKATIONEN ---
def main_app():
    # --- SIDEBAR ---
    with st.sidebar:
        st.markdown(f"## 👋 {st.session_state['user']}")
        menu = st.radio("NAVIGERING", ["🏠 Dashboard", "📡 AI Session Architect", "🔴 Live Match", "📅 Kalender", "🏋️ Fys & Gym"])
        st.divider()
        if st.button("LOGGA UT"): st.session_state['logged_in']=False; st.rerun()

    # --- DASHBOARD ---
    if menu == "🏠 Dashboard":
        st.title("Coach Dashboard")
        c1,c2,c3 = st.columns(3)
        c1.metric("Närvaro", "92%"); c2.metric("Nästa Match", "Lördag"); c3.metric("Fokus", "Försvar")

    # --- THE "KILLER" FEATURE: AI SESSION ARCHITECT ---
    elif menu == "📡 AI Session Architect":
        st.title("AI Session Architect 🧠")
        st.markdown("Skapa detaljerade träningspass med **Taktik**, **Video** och **Djupgående Instruktioner**.")
        
        c1, c2 = st.columns([3, 1])
        with c1:
            prompt = st.text_input("Vad vill du träna idag? (T.ex. 'Kantskott', 'Niometer', 'Kontring')")
        with c2:
            st.write("")
            st.write("")
            generate = st.button("🚀 SKAPA PASS", type="primary")

        if generate:
            st.session_state['ultimate_pass'] = generate_ultimate_session(prompt)

        # VISA PASSET (OM DET FINNS)
        if 'ultimate_pass' in st.session_state:
            st.markdown("---")
            
            # Loopa igenom varje block i passet
            for i, block in enumerate(st.session_state['ultimate_pass']):
                
                # --- LAYOUT: KORT DESIGN ---
                with st.container():
                    st.markdown(f"<div class='drill-container'>", unsafe_allow_html=True)
                    
                    # 1. RUBRIK & TID
                    c_head1, c_head2 = st.columns([3, 1])
                    with c_head1:
                        st.markdown(f"### {block['title']}")
                        st.markdown(f"<span class='tag'>{block['type']}</span> <span class='tag tag-time'>⏱ {block['time']} min</span>", unsafe_allow_html=True)
                    
                    st.divider()
                    
                    # 2. TRE KOLUMNER: TAKTIK | DETALJER | VIDEO
                    col_tactic, col_details, col_video = st.columns([1.2, 1.8, 1.5], gap="large")
                    
                    # KOLUMN 1: TAKTIK
                    with col_tactic:
                        st.markdown("<span class='section-title'>Taktiktavla</span>", unsafe_allow_html=True)
                        # Unik KEY (fig_0, fig_1) för att undvika DuplicateElementId
                        fig = draw_tactic_board(block['img'])
                        st.plotly_chart(fig, use_container_width=True, config={'displayModeBar': False}, key=f"tactic_{i}")
                    
                    # KOLUMN 2: DETALJER (TEXT)
                    with col_details:
                        st.markdown("<span class='section-title'>Instruktioner</span>", unsafe_allow_html=True)
                        
                        st.markdown(f"**📝 Beskrivning:** \n{block['desc']}")
                        
                        st.markdown(f"**💡 Syfte (Varför?):** \n*{block['why']}*")
                        
                        with st.expander("🛠️ Utförande (Steg-för-steg)", expanded=True):
                            st.markdown(block['how'])
                        
                        # Coaching rutan
                        st.markdown(f"""
                        <div class="highlight-box">
                            <b>📢 COACHING POINTS:</b><br>
                            <span style="white-space: pre-wrap;">{block['coach']}</span>
                        </div>
                        """, unsafe_allow_html=True)

                    # KOLUMN 3: VIDEO
                    with col_video:
                        st.markdown("<span class='section-title'>Videoexempel</span>", unsafe_allow_html=True)
                        st.video(block['video'])
                    
                    st.markdown("</div>", unsafe_allow_html=True)

    # --- ÖVRIGA FLIKAR (BEHÅLLDA FÖR FUNKTIONALITET) ---
    elif menu == "🔴 Live Match":
        st.title("Match Center")
        c1, c2 = st.columns([3,1])
        with c1: st.markdown(f"<div style='font-size:5em; font-weight:bold; text-align:center; background:black; color:#22c55e; border-radius:10px;'>{st.session_state['home_score']} - {st.session_state['away_score']}</div>", unsafe_allow_html=True)
        with c2: 
            if st.button("MÅL VI"): st.session_state['home_score'] += 1; st.rerun()
            if st.button("MÅL DOM"): st.session_state['away_score'] += 1; st.rerun()

    elif menu == "📅 Kalender":
        st.title("Veckoplanering")
        st.info("Här visas veckans schema...")

    elif menu == "🏋️ Fys & Gym":
        st.title("Fysprogram")
        st.table(pd.DataFrame([{"Övning":"Frivändning", "Set":"5x3"}, {"Övning":"Knäböj", "Set":"5x5"}]))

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
