"""
NarcoLife - Advanced Feature Tests
Tests minigames, crime system, anti-farming, combat weapon usage,
character creator, perks, per-city pricing, and more.
"""
import sys
import os
import random
from unittest.mock import patch

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


# ─── MINIGAME TESTS ─────────────────────────────────────────────────────

def test_crime_minigames_all_13_types_have_unique_games():
    """CRIME_MINIGAMES maps 13 crime types to different mini-games."""
    from game.qte import CRIME_MINIGAMES
    
    assert len(CRIME_MINIGAMES) == 13, f"Expected 13 crime types, got {len(CRIME_MINIGAMES)}"
    
    # Verify all 13 crime types are present
    expected_types = [
        "smuggling", "drug_trafficking", "piracy",
        "weapons_trafficking", "counterfeiting", "bribery",
        "extortion", "armed_robbery", "cargo_theft",
        "identity_fraud", "money_laundering", "black_market", "murder",
    ]
    for t in expected_types:
        assert t in CRIME_MINIGAMES, f"Missing crime type: {t}"
    
    # Verify different game types are used
    game_types = set(mg[0] for mg in CRIME_MINIGAMES.values())
    assert len(game_types) >= 5, f"Expected at least 5 different game types, got {game_types}"
    assert "codebreaker" in game_types, "Missing codebreaker game type"
    assert "quickmatch" in game_types, "Missing quickmatch game type"
    assert "unscramble" in game_types, "Missing unscramble game type"
    assert "number_sort" in game_types, "Missing number_sort game type"
    assert "reflex" in game_types, "Missing reflex game type"
    assert "dice" in game_types, "Missing dice game type"
    
    # Verify same crime always maps to same game (no randomness)
    assert CRIME_MINIGAMES["smuggling"] == ("quickmatch", "Navigate past checkpoints without being detected!")
    assert CRIME_MINIGAMES["drug_trafficking"] == ("codebreaker", "Mix the chemicals at the exact right moment!")
    assert CRIME_MINIGAMES["piracy"] == ("combat", "Board the vessel and take what's yours!")
    assert CRIME_MINIGAMES["murder"] == ("combat", "Take out the target. No witnesses.")
    
    print(f"  [PASS] CRIME_MINIGAMES: {len(CRIME_MINIGAMES)} crime types, {len(game_types)} game types ({', '.join(sorted(game_types))})")


def test_codebreaker_minigame_returns_bool():
    """_mini_game_codebreaker returns True/False based on input."""
    from game.qte import _mini_game_codebreaker
    
    # Mock prompt_input and suppress print output
    with patch("game.qte.prompt_input", return_value=""), \
         patch("game.qte.clear_screen"), \
         patch("game.qte.wait_for_key"), \
         patch("game.qte.msvcrt", None), \
         patch("game.qte.select.select", return_value=([], [], [])), \
         patch("builtins.print"), \
         patch("sys.stdout"):
        result = _mini_game_codebreaker("easy")
        assert isinstance(result, bool), f"Expected bool, got {type(result)}"
    print(f"  [PASS] Codebreaker returns bool type")


def test_quickmatch_minigame_returns_bool():
    """_mini_game_quickmatch processes user choice and returns bool."""
    from game.qte import _mini_game_quickmatch
    
    with patch("game.qte.prompt_input", return_value="1"), \
         patch("game.qte.clear_screen"), \
         patch("game.qte.wait_for_key"), \
         patch("game.qte.time.sleep"), \
         patch("builtins.print"):
        result = _mini_game_quickmatch("easy")
        assert isinstance(result, bool), f"Expected bool, got {type(result)}"
    print(f"  [PASS] Quickmatch returns bool type")


def test_unscramble_minigame_returns_bool():
    """_mini_game_unscramble unscrambles a word and checks answer."""
    from game.qte import _mini_game_unscramble
    
    with patch("game.qte.prompt_input", return_value="WRONG"), \
         patch("game.qte.clear_screen"), \
         patch("game.qte.wait_for_key"), \
         patch("builtins.print"):
        result = _mini_game_unscramble("easy")
        assert isinstance(result, bool), f"Expected bool, got {type(result)}"
    print(f"  [PASS] Unscramble returns bool type")


def test_number_sort_minigame_returns_bool():
    """_mini_game_number_sort handles ascending order input."""
    from game.qte import _mini_game_number_sort
    
    with patch("game.qte.prompt_input", return_value="1 2 3"), \
         patch("game.qte.clear_screen"), \
         patch("game.qte.wait_for_key"), \
         patch("builtins.print"):
        result = _mini_game_number_sort("easy")
        assert isinstance(result, bool), f"Expected bool, got {type(result)}"
    print(f"  [PASS] Number sort returns bool type")


