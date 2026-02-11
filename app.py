import streamlit as st
import pandas as pd
import time
import random
import datetime

# --- 1. KONFIGURATION & DESIGN ---
st.set_page_config(page_title="HANDBALL PRO v6.0", page_icon="🤾", layout="wide")

st.markdown("""
<style>
    /* Mörk PRO Design */
    .stApp { background: #0f172a; color: #f8fafc; font-family: 'Inter', sans-serif; }
    
    h1, h2, h3 { color: #fff; font-weight: 800; letter-spacing: -0.5px; }
    h1 { background: linear-gradient(90deg, #60A5FA, #A78BFA); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
    
    /* Kort */
    .card { background: #1e293b; border: 1px solid #334155; border-radius: 12px; padding: 25px; margin-bottom: 20px; box-shadow: 0 4px 6px rgba(0,0,0,0.3); }
    .week-card { background: #1e293b; border-left: 5px solid #60A5FA; padding: 20px; margin-bottom: 15px; border-radius: 0 10px 10px 0; }
    
    /* Status Badges */
    .done-badge { background: #065F46; color: #34D399; padding: 5px 10px; border-radius: 20px; font-size: 0.8em; font-weight: bold; }
    .pending-badge { background: #92400E; color: #FCD34D; padding: 5px 10px; border-radius: 20px; font-size: 0.8em; font-weight: bold; }

    /* Knappar */
    .stButton>button { background: linear-gradient(90deg, #2563EB, #4F46E5); color: white; border: none; font-weight: bold; padding: 0.8rem; border-radius: 8px; width: 100%; transition: 0.3s; }
    .stButton>button:hover { transform: translateY(-2px); box-shadow: 0 5px 15px rgba(37, 99, 235, 0.4); }

    /* Login Box */
    .login-box { max-width: 500px; margin: 80px auto; padding: 40px; background: #1e293b; border-radius: 20px; border: 1px solid #475569; text-align: center; }
</style>
""", unsafe_allow_html=True)

# --- 2. DATABASE SIMULATION (SESSION STATE) ---
# Vi skapar en låtsas-databas som lever så länge appen är igång

if 'db_initialized' not in st.session_state:
    # 1. SPELARE (Databas)
    st.session_state['players'] = {
        "Anna Andersson": {"pos": "V6", "status": "Frisk", "programs": []},
        "Bertil Bengtsson": {"pos": "M9", "status": "Skadad (Knä)", "programs": []},
        "Cecilia Ceder": {"pos": "MV", "status": "Frisk", "programs": []},
        "David Dennis": {"pos": "H6", "status": "Frisk", "programs": []}
    }
    # 2. TRÄNINGSLOGG (Vem har gjort vad?)
    # Exempeldata för snygga grafer direkt
    st.session_state['logs'] = [
        {"Player": "Anna Andersson", "Activity": "Fys V.1", "Date": "2023-10-01", "Status": "Klar"},
        {"Player": "Anna Andersson", "Activity": "Fys V.2", "Date": "2023-10-08", "Status": "Klar"},
        {"Player": "Cecilia Ceder", "Activity": "Fys V.1", "Date": "2023-10-02", "Status": "Klar"},
        {"Player": "David Dennis", "Activity": "Fys V.1", "Date": "2023-10-01", "Status": "Klar"},
    ]
    st.session_state['db_initialized'] = True

if 'logged_in' not in st.session_state: st.session_state['logged_in'] = False
if 'user_role' not in st.session_state: st.session_state['user_role'] = None
if 'current_user' not in st.session_state: st.session_state['current_user'] = None

# States för generatorer
if 'generated_long_block' not in st.session_state: st.session_state['generated_long_block'] = None
if 'generated_phys_plan' not in st.session_state: st.session_state['generated_phys_plan'] = None
if 'detailed_session' not in st.session_state: st.session_state['detailed_session'] = None

# --- 3. AI-GENERATORER (Samma kraftfulla logik som v5.5) ---

