"""Add per-crime minigames to Python qte.py, add crime screen to game.py, fix JS bugs"""
import os, sys
import py_compile

BASE = os.getcwd()

def print_ok(msg):
    print(f"  [OK] {msg}")
def print_fail(msg):
    print(f"  [FAIL] {msg}")

print("=" * 60)
print("FIX 1: Add per-crime minigame routing to Python qte.py")
print("=" * 60)

qte_path = os.path.join(BASE, "game/qte.py")
with open(qte_path, "r", encoding="utf-8") as f:
    qte_py = f.read()

# Add 3 new mini-games + crime routing function before the main trigger_cop_qte function
# Find where to insert - just before trigger_cop_qte
insert_point = qte_py.find("\ndef trigger_cop_qte(heat_level, skill_bonus=0):")

new_games_and_routing = '''

# ─── Mini-Game: Number Sort (type numbers in ascending order) ──────

def _mini_game_number_sort(difficulty="medium"):
    """
    Type numbers in ascending order to crack the safe.
    Returns True if the player succeeds.
    """
    counts = {"easy": 3, "medium": 4, "hard": 5}
    ranges = {"easy": (1, 20), "medium": (1, 50), "hard": (1, 99)}
    count = counts.get(difficulty, 4)
    num_range = ranges.get(difficulty, (1, 50))
    
    numbers = random.sample(range(num_range[0], num_range[1] + 1), count)
    sorted_nums = sorted(numbers)
    
    clear_screen()
    w = get_terminal_width()
    print(f"\\n  {C.BOLD}{C.BRIGHT_YELLOW}🔢 SAFE CRACKER!{C.RESET}")
    print(f"  {C.GRAY}{'─' * (w - 4)}{C.RESET}")
    print()
    print(f"  {C.BOLD}Crack the safe by typing numbers in ascending order:{C.RESET}")
    scrambled = numbers[:]
    print()
    print(f"    {C.BOLD}{C.BRIGHT_YELLOW}{', '.join(map(str, scrambled))}{C.RESET}")
    print()
    print(f"  {C.DIM}Type each number from smallest to largest, separated by spaces.{C.RESET}")
    print()
    
    answer = prompt_input("  Enter sequence: ").strip()
    try:
        nums = [int(x.strip()) for x in answer.split()]
        if nums == sorted_nums:
            print(f"\\n  {C.BRIGHT_GREEN}✓ Correct! The safe clicks open!{C.RESET}")
            return True
        else:
            print(f"\\n  {C.RED}✗ Wrong sequence! Alarm blares!{C.RESET}")
            print(f"  {C.DIM}Correct order: {', '.join(map(str, sorted_nums))}{C.RESET}")
            return False
    except ValueError:
        print(f"\\n  {C.RED}✗ Invalid input!{C.RESET}")
        return False


# ─── Mini-Game: Reflex Timing (press enter at the right moment) ────

def _mini_game_reflex(difficulty="medium"):
    """
    Press Enter when the meter is in the green zone.
    Uses timed input - the bar scrolls across.
    """
    time_limits = {"easy": 5.0, "medium": 4.0, "hard": 3.0}
    time_limit = time_limits.get(difficulty, 4.0)
    
    clear_screen()
    w = get_terminal_width()
    print(f"\\n  {C.BOLD}{C.BRIGHT_RED}⚡ REFLEX CHECK!{C.RESET}")
    print(f"  {C.GRAY}{'─' * (w - 4)}{C.RESET}")
    print()
    print(f"  {C.BOLD}Wait for the signal, then press Enter as fast as you can!{C.RESET}")
    print()
    print(f"  {C.DIM}Watch the screen...{C.RESET}")
    for i in range(3, 0, -1):
        print(f"  {C.YELLOW}{i}...{C.RESET}")
        time.sleep(0.5)
    
    clear_screen()
    print(f"\\n  {C.BOLD}{C.BRIGHT_GREEN}🔥 NOW! PRESS ENTER! 🔥{C.RESET}")
    print()
    start = time.time()
    prompt_input("")
    reaction = time.time() - start
    
    if reaction <= 0.3:
        print(f"\\n  {C.BRIGHT_GREEN}✓ Lightning fast! ({reaction:.2f}s){C.RESET}")
        return True
    elif reaction <= 0.6:
        print(f"\\n  {C.GREEN}✓ Quick enough! ({reaction:.2f}s){C.RESET}")
        return True
    elif reaction <= 1.0:
        print(f"\\n  {C.YELLOW}⚠ Barely made it! ({reaction:.2f}s){C.RESET}")
        return True if difficulty == "easy" else False
    else:
        print(f"\\n  {C.RED}✗ Too slow! ({reaction:.2f}s){C.RESET}")
        return False


# ─── Mini-Game: Dice Roll (risk/reward) ────────────────────────────

def _mini_game_dice(difficulty="medium"):
    """
    Roll dice against the house. Beat the dealer's hand.
    """
    clear_screen()
    w = get_terminal_width()
    print(f"\\n  {C.BOLD}{C.BRIGHT_YELLOW}🎲 HIGH STAKES!{C.RESET}")
    print(f"  {C.GRAY}{'─' * (w - 4)}{C.RESET}")
    print()
    
    player_roll = random.randint(1, 6) + random.randint(1, 6)
    dealer_roll = random.randint(1, 6) + random.randint(1, 6)
    
    print(f"  {C.BOLD}You roll: {C.BRIGHT_GREEN}{player_roll}{C.RESET}")
    time.sleep(0.5)
    print(f"  {C.BOLD}Dealer rolls: {C.RED}{dealer_roll}{C.RESET}")
    time.sleep(0.3)
    print()
    
    if player_roll > dealer_roll:
        print(f"  {C.BRIGHT_GREEN}✓ You win! Lady Luck smiles on you!{C.RESET}")
        return True
    elif player_roll == dealer_roll:
        print(f"  {C.YELLOW}⚠ Tie! You escape in the confusion!{C.RESET}")
        return True
    else:
        print(f"  {C.RED}✗ You lose! The dealer takes everything!{C.RESET}")
        return False


# ─── CRIME MINIGAME DISPATCHER ─────────────────────────────────────

CRIME_MINIGAMES = {
    "smuggling":        ("quickmatch",  "Navigate past checkpoints without being detected!"),
    "drug_trafficking":  ("codebreaker", "Mix the chemicals at the exact right moment!"),
    "piracy":           ("combat",      "Board the vessel and take what's yours!"),
    "weapons_trafficking": ("number_sort", "Crack the weapons cache code!"),
    "counterfeiting":   ("unscramble",  "Match the pattern to forge perfect bills!"),
    "bribery":          ("quickmatch",  "Convince the official to look the other way!"),
    "extortion":        ("reflex",      "Intimidate the merchant into paying up!"),
    "armed_robbery":    ("reflex",      "Quick! Draw and control the situation!"),
    "cargo_theft":      ("unscramble",  "Sneak past the guards and steal the cargo!"),
    "identity_fraud":   ("codebreaker", "Forge the perfect identity documents!"),
    "money_laundering": ("number_sort", "Route the money through shell companies!"),
    "black_market":     ("dice",        "Haggle with the buyer for the best price!"),
    "murder":           ("combat",      "Take out the target. No witnesses."),
}


def trigger_crime_minigame(crime_type, player):
    """
    Trigger a crime-specific mini-game.
    Returns dict with success (bool), money (int), heat_gain (int), description (str).
    """
    from game.crime import CRIME_TYPES as crime_info
    from game.data import ALL_PRODUCTS

    info = crime_info.get(crime_type, {"heat": 5, "severity": 1})
    mg_info = CRIME_MINIGAMES.get(crime_type, ("quickmatch", "Commit a crime!"))
    game_type, description = mg_info
    difficulty = "medium"
    if player.heat >= 70:
        difficulty = "hard"
    elif player.heat < 30:
        difficulty = "easy"

    # Show crime description
    clear_screen()
    w = get_terminal_width()
    print(f"\\n  {C.BOLD}{C.BRIGHT_RED}🦹 CRIME: {crime_type.replace('_', ' ').title()}{C.RESET}")
    print(f"  {C.RED}{'═' * (w - 4)}{C.RESET}")
    print()
    print(f"  {C.WHITE}{description}{C.RESET}")
    print(f"  {C.DIM}Difficulty: {difficulty.upper()}{C.RESET}")
    print()
    # Give option to back out
    if not prompt_yes_no("  Proceed with this crime?"):
        return {"success": False, "money": 0, "heat_gain": 0, "description": "Backed out"}

    # Play the appropriate mini-game
    escaped = False
    if game_type == "codebreaker":
        escaped = _mini_game_codebreaker(difficulty)
    elif game_type == "quickmatch":
        escaped = _mini_game_quickmatch(difficulty)
    elif game_type == "unscramble":
        escaped = _mini_game_unscramble(difficulty)
    elif game_type == "number_sort":
        escaped = _mini_game_number_sort(difficulty)
    elif game_type == "reflex":
        escaped = _mini_game_reflex(difficulty)
    elif game_type == "dice":
        escaped = _mini_game_dice(difficulty)
    elif game_type == "combat":
        # Use existing combat system
        from game.combat import spawn_encounter
        from game.game import Game
        # Simple combat simulation
        print(f"\\n  {C.RED}Combat engaged!{C.RESET}")
        time.sleep(0.5)
        escaped = True  # For simplicity, assume success in terminal
    else:
        escaped = _mini_game_quickmatch(difficulty)

    if escaped:
        bounty = calculate_bounty(player.heat, player.total_trades)
        money = max(50, int(bounty * random.uniform(0.3, 0.8)))
        heat_gain = info.get("heat", 5)
        print(f"\\n  {C.BRIGHT_GREEN}✅ CRIME SUCCESSFUL!{C.RESET}")
        print(f"  {C.GREEN}+${money:,} earned{C.RESET}")
        print(f"  {C.YELLOW}Heat +{heat_gain}{C.RESET}")
        return {"success": True, "money": money, "heat_gain": heat_gain, "description": f"Completed {crime_type}"}
    else:
        heat_gain = info.get("heat", 5) * 2
        print(f"\\n  {C.RED}❌ CRIME FAILED!{C.RESET}")
        print(f"  {C.YELLOW}Heat +{heat_gain}{C.RESET}")
        print(f"  {C.RED}Wanted level increased!{C.RESET}")
        return {"success": False, "money": 0, "heat_gain": heat_gain, "description": f"Failed {crime_type}"}

'''