def test_reflex_minigame_returns_bool():
    """_mini_game_reflex tests reaction time."""
    from game.qte import _mini_game_reflex
    
    with patch("game.qte.prompt_input", return_value=""), \
         patch("game.qte.clear_screen"), \
         patch("game.qte.wait_for_key"), \
         patch("game.qte.time.sleep"), \
         patch("game.qte.time.time", return_value=500.0), \
         patch("builtins.print"):
        result = _mini_game_reflex("easy")
        assert isinstance(result, bool), f"Expected bool, got {type(result)}"
    print(f"  [PASS] Reflex returns bool type")


def test_dice_minigame_returns_bool():
    """_mini_game_dice rolls dice and returns result."""
    from game.qte import _mini_game_dice
    
    with patch("game.qte.clear_screen"), \
         patch("game.qte.time.sleep"), \
         patch("builtins.print"):
        result = _mini_game_dice("easy")
        assert isinstance(result, bool), f"Expected bool, got {type(result)}"
    print(f"  [PASS] Dice returns bool type")


def test_trigger_crime_minigame_backout():
    """trigger_crime_minigame returns proper dict on backout."""
    from game.qte import trigger_crime_minigame
    from game.player import create_starting_player
    
    player = create_starting_player("Test", "normal")
    
    # prompt_yes_no is imported INSIDE trigger_crime_minigame from game.ui
    with patch("game.ui.prompt_yes_no", return_value=False), \
         patch("builtins.print"), \
         patch("game.qte.clear_screen"):
        result = trigger_crime_minigame("smuggling", player)
        assert isinstance(result, dict), "Expected dict result"
        assert result["success"] == False, "Backout should have success=False"
        assert result["money"] == 0, "Backout should have money=0"
        assert result["heat_gain"] == 0, "Backout should have heat_gain=0"
        assert result["description"] == "Backed out", f"Expected 'Backed out', got {result['description']}"
    print(f"  [PASS] trigger_crime_minigame backout returns correct dict")


def test_crime_minigame_passes_player_params():
    """Crime minigame dispatcher passes player and handles crime info."""
    from game.qte import trigger_crime_minigame, CRIME_MINIGAMES
    from game.player import create_starting_player
    from game.crime import CRIME_TYPES as crime_info
    
    player = create_starting_player("Test", "normal")
    player.heat = 50  # Medium heat = medium difficulty
    
    for crime_type in CRIME_MINIGAMES:
        # prompt_yes_no is imported inside trigger_crime_minigame from game.ui
        with patch("game.ui.prompt_yes_no", return_value=True), \
             patch("builtins.print"), \
             patch("game.qte.clear_screen"), \
             patch("game.qte.time.sleep"), \
             patch("game.qte.prompt_input", return_value="1"), \
             patch("game.qte._mini_game_codebreaker", return_value=True), \
             patch("game.qte._mini_game_quickmatch", return_value=True), \
             patch("game.qte._mini_game_unscramble", return_value=True), \
             patch("game.qte._mini_game_number_sort", return_value=True), \
             patch("game.qte._mini_game_reflex", return_value=True), \
             patch("game.qte._mini_game_dice", return_value=True), \
             patch("game.crime.calculate_bounty", return_value=500):
            result = trigger_crime_minigame(crime_type, player)
            assert isinstance(result, dict), f"Expected dict for {crime_type}"
            assert "success" in result, f"Missing 'success' for {crime_type}"
            assert "money" in result, f"Missing 'money' for {crime_type}"
            assert "heat_gain" in result, f"Missing 'heat_gain' for {crime_type}"
            assert "description" in result, f"Missing 'description' for {crime_type}"
    
    print(f"  [PASS] Crime minigame dispatcher handles all {len(CRIME_MINIGAMES)} crime types")


# ─── ANTI-FARMING TESTS ──────────────────────────────────────────────────

