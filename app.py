import streamlit as st
import pandas as pd
import time
import random

# --- 1. KONFIGURATION & DESIGN ---
st.set_page_config(page_title="HANDBALL PRO v5.5", page_icon="🤾", layout="wide")

st.markdown("""
<style>
    /* Mörk, ren design */
    .stApp { background: #0f172a; color: #f8fafc; font-family: 'Inter', sans-serif; }
    
    h1, h2, h3 { color: #fff; font-weight: 800; letter-spacing: -0.5px; }
    h1 { background: linear-gradient(90deg, #60A5FA, #A78BFA); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
    
    /* Kort-design (Session) */
    .session-card {
        background: #1e293b; border: 1px solid #334155; border-radius: 12px; 
        padding: 25px; margin-bottom: 25px; box-shadow: 0 4px 6px rgba(0,0,0,0.3);
    }
    
    .drill-header {
        display: flex; justify-content: space-between; align-items: center;
        border-bottom: 1px solid #475569; padding-bottom: 10px; margin-bottom: 15px;
    }
    
    .coach-box {
        background: rgba(16, 185, 129, 0.1); border-left: 4px solid #10B981;
        padding: 15px; margin-top: 15px; border-radius: 0 8px 8px 0;
    }

    /* Vecko-kort (Block & Fys) */
    .week-card {
        background: #1e293b; border-left: 5px solid #60A5FA;
        padding: 20px; margin-bottom: 15px; border-radius: 0 10px 10px 0;
    }
    .phase-badge { background: #334155; color: #94A3B8; padding: 2px 8px; border-radius: 4px; font-size: 0.7em; text-transform: uppercase; }

    /* Knappar */
    .stButton>button { 
        background: linear-gradient(90deg, #2563EB, #4F46E5); color: white; border: none; font-weight: bold; 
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
if 'generated_long_block' not in st.session_state: st.session_state['generated_long_block'] = None
if 'generated_phys_plan' not in st.session_state: st.session_state['generated_phys_plan'] = None
if 'detailed_session' not in st.session_state: st.session_state['detailed_session'] = None

# --- 3. AI-LOGIK ---

# --- A. DETALJERAD SESSION (90 MIN) - FRÅN v5.4 ---
def generate_detailed_session(topic):
    topic = topic.lower()
    vid_base = "https://www.youtube.com/results?search_query=handball+"
    
    if "kant" in topic:
        theme = "Kantskott & Vinkel"
        w_t="MV-uppvärmning"; w_d="1. Löpning 5 min.\n2. Axelrotationer.\n3. Skott utan hopp."; w_c="Värm målvakten."
        m_t="Teknik: Inhopp & Landning"; m_d="**Steg 1:** Utan boll. Satsa utåt, hoppa inåt.\n**Steg 2:** Med pass. Fånga i luften.\n**Steg 3:** Med passiv försvarare."; m_c="• Satsa utåt.\n• Hög arm."; m_v="wing+technique"
        g_t="Övergångsspel"; g_d="4 mot 3. Mål från kant = 3p."; g_c="Tvinga fram kantlägen."
    elif "försvar" in topic:
        theme = "Försvar: Stöt & Säkring"
        w_t="Kamp"; w_d="1. Följa John (försvarsställning).\n2. Brottning på knä."; w_c="Låg tyngdpunkt."
        m_t="2 mot 2 Samarbete"; m_d="**Steg 1:** Stöt, lås, backa.\n**Steg 2:** Överlämning vid växel.\n**Steg 3:** Full kontakt 2v2."; m_c="• Kommunikation!\n• Träffa bröstet."; m_v="defense+drills"
        g_t="Zonspel 6-0"; g_d="Matchspel. Försvar vinner vid 3 stopp."; g_c="Täta luckor."
    elif "kontring" in topic:
        theme = "Fas 1 & 2"
        w_t="Puls"; w_d="1. Passningar i hög fart.\n2. Sprint på signal."; w_c="Bollen får inte nudda golvet."
        m_t="Uppspel"; m_d="**Steg 1:** MV utkast.\n**Steg 2:** Båglöpning.\n**Steg 3:** Vändspel."; m_c="• Bredda direkt.\n• Titta upp."; m_v="fastbreak"
        g_t="Helplansspel"; g_d="Snabbt avkast vid mål."; g_c="Straffa byten."
    else:
        theme = f"Teknik ({topic.capitalize()})"
        w_t="Dynamisk"; w_d="Löpning & Rörlighet."; w_c="Fokus."
        m_t="Huvudövning"; m_d=f"Fokus på {topic}. Stegrad svårighet."; m_c="Noggrannhet."; m_v="training"
        g_t="Match"; g_d="Spel 6 mot 6."; g_c="Vinnarskalle."

    return {
        "theme": theme,
        "warmup": {"time": "00-15", "title": w_t, "desc": w_d, "coach": w_c, "vid": vid_base+"warmup"},
        "main": {"time": "15-45", "title": m_t, "desc": m_d, "coach": m_c, "vid": vid_base+m_v},
        "game": {"time": "45-75", "title": g_t, "desc": g_d, "coach": g_c, "vid": vid_base+"game"},
        "phys": {"time": "75-90", "title": "Bålstyrka", "desc": "Plankan, Rygglyft.", "coach": "Teknik.", "vid": vid_base+"core"}
    }

# --- B. FYS-PLANERING (FULL) - FRÅN v5.3 ---
def generate_detailed_phys_plan(category, focus, weeks):
    plan = []; vid_url = "https://www.youtube.com/results?search_query="
    p1_len = int(weeks * 0.33); p2_len = int(weeks * 0.33); p3_len = weeks - p1_len - p2_len
    content = {}
    
    if category == "Traditionellt Gym":
        if focus == "Maxstyrka":
            content = {
                "P1": {"ph": "Hypertrofi", "w": "4x10 Knäböj, 4x10 Bänkpress", "d": "Volym", "v": "squat"},
                "P2": {"ph": "Maxstyrka", "w": "5x3 Tung Knäböj, 5x3 Marklyft", "d": "Tungt", "v": "deadlift"},
                "P3": {"ph": "Power", "w": "6x3 Frivändning, 4x4 Jump Squats", "d": "Explosivt", "v": "clean"}
            }
        elif focus == "Bålstyrka/Prehab":
            content = {
                "P1": {"ph": "Stabilitet", "w": "3x45s Planka, 3x15 Deadbug", "d": "Kontroll", "v": "core"},
                "P2": {"ph": "Antirotation", "w": "3x10 Pallof Press, 3x10 Draken", "d": "Styrka", "v": "pallof"},
                "P3": {"ph": "Dynamisk", "w": "Medicinbollskast, Benlyft", "d": "Kraft", "v": "medball"}
            }
    elif category == "Handbollsfys":
        if focus == "Snabbhet & Fotarbete":
            content = {
                "P1": {"ph": "Frekvens", "w": "Stege, Hopprep", "d": "Snabba fötter", "v": "ladder"},
                "P2": {"ph": "Riktning", "w": "Zig-zag bana, 5-10-5", "d": "Vändningar", "v": "agility"},
                "P3": {"ph": "Sprint", "w": "Start på signal, 20m sprint", "d": "Reaktion", "v": "sprint"}
            }
        elif focus == "Uthållighet (Intervaller)":
            content = {
                "P1": {"ph": "Grund", "w": "15-15 Intervaller (10 min)", "d": "Motor", "v": "intervals"},
                "P2": {"ph": "Mjölksyra", "w": "40-20 Intervaller (8 min)", "d": "Tålighet", "v": "fitness"},
                "P3": {"ph": "Matchlikt", "w": "Yo-Yo Test / Bana", "d": "Puls", "v": "yoyo"}
            }
    
    # Fallback
    if not content: content = {"P1": {"ph":"Bas","w":"Grund","d":"Bas","v":"gym"}, "P2": {"ph":"Bygg","w":"Öka","d":"Mer","v":"gym"}, "P3": {"ph":"Topp","w":"Max","d":"Max","v":"gym"}}

    for w in range(1, weeks + 1):
        if w <= p1_len: d = content["P1"]
        elif w <= p1_len + p2_len: d = content["P2"]
        else: d = content["P3"]
        plan.append({"week": w, "phase": d['ph'], "workout": d['w'], "desc": d['d'], "vid": vid_url + d['v']})
    return plan

# --- C. BLOCK-PLANERING (FULL 8-12v) - FRÅN v5.3 ---
def generate_long_term_block(category, sub_focus, duration_weeks):
    plan = []; vid_url = "https://www.youtube.com/results?search_query=handball+"
    p1_len = int(duration_weeks * 0.33); p2_len = int(duration_weeks * 0.33); p3_len = duration_weeks - p1_len - p2_len
    content = {}
    
    if category == "Anfall":
        if "Växlar" in sub_focus:
            content = {
                "P1": {"f": "Timing", "d": "Växel utan försvar", "t": "Nöt fotarbete.", "c": "Attackera luckan."},
                "P2": {"f": "Beslut", "d": "3 mot 2 Övertal", "t": "Pass eller skott?", "c": "Läs försvaret."},
                "P3": {"f": "Match", "d": "6 mot 6 med växelstart", "t": "Fullt spel.", "c": "Gå på mål."}
            }
        elif "Skytte" in sub_focus:
            content = {
                "P1": {"f": "Teknik", "d": "Väggskott", "t": "Armföring.", "c": "Hög armbåge."},
                "P2": {"f": "Press", "d": "Skott med knuff", "t": "Balans.", "c": "Fokus på mål."},
                "P3": {"f": "Avslut", "d": "Spel till avslut", "t": "Välj hörn.", "c": "Lura MV."}
            }
    elif category == "Försvar":
        if "Samarbete" in sub_focus:
            content = {
                "P1": {"f": "Position", "d": "Gummiband i par", "t": "Sida-i-sida.", "c": "Prata!"},
                "P2": {"f": "Överlämning", "d": "2 mot 2 med M6", "t": "Växlingar.", "c": "Tydlighet."},
                "P3": {"f": "Kollektiv", "d": "Zonspel 6-0", "t": "Täta luckor.", "c": "Vinn duellen."}
            }
        elif "Aggressivitet" in sub_focus:
            content = {
                "P1": {"f": "Stöt", "d": "1 mot 1 korridor", "t": "Vinn man-mot-man.", "c": "Träffa bröstet."},
                "P2": {"f": "Låsning", "d": "3 mot 3 Stöt", "t": "Lås bollen.", "c": "Våga kliva."},
                "P3": {"f": "Offensiv", "d": "5-1 Försvar", "t": "Stör spelet.", "c": "Stressa dem."}
            }
    elif category == "Målvakt":
        content = {
            "P1": {"f": "Grund", "d": "Positionscirkel", "t": "Hitta vinklar.", "c": "Små steg."},
            "P2": {"f": "Explosiv", "d": "Utfall & Reaktion", "t": "Snabba fötter.", "c": "Attackera boll."},
            "P3": {"f": "Samarbete", "d": "Skott med block", "t": "Läs skytten.", "c": "Lita på blocket."}
        }

    # Fallback
    if not content: content = {"P1":{"f":"Grund","d":"Bas","t":"Info","c":"Tips"},"P2":{"f":"Utv","d":"Mer","t":"Info","c":"Tips"},"P3":{"f":"Match","d":"Spel","t":"Info","c":"Tips"}}

    for w in range(1, duration_weeks + 1):
        if w <= p1_len: d = content["P1"]
        elif w <= p1_len + p2_len: d = content["P2"]
        else: d = content["P3"]
        plan.append({"week": w, "phase": d['f'], "focus": d['f'], "drill": d['d'], "desc": d['t'], "coach": d['c'], "vid": vid_url + d['d'].replace(" ", "+")})
        
    return plan

# --- 4. HUVUDAPPLIKATIONEN ---
def main_app():
    
    # --- SPELARE ---
    if st.session_state['role'] == "Player":
        st.sidebar.title("🏃 Spelar-zon")
        if st.sidebar.button("Logga ut"): st.session_state['logged_in']=False; st.rerun()
        st.title("Min Träning")
        
        t1, t2 = st.tabs(["🏋️ Fysprogram", "🧱 Blockträning"])
        
        with t1:
            if st.session_state['generated_phys_plan']:
                for item in st.session_state['generated_phys_plan']:
                    with st.container():
                        st.markdown(f"<div class='week-card'><b>V.{item['week']} ({item['phase']})</b><br>{item['workout']}<br><a href='{item['vid']}' target='_blank'>Se Video</a></div>", unsafe_allow_html=True)
            else: st.info("Inget fysprogram.")

        with t2:
            if st.session_state['generated_long_block']:
                for item in st.session_state['generated_long_block']:
                    with st.container():
                        st.markdown(f"<div class='week-card'><b>V.{item['week']} - {item['drill']}</b><br>{item['desc']}<br><a href='{item['vid']}' target='_blank'>Video</a></div>", unsafe_allow_html=True)
            else: st.info("Ingen blockträning.")
        return

    # --- COACH ---
    with st.sidebar:
        st.markdown("## 🧠 Coach Admin")
        menu = st.radio("VERKTYG", [
            "🏠 Dashboard", 
            "📡 AI Session Architect (90 min)", 
            "🧱 AI Block-planering (8-12v)", 
            "🏋️ AI Fys-planering", 
            "👥 Trupp"
        ])
        st.divider()
        if st.button("LOGGA UT"): st.session_state['logged_in'] = False; st.rerun()

    if menu == "🏠 Dashboard":
        st.title("Coach Dashboard"); c1,c2,c3 = st.columns(3); c1.metric("Trupp","18"); c2.metric("Närvaro","88%"); c3.metric("Fas","Match")

    # --- SESSION ARCHITECT (DETALJERAD v5.4) ---
    elif menu == "📡 AI Session Architect (90 min)":
        st.title("AI Session Architect (Deep Dive)")
        st.markdown("Skapa ett komplett 90-minuters pass.")
        focus = st.text_input("Vad vill du träna?", "Kantskott")
        
        if st.button("Generera Detaljpass", type="primary"):
            st.session_state['detailed_session'] = generate_detailed_session(focus)
            
        if st.session_state['detailed_session']:
            s = st.session_state['detailed_session']
            st.markdown(f"### Tema: {s['theme']}")
            
            # Visa korten
            for part in ['warmup', 'main', 'game', 'phys']:
                data = s[part]
                with st.container():
                    st.markdown(f"""
                    <div class="session-card">
                        <div class="drill-header"><h3 style="margin:0;">{data['time']} | {data['title']}</h3></div>
                        <div style="white-space: pre-wrap;">{data['desc']}</div>
                        <div class="coach-box"><b>📢 COACH:</b><br>{data['coach']}</div>
                        <br><a href="{data['vid']}" target="_blank">▶️ Se Video</a>
                    </div>""", unsafe_allow_html=True)

    # --- BLOCK PLANERING (FULL v5.3) ---
    elif menu == "🧱 AI Block-planering (8-12v)":
        st.title("🧱 Periodiserad Block-Planering")
        c1, c2, c3 = st.columns(3)
        cat = c1.selectbox("Kategori", ["Anfall", "Försvar", "Målvakt"])
        
        sub_opts = []
        if cat == "Anfall": sub_opts = ["Kombinationer (Växlar)", "Skyttekraft"]
        elif cat == "Försvar": sub_opts = ["Samarbete (Sida-i-sida)", "Aggressivitet (Stöt)"]
        elif cat == "Målvakt": sub_opts = ["Allmän Målvaktsträning"]
        
        sub = c2.selectbox("Fokus", sub_opts)
        weeks = c3.slider("Veckor", 4, 16, 8)
        
        if st.button("Generera Utvecklingsplan"):
            st.session_state['generated_long_block'] = generate_long_term_block(cat, sub, weeks)
            st.success("Plan skapad och delad!")
            
        if st.session_state['generated_long_block']:
            for item in st.session_state['generated_long_block']:
                with st.container():
                    st.markdown(f"<div class='week-card'><b>V.{item['week']} ({item['phase']})</b><br>{item['drill']}<br><i>{item['desc']}</i></div>", unsafe_allow_html=True)

    # --- FYS PLANERING (FULL v5.3) ---
    elif menu == "🏋️ AI Fys-planering":
        st.title("🏋️ Periodiserad Fys-Planering")
        c1, c2, c3 = st.columns(3)
        cat = c1.selectbox("Typ", ["Traditionellt Gym", "Handbollsfys"])
        
        sub_opts = []
        if cat == "Traditionellt Gym": sub_opts = ["Maxstyrka", "Bålstyrka/Prehab"]
        else: sub_opts = ["Snabbhet & Fotarbete", "Uthållighet (Intervaller)"]
        
        foc = c2.selectbox("Fokus", sub_opts)
        weeks = c3.slider("Längd", 4, 16, 8)
        
        if st.button("Generera Fysplan"):
            st.session_state['generated_phys_plan'] = generate_detailed_phys_plan(cat, foc, weeks)
            st.success("Plan skapad och delad!")
            
        if st.session_state['generated_phys_plan']:
             for item in st.session_state['generated_phys_plan']: 
                 st.markdown(f"<div class='week-card'><b>V.{item['week']} ({item['phase']})</b><br>{item['workout']}<br><i>{item['desc']}</i></div>", unsafe_allow_html=True)

    # --- TRUPP ---
    elif menu == "👥 Trupp":
        st.title("Trupp"); st.dataframe(pd.DataFrame([{"Namn":"A","Pos":"V6"}]), use_container_width=True)

# --- 5. LOGIN ---
def login_screen():
    st.markdown("<div class='login-box'><h1>HANDBALL PRO v5.5</h1>", unsafe_allow_html=True)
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
