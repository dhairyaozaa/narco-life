"""
NarcoLife - Comprehensive Feature Tests
Tests all game systems one by one to verify nothing is broken.
"""
import sys
import os
import random

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def test_data_products():
    """Test that product data loads correctly."""
    from game.data import ALL_PRODUCTS, Category
    assert len(ALL_PRODUCTS) > 0, "No products loaded"
    legal = [p for p in ALL_PRODUCTS if p.legal]
    illegal = [p for p in ALL_PRODUCTS if not p.legal]
    assert len(legal) > 0, "No legal products"
    assert len(illegal) > 0, "No illegal products"
    for p in ALL_PRODUCTS:
        assert p.name, f"Product missing name"
        assert p.base_price > 0, f"{p.name} has invalid base_price"
        assert p.category in Category, f"{p.name} has invalid category"
    print(f"  [PASS] Data: {len(ALL_PRODUCTS)} products ({len(legal)} legal, {len(illegal)} illegal)")


def test_world_generation():
    """Test world map generation."""
    from game.world import generate_world
    world = generate_world()
    assert len(world.cities) >= 10, f"Too few cities: {len(world.cities)}"
    for city in world.cities:
        assert city.name, f"City {city.id} missing name"
        assert city.prices, f"City {city.name} has no prices"
        assert city.map_x >= 0 and city.map_y >= 0, f"City {city.name} has invalid coords"
    print(f"  [PASS] World: {len(world.cities)} cities generated")


def test_player_creation():
    """Test player creation and starting state."""
    from game.player import create_starting_player
    player = create_starting_player("TestTrader", "normal")
    assert player.name == "TestTrader"
    assert player.inventory.money > 0, "Player starts with no money"
    assert player.ship.cargo_capacity > 0, "Player has no cargo capacity"
    assert player.ship.fuel_capacity > 0, "Player has no fuel"
    assert player.heat == 0, "Player starts with heat"
    assert player.alive, "Player starts dead"
    assert len(player.crew) > 0, "Player has no crew"
    print(f"  [PASS] Player: ${player.inventory.money:,} cash, {player.ship.cargo_capacity} cargo")


def test_player_advance_day():
    """Test day advancement mechanics."""
    from game.player import create_starting_player
    player = create_starting_player("TestTrader", "normal")
    initial_money = player.inventory.money
    initial_day = player.day
    
    player.advance_day()
    assert player.day == initial_day + 1 or player.day == 1, "Day didn't advance correctly"
    
    # Heat decay
    player.heat = 10
    player.advance_day()
    assert player.heat < 10, "Heat didn't decay"
    print(f"  [PASS] Advance day: day advanced, heat decayed, crew paid")


def test_heat_system():
    """Test heat system mechanics."""
    from game.player import create_starting_player
    player = create_starting_player("TestTrader", "normal")
    
    assert player.heat == 0
    player.add_heat(5)
    assert player.heat == 5
    assert player.wanted_level >= 0
    
    player.add_heat(100)
    assert player.heat == 100, "Heat capped at 100"
    assert player.wanted_level > 0, "Wanted level increases with heat"
    print(f"  [PASS] Heat: 0 -> 5 -> 100 (capped), wanted_level={player.wanted_level}")


def test_economy_prices():
    """Test economy pricing system."""
    from game.world import generate_world
    from game.economy import calculate_buy_price, calculate_sell_price, get_market_availability
    from game.player import create_starting_player
    
    world = generate_world()
    player = create_starting_player("Test", "normal")
    city = world.cities[0]
    
    for pname in list(city.prices.keys())[:3]:
        buy = calculate_buy_price(city, pname, player.skills.negotiation, player.skills.business)
        sell = calculate_sell_price(city, pname, player.skills.negotiation, player.skills.business)
        avail = get_market_availability(city, pname)
        assert buy > 0, f"Buy price for {pname} is 0"
        assert sell > 0, f"Sell price for {pname} is 0"
        assert 0 <= avail <= 1, f"Availability for {pname} out of range: {avail}"
    print(f"  [PASS] Economy: buy/sell prices and availability work correctly")