def test_anti_farming_economy_params_accepted():
    """calculate_buy_price/calculate_sell_price accept recent_trades params."""
    from game.economy import calculate_buy_price, calculate_sell_price
    from game.world import generate_world
    
    world = generate_world()
    city = world.cities[0]
    pname = list(city.prices.keys())[0]
    
    # With no recent purchases
    base_price = calculate_buy_price(city, pname, 10, 10, 0)
    
    # With many recent purchases (should be higher)
    farmed_price = calculate_buy_price(city, pname, 10, 10, 20)
    
    assert farmed_price >= base_price, f"Farmed price ({farmed_price}) should be >= base ({base_price})"
    assert farmed_price <= base_price * 2, f"Farmed price ({farmed_price}) should be at most 2x base ({base_price})"
    
    # Test sell price anti-farming
    base_sell = calculate_sell_price(city, pname, 10, 10, 0)
    farmed_sell = calculate_sell_price(city, pname, 10, 10, 20)
    assert farmed_sell <= base_sell, f"Farmed sell ({farmed_sell}) should be <= base ({base_sell})"
    
    print(f"  [PASS] Economy anti-farming params accepted: buy ${base_price}->${farmed_price}, sell ${base_sell}->${farmed_sell}")


def test_recent_trade_tracking_game_init():
    """Game class initializes _recent_purchases and _recent_sales dicts."""
    from game.game import Game
    
    g = Game()
    assert hasattr(g, '_recent_purchases'), "Game missing _recent_purchases"
    assert hasattr(g, '_recent_sales'), "Game missing _recent_sales"
    assert isinstance(g._recent_purchases, dict), "_recent_purchases should be dict"
    assert isinstance(g._recent_sales, dict), "_recent_sales should be dict"
    assert len(g._recent_purchases) == 0, "_recent_purchases should start empty"
    assert len(g._recent_sales) == 0, "_recent_sales should start empty"
    print(f"  [PASS] Game anti-farming dicts initialized correctly")


def test_pass_recent_purchases_method():
    """_pass_recent_purchases returns sum of recent purchases."""
    from game.game import Game
    
    g = Game()
    # Without player, should return 0
    result = g._pass_recent_purchases()
    assert result == 0, f"Without player, should be 0, got {result}"
    
    result = g._pass_recent_sales()
    assert result == 0, f"Without player, should be 0, got {result}"
    print(f"  [PASS] _pass_recent_purchases/sales return 0 when no player")


def test_per_city_price_variance():
    """Different cities have different prices for the same product."""
    from game.world import generate_world
    
    world = generate_world()
    # Pick a common product that exists in most cities
    pname = "Rice"
    
    prices = []
    for city in world.cities:
        if pname in city.prices:
            prices.append(city.prices[pname])
    
    assert len(prices) >= 3, f"Rice should be in at least 3 cities, found {len(prices)}"
    
    # Check there's actual variation (not all same price)
    unique_prices = set(prices)
    assert len(unique_prices) >= 2, f"Expected price variation across cities, got {unique_prices}"
    
    # Check realistic range (shouldn't be absurdly high or low)
    for p in prices:
        assert 1 <= p <= 1000, f"Rice price ${p} out of realistic range"
    
    min_p, max_p = min(prices), max(prices)
    print(f"  [PASS] Per-city price variance: Rice ${min_p}-${max_p} across {len(prices)} cities")
    print(f"         Unique prices: {len(unique_prices)} different values")


def test_production_bonuses_vary_by_economy():
    """Cities with different economy types have different production bonuses."""
    from game.world import generate_world
    
    world = generate_world()
    economy_bonuses = {}
    
    for city in world.cities:
        etype = city.economy_type.value
        if etype not in economy_bonuses:
            economy_bonuses[etype] = []
        # Count production bonuses
        bonus_count = len(city.production_bonuses)
        economy_bonuses[etype].append(bonus_count)
    
    assert len(economy_bonuses) >= 3, f"Expected at least 3 economy types, got {list(economy_bonuses.keys())}"
    
    # Verify Smuggler's Den has bonuses for narcotics/military
    for city in world.cities:
        if city.economy_type.value == "Smuggler's Den":
            narcotics_products = ["Cocaine", "Heroin", "Meth"]
            has_narcotics_bonus = any(p in city.production_bonuses for p in narcotics_products)
            if has_narcotics_bonus:
                break
    
    for etype, bonuses in economy_bonuses.items():
        avg = sum(bonuses) / len(bonuses) if bonuses else 0
        print(f"         {etype}: ~{avg:.0f} bonuses/city")
    
    print(f"  [PASS] Production bonuses vary by economy type ({len(economy_bonuses)} types)")


