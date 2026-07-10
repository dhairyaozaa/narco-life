"""Apply remaining Python patches to game/game.py."""
import os, sys

base = r'C:\Users\admin\Desktop\narcolife'
filepath = os.path.join(base, 'game', 'game.py')

with open(filepath, 'r', encoding='utf-8') as f:
    c = f.read()

count = 0

# 1. Update city screen action description for ship
old = '("6", "\U0001f6a2 Ship", "Upgrade and repair your ship")'
new = '("6", "\U0001f6a2 Ship", "Upgrade, repair, and refuel your ship")'
if old in c:
    c = c.replace(old, new, 1); count += 1
    print('1. Ship action text updated')
else:
    print('1. Ship action text NOT FOUND')

# 2. Add police raid check before actions in city screen
old = """        print()
        print(f"  {C.BOLD}{C.BRIGHT_WHITE}ACTIONS:{C.RESET}")"""
new = """        # Police raid check for wanted level
        if self.player.wanted_level >= 2:
            print(f"  {C.RED}{C.BOLD}\U0001f6a8 POLICE RAID WARNING!{C.RESET}")
            print(f"  {C.RED}Your wanted level ({self.player.wanted_level} stars) has attracted police attention!{C.RESET}")
            if random.random() < 0.1 * self.player.wanted_level:
                print(f"  {C.RED}Police are raiding this town! Quick, avoid them!{C.RESET}")
                skill_bonus = self.player.skills.navigation + self.player.skills.combat
                qte_result = trigger_cop_qte(self.player.heat, skill_bonus)
                if qte_result["triggered"]:
                    if qte_result["penalty_money"] > 0:
                        self.player.inventory.money = max(0, self.player.inventory.money - qte_result["penalty_money"])
                    if qte_result["heat_gain"] != 0:
                        self.player.add_heat(qte_result["heat_gain"])
                    if qte_result["confiscate"]:
                        print(f"  {C.RED}Some illegal goods confiscated!{C.RESET}")
        
        print()
        print(f"  {C.BOLD}{C.BRIGHT_WHITE}ACTIONS:{C.RESET}")"""
if old in c:
    c = c.replace(old, new, 1); count += 1
    print('2. Police raid check added')
else:
    print('2. Police raid NOT FOUND')

# 3. Update buy message to show cost basis (the _buy_product function)
old = """        print(f"  {C.BRIGHT_GREEN}Bought {qty}x {product.name} for ${total_cost:,}{C.RESET}")
        wait_for_key()

    # ─── WEAPON SHOP"""
new = """        print(f"  {C.BRIGHT_GREEN}Bought {qty}x {product.name} for ${total_cost:,}{C.RESET}")
        print(f"  {C.DIM}Cost basis: ${self.player.inventory.get_cost_basis(product.name):,}/unit{C.RESET}")
        wait_for_key()

    # ─── WEAPON SHOP"""
if old in c:
    c = c.replace(old, new, 1); count += 1
    print('3. Buy message updated')
else:
    print('3. Buy message NOT FOUND')

# 4. Add refuel to ship screen - find the section after repair
old = """        print(f"  {C.BRIGHT_GREEN}Equipped {self.player.inventory.weapons[idx].weapon_def.name}{C.RESET}")
                wait_for_key()
        elif choice.startswith("R") and choice[1:].isdigit():"""
new = """        print(f"  {C.BRIGHT_GREEN}Equipped {self.player.inventory.weapons[idx].weapon_def.name}{C.RESET}")
                wait_for_key()
        elif choice == "F":
            city = self._city()
            refuel_cost = city.fuel_price
            max_refuel = self.player.ship.fuel_capacity - 0  # fuel is hp-based, not separate
            if self.player.ship.fuel_capacity < 0:
                print(f"  {C.RED}Fuel system not available in this city!{C.RESET}")
            else:
                amt_str = prompt_input(f"  Refuel how many units? (Max: {self.player.ship.fuel_capacity}, Price: ${refuel_cost}/unit): ").strip()
                if amt_str.isdigit():
                    amt = int(amt_str)
                    total = amt * refuel_cost
                    if self.player.inventory.money >= total and amt > 0:
                        self.player.inventory.money -= total
                        self.player.ship.fuel_capacity += amt
                        print(f"  {C.BRIGHT_GREEN}Refueled {amt} units for ${total:,}{C.RESET}")
                    else:
                        print(f"  {C.RED}Not enough money or invalid amount!{C.RESET}")
                    wait_for_key()
        elif choice.startswith("R") and choice[1:].isdigit():"""
if old in c:
    c = c.replace(old, new, 1); count += 1
    print('4. Refuel option added')
else:
    print('4. Refuel NOT FOUND')

with open(filepath, 'w', encoding='utf-8') as f:
    f.write(c)

print(f'\ngame.py: {count}/4 patches applied')