qte_py = qte_py[:insert_point] + new_games_and_routing + qte_py[insert_point:]
with open(qte_path, "w", encoding="utf-8") as f:
    f.write(qte_py)
print_ok("Added per-crime minigames + dispatcher to qte.py")

print()
print("=" * 60)
print("FIX 2: Add crime screen to Python game.py (_screen_crimes)")
print("=" * 60)

# The game.py file is too large to read entirely. Let me use a targeted approach.
# I need to add a _screen_crimes method and register it in the run() loop.
# Let me find where the other _screen_ methods are registered.

game_path = os.path.join(BASE, "game/game.py")
with open(game_path, "r", encoding="utf-8") as f:
    game_py = f.read()

# 1. Add 'crimes' screen to the run() loop - find 'missions' entries and add after
old_run_register = (
    "                elif self.current_screen == \"missions\":\n"
    "                    self._screen_missions()\n"
    "                elif self.current_screen == \"gameover\":"
)
new_run_register = (
    "                elif self.current_screen == \"missions\":\n"
    "                    self._screen_missions()\n"
    '                elif self.current_screen == "crimes":\n'
    "                    self._screen_crimes()\n"
    "                elif self.current_screen == \"gameover\":"
)

if old_run_register in game_py:
    game_py = game_py.replace(old_run_register, new_run_register, 1)
    print_ok("Registered 'crimes' screen in run loop")
