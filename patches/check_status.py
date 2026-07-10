"""Check status of all changes made."""
import os

files = {
    'js/data.js': ['cargoCostBasis', 'lastLoanPaymentDay', '.44 Magnum'],
    'js/engine.js': ['cargoCostBasis', 'applyPeriodicInterest', 'refuelShip', 'showTravelAnimation'],
    'js/actions.js': ['cargoCostBasis', 'sellProduct', 'refuelShip', 'showTravelAnimation', 'doTravel'],
    'js/ui.js': ['REFUEL', 'refuelShip', 'showTravelAnimation', 'wantedLevel', 'moveToCity'],
    'css/styles.css': ['btn-cyan'],
}

missing = []
for fname, patterns in files.items():
    if not os.path.exists(fname):
        print(f'MISSING FILE: {fname}')
        missing.append(fname)
        continue
    with open(fname, 'r', encoding='utf-8') as f:
        c = f.read()
    print(f'--- {fname} ({len(c)} chars) ---')
    for p in patterns:
        found = p in c
        print(f'  {"[OK]" if found else "[MISS]"} {p}')
    print()

# Check Python files
py_files = ['game/player.py', 'game/bank.py', 'game/combat.py', 'game/economy.py', 'game/game.py']
for fname in py_files:
    with open(fname, 'r', encoding='utf-8') as f:
        c = f.read()
    if 'game/game.py' in fname:
        print(f'--- {fname} ({len(c)} chars) - showing key patterns ---')
        for p in ['add_cargo(product.name, qty, buy_price)', 'get_cost_basis', 'remove_cargo(product.name, qty, sell_price)', 'total_profit += profit', 'refuel', 'POLICE', 'wanted_level >= 2']:
            found = p in c
            print(f'  {"[OK]" if found else "[MISS]"} {p}')
    else:
        print(f'--- {fname} exists: OK ---')
    print()
