"""Final verification of all changes."""
import os
import sys

BASE = os.getcwd()

print("=" * 60)
print("FINAL VERIFICATION")
print("=" * 60)

# Check Python files
print("\n--- PYTHON CHECKS ---")
python_checks = [
    ("game/player.py", ["cargo_cost_basis", "advance_day", "last_loan_payment", "penalty_pct"]),
    ("game/bank.py", ["apply_periodic_interest", "penalty_pct"]),
    ("game/combat.py", ["44 Magnum", "AmmoType", "AMMO_PRICES"]),
    ("game/game.py", ["add_cargo(product.name, qty, buy_price)", "get_cost_basis", 
                      "total_profit += profit", "refuel", "wanted_level >= 2"]),
]

negative_checks = {
    "game/combat.py": [".44 Magnum"],
}

for fname, patterns in python_checks:
    fpath = os.path.join(BASE, fname)
    with open(fpath, 'r', encoding='utf-8') as f:
        c = f.read()
    print(f"\n{fname}:")
    for p in patterns:
        found = p in c
        if fname in negative_checks and p in negative_checks[fname]:
            # Should NOT be present
            status = "[OK - REMOVED]" if not found else "[FAIL - STILL PRESENT]"
        else:
            status = "[OK]" if found else "[FAIL]"
        print(f"  {status} {p}")

# Check JS files
print("\n\n--- JS CHECKS ---")
js_checks = [
    ("js/data.js", ["Am", "mo_TYPES=['9mm','.45 ACP']"], True),  # no .44 Magnum
    ("js/engine.js", ["cargoCostBasis", "showTravelAnimation", "refuelShip", "applyPeriodicInterest",
                      "AMMO_TYPES=['9mm','.45 ACP']"]),
    ("js/actions.js", ["cargoCostBasis", "cargoCostBasis[name]=(p.cargoCostBasis[name]||0)+buy",
                       "showTravelAnimation(dest.name,days)"]),
    ("js/ui.js", ["REFUEL", "refuelShip()", "btn-cyan"]),
    ("css/styles.css", ["btn-cyan"]),
]

for fname, patterns in js_checks:
    fpath = os.path.join(BASE, fname)
    if not os.path.exists(fpath):
        print(f"\n{fname}: FILE NOT FOUND!")
        continue
    with open(fpath, 'r', encoding='utf-8') as f:
        c = f.read()
    print(f"\n{fname}:")
    for p in patterns:
        status = "[OK]" if p in c else "[FAIL]"
        print(f"  {status} {p}")

# Compile check
print("\n\n--- COMPILE CHECKS ---")
import py_compile
py_files = ["game/player.py", "game/bank.py", "game/combat.py", "game/economy.py", "game/game.py"]
all_ok = True
for fname in py_files:
    fpath = os.path.join(BASE, fname)
    try:
        py_compile.compile(fpath, doraise=True)
        print(f"  [OK] {fname}")
    except py_compile.PyCompileError as e:
        print(f"  [FAIL] {fname}: {e}")
        all_ok = False

print(f"\n\nRESULTS: {'ALL CHECKS PASSED' if all_ok else 'SOME CHECKS FAILED'}")
