import streamlit as st
import pandas as pd
import time
import random

# --- 1. KONFIGURATION & DESIGN (CLEAN PRO) ---
st.set_page_config(page_title="HANDBALL PRO v5", page_icon="🤾", layout="wide")

st.markdown("""
<style>
    /* Mörk, ren design */
    .stApp { background: #0f172a; color: #f8fafc; font-family: 'Inter', sans-serif; }
    
    h1, h2, h3 { color: #fff; font-weight: 800; letter-spacing: -0.5px; }
    h1 { background: linear-gradient(90deg, #60A5FA, #A78BFA); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
    
    /* Kort-design */
    .card {
        background: #1e293b; 
        border: 1px solid #334155; 
        border-radius: 12px; 
        padding: 25px; 
        margin-bottom: 20px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.3);
    }
    
    /* Taggar */
    .tag { background: #2563EB; color: white; padding: 4px 10px; border-radius: 4px; font-size: 0.8em; font-weight: bold; text-transform: uppercase; }
    
    /* Knappar */
    .stButton>button { 
        background: linear-gradient(90deg, #2563EB, #4F46E5); 
        color: white; border: none; font-weight: bold; 
        padding: 0.8rem; border-radius: 8px; width: 100%; 
        transition: 0.3s;
    }
    .stButton>button:hover { transform: translateY(-2px); box-shadow: 0 5px 15px rgba(37, 99, 235, 0.4); }

    /* Login Box */
    .login-box {
        max-width: 400px; margin: 100px auto; padding: 40px;
        background: #1e293b; border-radius: 20px; border: 1px solid #475569;
        text-align: center;
    }
</style>
""", unsafe_allow_html=True)

# --- 2. STATE MANAGEMENT ---
if 'logged_in' not in st.session_state: st.session_state['logged_in'] = False
if 'role' not in st.session_state: st.session_state['role'] = None # 'Coach' eller 'Player'
if 'team_gym_program' not in st.session_state: st.session_state['team_gym_program'] = None
if 'team_preseason' not in st.session_state: st.session_state['team_preseason'] = None

# --- 3. AI-LOGIK (FÖRSÄSONG & GYM) ---

def generate_preseason(weeks, level, focus):
    """Genererar en periodisering för försäsongen."""
    plan = []
    
    # Fas-indelning
    phase_1 = int(weeks * 0.4) # Grund
    phase_2 = int(weeks * 0.4) # Specifik
    phase_3 = weeks - phase_1 - phase_2 # Toppning
    
    current_week = 1
    
    # FAS 1: GRUND (Volym)
    for i in range(phase_1):
        plan.append({
            "Vecka": current_week, "Fas": "Grundträning (Volym)",
            "Fokus": "Aerob kapacitet & Hypertrofi",
            "Pass": "3x Löpning (Distans), 3x Gym (10-12 reps)",
            "Intensitet": "Medel (Mängd)"
        })
        current_week += 1
        
    # FAS 2: SPECIFIK (Kvalitet)
    for i in range(phase_2):
        fys_type = "Intervaller (4 min)" if focus == "Kondition" else "Tung Styrka (1-5 reps)"
        plan.append({
            "Vecka": current_week, "Fas": "Specifik Förberedelse",
            "Fokus": f"Handbollsfys & {focus}",
            "Pass": f"2x {fys_type}, 2x Handboll, 2x Gym (Explosivt)",
            "Intensitet": "Hög"
        })
        current_week += 1
        
    # FAS 3: TOPPNING (Match)
    for i in range(phase_3):
        plan.append({
            "Vecka": current_week, "Fas": "Toppning & Match",
            "Fokus": "Snabbhet & Taktik",
            "Pass": "4x Handboll, 1x Gym (Power), 1x Sprint",
            "Intensitet": "Maximal (Korta pass)"
        })
        current_week += 1
        
    return plan

