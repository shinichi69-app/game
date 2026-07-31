import random
import time

# ==========================================
# 1. ระบบธาตุ (Element System)
# ==========================================
class Element:
    FIRE = "Fire 🔥"
    WATER = "Water 💧"
    WIND = "Wind 🌪️"

    @staticmethod
    def get_multiplier(attacker_elem, defender_elem):
        if attacker_elem == defender_elem:
            return 1.0
        # ไฟ ชนะ ลม / ลม ชนะ น้ำ / น้ำ ชนะ ไฟ
        if (attacker_elem == Element.FIRE and defender_elem == Element.WIND) or            (attacker_elem == Element.WIND and defender_elem == Element.WATER) or            (attacker_elem == Element.WATER and defender_elem == Element.FIRE):
            return 1.3  # ชนะทาง (Damage +30%)
        return 0.7      # แพ้ทาง (Damage -30%)

# ==========================================
# 2. ระบบสกิล (Skill System)
# ==========================================
class Skill:
    def __init__(self, name, multiplier, cooldown=0):
        self.name = name
        self.multiplier = multiplier
        self.cooldown = cooldown
        self.current_cd = 0

    def is_ready(self):
        return self.current_cd == 0

    def reduce_cd(self):
        if self.current_cd > 0:
            self.current_cd -= 1

# ==========================================
# 3. ระบบตัวละคร/มอนสเตอร์ (Monster Class)
# ==========================================
class Monster:
    def __init__(self, name, element, hp, atk, df, spd, skills):
        self.name = name
        self.element = element
        self.max_hp = hp
        self.hp = hp
        self.atk = atk
        self.df = df
        self.spd = spd
        self.atb = 0  # Attack Bar (เกจความเร็ว 0-100%)
        self.skills = skills

    def is_alive(self):
        return self.hp > 0

    def take_damage(self, raw_dmg, attacker_elem):
        mult = Element.get_multiplier(attacker_elem, self.element)
        effective_dmg = int((raw_dmg * mult) * (100 / (100 + self.df)))
        effective_dmg = max(1, effective_dmg)
        
        self.hp = max(0, self.hp - effective_dmg)
        
        elem_text = ""
        if mult > 1.0: elem_text = " (⚡ ชนะทาง! โจมตีแรงขึ้น)"
        elif mult < 1.0: elem_text = " (🛡️ แพ้ทาง! เบาลง)"

        print(f"    -> {self.name} โดนความเสียหาย {effective_dmg} หน่วย!{elem_text}")
        print(f"       [HP เหลือ: {self.hp}/{self.max_hp}]")

    def start_turn(self):
        self.atb -= 100
        for s in self.skills:
            s.reduce_cd()

# ==========================================
# 4. ฐานข้อมูลมอนสเตอร์ (Monster Database)
# ==========================================
MONSTER_DATABASE = [
    {"name": "Inugami", "element": Element.FIRE, "hp": 1000, "atk": 160, "df": 40, "spd": 108, 
     "skills": [Skill("Scratch (โจมตีปกติ)", 1.0), Skill("Team Up (ท่าไม้ตาย)", 2.3, cooldown=3)]},
    
    {"name": "Dragon", "element": Element.FIRE, "hp": 1400, "atk": 200, "df": 60, "spd": 95, 
     "skills": [Skill("Flame Breath", 1.0), Skill("Zaiross Fire", 2.8, cooldown=4)]},
    
    {"name": "Warbear", "element": Element.WATER, "hp": 1800, "atk": 90, "df": 90, "spd": 85, 
     "skills": [Skill("Slap", 1.0), Skill("Ice Sweep", 1.8, cooldown=2)]},
    
    {"name": "Archangel", "element": Element.WATER, "hp": 1500, "atk": 120, "df": 100, "spd": 100, 
     "skills": [Skill("Heavenly Strike", 1.0), Skill("Holy Sanctuary", 2.0, cooldown=3)]},
    
    {"name": "Griffin", "element": Element.WIND, "hp": 1200, "atk": 110, "df": 60, "spd": 115, 
     "skills": [Skill("Snatch", 1.0), Skill("Tail Wind", 1.9, cooldown=3)]},
    
    {"name": "Joker", "element": Element.WIND, "hp": 1100, "atk": 190, "df": 45, "spd": 103, 
     "skills": [Skill("Flying Cards", 1.0), Skill("Amputate Magic", 2.5, cooldown=4)]},
]

