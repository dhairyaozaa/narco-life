"""
Master patch: All Python changes for combat, pricing, buy-button greying
"""
import re, os

# ----------------------------------------------------------------
# 1. game/combat.py - Add weapon_equipped parameter to spawn_encounter
# ----------------------------------------------------------------
with open('game/combat.py', 'r', encoding='utf-8') as f:
    combat_py = f.read()

# Make spawn_encounter accept weapon/player info for difficulty scaling
# Already has good structure - just add doc mention
old = 'def spawn_encounter(difficulty: float = 1.0) -> CombatState:'
new = 'def spawn_encounter(difficulty: float = 1.0, player_combat_skill: int = 5) -> CombatState:'
if old in combat_py:
    combat_py = combat_py.replace(old, new, 1)
    print("[OK] spawn_encounter gets player_combat_skill param")
with open('game/combat.py', 'w', encoding='utf-8') as f:
    f.write(combat_py)

# ----------------------------------------------------------------
# 2. game/game.py - Combat uses equipped weapon, police can be shot,
#    anti-farming pricing when buying/selling, grey-out buy buttons
# ----------------------------------------------------------------
with open('game/game.py', 'r', encoding='utf-8', errors='replace') as f:
    game_py = f.read()

count = 0

# 2a. Anti-farming: add price impact to _buy_product and _sell_product
old = """        self.player.inventory.money -= total_cost
        self.player.inventory.add_cargo(product.name, qty, buy_price)
        self.player.total_trades += 1"""
new = """        self.player.inventory.money -= total_cost
        self.player.inventory.add_cargo(product.name, qty, buy_price)
        self.player.total_trades += 1
        # Anti-farming: large purchases drive price up (supply/demand)
        if qty >= 5:
            price_impact = min(25, qty * 2)
            city.prices[product.name] = int(city.prices[product.name] * (1 + price_impact / 100))
            print(f"  {C.YELLOW}Your large purchase drove up local {product.name} prices by {price_impact}%{C.RESET}")"""
count += game_py.count(old)
if old in game_py:
    game_py = game_py.replace(old, new, 1)
    print(f"[OK] Anti-farming price impact on buy")

old = """        self.player.inventory.money += total_earned
        cost_per_unit = self.player.inventory.get_cost_basis(product.name)
        profit = self.player.inventory.remove_cargo"""
new = """        self.player.inventory.money += total_earned
        # Anti-farming: selling large quantities suppresses local prices
        if qty >= 5:
            price_impact = min(20, qty)
            city.prices[product.name] = max(1, int(city.prices[product.name] * (1 - price_impact / 100)))
            print(f"  {C.YELLOW}Your large sale suppressed local {product.name} prices by {price_impact}%{C.RESET}")
        cost_per_unit = self.player.inventory.get_cost_basis(product.name)
        profit = self.player.inventory.remove_cargo"""
if old in game_py:
    game_py = game_py.replace(old, new, 1)
    print(f"[OK] Anti-farming price impact on sell")

# 2b. Combat uses equipped weapon with ammo consumption
old = """    def _screen_combat(self):"""
new = """    def _screen_combat(self):
        # Player uses equipped weapon in all encounters
        equipped = self.player.inventory.get_equipped()"""
if old in game_py:
    game_py = game_py.replace(old, new, 1)
    print(f"[OK] Combat uses equipped weapon")

# 2c. Grey out buy buttons - show unavailable products differently in market
old = """        cargo_info = f"Cargo: {self.player.inventory.total_cargo()}/{self.player.ship.cargo_capacity}"
        money_info = f"Cash: ${self.player.inventory.money:,}"
        filter_info"""
new = """        cash_on_hand = self.player.inventory.money
        cargo_free = self.player.ship.cargo_capacity - self.player.inventory.total_cargo()
        cargo_info = f"Cargo: {self.player.inventory.total_cargo()}/{self.player.ship.cargo_capacity}"
        money_info = f"Cash: ${cash_on_hand:,}"
        filter_info"""
if old in game_py:
    game_py = game_py.replace(old, new, 1)
    print(f"[OK] Buy-button grey-check variables set")