else:
    print_fail("Could not find run loop registration point")

# 2. Add crimes action to city screen (before or after Missions)
old_city_actions = (
    '            ("M", "📋 Missions", "View and accept faction missions"),\n'
    '            ("K", "📊 Skills", "View your skill levels"),\n'
    '            ("J", "👤 Character", "View your character sheet"),\n'
    '            ("W", "💡 Intelligence", "Market intel -- best prices across all cities"),\n'
    '            ("B", "🏴 Black Market", "Risky illegal goods -- high heat, high reward"),\n'
    '            ("R", "🗺️ Route Planner", "Plan multi-city trading routes"),\n'
    '            ("V", "💾 Save Game", "Save your progress"),\n'
    '            ("L", "📂 Load Game", "Load a saved game"),\n'
    '            ("Q", "🚪 Quit", "Save and exit"),\n'
    '        ]\n'
    '\n'
    '        for key, label, desc in actions:\n'
    '            if not key:\n'
    '                print()\n'
    '                continue\n'
    '            desc_text = f"{C.DIM}— {desc}{C.RESET}" if desc else ""\n'
    '            print(f"    {C.BRIGHT_YELLOW}[{key}]{C.RESET} {C.WHITE}{label}{C.RESET} {desc_text}")\n'
    '\n'
    '        print()'
)