def generate_detailed_phys_plan(category, focus, weeks):
    plan = []; vid_url = "https://www.youtube.com/results?search_query="
    p1 = int(weeks*0.33); p2 = int(weeks*0.33); p3 = weeks-p1-p2
    content = {}
    if category == "Traditionellt Gym":
        if focus == "Maxstyrka": content = {"P1": {"w":"4x10 Knäböj", "d":"Volym"}, "P2": {"w":"5x3 Tung Böj", "d":"Styrka"}, "P3": {"w":"3x3 Frivändning", "d":"Power"}}
        else: content = {"P1": {"w":"3x45s Planka", "d":"Stabilitet"}, "P2": {"w":"Russian Twist", "d":"Rotat."}, "P3": {"w":"Medicinboll", "d":"Kraft"}}
    else: # Handbollsfys
        content = {"P1": {"w":"Stege & Hopprep", "d":"Fötter"}, "P2": {"w":"Intervaller 15-15", "d":"Motor"}, "P3": {"w":"Yo-Yo Test", "d":"Maxpuls"}}
    
    # Fallback
    if not content: content = {"P1": {"w":"Grund", "d":"Bas"}, "P2": {"w":"Bygg", "d":"Mer"}, "P3": {"w":"Topp", "d":"Max"}}

    for w in range(1, weeks + 1):
        if w<=p1: d=content["P1"]
        elif w<=p1+p2: d=content["P2"]
        else: d=content["P3"]
        plan.append({"week": w, "category": category, "workout": d['w'], "desc": d['d'], "vid": vid_url+"fitness", "id": f"{category}_{focus}_{w}"})
    return plan

def generate_long_term_block(category, sub_focus, duration_weeks):
    plan = []; vid_url = "https://www.youtube.com/results?search_query=handball+"
    for w in range(1, duration_weeks + 1):
        plan.append({"week": w, "category": category, "drill": f"{sub_focus} Steg {w}", "desc": "Ökad svårighet.", "vid": vid_url+sub_focus, "id": f"{category}_{sub_focus}_{w}"})
    return plan

def generate_detailed_session(topic):
    # (Samma som v5.5 - förenklad här för plats)
    return {"theme": topic, "main": {"title": f"{topic} Övning", "desc": "Detaljerade instruktioner...", "coach": "Tips...", "vid": "https://youtube.com"}}

# --- 4. FUNKTIONER FÖR TILLDELNING & LOGGNING ---

def assign_program(program, program_name, target):
    """Tilldelar ett program till en spelare eller hela laget."""
    if target == "Hela Truppen":
        for player in st.session_state['players']:
            st.session_state['players'][player]['programs'].append({"name": program_name, "content": program})
    else:
        st.session_state['players'][target]['programs'].append({"name": program_name, "content": program})

def log_activity(player, activity_name):
    """Registrerar att en spelare gjort en aktivitet."""
    st.session_state['logs'].append({
        "Player": player,
        "Activity": activity_name,
        "Date": datetime.date.today().strftime("%Y-%m-%d"),
        "Status": "Klar"
    })

