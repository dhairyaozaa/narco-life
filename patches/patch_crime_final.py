"""Fix remaining issues: insert crime screen in game.py, fix JS race conditions"""
import os, sys

BASE = os.getcwd()

print("=" * 60)
print("FIX 1: Insert _screen_crimes into game.py before GAME OVER section")
print("=" * 60)

game_path = os.path.join(BASE, "game/game.py")
with open(game_path, "r", encoding="utf-8") as f:
    game_py = f.read()

# Insert before GAME OVER section (line 3216)
insert_marker = "    # --- GAME OVER ---------------------------------------------------------------"
# The actual line might use special dashes, let me find the exact marker
insert_pos = game_py.find("    # --- GAME OVER")
if insert_pos < 0:
    # Try alternative
    for marker in [
        "    # --- GAME OVER",
        "    # --- GAME OVER ---",
        "    # --- GAME OVER ---------------------------------------------------------------",
    ]:
        insert_pos = game_py.find(marker)
        if insert_pos >= 0:
            break

if insert_pos >= 0:
    screen_crimes = (
        "    # --- CRIME SCREEN ---------------------------------------------------------------\n"
        "\n"
        "    def _screen_crimes(self):\n"
        '        """Crime screen with different mini-games for each crime type."""\n'
        "        from game.qte import trigger_crime_minigame, CRIME_MINIGAMES\n"
        "        from game.crime import CRIME_TYPES as crime_info\n"
        "        \n"
        "        while True:\n"
        "            clear_screen()\n"
        "            w = get_terminal_width()\n"
        "            \n"
        "            for line in draw_status_bar(self.player, w):\n"
        "                print(line)\n"
        "            \n"
        '            print(f"\\n{C.BOLD}{C.RED}{Box.TL}{Box.H * (w - 2)}{Box.TR}{C.RESET}")\n'
        '            print(f"{C.RED}{Box.V}{C.RESET} {C.BOLD}{C.BRIGHT_RED}🦹 CRIMES - Quick Cash, High Risk{C.RESET}" + " " * max(0, w - 40) + f"{C.RED}{Box.V}{C.RESET}")\n'
        '            print(f"{C.RED}{Box.LT}{Box.H * (w - 2)}{Box.RT}{C.RESET}")\n'
        "            \n"
        "            wanted = self.player.wanted_level\n"
        '            print(f"\\n  Wanted Level: {C.RED}{\'*\' * wanted}{\'\\u2606\' * (5 - wanted)}{C.RESET} | Heat: {C.YELLOW}{self.player.heat}/100{C.RESET}")\n'
        "            print()\n"
        "            \n"
        "            crime_list = [\n"
        '                ("smuggling", "Navigate past checkpoints"),\n'
        '                ("drug_trafficking", "Mix chemicals precisely"),\n'
        '                ("piracy", "Board and raid vessels"),\n'
        '                ("weapons_trafficking", "Crack the weapons safe"),\n'
        '                ("counterfeiting", "Forge perfect documents"),\n'
        '                ("bribery", "Convince the official"),\n'
        '                ("extortion", "Intimidate the merchant"),\n'
        '                ("armed_robbery", "Quick draw reflexes"),\n'
        '                ("cargo_theft", "Sneak past the guards"),\n'
        '                ("identity_fraud", "Forge identity documents"),\n'
        '                ("money_laundering", "Sort money through accounts"),\n'
        '                ("black_market", "Haggle for best price"),\n'
        '                ("murder", "Take out the target"),\n'
        "            ]\n"
        "            \n"
        "            game_names = {\n"
        '                "codebreaker": "Code Breaker", "quickmatch": "Memory Match",\n'
        '                "unscramble": "Word Puzzle", "number_sort": "Safe Cracker",\n'
        '                "reflex": "Reflex Test", "dice": "Dice Roll", "combat": "Combat"\n'
        "            }\n"
        "            \n"
        '            print(f"  {C.BOLD}{C.CYAN}{\'#\':>3} {\'\':1} {\'Crime\':<22} {\'Mini-Game\':<20} {\'Heat\':>6} {\'Severity\':>10}{C.RESET}")\n'
        '            print(f"  {C.GRAY}{Box.H * (w - 4)}{C.RESET}")\n'
        "            \n"
        "            for i, (crime_key, desc) in enumerate(crime_list, 1):\n"
        "                mg_info = CRIME_MINIGAMES.get(crime_key, (\"?\", \"?\"))\n"
        "                game_type = mg_info[0]\n"
        '                game_name = game_names.get(game_type, game_type.replace("_", " ").title())\n'
        "                info = crime_info.get(crime_key, {\"heat\": 5, \"severity\": 1})\n"
        '                print(f"  {C.BRIGHT_YELLOW}{i:>3}{C.RESET} {C.WHITE}{crime_key.replace(\'_\', \' \').title():<22}{C.RESET} "\n'
        '                      f"{C.CYAN}{game_name:<20}{C.RESET} "\n'
        '                      f"{C.RED}+{info.get(\'heat\', 5):>4}{C.RESET} "\n'
        '                      f"{C.YELLOW}{\'●\' * info.get(\'severity\', 1)}{\'○\' * (5 - info.get(\'severity\', 1))}{C.RESET}")\n'
        "            \n"
        '            print(f"  {C.GRAY}{Box.H * (w - 4)}{C.RESET}")\n'
        "            print()\n"
        '            print(f"  {C.BRIGHT_YELLOW}[1-13]{C.RESET} Commit crime  |  {C.BRIGHT_YELLOW}[Q]{C.RESET} Back")\n'
        "            \n"
        '            choice = prompt_input("  Choice: ").strip().upper()\n'
        "            \n"
        '            if choice == "Q":\n'
        "                break\n"
        "            \n"
        "            if choice.isdigit():\n"
        "                idx = int(choice) - 1\n"
        "                if 0 <= idx < len(crime_list):\n"
        "                    crime_key = crime_list[idx][0]\n"
        "                    result = trigger_crime_minigame(crime_key, self.player)\n"
        "                    \n"
        "                    if result[\"success\"]:\n"
        "                        self.player.inventory.money += result[\"money\"]\n"
        "                    self.player.add_heat(result[\"heat_gain\"])\n"
        "                    self.player.wanted_level = min(5, self.player.heat // 20)\n"
        "                    if self.player.wanted_level >= 5:\n"
        '                        print(f"\\n  {C.RED}Wanted level maxed out! Cops everywhere!{C.RESET}")\n'
        "                    \n"
        "                    wait_for_key()\n"
        "\n"
    )
    game_py = game_py[:insert_pos] + screen_crimes + game_py[insert_pos:]
    with open(game_path, "w", encoding="utf-8") as f:
        f.write(game_py)
    print("  [OK] Inserted _screen_crimes method before GAME OVER")
