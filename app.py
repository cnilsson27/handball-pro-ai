import streamlit as st
from supabase import create_client, Client
import pandas as pd
import plotly.express as px
import datetime

# --- 1. SETUP & CONFIG ---
st.set_page_config(page_title="Handball Pro AI", page_icon="🤾", layout="wide")

# Initiera koppling till Supabase
# OBS: Vi hämtar nycklarna från Streamlits "Secrets" (Det gör vi i Steg 3)
@st.cache_resource
def init_connection():
    try:
        url = st.secrets["supabase"]["url"]
        key = st.secrets["supabase"]["key"]
        return create_client(url, key)
    except:
        return None

supabase = init_connection()

# --- 2. DATABAS-FUNKTIONER ---

def fetch_data(table_name):
    """Hämtar all data från en tabell"""
    if not supabase: return []
    response = supabase.table(table_name).select("*").execute()
    return response.data

def add_drill(name, category, desc, url, source="Coach"):
    """Lägger till en övning i databasen"""
    if not supabase: return
    data = {"name": name, "category": category, "description": desc, "video_url": url, "source": source}
    supabase.table("drills").insert(data).execute()

def update_player_status(player_id, status, wellness):
    """Uppdaterar en spelare"""
    if not supabase: return
    data = {"status": status, "wellness": wellness}
    supabase.table("players").update(data).eq("id", player_id).execute()

# --- 3. DASHBOARD UI ---

def main():
    if not supabase:
        st.error("Koppling till databas saknas! Vi fixar detta i Steg 3 (Secrets).")
        return

    st.sidebar.image("https://cdn-icons-png.flaticon.com/512/33/33736.png", width=50)
    st.sidebar.title("Handball Pro")
    menu = st.sidebar.radio("Meny", ["🏠 Dashboard", "📚 Övningsbank", "👥 Truppen", "📅 Planering"])

    # --- FLIK: DASHBOARD ---
    if menu == "🏠 Dashboard":
        st.title("Välkommen Coach 👋")
        
        # Hämta live-data
        players = fetch_data("players")
        drills = fetch_data("drills")
        
        # KPI:er
        col1, col2, col3 = st.columns(3)
        friska = len([p for p in players if p['status'] == 'Frisk'])
        col1.metric("Tillgänglig Trupp", f"{friska}/{len(players)}")
        col2.metric("Övningar i banken", len(drills))
        col3.metric("Nästa Match", "Lördag 15:00")

    # --- FLIK: ÖVNINGSBANK ---
    elif menu == "📚 Övningsbank":
        st.header("Global Övningsbank 🌍")
        
        # Visa tabell
        drills = fetch_data("drills")
        if drills:
            df = pd.DataFrame(drills)
            # Dölj onödiga kolumner
            st.dataframe(df[['name', 'category', 'description', 'source']], use_container_width=True)
        
        st.divider()
        st.subheader("Lägg till ny övning")
        with st.form("new_drill"):
            c1, c2 = st.columns(2)
            name = c1.text_input("Namn på övning")
            cat = c2.selectbox("Kategori", ["Anfall", "Försvar", "Fys", "Målvakt"])
            desc = st.text_area("Beskrivning")
            url = st.text_input("Video URL (YouTube)")
            
            if st.form_submit_button("Spara till Molnet ☁️"):
                add_drill(name, cat, desc, url)
                st.success("Sparat! Alla tränare kan nu se denna.")
                st.rerun()

    # --- FLIK: TRUPPEN ---
    elif menu == "👥 Truppen":
        st.header("Spelarstatus Live")
        
        players = fetch_data("players")
        if players:
            # Redigerbar tabell för snabb status-koll
            df = pd.DataFrame(players)
            
            # Visa varje spelare som ett kort
            cols = st.columns(3)
            for i, p in enumerate(players):
                with cols[i % 3]:
                    st.markdown(f"""
                    <div style="padding:10px; border:1px solid #333; border-radius:5px; margin-bottom:10px;">
                        <b>{p['name']} ({p['position']})</b><br>
                        Status: {p['status']}<br>
                        Wellness: {p['wellness']}/10
                    </div>
                    """, unsafe_allow_html=True)
                    
            st.info("För att ändra status, använd 'Admin'-läget (kommer i v2).")

    # --- FLIK: PLANERING ---
    elif menu == "📅 Planering":
        st.header("Veckoplanering")
        st.write("Här genererar du dina pass baserat på databasen.")
        
        focus = st.selectbox("Fokus", ["Anfall", "Försvar"])
        if st.button("Generera Pass"):
            # Hämta övningar från DB med rätt kategori
            all_drills = fetch_data("drills")
            relevant_drills = [d for d in all_drills if d['category'] == focus]
            
            if relevant_drills:
                import random
                passet = random.sample(relevant_drills, min(3, len(relevant_drills)))
                
                st.subheader(f"Dagens pass: {focus}")
                for drill in passet:
                    st.success(f"📌 {drill['name']}")
                    st.write(drill['description'])
                    if drill['video_url']:
                        st.markdown(f"[Se Video]({drill['video_url']})")
            else:
                st.warning(f"Inga övningar hittades för {focus}. Lägg till några i Banken först!")

if __name__ == "__main__":
    main()