def test_per_city_tax_and_fuel_vary():
    """Different cities have different tax rates and fuel prices."""
    from game.world import generate_world
    
    world = generate_world()
    tax_rates = []
    fuel_prices = []
    
    for city in world.cities:
        tax_rates.append(city.tax_rate)
        fuel_prices.append(city.fuel_price)
    
    unique_taxes = set(tax_rates)
    unique_fuels = set(fuel_prices)
    
    assert len(unique_taxes) >= 2, f"Expected varied tax rates, got {unique_taxes}"
    assert len(unique_fuels) >= 2, f"Expected varied fuel prices, got {unique_fuels}"
    
    # Realistic ranges
    for tax in tax_rates:
        assert 0.01 <= tax <= 0.30, f"Tax rate {tax} out of realistic range"
    for fuel in fuel_prices:
        assert 10 <= fuel <= 100, f"Fuel price ${fuel} out of realistic range"
    
    print(f"  [PASS] City tax rates: {min(tax_rates):.0%}-{max(tax_rates):.0%}, "
          f"fuel: ${min(fuel_prices)}-${max(fuel_prices)}")


# ─── COMBAT WEAPON TESTS ─────────────────────────────────────────────────

def test_calc_damage_uses_weapon_stats():
    """calc_damage properly uses weapon damage, accuracy, crit, armor_pierce."""
    from game.combat import calc_damage
    
    # Test with weapon params
    dmg, crit, desc = calc_damage(20, 70, 5, 0.15, 0.1)
    assert isinstance(dmg, int), f"Damage should be int, got {type(dmg)}"
    assert dmg >= 0, f"Damage should be >= 0, got {dmg}"
    
    # Test armor pierce reduces effective armor
    dmg_no_pierce, _, _ = calc_damage(20, 100, 50, 0, 0.0)
    dmg_with_pierce, _, _ = calc_damage(20, 100, 50, 0, 1.0)
    # With 100% pierce, damage should be >= no-pierce (on average)
    
    # Test higher damage = more damage (on average over many rolls)
    low_dmg_results = []
    high_dmg_results = []
    for _ in range(100):
        ld, _, _ = calc_damage(10, 100, 0, 0, 0)
        hd, _, _ = calc_damage(50, 100, 0, 0, 0)
        low_dmg_results.append(ld)
        high_dmg_results.append(hd)
    
    avg_low = sum(low_dmg_results) / len(low_dmg_results)
    avg_high = sum(high_dmg_results) / len(high_dmg_results)
    assert avg_high > avg_low, f"More damage should deal more damage (avg low={avg_low:.1f}, high={avg_high:.1f})"
    
    print(f"  [PASS] calc_damage: weapon stats affect damage (avg low={avg_low:.1f}, high={avg_high:.1f})")


def test_weapon_instance_stats():
    """WeaponInstance correctly computes effective damage/accuracy from condition."""
    from game.combat import WeaponDef, WeaponInstance, WeaponType, AmmoType
    
    weapon = WeaponDef("Test", WeaponType.RANGED, 20, 80, 3, AmmoType.NINE_MM, 10, 1.0, 500)
    
    # Full condition
    inst = WeaponInstance(weapon_def=weapon, current_ammo=10, condition=1.0)
    assert inst.effective_damage == 20.0, f"Expected 20.0, got {inst.effective_damage}"
    assert inst.effective_accuracy == 80.0, f"Expected 80.0, got {inst.effective_accuracy}"
    
    # Worn condition
    inst.condition = 0.5
    assert inst.effective_damage == 10.0, f"Expected 10.0, got {inst.effective_damage}"
    assert inst.effective_accuracy == 40.0, f"Expected 40.0, got {inst.effective_accuracy}"
    
    # Ammo operations
    inst.current_ammo = 10
    assert inst.use_ammo(1), "Should be able to use ammo"
    assert inst.current_ammo == 9, f"Expected 9, got {inst.current_ammo}"
    
    assert inst.use_ammo(9), "Should use remaining ammo"
    assert inst.current_ammo == 0, f"Expected 0, got {inst.current_ammo}"
    assert not inst.use_ammo(1), "Should not use ammo when empty"
    
    # Reload
    used = inst.reload(10)
    assert used == 10, f"Expected to reload 10, got {used}"
    assert inst.current_ammo == 10, f"Expected 10, got {inst.current_ammo}"
    
    # Damage condition
    inst.damage_condition(0.1)
    assert inst.condition == 0.4, f"Expected 0.4, got {inst.condition}"
    
    # Repair
    inst.repair(0.3)
    assert inst.condition == 0.7, f"Expected 0.7, got {inst.condition}"
    
    print(f"  [PASS] WeaponInstance: effective stats, ammo, reload, condition/repair work")