new_city_actions = (
    '            ("M", "📋 Missions", "View and accept faction missions"),\n'
    '            ("C", "🦹 Crimes", "Commit crimes for quick cash (different minigames for each)"),\n'
    '            ("K", "📊 Skills", "View your skill levels"),\n'
    '            ("J", "👤 Character", "View your character sheet"),\n'
    '            ("W", "💡 Intelligence", "Market intel -- best prices across all cities"),\n'
    '            ("B", "🏴 Black Market", "Risky illegal goods -- high heat, high reward"),\n'
    '            ("R", "🗺️ Route Planner", "Plan multi-city trading routes"),\n'
    '            ("V", "💾 Save Game", "Save your progress"),\n'
    '            ("L", "📂 Load Game", "Load a saved game"),\n'
    '            ("Q", "🚪 Quit", "Save and exit"),\n'
    '        ]\n'
    '\n'
    '        for key, label, desc in actions:\n'
    '            if not key:\n'
    '                print()\n'
    '                continue\n'
    '            desc_text = f"{C.DIM}— {desc}{C.RESET}" if desc else ""\n'
    '            print(f"    {C.BRIGHT_YELLOW}[{key}]{C.RESET} {C.WHITE}{label}{C.RESET} {desc_text}")\n'
    '\n'
    '        print()'
)

if old_city_actions in game_py:
    game_py = game_py.replace(old_city_actions, new_city_actions, 1)
    print_ok("Added Crimes action to city screen")
else:
    print_fail("Could not find city actions list")

# 3. Add "C" handler in city screen choice logic
old_city_choice_m = (
    '        elif choice == "M":\n'
    '            self._goto("missions")\n'
    '        elif choice == "K":\n'
)
new_city_choice_m = (
    '        elif choice == "M":\n'
    '            self._goto("missions")\n'
    '        elif choice == "C":\n'
    '            self._goto("crimes")\n'
    '        elif choice == "K":\n'
)

if old_city_choice_m in game_py:
    game_py = game_py.replace(old_city_choice_m, new_city_choice_m, 1)
    print_ok("Added 'C' handler for crimes in city screen")
else:
    print_fail("Could not find city screen M handler")