def generate_gym_program(phase, days_per_week):
    """Genererar ett specifikt gympass."""
    program = []
    
    if phase == "Uppbyggnad (Hypertrofi)":
        reps = "3-4 x 8-12"
        exercises = ["Knäböj (Bak)", "Bänkpress", "Rumänska Marklyft", "Militärpress", "Chins/Latsdrag", "Bålcirkel"]
        notes = "Fokus på kontakt och muskelväxt. Vila 90 sek."
    elif phase == "Maxstyrka":
        reps = "5 x 3-5"
        exercises = ["Tung Knäböj", "Marklyft", "Tung Bänkpress", "Pull-ups (Viktade)", "Frivändning (Teknik)"]
        notes = "Tunga vikter. Fokus på nervsystemet. Vila 3-4 min."
    elif phase == "Explosivitet (Power)":
        reps = "4 x 3-4"
        exercises = ["Frivändning", "Boxhopp", "Kast med medicinboll", "Knäböj med upphopp", "Bänkpress (Kast)"]
        notes = "Maximal fart i varje rep. Lätta vikter (40-60%)."
    else: # Rehab/Prehab
        reps = "3 x 15"
        exercises = ["Enbensknäböj", "Gummiband Axel", "Draken", "Plankan", "Utfall"]
        notes = "Kontroll och stabilitet."
        
    for ex in exercises:
        program.append({"Övning": ex, "Set/Reps": reps, "Vila": "Enl. fas"})
        
    return program, notes

def generate_handball_session(focus):
    """Den klassiska pass-generatorn (Text+Video)."""
    # (Förenklad version av v4-motorn)
    focus = focus.lower()
    vid_url = "https://www.youtube.com/results?search_query=handball+"
    
    if "kant" in focus:
        title = "Kantskott & Vinkel"; vid = vid_url + "wing+shooting"; why = "Öka effektiviteten från hörnet."
        desc = "Teknikträning för V6/H6. Fokus på inhopp och landning."
    elif "försvar" in focus:
        title = "Försvar: Stöt & Säkra"; vid = vid_url + "defense+drills"; why = "Tuffare duellspel."
        desc = "2 mot 2 övningar. Kommunikation är nyckeln."
    elif "kontring" in focus:
        title = "Fas 1 & 2 Kontring"; vid = vid_url + "fastbreak"; why = "Enkla mål."
        desc = "Snabba uppspel från målvakt till kant."
    else:
        title = "Generellt Teknikpass"; vid = vid_url + "training"; why = "Grundläggande färdigheter."
        desc = "Passningar, skott och fotarbete."
        
    return [
        {"time": "00-15", "part": "Uppvärmning", "drill": "Fotboll + Dynamisk Rörlighet", "vid": vid_url+"warmup"},
        {"time": "15-45", "part": "Huvudmoment", "drill": title, "desc": desc, "why": why, "vid": vid},
        {"time": "45-75", "part": "Spel", "drill": "Matchspel (Villkorat)", "vid": vid_url+"game"},
        {"time": "75-90", "part": "Fys", "drill": "Bålstyrka & Skadeförebyggande", "vid": vid_url+"core"}
    ]