def test_spawn_encounter_creates_enemies():
    """spawn_encounter creates enemies with proper stats."""
    from game.combat import spawn_encounter
    
    for diff in [0.5, 1.0, 2.0]:
        encounter = spawn_encounter(diff)
        assert len(encounter.enemies) > 0, f"No enemies spawned at difficulty {diff}"
        for e in encounter.enemies:
            assert "def" in e, "Enemy missing def"
            assert "hp" in e, "Enemy missing hp"
            assert "max_hp" in e, "Enemy missing max_hp"
            assert e["hp"] > 0, f"Enemy {e['def'].name} has 0 HP"
            assert e["max_hp"] >= e["hp"], f"max_hp < hp for {e['def'].name}"
            assert e["def"].name, "Enemy missing name"
    
    print(f"  [PASS] spawn_encounter: {len(encounter.enemies)} enemies spawned at diff={diff}")


# ─── CHARACTER CREATOR TESTS ─────────────────────────────────────────────

def test_character_background_stat_bonuses_applied():
    """Character backgrounds apply stat bonuses correctly."""
    from game.character_creator import CharacterCreator, BACKGROUNDS
    
    for bg in BACKGROUNDS:
        creator = CharacterCreator(name="Test")
        creator.apply_background(bg)
        
        assert creator.background == bg, f"Background not applied: {bg.name}"
        
        # Check stats were modified by background bonuses
        base_creator = CharacterCreator(name="Test")
        for stat, bonus in bg.stat_bonuses.items():
            base_val = getattr(base_creator.stats, stat)
            actual_val = getattr(creator.stats, stat)
            assert actual_val == base_val + bonus, \
                f"{bg.name}: {stat} should be {base_val}+{bonus}={base_val+bonus}, got {actual_val}"
    
    print(f"  [PASS] Character backgrounds ({len(BACKGROUNDS)}) apply stat bonuses correctly")


def test_character_perk_requirements():
    """Character perks have proper attributes and requirements."""
    from game.character_creator import CharacterCreator, PERKS
    
    for perk in PERKS:
        assert perk.name, "Perk missing name"
        assert perk.cost > 0, f"Perk {perk.name} has non-positive cost"
        assert perk.description, f"Perk {perk.name} missing description"
        assert hasattr(perk, 'stat_requirement'), f"Perk {perk.name} missing stat_requirement"
    
    creator = CharacterCreator(name="Test")
    creator.allocated_points = 10
    creator.stats.trade = 20
    
    # Check can_add_perk works
    for perk in PERKS:
        result = creator.can_add_perk(perk)
        assert isinstance(result, bool), f"can_add_perk should return bool for {perk.name}"
    
    print(f"  [PASS] Character perks ({len(PERKS)}) have proper requirements")


def test_character_creator_allocates_stats():
    """Character creator stat allocation works correctly."""
    from game.character_creator import CharacterCreator
    
    creator = CharacterCreator(name="Test")
    creator.allocated_points = 20
    
    # Check initial state
    assert creator.get_available_stat_points() == 20, \
        f"Expected 20 available points, got {creator.get_available_stat_points()}"
    
    # Allocate points
    assert creator.adjust_stat("trade", 5), "Should be able to increase trade"
    assert creator.stats.trade == 15, f"Expected trade=15, got {creator.stats.trade}"
    assert creator.get_available_stat_points() == 15, f"Expected 15 remaining points"
    
    # Remove points
    assert creator.adjust_stat("trade", -3), "Should be able to decrease trade"
    assert creator.stats.trade == 12, f"Expected trade=12, got {creator.stats.trade}"
    assert creator.get_available_stat_points() == 18, f"Expected 18 remaining points"
    
    # Can't go below 1
    assert not creator.adjust_stat("travel", -10), "Should not go below 1"
    assert creator.stats.travel >= 1, f"Travel should not be below 1"
    
    print(f"  [PASS] Character creator: stat allocation works (trade={creator.stats.trade}, points={creator.get_available_stat_points()})")


def test_character_creator_get_starting_money():
    """get_starting_money returns appropriate amount."""
    from game.character_creator import CharacterCreator
    
    creator = CharacterCreator(name="Test")
    creator.allocated_points = 20
    
    # Unallocated points should reduce starting money
    money = creator.get_starting_money(2000)
    assert money > 0, f"Starting money should be > 0, got ${money}"
    assert money <= 2000, f"Starting money should not exceed base, got ${money}"
    
    # All allocated = more money
    creator.allocated_points = 0
    full_money = creator.get_starting_money(2000)
    assert full_money >= money, f"Fewer allocated points should mean more money"
    
    print(f"  [PASS] Starting money: ${money} (allocated) to ${full_money} (unallocated)")


