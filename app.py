import streamlit as st
import random

#theme and ui set up, green colour for futuristic tech, can be changed to blue
def apply_mech_theme():
    st.markdown("""
        <style>
        .stApp {
            background-color: #0e1117;
            background-image: radial-gradient(#1a1d23 2px, transparent 2px);
            background-size: 30px 30px;
            background-attachment: fixed;
            padding-top: 80px; 
        }
        .main-header {
            position: fixed; top: 0; left: 0; width: 100%; height: 80px;
            background-color: rgba(14, 17, 23, 0.85);
            backdrop-filter: blur(10px);
            border-bottom: 2px solid #00FF41;
            font-family: 'Courier New', monospace;
            color: #00FF41;
            text-shadow: 0 0 10px #00FF41;
            display: flex; align-items: center; justify-content: center;
            z-index: 9999;
        }
        header {visibility: hidden;}
        .log-box {
            background-color: rgba(0, 255, 65, 0.05);
            border: 1px solid #00FF41;
            padding: 10px;
            border-radius: 5px;
            font-family: 'Courier New', monospace;
        }
        </style>
    """, unsafe_allow_html=True)

apply_mech_theme()
st.markdown('<div class="main-header">INTO THE CORE: LIQUID METAL</div>', unsafe_allow_html=True)

#initilizing all stuff
if 'player_ap' not in st.session_state:
    st.session_state.player_ap = 5000
    st.session_state.enemy_ap = 5000
    st.session_state.player_heat = 0
    st.session_state.enemy_heat = 0
    st.session_state.weapon_charge = 0
    st.session_state.distance = random.randint(10, 100)
    st.session_state.battle_log = ["SYSTEM INITIALIZED... ENEMY MECH DETECTED."]

#GAME LOGIC FUNCTIONS
def resolve_turn(player_move):
    #ENEMY MOVE LOGIC
    if st.session_state.weapon_charge >= 100:
        enemy_actual = "ATTACK"  #forced to fire when fully charge to make the most
    elif st.session_state.enemy_heat >= 70:
        enemy_actual = "VENT"
    else:
        enemy_actual = random.choice(["ATTACK", "BRACE", "VENT", "ATTACK", "BRACE",])

    #blank to initilize outcome
    outcome = ""
    #player and enemy damage
    p_dmg, e_dmg = 0, 0

    #NINE TOTAL COMBAT OUTCOMES

    if player_move == "ATTACK":
        st.session_state.player_heat += 30
        if enemy_actual == "ATTACK":
            p_dmg, e_dmg = 800, 800
            st.session_state.enemy_heat += 30
            st.session_state.weapon_charge = 0 #charge reset on attack
            outcome = "HEAVY CLASH! Both mechs fire everything."
        elif enemy_actual == "BRACE":
            e_dmg = 150
            outcome = "Shields absorb it! Enemy takes 150 Chip Damage."
        elif enemy_actual == "VENT":
            e_dmg = 1500
            st.session_state.enemy_heat = 0
            outcome = "CRITICAL HIT! You caught them venting."

    elif player_move == "BRACE":
        if enemy_actual == "ATTACK":
            p_dmg = 150
            st.session_state.enemy_heat += 30
            st.session_state.weapon_charge = 0 #charge resets on attack
            outcome = "Shields hold! You block their barrage."
        elif enemy_actual == "BRACE":
            st.session_state.player_heat = max(0, st.session_state.player_heat - 10)
            st.session_state.enemy_heat = max(0, st.session_state.enemy_heat - 10)
            outcome = "STANDOFF. Both mechs cool down behind shields."
        elif enemy_actual == "VENT":
            st.session_state.enemy_ap = min(5000, st.session_state.enemy_ap + 300)
            st.session_state.enemy_heat = 0
            outcome = "Missed opportunity. Enemy restored 300 AP."

    elif player_move == "VENT":
        st.session_state.player_heat = 0
        if enemy_actual == "ATTACK":
            p_dmg = 1500
            st.session_state.enemy_heat += 30
            st.session_state.weapon_charge = 0 #charge resets on attack
            outcome = "CRITICAL HIT RECEIVED! They caught you venting."
        elif enemy_actual == "BRACE":
            st.session_state.player_ap = min(5000, st.session_state.player_ap + 300)
            outcome = "SAFE VENT. You restored 300 AP."
        elif enemy_actual == "VENT":
            st.session_state.player_ap = min(5000, st.session_state.player_ap + 300)
            st.session_state.enemy_ap = min(5000, st.session_state.enemy_ap + 300)
            st.session_state.enemy_heat = 0
            outcome = "MUTUAL RESET. Both restore 300 AP and reset Heat."



    #update state
    st.session_state.player_ap -= p_dmg
    st.session_state.enemy_ap -= e_dmg
    st.session_state.distance = random.randint(10, 100)
    
    #increase charge for next turn(unless they just fired)
    if enemy_actual != "ATTACK":
        st.session_state.weapon_charge = min(100, st.session_state.weapon_charge + 25)

    #overheat logic
    if st.session_state.player_heat >= 100:
        st.session_state.player_ap -= 500
        st.session_state.player_heat = 0
        outcome += " !! PLAYER OVERHEAT !!"
    
    if st.session_state.enemy_heat >= 100:
        st.session_state.enemy_ap -= 500
        st.session_state.enemy_heat = 0
        outcome += " !! ENEMY OVERHEAT !!"

    full_entry = f"TURN {len(st.session_state.battle_log)}: {outcome}"
    st.session_state.battle_log.insert(0, full_entry)


