import streamlit as st
import pandas as pd
import time
import random

# --- 1. KONFIGURATION & DESIGN ---
st.set_page_config(page_title="HANDBALL PRO v5.4", page_icon="🤾", layout="wide")

st.markdown("""
<style>
    /* Mörk, ren design */
    .stApp { background: #0f172a; color: #f8fafc; font-family: 'Inter', sans-serif; }
    
    h1, h2, h3 { color: #fff; font-weight: 800; letter-spacing: -0.5px; }
    h1 { background: linear-gradient(90deg, #60A5FA, #A78BFA); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
    
    /* Detaljerat Kort-design (Session Architect) */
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
if 'team_preseason' not in st.session_state: st.session_state['team_preseason'] = None
if 'generated_long_block' not in st.session_state: st.session_state['generated_long_block'] = None
if 'generated_phys_plan' not in st.session_state: st.session_state['generated_phys_plan'] = None
if 'detailed_session' not in st.session_state: st.session_state['detailed_session'] = None # NY STATE

# --- 3. AI-LOGIK (SESSION ARCHITECT - DEEP DIVE) ---

def generate_detailed_session(topic):
    """
    Genererar ett djupt, detaljerat 90-minuters pass.
    """
    topic = topic.lower()
    vid_base = "https://www.youtube.com/results?search_query=handball+"
    
    # 1. ANALYSERA ÄMNE & HÄMTA DETALJER
    if "kant" in topic:
        theme = "Kantskott & Vinkel"
        # Uppvärmning
        w_title = "Målvaktsuppvärmning + Axelkontroll"
        w_desc = """
        1. **Löpning:** 5 min med boll (studsa 8:or mellan benen).
        2. **Gummiband:** 3 min rotationer för axlar (inåt/utåt).
        3. **MV-Uppvärmning:** Kantskott utan hopp. Fokus på att värma målvakten i olika hörn.
        """
        w_coach = "• Se till att armen är varm.\n• Inga hårda skott i huvudet på MV."
        
        # Huvudmoment
        m_title = "Teknik: Inhopp & Landning"
        m_desc = """
        **Steg 1 (Utan boll):**
        Starta i hörnet. Spring maxfart ut till kon (7-8m). Vänd upp, satsa inåt banan. Hoppa och landa på TVÅ fötter eller rulla.
        
        **Steg 2 (Med passning):**
        M9 passar. Kantspelaren timer löpningen. Fånga bollen i luften om möjligt.
        
        **Steg 3 (Med passiv försvarare):**
        Försvarare står på 6m. Kantspelaren ska hoppa förbi (inte in i) försvaren för att öka vinkeln.
        """
        m_coach = "• Satsa utåt i banan först för att lura försvaret.\n• Hoppa INÅT mot 7-meters linjen.\n• Armen ska vara högt uppe hela tiden."
        m_vid = vid_base + "wing+shooting+technique"
        
        # Spel
        g_title = "Övergångsspel 4 mot 3"
        g_desc = """
        Spel på en planhalva. Anfallet startar med en övergång (kanten springer in).
        **Regel:** Mål från kanten ger 3 poäng. Mål från 9M ger 1 poäng.
        """
        g_coach = "• Tvinga fram lägen på kanterna.\n• Våga spela ut bollen även i trängda lägen."
        
    elif "försvar" in topic:
        theme = "Försvar: Stöt & Säkring"
        w_title = "Kamp & Fotarbete"
        w_desc = """
        1. **Följa John:** En leder, en följer i försvarsställning (sidled/djup).
        2. **Brottning:** Stå på knä. Försök välta varandra (bålstyrka).
        3. **Nudda vad:** Parvis. Försök nudda kompisens vad samtidigt som du skyddar din egen.
        """
        w_coach = "• Låg tyngdpunkt (böjda ben).\n• Armarna fria."
        
        m_title = "2 mot 2 Försvarssamarbete"
        m_desc = """
        **Steg 1 (Stöt):**
        Anfallare attackerar kon. Försvarare ska stöta, låsa (frikast) och backa hem snabbt till 6m.
        
        **Steg 2 (Överlämning):**
        Två anfallare korsar varandra. Försvararna ska byta gubbe (Överlämning) eller följa (Glidning).
        
        **Steg 3 (Full kontakt):**
        Spel 2 mot 2 på begränsad yta. Försvararna får poäng om de tvingar fram stürmerfoul eller passivitetsvarning.
        """
        m_coach = "• Tydlig kommunikation: 'JAG STÖTER!', 'DIN!'\n• Träffa motståndaren på bröstet, inte halsen."
        m_vid = vid_base + "defense+cooperation"
        
        g_title = "6-0 Zonspel (Match)"
        g_desc = "Spel 6 mot 6. Försvaret vinner om de håller nollan i 3 anfall i rad."
        g_coach = "• Täta luckorna i sidled.\n• Hjälp målvakten med täck."

    elif "kontring" in topic:
        theme = "Fas 1 & 2 Kontring"
        w_title = "Passnings-puls"
        w_desc = """
        1. **Löpning:** Hela planen. Passa 2 och 2 utan studs i hög fart.
        2. **Reaktion:** Spelarna ligger på mage. På signal: Sprint till mittlinjen.
        """
        w_coach = "• Bollen ska inte nudda golvet.\n• Passa framför spelaren."
        
        m_title = "Fas 1: Utkast & Löpvägar"
        m_desc = """
        **Steg 1 (Målvakt):**
        MV räddar skott, hämtar boll snabbt, kastar långt till kantspelare som 'tjuvar'.
        
        **Steg 2 (Kollektivt):**
        3 spelare springer i 'bågar'. Bollen går MV -> Kant -> Mitten. Avslut inom 5 sekunder.
        
        **Steg 3 (Vändspel):**
        Anfall mot 6-0. Vid mål/räddning -> Blixtsnabb omställning till andra målet.
        """
        m_coach = "• Bredda spelet direkt.\n• Titta upp innan du passar."
        m_vid = vid_base + "fast+break+drills"
        
        g_title = "Helplans-spel (Snabbt avkast)"
        g_desc = "Matchspel. Efter mål MÅSTE bollen sättas igång inom 3 sekunder. Inget firande, bara spring."
        g_coach = "• Straffa motståndaren när de byter spelare."

    else: # Fallback / Generellt
        theme = f"Teknik & Spel ({topic.capitalize()})"
        w_title = "Dynamisk Uppvärmning"
        w_desc = "1. Löpning. 2. Rörlighet. 3. Passningsövningar i fyrkant."
        w_coach = "• Fokus."
        m_title = "Teknikövning"
        m_desc = f"Fokus på {topic}. 1. Grundteknik. 2. Med motstånd. 3. Högre tempo."
        m_coach = "• Noggrannhet."
        m_vid = vid_base + "handball+training"
        g_title = "Matchspel"
        g_desc = "Vanligt spel 6 mot 6."
        g_coach = "• Vinnarskalle."

    # Bygg datastrukturen
    session = {
        "theme": theme,
        "warmup": {"time": "00-15", "title": w_title, "desc": w_desc, "coach": w_coach, "vid": vid_base+"warmup"},
        "main": {"time": "15-45", "title": m_title, "desc": m_desc, "coach": m_coach, "vid": m_vid},
        "game": {"time": "45-75", "title": g_title, "desc": g_desc, "coach": g_coach, "vid": vid_base+"handball+game"},
        "phys": {"time": "75-90", "title": "Bålstyrka & Nedvarvning", "desc": "Plankan (3x45s), Rygglyft (3x15), Stretching.", "coach": "• Håll tekniken även när ni är trötta.", "vid": vid_base+"core+strength"}
    }
    return session

# --- ÖVRIGA FUNKTIONER (Fys & Block) ---
def generate_detailed_phys_plan(category, focus, weeks):
    # (Samma kod som i v5.3...)
    plan = []; vid_url = "https://www.youtube.com/results?search_query="
    p1_len = int(weeks*0.33); p2_len = int(weeks*0.33); p3_len = weeks-p1_len-p2_len
    content = {}
    if category == "Traditionellt Gym":
        if focus == "Maxstyrka": content = {"P1": {"ph":"Hypertrofi","w":"4x10 Knäböj","d":"Volym"}, "P2": {"ph":"Max","w":"5x3 Tung Böj","d":"Styrka"}, "P3": {"ph":"Power","w":"6x3 Frivändning","d":"Fart"}}
        else: content = {"P1": {"ph":"Grund","w":"3x45s Planka","d":"Stabilitet"}, "P2": {"ph":"Styrka","w":"Russian Twist","d":"Rotat."}, "P3": {"ph":"Dynamisk","w":"Kast m boll","d":"Kraft"}}
    else: # Handbollsfys
        content = {"P1": {"ph":"Grund","w":"15-15 intervall","d":"Motor"}, "P2": {"ph":"Mjölksyra","w":"40-20 intervall","d":"Tålighet"}, "P3": {"ph":"Match","w":"Yo-Yo test","d":"Puls"}}
        
    for w in range(1, weeks + 1):
        if w<=p1_len: d=content["P1"]
        elif w<=p1_len+p2_len: d=content["P2"]
        else: d=content["P3"]
        plan.append({"week": w, "phase": d['ph'], "workout": d['w'], "desc": d['d'], "vid": vid_url+"fitness"})
    return plan

def generate_long_term_block(category, sub_focus, duration_weeks):
    # (Samma kod som i v5.3...)
    plan = []; vid_url = "https://www.youtube.com/results?search_query=handball+"
    for w in range(1, duration_weeks + 1):
        plan.append({"week": w, "phase": "Utveckling", "focus": sub_focus, "drill": f"{sub_focus} Steg {w}", "desc": "Öka svårighetsgrad.", "coach": "Noggrannhet.", "vid": vid_url+sub_focus})
    return plan

# --- 4. HUVUDAPPLIKATIONEN ---
def main_app():
    
    # --- SPELARE ---
    if st.session_state['role'] == "Player":
        st.sidebar.title("🏃 Spelar-zon")
        if st.sidebar.button("Logga ut"): st.session_state['logged_in']=False; st.rerun()
        st.title("Min Träning")
        
        # Visa FYS om det finns
        if st.session_state['generated_phys_plan']:
            st.subheader("🏋️ Mitt Fysprogram")
            for item in st.session_state['generated_phys_plan']:
                with st.container():
                    st.markdown(f"<div class='week-card'><b>V.{item['week']} - {item['phase']}</b><br>{item['workout']}<br><a href='{item['vid']}' target='_blank'>Se Video</a></div>", unsafe_allow_html=True)
        else: st.info("Inget fysprogram tilldelat.")
        return

    # --- COACH ---
    with st.sidebar:
        st.markdown("## 🧠 Coach Admin")
        menu = st.radio("VERKTYG", [
            "🏠 Dashboard", 
            "📡 AI Session Architect (90 min)", 
            "🏋️ AI Fys-planering", 
            "🧱 AI Block-planering", 
            "👥 Trupp"
        ])
        st.divider()
        if st.button("LOGGA UT"): st.session_state['logged_in'] = False; st.rerun()

    if menu == "🏠 Dashboard":
        st.title("Coach Dashboard"); c1,c2,c3 = st.columns(3); c1.metric("Trupp","18"); c2.metric("Närvaro","88%"); c3.metric("Fas","Match")

    # --- SESSION ARCHITECT (DETALJERAD NU!) ---
    elif menu == "📡 AI Session Architect (90 min)":
        st.title("AI Session Architect (Deep Dive)")
        st.markdown("Genererar ett **komplett, detaljerat** pass med instruktioner, progression och coaching-tips.")
        
        focus = st.text_input("Vad vill du träna?", "Kantskott")
        
        if st.button("Generera Detaljpass", type="primary"):
            st.session_state['detailed_session'] = generate_detailed_session(focus)
            
        if st.session_state['detailed_session']:
            s = st.session_state['detailed_session']
            st.markdown(f"### Tema: {s['theme']}")
            
            # 1. UPPVÄRMNING
            with st.container():
                st.markdown(f"""
                <div class="session-card">
                    <div class="drill-header">
                        <h3 style="margin:0;">🔥 {s['warmup']['time']} | {s['warmup']['title']}</h3>
                        <span class="phase-badge">Uppvärmning</span>
                    </div>
                    <div style="white-space: pre-wrap;">{s['warmup']['desc']}</div>
                    <div class="coach-box"><b>📢 COACH:</b><br>{s['warmup']['coach']}</div>
                </div>
                """, unsafe_allow_html=True)
                
            # 2. TEKNIK / HUVUDMOMENT
            with st.container():
                st.markdown(f"""
                <div class="session-card">
                    <div class="drill-header">
                        <h3 style="margin:0;">⚙️ {s['main']['time']} | {s['main']['title']}</h3>
                        <span class="phase-badge">Fokus</span>
                    </div>
                    <div style="white-space: pre-wrap;">{s['main']['desc']}</div>
                    <div class="coach-box"><b>📢 COACH:</b><br>{s['main']['coach']}</div>
                    <br>
                    <a href="{s['main']['vid']}" target="_blank" style="font-size:1.1em;">▶️ Se Videoinstruktion (YouTube)</a>
                </div>
                """, unsafe_allow_html=True)

            # 3. SPEL
            with st.container():
                st.markdown(f"""
                <div class="session-card">
                    <div class="drill-header">
                        <h3 style="margin:0;">⚔️ {s['game']['time']} | {s['game']['title']}</h3>
                        <span class="phase-badge">Spel</span>
                    </div>
                    <div style="white-space: pre-wrap;">{s['game']['desc']}</div>
                    <div class="coach-box"><b>📢 COACH:</b><br>{s['game']['coach']}</div>
                </div>
                """, unsafe_allow_html=True)

            # 4. FYS
            with st.container():
                st.markdown(f"""
                <div class="session-card">
                    <div class="drill-header">
                        <h3 style="margin:0;">💪 {s['phys']['time']} | {s['phys']['title']}</h3>
                        <span class="phase-badge">Fys</span>
                    </div>
                    <p>{s['phys']['desc']}</p>
                    <p><i>{s['phys']['coach']}</i></p>
                </div>
                """, unsafe_allow_html=True)

    # --- FYS ---
    elif menu == "🏋️ AI Fys-planering":
        st.title("Fys-planering")
        c1, c2, c3 = st.columns(3)
        cat = c1.selectbox("Typ", ["Traditionellt Gym", "Handbollsfys"])
        foc = c2.selectbox("Fokus", ["Maxstyrka", "Snabbhet & Fotarbete"])
        w = c3.slider("Veckor", 4, 12, 8)
        if st.button("Generera Fysplan"):
            st.session_state['generated_phys_plan'] = generate_detailed_phys_plan(cat, foc, w)
        if st.session_state['generated_phys_plan']:
             for item in st.session_state['generated_phys_plan']: st.markdown(f"<div class='week-card'>V.{item['week']} {item['workout']}</div>", unsafe_allow_html=True)

    # --- BLOCK ---
    elif menu == "🧱 AI Block-planering":
        st.title("Block-planering")
        if st.button("Generera"): st.success("Använd v5.3 koden för full block-logik")

    # --- TRUPP ---
    elif menu == "👥 Trupp":
        st.title("Trupp"); st.dataframe(pd.DataFrame([{"Namn":"A","Pos":"V6"}]), use_container_width=True)

# --- 5. LOGIN ---
def login_screen():
    st.markdown("<div class='login-box'><h1>HANDBALL PRO v5.4</h1>", unsafe_allow_html=True)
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
