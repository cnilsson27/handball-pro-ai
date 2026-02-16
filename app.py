import streamlit as st
import pandas as pd
import time
import datetime
from supabase import create_client, Client

# --- 1. KONFIGURATION & DESIGN ---
st.set_page_config(page_title="HANDBALL PRO REAL", page_icon="🤾", layout="wide")

st.markdown("""
<style>
    .stApp { background: #0f172a; color: #f8fafc; font-family: 'Inter', sans-serif; }
    h1, h2, h3 { color: #fff; font-weight: 800; letter-spacing: -0.5px; }
    h1 { background: linear-gradient(90deg, #60A5FA, #A78BFA); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
    .card { background: #1e293b; border: 1px solid #334155; border-radius: 12px; padding: 25px; margin-bottom: 20px; box-shadow: 0 4px 6px rgba(0,0,0,0.3); }
    .week-card { background: #1e293b; border-left: 5px solid #60A5FA; padding: 20px; margin-bottom: 15px; border-radius: 0 10px 10px 0; }
    .done-badge { background: #065F46; color: #34D399; padding: 5px 10px; border-radius: 20px; font-size: 0.8em; font-weight: bold; }
    .stButton>button { background: linear-gradient(90deg, #2563EB, #4F46E5); color: white; border: none; font-weight: bold; padding: 0.8rem; border-radius: 8px; width: 100%; transition: 0.3s; }
    .stButton>button:hover { transform: translateY(-2px); box-shadow: 0 5px 15px rgba(37, 99, 235, 0.4); }
    .login-box { max-width: 500px; margin: 80px auto; padding: 40px; background: #1e293b; border-radius: 20px; border: 1px solid #475569; text-align: center; }
</style>
""", unsafe_allow_html=True)

# --- 2. DATABAS KOPPLING (SKARP) ---
@st.cache_resource
def init_connection():
    try:
        url = st.secrets["supabase"]["https://zdymfyyubggmqwrkysrk.supabase.com"]
        key = st.secrets["supabase"]["eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InpkeW1meXl1YmdnbXF3cmt5c3JrIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NzA3OTM4MzksImV4cCI6MjA4NjM2OTgzOX0.ENk7IZB1RAq1od-zI8TgdEEMwNw5PkUG-1oSVqpTuVk"]
        return create_client(url, key)
    except:
        st.error("Kunde inte koppla till databasen. Har du skapat .streamlit/secrets.toml?")
        return None

supabase = init_connection()

# --- 3. DATABAS FUNKTIONER (CRUD) ---

def fetch_players():
    """Hämtar alla spelare från databasen."""
    if not supabase: return []
    response = supabase.table("players").select("*").execute()
    return response.data

def add_player_db(name, position):
    """Lägger till en ny spelare."""
    if not supabase: return
    try:
        supabase.table("players").insert({"name": name, "position": position}).execute()
        return True
    except:
        return False

def assign_program_db(name, category, target, content):
    """Sparar ett program i databasen."""
    if not supabase: return
    data = {
        "name": name,
        "category": category,
        "target": target,
        "content": content # Sparas som JSON
    }
    supabase.table("programs").insert(data).execute()

def fetch_my_programs(player_name):
    """Hämtar program för en specifik spelare (eller Hela Truppen)."""
    if not supabase: return []
    # Hämta program riktade till spelaren ELLER 'Hela Truppen'
    response = supabase.table("programs").select("*").or_(f"target.eq.{player_name},target.eq.Hela Truppen").order("created_at", desc=True).execute()
    return response.data

def log_activity_db(player_name, activity):
    """Loggar att en träning är klar."""
    if not supabase: return
    # Kolla om den redan är loggad idag för att undvika dubletter
    today = datetime.date.today().isoformat()
    existing = supabase.table("training_logs").select("*").eq("player_name", player_name).eq("activity_name", activity).eq("completed_at", today).execute()
    
    if not existing.data:
        supabase.table("training_logs").insert({
            "player_name": player_name, 
            "activity_name": activity,
            "completed_at": today
        }).execute()

