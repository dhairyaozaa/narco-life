"""
Wire up anti-farming counters to all calculate_buy_price / calculate_sell_price calls.
Adds helper methods and updates call sites.
"""
import re

# Read game.py
with open("game/game.py", "r", encoding="utf-8") as f:
    src = f.read()

# 1. Add helper methods after __init__ (before run method)
helper_methods = '''
    def _get_recent_purchases(self, product_name):
        """Get recent purchase count for this product in current city."""
        cid = self.player.current_city_id if self.player else -1
        return self._recent_purchases.get(cid, {}).get(product_name, 0)
    
    def _get_recent_sales(self, product_name):
        """Get recent sale count for this product in current city."""
        cid = self.player.current_city_id if self.player else -1
        return self._recent_sales.get(cid, {}).get(product_name, 0)
    
    def _pass_recent_purchases(self):
        """Get recent purchases for current city as simple int count (sum across products)."""
        cid = self.player.current_city_id if self.player else -1
        return sum(self._recent_purchases.get(cid, {}).values())
    
    def _pass_recent_sales(self):
        """Get recent sales for current city as simple int count."""
        cid = self.player.current_city_id if self.player else -1
        return sum(self._recent_sales.get(cid, {}).values())
'''

# Insert helper methods after the __init__ method (after self._market_search line)
helper_insertion = 'self._market_search = ""  # Text search for product names'
src = src.replace(helper_insertion, helper_insertion + helper_methods)

# 2. Update _screen_market - lines that call calculate_buy_price/calculate_sell_price
# Market display prices (current city only)
count = 0

# Replace calculate_buy_price calls that don't have recent_purchases param
# Pattern: calculate_buy_price(city, pname, self.player.skills.negotiation, self.player.skills.business)
# We need to add , self._pass_recent_purchases() for buy price, and , self._pass_recent_sales() for sell price

# Market screen - buy_price calculation
old1 = "buy_price = calculate_buy_price(city, pname, self.player.skills.negotiation, self.player.skills.business)"
new1 = "buy_price = calculate_buy_price(city, pname, self.player.skills.negotiation, self.player.skills.business, self._pass_recent_purchases())"
if old1 in src:
    src = src.replace(old1, new1)
    count += 1
    print(f"[OK] Market buy_price wired")
else:
    print(f"[WARN] Market buy_price pattern not found")

# Market screen - sell_price calculation
old2 = "sell_price = calculate_sell_price(city, pname, self.player.skills.negotiation, self.player.skills.business)"
new2 = "sell_price = calculate_sell_price(city, pname, self.player.skills.negotiation, self.player.skills.business, self._pass_recent_sales())"
if old2 in src:
    src = src.replace(old2, new2)
    count += 1
    print(f"[OK] Market sell_price wired")
else:
    print(f"[WARN] Market sell_price pattern not found")

# However, we need to be careful - the pattern appears multiple times. We need to be specific.
# The old2 pattern appears many times. Let me use a different approach - replace only specific occurrences.

# Let me be more careful. The _screen_market has:
#   buy_price = calculate_buy_price(city, pname, self.player.skills.negotiation, self.player.skills.business)
#   sell_price = calculate_sell_price(city, pname, self.player.skills.negotiation, self.player.skills.business)
# _screen_black_market has:
#   bm_price = calculate_buy_price(city, pname, self.player.skills.negotiation, self.player.skills.business)
#   bm_sell = calculate_sell_price(city, pname, self.player.skills.negotiation, self.player.skills.business)
# _screen_route_planner has:
#   buy_price = calculate_buy_price(city, pname, self.player.skills.negotiation, self.player.skills.business)
#   sp = calculate_sell_price(c, pname, self.player.skills.negotiation, self.player.skills.business)
#   buy_here = calculate_buy_price(city, pname, self.player.skills.negotiation, self.player.skills.business)
#   sell_there = calculate_sell_price(dest, pname, self.player.skills.negotiation, self.player.skills.business)
# _travel_to:
#   buy_price = calculate_buy_price(self._city(), pname, self.player.skills.negotiation, self.player.skills.business)
#   sell_price = calculate_sell_price(destination, pname, self.player.skills.negotiation, self.player.skills.business)

# Actually let me just replace ALL instances of the base pattern. The economy functions have defaults,
# so passing an extra arg is always safe.

# But some calls are for OTHER cities (route planning, market preview), where recent trades in
# the current city shouldn't affect displayed prices for other cities. For those, the default 0 is fine.

# Strategy: I'll replace pattern by pattern, being careful about context.
# The key insight is: calls using `city` (current city) should get recent_trades.
# Calls using other cities (c, dest, destination, etc.) should get 0 (default).

# Let me re-do this more carefully by reading the file and finding specific context.

# Actually, the simplest correct approach: just replace ALL calls that use `city` (not `self._city()`)
# with the recent trades for the current city.

# Let me roll back and do targeted replacements.

# First, undo the generic replacements
src = src.replace(old1, "buy_price = calculate_buy_price(city, pname, self.player.skills.negotiation, self.player.skills.business)")
src = src.replace(old2, "sell_price = calculate_sell_price(city, pname, self.player.skills.negotiation, self.player.skills.business)")

# Now let me read the file and find all lines with calculate_buy_price and calculate_sell_price
# to understand the context of each one.

# Read lines
lines = src.split('\n')
buy_call_lines = []
sell_call_lines = []
for i, line in enumerate(lines):
    stripped = line.strip()
    if 'calculate_buy_price(' in stripped:
        buy_call_lines.append((i, stripped))
    if 'calculate_sell_price(' in stripped:
        sell_call_lines.append((i, stripped))

print(f"\nFound {len(buy_call_lines)} calculate_buy_price calls:")
for i, (ln, text) in enumerate(buy_call_lines):
    print(f"  Line ~{ln+1}: {text[:100]}")

print(f"\nFound {len(sell_call_lines)} calculate_sell_price calls:")
for i, (ln, text) in enumerate(sell_call_lines):
    print(f"  Line ~{ln+1}: {text[:100]}")

# Now write to a separate analysis file so we can decide which to update
with open("patches/farming_call_sites.txt", "w") as f:
    f.write("BUY PRICE CALLS:\n")
    for ln, text in buy_call_lines:
        f.write(f"  Line ~{ln+1}: {text}\n")
    f.write("\nSELL PRICE CALLS:\n")
    for ln, text in sell_call_lines:
        f.write(f"  Line ~{ln+1}: {text}\n")

# Now restore original and let the main script do targeted replacements
print(f"\nAnalysis written to patches/farming_call_sites.txt")
print("Run the main patch script for targeted replacements.")