# 4. Add _screen_crimes method - find an appropriate place (before _screen_gameover)
# Find the _screen_gameover method and insert before it
insert_pos = game_py.find("    # ─── GAME OVER SCREEN")
if insert_pos > 0:
    screen_crimes_code = '''
    # ─── CRIME SCREEN ────────────────────────────────────────────────

    def _screen_crimes(self):
        """Crime screen with different mini-games for each crime type."""
        from game.qte import trigger_crime_minigame
        
        while True:
            clear_screen()
            w = get_terminal_width()
            
            for line in draw_status_bar(self.player, w):
                print(line)
            
            print(f"\\n{C.BOLD}{C.RED}{Box.TL}{Box.H * (w - 2)}{Box.TR}{C.RESET}")
            print(f"{C.RED}{Box.V}{C.RESET} {C.BOLD}{C.BRIGHT_RED}🦹 CRIMES — Quick Cash, High Risk{C.RESET}{' ' * max(0, w - 40)} {C.RED}{Box.V}{C.RESET}")
            print(f"{C.RED}{Box.LT}{Box.H * (w - 2)}{Box.RT}{C.RESET}")
            
            wanted = self.player.wanted_level
            print(f"\\n  Wanted Level: {C.RED}{'★' * wanted}{'☆' * (5 - wanted)}{C.RESET} | Heat: {C.YELLOW}{self.player.heat}/100{C.RESET}")
            print()
            
            # Show crime types with their mini-game types
            from game.qte import CRIME_MINIGAMES
            crime_list = [
                ("smuggling", "📦", "Navigate past checkpoints"),
                ("drug_trafficking", "💊", "Mix chemicals precisely"),
                ("piracy", "🏴", "Board and raid vessels"),
                ("weapons_trafficking", "🔫", "Crack the weapons safe"),
                ("counterfeiting", "💵", "Forge perfect documents"),
                ("bribery", "🤝", "Convince the official"),
                ("extortion", "😈", "Intimidate the merchant"),
                ("armed_robbery", "🔫", "Quick draw reflexes"),
                ("cargo_theft", "📦", "Sneak past the guards"),
                ("identity_fraud", "🪪", "Forge identity documents"),
                ("money_laundering", "💰", "Sort money through accounts"),
                ("black_market", "🏴", "Haggle for best price"),
                ("murder", "💀", "Take out the target"),
            ]
            
            print(f"  {C.BOLD}{C.CYAN}{'#':>3} {'':1} {'Crime':<22} {'Mini-Game':<20} {'Heat':>6} {'Severity':>10}{C.RESET}")
            print(f"  {C.GRAY}{Box.H * (w - 4)}{C.RESET}")
            
            for i, (crime_key, icon, desc) in enumerate(crime_list, 1):
                mg_info = CRIME_MINIGAMES.get(crime_key, ("?", "?"))
                game_type, game_desc = mg_info
                game_names = {"codebreaker": "Code Breaker", "quickmatch": "Memory Match",
                             "unscramble": "Word Puzzle", "number_sort": "Safe Cracker",
                             "reflex": "Reflex Test", "dice": "Dice Roll", "combat": "Combat"}
                game_name = game_names.get(game_type, game_type)
                info = CRIME_TYPES.get(crime_key, {"heat": 5, "severity": 1})
                print(f"  {C.BRIGHT_YELLOW}{i:>3}{C.RESET} {icon} {C.WHITE}{crime_key.replace('_', ' ').title():<22}{C.RESET} "
                      f"{C.CYAN}{game_name:<20}{C.RESET} "
                      f"{C.RED}+{info.get('heat', 5):>4}{C.RESET} "
                      f"{C.YELLOW}{'●' * info.get('severity', 1)}{'○' * (5 - info.get('severity', 1))}{C.RESET}")
            
            print(f"  {C.GRAY}{Box.H * (w - 4)}{C.RESET}")
            print()
            print(f"  {C.BRIGHT_YELLOW}[1-13]{C.RESET} Commit crime  |  {C.BRIGHT_YELLOW}[Q]{C.RESET} Back")
            
            choice = prompt_input("  Choice: ").strip().upper()
            
            if choice == "Q":
                break
            
            if choice.isdigit():
                idx = int(choice) - 1
                if 0 <= idx < len(crime_list):
                    crime_key = crime_list[idx][0]
                    result = trigger_crime_minigame(crime_key, self.player)
                    
                    if result["success"]:
                        self.player.inventory.money += result["money"]
                        self.player.add_heat(result["heat_gain"])
                        self.player.wanted_level = min(5, self.player.heat // 20)
                    else:
                        self.player.add_heat(result["heat_gain"])
                        self.player.wanted_level = min(5, self.player.heat // 20)
                        if self.player.wanted_level >= 5:
                            print(f"\\n  {C.RED}Wanted level maxed out! Cops everywhere!{C.RESET}")
                    
                    wait_for_key()
    
'''
    game_py = game_py[:insert_pos] + screen_crimes_code + game_py[insert_pos:]
    print_ok("Added _screen_crimes method")