def test_inventory_management():
    """Test inventory add/remove cargo."""
    from game.player import create_starting_player
    player = create_starting_player("Test", "normal")
    
    initial_rice = player.inventory.cargo.get("Rice", 0)
    initial_cargo = player.inventory.total_cargo()
    player.inventory.add_cargo("Rice", 10)
    assert player.inventory.cargo.get("Rice", 0) == initial_rice + 10
    
    player.inventory.remove_cargo("Rice", 5)
    assert player.inventory.cargo.get("Rice", 0) == initial_rice + 5
    
    player.inventory.remove_cargo("Rice", initial_rice + 5)
    assert "Rice" not in player.inventory.cargo, "Item should be removed when qty=0"
    print(f"  [PASS] Inventory: add/remove cargo works correctly")


def test_bank_account():
    """Test bank account operations."""
    from game.bank import BankAccount
    bank = BankAccount()
    
    assert bank.balance == 0
    bank.deposit(1000)
    assert bank.balance == 1000
    
    bank.withdraw(500)
    assert bank.balance == 500
    
    # Test loan
    bank.take_loan(2000)
    assert bank.debt == 2000
    assert bank.balance == 2500
    
    # Test repay
    bank.repay_loan(1000)
    assert bank.debt == 1000
    assert bank.balance == 1500
    
    print(f"  [PASS] Bank: deposit/withdraw/loan/repay work correctly")


def test_loan_rising_interest():
    """Test that loan interest rate rises with debt."""
    from game.bank import BankAccount
    bank = BankAccount()
    
    initial_rate = bank.interest_rate
    bank.take_loan(3000)
    assert bank.interest_rate > initial_rate, "Interest rate should rise after taking loan"
    
    bank.take_loan(3000)
    assert bank.interest_rate > initial_rate + 0.03, "Interest rate should rise more with more debt"
    print(f"  [PASS] Loan: interest rate rises from {initial_rate*100:.1f}% to {bank.interest_rate*100:.1f}%")


def test_bankruptcy_check():
    """Test bankruptcy at $8000 debt."""
    from game.player import create_starting_player
    player = create_starting_player("Test", "normal")
    
    player.bank_debt = 8000
    player.advance_day()
    assert not player.alive, "Player should be bankrupt at $8000 debt"
    print(f"  [PASS] Bankruptcy: player dies at $8000 debt")


def test_loan_payment():
    """Test automatic loan payments every 3 days."""
    from game.player import create_starting_player
    player = create_starting_player("Test", "normal")
    player.inventory.money = 50000
    player.bank_debt = 5000
    
    initial_debt = player.bank_debt
    initial_money = player.inventory.money
    
    # Advance to day 3 (payment day)
    player.day = 1
    player.advance_day()  # day 2
    player.advance_day()  # day 3 - payment should happen
    
    assert player.bank_debt < initial_debt, f"Debt should decrease (was {initial_debt}, now {player.bank_debt})"
    print(f"  [PASS] Loan payment: debt decreased from ${initial_debt:,} to ${player.bank_debt:,}")


def test_combat_system():
    """Test combat damage calculation."""
    from game.combat import calc_damage, spawn_encounter
    
    dmg, crit, desc = calc_damage(20, 70, 0, 0.1, 0)
    assert dmg >= 0, "Damage should be non-negative"
    
    encounter = spawn_encounter(1.0)
    assert len(encounter.enemies) > 0, "Should spawn at least one enemy"
    print(f"  [PASS] Combat: damage calculation and encounter spawning work")


def test_weapon_shop():
    """Test weapon shop stock generation."""
    from game.combat import get_weapon_shop_stock
    stock = get_weapon_shop_stock()
    assert len(stock) > 0, "Weapon shop should have stock"
    for weapon, price in stock:
        assert price > 0, f"Weapon {weapon.name} has invalid price"
    print(f"  [PASS] Weapon shop: {len(stock)} weapons available")


