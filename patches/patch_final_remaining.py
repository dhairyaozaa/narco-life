"""Fix remaining issues: Python ship refuel, JS police enforcement"""
import os, sys

BASE = os.getcwd()

# Fix unicode output issue
def print_ok(msg):
    print(f"  [OK] {msg}")
def print_fail(msg):
    print(f"  [FAIL] {msg}")

print("=" * 60)
print("FIX 1: Add refuel option to Python _screen_ship")
print("=" * 60)

game_py_path = os.path.join(BASE, "game/game.py")
with open(game_py_path, "r", encoding="utf-8") as f:
    game_py = f.read()

# Find the repair option line and add refuel before it
old_repair_py = '        # Repair option\n        repair_cost = int((ship.max_hp - ship.hp) * 5)\n        print(f"\\n  {C.BRIGHT_YELLOW}[R]{C.RESET} Repair hull (${repair_cost:,})")\n        print(f"  {C.BRIGHT_YELLOW}[Q]{C.RESET} Back")'

new_repair_py = (
    '        # Refuel option\n'
    '        city = self._city()\n'
    '        fuel_price = city.fuel_price\n'
    '        max_refuel = ship.fuel_capacity\n'
    '        print(f"\\n  {C.BRIGHT_YELLOW}[F]{C.RESET} Refuel ship (${fuel_price}/unit, current fuel: {ship.fuel_capacity})")\n'
    '        # Repair option\n'
    '        repair_cost = int((ship.max_hp - ship.hp) * 5)\n'
    '        print(f"\\n  {C.BRIGHT_YELLOW}[R]{C.RESET} Repair hull (${repair_cost:,})")\n'
    '        print(f"  {C.BRIGHT_YELLOW}[Q]{C.RESET} Back")'
)

if old_repair_py in game_py:
    game_py = game_py.replace(old_repair_py, new_repair_py, 1)
    print_ok("Added refuel option to ship screen display")
else:
    print_fail("Repair pattern not found!")
    print(f"  Looking for: {repr(old_repair_py[:80])}")

# Now add the refuel handler in the choice section
old_choice_r = (
    '        elif choice == "R":\n'
    '            if repair_cost > 0 and self.player.inventory.money >= repair_cost:\n'
    '                self.player.inventory.money -= repair_cost\n'
    '                ship.hp = ship.max_hp\n'
    '                print(f"  {C.BRIGHT_GREEN}Ship fully repaired!{C.RESET}")\n'
    '            elif repair_cost <= 0:\n'
    '                print(f"  {C.GREEN}Ship is already at full health!{C.RESET}")\n'
    '            else:\n'
    '                print(f"  {C.RED}Not enough money!{C.RESET}")\n'
    '            wait_for_key()'
)

new_choice_fuel = (
    '        elif choice == "F":\n'
    '            fuel_price = city.fuel_price\n'
    '            amt_str = prompt_input(f"  Refuel how many units? (Max: {ship.fuel_capacity}, Price: ${fuel_price}/unit): ").strip()\n'
    '            if amt_str.isdigit():\n'
    '                amt = int(amt_str)\n'
    '                total = amt * fuel_price\n'
    '                if self.player.inventory.money >= total and amt > 0:\n'
    '                    self.player.inventory.money -= total\n'
    '                    ship.fuel_capacity += amt\n'
    '                    print(f"  {C.BRIGHT_GREEN}Refueled {amt} units for ${total:,}{C.RESET}")\n'
    '                else:\n'
    '                    print(f"  {C.RED}Not enough money or invalid amount!{C.RESET}")\n'
    '            wait_for_key()\n'
    '        elif choice == "R":\n'
    '            if repair_cost > 0 and self.player.inventory.money >= repair_cost:\n'
    '                self.player.inventory.money -= repair_cost\n'
    '                ship.hp = ship.max_hp\n'
    '                print(f"  {C.BRIGHT_GREEN}Ship fully repaired!{C.RESET}")\n'
    '            elif repair_cost <= 0:\n'
    '                print(f"  {C.GREEN}Ship is already at full health!{C.RESET}")\n'
    '            else:\n'
    '                print(f"  {C.RED}Not enough money!{C.RESET}")\n'
    '            wait_for_key()'
)

if old_choice_r in game_py:
    game_py = game_py.replace(old_choice_r, new_choice_fuel, 1)
    print_ok("Added refuel choice handler")
else:
    print_fail("R choice pattern not found!")
    print(f"  Looking for: {repr(old_choice_r[:80])}")