else:
    print("  [FAIL] Could not find GAME OVER insertion point")

print()
print("=" * 60)
print("FIX 2: Fix JS showMemorySequence race condition")
print("=" * 60)

mg_path = os.path.join(BASE, "js/minigames.js")
with open(mg_path, "r", encoding="utf-8") as f:
    mg_js = f.read()

# Fix showMemorySequence at line 185
old_mem = "function showMemorySequence(c,seq,idx){\n  if(idx>=seq.length){\n    crimeMinigame.data.phase=\"pick\";\n    crimeMinigame.data.userSequence=[];\n    renderMinigameContent();\n    return;\n  }"

new_mem = "function showMemorySequence(c,seq,idx){\n  if(!crimeMinigame.active)return;\n  if(idx>=seq.length){\n    crimeMinigame.data.phase=\"pick\";\n    crimeMinigame.data.userSequence=[];\n    renderMinigameContent();\n    return;\n  }"

if old_mem in mg_js:
    mg_js = mg_js.replace(old_mem, new_mem, 1)
    print("  [OK] Fixed showMemorySequence")
else:
    print("  [FAIL] showMemorySequence pattern not found!")
    # Try without quotes
    alt = "function showMemorySequence(c,seq,idx){\n  if(idx>=seq.length){\n    crimeMinigame.data.phase='pick';\n    crimeMinigame.data.userSequence=[];\n    renderMinigameContent();\n    return;\n  }"
    if alt in mg_js:
        mg_js = mg_js.replace(alt, new_mem, 1)
        print("  [OK] Fixed showMemorySequence (alt pattern)")

# Fix showPattern at line 429
old_pat = "function showPattern(c,pattern,idx){\n  if(idx>=pattern.length){\n    crimeMinigame.data.phase=\"pick\";\n    crimeMinigame.data.selected=[];\n    renderMinigameContent();\n    return;\n  }"

new_pat = "function showPattern(c,pattern,idx){\n  if(!crimeMinigame.active)return;\n  if(idx>=pattern.length){\n    crimeMinigame.data.phase=\"pick\";\n    crimeMinigame.data.selected=[];\n    renderMinigameContent();\n    return;\n  }"

if old_pat in mg_js:
    mg_js = mg_js.replace(old_pat, new_pat, 1)
    print("  [OK] Fixed showPattern")
else:
    print("  [FAIL] showPattern pattern not found!")
    # Try without quotes  
    alt = "function showPattern(c,pattern,idx){\n  if(idx>=pattern.length){\n    crimeMinigame.data.phase='pick';\n    crimeMinigame.data.selected=[];\n    renderMinigameContent();\n    return;\n  }"
    if alt in mg_js:
        mg_js = mg_js.replace(alt, new_pat, 1)
        print("  [OK] Fixed showPattern (alt pattern)")

with open(mg_path, "w", encoding="utf-8") as f:
    f.write(mg_js)

# Verify all fixes
print()
print("=" * 60)
print("VERIFICATION")
print("=" * 60)

# Compile Python
import py_compile
for fname in ["game/qte.py", "game/game.py"]:
    fpath = os.path.join(BASE, fname)
    try:
        py_compile.compile(fpath, doraise=True)
        print(f"  [OK] {fname}")
    except py_compile.PyCompileError as e:
        print(f"  [FAIL] {fname}: {e}")

# Check key patterns
with open(os.path.join(BASE, "game/game.py"), "r", encoding="utf-8") as f:
    c = f.read()
for p in ["def _screen_crimes(self)", "trigger_crime_minigame", 'self._goto("crimes")']:
    print(f"  {'[OK]' if p in c else '[FAIL]'} game.py: {p}")

with open(os.path.join(BASE, "game/qte.py"), "r", encoding="utf-8") as f:
    c = f.read()
for p in ["def trigger_crime_minigame", "CRIME_MINIGAMES", "_mini_game_number_sort", "_mini_game_reflex", "_mini_game_dice"]:
    print(f"  {'[OK]' if p in c else '[FAIL]'} qte.py: {p}")

with open(os.path.join(BASE, "js/minigames.js"), "r", encoding="utf-8") as f:
    c = f.read()
for p in ["if(!crimeMinigame.active)return;", "accounts.findIndex(a=>a.amount===smallestAmt&&!a.sorted)"]:
    print(f"  {'[OK]' if p in c else '[FAIL]'} minigames.js: {p}")

print()
print("DONE!")