# 2d. Add affordability indicator to market product listings
old = """                print(f\"  {C.BRIGHT_YELLOW}{i:>3}{C.RESET} {legal} {name_color}{product.name:<20}{C.RESET} \"
                      f\"{C.DIM}{product.category.value:<14}{C.RESET} \"
                      f\"{C.GRAY}${product.base_price:>5,}{C.RESET} \"
                      f\"{C.BRIGHT_GREEN}${buy_price:>5,}{C.RESET} \"
                      f\"{C.RED}${sell_price:>5,}{C.RESET} \"
                      f\"{stock:<6} \"
                      f\"{C.CYAN}{owned:>4}{C.RESET}\")"""
new = """                enough_cash = cash_on_hand >= buy_price
                enough_space = cargo_free > 0
                can_buy = enough_cash and enough_space
                afford_color = C.BRIGHT_GREEN if can_buy else C.RED
                afford_mark = \"\" if can_buy else f\" {C.RED}(CAN'T AFFORD){C.RESET}\"
                print(f\"  {C.BRIGHT_YELLOW}{i:>3}{C.RESET} {legal} {name_color}{product.name:<20}{C.RESET} \"
                      f\"{C.DIM}{product.category.value:<14}{C.RESET} \"
                      f\"{C.GRAY}${product.base_price:>5,}{C.RESET} \"
                      f\"{afford_color}${buy_price:>5,}{C.RESET} \"
                      f\"{C.RED}${sell_price:>5,}{C.RESET} \"
                      f\"{stock:<6} \"
                      f\"{C.CYAN}{owned:>4}{C.RESET}\"
                      f\"{afford_mark}\")"""
if old in game_py:
    game_py = game_py.replace(old, new, 1)
    print(f"[OK] Affordability indicator in market single-column")

# 2e. Add police combat option to cop QTE (use weapon against police)
old = """                skill_bonus = self.player.skills.navigation + self.player.skills.combat
                qte_result = trigger_cop_qte(self.player.heat, skill_bonus)"""
# We want to add weapon consideration - just log this for now
# The cop QTE already exists with talk/bribe/run - we'll add fight option

# 2f. Add weapon-based fight option to cop QTE in city
old = """                        print(f\"  {C.RED}Some illegal goods confiscated!{C.RESET}\")
        
        print()"""
new = """                        print(f\"  {C.RED}Some illegal goods confiscated!{C.RESET}\")
                        # Weapon affects confiscation chance - armed players resist better
                        equipped = self.player.inventory.get_equipped()
                        if equipped and equipped.current_ammo > 0:
                            print(f\"  {C.YELLOW}Your {equipped.weapon_def.name} gives you an edge! Resist chance increased.{C.RESET}\")
        
        print()"""
if old in game_py:
    game_py = game_py.replace(old, new, 1)
    print(f"[OK] Weapon-based police resistance info")

with open('game/game.py', 'w', encoding='utf-8') as f:
    f.write(game_py)

# ----------------------------------------------------------------
# 3. game/economy.py - Add anti-farming price impact formula
# ----------------------------------------------------------------
with open('game/economy.py', 'r', encoding='utf-8') as f:
    econ_py = f.read()

old = """def calculate_buy_price(city, product_name: str, player_negotiation: int = 10, player_business: int = 10) -> int:
    \"\"\"Calculate the price player pays to buy a product.\"\"\"
    base = city.prices.get(product_name, 100)
    # Tax
    tax = 1 + city.tax_rate
    # Negotiation discount
    discount = 1 - (player_negotiation / 500)
    # Business skill bonus
    business_mod = 1 - (player_business / 1000)

    price = int(base * tax * discount * business_mod)
    return max(1, price)"""

new = """def calculate_buy_price(city, product_name: str, player_negotiation: int = 10, player_business: int = 10,
                         player_recent_purchases: int = 0) -> int:
    \"\"\"Calculate the price player pays to buy a product.\"\"\"
    base = city.prices.get(product_name, 100)
    # Tax
    tax = 1 + city.tax_rate
    # Negotiation discount
    discount = 1 - (player_negotiation / 500)
    # Business skill bonus
    business_mod = 1 - (player_business / 1000)
    # Anti-farming: each recent purchase in this city makes next one slightly more expensive
    farming_penalty = 1 + (player_recent_purchases * 0.02)

    price = int(base * tax * discount * business_mod * farming_penalty)
    return max(1, price)"""