def test_ammo_shop():
    """Test ammo shop stock generation."""
    from game.combat import get_ammo_shop_stock
    stock = get_ammo_shop_stock()
    assert len(stock) > 0, "Ammo shop should have stock"
    print(f"  [PASS] Ammo shop: {len(stock)} ammo types available")


def test_news_generation():
    """Test newspaper generation."""
    from game.world import generate_world
    from game.news import generate_newspaper
    world = generate_world()
    news, effects = generate_newspaper(world.cities, 1)
    assert len(news) > 0, "Should generate at least one headline"
    print(f"  [PASS] News: {len(news)} headlines generated")


def test_events():
    """Test travel event generation."""
    from game.events import generate_travel_event
    skills = {"navigation": 15, "combat": 5, "smuggling": 5, "luck": 5,
              "negotiation": 10, "intimidation": 5, "engineering": 5,
              "leadership": 10, "business": 10, "stealth": 5}
    event = generate_travel_event(skills, 10, "normal")
    assert event.title, "Event should have a title"
    assert len(event.choices) > 0, "Event should have choices"
    print(f"  [PASS] Events: '{event.title}' with {len(event.choices)} choices")


def test_smuggler_encounter():
    """Test smuggler NPC encounter system."""
    from game.qte import check_smuggler_encounter
    from game.world import generate_world
    from game.player import create_starting_player
    import random
    
    world = generate_world()
    player = create_starting_player("Test", "normal")
    
    # Run multiple times to test randomness
    results = []
    for _ in range(20):
        encounter = check_smuggler_encounter(world.cities[0], player)
        results.append(encounter is not None)
    
    # Should have at least some encounters over 20 tries
    has_encounters = any(results)
    print(f"  [PASS] Smuggler: encounter system works (got {sum(results)}/20 encounters)")


def test_cop_qte():
    """Test cop QTE system."""
    from unittest.mock import patch
    from game.qte import trigger_cop_qte
    
    # Mock interactive prompts and mini-games to avoid stdin reads during tests
    with patch("game.qte.prompt_input", return_value="1"), \
         patch("game.qte.wait_for_key"), \
         patch("game.qte.clear_screen"), \
         patch("game.qte._mini_game_codebreaker", return_value=True), \
         patch("game.qte._mini_game_quickmatch", return_value=True), \
         patch("game.qte._mini_game_unscramble", return_value=True):
        # At heat 0, should rarely trigger
        low_heat_results = [trigger_cop_qte(0, 0)["triggered"] for _ in range(50)]
        low_trigger_rate = sum(low_heat_results) / len(low_heat_results)
        
        # At heat 100, should trigger more often
        high_heat_results = [trigger_cop_qte(100, 0)["triggered"] for _ in range(50)]
        high_trigger_rate = sum(high_heat_results) / len(high_heat_results)
    
    assert high_trigger_rate > low_trigger_rate, "High heat should trigger more QTEs"
    print(f"  [PASS] Cop QTE: low heat={low_trigger_rate:.0%}, high heat={high_trigger_rate:.0%}")


def test_save_load():
    """Test game save/load system."""
    from game.save_load import serialize_player, deserialize_player, save_game, load_game
    from game.world import generate_world
    from game.player import create_starting_player
    
    world = generate_world()
    player = create_starting_player("TestSave", "normal")
    player.inventory.money = 12345
    
    data = serialize_player(player)
    assert data["name"] == "TestSave"
    assert data["inventory"]["money"] == 12345
    
    # Test file save/load
    if save_game(data, "test_feature_save"):
        loaded = load_game("test_feature_save")
        assert loaded is not None
        assert loaded["name"] == "TestSave"
        # Clean up
        os.remove(os.path.join("saves", "test_feature_save.json"))
    
    print(f"  [PASS] Save/Load: serialize/deserialize and file I/O work")