# --- 5. HUVUDAPPLIKATIONEN ---
def main_app():
    
    # ==========================
    #      SPELAR-VY
    # ==========================
    if st.session_state['user_role'] == "Player":
        player_name = st.session_state['current_user']
        player_data = st.session_state['players'][player_name]
        
        st.sidebar.markdown(f"## 👤 {player_name}")
        st.sidebar.write(f"Position: **{player_data['pos']}**")
        if st.sidebar.button("Logga ut"): st.session_state['logged_in']=False; st.rerun()

        st.title(f"Välkommen, {player_name.split()[0]}! 👋")
        
        # 1. MINA PROGRAM (Det coachen skickat)
        st.subheader("📅 Mina Aktiva Program")
        
        if not player_data['programs']:
            st.info("Du har inga aktiva program just nu. Njut av vilan! 😴")
        else:
            for prog in player_data['programs']:
                with st.expander(f"📂 {prog['name']}", expanded=True):
                    # Visa varje vecka/pass
                    for item in prog['content']:
                        # Kolla om passet redan är gjort
                        is_done = any(d['Player'] == player_name and d['Activity'] == f"{prog['name']} - V.{item['week']}" for d in st.session_state['logs'])
                        
                        cols = st.columns([0.1, 0.7, 0.2])
                        
                        # Statusikon
                        with cols[0]:
                            if is_done: st.markdown("✅")
                            else: st.markdown("⬜")
                        
                        # Innehåll
                        with cols[1]:
                            if 'workout' in item: # Fys
                                st.markdown(f"**Vecka {item['week']}:** {item['workout']}")
                                st.caption(item['desc'])
                            else: # Block/Handboll
                                st.markdown(f"**Vecka {item['week']}:** {item['drill']}")
                                st.caption(item['desc'])
                                
                        # Action-knapp
                        with cols[2]:
                            if is_done:
                                st.markdown("<span class='done-badge'>KLAR</span>", unsafe_allow_html=True)
                            else:
                                if st.button("Registrera", key=f"btn_{prog['name']}_{item['week']}"):
                                    log_activity(player_name, f"{prog['name']} - V.{item['week']}")
                                    st.toast(f"Snyggt jobbat {player_name.split()[0]}! 💪")
                                    time.sleep(1)
                                    st.rerun()

        st.divider()
        st.subheader("📊 Min Historik")
        my_logs = [l for l in st.session_state['logs'] if l['Player'] == player_name]
        if my_logs:
            st.dataframe(pd.DataFrame(my_logs)[['Date', 'Activity', 'Status']], use_container_width=True)
        else:
            st.write("Ingen historik än.")
            
        return # STOPP FÖR SPELARE

    # ==========================
    #      COACH-VY (ADMIN)
    # ==========================
    with st.sidebar:
        st.markdown("## 🧠 Coach Admin")
        menu = st.radio("MENY", [
            "🏠 Dashboard (Stats)", 
            "🧱 AI Block-planering", 
            "🏋️ AI Fys-planering", 
            "📡 AI Session Architect", 
            "👥 Trupp & Management"
        ])
        st.divider()
        if st.button("LOGGA UT"): st.session_state['logged_in'] = False; st.rerun()

    # --- DASHBOARD ---
    if menu == "🏠 Dashboard (Stats)":
        st.title("Team Performance Center")
        
        # Topp-metrics
        total_logs = len(st.session_state['logs'])
        active_players = len(set([l['Player'] for l in st.session_state['logs']]))
        c1, c2, c3 = st.columns(3)
        c1.metric("Totalt antal pass (Loggade)", total_logs)
        c2.metric("Aktiva Spelare", f"{active_players} / {len(st.session_state['players'])}")
        c3.metric("Lagets Form", "Stigande 📈")
        
        st.divider()
        
        c_chart, c_list = st.columns([2, 1])
        
        with c_chart:
            st.subheader("🏆 Träningsligan")
            # Skapa dataframe från loggar
            df_logs = pd.DataFrame(st.session_state['logs'])
            if not df_logs.empty:
                counts = df_logs['Player'].value_counts()
                st.bar_chart(counts, color="#2563EB")
            else:
                st.info("Ingen data än.")

        with c_list:
            st.subheader("Senaste Aktivitet")
            if not df_logs.empty:
                st.dataframe(df_logs.sort_values(by="Date", ascending=False).head(10), hide_index=True, use_container_width=True)
            else:
                st.write("-")

    # --- FYS PLANERING ---
    elif menu == "🏋️ AI Fys-planering":
        st.title("🏋️ Fys-Planering & Tilldelning")
        
        # 1. Skapa
        with st.container():
            st.markdown("<div class='card'>", unsafe_allow_html=True)
            c1, c2, c3 = st.columns(3)
            cat = c1.selectbox("Typ", ["Traditionellt Gym", "Handbollsfys"])
            foc = c2.selectbox("Fokus", ["Maxstyrka", "Snabbhet" if cat=="Handbollsfys" else "Bålstyrka"])
            w = c3.slider("Veckor", 4, 12, 8)
            
            if st.button("Generera Program"):
                st.session_state['generated_phys_plan'] = generate_detailed_phys_plan(cat, foc, w)
            st.markdown("</div>", unsafe_allow_html=True)

        # 2. Granska & Tilldela
        if st.session_state['generated_phys_plan']:
            st.subheader("Förhandsgranskning & Tilldelning")
            
            # Visa första veckan som exempel
            ex = st.session_state['generated_phys_plan'][0]
            st.info(f"Exempel V.1: {ex['workout']} ({ex['desc']})")
            
            # TILLDELNINGS-BOX
            with st.form("assign_phys"):
                st.markdown("### 📨 Skicka till...")
                target_options = ["Hela Truppen"] + list(st.session_state['players'].keys())
                target = st.selectbox("Mottagare", target_options)
                prog_name = st.text_input("Namn på programmet", f"{cat} - {foc}")
                
                if st.form_submit_button("Skicka Program"):
                    assign_program(st.session_state['generated_phys_plan'], prog_name, target)
                    st.success(f"Skickat '{prog_name}' till {target}!")

    # --- BLOCK PLANERING ---
    elif menu == "🧱 AI Block-planering":
        st.title("🧱 Block-Planering & Tilldelning")
        
        # 1. Skapa
        with st.container():
            st.markdown("<div class='card'>", unsafe_allow_html=True)
            c1, c2, c3 = st.columns(3)
            cat = c1.selectbox("Kategori", ["Anfall", "Försvar", "Målvakt"])
            sub = c2.text_input("Fokus (t.ex. Växlar)", "Växlar")
            w = c3.slider("Veckor", 4, 12, 6)
            
            if st.button("Generera Block"):
                st.session_state['generated_long_block'] = generate_long_term_block(cat, sub, w)
            st.markdown("</div>", unsafe_allow_html=True)

        # 2. Granska & Tilldela
        if st.session_state['generated_long_block']:
            st.subheader("Förhandsgranskning")
            st.info(f"Block skapat: {len(st.session_state['generated_long_block'])} veckor.")
            
            with st.form("assign_block"):
                st.markdown("### 📨 Skicka till...")
                target_options = ["Hela Truppen"] + list(st.session_state['players'].keys())
                target = st.selectbox("Mottagare", target_options)
                prog_name = st.text_input("Namn på blocket", f"{cat} - {sub}")
                
                if st.form_submit_button("Skicka Block"):
                    assign_program(st.session_state['generated_long_block'], prog_name, target)
                    st.success(f"Skickat '{prog_name}' till {target}!")

    # --- SESSION ARCHITECT ---
    elif menu == "📡 AI Session Architect":
        st.title("AI Session Architect")
        st.write("Skapa enskilda pass för laget (Admin-verktyg).")
        f = st.text_input("Vad tränar vi idag?", "Kantskott")
        if st.button("Generera"):
            s = generate_detailed_session(f)
            st.markdown(f"**{s['main']['title']}**")
            st.write(s['main']['desc'])
            st.caption(s['main']['coach'])

    # --- TRUPP & MANAGEMENT ---
    elif menu == "👥 Trupp & Management":
        st.title("Trupphantering")
        
        t1, t2 = st.tabs(["📋 Spelarlista", "➕ Lägg till Spelare"])
        
        with t1:
            # Konvertera dict till dataframe för snygg visning
            player_list = []
            for name, data in st.session_state['players'].items():
                active_programs = ", ".join([p['name'] for p in data['programs']]) if data['programs'] else "Inga"
                player_list.append({"Namn": name, "Position": data['pos'], "Status": data['status'], "Aktiva Program": active_programs})
            
            st.dataframe(pd.DataFrame(player_list), use_container_width=True)

        with t2:
            st.markdown("### Registrera ny spelare")
            with st.form("add_player"):
                c1, c2 = st.columns(2)
                new_name = c1.text_input("Namn")
                new_pos = c2.selectbox("Position", ["MV", "V6", "H6", "M6", "V9", "M9", "H9"])
                if st.form_submit_button("Lägg till"):
                    if new_name:
                        st.session_state['players'][new_name] = {"pos": new_pos, "status": "Frisk", "programs": []}
                        st.success(f"Välkommen {new_name}!")
                        time.sleep(1)
                        st.rerun()

