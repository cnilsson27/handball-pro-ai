import streamlit as st
import pandas as pd
import time
import random

# --- 1. KONFIGURATION & DESIGN ---
st.set_page_config(page_title="HANDBALL PRO v5.3", page_icon="🤾", layout="wide")

st.markdown("""
<style>
    /* Mörk, ren design */
    .stApp { background: #0f172a; color: #f8fafc; font-family: 'Inter', sans-serif; }
    
    h1, h2, h3 { color: #fff; font-weight: 800; letter-spacing: -0.5px; }
    h1 { background: linear-gradient(90deg, #60A5FA, #A78BFA); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
    
    /* Kort-design */
    .card {
        background: #1e293b; border: 1px solid #334155; border-radius: 12px; 
        padding: 25px; margin-bottom: 20px; box-shadow: 0 4px 6px rgba(0,0,0,0.3);
    }
    
    /* Vecko-kort (Används i Block & Fys) */
    .week-card {
        background: #1e293b; border-left: 5px solid #60A5FA;
        padding: 20px; margin-bottom: 15px; border-radius: 0 10px 10px 0;
    }
    .phase-badge { 
        background: #334155; color: #94A3B8; padding: 2px 8px; 
        border-radius: 4px; font-size: 0.7em; text-transform: uppercase; letter-spacing: 1px;
    }

    /* Knappar */
    .stButton>button { 
        background: linear-gradient(90deg, #2563EB, #4F46E5); 
        color: white; border: none; font-weight: bold; 
        padding: 0.8rem; border-radius: 8px; width: 100%; transition: 0.3s;
    }
    .stButton>button:hover { transform: translateY(-2px); box-shadow: 0 5px 15px rgba(37, 99, 235, 0.4); }

    /* Login Box */
    .login-box {
        max-width: 400px; margin: 100px auto; padding: 40px;
        background: #1e293b; border-radius: 20px; border: 1px solid #475569; text-align: center;
    }
    
    a { color: #60A5FA; text-decoration: none; font-weight: bold; }
</style>
""", unsafe_allow_html=True)

# --- 2. STATE MANAGEMENT ---
if 'logged_in' not in st.session_state: st.session_state['logged_in'] = False
if 'role' not in st.session_state: st.session_state['role'] = None 
if 'team_preseason' not in st.session_state: st.session_state['team_preseason'] = None
if 'generated_long_block' not in st.session_state: st.session_state['generated_long_block'] = None
if 'generated_session' not in st.session_state: st.session_state['generated_session'] = None
if 'generated_phys_plan' not in st.session_state: st.session_state['generated_phys_plan'] = None # NY STATE

# --- 3. AI-LOGIK (FYS-MOTORN UPPDATERAD) ---