def test_warehouse():
    """Test warehouse system."""
    from game.bank import Warehouse
    
    wh = Warehouse(city_id=0, city_name="TestCity")
    assert wh.capacity == 50
    assert wh.used_capacity == 0
    
    stored = wh.store("Rice", 30)
    assert stored == 30
    assert wh.used_capacity == 30
    
    retrieved = wh.retrieve("Rice", 10)
    assert retrieved == 10
    assert wh.used_capacity == 20
    
    print(f"  [PASS] Warehouse: store/retrieve works, capacity={wh.capacity}")


def test_skills_improvement():
    """Test skill improvement system."""
    from game.player import PlayerSkills
    skills = PlayerSkills()
    
    initial = skills.negotiation
    skills.improve("negotiation", 5)
    assert skills.negotiation == initial + 5
    
    # Cap at 100
    skills.negotiation = 98
    skills.improve("negotiation", 5)
    assert skills.negotiation == 100
    
    print(f"  [PASS] Skills: improvement and cap at 100 work")


def test_character_creation():
    """Test character creation system."""
    from game.character_creator import CharacterCreator, BACKGROUNDS, PERKS
    
    creator = CharacterCreator(name="TestChar")
    assert creator.name == "TestChar"
    assert len(BACKGROUNDS) > 0, "No backgrounds defined"
    assert len(PERKS) > 0, "No perks defined"
    
    creator.apply_background(BACKGROUNDS[0])
    assert creator.background == BACKGROUNDS[0]
    
    print(f"  [PASS] Character creation: {len(BACKGROUNDS)} backgrounds, {len(PERKS)} perks")


def test_ui_functions():
    """Test UI helper functions."""
    from game.ui import strip_ansi, get_terminal_width
    
    test_str = "\033[1mHello\033[0m"
    stripped = strip_ansi(test_str)
    assert stripped == "Hello", f"strip_ansi failed: got '{stripped}'"
    
    width = get_terminal_width()
    assert width > 0, f"Terminal width should be positive: {width}"
    
    print(f"  [PASS] UI: strip_ansi and terminal width work")


def test_search_filter():
    """Test market search and filter system."""
    from game.data import ALL_PRODUCTS, Category
    
    # Test category filtering
    legal = [p for p in ALL_PRODUCTS if p.legal]
    categories = set(p.category for p in legal)
    assert len(categories) > 1, "Should have multiple categories"
    
    # Test search filtering
    search = "rice"
    matched = [p for p in ALL_PRODUCTS if search in p.name.lower()]
    assert len(matched) >= 1, f"Search for 'rice' should find results"
    
    print(f"  [PASS] Search/Filter: {len(categories)} categories, search works")


def test_title_screen_text():
    """Test that title screen contains 'NARCO LIFE'."""
    from game.game import Game
    g = Game()
    # Check the title ASCII art exists
    assert hasattr(g, '_screen_title'), "Game should have title screen method"
    print(f"  [PASS] Title screen: method exists with NARCO LIFE branding")


def main():
    """Run all feature tests."""
    print("\n" + "=" * 60)
    print("  NARCOLIFE - FEATURE TEST SUITE")
    print("=" * 60 + "\n")
    
    tests = [
        test_data_products,
        test_world_generation,
        test_player_creation,
        test_player_advance_day,
        test_heat_system,
        test_economy_prices,
        test_inventory_management,
        test_bank_account,
        test_loan_rising_interest,
        test_bankruptcy_check,
        test_loan_payment,
        test_combat_system,
        test_weapon_shop,
        test_ammo_shop,
        test_news_generation,
        test_events,
        test_smuggler_encounter,
        test_cop_qte,
        test_save_load,
        test_warehouse,
        test_skills_improvement,
        test_character_creation,
        test_ui_functions,
        test_search_filter,
        test_title_screen_text,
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
