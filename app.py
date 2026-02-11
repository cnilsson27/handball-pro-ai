import streamlit as st
import pandas as pd
import time
import random

# --- 1. KONFIGURATION & DESIGN (CLEAN PRO) ---
st.set_page_config(page_title="HANDBALL PRO v5.1", page_icon="🤾", layout="wide")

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
    
    /* Block-design */
    .block-card {
        background: #0f172a;
        border-left: 5px solid #10B981;
        padding: 20px; margin-bottom: 15px; border-radius: 0 10px 10px 0;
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
    
    /* Länkar i kort */
    a { color: #60A5FA; text-decoration: none; font-weight: bold; }
    a:hover { text-decoration: underline; }
</style>
""", unsafe_allow_html=True)

# --- 2. STATE MANAGEMENT ---
if 'logged_in' not in st.session_state: st.session_state['logged_in'] = False
if 'role' not in st.session_state: st.session_state['role'] = None 
if 'team_gym_program' not in st.session_state: st.session_state['team_gym_program'] = None
if 'team_preseason' not in st.session_state: st.session_state['team_preseason'] = None
if 'generated_block' not in st.session_state: st.session_state['generated_block'] = None 
if 'generated_session' not in st.session_state: st.session_state['generated_session'] = None

# --- 3. AI-LOGIK ---

def generate_preseason(weeks, level, focus):
    """Genererar en periodisering för försäsongen."""
    plan = []
    phase_1 = int(weeks * 0.4) 
    phase_2 = int(weeks * 0.4) 
    phase_3 = weeks - phase_1 - phase_2 
    current_week = 1
    
    for i in range(phase_1):
        plan.append({"Vecka": current_week, "Fas": "Grundträning (Volym)", "Fokus": "Aerob & Hypertrofi", "Pass": "3x Löpning, 3x Gym"})
        current_week += 1
    for i in range(phase_2):
        plan.append({"Vecka": current_week, "Fas": "Specifik Förberedelse", "Fokus": f"Handbollsfys & {focus}", "Pass": "2x Intervall, 2x Handboll, 2x Gym"})
        current_week += 1
    for i in range(phase_3):
        plan.append({"Vecka": current_week, "Fas": "Toppning", "Fokus": "Snabbhet & Taktik", "Pass": "4x Handboll, 1x Power"})
        current_week += 1
    return plan

def generate_gym_program(phase, days_per_week):
    """Genererar ett specifikt gympass."""
    program = []
    if phase == "Uppbyggnad (Hypertrofi)":
        reps = "3-4 x 8-12"; ex = ["Knäböj", "Bänkpress", "Marklyft", "Militärpress", "Chins"]; notes = "Bygg massa."
    elif phase == "Maxstyrka":
        reps = "5 x 3-5"; ex = ["Tung Knäböj", "Marklyft", "Tung Bänk", "Viktad Pull-up", "Frivändning"]; notes = "Nervsystem & Kraft."
    elif phase == "Explosivitet (Power)":
        reps = "4 x 3-4"; ex = ["Frivändning", "Boxhopp", "Medicinboll", "Hoppböj", "Kast"]; notes = "Maximal fart."
    else:
        reps = "3 x 15"; ex = ["Enbensböj", "Gummiband Axel", "Plankan", "Utfall"]; notes = "Rehab & Kontroll."
    for e in ex: program.append({"Övning": e, "Set/Reps": reps, "Vila": "Enl. fas"})
    return program, notes

def generate_handball_session(focus):
    """Den klassiska pass-generatorn (90 min). FIXAD: Alla block har nu desc."""
    focus = focus.lower()
    vid_url = "https://www.youtube.com/results?search_query=handball+"
    
    if "kant" in focus: 
        t="Kantskott"; d="Teknikträning V6/H6."; w="Öka effektivitet."; v="wing+shooting"
    elif "försvar" in focus: 
        t="Försvarssamarbete"; d="2 mot 2."; w="Stänga ytor."; v="defense+drills"
    else: 
        t="Teknik & Spel"; d="Grundläggande teknik."; w="Repetition."; v="training"
        
    return [
        {"time": "00-15", "part": "Uppvärmning", "drill": "Fotboll + Rörlighet", "desc": "Puls och aktivering.", "vid": vid_url+"warmup"},
        {"time": "15-45", "part": "Huvudmoment", "drill": t, "desc": d, "why": w, "vid": vid_url+v},
        {"time": "45-75", "part": "Spel", "drill": "Matchspel", "desc": "Tillämpning i spel.", "vid": vid_url+"game"},
        {"time": "75-90", "part": "Fys", "drill": "Bålstyrka", "desc": "Core och stabilitet.", "vid": vid_url+"core"}
    ]

def generate_block_training(category, sub_focus):
    """Genererar ett fokuserat block."""
    block_plan = []
    vid_url = "https://www.youtube.com/results?search_query=handball+"
    
    # 1. ANFALL
    if category == "Anfall":
        if sub_focus == "Kombinationer (Växlar)":
            block_plan = [
                {"step": 1, "drill": "Växel utan försvar", "desc": "Nöt timingen i Yugo/Svensk växel. Maxfart.", "vid": vid_url+"crossing+drills"},
                {"step": 2, "drill": "2 mot 1", "desc": "Lägg till en försvarare. Beslutsfattande.", "vid": vid_url+"2vs1+attack"},
                {"step": 3, "drill": "3 mot 2 med linje", "desc": "Fullt tryck. Välj: Skott, Genombrott eller Inspel.", "vid": vid_url+"3vs2+attack"}
            ]
        elif sub_focus == "Skyttekraft":
            block_plan = [
                {"step": 1, "drill": "Skott mot vägg/nät", "desc": "Teknik i armföring. 20 skott var.", "vid": vid_url+"shooting+technique"},
                {"step": 2, "drill": "Hoppskott över häckar", "desc": "Fokus på spänst och skott på toppen.", "vid": vid_url+"jump+shot+drills"},
                {"step": 3, "drill": "Skottserie 9M", "desc": "Pass från kant, satsning, skott.", "vid": vid_url+"backcourt+shooting"}
            ]

    # 2. FÖRSVAR
    elif category == "Försvar":
        if sub_focus == "Samarbete (Sida-i-sida)":
            block_plan = [
                {"step": 1, "drill": "Gummiband i par", "desc": "Sitt ihop med gummiband. Rör er som en enhet i sidled.", "vid": vid_url+"defense+footwork"},
                {"step": 2, "drill": "Överlämning M6", "desc": "2 försvarare mot 1 M9 och 1 M6. Snacka!", "vid": vid_url+"pivot+defense"},
                {"step": 3, "drill": "Zonförsvar 3 mot 3", "desc": "Täta luckorna. Ingen får gå igenom.", "vid": vid_url+"defense+3vs3"}
            ]
        elif sub_focus == "Aggressivitet (Stöt)":
            block_plan = [
                {"step": 1, "drill": "1 mot 1 i korridor", "desc": "Ingen hjälp. Vinn din duell.", "vid": vid_url+"1vs1+defense"},
                {"step": 2, "drill": "Stöt och lås", "desc": "Möt anfallaren högt, lås bollen (frikast).", "vid": vid_url+"tackle+handball"},
                {"step": 3, "drill": "Stress-försvar", "desc": "Försvararen startar i underläge.", "vid": vid_url+"aggressive+defense"}
            ]

    # 3. KONTRING
    elif category == "Kontring":
        block_plan = [
            {"step": 1, "drill": "Långa pass (Målvakt)", "desc": "MV kastar till kant som springer (utan studs).", "vid": vid_url+"goalkeeper+long+pass"},
            {"step": 2, "drill": "Fas 1 (Ensam)", "desc": "Brytpass, sprint, avslut. Tidspress.", "vid": vid_url+"fastbreak+drill"},
            {"step": 3, "drill": "Fas 2 (3 mot 2)", "desc": "Våga trycka i andra fas. Hitta övertal.", "vid": vid_url+"second+wave+attack"}
        ]

    # 4. INDIVIDUELLT
    elif category == "Individuellt":
        if sub_focus == "Målvakt":
            block_plan = [
                {"step": 1, "drill": "Grundposition & Balans", "desc": "Små justeringar i målet. Händerna redo.", "vid": vid_url+"handball+goalkeeper+positioning"},
                {"step": 2, "drill": "Utfall mot Kant/9M", "desc": "Explosiva utfall mot koner.", "vid": vid_url+"goalkeeper+flexibility"},
                {"step": 3, "drill": "Reaktion (Tennisbollar)", "desc": "Kasta tennisbollar mot vägg/golv.", "vid": vid_url+"goalkeeper+reaction+drills"}
            ]
        elif sub_focus == "Utespelare (Teknik)":
            block_plan = [
                {"step": 1, "drill": "Fintskola", "desc": "Öva 3 olika finter (Vänster-Höger, Snurrfint).", "vid": vid_url+"handball+feints"},
                {"step": 2, "drill": "Underarmsskott", "desc": "Skott runt försvarare. Handledssnärt.", "vid": vid_url+"underarm+shot"},
                {"step": 3, "drill": "Studsteknik", "desc": "Hög fart med bollkontroll. Slalom.", "vid": vid_url+"dribbling+skills"}
            ]

    if not block_plan:
        block_plan = [{"step": 1, "drill": f"Generell {category}", "desc": "Grundövning", "vid": vid_url+"drills"}]

    return block_plan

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
            else: st.warning("Inget program än.")
        with tab2:
            if st.session_state['team_preseason']: st.dataframe(pd.DataFrame(st.session_state['team_preseason']), use_container_width=True)
            else: st.warning("Ingen planering än.")
        with tab3:
            st.write("Status"); st.button("Rapportera")
        return

    # --- COACH-VY (ADMIN) ---
    with st.sidebar:
        st.markdown("## 🧠 Coach Admin")
        menu = st.radio("VERKTYG", [
            "🏠 Dashboard", 
            "📡 AI Session Architect (90 min)", 
            "🧱 AI Block-träning (Fokus)", 
            "📅 AI Försäsong", 
            "🏋️ AI Gym & Fys", 
            "👥 Trupp"
        ])
        st.divider()
        if st.button("LOGGA UT"): st.session_state['logged_in'] = False; st.rerun()

    if menu == "🏠 Dashboard":
        st.title("Coach Dashboard")
        c1, c2, c3 = st.columns(3)
        c1.metric("Trupp", "18 spelare"); c2.metric("Närvaro", "88%"); c3.metric("Fas", "Matchvecka")

    # --- SESSION ARCHITECT ---
    elif menu == "📡 AI Session Architect (90 min)":
        st.title("AI Session Architect")
        st.write("Skapa ett komplett 90-min pass.")
        focus = st.text_input("Vad vill du träna?", "Kantskott")
        if st.button("Generera Pass", type="primary"):
            st.session_state['generated_session'] = generate_handball_session(focus)
        
        if st.session_state['generated_session']:
            for block in st.session_state['generated_session']:
                with st.container():
                    # FIX: Använder .get('desc') för att undvika KeyError om något saknas
                    desc = block.get('desc', 'Ingen beskrivning')
                    st.markdown(f"<div class='card'><b>{block['time']} | {block['drill']}</b><br>{desc}<br><a href='{block['vid']}' target='_blank'>Se Video</a></div>", unsafe_allow_html=True)

    # --- BLOCK-TRÄNING ---
    elif menu == "🧱 AI Block-träning (Fokus)":
        st.title("🧱 AI Block-Generator")
        st.write("Skapa intensiva block (20-40 min) för att nöta detaljer.")
        
        c1, c2 = st.columns(2)
        category = c1.selectbox("Kategori", ["Anfall", "Försvar", "Kontring", "Individuellt"])
        
        sub_options = []
        if category == "Anfall": sub_options = ["Kombinationer (Växlar)", "Skyttekraft"]
        elif category == "Försvar": sub_options = ["Samarbete (Sida-i-sida)", "Aggressivitet (Stöt)"]
        elif category == "Kontring": sub_options = ["Fas 1 & 2"]
        elif category == "Individuellt": sub_options = ["Målvakt", "Utespelare (Teknik)"]
        
        sub_focus = c2.selectbox("Fokusområde", sub_options)
        
        if st.button(f"Skapa Block: {category}", type="primary"):
            st.session_state['generated_block'] = generate_block_training(category, sub_focus)
            
        if st.session_state['generated_block']:
            st.markdown("---")
            st.subheader(f"Ditt Block: {category} - {sub_focus}")
            for item in st.session_state['generated_block']:
                with st.container():
                    st.markdown(f"""
                    <div class="block-card">
                        <h3 style="margin:0;">Steg {item['step']}: {item['drill']}</h3>
                        <p style="color:#cbd5e1;">{item['desc']}</p>
                        <a href="{item['vid']}" target="_blank" style="color:#3B82F6; font-weight:bold;">▶️ Se Videoinstruktion</a>
                    </div>
                    """, unsafe_allow_html=True)

    # --- FÖRSÄSONG ---
    elif menu == "📅 AI Försäsong":
        st.title("AI Försäsongs-generator")
        weeks = st.number_input("Veckor", 4, 20, 12)
        focus = st.selectbox("Fokus", ["Styrka", "Kondition"])
        if st.button("Generera Schema"):
            st.session_state['team_preseason'] = generate_preseason(weeks, "Elit", focus)
            st.success("Skapat!")
        if st.session_state['team_preseason']: st.dataframe(pd.DataFrame(st.session_state['team_preseason']), use_container_width=True)

    # --- GYM ---
    elif menu == "🏋️ AI Gym & Fys":
        st.title("AI Gym-generator")
        phase = st.selectbox("Fas", ["Uppbyggnad (Hypertrofi)", "Maxstyrka", "Explosivitet (Power)"])
        if st.button("Skapa & Dela"):
            prog, notes = generate_gym_program(phase, 3)
            st.session_state['team_gym_program'] = (prog, notes)
            st.success("Delat till spelare!")
        if st.session_state['team_gym_program']: st.table(pd.DataFrame(st.session_state['team_gym_program'][0]))

    # --- TRUPP ---
    elif menu == "👥 Trupp":
        st.title("Trupp")
        st.dataframe(pd.DataFrame([{"Namn": "Anna", "Pos": "V6"}, {"Namn": "Bo", "Pos": "M9"}]), use_container_width=True)

# --- 5. LOGIN ---
def login_screen():
    st.markdown("<div class='login-box'><h1>HANDBALL PRO v5.1</h1>", unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    with c1: 
        if st.button("🛡️ COACH"): st.session_state['role']="Coach"; st.session_state['logged_in']=True; st.rerun()
    with c2: 
        if st.button("🏃 SPELARE"): st.session_state['role']="Player"; st.session_state['logged_in']=True; st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)

if __name__ == "__main__":
    if st.session_state.get('logged_in'):
        main_app()
    else:
        login_screen()