# FRONT END DASHBOARD

#check if the game is over
game_over = st.session_state.player_ap <= 0 or st.session_state.enemy_ap <= 0

with st.sidebar:
    st.header("📡 SENSOR ARRAY")
    st.metric("Distance", f"{st.session_state.distance}m")
    
    st.write(f"Enemy AP: {st.session_state.enemy_ap}")
    st.progress(max(0, st.session_state.enemy_ap) / 5000)
    
    st.write(f"Enemy Heat: {st.session_state.enemy_heat}%")
    st.progress(st.session_state.enemy_heat / 100)
    
    st.write(f"Weapon Charge: {st.session_state.weapon_charge}%")
    st.progress(st.session_state.weapon_charge / 100)

#main area for player status
st.subheader("🛡️ PLAYER HULL STATUS")
st.progress(max(0, st.session_state.player_ap) / 5000)
st.write(f"AP: {st.session_state.player_ap} / 5000 | HEAT: {st.session_state.player_heat}%")
st.progress(st.session_state.player_heat / 100)

st.divider()

# DUMMY PLACEHOLDER AI
st.subheader("🤖 ON-BOARD AI ANALYSIS")
if st.session_state.weapon_charge == 100:
    prediction = "WARNING: ENEMY WEAPON FULLY CHARGED. ATTACK 100% LIKELY."
    st.error(prediction)
elif st.session_state.enemy_heat >= 70:
    prediction = "CAUTION: ENEMY OVERHEATING. VENTING LIKELY."
    st.warning(prediction)
else:
    prediction = "ANALYZING SENSORS: Enemy intent unclear."
    st.info(prediction)

# cockpit buttons
st.subheader("🕹️ COCKPIT CONTROLS")
c1, c2, c3 = st.columns(3)
with c1:
    if st.button("🚀 ATTACK", use_container_width=True, disabled=game_over):
        resolve_turn("ATTACK")
        st.rerun()
with c2:
    if st.button("🛡️ BRACE", use_container_width=True, disabled=game_over):
        resolve_turn("BRACE")
        st.rerun()
with c3:
    if st.button("❄️ VENT", use_container_width=True, disabled=game_over):
        resolve_turn("VENT")
        st.rerun()



#battle log for player to see
st.subheader("📝 MISSION LOG")
log_text = "\n".join(st.session_state.battle_log[:5])
st.markdown(f'<div class="log-box">{log_text}</div>', unsafe_allow_html=True)

#win/loss states
if game_over:
    if st.session_state.player_ap <= 0:
        st.error("COCKPIT BREACHED. MISSION FAILED.")
    else:
        st.success("TARGET NEUTRALIZED. MISSION ACCOMPLISHED.")
    
    if st.button("REDEPLOY MECH"):
        for key in list(st.session_state.keys()): del st.session_state[key]
        st.rerun()