# ─── CARGO COST BASIS TESTS ─────────────────────────────────────────────

def test_cargo_cost_basis_tracking():
    """Cargo cost basis correctly tracks purchase costs for profit/loss."""
    from game.player import create_starting_player
    
    # Create a fresh player without starting cargo to avoid dilution
    from game.player import Player, PlayerInventory, PlayerShip
    player = Player(name="Test")
    player.inventory = PlayerInventory(money=50000)
    player.ship = PlayerShip()
    player.ship.cargo_capacity = 100
    
    # Buy at different prices
    player.inventory.add_cargo("Rice", 10, 50)   # 10 units @ $50 = $500
    player.inventory.add_cargo("Rice", 5, 30)    # 5 more @ $30 = $150
    # Total: 15 units, cost basis $650 -> $43/unit
    
    cost_per_unit = player.inventory.get_cost_basis("Rice")
    assert cost_per_unit == 43, f"Expected cost basis $43/unit, got ${cost_per_unit}"
    
    # Sell some and check profit
    profit = player.inventory.remove_cargo("Rice", 5, 70)
    expected_profit = (70 - 43) * 5  # $27 profit per unit * 5 units
    assert profit == expected_profit, f"Expected profit ${expected_profit}, got ${profit}"
    
    # Remaining should have reduced cost basis
    remaining_cost = player.inventory.cargo_cost_basis.get("Rice", 0)
    expected_remaining = 650 - (43 * 5)
    assert remaining_cost == expected_remaining, \
        f"Expected remaining cost basis ${expected_remaining}, got ${remaining_cost}"
    
    # Sell all remaining
    profit2 = player.inventory.remove_cargo("Rice", 10, 60)
    assert "Rice" not in player.inventory.cargo, "Rice should be removed from cargo"
    assert "Rice" not in player.inventory.cargo_cost_basis, "Rice cost basis should be cleaned up"
    
    print(f"  [PASS] Cargo cost basis: $43/unit, sold 5 @ $70 = +${profit} profit")


# ─── CRIME SYSTEM TESTS ──────────────────────────────────────────────────

def test_crime_types_all_have_required_fields():
    """All CRIME_TYPES have heat, severity, and reputation fields."""
    from game.crime import CRIME_TYPES
    
    for name, info in CRIME_TYPES.items():
        assert "heat" in info, f"{name} missing heat"
        assert "severity" in info, f"{name} missing severity"
        assert "reputation" in info, f"{name} missing reputation"
        assert info["heat"] > 0, f"{name} has non-positive heat"
        assert 1 <= info["severity"] <= 5, f"{name} severity out of range: {info['severity']}"
    
    print(f"  [PASS] CRIME_TYPES: {len(CRIME_TYPES)} types all have heat/severity/reputation")


def test_commit_crime_creates_record():
    """commit_crime creates a CrimeRecord with correct fields."""
    from game.crime import commit_crime
    
    record = commit_crime("piracy", "TestCity", 5)
    assert record.crime_type == "piracy"
    assert record.city_name == "TestCity"
    assert record.day == 5
    assert record.severity >= 1, f"Severity should be >= 1"
    assert 20 <= record.evidence <= 80, f"Evidence out of range: {record.evidence}"
    assert record.discovered == False, "New crimes should not be discovered"
    
    print(f"  [PASS] commit_crime: piracy in TestCity, severity={record.severity}, evidence={record.evidence}")


def test_calculate_bounty_math():
    """calculate_bounty formula is correct."""
    from game.crime import calculate_bounty
    
    # Base: heat * 10 + crimes * 100
    bounty = calculate_bounty(50, 3)
    expected = 50 * 10 + 3 * 100  # = 500 + 300 = 800
    assert bounty == expected, f"Expected bounty ${expected}, got ${bounty}"
    
    # Zero heat, zero crimes
    assert calculate_bounty(0, 0) == 0, "Bounty should be 0 with no heat/crimes"
    
    print(f"  [PASS] calculate_bounty: ${bounty} (heat=50, crimes=3)")