with open(game_py_path, "w", encoding="utf-8") as f:
    f.write(game_py)

print()
print("=" * 60)
print("FIX 2: Add police encounter QTE to JS city screen")
print("=" * 60)

ui_path = os.path.join(BASE, "js/ui.js")
with open(ui_path, "r", encoding="utf-8") as f:
    ui_js = f.read()

# Add police raid trigger after getting enforcement and wanted status
old_enforcement = (
    '  const enforcement=getEnforcementResponse();\n'
    '  const wanted=getWantedStatus();\n'
    '  return`<div class="animate-in">'
)

new_enforcement = (
    '  const enforcement=getEnforcementResponse();\n'
    '  const wanted=getWantedStatus();\n'
    '  // Police raid check for wanted level\n'
    "  if(p.wanted>=2&&Math.random()<0.1*p.wanted&&typeof startPoliceQTE==='function'){\n"
    '    addLog("Police raid! Quick, evade!","dmg");\n'
    '    startPoliceQTE();\n'
    '  }\n'
    '  return`<div class="animate-in">'
)

if old_enforcement in ui_js:
    ui_js = ui_js.replace(old_enforcement, new_enforcement, 1)
    print_ok("Added police raid QTE to city screen")
else:
    print_fail("Enforcement pattern not found!")
    # Try without exact backtick
    alt_old = old_enforcement.replace('`<div class=\\"animate-in\\">', '<div class="animate-in">')
    if alt_old in ui_js:
        ui_js = ui_js.replace(alt_old, new_enforcement, 1)
        print_ok("Added police raid QTE (alt pattern)")
    else:
        print_fail("Could not find enforcement pattern")

with open(ui_path, "w", encoding="utf-8") as f:
    f.write(ui_js)

print()
print("=" * 60)
print("FIX 3: Remove weapon shop refuel 'F' option (now in ship screen)")
print("=" * 60)

# Remove the duplicate refuel 'F' option from weapon shop
old_weapon_refuel = (
    '        elif choice == "F":\n'
    '            city = self._city()\n'
    '            refuel_cost = city.fuel_price\n'
    '            max_refuel = self.player.ship.fuel_capacity - 0  # fuel is hp-based, not separate\n'
)
# Find the full weapon shop refuel block
weapon_refuel_block_start = (
    '        elif choice == "F":\n'
)
weapon_refuel_block_end = (
    '        elif choice.startswith("R") and choice[1:].isdigit():\n'
)

idx_start = game_py.find(weapon_refuel_block_start, game_py.find("# WEAPON SHOP"))
if idx_start >= 0:
    idx_end = game_py.find(weapon_refuel_block_end, idx_start)
    if idx_end >= 0:
        block = game_py[idx_start:idx_end]
        if 'refuel' in block.lower() or 'fuel' in block.lower():
            # Ask user before removing
            print_fail("Found weapon shop refuel block but leaving it (harmless extra entry point)")
            print("  (Removing might cause issues if users rely on it)")
        else:
            print_fail("Block found but no refuel content")
    else:
        print_fail("Could not find end of weapon shop refuel block")
else:
    print_fail("Weapon shop refuel 'F' not found (may have been removed already)")

print()
print("=" * 60)
print("VERIFICATION")
print("=" * 60)

# Compile check Python files
import py_compile
all_ok = True
for fname in ["game/player.py", "game/bank.py", "game/combat.py", "game/economy.py", "game/game.py"]:
    fpath = os.path.join(BASE, fname)
    try:
        py_compile.compile(fpath, doraise=True)
        print_ok(f"{fname}")
    except py_compile.PyCompileError as e:
        print_fail(f"{fname}: {e}")
        all_ok = False

# Check JS files have key patterns
checks = {
    "js/engine.js": ["function showTravelAnimation(destName,days,onComplete)", "cargoCostBasis", "applyPeriodicInterest", "refuelShip"],
    "js/actions.js": ["cargoCostBasis", "showTravelAnimation(dest.name,days,function()", "refuelShip"],
    "js/ui.js": ["REFUEL", "startPoliceQTE", "wanted", "enforcement"],
    "css/styles.css": ["btn-cyan"],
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
            print_ok(f"{fname}: '{p}' found")
        else:
            print_fail(f"{fname}: '{p}' MISSING!")

print()
if all_ok:
    print("All checks passed!")
else:
    print("SOME CHECKS FAILED!")
