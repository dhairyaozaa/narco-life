"""
Wire up anti-farming counters to specific calculate_buy_price / calculate_sell_price calls.
Only current-city calls get the penalty (not route planning or market preview for other cities).
"""
count = 0

with open("game/game.py", "r", encoding="utf-8") as f:
    src = f.read()

# ─── 1. MARKET SCREEN (current city display) ─────────────────────
# Context: products.append((product, buy_price, sell_price, availability, owned))
# Only the lines that are immediately before `owned = self.player.inventory.cargo.get(pname, 0)`

# Market buy price (first occurrence in _screen_market)
market_buy = '''            if product and product.legal:  # Only show legal items in regular market
                availability = get_market_availability(city, pname)
                buy_price = calculate_buy_price(city, pname, self.player.skills.negotiation, self.player.skills.business)
                sell_price = calculate_sell_price(city, pname, self.player.skills.negotiation, self.player.skills.business)
                owned = self.player.inventory.cargo.get(pname, 0)'''

market_buy_new = '''            if product and product.legal:  # Only show legal items in regular market
                availability = get_market_availability(city, pname)
                rp = self._pass_recent_purchases()
                rs = self._pass_recent_sales()
                buy_price = calculate_buy_price(city, pname, self.player.skills.negotiation, self.player.skills.business, rp)
                sell_price = calculate_sell_price(city, pname, self.player.skills.negotiation, self.player.skills.business, rs)
                owned = self.player.inventory.cargo.get(pname, 0)'''

if market_buy in src:
    src = src.replace(market_buy, market_buy_new)
    count += 1
    print("[OK] Market screen prices wired")
else:
    print("[WARN] Market screen price pattern not found")

# ─── 2. BLACK MARKET SCREEN (current city display) ───────────────
bm_buy = '''                bm_price = calculate_buy_price(city, pname, self.player.skills.negotiation, self.player.skills.business)
                bm_sell = calculate_sell_price(city, pname, self.player.skills.negotiation, self.player.skills.business)
                availability = get_market_availability(city, pname)'''

bm_buy_new = '''                bm_rp = self._pass_recent_purchases()
                bm_rs = self._pass_recent_sales()
                bm_price = calculate_buy_price(city, pname, self.player.skills.negotiation, self.player.skills.business, bm_rp)
                bm_sell = calculate_sell_price(city, pname, self.player.skills.negotiation, self.player.skills.business, bm_rs)
                availability = get_market_availability(city, pname)'''

if bm_buy in src:
    src = src.replace(bm_buy, bm_buy_new)
    count += 1
    print("[OK] Black Market prices wired")
else:
    print("[WARN] Black Market price pattern not found")

# ─── 3. ROUTE PLANNER - cargo valuation (current city buy price) ─
# Context: inside for pname, qty in self.player.inventory.cargo.items():
#             buy_price = calculate_buy_price(city, pname, ...)
#             # Find best sell price
route_buy = '''                buy_price = calculate_buy_price(city, pname, self.player.skills.negotiation, self.player.skills.business)
                # Find best sell price'''

route_buy_new = '''                rp = self._pass_recent_purchases()
                buy_price = calculate_buy_price(city, pname, self.player.skills.negotiation, self.player.skills.business, rp)
                # Find best sell price'''

if route_buy in src:
    src = src.replace(route_buy, route_buy_new)
    count += 1
    print("[OK] Route planner cargo valuation wired")
else:
    print("[WARN] Route planner cargo valuation pattern not found - trying alternative")
    # Try simpler pattern
    route_buy2 = '''                buy_price = calculate_buy_price(city, pname, self.player.skills.negotiation, self.player.skills.business)
                # Find best sell price for each item through all cities'''
    if route_buy2 in src:
        src = src.replace(route_buy2, route_buy_new)
        count += 1
        print("[OK] Route planner cargo valuation wired (alt)")
    else:
        print("[WARN] Route planner cargo valuation alt pattern not found")

# ─── 4. ROUTE PLANNER - profit calc (current city buy) ──────────
# Context: buy_here = calculate_buy_price(city, pname, ...)
# Followed by sell_there = calculate_sell_price(dest, pname, ...)
route_buy_here = '''                buy_here = calculate_buy_price(city, pname, self.player.skills.negotiation, self.player.skills.business)
                sell_there = calculate_sell_price(dest, pname, self.player.skills.negotiation, self.player.skills.business)'''

route_buy_here_new = '''                buy_here_rp = self._pass_recent_purchases()
                buy_here = calculate_buy_price(city, pname, self.player.skills.negotiation, self.player.skills.business, buy_here_rp)
                sell_there = calculate_sell_price(dest, pname, self.player.skills.negotiation, self.player.skills.business)'''

if route_buy_here in src:
    src = src.replace(route_buy_here, route_buy_here_new)
    count += 1
    print("[OK] Route planner profit calc wired")
else:
    print("[WARN] Route planner profit calc pattern not found")

# ─── 5. TRAVEL - cargo profit valuation (current city buy) ──────
# Context: buy_price = calculate_buy_price(self._city(), pname, ...)
# Followed by sell_price = calculate_sell_price(destination, pname, ...)
travel_buy = '''                buy_price = calculate_buy_price(self._city(), pname, self.player.skills.negotiation, self.player.skills.business)
                sell_price = calculate_sell_price(destination, pname, self.player.skills.negotiation, self.player.skills.business)'''

travel_buy_new = '''                rp = self._pass_recent_purchases()
                buy_price = calculate_buy_price(self._city(), pname, self.player.skills.negotiation, self.player.skills.business, rp)
                sell_price = calculate_sell_price(destination, pname, self.player.skills.negotiation, self.player.skills.business)'''

if travel_buy in src:
    src = src.replace(travel_buy, travel_buy_new)
    count += 1
    print("[OK] Travel cargo profit wired")
else:
    print("[WARN] Travel cargo profit pattern not found")

# ─── 6. MARKET INTELLIGENCE - current city buy price ─────────────
# Context: bought_at = calculate_buy_price(current_city, pname, ...)
intel_buy = '''                bought_at = calculate_buy_price(current_city, pname, self.player.skills.negotiation, self.player.skills.business)'''

intel_buy_new = '''                bought_at_rp = self._pass_recent_purchases()
                bought_at = calculate_buy_price(current_city, pname, self.player.skills.negotiation, self.player.skills.business, bought_at_rp)'''

if intel_buy in src:
    src = src.replace(intel_buy, intel_buy_new)
    count += 1
    print("[OK] Market intelligence current city buy wired")
else:
    print("[WARN] Market intelligence buy pattern not found")

print(f"\nTotal: {count} replacements applied")

with open("game/game.py", "w", encoding="utf-8", newline="\n") as f:
    f.write(src)

print("[DONE] game.py updated")