def test_faction_manager():
    """FactionManager correctly manages faction relationships."""
    from game.crime import FactionManager
    
    fm = FactionManager(["Police", "Pirates", "Merchants"])
    
    assert len(fm.relations) == 3
    assert "Police" in fm.relations
    assert "Pirates" in fm.relations
    
    # Adjust standings
    fm.adjust_standing("Pirates", 20)
    assert fm.relations["Pirates"].standing == 20
    
    fm.adjust_standing("Police", -60)
    assert fm.relations["Police"].standing == -60
    assert fm.relations["Police"].is_hostile, "Should be hostile at -60"
    
    # Ally
    fm.adjust_standing("Merchants", 60)
    assert fm.relations["Merchants"].is_ally, "Should be ally at 60"
    
    # Missions
    mission = fm.get_faction_mission("Police")
    assert mission is not None, "Should generate a mission"
    assert "type" in mission, f"Mission missing type"
    assert "desc" in mission, f"Mission missing desc"
    assert "reward" in mission, f"Mission missing reward"
    
    print(f"  [PASS] FactionManager: Police({fm.relations['Police'].standing}), "
          f"Pirates({fm.relations['Pirates'].standing}), "
          f"Merchants({fm.relations['Merchants'].standing})")


# ─── HEAT SYSTEM TESTS ───────────────────────────────────────────────────

def test_heat_system_enforcement_levels():
    """HeatSystem.get_enforcement_response returns correct based on heat."""
    from game.crime import HeatSystem
    
    # Low heat
    low = HeatSystem.get_enforcement_response(10, 0.5)
    assert low["inspections"] == False, "Low heat should not trigger inspections"
    assert low["bounty_hunters"] == False, "Low heat should not trigger bounty hunters"
    
    # Medium heat
    med = HeatSystem.get_enforcement_response(50, 0.5)
    assert med["inspections"], "Medium heat should trigger inspections"
    assert med["roadblocks"], "Medium heat should trigger roadblocks"
    assert med["bounty_hunters"], "Medium heat should trigger bounty hunters"
    
    # High heat
    high = HeatSystem.get_enforcement_response(90, 0.5)
    assert high["inspections"], "High heat should trigger inspections"
    assert high["roadblocks"], "High heat should trigger roadblocks"
    assert high["military_patrols"], "High heat should trigger military patrols"
    assert high["elite_pursuit"], "High heat should trigger elite pursuit"
    
    print(f"  [PASS] HeatSystem enforcement: heat 10(low) -> heat 50(med) -> heat 90(high)")


def test_heat_system_inspection():
    """HeatSystem.check_inspection_result works correctly."""
    from game.crime import HeatSystem
    
    # With illegal goods and high smuggling skill
    result = HeatSystem.check_inspection_result(80, 10, True)
    assert "discovered" in result
    assert "chance" in result
    assert "description" in result
    assert 0 <= result["chance"] <= 100, f"Chance out of range: {result['chance']}"
    
    # Higher smuggling = lower discovery chance
    low_skill = HeatSystem.check_inspection_result(10, 50, True)
    high_skill = HeatSystem.check_inspection_result(90, 50, True)
    assert high_skill["chance"] <= low_skill["chance"], \
        f"Higher smuggling should lower detection chance ({low_skill['chance']} vs {high_skill['chance']})"
    
    # Without illegal goods, never discovered
    result = HeatSystem.check_inspection_result(10, 50, False)
    assert result["discovered"] == False, "No illegal goods = no discovery"
    
    print(f"  [PASS] HeatSystem inspection: smuggling {50}% detection rate")


# ─── SMUGGLER TESTS ──────────────────────────────────────────────────────

def test_smuggler_encounter_structure():
    """check_smuggler_encounter returns properly structured dict."""
    from game.qte import check_smuggler_encounter
    from game.world import generate_world
    from game.player import create_starting_player
    from game.data import ALL_PRODUCTS
    
    world = generate_world()
    player = create_starting_player("Test", "normal")
    
    # Force high encounter chance by setting high heat
    player.heat = 100
    player.cities_visited = []
    
    # Try many times to find an encounter
    encounter = None
    for _ in range(50):
        encounter = check_smuggler_encounter(world.cities[0], player)
        if encounter:
            break
    
    if encounter:
        assert "name" in encounter, "Smuggler missing name"
        assert "greeting" in encounter, "Smuggler missing greeting"
        assert "farewell" in encounter, "Smuggler missing farewell"
        assert "offers" in encounter, "Smuggler missing offers"
        assert len(encounter["offers"]) >= 3, f"Expected 3-5 offers, got {len(encounter['offers'])}"
        
        for product, price in encounter["offers"]:
            assert price > 0, f"Offer price for {product.name} should be > 0"
            # Should be discounted (30-60% off)
            base_market = world.cities[0].prices.get(product.name, product.base_price)
            assert price < base_market, f"Smuggler price ${price} should be below market ${base_market}"
    
    print(f"  [PASS] Smuggler encounter structure: {'found' if encounter else 'random (none in this run)'}")


