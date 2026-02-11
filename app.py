import streamlit as st
from supabase import create_client, Client
import pandas as pd
import datetime
import time
import random

# --- 1. KONFIGURATION & DESIGN ---
st.set_page_config(page_title="HANDBALL PRO X", page_icon="🤾", layout="wide")

st.markdown("""
<style>
    /* MÖRK PRO DESIGN */
    .stApp { background: #0f172a; font-family: 'Inter', sans-serif; color: #f8fafc; }
    
    /* RUBRIKER */
    h1, h2 { font-weight: 900; color: #fff; }
    h3 { color: #60A5FA; font-weight: 800; }
    
    /* STATISTIK-KORT */
    .stat-card {
        background: #1e293b; border-radius: 10px; padding: 20px;
        text-align: center; border: 1px solid #334155;
        box-shadow: 0 4px 6px rgba(0,0,0,0.3);
    }
    
    /* VARNINGS-BOX (När statistiken är dålig) */
    .alert-box {
        background: rgba(239, 68, 68, 0.1); 
        border-left: 5px solid #EF4444; 
        padding: 20px; border-radius: 8px; margin: 20px 0;
    }

    /* ÖVNINGSKORT */
    .drill-container {
        background-color: #1e293b; border: 1px solid #334155;
        border-radius: 12px; padding: 25px; margin-bottom: 25px;
    }
    
    .tag { background: #2563EB; color: white; padding: 4px 10px; border-radius: 4px; font-size: 0.8em; font-weight: bold; }
    
    /* KNAPPAR */
    .stButton>button { background: #2563EB; color: white; border: none; font-weight: bold; padding: 0.8rem; border-radius: 8px; width: 100%; transition: 0.3s; }
    .stButton>button:hover { background: #1d4ed8; transform: scale(1.01); }
</style>
""", unsafe_allow_html=True)

# --- 2. STATE & DATA ---
if 'logged_in' not in st.session_state: st.session_state['logged_in'] = False
if 'user' not in st.session_state: st.session_state['user'] = "Head Coach"

# Här lagrar vi matchdatan. Standardvärden (nollställda)
if 'last_match' not in st.session_state: 
    st.session_state['last_match'] = {
        "opponent": "Ingen match spelad",
        "tech_faults": 0,
        "wing_miss": 0,
        "9m_miss": 0,
        "defense_grade": 5, # 1-5
        "result": "0-0"
    }