# --- 6. LOGIN SCREEN ---
def login_screen():
    st.markdown("<div class='login-box'><h1>HANDBALL PRO v6.0</h1>", unsafe_allow_html=True)
    
    tab1, tab2 = st.tabs(["🛡️ COACH", "🏃 SPELARE"])
    
    with tab1:
        st.write("Logga in som admin.")
        password = st.text_input("Lösenord", type="password")
        if st.button("Logga in Coach", use_container_width=True):
            if password == "123" or password == "": # Enkelt för demo
                st.session_state['user_role']="Coach"
                st.session_state['current_user']="Head Coach"
                st.session_state['logged_in']=True
                st.rerun()
            else:
                st.error("Fel lösenord")

    with tab2:
        st.write("Välj ditt konto.")
        # Hämta spelare från vår 'databas'
        player_names = list(st.session_state['players'].keys())
        selected_player = st.selectbox("Välj Spelare", player_names)
        
        if st.button("Logga in Spelare", use_container_width=True):
            st.session_state['user_role']="Player"
            st.session_state['current_user']=selected_player
            st.session_state['logged_in']=True
            st.rerun()

    st.markdown("</div>", unsafe_allow_html=True)

if __name__ == "__main__":
    if st.session_state.get('logged_in'):
        main_app()
    else:
        login_screen()