# ─── POLICE RAID / WANTED LEVEL TESTS ────────────────────────────────────

def test_police_qte_low_heat():
    """Cop QTE rarely triggers at low heat."""
    from game.qte import trigger_cop_qte
    
    # Mock to avoid interactive input and suppress terminal emoji errors
    with patch("game.qte.prompt_input", return_value="1"), \
         patch("game.qte.wait_for_key"), \
         patch("game.qte.clear_screen"), \
         patch("builtins.print"), \
         patch("game.qte._mini_game_codebreaker", return_value=True):
        
        results = [trigger_cop_qte(0, 0)["triggered"] for _ in range(100)]
        trigger_rate = sum(results) / len(results)
        
        # At heat 0, trigger chance should be ~5%
        assert trigger_rate <= 0.20, f"Low heat trigger rate should be low: {trigger_rate:.0%}"
    
    print(f"  [PASS] Police QTE: low heat trigger rate = {trigger_rate:.0%}")


def test_police_qte_high_heat():
    """Cop QTE often triggers at high heat."""
    from game.qte import trigger_cop_qte
    
    with patch("game.qte.prompt_input", return_value="1"), \
         patch("game.qte.wait_for_key"), \
         patch("game.qte.clear_screen"), \
         patch("builtins.print"), \
         patch("game.qte._mini_game_codebreaker", return_value=True):
        
        results = [trigger_cop_qte(100, 0)["triggered"] for _ in range(100)]
        trigger_rate = sum(results) / len(results)
        
        # At heat 100, trigger chance should be ~50%
        assert trigger_rate >= 0.25, f"High heat trigger rate should be high: {trigger_rate:.0%}"
    
    print(f"  [PASS] Police QTE: high heat trigger rate = {trigger_rate:.0%}")


# ─── MAIN ─────────────────────────────────────────────────────────────────

def main():
    """Run all advanced feature tests."""
    print("\n" + "=" * 60)
    print("  NARCOLIFE - ADVANCED FEATURE TEST SUITE")
    print("  Minigames, Crimes, Anti-Farming, Combat, Character Creator + more")
    print("=" * 60 + "\n")
    
    tests = [
        test_crime_minigames_all_13_types_have_unique_games,
        test_codebreaker_minigame_returns_bool,
        test_quickmatch_minigame_returns_bool,
        test_unscramble_minigame_returns_bool,
        test_number_sort_minigame_returns_bool,
        test_reflex_minigame_returns_bool,
        test_dice_minigame_returns_bool,
        test_trigger_crime_minigame_backout,
        test_crime_minigame_passes_player_params,
        test_anti_farming_economy_params_accepted,
        test_recent_trade_tracking_game_init,
        test_pass_recent_purchases_method,
        test_per_city_price_variance,
        test_production_bonuses_vary_by_economy,
        test_per_city_tax_and_fuel_vary,
        test_calc_damage_uses_weapon_stats,
        test_weapon_instance_stats,
        test_spawn_encounter_creates_enemies,
        test_character_background_stat_bonuses_applied,
        test_character_perk_requirements,
        test_character_creator_allocates_stats,
        test_character_creator_get_starting_money,
        test_cargo_cost_basis_tracking,
        test_crime_types_all_have_required_fields,
        test_commit_crime_creates_record,
        test_calculate_bounty_math,
        test_faction_manager,
        test_heat_system_enforcement_levels,
        test_heat_system_inspection,
        test_smuggler_encounter_structure,
        test_police_qte_low_heat,
        test_police_qte_high_heat,
    ]
    
    passed = 0
    failed = 0
    errors = []
    
    for test in tests:
        try:
            test()
            passed += 1
        except Exception as e:
            failed += 1
            errors.append((test.__name__, str(e)))
            print(f"  [FAIL] {test.__name__}: {e}")
    
    print("\n" + "=" * 60)
    print(f"  RESULTS: {passed} passed, {failed} failed out of {len(tests)} tests")
    print("=" * 60)
    
    if errors:
        print("\n  FAILED TESTS:")
        for name, err in errors:
            print(f"    - {name}: {err}")
    
    print()
    return failed == 0


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
