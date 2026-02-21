import random
import streamlit as st

# -----------------------------
# Game Classes (same logic, UI-friendly)
# -----------------------------
class Hero:
    def __init__(self, name: str):
        self.name = name
        self.max_health = 100
        self.health = 100
        self.max_energy = 50
        self.energy = 50
        self.is_alive = True

    def take_damage(self, amount: int):
        self.health -= amount
        if self.health <= 0:
            self.health = 0
            self.is_alive = False

    def quick_attack(self, target):
        # 90% hit chance (miss only on 1)
        random_num = random.randint(1, 10)
        if random_num != 1:
            target.take_damage(10)
            return True, 10, "Quick Attack hit!"
        return False, 0, "Quick Attack missed!"

    def power_strike(self, target):
        # 70% hit chance (miss on 1,2,3)
        random_num = random.randint(1, 10)
        if random_num not in (1, 2, 3):
            target.take_damage(35)
            return True, 35, "Power Strike landed!"
        return False, 0, "Power Strike missed!"

    def meditate(self):
        self.energy += 15
        if self.energy > self.max_energy:
            self.energy = self.max_energy
        return 15, "Meditate: Energy restored!"


class Monster:
    def __init__(self, m_type: str, health: int, strength: int):
        self.m_type = m_type
        self.max_health = health
        self.health = health
        self.strength = strength
        self.is_alive = True

    def take_damage(self, amount: int):
        self.health -= amount
        if self.health <= 0:
            self.health = 0
            self.is_alive = False

    def attack(self, target_hero):
        target_hero.take_damage(self.strength)
        return self.strength, f"{self.m_type} attacked for {self.strength} damage!"

    def last_minute_attack(self, target_hero):
        # If below 50 health, can do double damage (your original idea)
        if self.health < 50 and self.is_alive:
            dmg = self.strength * 2
            target_hero.take_damage(dmg)
            return dmg, f"{self.m_type} is ENRAGED! Last-minute attack for {dmg} damage!"
        return 0, ""


# -----------------------------
# Session Helpers
# -----------------------------
def add_log(msg: str):
    st.session_state.log.insert(0, msg)

def reset_game(hero_name: str, monster_type: str, monster_health: int, monster_strength: int):
    st.session_state.hero = Hero(hero_name)
    st.session_state.monster = Monster(monster_type, monster_health, monster_strength)
    st.session_state.log = []
    st.session_state.turn = 1
    add_log("⚔️ The battle begins!")


# -----------------------------
# Streamlit App
# -----------------------------
st.set_page_config(page_title="Hero vs Monster", page_icon="⚔️", layout="centered")

st.title("⚔️ Hero vs Monster")
st.caption("A turn-based battle game with a clean UI, battle log, and replayability.")

# Initialize session state once
if "hero" not in st.session_state:
    st.session_state.hero = None
if "monster" not in st.session_state:
    st.session_state.monster = None
if "log" not in st.session_state:
    st.session_state.log = []
if "turn" not in st.session_state:
    st.session_state.turn = 1

# Sidebar: Setup
with st.sidebar:
    st.header("🎮 Game Setup")

    hero_name = st.text_input("Hero name", value="Ironman")
    monster_type = st.text_input("Monster type", value="Dragon")

    colA, colB = st.columns(2)
    with colA:
        monster_health = st.number_input("Monster health", min_value=50, max_value=500, value=130, step=10)
    with colB:
        monster_strength = st.number_input("Monster strength", min_value=5, max_value=100, value=40, step=5)

    st.divider()
    if st.button("🆕 Start / Restart Game", use_container_width=True):
        reset_game(hero_name, monster_type, int(monster_health), int(monster_strength))

# If no game started yet
if st.session_state.hero is None or st.session_state.monster is None:
    st.info("Click **Start / Restart Game** in the sidebar to begin.")
    st.stop()

hero = st.session_state.hero
monster = st.session_state.monster

# Top status panels
st.subheader(f"Turn {st.session_state.turn}")

left, right = st.columns(2)

with left:
    st.markdown(f"### 🦸 {hero.name}")
    st.progress(hero.health / hero.max_health)
    st.write(f"**Health:** {hero.health}/{hero.max_health}")
    st.progress(hero.energy / hero.max_energy)
    st.write(f"**Energy:** {hero.energy}/{hero.max_energy}")

with right:
    st.markdown(f"### 🐲 {monster.m_type}")
    st.progress(monster.health / monster.max_health)
    st.write(f"**Health:** {monster.health}/{monster.max_health}")
    st.write(f"**Strength:** {monster.strength}")

st.divider()

# End game states
if not hero.is_alive or not monster.is_alive:
    if hero.is_alive:
        st.success(f"🏆 {hero.name} wins! The {monster.m_type} has been defeated.")
    else:
        st.error(f"💀 {monster.m_type} wins! {hero.name} has fallen.")
    st.subheader("📜 Battle Log")
    for entry in st.session_state.log[:25]:
        st.write(entry)
    st.stop()

# Actions
st.markdown("## Choose your action")

c1, c2, c3 = st.columns(3)

def end_turn_and_monster_attacks():
    # Monster may do enraged last-minute attack
    enraged_dmg, enraged_msg = monster.last_minute_attack(hero)
    if enraged_msg:
        add_log(f"🔥 {enraged_msg}")

    if hero.is_alive and monster.is_alive:
        dmg, msg = monster.attack(hero)
        add_log(f"🐲 {msg}")

    st.session_state.turn += 1

with c1:
    if st.button("⚡ Quick Attack (10 dmg)", use_container_width=True):
        hit, dmg, msg = hero.quick_attack(monster)
        add_log(f"🦸 {msg}" + (f" (-{dmg} to {monster.m_type})" if hit else ""))
        end_turn_and_monster_attacks()

with c2:
    if st.button("💥 Power Strike (35 dmg)", use_container_width=True):
        hit, dmg, msg = hero.power_strike(monster)
        add_log(f"🦸 {msg}" + (f" (-{dmg} to {monster.m_type})" if hit else ""))
        end_turn_and_monster_attacks()

with c3:
    if st.button("🧘 Meditate (+15 energy)", use_container_width=True):
        amount, msg = hero.meditate()
        add_log(f"🦸 {msg} (+{amount} energy)")
        end_turn_and_monster_attacks()

st.divider()

# Battle log
st.subheader("📜 Battle Log (latest first)")
if len(st.session_state.log) == 0:
    st.write("No moves yet.")
else:
    for entry in st.session_state.log[:20]:
        st.write(entry)

# Small UX extras
with st.expander("ℹ️ How the chances work"):
    st.write("- **Quick Attack:** 90% hit chance (miss only if random number is 1)")
    st.write("- **Power Strike:** 70% hit chance (miss if random number is 1, 2, or 3)")
    st.write("- **Monster Enrage:** if monster health drops below 50, it can do a **double damage** attack before its normal attack.")