def fetch_logs():
    """Hämtar all träningsdata för dashboarden."""
    if not supabase: return []
    response = supabase.table("training_logs").select("*").execute()
    return response.data

# --- 4. STATE ---
if 'logged_in' not in st.session_state: st.session_state['logged_in'] = False
if 'user_role' not in st.session_state: st.session_state['user_role'] = None
if 'current_user' not in st.session_state: st.session_state['current_user'] = None
if 'generated_phys_plan' not in st.session_state: st.session_state['generated_phys_plan'] = None
if 'generated_long_block' not in st.session_state: st.session_state['generated_long_block'] = None
if 'detailed_session' not in st.session_state: st.session_state['detailed_session'] = None

# --- 5. AI GENERATORER (Logiken) ---
def generate_detailed_phys_plan(category, focus, weeks):
    plan = []; vid_url = "https://www.youtube.com/results?search_query="
    p1 = int(weeks*0.33); p2 = int(weeks*0.33); p3 = weeks-p1-p2
    content = {}
    if category == "Traditionellt Gym":
        if focus == "Maxstyrka": content = {"P1": {"w":"4x10 Knäböj", "d":"Volym"}, "P2": {"w":"5x3 Tung Böj", "d":"Styrka"}, "P3": {"w":"3x3 Frivändning", "d":"Power"}}
        else: content = {"P1": {"w":"3x45s Planka", "d":"Stabilitet"}, "P2": {"w":"Russian Twist", "d":"Rotat."}, "P3": {"w":"Medicinboll", "d":"Kraft"}}
    else: # Handbollsfys
        content = {"P1": {"w":"Stege & Hopprep", "d":"Fötter"}, "P2": {"w":"Intervaller 15-15", "d":"Motor"}, "P3": {"w":"Yo-Yo Test", "d":"Maxpuls"}}
    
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
    return {"theme": topic, "main": {"title": f"{topic} Övning", "desc": "Instruktioner...", "coach": "Tips...", "vid": "https://youtube.com"}}

