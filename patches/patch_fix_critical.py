"""Fix critical bugs: insert _screen_crimes with correct Unicode marker, add calculate_bounty import"""
import os, sys

BASE = os.getcwd()

def print_ok(msg): print(f"  [OK] {msg}")
def print_fail(msg): print(f"  [FAIL] {msg}")

print("=" * 60)
print("FIX 1: Insert _screen_crimes into game.py using correct Unicode marker")
print("=" * 60)

game_path = os.path.join(BASE, "game/game.py")
with open(game_path, "r", encoding="utf-8") as f:
    game_py = f.read()

# Use Unicode dashes (--- characters are actually Unicode em dashes or box drawing)
insert_marker = "    # --- GAME OVER ---"  # The exact line
# Try to find it with different dash types
for marker in [
    "    # \u2500\u2500\u2500 GAME OVER \u2500\u2500\u2500",  # Box drawing
    "    # \u2014\u2014\u2014 GAME OVER \u2014\u2014\u2014",  # Em dash
    "    # --- GAME OVER ---",  # Regular
    "# --- GAME OVER",  # No leading spaces check
]:
    insert_pos = game_py.find(marker)
    if insert_pos >= 0:
        print_ok(f"Found marker at position {insert_pos}")
        break

if insert_pos >= 0:
    screen_crimes = (
        "    # --- CRIME SCREEN -------------------------------------------------------------\n"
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
        '            print(f"{C.RED}{Box.V}{C.RESET} {C.BOLD}{C.BRIGHT_RED}CRIMES - Quick Cash, High Risk{C.RESET}" + " " * max(0, w - 40) + f"{C.RED}{Box.V}{C.RESET}")\n'
        '            print(f"{C.RED}{Box.LT}{Box.H * (w - 2)}{Box.RT}{C.RESET}")\n'
        "            \n"
        '            print(f"\\n  Wanted Level: {C.RED}{chr(9733) * wanted}{chr(9734) * (5 - wanted)}{C.RESET} | Heat: {C.YELLOW}{self.player.heat}/100{C.RESET}")\n'
        "            print()\n"
        "            \n"
        "            game_names = {\n"
        '                "codebreaker": "Code Breaker", "quickmatch": "Memory Match",\n'
        '                "unscramble": "Word Puzzle", "number_sort": "Safe Cracker",\n'
        '                "reflex": "Reflex Test", "dice": "Dice Roll", "combat": "Combat"\n'
        "            }\n"
        "            \n"
        "            crime_list = []\n"
        "            for crime_key, (game_type, _desc) in CRIME_MINIGAMES.items():\n"
        "                info = crime_info.get(crime_key, {\"heat\": 5, \"severity\": 1})\n"
        "                game_name = game_names.get(game_type, game_type.replace(\"_\", \" \").title())\n"
        "                crime_list.append((crime_key, game_name, info))\n"
        "            \n"
        '            print(f"  {C.BOLD}{C.CYAN}{chr(35):>3} {chr(9):1} {\'Crime\':<22} {\'Mini-Game\':<20} {\'Heat\':>6} {\'Severity\':>10}{C.RESET}")\n'
        '            print(f"  {C.GRAY}{Box.H * (w - 4)}{C.RESET}")\n'
        "            \n"
        "            for i, (crime_key, game_name, info) in enumerate(crime_list, 1):\n"
        '                print(f"  {C.BRIGHT_YELLOW}{i:>3}{C.RESET} {C.WHITE}{crime_key.replace(chr(95), chr(32)).title():<22}{C.RESET} "\n'
        '                      f"{C.CYAN}{game_name:<20}{C.RESET} "\n'
        '                      f"{C.RED}+{info.get(\'heat\', 5):>4}{C.RESET} "\n'
        '                      f"{C.YELLOW}{chr(9679) * info.get(\'severity\', 1)}{chr(9678) * (5 - info.get(\'severity\', 1))}{C.RESET}")\n'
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
        '                        print(f"\\n  {C.RED}Wanted level maxed out!{C.RESET}")\n'
        "                    \n"
        "                    wait_for_key()\n"
        "\n"
    )
    game_py = game_py[:insert_pos] + screen_crimes + game_py[insert_pos:]
    print_ok("Inserted _screen_crimes method")
else:
    print_fail("Could not find GAME OVER marker - checking exact content...")
    # Print lines around where it should be
    lines = game_py.split('\n')
    for i, line in enumerate(lines):
        if 'GAME OVER' in line:
            print(f"  Line {i+1}: {repr(line[:80])}")
            print_fail(f"  Exact marker to use: {repr(line)}")

with open(game_path, "w", encoding="utf-8") as f:
    f.write(game_py)

print()
print("=" * 60)
print("FIX 2: Add calculate_bounty import to trigger_crime_minigame")
print("=" * 60)

qte_path = os.path.join(BASE, "game/qte.py")
with open(qte_path, "r", encoding="utf-8") as f:
    qte_py = f.read()

# Find the trigger_crime_minigame function and add the import
old_import = (
    "def trigger_crime_minigame(crime_type, player):\n"
    "    from game.crime import CRIME_TYPES as crime_info\n"
    "    from game.data import ALL_PRODUCTS\n"
)

new_import = (
    "def trigger_crime_minigame(crime_type, player):\n"
    "    from game.crime import CRIME_TYPES as crime_info, calculate_bounty\n"
    "    from game.data import ALL_PRODUCTS\n"
)

if old_import in qte_py:
    qte_py = qte_py.replace(old_import, new_import, 1)
    print_ok("Added calculate_bounty import")
else:
    print_fail("Could not find trigger_crime_minigame import section")
    # Try alternative with single quotes
    alt_old = old_import.replace('"', "'")
    alt_new = new_import.replace('"', "'")
    if alt_old in qte_py:
        qte_py = qte_py.replace(alt_old, alt_new, 1)
        print_ok("Added calculate_bounty import (alt pattern)")

with open(qte_path, "w", encoding="utf-8") as f:
    f.write(qte_py)

print()
print("=" * 60)
print("VERIFICATION")
print("=" * 60)

import py_compile
for fname in ["game/qte.py", "game/game.py"]:
    try:
        py_compile.compile(os.path.join(BASE, fname), doraise=True)
        print_ok(fname)
    except py_compile.PyCompileError as e:
        print_fail(f"{fname}: {e}")

# Check all key patterns exist
with open(os.path.join(BASE, "game/game.py"), "r", encoding="utf-8") as f:
    c = f.read()
for p in ["def _screen_crimes(self)", "trigger_crime_minigame", 'self._goto("crimes")', 'elif self.current_screen == "crimes":']:
    print(f"  {'[OK]' if p in c else '[FAIL]'} game.py: {repr(p[:50])}")

with open(os.path.join(BASE, "game/qte.py"), "r", encoding="utf-8") as f:
    c = f.read()
for p in ["calculate_bounty", "def trigger_crime_minigame", "CRIME_MINIGAMES"]:
    print(f"  {'[OK]' if p in c else '[FAIL]'} qte.py: {repr(p[:50])}")

print()
print("DONE!")
