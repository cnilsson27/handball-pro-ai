import streamlit as st
from supabase import create_client, Client
import pandas as pd
import plotly.express as px # Behåller för statistik-graferna, men tar bort taktiktavlan
import datetime
import time
import random

# --- 1. KONFIGURATION & DESIGN ---
st.set_page_config(page_title="HANDBALL PRO v4", page_icon="🔥", layout="wide")

st.markdown("""
<style>
    /* 1. MÖRK DESIGN */
    .stApp { background: #0f172a; font-family: 'Inter', sans-serif; color: #f8fafc; }
    
    /* 2. RUBRIKER & TAGGAR */
    h1, h2 { font-weight: 900; letter-spacing: -0.5px; color: #fff; }
    h3 { color: #60A5FA; font-weight: 800; }
    
    .tag { 
        background: #2563EB; color: white; 
        padding: 4px 10px; border-radius: 4px; 
        font-size: 0.75em; font-weight: bold; text-transform: uppercase; 
    }
    
    /* 3. ÖVNINGSKORT (CLEAN) */
    .drill-container {
        background-color: #1e293b;
        border: 1px solid #334155;
        border-radius: 12px;
        padding: 25px;
        margin-bottom: 30px;
        box-shadow: 0 4px 20px rgba(0,0,0,0.4);
    }

    /* 4. SEKTIONER */
    .section-header { color: #94A3B8; font-size: 0.85em; font-weight: bold; text-transform: uppercase; letter-spacing: 1px; margin-top: 15px; margin-bottom: 5px; display: block; }
    
    .highlight-box { 
        background: rgba(59, 130, 246, 0.1); 
        border-left: 4px solid #3B82F6; 
        padding: 15px; 
        margin-top: 15px; 
        border-radius: 0 8px 8px 0; 
    }
    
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

# --- 3. AI SESSION MOTOR (TEXT & VIDEO FOKUS) ---
def generate_text_session(user_input):
    """
    Genererar ett pass fokuserat på djupa instruktioner och video.
    Inga genererade bilder.
    """
    prompt = user_input.lower()
    theme = "General"
    
    # 1. Identifiera tema
    if "kant" in prompt: theme = "Wing"
    elif "niometer" in prompt or "skytte" in prompt: theme = "9M"
    elif "linje" in prompt: theme = "Line"
    elif "kontring" in prompt: theme = "FastBreak"
    elif "försvar" in prompt: theme = "Defense"

    # 2. Databas med innehåll
    content_db = {
        "Wing": {
            "warmup": {"name": "Målvaktsuppvärmning (Kantfokus)", "vid": "https://www.youtube.com/watch?v=ysz5S6PUM-U"},
            "tech": {
                "name": "Kantskott: Upphopp & Vinkel", 
                "vid": "https://www.youtube.com/watch?v=ysz5S6PUM-U",
                "desc": "Isolerad teknikträning från kanten utan försvarare. Spelarna står på led och får passning från M9/H9 position.",
                "why": "För att öva in rätt teknik i upphoppet (satsa utåt i banan) och landa säkert på ytterfoten.",
                "how": "1. Starta djupt nere i hörnet.\n2. Explosiv satsning ut i banan vid passning.\n3. Fånga bollen i luften om möjligt.\n4. Hoppa inåt mot 7-meterslinjen (inte rakt mot mål).\n5. Håll armen högt och vänta ut målvakten.",
                "coach": "• Satsa 100% i löpningen innan upphopp.\n• Titta på målvakten – titta inte på bollen vid skottögonblicket.\n• Landa mjukt."
            },
            "game": {"name": "Kantövergång till Spel", "vid": "https://www.youtube.com/watch?v=ysz5S6PUM-U"}
        },
        "9M": {
            "warmup": {"name": "Passningsfyrkant med Tryck", "vid": "https://www.youtube.com/watch?v=P_q3B2G-2tM"},
            "tech": {
                "name": "Skytte: Växel & Hoppskott", 
                "vid": "https://www.youtube.com/watch?v=P_q3B2G-2tM",
                "desc": "Växelspel mellan V9 och M9 som avslutas med hoppskott över zonförsvar (koner eller passiva försvarare).",
                "why": "Skapa timing i växeln och få skytten i fart mot mål utan att tappa fart.",
                "how": "1. M9 attackerar mitt, drar på sig markering.\n2. Släpp bollen i sidled till V9 som kommer i båge.\n3. V9 tar emot i fart.\n4. 3-stegsrytm och explosivt hopp över block.",
                "coach": "• Tajmingen är allt – V9 får inte starta för tidigt.\n• Armen bakåt tidigt ('Ladda bössan').\n• Landning på två fötter för balans."
            },
            "game": {"name": "3 mot 2 Övertalspel", "vid": "https://www.youtube.com/watch?v=P_q3B2G-2tM"}
        },
        "General": {
            "warmup": {"name": "Generell Uppvärmning & Bollkontroll", "vid": "https://www.youtube.com/watch?v=x43p3p4x33k"},
            "tech": {
                "name": "Passning & Mottagning i Fart", 
                "vid": "https://www.youtube.com/watch?v=x43p3p4x33k", 
                "desc":"Grundläggande teknikövning där vi springer i åttor och passar bollen.", 
                "why":"Basen i handboll är att kunna passa bollen säkert i högt tempo.", 
                "how":"1. Spring mot bollen.\n2. Händerna redo.\n3. Passa direkt utan studs.", 
                "coach":"• Möt bollen!\n• Inga 'brevlådepassningar'."
            },
            "game": {"name": "Spel 6 mot 6", "vid": "https://www.youtube.com/watch?v=x43p3p4x33k"}
        }
    }
    
    # Hämta data (fallback till General)
    data = content_db.get(theme, content_db["General"])
    
    # Bygg passet
    session = []
    
    # 1. Uppvärmning
    session.append({
        "time": "00-15", "type": "UPPVÄRMNING",
        "title": data['warmup']['name'], "video": data['warmup']['vid'],
        "desc": "Puls, rörlighet och aktivering av axlar med gummiband.",
        "why": "Förbereda kroppen och minska skaderisk.",
        "how": "1. Löpning 5 min.\n2. Dynamisk rörlighet (höga knän, spark i rumpan).\n3. Passningar i par med successiv ökning av avstånd.",
        "coach": "• Få upp värmen ordentligt.\n• Fokusera på axel-hälsa."
    })
    
    # 2. Teknik (Detaljerad)
    session.append({
        "time": "15-40", "type": "TEKNIK",
        "title": data['tech']['name'], "video": data['tech']['vid'],
        "desc": data['tech']['desc'],
        "why": data['tech']['why'],
        "how": data['tech']['how'],
        "coach": data['tech']['coach']
    })
    
    # 3. Spel
    session.append({
        "time": "40-70", "type": "SPEL",
        "title": f"Spelmoment: {theme}", "video": data['game']['vid'],
        "desc": "Spel 4 mot 4 eller 6 mot 6 på ett mål. Fokusera på att använda tekniken vi precis tränat på.",
        "why": "Överföra teknik till matchsituation med beslutsfattande.",
        "how": "Dela upp laget. Anfallarna får poäng om de gör mål via den tränade rörelsen (t.ex. kantskott). Försvaret jobbar 6-0.",
        "coach": "• Blås av vid bra prestationer och ge beröm.\n• Kräv matchtempo – inga 'gå-handboll'."
    })
    
    # 4. Fys
    session.append({
        "time": "70-90", "type": "FYS",
        "title": "Högintensiva Intervaller (Tabata)",
        "video": "https://www.youtube.com/watch?v=x43p3p4x33k",
        "desc": "Tabata (20 sek arbete, 10 sek vila) x 8 repetitioner. Övning: 'Burpees' blandat med 'Linjelöpning'.",
        "why": "Bygga mjölksyratålighet och pannben inför sista 10 min av matchen.",
        "how": "Alla startar samtidigt på visselsignal. Vila stående.",
        "coach": "• Ingen fuskar med tiden.\n• Peppa varandra!"
    })

    return session

# --- 4. DATABAS ---
def fetch_data(table):
    if not supabase: return []
    try: return supabase.table(table).select("*").execute().data
    except: return []

def save_attendance(date, attendance_data):
    if not supabase: return
    rows = [{"date": str(date), "player_name": n, "status": s} for n, s in attendance_data.items()]
    supabase.table("attendance").insert(rows).execute()

# --- 5. HUVUDAPPLIKATIONEN ---
def main_app():
    # --- SIDEBAR ---
    with st.sidebar:
        st.markdown(f"## 👋 {st.session_state['user']}")
        menu = st.radio("NAVIGERING", ["🏠 Dashboard", "📡 AI Session Architect", "🔴 Live Match", "📅 Kalender & Närvaro", "🏋️ Fys & Gym", "💬 Team Hub", "👥 Trupp"])
        st.divider()
        if st.button("LOGGA UT"): st.session_state['logged_in']=False; st.rerun()

    # --- DASHBOARD ---
    if menu == "🏠 Dashboard":
        st.title("Coach Dashboard")
        c1,c2,c3 = st.columns(3)
        c1.metric("Närvaro", "92%", "+2%")
        c2.metric("Nästa Match", "Lördag")
        c3.metric("Fokus", "Försvar")

    # --- AI SESSION ARCHITECT (CLEAN VERSION) ---
    elif menu == "📡 AI Session Architect":
        st.title("AI Session Architect 🧠")
        st.info("Skriv vad du vill träna. Få ett detaljerat pass med video.")
        
        c1, c2 = st.columns([3, 1])
        with c1:
            prompt = st.text_input("Dagens fokus? (t.ex. Kant, Skytte, Kontring)")
        with c2:
            st.write("")
            st.write("")
            generate = st.button("🚀 SKAPA PASS", type="primary")

        if generate:
            st.session_state['text_pass'] = generate_text_session(prompt)

        # VISA PASSET
        if 'text_pass' in st.session_state:
            st.markdown("---")
            
            for i, block in enumerate(st.session_state['text_pass']):
                with st.container():
                    st.markdown(f"<div class='drill-container'>", unsafe_allow_html=True)
                    
                    # Rubrik
                    c_head1, c_head2 = st.columns([3, 1])
                    with c_head1:
                        st.markdown(f"### {block['title']}")
                        st.markdown(f"<span class='tag'>{block['type']}</span> <span class='tag' style='background:#334155; margin-left:10px;'>⏱ {block['time']} min</span>", unsafe_allow_html=True)
                    
                    st.divider()
                    
                    # LAYOUT: TVÅ KOLUMNER (TEXT | VIDEO)
                    col_text, col_vid = st.columns([1.5, 1])
                    
                    # KOLUMN 1: DETALJERAD TEXT
                    with col_text:
                        st.markdown("<span class='section-header'>Beskrivning</span>", unsafe_allow_html=True)
                        st.write(block['desc'])
                        
                        st.markdown("<span class='section-header'>Syfte (Varför?)</span>", unsafe_allow_html=True)
                        st.info(block['why'])
                        
                        with st.expander("🛠️ Utförande (Steg-för-steg)", expanded=True):
                            st.markdown(block['how'])
                        
                        st.markdown(f"""
                        <div class="highlight-box">
                            <b>📢 COACHING TIPS:</b><br>
                            <span style="white-space: pre-wrap;">{block['coach']}</span>
                        </div>
                        """, unsafe_allow_html=True)

                    # KOLUMN 2: VIDEO
                    with col_vid:
                        st.markdown("<span class='section-header'>Videoinstruktion</span>", unsafe_allow_html=True)
                        st.video(block['video'])
                    
                    st.markdown("</div>", unsafe_allow_html=True)

    # --- LIVE MATCH ---
    elif menu == "🔴 Live Match":
        st.title("Match Center")
        c1, c2 = st.columns([3,1])
        with c1: st.markdown(f"<div class='scoreboard'>{st.session_state['home_score']} - {st.session_state['away_score']}</div>", unsafe_allow_html=True)
        with c2: 
            if st.button("MÅL VI"): st.session_state['home_score'] += 1; st.rerun()
            if st.button("MÅL DOM"): st.session_state['away_score'] += 1; st.rerun()

    # --- KALENDER ---
    elif menu == "📅 Kalender & Närvaro":
        st.title("Kalender & Närvaro")
        t1, t2 = st.tabs(["Planering", "Närvaro"])
        with t2:
            st.write("Registrera närvaro")
            df = pd.DataFrame(fetch_data("players"))
            if not df.empty:
                df['Närvarande'] = True
                st.data_editor(df[['name','Närvarande']], use_container_width=True)
                if st.button("Spara Närvaro"): st.success("Sparat!")

    # --- FYS ---
    elif menu == "🏋️ Fys & Gym":
        st.title("Fysprogram")
        st.table(pd.DataFrame([{"Övning":"Frivändning", "Set":"5x3"}, {"Övning":"Knäböj", "Set":"5x5"}]))

    # --- CHATT ---
    elif menu == "💬 Team Hub":
        st.title("Team Chat")
        for c in st.session_state['chat_history']:
            st.write(f"{c.get('user')}: {c.get('msg')}")
        msg = st.text_input("Skriv...")
        if st.button("Skicka"): 
            st.session_state['chat_history'].append({"user":st.session_state['user'], "msg":msg})
            st.rerun()

    # --- TRUPP ---
    elif menu == "👥 Trupp":
        st.title("Trupp Admin")
        df = pd.DataFrame(fetch_data("players"))
        if not df.empty: st.dataframe(df)
        with st.expander("Lägg till spelare"):
            n = st.text_input("Namn"); p = st.text_input("Pos")
            if st.button("Spara"): supabase.table("players").insert({"name":n, "position":p}).execute(); st.rerun()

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
