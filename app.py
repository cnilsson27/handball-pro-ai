import streamlit as st
from supabase import create_client, Client
import pandas as pd
import time
import datetime
import random

# --- 1. KONFIGURATION & DESIGN ---
st.set_page_config(page_title="Handball Pro AI", page_icon="🏆", layout="wide")

# Modern CSS för "Premium-känslan"
st.markdown("""
<style>
    /* Bakgrund och font */
    .stApp {
        background-color: #0E1117;
        font-family: 'Helvetica Neue', sans-serif;
    }
    
    /* Login Box */
    .login-container {
        background-color: #1F2937;
        padding: 40px;
        border-radius: 15px;
        border: 1px solid #374151;
        box-shadow: 0 4px 20px rgba(0,0,0,0.5);
        text-align: center;
    }
    
    /* Kort-design för dashboard */
    .dashboard-card {
        background-color: #1F2937;
        padding: 20px;
        border-radius: 10px;
        border-left: 5px solid #3B82F6;
        box-shadow: 0 2px 5px rgba(0,0,0,0.2);
        margin-bottom: 10px;
    }
    
    /* Statusfärger */
    .status-frisk { color: #10B981; font-weight: bold; }
    .status-skadad { color: #EF4444; font-weight: bold; }
    
    /* Knappar */
    .stButton>button {
        width: 100%;
        border-radius: 8px;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

# --- 2. BACKEND KOPPLING (SUPABASE) ---
@st.cache_resource
def init_connection():
    try:
        url = st.secrets["supabase"]["url"]
        key = st.secrets["supabase"]["key"]
        return create_client(url, key)
    except:
        return None

supabase = init_connection()

# --- 3. LOGIK & FUNKTIONER ---

# Hantera inloggnings-state
if 'logged_in' not in st.session_state: st.session_state['logged_in'] = False
if 'role' not in st.session_state: st.session_state['role'] = None
if 'username' not in st.session_state: st.session_state['username'] = None

def fetch_data(table):
    """Hämta data säkert"""
    if not supabase: return []
    try:
        response = supabase.table(table).select("*").execute()
        return response.data
    except: return []

def add_drill(name, category, desc, url):
    """Lägg till övning (Endast Coach)"""
    data = {"name": name, "category": category, "description": desc, "video_url": url, "source": "Coach"}
    supabase.table("drills").insert(data).execute()

def delete_drill(drill_id):
    """Ta bort övning (Endast Coach)"""
    supabase.table("drills").delete().eq("id", drill_id).execute()

def update_player_status(player_name, wellness, status):
    """Spelare rapporterar sin status"""
    data = {"wellness": wellness, "status": status}
    supabase.table("players").update(data).eq("name", player_name).execute()

# --- 4. LOGIN-SKÄRMEN ---
def login_screen():
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown("<h1 style='text-align: center; color: #60A5FA;'>HANDBALL PRO AI</h1>", unsafe_allow_html=True)
        st.markdown("<div class='login-container'>", unsafe_allow_html=True)
        
        tab1, tab2 = st.tabs(["👨‍💼 COACH LOGIN", "🏃 SPELAR LOGIN"])
        
        # COACH LOGIN
        with tab1:
            st.write("Administratörsåtkomst")
            password = st.text_input("Lösenord", type="password")
            if st.button("Logga in som Coach"):
                # HÄR SÄTTER VI LÖSENORDET (Du kan ändra "handboll2026")
                if password == "handboll2026":
                    st.session_state['logged_in'] = True
                    st.session_state['role'] = "Coach"
                    st.session_state['username'] = "Coach"
                    st.rerun()
                else:
                    st.error("Fel lösenord!")
        
        # SPELAR LOGIN (Netflix-style)
        with tab2:
            st.write("Välj din profil")
            players = fetch_data("players")
            if players:
                names = [p['name'] for p in players]
                selected_player = st.selectbox("Vem är du?", names)
                if st.button(f"Logga in som {selected_player}"):
                    st.session_state['logged_in'] = True
                    st.session_state['role'] = "Player"
                    st.session_state['username'] = selected_player
                    st.rerun()
            else:
                st.warning("Inga spelare hittades i databasen. Be coachen lägga till dig.")
        
        st.markdown("</div>", unsafe_allow_html=True)

# --- 5. HUVUDAPPLIKATIONEN ---
def main_app():
    # SIDOMENY
    st.sidebar.image("https://cdn-icons-png.flaticon.com/512/33/33736.png", width=60)
    st.sidebar.markdown(f"Inloggad som: **{st.session_state['username']}** ({st.session_state['role']})")
    
    if st.sidebar.button("Logga ut", type="primary"):
        st.session_state['logged_in'] = False
        st.session_state['role'] = None
        st.rerun()
    
    # Menyn anpassas efter roll
    if st.session_state['role'] == "Coach":
        menu = st.sidebar.radio("Navigering", ["🏠 Dashboard", "📅 Planering", "📚 Övningsbank", "👥 Truppen (Admin)"])
    else:
        menu = st.sidebar.radio("Navigering", ["🏠 Min Status", "📅 Veckans Pass", "👥 Laget"])

    # --- SIDA: DASHBOARD (COACH) ---
    if menu == "🏠 Dashboard" and st.session_state['role'] == "Coach":
        st.title("Coach Dashboard 🧠")
        
        # Hämta realtidsdata
        players = fetch_data("players")
        drills = fetch_data("drills")
        
        # KPI-Kort
        c1, c2, c3 = st.columns(3)
        skadade = len([p for p in players if p['status'] != 'Frisk'])
        
        with c1:
            st.markdown(f"""<div class="dashboard-card"><h3>👥 Truppen</h3><h2>{len(players)} st</h2><p>{skadade} skadade/sjuka</p></div>""", unsafe_allow_html=True)
        with c2:
            st.markdown(f"""<div class="dashboard-card"><h3>📚 Övningar</h3><h2>{len(drills)} st</h2><p>I databasen</p></div>""", unsafe_allow_html=True)
        with c3:
            st.markdown(f"""<div class="dashboard-card"><h3>📅 Nästa Pass</h3><h2>Ikväll</h2><p>Fokus: Försvar</p></div>""", unsafe_allow_html=True)
            
        st.divider()
        st.subheader("⚠️ Varningar (Load Management)")
        # Visa spelare med låg wellness
        risk_players = [p for p in players if p['wellness'] < 5]
        if risk_players:
            for p in risk_players:
                st.error(f"{p['name']} har låg wellness ({p['wellness']}/10). Bör vila.")
        else:
            st.success("Alla spelare verkar vara i form!")

    # --- SIDA: MIN STATUS (SPELARE) ---
    elif menu == "🏠 Min Status" and st.session_state['role'] == "Player":
        st.title(f"Välkommen {st.session_state['username']} 👋")
        
        st.markdown('<div class="dashboard-card">', unsafe_allow_html=True)
        st.subheader("📝 Daglig Rapport")
        with st.form("status_report"):
            new_wellness = st.slider("Hur mår kroppen idag? (1-10)", 1, 10, 8)
            new_status = st.selectbox("Skadestatus", ["Frisk", "Känning", "Skadad", "Sjuk"])
            
            if st.form_submit_button("Rapportera till Coach 🚀"):
                update_player_status(st.session_state['username'], new_wellness, new_status)
                st.success("Tack! Din status är uppdaterad.")
        st.markdown('</div>', unsafe_allow_html=True)

    # --- SIDA: PLANERING (COACH) ---
    elif menu == "📅 Planering":
        st.title("Smart Planering 🤖")
        
        c1, c2 = st.columns([1, 2])
        with c1:
            st.markdown("### Inställningar")
            fokus = st.selectbox("Fokusområde", ["Anfall", "Försvar", "Fys", "Målvakt"])
            intensitet = st.select_slider("Intensitet", options=["Låg (Teknik)", "Medel", "Hög (Matchlikt)"])
            
            if st.button("Generera Pass Förslag"):
                st.session_state['generated_pass'] = True
                st.session_state['pass_fokus'] = fokus
        
        with c2:
            if 'generated_pass' in st.session_state:
                st.subheader(f"Förslag: {st.session_state['pass_fokus']}")
                
                # Hämta relevanta övningar
                all_drills = fetch_data("drills")
                relevant = [d for d in all_drills if d['category'] == st.session_state['pass_fokus']]
                
                if relevant:
                    valda = random.sample(relevant, min(3, len(relevant)))
                    for drill in valda:
                        with st.expander(f"📌 {drill['name']}", expanded=True):
                            st.write(drill['description'])
                            if drill['video_url']:
                                st.markdown(f"[🎥 Visa Video]({drill['video_url']})")
                else:
                    st.warning("Hittade inga övningar i denna kategori. Lägg till fler i banken!")

    # --- SIDA: VECKANS PASS (SPELARE) ---
    elif menu == "📅 Veckans Pass":
        st.title("Kommande Träningar")
        st.info("Här ser du vad coachen planerat (Läsläge).")
        # Här skulle man hämta sparade pass från DB, vi visar demo nu
        st.markdown("""
        * **Måndag:** Fys & Löpning (18:00)
        * **Onsdag:** Handboll - Försvar (19:30)
        * **Lördag:** MATCH vs Sävehof (14:00)
        """)

    # --- SIDA: ÖVNINGSBANK (COACH - ADMIN) ---
    elif menu == "📚 Övningsbank":
        st.title("Övningsbank (Admin)")
        
        tab_list, tab_add = st.tabs(["📂 Bläddra & Redigera", "➕ Lägg till Ny"])
        
        with tab_list:
            drills = fetch_data("drills")
            if drills:
                for drill in drills:
                    c1, c2 = st.columns([4, 1])
                    with c1:
                        with st.expander(f"{drill['name']} ({drill['category']})"):
                            st.write(drill['description'])
                            st.caption(f"Källa: {drill['source']}")
                    with c2:
                        st.write("") # Spacer
                        if st.button("🗑️", key=f"del_{drill['id']}", help="Ta bort övning"):
                            delete_drill(drill['id'])
                            st.rerun()
            else:
                st.info("Banken är tom.")

        with tab_add:
            st.markdown("### Skapa ny övning")
            with st.form("add_drill_form"):
                n = st.text_input("Namn")
                c = st.selectbox("Kategori", ["Anfall", "Försvar", "Fys"])
                d = st.text_area("Beskrivning")
                u = st.text_input("Länk (YouTube)")
                
                if st.form_submit_button("Spara till Databas"):
                    add_drill(n, c, d, u)
                    st.success("Sparad!")
                    st.rerun()

    # --- SIDA: TRUPPEN/LAGET ---
    elif menu.startswith("👥"):
        st.title("Laget")
        players = fetch_data("players")
        
        if not players:
            st.warning("Inga spelare inlagda.")
        else:
            # Visa som snygg tabell
            df = pd.DataFrame(players)
            
            # Färgkodning för status
            def color_status(val):
                color = '#10B981' if val == 'Frisk' else '#EF4444'
                return f'color: {color}; font-weight: bold'

            st.dataframe(df[['name', 'position', 'status', 'wellness']].style.map(color_status, subset=['status']), use_container_width=True)
            
            # Endast Coach ser Admin-verktyg för spelare
            if st.session_state['role'] == "Coach":
                st.divider()
                st.subheader("Admin: Lägg till spelare")
                with st.form("new_player"):
                    pn = st.text_input("Namn")
                    pp = st.selectbox("Position", ["V9", "M9", "H9", "M6", "V6", "H6", "MV"])
                    if st.form_submit_button("Lägg till"):
                        supabase.table("players").insert({"name": pn, "position": pp}).execute()
                        st.success(f"{pn} tillagd!")
                        st.rerun()

# --- 6. STARTA (KONTROLLERA INLOGGNING) ---
if __name__ == "__main__":
    if st.session_state['logged_in']:
        main_app()
    else:
        login_screen()