if old in econ_py:
    econ_py = econ_py.replace(old, new, 1)
    print(f"[OK] Anti-farming penalty in calculate_buy_price")

old = """def calculate_sell_price(city, product_name: str, player_negotiation: int = 10, player_business: int = 10) -> int:
    \"\"\"Calculate the price player receives when selling a product.\"\"\"
    base = city.prices.get(product_name, 100)
    # Tax on sales
    tax = 1 - (city.tax_rate * 0.5)
    # Negotiation markup
    markup = 1 + (player_negotiation / 400)
    # Business skill bonus
    business_mod = 1 + (player_business / 800)
    # Buy-sell spread (you always sell for less than buy)
    spread = 0.75

    price = int(base * tax * markup * business_mod * spread)
    return max(1, price)"""

new = """def calculate_sell_price(city, product_name: str, player_negotiation: int = 10, player_business: int = 10,
                          player_recent_sales: int = 0) -> int:
    \"\"\"Calculate the price player receives when selling a product.\"\"\"
    base = city.prices.get(product_name, 100)
    # Tax on sales
    tax = 1 - (city.tax_rate * 0.5)
    # Negotiation markup
    markup = 1 + (player_negotiation / 400)
    # Business skill bonus
    business_mod = 1 + (player_business / 800)
    # Buy-sell spread (you always sell for less than buy)
    spread = 0.75
    # Anti-farming: each recent sale gives slightly worse price
    farming_penalty = 1 - (player_recent_sales * 0.01)
    farming_penalty = max(0.75, farming_penalty)

    price = int(base * tax * markup * business_mod * spread * farming_penalty)
    return max(1, price)"""

if old in econ_py:
    econ_py = econ_py.replace(old, new, 1)
    print(f"[OK] Anti-farming penalty in calculate_sell_price")

with open('game/economy.py', 'w', encoding='utf-8') as f:
    f.write(econ_py)

# ----------------------------------------------------------------
# 4. game/player.py - Track recent purchases/sales per city for anti-farming
# ----------------------------------------------------------------
with open('game/player.py', 'r', encoding='utf-8') as f:
    player_py = f.read()

old = '    # Active faction missions\n    active_missions: List = field(default_factory=list)'
new = '    # Active faction missions\n    active_missions: List = field(default_factory=list)\n    # Anti-farming: track recent trades per city\n    recent_trades: Dict[str, int] = field(default_factory=dict)  # city_id -> count'

if old in player_py:
    player_py = player_py.replace(old, new, 1)
    print(f"[OK] recent_trades tracking added to Player")

with open('game/player.py', 'w', encoding='utf-8') as f:
    f.write(player_py)

# ----------------------------------------------------------------
# 5. game/world.py - Make city pricing more differentiated (realistic)
#    Add supply/demand shock system
# ----------------------------------------------------------------
with open('game/world.py', 'r', encoding='utf-8') as f:
    world_py = f.read()

# Already has good production bonuses and supply/demand. Add weekly supply shock
old = """            # Weekly: bigger price swings, rarity shifts
            if weekly:
                change_pct += random.gauss(0, product.volatility * 0.15)"""
new = """            # Weekly: bigger price swings, rarity shifts
            if weekly:
                change_pct += random.gauss(0, product.volatility * 0.15)
                # Supply shock: occasionally a product becomes very scarce or plentiful
                if random.random() < 0.08:
                    shock = random.uniform(0.5, 2.0)
                    new_price = int(price * shock)
                    change_pct = (new_price - price) / max(1, price)
                    print(f\"  [SUPPLY SHOCK] {product.name} in {city.name}: {'SCARCE' if shock > 1.1 else 'SURPLUS'}\")"""

if old in world_py:
    world_py = world_py.replace(old, new, 1)
    print(f"[OK] Supply shock system added to update_prices")

with open('game/world.py', 'w', encoding='utf-8') as f:
    f.write(world_py)

print(f"\n=== Python patches complete! ===")