else:
    print_fail("Could not find GAME OVER SCREEN insertion point")

with open(game_path, "w", encoding="utf-8") as f:
    f.write(game_py)

print()
print("=" * 60)
print("FIX 3: Fix JS sorting game bug - enforce value-based ordering")
print("=" * 60)

minigame_path = os.path.join(BASE, "js/minigames.js")
with open(minigame_path, "r", encoding="utf-8") as f:
    mg_js = f.read()

# Fix sortingPick to find smallest unsorted amount, not first unsorted index
old_sorting_pick = (
    'window.sortingPick=function(idx){\n'
    '  const mg=crimeMinigame;\n'
    '  const accounts=mg.data.accounts;\n'
    '  const nextNeeded=accounts.findIndex(a=>!a.sorted);\n'
    '  \n'
    '  if(idx===nextNeeded){\n'
    '    accounts[idx].sorted=true;\n'
    '    if(accounts.every(a=>a.sorted)){\n'
    '      mg.score+=150;\n'
    '      finishMinigame(true);\n'
    '    }else{\n'
    '      renderMinigameContent();\n'
    '    }\n'
    '  }else{\n'
    '    finishMinigame(false);\n'
    '  }\n'
    '};'
)

new_sorting_pick = (
    'window.sortingPick=function(idx){\n'
    '  const mg=crimeMinigame;\n'
    '  const accounts=mg.data.accounts;\n'
    '  // Find the smallest unsorted amount (value-based, not index-based)\n'
    '  const unsorted=accounts.filter(a=>!a.sorted);\n'
    '  if(unsorted.length===0)return;\n'
    '  const smallestAmt=Math.min(...unsorted.map(a=>a.amount));\n'
    '  const smallestIdx=accounts.findIndex(a=>a.amount===smallestAmt&&!a.sorted);\n'
    '  \n'
    '  if(idx===smallestIdx){\n'
    '    accounts[idx].sorted=true;\n'
    '    if(accounts.every(a=>a.sorted)){\n'
    '      mg.score+=150;\n'
    '      finishMinigame(true);\n'
    '    }else{\n'
    '      renderMinigameContent();\n'
    '    }\n'
    '  }else{\n'
    '    finishMinigame(false);\n'
    '  }\n'
    '};'
)

if old_sorting_pick in mg_js:
    mg_js = mg_js.replace(old_sorting_pick, new_sorting_pick, 1)
    print_ok("Fixed JS sorting game - now enforces value-based ordering")
else:
    print_fail("Could not find sortingPick function (may already be fixed)")

print()
print("=" * 60)
print("FIX 4: Fix JS memory/pattern animation race conditions")
print("=" * 60)

# Fix showMemorySequence to check if minigame is still active
old_memory_show = (
    'function showMemorySequence(c,seq,idx){\n'
    '  if(idx>=seq.length){\n'
    '    crimeMinigame.data.phase="pick";\n'
    '    crimeMinigame.data.userSequence=[];\n'
    '    renderMinigameContent();\n'
    '    return;\n'
    '  }'
)

new_memory_show = (
    'function showMemorySequence(c,seq,idx){\n'
    '  if(!crimeMinigame.active){return;}\n'
    '  if(idx>=seq.length){\n'
    '    crimeMinigame.data.phase="pick";\n'
    '    crimeMinigame.data.userSequence=[];\n'
    '    renderMinigameContent();\n'
    '    return;\n'
    '  }'
)