def summon_monster():
    data = random.choice(MONSTER_DATABASE)
    skills_copy = [Skill(s.name, s.multiplier, s.cooldown) for s in data["skills"]]
    return Monster(data["name"], data["element"], data["hp"], data["atk"], data["df"], data["spd"], skills_copy)

# ==========================================
# 5. ระบบการต่อสู้ (Battle System)
# ==========================================
def start_battle(player_mon, enemy_mon):
    print("\n⚔️ ================= เริ่มการต่อสู้! =============== ⚔️")
    print(f"ผู้เล่น: {player_mon.name} [{player_mon.element}] | HP: {player_mon.hp} | SPD: {player_mon.spd}")
    print(f"ศัตรู:   {enemy_mon.name} [{enemy_mon.element}] | HP: {enemy_mon.hp} | SPD: {enemy_mon.spd}")
    print("=" * 55)
    
    turn = 1
    while player_mon.is_alive() and enemy_mon.is_alive():
        player_mon.atb += player_mon.spd * 0.1
        enemy_mon.atb += enemy_mon.spd * 0.1

        if player_mon.atb >= 100:
            print(f"\n--- 🌀 รอบที่ {turn}: ตาของคุณ ({player_mon.name}) ---")
            player_mon.start_turn()
            
            print("เลือก Skill ที่ต้องการใช้:")
            for idx, skill in enumerate(player_mon.skills):
                status = "✅ พร้อมใช้" if skill.is_ready() else f"⏳ คูลดาวน์ ({skill.current_cd} ตา)"
                print(f"    [{idx + 1}] {skill.name} (ความแรง x{skill.multiplier}) - {status}")
            
            choice = 0
            while True:
                try:
                    choice = int(input("เลือกหมายเลขสกิล (1 หรือ 2): ")) - 1
                    if 0 <= choice < len(player_mon.skills) and player_mon.skills[choice].is_ready():
                        break
                    print("❌ สกิลนี้ยังติดคูลดาวน์ หรือเลือกไม่ถูกต้อง!")
                except ValueError:
                    print("❌ กรุณากรอกตัวเลขครับ")
            
            selected_skill = player_mon.skills[choice]
            selected_skill.current_cd = selected_skill.cooldown
            
            print(f"\n💥 คุณสั่ง {player_mon.name} ใช้ [{selected_skill.name}]!")
            raw_dmg = player_mon.atk * selected_skill.multiplier
            enemy_mon.take_damage(raw_dmg, player_mon.element)
            turn += 1

        elif enemy_mon.atb >= 100:
            print(f"\n--- 🌀 รอบที่ {turn}: ตาของศัตรู ({enemy_mon.name}) ---")
            enemy_mon.start_turn()
            
            ready_skills = [s for s in enemy_mon.skills if s.is_ready()]
            selected_skill = max(ready_skills, key=lambda s: s.multiplier)
            selected_skill.current_cd = selected_skill.cooldown
            
            print(f"👾 {enemy_mon.name} (ศัตรู) ใช้สกิล [{selected_skill.name}]!")
            raw_dmg = enemy_mon.atk * selected_skill.multiplier
            player_mon.take_damage(raw_dmg, enemy_mon.element)
            turn += 1

    print("\n🏁 ================= จบการต่อสู้ ================= 🏁")
    if player_mon.is_alive():
        print(f"🎉 ยินดีด้วย! คุณ ({player_mon.name}) เป็นฝ่ายชนะ!")
    else:
        print(f"💀 พ่ายแพ้! ศัตรู ({enemy_mon.name}) เป็นฝ่ายชนะ!")

def main():
    print("==========================================")
    print(" 🌟 ยินดีต้อนรับสู่ Summoners War CLI 🌟")
    print("==========================================")
    
    print("\n🔮 กำลังอัญเชิญมอนสเตอร์ของคุณ (Summoning...)...")
    time.sleep(1)
    player_mon = summon_monster()
    print(f"✨ คุณสุ่มได้: {player_mon.name} [{player_mon.element}]! (ATK: {player_mon.atk}, DEF: {player_mon.df}, SPD: {player_mon.spd})")

    print("\n🔮 กำลังสุ่มมอนสเตอร์ฝ่ายตรงข้าม...")
    time.sleep(1)
    enemy_mon = summon_monster()
    print(f"👹 ศัตรูของคุณคือ: {enemy_mon.name} [{enemy_mon.element}]!")

    input("\nกด Enter เพื่อเริ่มการต่อสู้...")
    start_battle(player_mon, enemy_mon)

if __name__ == "__main__":
    main()