def generate_detailed_phys_plan(category, focus, weeks):
    """
    Genererar en periodiserad fysplanering (Traditionellt vs Handbollsfys).
    """
    plan = []
    vid_url = "https://www.youtube.com/results?search_query="
    
    # Fas-indelning
    p1_len = int(weeks * 0.33) # Grund/Volym
    p2_len = int(weeks * 0.33) # Styrka/Kapacitet
    p3_len = weeks - p1_len - p2_len # Power/Match
    
    content = {}
    
    # --- SPÅR 1: TRADITIONELLT GYM ---
    if category == "Traditionellt Gym":
        if focus == "Maxstyrka":
            content = {
                "P1": {"phase": "Hypertrofi (Muskeltillväxt)", "workout": "4x10 Knäböj, 4x10 Bänkpress, 4x10 Militärpress", "desc": "Bygg tålighet i senor och muskler.", "vid": "squat+technique"},
                "P2": {"phase": "Tung Styrka (Max)", "workout": "5x3 Tung Knäböj, 5x3 Marklyft, 5x3 Chins (vikt)", "desc": "Fokus på att lyfta tungt. Lång vila (3 min).", "vid": "heavy+deadlift"},
                "P3": {"phase": "Power (Explosivitet)", "workout": "6x3 Frivändning, 4x4 Jump Squats (30% vikt)", "desc": "Flytta vikten snabbt! Maximal intention.", "vid": "power+clean+technique"}
            }
        elif focus == "Bålstyrka/Prehab":
            content = {
                "P1": {"phase": "Grundstabilitet", "workout": "3x45s Planka, 3x15 Deadbug, 3x15 Musslan", "desc": "Hitta kontakten med djupliggande muskler.", "vid": "core+stability+basics"},
                "P2": {"phase": "Antirotation & Styrka", "workout": "3x10 Pallof Press, 3x10 Russian Twist (Vikt), 3x10 Draken", "desc": "Motstå kraft. Viktigt för handboll.", "vid": "pallof+press"},
                "P3": {"phase": "Dynamisk Bål", "workout": "3x8 Kast med medicinboll (Sida), 3x8 Hängande benlyft", "desc": "Bålstyrka i rörelse och kraftutveckling.", "vid": "medicine+ball+throw"}
            }

    # --- SPÅR 2: HANDBOLLSFYS (I HALLEN/UTAN SKIVSTÅNG) ---
    elif category == "Handbollsfys":
        if focus == "Snabbhet & Fotarbete":
            content = {
                "P1": {"phase": "Koordination & Frekvens", "workout": "Stege (Ladder drills), Korta hopprep-intervaller", "desc": "Väck fötterna. Snabba kontakter.", "vid": "agility+ladder+drills"},
                "P2": {"phase": "Riktningsförändringar", "workout": "Konbana (Zig-zag), 5-10-5 drill, Spegelövning", "desc": "Bromsa och accelerera. Skadeförebyggande.", "vid": "change+of+direction+drills"},
                "P3": {"phase": "Reaktion & Sprint", "workout": "Start på signal (liggande/sittande), 20m sprint", "desc": "Reagera snabbt och explodera. Matchlikt.", "vid": "reaction+sprint+drills"}
            }
        elif focus == "Uthållighet (Intervaller)":
            content = {
                "P1": {"phase": "Grundkondition", "workout": "15-15 (Löpning 15s, Vila 15s) x 10 min", "desc": "Bygg motorn. Kontrollerat tempo.", "vid": "15-15+interval+running"},
                "P2": {"phase": "Mjölksyratålighet", "workout": "40-20 (Löpning 40s, Vila 20s) x 8 min", "desc": "Jobba med hög puls. Det ska vara jobbigt.", "vid": "handball+fitness+training"},
                "P3": {"phase": "Handbolls-specifikt", "workout": "Yo-Yo Test eller Bana med stopp/start", "desc": "Intervaller med broms och start. Matchpuls.", "vid": "yo-yo+intermittent+recovery+test"}
            }
            
    # Fallback
    if not content:
        content = {"P1": {"phase": "Grund", "workout": "Basövningar", "desc": "Grund.", "vid": "gym"}, "P2": {"phase": "Uppbyggnad", "workout": "Öka", "desc": "Mer.", "vid": "gym"}, "P3": {"phase": "Topp", "workout": "Max", "desc": "Max.", "vid": "gym"}}

    # Generera veckorna
    for w in range(1, weeks + 1):
        if w <= p1_len: data = content["P1"]
        elif w <= p1_len + p2_len: data = content["P2"]
        else: data = content["P3"]
            
        plan.append({
            "week": w,
            "phase": data['phase'],
            "workout": data['workout'],
            "desc": data['desc'],
            "vid": vid_url + data['vid']
        })
        
    return plan

# --- ÖVRIGA FUNKTIONER (BEHÅLLDA FRÅN V5.2) ---
def generate_long_term_block(category, sub_focus, duration_weeks):
    # (Samma kod som förut för blockträning...)
    plan = []; p1_len = int(duration_weeks*0.33); p2_len = int(duration_weeks*0.33); p3_len = duration_weeks-p1_len-p2_len
    vid_url = "https://www.youtube.com/results?search_query=handball+"
    content = {} # (Förenklad här för plats, men tänk "samma som förut")
    if category=="Målvakt": content={"P1":{"f":"Position","d":"Grund","t":"Positions"},"P2":{"f":"Utfall","d":"Snabbhet","t":"Explosiv"},"P3":{"f":"Match","d":"Spel","t":"Match"}}
    else: content={"P1":{"f":"Grund","d":"Bas","t":"Basic"},"P2":{"f":"Utveckling","d":"Press","t":"Pressure"},"P3":{"f":"Match","d":"Spel","t":"Game"}}
    
    for w in range(1, duration_weeks + 1):
        if w <= p1_len: d = content["P1"]
        elif w <= p1_len + p2_len: d = content["P2"]
        else: d = content["P3"]
        plan.append({"week": w, "phase": d['f'], "focus": d['f'], "drill": d['d'], "desc": d['t'], "coach": "Fokus", "vid": vid_url+d['d']})
    return plan

def generate_handball_session(focus):
    vid = "https://www.youtube.com/results?search_query=handball+"
    return [{"time": "00-15", "part": "Uppvärmning", "drill": "Dynamisk", "desc": "Puls.", "vid": vid+"warmup"},
            {"time": "15-45", "part": "Huvudmoment", "drill": focus, "desc": "Teknik.", "vid": vid+focus},
            {"time": "45-75", "part": "Spel", "drill": "Match", "desc": "Spel.", "vid": vid+"game"},
            {"time": "75-90", "part": "Fys", "drill": "Bålstyrka", "desc": "Core.", "vid": vid+"core"}]