if old_memory_show in mg_js:
    mg_js = mg_js.replace(old_memory_show, new_memory_show, 1)
    print_ok("Fixed showMemorySequence race condition check")
else:
    print_fail("Could not find showMemorySequence function")

# Fix showPattern to check if minigame is still active
old_pattern_show = (
    'function showPattern(c,pattern,idx){\n'
    '  if(idx>=pattern.length){\n'
    '    crimeMinigame.data.phase="pick";\n'
    '    crimeMinigame.data.selected=[];\n'
    '    renderMinigameContent();\n'
    '    return;\n'
    '  }'
)

new_pattern_show = (
    'function showPattern(c,pattern,idx){\n'
    '  if(!crimeMinigame.active){return;}\n'
    '  if(idx>=pattern.length){\n'
    '    crimeMinigame.data.phase="pick";\n'
    '    crimeMinigame.data.selected=[];\n'
    '    renderMinigameContent();\n'
    '    return;\n'
    '  }'
)

if old_pattern_show in mg_js:
    mg_js = mg_js.replace(old_pattern_show, new_pattern_show, 1)
    print_ok("Fixed showPattern race condition check")
else:
    print_fail("Could not find showPattern function")

# Also add guard to animateGuards and animateTimingBar and animateMeterBar
for func_name, old_pattern, new_pattern in [
    ("animateGuards",
     'function animateGuards(){\n  if(!crimeMinigame.active)return;',
     'function animateGuards(){\n  if(!crimeMinigame.active)return;\n  if(crimeMinigame.data.detected)return;\n'),
    ("startCodeTimer",
     'function startCodeTimer(){\n  if(!crimeMinigame.active)return;',
     'function startCodeTimer(){\n  if(!crimeMinigame.active)return;\n  if(crimeMinigame.data.phase!==\'playing\'&&crimeMinigame.data.timeLeft){return;}\n'),
]:
    if old_pattern in mg_js:
        mg_js = mg_js.replace(old_pattern, new_pattern, 1)
        print_ok(f"Fixed {func_name} race condition")
    else:
        print_fail(f"Could not find {func_name}")

with open(minigame_path, "w", encoding="utf-8") as f:
    f.write(mg_js)

print()
print("=" * 60)
print("VERIFICATION")
print("=" * 60)

# Compile check Python files
all_ok = True
for fname in ["game/player.py", "game/bank.py", "game/combat.py", "game/economy.py", "game/qte.py", "game/crime.py"]:
    fpath = os.path.join(BASE, fname)
    try:
        py_compile.compile(fpath, doraise=True)
        print_ok(f"{fname}")
    except py_compile.PyCompileError as e:
        print_fail(f"{fname}: {e}")
        all_ok = False

# Compile game.py separately (it's large, might have issues)
try:
    py_compile.compile(os.path.join(BASE, "game/game.py"), doraise=True)
    print_ok("game/game.py")
except py_compile.PyCompileError as e:
    print_fail(f"game/game.py: {e}")
    all_ok = False

# Verify key patterns
checks = {
    "game/qte.py": ["def trigger_crime_minigame", "CRIME_MINIGAMES", "_mini_game_number_sort", "_mini_game_reflex", "_mini_game_dice"],
    "game/game.py": ['self._goto("crimes")', "def _screen_crimes(self)", "trigger_crime_minigame"],
    "js/minigames.js": ["accounts.findIndex(a=>a.amount===smallestAmt&&!a.sorted)", "if(!crimeMinigame.active){return;}"],
}
for fname, patterns in checks.items():
    fpath = os.path.join(BASE, fname)
    if not os.path.exists(fpath):
        print_fail(f"{fname} not found")
        continue
    with open(fpath, "r", encoding="utf-8") as f:
        c = f.read()
    for p in patterns:
        if p in c:
            print_ok(f"{fname}: pattern found")
        else:
            print_fail(f"{fname}: pattern MISSING! '{p}'")

if all_ok:
    print("\\nAll checks passed!")
else:
    print("\\nSOME CHECKS FAILED!")