# --- 3. AI-MOTORN (DEN SOM LÖSER PROBLEMEN) ---
def generate_fix_it_session(stats):
    """
    Analyserar statistiken och bygger ett 'Rehab-pass'.
    """
    session = []
    focus_area = "Generellt"
    
    # 1. ANALYSERA SVAGHET
    if stats['tech_faults'] >= 12:
        focus_area = "Passningssäkerhet & Stresshantering"
        problem_desc = f"Vi hade {stats['tech_faults']} tekniska fel senast. Det är för mycket."
        video_search = "handball passing stress drills"
        tech_drill = "Passningsfyrkant med 2 bollar"
        game_drill = "Spel utan studs (Pressat)"
        
    elif stats['wing_miss'] >= 6:
        focus_area = "Kantskott & Vinkel"
        problem_desc = f"Vi missade {stats['wing_miss']} lägen från kanten. Vi måste öka effektiviteten."
        video_search = "handball wing shooting technique"
        tech_drill = "Kantskott: Upphopp och Landning"
        game_drill = "Övergång till kantavslut"
        
    elif stats['9m_miss'] >= 10:
        focus_area = "Skytte 9M & Val av skott"
        problem_desc = "Vi skjuter för mycket i block eller utanför. Vi behöver bättre lägen."
        video_search = "handball backcourt shooting drills"
        tech_drill = "Skytte över block (Växel)"
        game_drill = "Spel 4 mot 3 (Hitta luckan)"
        
    elif stats['defense_grade'] <= 2:
        focus_area = "Försvar: Aggressivitet & Kommunikation"
        problem_desc = "Försvaret läckte. Vi vann inga dueller man-mot-man."
        video_search = "handball aggressive defense drills"
        tech_drill = "1 mot 1 i sidled"
        game_drill = "Försvarsspel 6 mot 6 (Poäng för 'frikast')"
        
    else:
        focus_area = "Kontring & Tempo"
        problem_desc = "Statistiken ser okej ut. Nu skruvar vi upp tempot!"
        video_search = "handball fast break drills"
        tech_drill = "Uppspel: Fas 1 & 2"
        game_drill = "Helplansspel med snabbt avkast"

    # 2. BYGG PASSET (90 MIN)
    
    # Uppvärmning
    session.append({
        "time": "00-15", "type": "UPPVÄRMNING",
        "title": "Fokus & Mental Närvaro",
        "desc": "Vi startar om. Enkla övningar för att hitta tryggheten igen.",
        "video": "https://www.youtube.com/results?search_query=handball+focus+warmup",
        "why": problem_desc, # Här kopplar vi tillbaka till datan!
        "coach": "• Kräv ögonkontakt.\n• Inget slarv accepteras."
    })
    
    # Teknik (Lös Problemet)
    session.append({
        "time": "15-45", "type": "KORRIGERING",
        "title": tech_drill,
        "desc": f"Isolerad träning för att fixa problemet: {focus_area}.",
        "video": f"https://www.youtube.com/results?search_query={video_search}",
        "why": "Nöta in rätt beteende utan stressen av match.",
        "coach": "• Bryt ner rörelsen.\n• Positiv feedback när de gör rätt."
    })
    
    # Spel (Tillämpa Lösningen)
    session.append({
        "time": "45-75", "type": "SPEL",
        "title": game_drill,
        "desc": "Matchliknande situationer där vi tvingas använda det vi tränat på.",
        "video": f"https://www.youtube.com/results?search_query={video_search}+game+situation",
        "why": "Överföra tekniken till matchpuls.",
        "coach": "• Stanna spelet om vi faller tillbaka i gamla synder."
    })
    
    # Fys
    session.append({
        "time": "75-90", "type": "FYS",
        "title": "Matchhärdning",
        "desc": "Intervaller eller bålstyrka.",
        "video": "https://www.youtube.com/results?search_query=handball+fitness+drills",
        "why": "Vi ska orka hålla fokus i 60 minuter nästa match.",
        "coach": "• Pannben!"
    })
    
    return session, focus_area