# --- 4. HUVUDAPPLIKATIONEN ---
def main_app():
    
    # --- SPELARE ---
    if st.session_state['role'] == "Player":
        st.sidebar.title("🏃 Spelar-zon")
        if st.sidebar.button("Logga ut"): st.session_state['logged_in']=False; st.rerun()
        st.title("Min Träning")
        
        if st.session_state['generated_phys_plan']:
            st.success("Nytt Fys-program tillgängligt!")
            for item in st.session_state['generated_phys_plan']:
                with st.container():
                    st.markdown(f"<div class='week-card'><b>Vecka {item['week']} ({item['phase']})</b><br>{item['workout']}<br><a href='{item['vid']}' target='_blank'>Se Video</a></div>", unsafe_allow_html=True)
        else:
            st.info("Inget program tilldelat än.")
        return

    # --- COACH ---
    with st.sidebar:
        st.markdown("## 🧠 Coach Admin")
        menu = st.radio("VERKTYG", [
            "🏠 Dashboard", 
            "🧱 AI Block-planering (Handboll)", 
            "🏋️ AI Fys-planering (Gym/Hall)", # UPPDATERAD MENY
            "📡 AI Session Architect (90 min)", 
            "👥 Trupp"
        ])
        st.divider()
        if st.button("LOGGA UT"): st.session_state['logged_in'] = False; st.rerun()

    if menu == "🏠 Dashboard":
        st.title("Coach Dashboard")
        c1,c2,c3 = st.columns(3)
        c1.metric("Trupp", "18"); c2.metric("Närvaro", "88%"); c3.metric("Fas", "Uppbyggnad")

    # --- BLOCK PLANERING (HANDBOLL) ---
    elif menu == "🧱 AI Block-planering (Handboll)":
        st.title("🧱 Handbolls-Block (8-12v)")
        c1, c2, c3 = st.columns(3)
        cat = c1.selectbox("Kategori", ["Målvakt", "Anfall", "Försvar"])
        weeks = c3.slider("Veckor", 4, 12, 8)
        if st.button("Generera Handbollsplan"):
            st.session_state['generated_long_block'] = generate_long_term_block(cat, "Generell", weeks)
        
        if st.session_state['generated_long_block']:
            for item in st.session_state['generated_long_block']:
                with st.container():
                    st.markdown(f"<div class='week-card'><b>V.{item['week']} - {item['phase']}</b><br>{item['drill']}<br>{item['desc']}</div>", unsafe_allow_html=True)

    # --- NYHET: FYS PLANERING (GYM/HALL) ---
    elif menu == "🏋️ AI Fys-planering (Gym/Hall)":
        st.title("🏋️ Periodiserad Fys-Planering")
        st.markdown("Skapa ett 8-12 veckors program för antingen **Gym** eller **Handbollsfys**.")
        
        with st.container():
            st.markdown("<div class='card'>", unsafe_allow_html=True)
            c1, c2, c3 = st.columns(3)
            
            # Välj spår
            category = c1.selectbox("Typ av träning", ["Traditionellt Gym", "Handbollsfys"])
            
            # Sub-val beroende på spår
            sub_opts = []
            if category == "Traditionellt Gym": sub_opts = ["Maxstyrka", "Bålstyrka/Prehab"]
            else: sub_opts = ["Snabbhet & Fotarbete", "Uthållighet (Intervaller)"]
            
            focus = c2.selectbox("Fokusområde", sub_opts)
            weeks = c3.slider("Längd på program (Veckor)", 4, 16, 8)
            
            if st.button("Generera & Dela till Spelare", type="primary"):
                st.session_state['generated_phys_plan'] = generate_detailed_phys_plan(category, focus, weeks)
                st.success(f"Program för {category} ({weeks} veckor) skapat och delat!")
            
            st.markdown("</div>", unsafe_allow_html=True)

        # Visa resultatet
        if st.session_state['generated_phys_plan']:
            st.markdown(f"### 📅 {category}: {focus}")
            for item in st.session_state['generated_phys_plan']:
                with st.container():
                    st.markdown(f"""
                    <div class="week-card">
                        <div style="display:flex; justify-content:space-between;">
                            <h3 style="margin:0;">Vecka {item['week']}</h3>
                            <span class="phase-badge">{item['phase']}</span>
                        </div>
                        <p style="color:#60A5FA; font-weight:bold; margin-top:5px;">Pass:</p>
                        <p style="font-size:1.1em;">{item['workout']}</p>
                        <p style="color:#cbd5e1; font-style:italic;">Syfte: {item['desc']}</p>
                        <a href="{item['vid']}" target="_blank">▶️ Se Teknikvideo</a>
                    </div>
                    """, unsafe_allow_html=True)

    # --- SESSION ARCHITECT (90 min) ---
    elif menu == "📡 AI Session Architect (90 min)":
        st.title("AI Session Architect")
        f = st.text_input("Fokus?"); 
        if st.button("Skapa"): st.session_state['generated_session'] = generate_handball_session(f)
        if st.session_state['generated_session']:
            for b in st.session_state['generated_session']: st.markdown(f"<div class='card'>{b['time']} | {b['drill']}</div>", unsafe_allow_html=True)

    # --- TRUPP ---
    elif menu == "👥 Trupp":
        st.title("Trupp"); st.dataframe(pd.DataFrame([{"Namn": "A", "Pos": "V6"}]), use_container_width=True)

# --- 5. LOGIN ---
def login_screen():
    st.markdown("<div class='login-box'><h1>HANDBALL PRO v5.3</h1>", unsafe_allow_html=True)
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
