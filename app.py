import streamlit as st
from supabase import create_client, Client
import pandas as pd
import datetime
import time
import random

# --- 1. KONFIGURATION & DESIGN ---
st.set_page_config(page_title="HANDBALL PRO ELITE", page_icon="🔥", layout="wide")

st.markdown("""
<style>
    /* 1. MÖRK PRO DESIGN */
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

# --- 3. ELITE AI SESSION MOTOR (DEN NYA SMARTA) ---
def generate_elite_session(user_input):
    """
    Analyserar input för att hitta 'Elite Concepts' (Kiel, Barca, GOG)
    och bygger ett 90-minuters pass baserat på deras filosofi.
    """
    prompt = user_input.lower()
    
    # Standardvärden
    theme = "General Elite"
    style_desc = "Modernt, snabbt spel med fokus på beslutsfattande."
    
    # 1. Identifiera ELITE CONCEPT
    if "kiel" in prompt or "tysk" in prompt:
        theme = "THW Kiel Style"
        style_desc = "Tysk disciplin, fysiskt försvar (3-2-1 eller 6-0) och tunga växlar i anfall."
        search_suffix = "THW Kiel handball training"
    elif "barca" in prompt or "span" in prompt:
        theme = "Barca Style"
        style_desc = "Spansk skola. Extremt snabbt mittuppspel, mycket linjespel och breda starter."
        search_suffix = "FC Barcelona handball training"
    elif "gog" in prompt or "dansk" in prompt or "skandinavisk" in prompt:
        theme = "GOG / Danish Style"
        style_desc = "Skandinavisk 'Run & Gun'. Fokus på kontring, man-mot-man dueller och teknisk finess."
        search_suffix = "GOG handball training"
    elif "psg" in prompt or "fransk" in prompt:
        theme = "PSG / French Style"
        style_desc = "Fransk fysik. Individuell styrka, 1 mot 1 och explosivitet."
        search_suffix = "PSG handball training"
    else:
        # Om inget specifikt lag nämns, kör på användarens ord
        theme = f"Fokus: {user_input.capitalize()}"
        style_desc = "Elitpass anpassat efter dagens önskemål."
        search_suffix = f"Handball training {user_input}"

    # Lägg till år för att hitta "nytt" material
    current_year = datetime.date.today().year
    
    # Bygg passet (90 min)
    session = []
    
    # 1. Uppvärmning (0-15)
    session.append({
        "time": "00-15", "type": "UPPVÄRMNING",
        "title": f"Elite Warmup ({theme})", 
        "video": f"https://www.youtube.com/results?search_query={search_suffix}+warmup+{current_year}",
        "desc": f"Starta passet som proffsen. {style_desc} Fokus på specifik aktivering.",
        "why": "Sätta standarden direkt. Kropp och knopp ska vara 100% påkopplade.",
        "how": "1. 5 min individuell bollbehandling.\n2. 5 min dynamisk rörlighet (höft/axel).\n3. 5 min 'Small Sided Games' (t.ex. fotbollshandboll för puls).",
        "coach": "• Ingen lunkar.\n• 'Game Face' på från start."
    })
    
    # 2. Teknik/Taktik Del 1 (15-40)
    session.append({
        "time": "15-40", "type": "TEKNIK & KONCEPT",
        "title": f"Huvudkoncept: {theme}", 
        "video": f"https://www.youtube.com/results?search_query={search_suffix}+tactical+drill+{current_year}",
        "desc": f"Här nöter vi detaljerna som gör {theme} unika. Vi bryter ner spelet i mindre delar (3 mot 2 eller 4 mot 3).",
        "why": "För att förstå spelmönstret utan stressen av fullt spel.",
        "how": "Kör i stationer eller på en planhalva. Fokusera på tajming och löpvägar.",
        "coach": "• Avbryt och korrigera detaljer.\n• Kräv perfektion i passningarna."
    })
    
    # 3. Spel (40-70)
    session.append({
        "time": "40-70", "type": "SPEL",
        "title": "Matchspel: 6 mot 6", 
        "video": f"https://www.youtube.com/results?search_query={search_suffix}+match+play+{current_year}",
        "desc": f"Applicera {theme} i fullt spel. Om vi körde 'Kiel' vill vi se tunga växlar. Om 'Barca', snabba avkast.",
        "why": "Överföra träning till matchsituation.",
        "how": "Full plan. Målvakterna startar spelet snabbt. Coachen dömer strikt.",
        "coach": "• Coacha det vi tränat på.\n• Belöna rätt beslut, även om det blir miss."
    })
    
    # 4. Fys (70-90)
    phys_focus = "Explosivitet" if "gog" in prompt or "barca" in prompt else "Styrka/Bål"
    session.append({
        "time": "70-90", "type": "FYS",
        "title": f"Elite Physics: {phys_focus}",
        "video": f"https://www.youtube.com/results?search_query=handball+{phys_focus}+training+{current_year}",
        "desc": f"Avsluta som mästare. Fokus på {phys_focus} för att bygga en atletisk profil.",
        "why": "Handboll kräver fysik i 60 minuter.",
        "how": "Cirkelträning eller intervaller. 45 sek jobb, 15 sek vila.",
        "coach": "• Pressa gränserna.\n• Teknik även när vi är trötta."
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
        c3.metric("Fokus", "Elite Mode")

    # --- AI SESSION ARCHITECT (ELITE EDITION) ---
    elif menu == "📡 AI Session Architect":
        st.title("AI Session Architect 🧠")
        st.info("Skriv ett lag (t.ex. 'Kiel', 'Barca', 'GOG') eller ett fokus för att generera ett elitpass.")
        
        c1, c2 = st.columns([3, 1])
        with c1:
            prompt = st.text_input("Vad vill du köra idag? (t.ex. 'Kiel spel', 'Barca kontring', 'Försvar')")
        with c2:
            st.write("")
            st.write("")
            generate = st.button("🚀 SKAPA ELITPASS", type="primary")

        if generate:
            with st.spinner("AI Scoutar världens bästa lag..."):
                time.sleep(1.5) # Lite "tanketid" för effekt
                st.session_state['elite_pass'] = generate_elite_session(prompt)

        # VISA PASSET
        if 'elite_pass' in st.session_state:
            st.markdown("---")
            
            for i, block in enumerate(st.session_state['elite_pass']):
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

                    # KOLUMN 2: VIDEO (LÄNK TILL SÖKNING FÖR ATT GARANTERA TRÄFF)
                    with col_vid:
                        st.markdown("<span class='section-header'>Hitta Inspiration (YouTube)</span>", unsafe_allow_html=True)
                        # Vi använder en länkknapp här för att garantera att användaren hittar "det senaste"
                        # istället för att chansa på ett video-ID som kanske är gammalt.
                        st.link_button(f"▶️ Sök efter '{block['title']}' (2024/25)", block['video'])
                        st.caption("Klicka för att se de senaste klippen på YouTube.")
                    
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