# --- 4. HUVUDAPP ---
def main_app():
    # --- SIDEBAR ---
    with st.sidebar:
        st.markdown(f"## 👋 {st.session_state['user']}")
        menu = st.radio("MENY", ["🏠 Dashboard & Analys", "📝 Mata in Matchdata", "📡 AI Session Architect"])
        st.divider()
        if st.button("LOGGA UT"): st.session_state['logged_in']=False; st.rerun()

    # --- 1. MATA IN MATCHDATA (HÄR STARTAR DET) ---
    if menu == "📝 Mata in Matchdata":
        st.title("📝 Registrera Match")
        st.info("Här matar du in statistiken efter matchen. Detta ligger till grund för AI-analysen.")
        
        with st.form("match_form"):
            c1, c2 = st.columns(2)
            opp = c1.text_input("Motståndare", "Sävehof")
            res = c2.text_input("Resultat", "28-30")
            
            st.divider()
            st.markdown("### 📊 Statistik")
            
            # Slider och inputs för statistik
            tf = st.number_input("Antal Tekniska Fel", 0, 50, 14, help="Passmissar, stegfel, tappad boll.")
            wm = st.number_input("Missade Kantskott", 0, 30, 7)
            nm = st.number_input("Missade 9M Skott", 0, 30, 12)
            defense = st.slider("Försvarsbetyg (1=Katastrof, 5=Världsklass)", 1, 5, 2)
            
            submitted = st.form_submit_button("💾 SPARA MATCHDATA")
            
            if submitted:
                st.session_state['last_match'] = {
                    "opponent": opp,
                    "result": res,
                    "tech_faults": tf,
                    "wing_miss": wm,
                    "9m_miss": nm,
                    "defense_grade": defense
                }
                st.success("Matchdata sparad! Gå till Dashboarden för analys.")
                time.sleep(1)
                st.rerun()

    # --- 2. DASHBOARD (ANALYS & ACTION) ---
    elif menu == "🏠 Dashboard & Analys":
        data = st.session_state['last_match']
        st.title(f"Analys: vs {data['opponent']}")
        st.caption(f"Resultat: {data['result']}")
        
        # KPI KORT
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Tekniska Fel", data['tech_faults'], "- högt" if data['tech_faults'] > 10 else "ok", delta_color="inverse")
        c2.metric("Missade Kant", data['wing_miss'], "- dåligt" if data['wing_miss'] > 5 else "bra", delta_color="inverse")
        c3.metric("Missade 9M", data['9m_miss'])
        c4.metric("Försvarsbetyg", f"{data['defense_grade']}/5")
        
        st.divider()
        
        # AI ANALYS MOTOR
        if data['tech_faults'] > 10 or data['wing_miss'] > 5 or data['defense_grade'] < 3:
            st.markdown(f"""
            <div class="alert-box">
                <h3>⚠️ AI-ANALYS: Problem upptäckt!</h3>
                <p>Baserat på datan har ni problem. 
                Tekniska felen ({data['tech_faults']} st) är för många, eller så är avsluten för dåliga.</p>
                <p><b>Rekommenderad åtgärd:</b> Kör ett 'Rehab-pass' fokuserat på att rätta till felen.</p>
            </div>
            """, unsafe_allow_html=True)
            
            # "KILLER FEATURE" KNAPPEN
            if st.button("✨ GENERERA 'FIX-IT' PASS (AI)", type="primary"):
                with st.spinner("AI analyserar felen och letar övningar..."):
                    time.sleep(1.5)
                    session, focus = generate_fix_it_session(data)
                    st.session_state['generated_session'] = session
                    st.session_state['session_focus'] = focus
                    st.rerun() # Ladda om för att visa passet
        else:
            st.success("✅ Statistiken ser bra ut! Ni ligger i fas.")

        # VISA DET GENERERADE PASSET
        if 'generated_session' in st.session_state:
            st.markdown(f"## 🛠️ Träningspass: {st.session_state['session_focus']}")
            st.caption("Detta pass är automatiskt skapat för att åtgärda bristerna från senaste matchen.")
            
            for block in st.session_state['generated_session']:
                with st.container():
                    st.markdown(f"<div class='drill-container'>", unsafe_allow_html=True)
                    
                    c_text, c_vid = st.columns([1.5, 1])
                    
                    with c_text:
                        st.markdown(f"### {block['title']}")
                        st.markdown(f"<span class='tag'>{block['type']}</span> <span class='tag' style='background:#334155; margin-left:10px;'>⏱ {block['time']} min</span>", unsafe_allow_html=True)
                        st.write(block['desc'])
                        
                        st.markdown(f"**Varför gör vi detta?**")
                        st.info(block['why']) # HÄR KOPPLAR VI TILL DATAN
                        
                        st.markdown(f"**Coach:** {block['coach']}")
                        
                    with c_vid:
                        st.markdown("**Videoinspiration**")
                        # Länkknapp för att garantera att man hittar rätt klipp
                        st.link_button("▶️ Hitta övningar på YouTube", block['video'])
                        
                    st.markdown("</div>", unsafe_allow_html=True)

    # --- 3. MANUELL AI (OM MAN VILL VÄLJA SJÄLV) ---
    elif menu == "📡 AI Session Architect":
        st.title("AI Session Architect (Manuell)")
        st.info("Här kan du bygga pass baserat på vad DU vill, inte bara matchdata.")
        # (Här kan du lägga in den gamla koden för manuell sökning om du vill)
        st.write("Använd 'Dashboard' för att generera pass baserat på statistik!")

# --- LOGIN ---
def login_screen():
    st.markdown("<br><br><h1 style='text-align:center;'>HANDBALL<span style='color:#2563EB'>PRO X</span></h1>", unsafe_allow_html=True)
    c1, c2, c3 = st.columns([1,1,1])
    with c2:
        if st.button("LOGGA IN (COACH)"): 
            st.session_state['logged_in']=True; st.rerun()

if __name__ == "__main__":
    if st.session_state['logged_in']:
        main_app()
    else:
        login_screen()