# --- 4. HUVUDAPPLIKATIONEN ---
def main_app():
    
    # --- SPELAR-VY ---
    if st.session_state['role'] == "Player":
        st.sidebar.title("🏃 Spelar-zon")
        if st.sidebar.button("Logga ut"): 
            st.session_state['logged_in'] = False; st.rerun()
            
        st.title("Min Träning")
        
        tab1, tab2, tab3 = st.tabs(["🏋️ Mitt Gymprogram", "📅 Min Försäsong", "✅ Min Status"])
        
        with tab1:
            if st.session_state['team_gym_program']:
                prog, notes = st.session_state['team_gym_program']
                st.info(f"Fokus: {notes}")
                st.dataframe(pd.DataFrame(prog), use_container_width=True)
            else:
                st.warning("Coachen har inte lagt ut något gymprogram än.")
                
        with tab2:
            if st.session_state['team_preseason']:
                st.dataframe(pd.DataFrame(st.session_state['team_preseason']), use_container_width=True)
            else:
                st.warning("Ingen försäsongsplanering tillgänglig.")
                
        with tab3:
            st.write("Hur känns kroppen idag?")
            st.slider("Wellness (1-10)", 1, 10, 8)
            st.text_area("Ev. skadekänning?")
            if st.button("Rapportera till Coach"): st.success("Skickat!")
            
        return # SLUT PÅ SPELARVY

    # --- COACH-VY (ADMIN) ---
    with st.sidebar:
        st.markdown("## 🧠 Coach Admin")
        menu = st.radio("VERKTYG", ["🏠 Dashboard", "📡 AI Session Architect", "📅 AI Försäsong", "🏋️ AI Gym & Fys", "👥 Trupp"])
        st.divider()
        if st.button("LOGGA UT"): st.session_state['logged_in'] = False; st.rerun()

    if menu == "🏠 Dashboard":
        st.title("Coach Dashboard")
        c1, c2, c3 = st.columns(3)
        c1.metric("Truppstorlek", "18 spelare")
        c2.metric("Närvaro (Snitt)", "88%")
        c3.metric("Nästa Fas", "Försäsong V.4")
        
        st.markdown("### Snabbval")
        c_a, c_b = st.columns(2)
        if c_a.button("Skapa dagens träning"): st.toast("Gå till Session Architect")
        if c_b.button("Se skaderapport"): st.toast("Inga nya skador")

    elif menu == "📡 AI Session Architect":
        st.title("AI Session Architect")
        st.write("Skapa detaljerade handbollspass (90 min) med text & video.")
        
        focus = st.text_input("Vad vill du träna idag?", "Kantskott")
        if st.button("Generera Pass", type="primary"):
            st.session_state['generated_session'] = generate_handball_session(focus)
            
        if 'generated_session' in st.session_state:
            st.markdown("---")
            for block in st.session_state['generated_session']:
                with st.container():
                    st.markdown(f"<div class='card'>", unsafe_allow_html=True)
                    c1, c2 = st.columns([2, 1])
                    with c1:
                        st.subheader(f"{block['time']} | {block['drill']}")
                        st.caption(block['part'].upper())
                        if 'desc' in block: st.write(block['desc'])
                        if 'why' in block: st.info(f"**Syfte:** {block['why']}")
                    with c2:
                        st.link_button("▶️ Se Video (YouTube)", block['vid'])
                    st.markdown("</div>", unsafe_allow_html=True)

    elif menu == "📅 AI Försäsong":
        st.title("AI Försäsongs-generator")
        st.write("Skapa en vetenskaplig periodisering för ditt lag.")
        
        c1, c2, c3 = st.columns(3)
        weeks = c1.number_input("Antal veckor", 4, 20, 12)
        level = c2.selectbox("Nivå", ["Elit", "Division 1-2", "Ungdom"])
        focus = c3.selectbox("Huvudfokus", ["Styrka", "Kondition", "Explosivitet"])
        
        if st.button("Generera Försäsongsschema", type="primary"):
            plan = generate_preseason(weeks, level, focus)
            st.session_state['team_preseason'] = plan # Spara så spelarna kan se
            st.success(f"Schema skapat för {weeks} veckor! Nu synligt för spelarna.")
            
        if st.session_state['team_preseason']:
            st.dataframe(pd.DataFrame(st.session_state['team_preseason']), use_container_width=True)

    elif menu == "🏋️ AI Gym & Fys":
        st.title("AI Gym-generator")
        st.write("Skapa specifika styrkeprogram att dela ut till spelarna.")
        
        c1, c2 = st.columns(2)
        phase = c1.selectbox("Träningsfas", ["Uppbyggnad (Hypertrofi)", "Maxstyrka", "Explosivitet (Power)", "Rehab/Prehab"])
        days = c2.slider("Pass per vecka", 1, 5, 3)
        
        if st.button("Skapa & Dela ut Gymprogram", type="primary"):
            prog, notes = generate_gym_program(phase, days)
            st.session_state['team_gym_program'] = (prog, notes) # Spara till spelarna
            st.success("Program genererat och skickat till spelar-appen!")
            
        if st.session_state['team_gym_program']:
            prog, notes = st.session_state['team_gym_program']
            st.markdown(f"### Aktuellt Program: {phase}")
            st.info(notes)
            st.table(pd.DataFrame(prog))

    elif menu == "👥 Trupp":
        st.title("Trupp & Admin")
        st.write("Här hanterar du spelare.")
        df = pd.DataFrame([
            {"Namn": "Anna A", "Position": "V6", "Status": "Frisk"},
            {"Namn": "Bertil B", "Position": "M9", "Status": "Skadad"},
            {"Namn": "Cecilia C", "Position": "M6", "Status": "Frisk"},
        ])
        st.dataframe(df, use_container_width=True)

# --- 5. LOGIN SCREEN ---
def login_screen():
    st.markdown("<div class='login-box'>", unsafe_allow_html=True)
    st.markdown("<h1>HANDBALL PRO v5</h1>", unsafe_allow_html=True)
    st.markdown("<p style='color:#94A3B8;'>The Ultimate Coaching Tool</p>", unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("🛡️ COACH LOGIN", use_container_width=True):
            st.session_state['role'] = "Coach"
            st.session_state['logged_in'] = True
            st.rerun()
            
    with col2:
        if st.button("🏃 SPELAR LOGIN", use_container_width=True):
            st.session_state['role'] = "Player"
            st.session_state['logged_in'] = True
            st.rerun()
            
    st.markdown("</div>", unsafe_allow_html=True)

if __name__ == "__main__":
    if st.session_state.get('logged_in'):
        main_app()
    else:
        login_screen()