# --- 6. HUVUDAPPLIKATIONEN ---
def main_app():
    
    # ==========================
    #      SPELAR-VY (SKARP)
    # ==========================
    if st.session_state['user_role'] == "Player":
        player_name = st.session_state['current_user']
        
        st.sidebar.markdown(f"## 👤 {player_name}")
        if st.sidebar.button("Logga ut"): st.session_state['logged_in']=False; st.rerun()

        st.title(f"Välkommen, {player_name.split()[0]}! 👋")
        
        # 1. HÄMTA MINA PROGRAM FRÅN DB
        my_programs = fetch_my_programs(player_name)
        my_logs = fetch_logs() # Hämtar alla loggar (filtrerar i loopen)
        
        st.subheader("📅 Mina Aktiva Program")
        
        if not my_programs:
            st.info("Du har inga aktiva program just nu. Njut av vilan! 😴")
        else:
            for prog in my_programs:
                with st.expander(f"📂 {prog['name']} ({prog['category']})", expanded=True):
                    # Loopa igenom innehållet (JSON från DB)
                    content = prog['content']
                    for item in content:
                        # Unikt ID för aktiviteten
                        activity_id = f"{prog['name']} - V.{item['week']}"
                        
                        # Kolla om detta är gjort
                        is_done = any(l['player_name'] == player_name and l['activity_name'] == activity_id for l in my_logs)
                        
                        cols = st.columns([0.1, 0.7, 0.2])
                        with cols[0]:
                            st.write("✅" if is_done else "⬜")
                        with cols[1]:
                            if 'workout' in item:
                                st.markdown(f"**Vecka {item['week']}:** {item['workout']}")
                            else:
                                st.markdown(f"**Vecka {item['week']}:** {item['drill']}")
                            st.caption(item['desc'])
                        with cols[2]:
                            if is_done:
                                st.markdown("<span class='done-badge'>KLAR</span>", unsafe_allow_html=True)
                            else:
                                if st.button("Registrera", key=f"btn_{prog['id']}_{item['week']}"):
                                    log_activity_db(player_name, activity_id)
                                    st.toast("Snyggt jobbat! Sparat i databasen.")
                                    time.sleep(1)
                                    st.rerun()

        st.divider()
        st.subheader("📊 Min Historik")
        # Filtrera ut mina loggar
        player_logs = [l for l in my_logs if l['player_name'] == player_name]
        if player_logs:
            df = pd.DataFrame(player_logs)
            st.dataframe(df[['completed_at', 'activity_name']], use_container_width=True, hide_index=True)
        else:
            st.write("Ingen historik än.")
            
        return

    # ==========================
    #      COACH-VY (SKARP)
    # ==========================
    with st.sidebar:
        st.markdown("## 🧠 Coach Admin")
        menu = st.radio("MENY", [
            "🏠 Dashboard (Live Stats)", 
            "🧱 AI Block-planering", 
            "🏋️ AI Fys-planering", 
            "📡 AI Session Architect", 
            "👥 Trupp & Management"
        ])
        st.divider()
        if st.button("LOGGA UT"): st.session_state['logged_in'] = False; st.rerun()

    # --- DASHBOARD ---
    if menu == "🏠 Dashboard (Live Stats)":
        st.title("Team Performance Center")
        
        # Hämta riktig data
        logs = fetch_logs()
        players = fetch_players()
        
        total_logs = len(logs)
        # Räkna unika spelare som tränat
        active_unique = len(set([l['player_name'] for l in logs]))
        
        c1, c2, c3 = st.columns(3)
        c1.metric("Totalt antal pass", total_logs)
        c2.metric("Aktiva Spelare", f"{active_unique} / {len(players)}")
        c3.metric("Lagets Form", "Stigande 📈")
        
        st.divider()
        
        c_chart, c_list = st.columns([2, 1])
        with c_chart:
            st.subheader("🏆 Träningsligan")
            if logs:
                df_logs = pd.DataFrame(logs)
                counts = df_logs['player_name'].value_counts()
                st.bar_chart(counts, color="#2563EB")
            else:
                st.info("Ingen data i databasen än.")

        with c_list:
            st.subheader("Senaste Aktivitet")
            if logs:
                df_logs = pd.DataFrame(logs)
                st.dataframe(df_logs.sort_values(by="completed_at", ascending=False).head(10), hide_index=True, use_container_width=True)

    # --- FYS PLANERING ---
    elif menu == "🏋️ AI Fys-planering":
        st.title("🏋️ Fys-Planering & Tilldelning")
        
        with st.container():
            st.markdown("<div class='card'>", unsafe_allow_html=True)
            c1, c2, c3 = st.columns(3)
            cat = c1.selectbox("Typ", ["Traditionellt Gym", "Handbollsfys"])
            foc = c2.selectbox("Fokus", ["Maxstyrka", "Snabbhet" if cat=="Handbollsfys" else "Bålstyrka"])
            w = c3.slider("Veckor", 4, 12, 8)
            
            if st.button("Generera Program"):
                st.session_state['generated_phys_plan'] = generate_detailed_phys_plan(cat, foc, w)
            st.markdown("</div>", unsafe_allow_html=True)

        if st.session_state['generated_phys_plan']:
            st.subheader("Granska & Tilldela")
            st.info(f"Program skapat. Välj vem som ska ha det.")
            
            # Hämta spelare för dropdown
            db_players = fetch_players()
            player_names = ["Hela Truppen"] + [p['name'] for p in db_players]
            
            with st.form("assign_phys"):
                target = st.selectbox("Mottagare", player_names)
                prog_name = st.text_input("Namn på programmet", f"{cat} - {foc}")
                if st.form_submit_button("Skicka till Databasen"):
                    assign_program_db(prog_name, "Fys", target, st.session_state['generated_phys_plan'])
                    st.success(f"Sparat! {target} kan nu se programmet i sin app.")

    # --- BLOCK PLANERING ---
    elif menu == "🧱 AI Block-planering":
        st.title("🧱 Block-Planering")
        
        with st.container():
            st.markdown("<div class='card'>", unsafe_allow_html=True)
            c1, c2, c3 = st.columns(3)
            cat = c1.selectbox("Kategori", ["Anfall", "Försvar", "Målvakt"])
            sub = c2.text_input("Fokus", "Växlar")
            w = c3.slider("Veckor", 4, 12, 6)
            
            if st.button("Generera Block"):
                st.session_state['generated_long_block'] = generate_long_term_block(cat, sub, w)
            st.markdown("</div>", unsafe_allow_html=True)

        if st.session_state['generated_long_block']:
            st.subheader("Granska & Tilldela")
            db_players = fetch_players()
            player_names = ["Hela Truppen"] + [p['name'] for p in db_players]
            
            with st.form("assign_block"):
                target = st.selectbox("Mottagare", player_names)
                prog_name = st.text_input("Namn på blocket", f"{cat} - {sub}")
                if st.form_submit_button("Skicka till Databasen"):
                    assign_program_db(prog_name, "Block", target, st.session_state['generated_long_block'])
                    st.success(f"Sparat! {target} kan nu se blocket.")

    # --- SESSION ARCHITECT ---
    elif menu == "📡 AI Session Architect":
        st.title("AI Session Architect")
        f = st.text_input("Vad tränar vi idag?"); st.button("Generera")

    # --- TRUPP & MANAGEMENT (SKARP) ---
    elif menu == "👥 Trupp & Management":
        st.title("Trupphantering (Databas)")
        
        t1, t2 = st.tabs(["📋 Spelarlista", "➕ Lägg till Spelare"])
        
        with t1:
            players = fetch_players()
            if players:
                st.dataframe(pd.DataFrame(players)[['name', 'position', 'status']], use_container_width=True)
            else:
                st.info("Inga spelare i databasen än.")

        with t2:
            st.markdown("### Registrera ny spelare")
            with st.form("add_player"):
                c1, c2 = st.columns(2)
                new_name = c1.text_input("Namn")
                new_pos = c2.selectbox("Position", ["MV", "V6", "H6", "M6", "V9", "M9", "H9"])
                if st.form_submit_button("Lägg till i DB"):
                    if new_name:
                        success = add_player_db(new_name, new_pos)
                        if success: st.success(f"Sparad! {new_name} kan nu logga in."); time.sleep(1); st.rerun()
                        else: st.error("Kunde inte spara (namnet kanske redan finns?).")

# --- 7. LOGIN SCREEN ---
def login_screen():
    st.markdown("<div class='login-box'><h1>HANDBALL PRO REAL</h1>", unsafe_allow_html=True)
    
    tab1, tab2 = st.tabs(["🛡️ COACH", "🏃 SPELARE"])
    
    with tab1:
        password = st.text_input("Admin Lösenord", type="password")
        if st.button("Logga in Coach", use_container_width=True):
            if password == "123":
                st.session_state['user_role']="Coach"; st.session_state['logged_in']=True; st.rerun()
            else: st.error("Fel lösenord")

    with tab2:
        # Hämta spelare från DB för login-listan
        db_players = fetch_players()
        if db_players:
            names = [p['name'] for p in db_players]
            selected_player = st.selectbox("Vem är du?", names)
            if st.button("Logga in Spelare", use_container_width=True):
                st.session_state['user_role']="Player"; st.session_state['current_user']=selected_player; st.session_state['logged_in']=True; st.rerun()
        else:
            st.warning("Inga spelare registrerade i databasen än. Logga in som coach och lägg till truppen!")

    st.markdown("</div>", unsafe_allow_html=True)

if __name__ == "__main__":
    if st.session_state.get('logged_in'):
        main_app()
    else:
        login_screen()
