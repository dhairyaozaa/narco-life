"""
Main game loop — ties all systems together.
"""
import os
import sys
import time
import random
from typing import Optional

from game.data import ALL_PRODUCTS, Category, DIFFICULTY, FACTIONS, ALL_PRODUCTS as PRODUCTS
from game.character_creator import CharacterCreator, CharacterStats, BACKGROUNDS, PERKS
from game.world import generate_world, WorldMap, City, update_prices, find_path_bfs
from game.economy import Economy, calculate_buy_price, calculate_sell_price, get_market_availability
from game.player import Player, create_starting_player, PlayerShip, PlayerInventory, CrewMember
from game.combat import (
    CombatState, spawn_encounter, calc_damage, get_weapon_shop_stock,
    get_ammo_shop_stock, WeaponInstance, WeaponType, AmmoType,
    AMMO_PRICES, AMMO_QTY_PER_PURCHASE, ALL_WEAPONS, ENEMY_TYPES,
)
from game.events import generate_travel_event, TravelEvent
from game.news import generate_newspaper
from game.crime import HeatSystem, FactionManager, commit_crime, calculate_bounty, CRIME_TYPES
from game.bank import BankingSystem, INVESTMENT_OPTIONS
from game.save_load import save_game, load_game, serialize_player, deserialize_player, get_save_slots
import math
import re
import select
import sys
try:
    import msvcrt
except ImportError:
    msvcrt = None
from game.ui import (
    C, Box, clear_screen, draw_box, draw_box_top, draw_box_bottom, draw_box_line,
    draw_separator, draw_progress_bar, draw_health_bar, draw_heat_bar,
    draw_table, draw_ascii_map, draw_city_info_panel, draw_sidebar,
    draw_status_bar, draw_newspaper, draw_combat_scene, strip_ansi,
    prompt_input, prompt_choice, prompt_yes_no, wait_for_key,
    get_terminal_width, get_terminal_height,
)
from game.qte import trigger_cop_qte, check_smuggler_encounter, show_smuggler_encounter


class Game:
    """Main game state and loop."""

    def __init__(self):
        self.world: Optional[WorldMap] = None
        self.player: Optional[Player] = None
        self.economy = Economy()
        self.faction_mgr: Optional[FactionManager] = None
        self.bank = BankingSystem()
        self.running = False
        self.current_screen = "title"
        self.combat_state: Optional[CombatState] = None
        self.combat_log = []
        self.selected_city_id = -1  # For map hover
        self.selected_product_idx = 0
        self.news_today = []
        self.price_effects = []
        self.travel_events_resolved = []
        # Filter/sort/search state for market screens
        self._market_filter = "All"
        self._market_sort = "price_buy"
        self._market_search = ""  # Text search for product names
        # Anti-farming: track recent trades per city to apply diminishing returns
        self._recent_purchases = {}  # city_id -> {product_name: count}
        self._recent_sales = {}      # city_id -> {product_name: count}

    def _pass_recent_purchases(self):
        """Get total recent purchases in current city (sum across all products)."""
        cid = self.player.current_city_id if self.player else -1
        return sum(self._recent_purchases.get(cid, {}).values())

    def _pass_recent_sales(self):
        """Get total recent sales in current city (sum across all products)."""
        cid = self.player.current_city_id if self.player else -1
        return sum(self._recent_sales.get(cid, {}).values())

    def run(self):
        """Main entry point."""
        self.running = True
        while self.running:
            try:
                if self.current_screen == "title":
                    self._screen_title()
                elif self.current_screen == "city":
                    self._screen_city()
                elif self.current_screen == "market":
                    self._screen_market()
                elif self.current_screen == "weapon_shop":
                    self._screen_weapon_shop()
                elif self.current_screen == "ammo_shop":
                    self._screen_ammo_shop()
                elif self.current_screen == "travel":
                    self._screen_travel()
                elif self.current_screen == "combat":
                    self._screen_combat()
                elif self.current_screen == "crew":
                    self._screen_crew()
                elif self.current_screen == "ship":
                    self._screen_ship()
                elif self.current_screen == "bank":
                    self._screen_bank()
                elif self.current_screen == "warehouse":
                    self._screen_warehouse()
                elif self.current_screen == "news":
                    self._screen_news()
                elif self.current_screen == "inventory":
                    self._screen_inventory()
                elif self.current_screen == "factions":
                    self._screen_factions()
                elif self.current_screen == "skills":
                    self._screen_skills()
                elif self.current_screen == "character":
                    self._screen_character()
                elif self.current_screen == "missions":
                    self._screen_missions()
                elif self.current_screen == "crimes":
                    self._screen_crimes()
                elif self.current_screen == "gameover":
                    self._screen_gameover()
                elif self.current_screen == "quit":
                    self.running = False
                else:
                    self.current_screen = "title"
            except KeyboardInterrupt:
                self._do_save()
                self.running = False
            except Exception as e:
                print(f"\n  {C.RED}Error: {e}{C.RESET}")
                wait_for_key()

    def _goto(self, screen):
        self.current_screen = screen

    def _city(self) -> City:
        return self.world.cities[self.player.current_city_id]

    # ─── TITLE SCREEN ───────────────────────────────────────────────

    def _screen_title(self):
        clear_screen()
        w = get_terminal_width()
        # Clean ASCII title using figlet 'slant' style - guaranteed to work on all terminals
        title = [
            f"{C.BOLD}{C.BRIGHT_RED}",
            r"    _   _    _    ___  ____  ",
            r"   | \ | |  / \  / _ \/ ___| ",
            r"   |  \| | / _ \| | | \___ \ ",
            r"   | |\  |/ ___ \ |_| |___) |",
            r"   |_| \_/_/   \_\___/|____/ ",
            f"{C.RESET}",
            f"{C.BOLD}{C.BRIGHT_RED}    L     I     F     E{C.RESET}",
            f"{C.BOLD}{C.BRIGHT_CYAN}{'─' * 56}{C.RESET}",
            f"{C.BOLD}{C.BRIGHT_WHITE}         ⚡ N A R C O   L I F E ⚡{C.RESET}",
            f"{C.BOLD}{C.BRIGHT_CYAN}{'─' * 56}{C.RESET}",
            "",
            f"{C.DIM}{C.ITALIC}   The underworld's most dangerous trading game{C.RESET}",
            f"{C.DIM}{C.ITALIC}   Every bullet costs a fortune. Every deal could be your last.{C.RESET}",
        ]
        for line in title:
            print(line)

        print()
        print(f"{C.CYAN}{'=' * 60}{C.RESET}")
        print(f"{C.BRIGHT_WHITE}  New Game ........... [1]{C.RESET}")
        print(f"{C.BRIGHT_WHITE}  Continue ........... [2]{C.RESET}")
        print(f"{C.BRIGHT_WHITE}  Load Game .......... [3]{C.RESET}")
        print(f"{C.BRIGHT_WHITE}  How to Play ........ [4]{C.RESET}")
        print(f"{C.BRIGHT_WHITE}  Quit ............... [5]{C.RESET}")
        print(f"{C.CYAN}{'=' * 60}{C.RESET}")
        print(f"{C.RED}{C.BOLD}  WARNING: Ammunition is EXTREMELY expensive -- every bullet costs a fortune!{C.RESET}")
        print(f"{C.RED}  Carrying illegal contraband raises your Heat level!{C.RESET}")

        choice = prompt_input("  Choice: ")

        if choice == "1":
            self._setup_new_game()
        elif choice == "2":
            self._setup_continue()
        elif choice == "3":
            self._screen_load_game()
        elif choice == "4":
            self._screen_how_to_play()
        elif choice == "5":
            self._goto("quit")

    def _show_character_creator(self, creator: CharacterCreator):
        """Interactive character stat allocation screen -- 1 point at a time."""
        while True:
            clear_screen()
            w = get_terminal_width()
            
            print(f"{C.BOLD}{C.BRIGHT_YELLOW}{'=' * 50}{C.RESET}")
            print(f"{C.BOLD}{C.BRIGHT_YELLOW}  CHARACTER CREATION -- Allocate Stats{C.RESET}")
            print(f"{C.BOLD}{C.BRIGHT_YELLOW}{'=' * 50}{C.RESET}")
            remaining = creator.get_available_stat_points()
            print(f"  {C.WHITE}{C.BOLD}Points remaining: {C.BRIGHT_CYAN}{remaining}{C.RESET}")
            print(f"  {C.GRAY}{'-' * (w - 4)}{C.RESET}")
            print()
            
            # Display current stats with visual bars
            stats = [
                ("trade", "Trade", C.BRIGHT_GREEN, "Buy/sell prices, negotiation, business"),
                ("travel", "Travel", C.BRIGHT_CYAN, "Fuel efficiency, navigation, encounters"),
                ("attack", "Attack", C.BRIGHT_RED, "Combat damage, crits, intimidation"),
                ("defense", "Defense", C.BRIGHT_YELLOW, "Armor, damage reduction, morale"),
            ]
            
            for i, (stat_name, label, color, desc) in enumerate(stats, 1):
                value = getattr(creator.stats, stat_name)
                bar_width = value // 2
                bar = f"{color}{'#' * bar_width}{'.' * (20 - bar_width)}{C.RESET}"
                # Show +/- indicators
                can_add = remaining > 0 and value < 40
                can_remove = value > 1
                add_ind = f"{C.GREEN}+{C.RESET}" if can_add else f"{C.DIM}-{C.RESET}"
                rem_ind = f"{C.RED}-{C.RESET}" if can_remove else f"{C.DIM}-{C.RESET}"
                print(f"    {C.BRIGHT_YELLOW}[{i}]{C.RESET} {C.BOLD}{label:<10}{C.RESET} {bar} {color}{value:>3}{C.RESET}/40  [{add_ind}/{rem_ind}]  {C.DIM}{desc}{C.RESET}")
            
            print()
            print(f"  {C.GRAY}{'-' * (w - 4)}{C.RESET}")
            print(f"  {C.BRIGHT_YELLOW}[1-4]{C.RESET} +1 point to stat  |  {C.BRIGHT_YELLOW}[-1 to -4]{C.RESET} -1 point  |  {C.BRIGHT_YELLOW}[5]{C.RESET} Quickfill (+5 all)  |  {C.BRIGHT_YELLOW}[done]{C.RESET} Finish")
            print(f"  {C.DIM}Type a number to add 1 point. Type -N to remove. Example: '3' adds 1 to Attack.{C.RESET}")
            print()
            
            choice = prompt_input("  Action: ").strip().upper()
            
            if choice == "DONE" or choice == "D" or choice == "":
                break
            
            # Handle "5" for quick +5 to a stat
            if choice == "5":
                # Add 5 points to the stat the user picks
                sub = prompt_input("  Add 5 points to which stat? (1-4): ").strip()
                if sub.isdigit() and 1 <= int(sub) <= 4:
                    stat_name = stats[int(sub) - 1][0]
                    added = min(remaining, min(5, 40 - getattr(creator.stats, stat_name)))
                    if added > 0:
                        creator.adjust_stat(stat_name, added)
                        print(f"  {C.GREEN}+{added} {stats[int(sub) - 1][1]}!{C.RESET}")
                    else:
                        print(f"  {C.RED}Cannot add more (at max or no points){C.RESET}")
                else:
                    print(f"  {C.RED}Invalid stat number.{C.RESET}")
                wait_for_key("  Press Enter to continue...")
                continue
            
            # Handle negative: "-1", "-2", "-3", "-4"
            if choice.startswith("-") and len(choice) >= 2 and choice[1:].isdigit():
                stat_idx = int(choice[1:]) - 1
                if 0 <= stat_idx < len(stats):
                    stat_name = stats[stat_idx][0]
                    if creator.adjust_stat(stat_name, -1):
                        print(f"  {C.YELLOW}-1 {stats[stat_idx][1]}{C.RESET}")
                    else:
                        print(f"  {C.RED}Cannot decrease (at minimum){C.RESET}")
                else:
                    print(f"  {C.RED}Invalid stat number.{C.RESET}")
                wait_for_key("  Press Enter to continue...")
                continue
            
            # Handle positive: "1", "2", "3", "4" (add 1 point)
            if choice.isdigit() and 1 <= int(choice) <= 4:
                stat_idx = int(choice) - 1
                stat_name = stats[stat_idx][0]
                if creator.adjust_stat(stat_name, 1):
                    print(f"  {C.GREEN}+1 {stats[stat_idx][1]}!{C.RESET}")
                else:
                    print(f"  {C.RED}Cannot increase (not enough points or at max){C.RESET}")
                wait_for_key("  Press Enter to continue...")
                continue
            
            print(f"  {C.RED}Invalid input. Use 1-4 to add, -1 to -4 to remove, or 'done' to finish.{C.RESET}")
            wait_for_key("  Press Enter to continue...")

    def _screen_how_to_play(self):
        clear_screen()
        lines = [
            f"{C.BOLD}{C.BRIGHT_YELLOW}HOW TO PLAY — NARCO LIFE{C.RESET}",
            "",
            f"{C.BRIGHT_WHITE}OBJECTIVE:{C.RESET}",
            f"  Become the wealthiest merchant, smuggler, or crime lord in the world.",
            f"  Buy low, sell high, fight enemies, and build your empire.",
            "",
            f"{C.BRIGHT_WHITE}CONTROLS:{C.RESET}",
            f"  Numbers [1-9] — Select menu options",
            f"  [Q] — Go back / Quit",
            f"  [Enter] — Confirm / Continue",
            "",
            f"{C.BRIGHT_WHITE}NAVIGATION:{C.RESET}",
            f"  {C.CYAN}Travel Map{C.RESET} — Use arrow keys or numbers to select cities",
            f"  {C.CYAN}Hover{C.RESET} — Move cursor over cities to see their market rates",
            f"  Travel consumes fuel, food, and days",
            "",
            f"{C.BRIGHT_WHITE}TRADING:{C.RESET}",
            f"  {C.GREEN}▲▲{C.RESET} = Very cheap (buy!)  {C.GREEN}▲{C.RESET} = Cheap",
            f"  {C.RED}▼▼{C.RESET} = Very expensive (sell!)  {C.RED}▼{C.RESET} = Expensive",
            f"  Prices change every day based on supply and demand",
            "",
            f"{C.BRIGHT_WHITE}COMBAT:{C.RESET}",
            f"  Fight with your pistol — each bullet costs a fortune!",
            f"  Buy weapons at {C.YELLOW}Weapon Shops{C.RESET} and ammo at {C.YELLOW}Ammo Depots{C.RESET}",
            f"  3 pistols available: Cheap 9mm, 9mm Pistol, Desert Eagle",
            f"  Running out of ammo means fists — choose fights wisely!",
            "",
            f"{C.BRIGHT_WHITE}HEAT SYSTEM:{C.RESET}",
            f"  Committing crimes raises your {C.RED}Heat{C.RESET}",
            f"  High heat = more inspections, bounty hunters, military",
            f"  Heat decays slowly over time",
            "",
            f"{C.BRIGHT_WHITE}ILLEGAL GOODS:{C.RESET}",
            f"  {C.RED}Carrying illegal goods is HIGH RISK — every bullet costs a fortune!{C.RESET}",
            f"  {C.RED}Confiscation, inspections, and bounty hunters await the careless smuggler.{C.RESET}",
            "",
            f"{C.BRIGHT_WHITE}TIPS:{C.RESET}",
            f"  • Check the {C.YELLOW}Newspaper{C.RESET} for price hints",
            f"  • Visit the {C.YELLOW}Bank{C.RESET} to invest or take loans",
            f"  • Build {C.YELLOW}Warehouses{C.RESET} to store goods for later",
            f"  • Hire {C.YELLOW}Crew{C.RESET} to improve your capabilities",
            f"  • {C.RED}Ammo is expensive — choose your fights wisely!{C.RESET}",
            f"  • {C.RED}Illegal goods are marked in RED — high risk, high reward!{C.RESET}",
        ]
        for line in lines:
            print(line)
        wait_for_key()

    def _setup_new_game(self):
        # Step 1: Character Name
        clear_screen()
        print(f"{C.BOLD}{C.BRIGHT_YELLOW}═══ NEW GAME ═══{C.RESET}")
        print()
        print(f"{C.WHITE}  {C.BOLD}Step 1: Character Creation{C.RESET}")
        print()

        name = prompt_input("  Enter your trader name: ").strip()
        if not name:
            name = "Shadow"

        # Step 2: Select Background
        clear_screen()
        print(f"{C.BOLD}{C.BRIGHT_YELLOW}═══ CHARACTER CREATION ═══{C.RESET}")
        print()
        print(f"{C.WHITE}  {C.BOLD}Step 2: Choose Your Background{C.RESET}")
        print()

        for i, bg in enumerate(BACKGROUNDS, 1):
            print(f"    {C.BRIGHT_YELLOW}[{i}]{C.RESET} {C.BOLD}{bg.name}{C.RESET}")
            print(f"        {C.DIM}{bg.description}{C.RESET}")
            bonuses = ", ".join(f"{stat.title()} {bonus:+d}" for stat, bonus in bg.stat_bonuses.items())
            print(f"        {C.CYAN}Bonuses: {bonuses}{C.RESET}")
            print()

        bg_choice = prompt_input("  Select background [1]: ").strip()
        bg_idx = int(bg_choice) - 1 if bg_choice.isdigit() else 0
        bg_idx = max(0, min(len(BACKGROUNDS) - 1, bg_idx))
        selected_bg = BACKGROUNDS[bg_idx]

        # Step 3: Allocate Stats
        creator = CharacterCreator(name=name)
        creator.apply_background(selected_bg)
        creator.allocated_points = 20

        clear_screen()
        self._show_character_creator(creator)

        # Step 4: Select Perks
        clear_screen()
        print(f"{C.BOLD}{C.BRIGHT_YELLOW}═══ CHARACTER CREATION ═══{C.RESET}")
        print()
        print(f"{C.WHITE}  {C.BOLD}Step 4: Choose Perks ({creator.perk_points} points available){C.RESET}")
        print()

        for i, perk in enumerate(PERKS, 1):
            can_buy = creator.can_add_perk(perk)
            status = f"{C.GREEN}[AVAILABLE]{C.RESET}" if can_buy else f"{C.RED}[LOCKED]{C.RESET}"
            if perk in creator.perks:
                status = f"{C.BRIGHT_GREEN}[SELECTED]{C.RESET}"
            
            req = ""
            if perk.stat_requirement:
                stat, val = perk.stat_requirement
                req = f" ({stat.title()} {val}+)"
            
            print(f"    {C.BRIGHT_YELLOW}[{i}]{C.RESET} {C.BOLD}{perk.name}{C.RESET} — {perk.description}")
            print(f"        Cost: {perk.cost} pts{req} {status}")
            print()

        perk_choice = prompt_input("  Select perk [Q to continue]: ").strip().upper()
        while perk_choice != "Q" and perk_choice != "":
            if perk_choice.isdigit():
                perk_idx = int(perk_choice) - 1
                if 0 <= perk_idx < len(PERKS):
                    perk = PERKS[perk_idx]
                    if perk in creator.perks:
                        creator.remove_perk(perk)
                        print(f"  {C.YELLOW}Removed {perk.name}{C.RESET}")
                    elif creator.can_add_perk(perk):
                        creator.add_perk(perk)
                        print(f"  {C.GREEN}Added {perk.name}!{C.RESET}")
                    else:
                        print(f"  {C.RED}Cannot add this perk!{C.RESET}")
            perk_choice = prompt_input("  Select perk [Q to continue]: ").strip().upper()

        # Step 5: Select Difficulty
        clear_screen()
        print(f"{C.BOLD}{C.BRIGHT_YELLOW}═══ CHARACTER CREATION ═══{C.RESET}")
        print()
        print(f"{C.WHITE}  {C.BOLD}Step 5: Select Difficulty{C.RESET}")
        print()

        for key, val in DIFFICULTY.items():
            print(f"    {C.BRIGHT_YELLOW}{key:>8}{C.RESET} — {val['label']}: {val['desc']}")
            print(f"        {C.DIM}Start money: ${val['start_money']:,} | Cargo: {val['start_cargo']} | Fuel: {val['start_fuel']}{C.RESET}")
            print(f"        {C.DIM}Encounter rate: {val['encounter_rate']*100:.0f}% | Heat decay: {val['heat_decay']}/day{C.RESET}")
            print()

        diff = prompt_input("  Difficulty [normal]: ").strip().lower()
        if diff not in DIFFICULTY:
            diff = "normal"

        # Summary
        clear_screen()
        print(f"{C.BOLD}{C.BRIGHT_YELLOW}═══ CHARACTER SUMMARY ═══{C.RESET}")
        print()
        print(f"  {C.BOLD}Name:{C.RESET} {C.WHITE}{creator.name}{C.RESET}")
        print(f"  {C.BOLD}Background:{C.RESET} {C.CYAN}{creator.background.name}{C.RESET}")
        print(f"  {C.BOLD}Difficulty:{C.RESET} {C.YELLOW}{DIFFICULTY[diff]['label']}{C.RESET}")
        print()
        print(f"  {C.BOLD}Stats:{C.RESET}")
        print(f"    Trade:   {C.BRIGHT_GREEN}{creator.stats.trade}{C.RESET}")
        print(f"    Travel:  {C.BRIGHT_CYAN}{creator.stats.travel}{C.RESET}")
        print(f"    Attack:  {C.BRIGHT_RED}{creator.stats.attack}{C.RESET}")
        print(f"    Defense: {C.BRIGHT_YELLOW}{creator.stats.defense}{C.RESET}")
        print()
        if creator.perks:
            print(f"  {C.BOLD}Perks:{C.RESET}")
            for perk in creator.perks:
                print(f"    {C.GREEN}✓{C.RESET} {perk.name} — {perk.effect}")
        print()

        confirm = prompt_yes_no("  Create this character?")
        if not confirm:
            return

        print(f"\n{C.DIM}  Generating world...{C.RESET}")

        # Create player with character data
        self.player = create_starting_player(name, diff)
        self.player.character_stats = creator.stats.to_dict()
        self.player.character_background = creator.background.name
        self.player.character_perks = creator.perks

        # Apply stat bonuses to skills
        creator.stats.apply_to_skills(self.player.skills)

        # Apply background starting items
        if creator.background.starting_items:
            for item in creator.background.starting_items:
                self.player.inventory.add_cargo(item, 1)

        # Apply starting money modifier
        settings = DIFFICULTY[diff]
        self.player.inventory.money = creator.get_starting_money(settings["start_money"])

        # Apply cargo bonus from perks
        cargo_bonus = creator.get_cargo_bonus()
        if cargo_bonus > 0:
            self.player.ship.cargo_capacity += cargo_bonus

        self.world = generate_world()
        self.faction_mgr = FactionManager([f["name"] for f in FACTIONS])
        self.bank = BankingSystem()
        self.economy = Economy()

        # Place player in first city
        self.player.current_city_id = 0

        # Generate first newspaper
        self.news_today, self.price_effects = generate_newspaper(self.world.cities, self.player.day)

        # Apply price effects from newspaper headlines to cities
        self._apply_price_effects()

        # Generate weekly events
        self.economy.generate_weekly_events(self.world.cities)

        print(f"\n{C.BRIGHT_GREEN}  Welcome to the underworld, {name}!{C.RESET}")
        print(f"  {C.CYAN}{selected_bg.flavor_text}{C.RESET}")
        wait_for_key("  Press Enter to begin...")
        self._goto("city")

    def _setup_continue(self):
        """Quick continue - load most recent save."""
        slots = get_save_slots()
        if not slots:
            print(f"\n{C.RED}  No save files found!{C.RESET}")
            wait_for_key()
            return

        # Load most recent save
        most_recent = slots[0]
        data = load_game(most_recent["name"])
        if data:
            self._load_save_data(data)
            print(f"\n{C.BRIGHT_GREEN}  Game loaded! Welcome back, {self.player.name}!{C.RESET}")
            wait_for_key()
            self._goto("city")

    def _screen_load_game(self):
        """Load game screen with multiple slots."""
        clear_screen()
        w = get_terminal_width()

        if self.player:
            for line in draw_status_bar(self.player, w):
                print(line)

        print(f"\n  {C.BOLD}{C.BRIGHT_YELLOW}📂 LOAD GAME{C.RESET}")
        print(f"  {C.GRAY}{'─' * (w - 4)}{C.RESET}")

        slots = get_save_slots()
        if not slots:
            print(f"\n  {C.RED}No save files found!{C.RESET}")
            wait_for_key()
            return

        print(f"\n  {C.BOLD}Available Saves:{C.RESET}")
        for i, slot in enumerate(slots, 1):
            money_str = f"${slot.get('money', 0):,}"
            day_str = f"Day {slot.get('day', '?')}/{slot.get('month', '?')}/{slot.get('year', '?')}"
            status = f"{C.GREEN}✓{C.RESET}" if slot.get('alive', True) else f"{C.RED}✗ DEAD{C.RESET}"
            print(f"    {C.BRIGHT_YELLOW}[{i}]{C.RESET} {C.WHITE}{slot['name']}{C.RESET} — {slot.get('player_name', '?')} | {day_str} | {money_str} | {slot['time']} {status}")
        print()

        print(f"  {C.BRIGHT_YELLOW}[Q]{C.RESET} Back")

        choice = prompt_input("  Select save to load: ").strip().upper()

        if choice == "Q":
            return
        
        if choice.isdigit():
            idx = int(choice) - 1
            if 0 <= idx < len(slots):
                data = load_game(slots[idx]["name"])
                if data:
                    self._load_save_data(data)
                    print(f"\n{C.BRIGHT_GREEN}  Game loaded! Welcome back, {self.player.name}!{C.RESET}")
                    wait_for_key()
                    self._goto("city")

    def _load_save_data(self, data: dict):
        """Load game data from a save dict."""
        self.world = generate_world(seed=42)
        self.player = deserialize_player(data, self.world)
        self.faction_mgr = FactionManager([f["name"] for f in FACTIONS])
        self.bank = BankingSystem()
        self.economy = Economy()
        self.economy.generate_weekly_events(self.world.cities)
        self.news_today, self.price_effects = generate_newspaper(self.world.cities, self.player.day)
        self._apply_price_effects()

    # ─── CITY SCREEN ────────────────────────────────────────────────

    def _screen_city(self):
        # Check for smuggler NPC encounter (random chance)
        if not hasattr(self, '_smuggler_encounter') or self._smuggler_encounter is None:
            self._smuggler_encounter = check_smuggler_encounter(self._city(), self.player)

        clear_screen()
        city = self._city()
        w = get_terminal_width()

        # Status bar
        for line in draw_status_bar(self.player, w):
            print(line)

        # Show smuggler notification if available
        if self._smuggler_encounter:
            print(f"  {C.RED}{C.BOLD}🕵️  A shady figure approaches you... [S] Talk to Smuggler{C.RESET}")
            print()

        print()
        # Use proper box drawing for city header with correct padding
        player_name = self.player.name
        city_line = f"📍 {city.name} — {city.backstory}"
        info_line = f"Region: {city.region} | Economy: {city.economy_type.value} | Pop: {city.population:,}"
        name_line = f"Trader: {player_name} | Cash: ${self.player.inventory.money:,}"
        
        city_pad = max(0, w - 4 - len(strip_ansi(city_line)))
        info_pad = max(0, w - 4 - len(strip_ansi(info_line)))
        name_pad = max(0, w - 4 - len(strip_ansi(name_line)))
        
        print(f"{C.BOLD}{C.CYAN}{Box.TL}{Box.H * (w - 2)}{Box.TR}{C.RESET}")
        print(f"{C.CYAN}{Box.V}{C.RESET} {C.BOLD}{C.BRIGHT_WHITE}{city_line}{C.RESET}{' ' * city_pad} {C.CYAN}{Box.V}{C.RESET}")
        print(f"{C.CYAN}{Box.V}{C.RESET} {C.DIM}{info_line}{C.RESET}{' ' * info_pad} {C.CYAN}{Box.V}{C.RESET}")
        print(f"{C.CYAN}{Box.V}{C.RESET} {C.GREEN}{name_line}{C.RESET}{' ' * name_pad} {C.CYAN}{Box.V}{C.RESET}")
        print(f"{C.CYAN}{Box.LT}{Box.H * (w - 2)}{Box.RT}{C.RESET}")

        # Police raid check for wanted level
        if self.player.wanted_level >= 2:
            print(f"  {C.RED}{C.BOLD}🚨 POLICE RAID WARNING!{C.RESET}")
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
                        # Weapon affects confiscation chance - armed players resist better
                        equipped = self.player.inventory.get_equipped()
                        if equipped and equipped.current_ammo > 0:
                            print(f"  {C.YELLOW}Your {equipped.weapon_def.name} gives you an edge! Resist chance increased.{C.RESET}")
        
        print()
        print(f"  {C.BOLD}{C.BRIGHT_WHITE}ACTIONS:{C.RESET}")
        print()
        actions = [
            ("1", "🛒 Visit Market", "Buy and sell goods"),
            ("2", "⚔️  Weapon Shop", "Buy weapons and armor"),
            ("3", "🔫 Ammo Depot", "Buy ammunition"),
            ("4", "🗺️  Travel", "Set sail for another city"),
            ("5", "👥 Crew", f"Manage your crew ({len(self.player.crew)} members)"),
            ("6", "🚢 Ship", "Upgrade, repair, and refuel your ship"),
            ("7", "🏦 Bank", "Deposit, withdraw, invest, or take loans"),
            ("8", "📦 Warehouse", "Store and retrieve goods"),
            ("9", "📰 Newspaper", "Read today's news"),
            ("", "", ""),
            ("I", "🎒 Inventory", "View your cargo and weapons"),
            ("F", "🤝 Factions", "View faction relationships"),
            ("M", "📋 Missions", "View and accept faction missions"),
            ("C", "🦹 Crimes", "Commit crimes for quick cash (different minigames for each)"),
            ("K", "📊 Skills", "View your skill levels"),
            ("J", "👤 Character", "View your character sheet"),
            ("W", "💡 Intelligence", "Market intel -- best prices across all cities"),
            ("B", "🏴 Black Market", "Risky illegal goods -- high heat, high reward"),
            ("R", "🗺️ Route Planner", "Plan multi-city trading routes"),
            ("V", "💾 Save Game", "Save your progress"),
            ("L", "📂 Load Game", "Load a saved game"),
            ("Q", "🚪 Quit", "Save and exit"),
        ]

        for key, label, desc in actions:
            if not key:
                print()
                continue
            desc_text = f"{C.DIM}— {desc}{C.RESET}" if desc else ""
            print(f"    {C.BRIGHT_YELLOW}[{key}]{C.RESET} {C.WHITE}{label}{C.RESET} {desc_text}")

        print()

        # Active events in this city
        events = self.economy.get_city_events(city.id)
        if events:
            print(f"  {C.RED}⚠  Active Events:{C.RESET}")
            for ev in events:
                print(f"    {C.DIM}• {ev.description} ({ev.days_remaining} days left){C.RESET}")
            print()

        # Quick market preview (legal items only)
        print(f"  {C.BOLD}Quick Market Preview:{C.RESET}")
        preview_items = [(pname, price) for pname, price in sorted(city.prices.items(), key=lambda x: x[1], reverse=True)
                         if any(p.name == pname and p.legal for p in ALL_PRODUCTS)][:5]
        for pname, price in preview_items:
            base = 100
            for p in ALL_PRODUCTS:
                if p.name == pname:
                    base = p.base_price
                    break
            ratio = price / base if base else 1
            if ratio < 0.7:
                indicator = f"{C.BRIGHT_GREEN}▼▼ CHEAP{C.RESET}"
            elif ratio > 1.3:
                indicator = f"{C.BRIGHT_RED}▲▲ EXPENSIVE{C.RESET}"
            else:
                indicator = f"{C.GRAY}──{C.RESET}"
            print(f"    {C.WHITE}{pname:<18} {C.BRIGHT_GREEN}${price:>6,}{C.RESET} {indicator}")
        illegal_count = sum(1 for pname in city.prices if any(p.name == pname and not p.legal for p in ALL_PRODUCTS))
        if illegal_count > 0:
            print(f"    {C.RED}🏴 {illegal_count} illegal items available in Black Market{C.RESET}")

        print()
        choice = prompt_input("  Choice: ").strip().upper()

        if choice == "1":
            self._goto("market")
        elif choice == "2":
            self._goto("weapon_shop")
        elif choice == "3":
            self._goto("ammo_shop")
        elif choice == "4":
            self._goto("travel")
        elif choice == "5":
            self._goto("crew")
        elif choice == "6":
            self._goto("ship")
        elif choice == "7":
            self._goto("bank")
        elif choice == "8":
            self._goto("warehouse")
        elif choice == "9":
            self._goto("news")
        elif choice == "I":
            self._goto("inventory")
        elif choice == "F":
            self._goto("factions")
        elif choice == "M":
            self._goto("missions")
        elif choice == "C":
            self._goto("crimes")
        elif choice == "K":
            self._goto("skills")
        elif choice == "J":
            self._goto("character")
        elif choice == "W":
            self._screen_market_intelligence()
        elif choice == "B":
            self._screen_black_market()
        elif choice == "R":
            self._screen_route_planner()
        elif choice == "V":
            self._screen_save_game()
        elif choice == "L":
            self._screen_load_game()
        elif choice == "S" and self._smuggler_encounter:
            show_smuggler_encounter(self._smuggler_encounter, self.player, city.name)
            self._smuggler_encounter = None  # Reset after encounter
        elif choice == "Q":
            self._do_save()
            self._goto("quit")

    def _do_save(self):
        """Quick save to autosave slot."""
        data = serialize_player(self.player)
        save_game(data, "autosave")
        print(f"\n{C.BRIGHT_GREEN}  Game saved to autosave!{C.RESET}")

    def _screen_save_game(self):
        """Save game screen with multiple slots."""
        clear_screen()
        w = get_terminal_width()

        if self.player:
            for line in draw_status_bar(self.player, w):
                print(line)

        print(f"\n  {C.BOLD}{C.BRIGHT_YELLOW}💾 SAVE GAME{C.RESET}")
        print(f"  {C.GRAY}{'─' * (w - 4)}{C.RESET}")

        # Show existing slots
        slots = get_save_slots()
        if slots:
            print(f"\n  {C.BOLD}Existing Saves:{C.RESET}")
            for i, slot in enumerate(slots, 1):
                money_str = f"${slot.get('money', 0):,}"
                day_str = f"Day {slot.get('day', '?')}/{slot.get('month', '?')}/{slot.get('year', '?')}"
                print(f"    {C.BRIGHT_YELLOW}[{i}]{C.RESET} {C.WHITE}{slot['name']}{C.RESET} — {slot.get('player_name', '?')} | {day_str} | {money_str} | {slot['time']}")
            print()

        print(f"  {C.BRIGHT_YELLOW}[S]{C.RESET} Save to new slot")
        print(f"  {C.BRIGHT_YELLOW}[A]{C.RESET} Save to autosave")
        print(f"  {C.BRIGHT_YELLOW}[Q]{C.RESET} Back")

        choice = prompt_input("  Choice: ").strip().upper()

        if choice == "S":
            slot_name = prompt_input("  Save slot name: ").strip()
            if slot_name:
                data = serialize_player(self.player)
                if save_game(data, slot_name):
                    print(f"  {C.BRIGHT_GREEN}Game saved to '{slot_name}'!{C.RESET}")
                else:
                    print(f"  {C.RED}Failed to save game!{C.RESET}")
                wait_for_key()
        elif choice == "A":
            data = serialize_player(self.player)
            if save_game(data, "autosave"):
                print(f"  {C.BRIGHT_GREEN}Game saved to autosave!{C.RESET}")
            else:
                print(f"  {C.RED}Failed to save game!{C.RESET}")
            wait_for_key()
        elif choice.isdigit():
            idx = int(choice) - 1
            if 0 <= idx < len(slots):
                slot_name = slots[idx]['name']
                data = serialize_player(self.player)
                if save_game(data, slot_name):
                    print(f"  {C.BRIGHT_GREEN}Game saved to '{slot_name}'!{C.RESET}")
                else:
                    print(f"  {C.RED}Failed to save game!{C.RESET}")
                wait_for_key()
        elif choice == "Q":
            return

    # ─── MARKET SCREEN ──────────────────────────────────────────────

    def _screen_market(self):
        clear_screen()
        city = self._city()
        w = get_terminal_width()

        for line in draw_status_bar(self.player, w):
            print(line)

        # Proper box border header
        print(f"\n{C.BOLD}{C.CYAN}{Box.TL}{Box.H * (w - 2)}{Box.TR}{C.RESET}")
        market_title = f"MARKET — {city.name}"
        print(f"{C.CYAN}{Box.V}{C.RESET} {C.BOLD}{C.BRIGHT_YELLOW}{market_title}{C.RESET}{' ' * max(0, w - 4 - len(market_title))} {C.CYAN}{Box.V}{C.RESET}")
        print(f"{C.CYAN}{Box.V}{C.RESET} {C.DIM}{city.backstory}{C.RESET}{' ' * max(0, w - 4 - len(city.backstory))} {C.CYAN}{Box.V}{C.RESET}")
        print(f"{C.CYAN}{Box.LT}{Box.H * (w - 2)}{Box.RT}{C.RESET}")

        # Get LEGAL products available in this city with prices
        products = []
        for pname, price in sorted(city.prices.items(), key=lambda x: x[1], reverse=True):
            product = None
            for p in ALL_PRODUCTS:
                if p.name == pname:
                    product = p
                    break
            if product and product.legal:  # Only show legal items in regular market
                availability = get_market_availability(city, pname)
                rp = self._pass_recent_purchases()
                rs = self._pass_recent_sales()
                buy_price = calculate_buy_price(city, pname, self.player.skills.negotiation, self.player.skills.business, rp)
                sell_price = calculate_sell_price(city, pname, self.player.skills.negotiation, self.player.skills.business, rs)
                owned = self.player.inventory.cargo.get(pname, 0)
                products.append((product, buy_price, sell_price, availability, owned))

        # Apply category filter
        if self._market_filter != "All":
            products = [t for t in products if t[0].category.value == self._market_filter]

        # Apply text search
        if self._market_search:
            search_lower = self._market_search.lower()
            products = [t for t in products if search_lower in t[0].name.lower()]

        # Apply sort
        if self._market_sort == "price_buy":
            products.sort(key=lambda x: x[1])  # Buy price ascending (cheapest first)
        elif self._market_sort == "price_sell":
            products.sort(key=lambda x: x[2], reverse=True)  # Sell price descending (highest first)
        elif self._market_sort == "name":
            products.sort(key=lambda x: x[0].name.lower())
        elif self._market_sort == "category":
            products.sort(key=lambda x: (x[0].category.value, x[1]))
        elif self._market_sort == "profit":
            products.sort(key=lambda x: x[2] - x[1], reverse=True)  # Best profit margin first

        # Compact header with key info
        cash_on_hand = self.player.inventory.money
        cargo_free = self.player.ship.cargo_capacity - self.player.inventory.total_cargo()
        cargo_info = f"Cargo: {self.player.inventory.total_cargo()}/{self.player.ship.cargo_capacity}"
        money_info = f"Cash: ${cash_on_hand:,}"
        filter_info = f"Filter: {self._market_filter} | Sort: {self._market_sort.replace('_', ' ').title()}"
        print(f"  {C.GREEN}{cargo_info}{C.RESET}  |  {C.BRIGHT_GREEN}{money_info}{C.RESET}  |  {C.DIM}{filter_info} | {len(products)} items{C.RESET}")
        print()

        # Determine number of columns based on terminal width
        col_width = 42
        num_cols = max(1, min(3, (w - 4) // col_width))

        # Compact single-line format per product (consistent for all column counts)
        def format_product(idx, product, buy_price, sell_price, availability, owned):
            ratio = buy_price / product.base_price if product.base_price else 1
            if ratio < 0.7:
                price_color = C.BRIGHT_GREEN
                indicator = f"{C.BRIGHT_GREEN}▼{C.RESET}"
            elif ratio > 1.3:
                price_color = C.BRIGHT_RED
                indicator = f"{C.RED}▲{C.RESET}"
            else:
                price_color = C.WHITE
                indicator = f"{C.GRAY}─{C.RESET}"

            legal = f"{C.GREEN}L{C.RESET}" if product.legal else f"{C.RED}I{C.RESET}"
            name_color = C.RED if not product.legal else C.WHITE
            # Smart truncation: use 16 chars but try to keep meaningful name
            name_trunc = product.name[:16]
            # Stock indicator (compact)
            if availability > 0.7:
                stk = f"{C.GREEN}H{C.RESET}"
            elif availability > 0.4:
                stk = f"{C.YELLOW}M{C.RESET}"
            else:
                stk = f"{C.RED}L{C.RESET}"
            own_str = f"{C.CYAN}{owned}{C.RESET}" if owned > 0 else f"{C.DIM}0{C.RESET}"

            return f"{C.BRIGHT_YELLOW}{idx:>3}{C.RESET} {legal} {name_color}{name_trunc:<16}{C.RESET} {price_color}${buy_price:>5,}{C.RESET} {indicator} ${sell_price:>5,} {stk} {own_str:>3}"

        # Format all products
        formatted = [format_product(i, p, bp, sp, av, ow) for i, (p, bp, sp, av, ow) in enumerate(products, 1)]

        # Display in columns
        if num_cols > 1 and len(formatted) > 1:
            # Multi-column layout
            rows_per_col = (len(formatted) + num_cols - 1) // num_cols

            # Column headers
            col_hdr = f"{C.BOLD}{C.CYAN}{'#':>3} {'':1} {'Product':<16} {'Buy':>7} {'':1} {'Sell':>7} {'S':1} {'Own':>3}{C.RESET}"
            header = "  " + ("  ".join([col_hdr] * num_cols))
            print(header)
            print(f"  {C.GRAY}{Box.H * (w - 4)}{C.RESET}")

            for row in range(rows_per_col):
                line = "  "
                for col in range(num_cols):
                    idx = row + col * rows_per_col
                    if idx < len(formatted):
                        text = formatted[idx]
                        clean_len = len(strip_ansi(text))
                        padding = max(0, col_width - clean_len)
                        line += text + " " * padding
                    else:
                        line += " " * col_width
                print(line)
        else:
            # Single column layout with full detail
            print(f"  {C.BOLD}{C.CYAN}{'#':>3} {'':1} {'Product':<20} {'Category':<14} {'Base':>7} {'Buy':>7} {'Sell':>7} {'Stock':<6} {'Own':>4}{C.RESET}")
            print(f"  {C.GRAY}{Box.H * (w - 4)}{C.RESET}")

            for i, (product, buy_price, sell_price, availability, owned) in enumerate(products, 1):
                ratio = buy_price / product.base_price if product.base_price else 1
                if ratio < 0.7:
                    price_color = C.BRIGHT_GREEN
                elif ratio > 1.3:
                    price_color = C.BRIGHT_RED
                else:
                    price_color = C.WHITE

                legal = f"{C.GREEN}L{C.RESET}" if product.legal else f"{C.RED}I{C.RESET}"
                if availability > 0.7:
                    stock = f"{C.GREEN}Hi{C.RESET}"
                elif availability > 0.4:
                    stock = f"{C.YELLOW}Md{C.RESET}"
                else:
                    stock = f"{C.RED}Lo{C.RESET}"
                name_color = C.RED if not product.legal else C.WHITE

                enough_cash = cash_on_hand >= buy_price
                enough_space = cargo_free > 0
                can_buy = enough_cash and enough_space
                afford_color = C.BRIGHT_GREEN if can_buy else C.RED
                afford_mark = "" if can_buy else f" {C.RED}(CAN'T AFFORD){C.RESET}"
                print(f"  {C.BRIGHT_YELLOW}{i:>3}{C.RESET} {legal} {name_color}{product.name:<20}{C.RESET} "
                      f"{C.DIM}{product.category.value:<14}{C.RESET} "
                      f"{C.GRAY}${product.base_price:>5,}{C.RESET} "
                      f"{afford_color}${buy_price:>5,}{C.RESET} "
                      f"{C.RED}${sell_price:>5,}{C.RESET} "
                      f"{stock:<6} "
                      f"{C.CYAN}{owned:>4}{C.RESET}"
                      f"{afford_mark}")

        print(f"  {C.GRAY}{Box.H * (w - 4)}{C.RESET}")
        print(f"  {C.DIM}▼ = Cheap (buy) | ▲ = Expensive (sell) | H/M/L = Stock{C.RESET}")
        print()
        print(f"  {C.BRIGHT_YELLOW}[B#]{C.RESET} Buy  |  {C.BRIGHT_YELLOW}[S#]{C.RESET} Sell  |  {C.BRIGHT_YELLOW}[Q]{C.RESET} Back")
        print(f"  {C.CYAN}[F]{C.RESET} Filter  |  {C.CYAN}[S]{C.RESET} Sort  |  {C.CYAN}[T]{C.RESET} Search  |  {C.CYAN}[A]{C.RESET} Reset")
        if self._market_search:
            print(f"  {C.DIM}Search: \"{self._market_search}\"  (press T to change){C.RESET}")

        choice = prompt_input("  Choice: ").strip().upper()

        if choice.startswith("B") and choice[1:].isdigit():
            idx = int(choice[1:]) - 1
            if 0 <= idx < len(products):
                self._buy_product(products[idx])
        elif choice.startswith("S") and choice[1:].isdigit():
            idx = int(choice[1:]) - 1
            if 0 <= idx < len(products):
                self._sell_product(products[idx])
        elif choice == "F":
            self._market_select_filter()
        elif choice == "S":
            self._market_select_sort()
        elif choice == "T":
            search = prompt_input("  Search product name: ").strip()
            self._market_search = search
        elif choice == "A":
            self._market_filter = "All"
            self._market_sort = "price_buy"
            self._market_search = ""
        elif choice == "Q":
            self._market_filter = "All"
            self._market_search = ""
            self._goto("city")

    def _market_select_filter(self):
        """Let the user pick a category to filter by."""
        categories = []
        for cat in Category:
            count = sum(1 for p in ALL_PRODUCTS if p.category == cat and p.legal)
            if count > 0:
                categories.append((cat.value, count))

        clear_screen()
        w = get_terminal_width()
        print(f"\n  {C.BOLD}{C.BRIGHT_CYAN}FILTER BY CATEGORY{C.RESET}")
        print(f"  {C.GRAY}{Box.H * (w - 4)}{C.RESET}")
        print(f"  {C.BRIGHT_YELLOW}[0]{C.RESET} {C.WHITE}All Categories{C.RESET} {C.DIM}(show everything){C.RESET}")
        for i, (cat_name, count) in enumerate(categories, 1):
            marker = f" {C.BRIGHT_GREEN}*{C.RESET}" if self._market_filter == cat_name else ""
            print(f"  {C.BRIGHT_YELLOW}[{i}]{C.RESET} {C.WHITE}{cat_name:<16}{C.RESET} {C.DIM}({count} items){C.RESET}{marker}")
        print()

        cat_choice = prompt_input("  Select category [0]: ").strip()
        if cat_choice == "0" or cat_choice == "":
            self._market_filter = "All"
        elif cat_choice.isdigit():
            idx = int(cat_choice) - 1
            if 0 <= idx < len(categories):
                self._market_filter = categories[idx][0]

    def _market_select_sort(self):
        """Let the user pick a sort mode."""
        sort_options = [
            ("price_buy", "Buy Price (cheapest first)", f"{C.GREEN}$ Low -> High{C.RESET}"),
            ("price_sell", "Sell Price (highest first)", f"{C.RED}$ High -> Low{C.RESET}"),
            ("name", "Product Name (A-Z)", f"{C.CYAN}A -> Z{C.RESET}"),
            ("category", "Category (grouped)", f"{C.YELLOW}By type{C.RESET}"),
            ("profit", "Profit Margin (best first)", f"{C.BRIGHT_GREEN}Max margin{C.RESET}"),
        ]

        clear_screen()
        w = get_terminal_width()
        print(f"\n  {C.BOLD}{C.BRIGHT_CYAN}SORT BY{C.RESET}")
        print(f"  {C.GRAY}{Box.H * (w - 4)}{C.RESET}")
        for i, (key, label, desc) in enumerate(sort_options, 1):
            marker = f" {C.BRIGHT_GREEN}*{C.RESET}" if self._market_sort == key else ""
            print(f"  {C.BRIGHT_YELLOW}[{i}]{C.RESET} {C.WHITE}{label:<28}{C.RESET} {desc}{marker}")
        print()

        sort_choice = prompt_input("  Select sort [1]: ").strip()
        if sort_choice.isdigit():
            idx = int(sort_choice) - 1
            if 0 <= idx < len(sort_options):
                self._market_sort = sort_options[idx][0]

    def _buy_product(self, product_tuple):
        product, buy_price, sell_price, availability, owned = product_tuple
        qty_str = prompt_input(f"  Buy how many {product.name} @ ${buy_price:,} each? [1]: ").strip()
        qty = int(qty_str) if qty_str.isdigit() else 1

        total_cost = buy_price * qty
        cargo_space = self.player.ship.cargo_capacity - self.player.inventory.total_cargo()

        if total_cost > self.player.inventory.money:
            print(f"  {C.RED}Not enough money! Need ${total_cost:,}, have ${self.player.inventory.money:,}{C.RESET}")
            wait_for_key()
            return
        if qty > cargo_space:
            print(f"  {C.RED}Not enough cargo space! Need {qty}, have {cargo_space}{C.RESET}")
            wait_for_key()
            return
        if availability < 0.3 and random.random() > availability * 3:
            print(f"  {C.RED}Not enough stock! {product.name} is scarce here.{C.RESET}")
            wait_for_key()
            return

        self.player.inventory.money -= total_cost
        self.player.inventory.add_cargo(product.name, qty, buy_price)
        self.player.total_trades += 1
        # Anti-farming: track recent purchases for diminishing returns
        city = self._city()
        cid = self.player.current_city_id
        if cid not in self._recent_purchases:
            self._recent_purchases[cid] = {}
        self._recent_purchases[cid][product.name] = self._recent_purchases[cid].get(product.name, 0) + qty
        # Anti-farming: large purchases drive price up (supply/demand)
        if qty >= 5:
            price_impact = min(25, qty * 2)
            city.prices[product.name] = int(city.prices[product.name] * (1 + price_impact / 100))
            print(f"  {C.YELLOW}Your large purchase drove up local {product.name} prices by {price_impact}%{C.RESET}")
        self.player.skills.improve("business", 1)
        self.player.skills.improve("negotiation", 1)

        # Add heat for illegal goods and trigger cop QTE
        if not product.legal:
            heat_gain = random.randint(1, 3)
            self.player.add_heat(heat_gain)
            # Trigger cop encounter based on heat level
            skill_bonus = self.player.skills.navigation + self.player.skills.combat
            qte_result = trigger_cop_qte(self.player.heat, skill_bonus)
            if qte_result["triggered"]:
                if qte_result["penalty_money"] > 0:
                    self.player.inventory.money = max(0, self.player.inventory.money - qte_result["penalty_money"])
                if qte_result["heat_gain"] != 0:
                    self.player.add_heat(qte_result["heat_gain"])
                if qte_result["confiscate"]:
                    # Confiscate some illegal goods
                    self.player.inventory.remove_cargo(product.name, qty)
                    print(f"  {C.RED}Illegal goods confiscated by police!{C.RESET}")
                    wait_for_key()
                    return  # Transaction cancelled

        cost_basis = self.player.inventory.get_cost_basis(product.name)
        print(f"  {C.BRIGHT_GREEN}Bought {qty}x {product.name} for ${total_cost:,}{C.RESET}")
        print(f"  {C.DIM}Cost basis: ${cost_basis:,}/unit{C.RESET}")
        wait_for_key()

    def _sell_product(self, product_tuple):
        product, buy_price, sell_price, availability, owned = product_tuple
        if owned <= 0:
            print(f"  {C.RED}You don't have any {product.name} to sell!{C.RESET}")
            wait_for_key()
            return

        qty_str = prompt_input(f"  Sell how many {product.name} @ ${sell_price:,} each? [1-{owned}]: ").strip()
        qty = int(qty_str) if qty_str.isdigit() else min(1, owned)
        qty = min(qty, owned)

        total_earned = sell_price * qty
        self.player.inventory.money += total_earned
        # Anti-farming: track recent sales for diminishing returns
        city = self._city()
        cid = self.player.current_city_id
        if cid not in self._recent_sales:
            self._recent_sales[cid] = {}
        self._recent_sales[cid][product.name] = self._recent_sales[cid].get(product.name, 0) + qty
        # Anti-farming: selling large quantities suppresses local prices
        if qty >= 5:
            price_impact = min(20, qty)
            city.prices[product.name] = max(1, int(city.prices[product.name] * (1 - price_impact / 100)))
            print(f"  {C.YELLOW}Your large sale suppressed local {product.name} prices by {price_impact}%{C.RESET}")
        cost_per_unit = self.player.inventory.get_cost_basis(product.name)
        profit = self.player.inventory.remove_cargo(product.name, qty, sell_price)
        self.player.total_trades += 1
        if profit > 0:
            self.player.total_profit += profit
        self.player.skills.improve("business", 1)
        self.player.skills.improve("negotiation", 1)

        # Trigger cop QTE when selling illegal goods
        if not product.legal:
            skill_bonus = self.player.skills.navigation + self.player.skills.combat
            qte_result = trigger_cop_qte(self.player.heat, skill_bonus)
            if qte_result["triggered"]:
                if qte_result["penalty_money"] > 0:
                    self.player.inventory.money = max(0, self.player.inventory.money - qte_result["penalty_money"])
                if qte_result["heat_gain"] != 0:
                    self.player.add_heat(qte_result["heat_gain"])

        profit_per_unit = sell_price - cost_per_unit
        if profit_per_unit > 0:
            print(f"  {C.BRIGHT_GREEN}Sold {qty}x {product.name} for ${total_earned:,} (PROFIT: +${profit:,}){C.RESET}")
            print(f"  {C.GREEN}Profit margin: ${profit_per_unit:,}/unit{C.RESET}")
        elif profit_per_unit < 0:
            print(f"  {C.BRIGHT_GREEN}Sold {qty}x {product.name} for ${total_earned:,}{C.RESET}")
            print(f"  {C.RED}LOSS: -${abs(profit):,} (bought at ${cost_per_unit:,}, sold at ${sell_price:,}){C.RESET}")
        else:
            print(f"  {C.BRIGHT_GREEN}Sold {qty}x {product.name} for ${total_earned:,}{C.RESET}")
        wait_for_key()

    # ─── WEAPON SHOP ────────────────────────────────────────────────

    def _screen_weapon_shop(self):
        clear_screen()
        city = self._city()
        w = get_terminal_width()

        for line in draw_status_bar(self.player, w):
            print(line)

        print(f"\n  {C.BOLD}{C.BRIGHT_RED}⚔️  WEAPON SHOP — {city.name}{C.RESET}")
        print(f"  {C.GRAY}{'─' * (w - 4)}{C.RESET}")

        stock = get_weapon_shop_stock()

        print(f"  {C.BOLD}{C.CYAN}{'#':>3} {'Weapon':<22} {'Type':<10} {'Dmg':>5} {'Acc':>5} {'Ammo':<14} {'Price':>10}{C.RESET}")
        print(f"  {C.GRAY}{'─' * (w - 4)}{C.RESET}")

        for i, (weapon, price) in enumerate(stock, 1):
            ammo_name = weapon.ammo_type.value if weapon.ammo_type else "—"
            print(f"  {C.BRIGHT_YELLOW}{i:>3}{C.RESET} {C.WHITE}{weapon.name:<22}{C.RESET} "
                  f"{C.DIM}{weapon.weapon_type.value:<10}{C.RESET} "
                  f"{C.RED}{weapon.damage:>5}{C.RESET} "
                  f"{C.CYAN}{weapon.accuracy:>5}{C.RESET} "
                  f"{C.GRAY}{ammo_name:<14}{C.RESET} "
                  f"{C.BRIGHT_GREEN}${price:>8,}{C.RESET}")

        print(f"\n  {C.DIM}Your weapons:{C.RESET}")
        for i, w in enumerate(self.player.inventory.weapons):
            eq = f"{C.BRIGHT_GREEN}[EQUIPPED]{C.RESET} " if i == self.player.inventory.equipped_weapon else ""
            ammo_info = ""
            if w.weapon_def.ammo_type:
                ammo_info = f" | Ammo: {w.current_ammo}/{w.weapon_def.magazine_size}"
            print(f"    {eq}{C.WHITE}{w.weapon_def.name}{C.RESET} ({w.weapon_def.weapon_type.value}) "
                  f"| Dmg: {w.effective_damage:.0f} | Cond: {w.condition:.0%}{ammo_info}")

        print()
        print(f"  {C.BRIGHT_YELLOW}[B#]{C.RESET} Buy weapon  |  {C.BRIGHT_YELLOW}[E#]{C.RESET} Equip weapon  |  {C.BRIGHT_YELLOW}[R#]{C.RESET} Repair  |  {C.BRIGHT_YELLOW}[Q]{C.RESET} Back")

        choice = prompt_input("  Choice: ").strip().upper()

        if choice.startswith("B") and choice[1:].isdigit():
            idx = int(choice[1:]) - 1
            if 0 <= idx < len(stock):
                weapon, price = stock[idx]
                if self.player.inventory.money >= price:
                    self.player.inventory.money -= price
                    self.player.inventory.weapons.append(WeaponInstance(weapon_def=weapon, current_ammo=weapon.magazine_size))
                    print(f"  {C.BRIGHT_GREEN}Bought {weapon.name} for ${price:,}{C.RESET}")
                    self.player.add_heat(3)
                    wait_for_key()
                else:
                    print(f"  {C.RED}Not enough money!{C.RESET}")
                    wait_for_key()
        elif choice.startswith("E") and choice[1:].isdigit():
            idx = int(choice[1:]) - 1
            if 0 <= idx < len(self.player.inventory.weapons):
                self.player.inventory.equip_weapon(idx)
                print(f"  {C.BRIGHT_GREEN}Equipped {self.player.inventory.weapons[idx].weapon_def.name}{C.RESET}")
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
        elif choice.startswith("R") and choice[1:].isdigit():
            idx = int(choice[1:]) - 1
            if 0 <= idx < len(self.player.inventory.weapons):
                w = self.player.inventory.weapons[idx]
                cost = int((1 - w.condition) * 200)
                if self.player.inventory.money >= cost:
                    self.player.inventory.money -= cost
                    w.repair(0.5)
                    print(f"  {C.BRIGHT_GREEN}Repaired {w.weapon_def.name} for ${cost:,} (now {w.condition:.0%}){C.RESET}")
                else:
                    print(f"  {C.RED}Not enough money!{C.RESET}")
                wait_for_key()
        elif choice == "Q":
            self._goto("city")

    # ─── AMMO SHOP ──────────────────────────────────────────────────

    def _screen_ammo_shop(self):
        clear_screen()
        city = self._city()
        w = get_terminal_width()

        for line in draw_status_bar(self.player, w):
            print(line)

        print(f"\n  {C.BOLD}{C.BRIGHT_YELLOW}🔫 AMMO DEPOT — {city.name}{C.RESET}")
        print(f"  {C.GRAY}{'─' * (w - 4)}{C.RESET}")

        stock = get_ammo_shop_stock()

        print(f"  {C.BOLD}{C.CYAN}{'#':>3} {'Ammo Type':<22} {'Qty/Pack':>8} {'Price':>10} {'You Own':>10}{C.RESET}")
        print(f"  {C.GRAY}{'─' * (w - 4)}{C.RESET}")

        for i, (ammo_type, price, qty) in enumerate(stock, 1):
            owned = self.player.inventory.ammo.get(ammo_type.value, 0)
            print(f"  {C.BRIGHT_YELLOW}{i:>3}{C.RESET} {C.WHITE}{ammo_type.value:<22}{C.RESET} "
                  f"{C.CYAN}{qty:>8}{C.RESET} "
                  f"{C.BRIGHT_GREEN}${price:>8,}{C.RESET} "
                  f"{C.GRAY}{owned:>10}{C.RESET}")

        print()
        print(f"  {C.BRIGHT_YELLOW}[B#]{C.RESET} Buy ammo  |  {C.BRIGHT_YELLOW}[Q]{C.RESET} Back")

        choice = prompt_input("  Choice: ").strip().upper()

        if choice.startswith("B") and choice[1:].isdigit():
            idx = int(choice[1:]) - 1
            if 0 <= idx < len(stock):
                ammo_type, price, qty = stock[idx]
                if self.player.inventory.money >= price:
                    self.player.inventory.money -= price
                    self.player.inventory.add_ammo(ammo_type.value, qty)
                    print(f"  {C.BRIGHT_GREEN}Bought {qty}x {ammo_type.value} for ${price:,}{C.RESET}")
                    # Reload equipped weapon if compatible
                    equipped = self.player.inventory.get_equipped()
                    if equipped and equipped.weapon_def.ammo_type == ammo_type:
                        used = equipped.reload(qty)
                        if used > 0:
                            self.player.inventory.remove_ammo(ammo_type.value, used)
                            print(f"  {C.CYAN}Auto-reloaded {equipped.weapon_def.name} (+{used} rounds){C.RESET}")
                    wait_for_key()
                else:
                    print(f"  {C.RED}Not enough money!{C.RESET}")
                    wait_for_key()
        elif choice == "Q":
            self._goto("city")

    # ─── TRAVEL / MAP SCREEN ───────────────────────────────────────

    def _screen_travel(self):
        clear_screen()
        city = self._city()
        w = get_terminal_width()
        h = get_terminal_height()

        for line in draw_status_bar(self.player, w):
            print(line)

        # Box border header
        print(f"\n{C.BOLD}{C.CYAN}{Box.TL}{Box.H * (w - 2)}{Box.TR}{C.RESET}")
        print(f"{C.CYAN}{Box.V}{C.RESET} {C.BOLD}{C.BRIGHT_CYAN}WORLD MAP — Select Destination{C.RESET}{' ' * (w - 35)} {C.CYAN}{Box.V}{C.RESET}")
        print(f"{C.CYAN}{Box.V}{C.RESET} {C.DIM}Current: {C.BRIGHT_GREEN}{city.name}{C.RESET} | Fuel: {C.YELLOW}{self.player.ship.fuel_capacity}{C.RESET} | Press number to select, T to travel{C.RESET}{' ' * max(0, w - 70)} {C.CYAN}{Box.V}{C.RESET}")
        print(f"{C.CYAN}{Box.LT}{Box.H * (w - 2)}{Box.RT}{C.RESET}")

        # Calculate travel distances
        distances = {}
        for c in self.world.cities:
            if c.id == city.id:
                distances[c.id] = 0
            elif c.id in city.connections:
                distances[c.id] = city.connections[c.id]
            else:
                dx = city.map_x - c.map_x
                dy = city.map_y - c.map_y
                euclidean = math.sqrt(dx * dx + dy * dy)
                distances[c.id] = max(1, int(euclidean / 15))

        # Sort cities by distance
        city_list = sorted(self.world.cities, key=lambda c: distances.get(c.id, 999))

        # Compact table header
        print(f"  {C.BOLD}{C.CYAN}{'#':>3} {'City':<20} {'Region':<16} {'Days':>4} {'Fuel':>5} {'Type':<14}{C.RESET}")
        print(f"  {C.GRAY}{Box.H * (w - 4)}{C.RESET}")

        if not hasattr(self, '_travel_selected'):
            self._travel_selected = 0
        self._travel_selected = max(0, min(self._travel_selected, len(city_list) - 1))

        # Show ALL cities on one page (compact format)
        for i, c in enumerate(city_list):
            is_current = c.id == city.id
            days = distances.get(c.id, 999)
            fuel_cost = days * 3
            is_selected = (i == self._travel_selected)

            if is_current:
                line_color = C.GREEN
                marker = f"{C.BRIGHT_GREEN}@{C.RESET}"
            elif is_selected:
                line_color = C.BRIGHT_YELLOW
                marker = f"{C.BRIGHT_YELLOW}>{C.RESET}"
            else:
                line_color = C.WHITE
                marker = " "

            days_str = f"{days}d" if days < 999 else "???"
            fuel_str = f"{fuel_cost}" if days < 999 else "???"
            print(f"  {marker}{C.BRIGHT_YELLOW}{i + 1:>3}{C.RESET} {line_color}{c.name:<20}{C.RESET} "
                  f"{C.DIM}{c.region:<16}{C.RESET} "
                  f"{C.CYAN}{days_str:>4}{C.RESET} "
                  f"{C.RED}{fuel_str:>5}{C.RESET} "
                  f"{C.DIM}{c.economy_type.value:<14}{C.RESET}")

            # Show hover info for selected city (compact)
            if is_selected and c.id != city.id:
                sorted_prices = sorted(c.prices.items(), key=lambda x: x[1])
                cheap3 = ", ".join(f"{n}=${p}" for n, p in sorted_prices[:2])
                exp3 = ", ".join(f"{n}=${p}" for n, p in sorted_prices[-2:])
                print(f"        {C.GREEN}Cheap: {cheap3}{C.RESET} | {C.RED}Expensive: {exp3}{C.RESET} | Tax: {int(c.tax_rate * 100)}%")

        print(f"  {C.GRAY}{Box.H * (w - 4)}{C.RESET}")
        print()
        print(f"  {C.DIM}[1-N] Select  [T] Travel  [V] View market  [R] Route planner  [M] Map  [Q] Back{C.RESET}")

        choice = prompt_input("  Choice: ").strip().upper()

        if choice == "Q":
            self._goto("city")
        elif choice == "M":
            self._show_mini_map()
        elif choice == "R":
            self._screen_route_planner()
        elif choice == "V":
            selected = city_list[self._travel_selected]
            if selected.id != city.id:
                self._view_city_market(selected)
            else:
                print(f"  {C.YELLOW}You are already here! Go to the market directly.{C.RESET}")
                wait_for_key()
        elif choice == "T" or choice == "":
            selected = city_list[self._travel_selected]
            if selected.id == city.id:
                print(f"  {C.YELLOW}You are already here!{C.RESET}")
                wait_for_key()
            else:
                self._travel_to(selected)
        elif choice.isdigit():
            idx = int(choice) - 1
            if 0 <= idx < len(city_list):
                self._travel_selected = idx

    def _view_city_market(self, target_city: City):
        """View a city's market prices without traveling there."""
        while True:  # Loop instead of recursion to prevent stack overflow
            clear_screen()
            w = get_terminal_width()

            for line in draw_status_bar(self.player, w):
                print(line)

            # Box border header
            print(f"\n{C.BOLD}{C.CYAN}{Box.TL}{Box.H * (w - 2)}{Box.TR}{C.RESET}")
            title = f"MARKET PREVIEW — {target_city.name}"
            print(f"{C.CYAN}{Box.V}{C.RESET} {C.BOLD}{C.BRIGHT_CYAN}{title}{C.RESET}{' ' * max(0, w - 4 - len(title))} {C.CYAN}{Box.V}{C.RESET}")
            print(f"{C.CYAN}{Box.LT}{Box.H * (w - 2)}{Box.RT}{C.RESET}")

            # City info
            print(f"  {C.DIM}{target_city.backstory}{C.RESET}")
            print(f"  Region: {C.BRIGHT_CYAN}{target_city.region}{C.RESET} | Economy: {C.YELLOW}{target_city.economy_type.value}{C.RESET} | Pop: {C.WHITE}{target_city.population:,}{C.RESET}")
            print(f"  Tax: {int(target_city.tax_rate * 100)}% | Fuel: ${target_city.fuel_price}/unit | Port: {'★' * target_city.port_size}{'☆' * (5 - target_city.port_size)}")

            # Events
            events = self.economy.get_city_events(target_city.id)
            if events:
                print(f"  {C.RED}Active Events:{C.RESET}")
                for ev in events:
                    print(f"    • {ev.description} ({ev.days_remaining} days left)")
            print()

            # Separate legal and illegal products
            legal_items = []
            illegal_items = []
            for pname, price in sorted(target_city.prices.items(), key=lambda x: x[1]):
                product = None
                for p in ALL_PRODUCTS:
                    if p.name == pname:
                        product = p
                        break
                if product and product.legal:
                    legal_items.append((pname, price, product))
                elif product:
                    illegal_items.append((pname, price, product))

            # Apply category filter
            if self._market_filter != "All":
                legal_items = [t for t in legal_items if t[2].category.value == self._market_filter]
                illegal_items = [t for t in illegal_items if t[2].category.value == self._market_filter]

            # Apply text search
            if self._market_search:
                search_lower = self._market_search.lower()
                legal_items = [t for t in legal_items if search_lower in t[0].lower()]
                illegal_items = [t for t in illegal_items if search_lower in t[0].lower()]

            # Apply sort
            if self._market_sort == "price_buy":
                legal_items.sort(key=lambda x: x[1])
                illegal_items.sort(key=lambda x: x[1])
            elif self._market_sort == "price_sell":
                legal_items.sort(key=lambda x: x[1], reverse=True)
                illegal_items.sort(key=lambda x: x[1], reverse=True)
            elif self._market_sort == "name":
                legal_items.sort(key=lambda x: x[0].lower())
                illegal_items.sort(key=lambda x: x[0].lower())
            elif self._market_sort == "category":
                legal_items.sort(key=lambda x: (x[2].category.value, x[1]))
                illegal_items.sort(key=lambda x: (x[2].category.value, x[1]))
            elif self._market_sort == "profit":
                legal_items.sort(key=lambda x: x[1] - x[2].base_price, reverse=True)
                illegal_items.sort(key=lambda x: x[1] - x[2].base_price, reverse=True)

            # Legal items
            if legal_items:
                print(f"  {C.GREEN}{C.BOLD}── LEGAL PRODUCTS ({len(legal_items)}) ──{C.RESET}")
                print(f"  {C.BOLD}{C.CYAN}{'Product':<20} {'Category':<14} {'Base':>7} {'Here':>7} {'vs Base':>10}{C.RESET}")
                print(f"  {C.GRAY}{Box.H * (w - 4)}{C.RESET}")
                for pname, price, product in legal_items:
                    base = product.base_price
                    ratio = price / base if base else 1
                    if ratio < 0.6:
                        indicator = f"{C.BRIGHT_GREEN}CHEAP!{C.RESET}"
                        name_color = C.BRIGHT_GREEN
                    elif ratio < 0.85:
                        indicator = f"{C.GREEN}Cheap{C.RESET}"
                        name_color = C.GREEN
                    elif ratio > 1.4:
                        indicator = f"{C.BRIGHT_RED}EXPENSIVE!{C.RESET}"
                        name_color = C.BRIGHT_RED
                    elif ratio > 1.15:
                        indicator = f"{C.RED}Pricey{C.RESET}"
                        name_color = C.RED
                    else:
                        indicator = f"{C.GRAY}Normal{C.RESET}"
                        name_color = C.WHITE
                    print(f"  {name_color}{pname:<20}{C.RESET} {C.DIM}{product.category.value:<14}{C.RESET} "
                          f"{C.WHITE}${base:>5,}{C.RESET} {name_color}${price:>5,}{C.RESET} {indicator}")
                print(f"  {C.GRAY}{Box.H * (w - 4)}{C.RESET}")

            # Illegal items (black market preview)
            if illegal_items:
                print(f"  {C.RED}{C.BOLD}── BLACK MARKET ({len(illegal_items)}) ──{C.RESET}")
                print(f"  {C.BOLD}{C.RED}{'Product':<20} {'Category':<14} {'Base':>7} {'Here':>7} {'vs Base':>10}{C.RESET}")
                print(f"  {C.GRAY}{Box.H * (w - 4)}{C.RESET}")
                for pname, price, product in illegal_items:
                    base = product.base_price
                    ratio = price / base if base else 1
                    if ratio < 0.6:
                        indicator = f"{C.BRIGHT_GREEN}CHEAP!{C.RESET}"
                        name_color = C.BRIGHT_GREEN
                    elif ratio < 0.85:
                        indicator = f"{C.GREEN}Cheap{C.RESET}"
                        name_color = C.GREEN
                    elif ratio > 1.4:
                        indicator = f"{C.BRIGHT_RED}EXPENSIVE!{C.RESET}"
                        name_color = C.BRIGHT_RED
                    elif ratio > 1.15:
                        indicator = f"{C.RED}Pricey{C.RESET}"
                        name_color = C.RED
                    else:
                        indicator = f"{C.GRAY}Normal{C.RESET}"
                        name_color = C.WHITE
                    print(f"  {C.RED}🏴{C.RESET} {name_color}{pname:<20}{C.RESET} {C.DIM}{product.category.value:<14}{C.RESET} "
                          f"{C.WHITE}${base:>5,}{C.RESET} {name_color}${price:>5,}{C.RESET} {indicator}")
                print(f"  {C.GRAY}{Box.H * (w - 4)}{C.RESET}")

            total = len(legal_items) + len(illegal_items)
            print(f"  {C.DIM}All {total} products shown | Filter: {self._market_filter} | Sort: {self._market_sort.replace('_', ' ').title()}{C.RESET}")
            print(f"  {C.CYAN}[F]{C.RESET} Filter  |  {C.CYAN}[S]{C.RESET} Sort  |  {C.CYAN}[T]{C.RESET} Search  |  {C.CYAN}[A]{C.RESET} Reset  |  {C.DIM}[Q] Return{C.RESET}")
            if self._market_search:
                print(f"  {C.DIM}Search: \"{self._market_search}\"{C.RESET}")

            choice = prompt_input("  Choice: ").strip().upper()
            if choice == "F":
                self._market_select_filter()
            elif choice == "S":
                self._market_select_sort()
            elif choice == "T":
                search = prompt_input("  Search product name: ").strip()
                self._market_search = search
            elif choice == "A":
                self._market_filter = "All"
                self._market_sort = "price_buy"
                self._market_search = ""
            elif choice == "Q" or choice == "":
                self._market_search = ""
                break

    def _show_mini_map(self):
        """Show the ASCII art mini-map."""
        clear_screen()
        city = self._city()
        w = get_terminal_width()

        map_lines = draw_ascii_map(
            self.world.cities,
            current_city_id=city.id,
            selected_id=self.selected_city_id,
            width=min(70, w - 4),
            height=min(18, get_terminal_height() - 8),
        )

        print(f"\n{C.BOLD}{C.CYAN}{Box.TL}{Box.H * (w - 2)}{Box.TR}{C.RESET}")
        print(f"{C.CYAN}{Box.V}{C.RESET} {C.BOLD}{C.BRIGHT_CYAN}WORLD MAP{C.RESET}{' ' * (w - 12)} {C.CYAN}{Box.V}{C.RESET}")
        print(f"{C.CYAN}{Box.LT}{Box.H * (w - 2)}{Box.RT}{C.RESET}")
        print(f"  {C.DIM}@ = You are here | O = Major city | o = Minor city | . = Route{C.RESET}")
        print()

        for line in map_lines:
            print(f"  {line}")

        print()
        # Legend for selected city
        if self.selected_city_id >= 0 and self.selected_city_id < len(self.world.cities):
            sc = self.world.cities[self.selected_city_id]
            print(f"  {C.BOLD}Selected: {C.BRIGHT_YELLOW}{sc.name}{C.RESET} ({sc.region})")
            sorted_prices = sorted(sc.prices.items(), key=lambda x: x[1])
            print(f"  Cheapest: {C.BRIGHT_GREEN}{sorted_prices[0][0]} ${sorted_prices[0][1]}{C.RESET}")
            print(f"  Most expensive: {C.BRIGHT_RED}{sorted_prices[-1][0]} ${sorted_prices[-1][1]}{C.RESET}")

        wait_for_key()

    # ─── BLACK MARKET SCREEN ────────────────────────────────────────

    def _screen_black_market(self):
        """Black market - high risk illegal goods with huge markups."""
        clear_screen()
        city = self._city()
        w = get_terminal_width()

        for line in draw_status_bar(self.player, w):
            print(line)

        # Black market header
        print(f"\n{C.BOLD}{C.RED}{Box.TL}{Box.H * (w - 2)}{Box.TR}{C.RESET}")
        print(f"{C.RED}{Box.V}{C.RESET} {C.BOLD}{C.BRIGHT_RED}🏴 BLACK MARKET — {city.name}{C.RESET}{' ' * max(0, w - len(city.name) - 30)} {C.RED}{Box.V}{C.RESET}")
        print(f"{C.RED}{Box.V}{C.RESET} {C.DIM}Illegal goods, no questions asked. Heat rises fast here!{C.RESET}{' ' * max(0, w - 52)} {C.RED}{Box.V}{C.RESET}")
        print(f"{C.RED}{Box.LT}{Box.H * (w - 2)}{Box.RT}{C.RESET}")

        # Black market shows ALL illegal goods from the city's actual prices
        illegal_products = []
        for pname in city.prices:
            product = None
            for p in ALL_PRODUCTS:
                if p.name == pname:
                    product = p
                    break
            if product and not product.legal:
                # Use actual city prices for illegal goods (higher markup on buy)
                bm_rp = self._pass_recent_purchases()
                bm_rs = self._pass_recent_sales()
                bm_price = calculate_buy_price(city, pname, self.player.skills.negotiation, self.player.skills.business, bm_rp)
                bm_sell = calculate_sell_price(city, pname, self.player.skills.negotiation, self.player.skills.business, bm_rs)
                availability = get_market_availability(city, pname)
                owned = self.player.inventory.cargo.get(pname, 0)
                illegal_products.append((product, bm_price, bm_sell, availability, owned))

        if not illegal_products:
            print(f"  {C.DIM}No illegal goods available in this city.{C.RESET}")
            print(f"  {C.DIM}Try Smuggler's Dens or cities with high crime levels.{C.RESET}")
        else:
            # Apply category filter to black market
            if self._market_filter != "All":
                illegal_products = [t for t in illegal_products if t[0].category.value == self._market_filter]

            # Apply text search
            if self._market_search:
                search_lower = self._market_search.lower()
                illegal_products = [t for t in illegal_products if search_lower in t[0].name.lower()]

            # Apply sort (consistent with regular market)
            if self._market_sort == "price_buy":
                illegal_products.sort(key=lambda x: x[1])  # Buy price ascending (cheapest first)
            elif self._market_sort == "price_sell":
                illegal_products.sort(key=lambda x: x[2], reverse=True)  # Sell price descending
            elif self._market_sort == "name":
                illegal_products.sort(key=lambda x: x[0].name.lower())
            elif self._market_sort == "category":
                illegal_products.sort(key=lambda x: (x[0].category.value, x[1]))
            elif self._market_sort == "profit":
                illegal_products.sort(key=lambda x: x[2] - x[1], reverse=True)  # Best margin first
            else:
                illegal_products.sort(key=lambda x: x[1])  # default: buy price ascending

            # Show current filter/sort
            filter_info = f"Filter: {self._market_filter} | Sort: {self._market_sort.replace('_', ' ').title()}"
            print(f"  {C.DIM}{filter_info} | {len(illegal_products)} items{C.RESET}")
            print()

            print(f"  {C.BOLD}{C.RED}{'#':>3} {'':1} {'Product':<20} {'Buy':>8} {'Sell':>8} {'Own':>4} {'Risk':<12}{C.RESET}")
            print(f"  {C.GRAY}{Box.H * (w - 4)}{C.RESET}")

            for i, (product, bm_price, bm_sell, bm_avail, owned) in enumerate(illegal_products, 1):
                # Risk indicator based on product rarity and heat generation
                risk = product.volatility + product.rarity
                if risk > 1.0:
                    risk_str = f"{C.RED}VERY HIGH{C.RESET}"
                elif risk > 0.7:
                    risk_str = f"{C.BRIGHT_RED}HIGH{C.RESET}"
                else:
                    risk_str = f"{C.YELLOW}MEDIUM{C.RESET}"

                # Stock indicator
                if bm_avail > 0.7:
                    stk = f"{C.GREEN}H{C.RESET}"
                elif bm_avail > 0.4:
                    stk = f"{C.YELLOW}M{C.RESET}"
                else:
                    stk = f"{C.RED}L{C.RESET}"

                print(f"  {C.BRIGHT_YELLOW}{i:>3}{C.RESET} {C.RED}I{C.RESET} {C.WHITE}{product.name:<20}{C.RESET} "
                      f"{C.BRIGHT_GREEN}${bm_price:>6,}{C.RESET} "
                      f"{C.RED}${bm_sell:>6,}{C.RESET} "
                      f"{stk} {C.CYAN}{owned:>4}{C.RESET} "
                      f"{risk_str}")

            print(f"  {C.GRAY}{Box.H * (w - 4)}{C.RESET}")
            print(f"  {C.RED}⚠  Every purchase adds 3-10 Heat! Illegal goods risk confiscation!{C.RESET}")
            print()
            print(f"  {C.BRIGHT_YELLOW}[B#]{C.RESET} Buy  |  {C.BRIGHT_YELLOW}[S#]{C.RESET} Sell  |  {C.BRIGHT_YELLOW}[Q]{C.RESET} Back")
            print(f"  {C.CYAN}[F]{C.RESET} Filter  |  {C.CYAN}[S]{C.RESET} Sort  |  {C.CYAN}[T]{C.RESET} Search  |  {C.CYAN}[A]{C.RESET} Reset")
            if self._market_search:
                print(f"  {C.DIM}Search: \"{self._market_search}\"{C.RESET}")

        choice = prompt_input("  Choice: ").strip().upper()

        if choice.startswith("B") and choice[1:].isdigit():
            idx = int(choice[1:]) - 1
            if 0 <= idx < len(illegal_products):
                product, bm_price, bm_sell, bm_avail, owned = illegal_products[idx]
                qty_str = prompt_input(f"  Buy how many {product.name} @ ${bm_price:,} each? [1]: ").strip()
                qty = int(qty_str) if qty_str.isdigit() else 1
                total_cost = bm_price * qty
                cargo_space = self.player.ship.cargo_capacity - self.player.inventory.total_cargo()

                if total_cost > self.player.inventory.money:
                    print(f"  {C.RED}Not enough money! Need ${total_cost:,}, have ${self.player.inventory.money:,}{C.RESET}")
                elif qty > cargo_space:
                    print(f"  {C.RED}Not enough cargo space! Need {qty}, have {cargo_space}{C.RESET}")
                else:
                    self.player.inventory.money -= total_cost
                    self.player.inventory.add_cargo(product.name, qty, bm_price)
                    heat_gain = random.randint(3, 10)
                    self.player.add_heat(heat_gain)
                    print(f"  {C.BRIGHT_GREEN}Bought {qty}x {product.name} for ${total_cost:,}{C.RESET}")
                    print(f"  {C.RED}Heat +{heat_gain}! (Current: {self.player.heat}/100){C.RESET}")
                    # Trigger cop QTE when buying illegal goods
                    skill_bonus = self.player.skills.navigation + self.player.skills.combat
                    qte_result = trigger_cop_qte(self.player.heat, skill_bonus)
                    if qte_result["triggered"]:
                        if qte_result["penalty_money"] > 0:
                            self.player.inventory.money = max(0, self.player.inventory.money - qte_result["penalty_money"])
                        if qte_result["heat_gain"] != 0:
                            self.player.add_heat(qte_result["heat_gain"])
                        if qte_result["confiscate"]:
                            self.player.inventory.remove_cargo(product.name, qty)
                            print(f"  {C.RED}Illegal goods confiscated by police!{C.RESET}")
                            wait_for_key()
                            return  # Transaction cancelled
                wait_for_key()
        elif choice.startswith("S") and choice[1:].isdigit():
            idx = int(choice[1:]) - 1
            if 0 <= idx < len(illegal_products):
                product, bm_price, bm_sell, bm_avail, owned = illegal_products[idx]
                if owned <= 0:
                    print(f"  {C.RED}You don't have any {product.name} to sell!{C.RESET}")
                else:
                    qty_str = prompt_input(f"  Sell how many {product.name} @ ${bm_sell:,} each? [1-{owned}]: ").strip()
                    qty = int(qty_str) if qty_str.isdigit() else min(1, owned)
                    qty = min(qty, owned)
                    total_earned = bm_sell * qty
                    self.player.inventory.money += total_earned
                    bm_profit = self.player.inventory.remove_cargo(product.name, qty, bm_sell)
                    if bm_profit > 0:
                        self.player.total_profit += bm_profit
                    # Selling illegal goods also adds heat
                    self.player.add_heat(random.randint(1, 3))
                    # Trigger cop QTE when selling illegal goods
                    skill_bonus = self.player.skills.navigation + self.player.skills.combat
                    qte_result = trigger_cop_qte(self.player.heat, skill_bonus)
                    if qte_result["triggered"]:
                        if qte_result["penalty_money"] > 0:
                            self.player.inventory.money = max(0, self.player.inventory.money - qte_result["penalty_money"])
                        if qte_result["heat_gain"] != 0:
                            self.player.add_heat(qte_result["heat_gain"])
                    print(f"  {C.BRIGHT_GREEN}Sold {qty}x {product.name} for ${total_earned:,}{C.RESET}")
                wait_for_key()
        elif choice == "F":
            self._black_market_select_filter()
        elif choice == "S":
            self._black_market_select_sort()
        elif choice == "T":
            search = prompt_input("  Search product name: ").strip()
            self._market_search = search
        elif choice == "A":
            self._market_filter = "All"
            self._market_sort = "price_buy"
            self._market_search = ""
        elif choice == "Q":
            self._market_filter = "All"
            self._market_search = ""
            self._goto("city")

    def _black_market_select_filter(self):
        """Let the user pick a category to filter by for black market."""
        categories = []
        for cat in Category:
            count = sum(1 for p in ALL_PRODUCTS if p.category == cat and not p.legal)
            if count > 0:
                categories.append((cat.value, count))

        clear_screen()
        w = get_terminal_width()
        print(f"\n  {C.BOLD}{C.BRIGHT_RED}FILTER BLACK MARKET BY CATEGORY{C.RESET}")
        print(f"  {C.GRAY}{Box.H * (w - 4)}{C.RESET}")
        print(f"  {C.BRIGHT_YELLOW}[0]{C.RESET} {C.WHITE}All Categories{C.RESET} {C.DIM}(show everything){C.RESET}")
        for i, (cat_name, count) in enumerate(categories, 1):
            marker = f" {C.BRIGHT_GREEN}*{C.RESET}" if self._market_filter == cat_name else ""
            print(f"  {C.BRIGHT_YELLOW}[{i}]{C.RESET} {C.WHITE}{cat_name:<16}{C.RESET} {C.DIM}({count} items){C.RESET}{marker}")
        print()

        cat_choice = prompt_input("  Select category [0]: ").strip()
        if cat_choice == "0" or cat_choice == "":
            self._market_filter = "All"
        elif cat_choice.isdigit():
            idx = int(cat_choice) - 1
            if 0 <= idx < len(categories):
                self._market_filter = categories[idx][0]

    def _black_market_select_sort(self):
        """Let the user pick a sort mode for black market."""
        sort_options = [
            ("price_buy", "Buy Price (highest first)", f"{C.RED}$ High -> Low{C.RESET}"),
            ("price_sell", "Sell Price (highest first)", f"{C.RED}$ High -> Low{C.RESET}"),
            ("name", "Product Name (A-Z)", f"{C.CYAN}A -> Z{C.RESET}"),
            ("category", "Category (grouped)", f"{C.YELLOW}By type{C.RESET}"),
            ("profit", "Profit Margin (best first)", f"{C.BRIGHT_GREEN}Max margin{C.RESET}"),
        ]

        clear_screen()
        w = get_terminal_width()
        print(f"\n  {C.BOLD}{C.BRIGHT_RED}SORT BLACK MARKET BY{C.RESET}")
        print(f"  {C.GRAY}{Box.H * (w - 4)}{C.RESET}")
        for i, (key, label, desc) in enumerate(sort_options, 1):
            marker = f" {C.BRIGHT_GREEN}*{C.RESET}" if self._market_sort == key else ""
            print(f"  {C.BRIGHT_YELLOW}[{i}]{C.RESET} {C.WHITE}{label:<28}{C.RESET} {desc}{marker}")
        print()

        sort_choice = prompt_input("  Select sort [1]: ").strip()
        if sort_choice.isdigit():
            idx = int(sort_choice) - 1
            if 0 <= idx < len(sort_options):
                self._market_sort = sort_options[idx][0]

    # ─── ROUTE PLANNER SCREEN ───────────────────────────────────────

    def _screen_route_planner(self):
        """Plan multi-city trading routes for maximum profit."""
        clear_screen()
        city = self._city()
        w = get_terminal_width()

        for line in draw_status_bar(self.player, w):
            print(line)

        # Route planner header
        print(f"\n{C.BOLD}{C.CYAN}{Box.TL}{Box.H * (w - 2)}{Box.TR}{C.RESET}")
        print(f"{C.CYAN}{Box.V}{C.RESET} {C.BOLD}{C.BRIGHT_CYAN}ROUTE PLANNER{C.RESET}{' ' * (w - 17)} {C.CYAN}{Box.V}{C.RESET}")
        print(f"{C.CYAN}{Box.V}{C.RESET} {C.DIM}Plan the most profitable multi-city trading route{C.RESET}{' ' * max(0, w - 52)} {C.CYAN}{Box.V}{C.RESET}")
        print(f"{C.CYAN}{Box.LT}{Box.H * (w - 2)}{Box.RT}{C.RESET}")

        print(f"\n  {C.BOLD}{C.WHITE}Your Current Cargo:{C.RESET}")
        if self.player.inventory.cargo:
            total_value = 0
            for pname, qty in self.player.inventory.cargo.items():
                rp = self._pass_recent_purchases()
                buy_price = calculate_buy_price(city, pname, self.player.skills.negotiation, self.player.skills.business, rp)
                # Find best sell price
                best_city = None
                best_sell = 0
                for c in self.world.cities:
                    if pname in c.prices:
                        sp = calculate_sell_price(c, pname, self.player.skills.negotiation, self.player.skills.business)
                        if sp > best_sell:
                            best_sell = sp
                            best_city = c
                if best_city:
                    print(f"    {C.WHITE}{pname} x{qty}{C.RESET} — Best sell at {C.BRIGHT_CYAN}{best_city.name}{C.RESET} for ${best_sell:,} each")
                    total_value += best_sell * qty
            print(f"    {C.GREEN}Total potential value: ${total_value:,}{C.RESET}")
        else:
            print(f"    {C.DIM}No cargo to plan routes for. Buy something first!{C.RESET}")

        # Find profitable routes from current city
        print(f"\n  {C.BOLD}{C.BRIGHT_YELLOW}Most Profitable Routes from {city.name}:{C.RESET}")
        print(f"  {C.GRAY}{Box.H * (w - 4)}{C.RESET}")

        routes = []
        for dest in self.world.cities:
            if dest.id == city.id:
                continue
            days = city.connections.get(dest.id, 0)
            if days == 0:
                # Estimate via heuristic
                dx = city.map_x - dest.map_x
                dy = city.map_y - dest.map_y
                days = max(1, int(math.sqrt(dx*dx + dy*dy) / 15))

            fuel_cost = days * 3
            if self.player.ship.fuel_capacity < fuel_cost:
                continue

            # Calculate profit potential (capped by cargo capacity)
            profit = 0
            cargo_used = 0
            cargo_cap = self.player.ship.cargo_capacity - self.player.inventory.total_cargo()
            for pname in city.prices:
                if cargo_used >= cargo_cap:
                    break
                buy_here_rp = self._pass_recent_purchases()
                buy_here = calculate_buy_price(city, pname, self.player.skills.negotiation, self.player.skills.business, buy_here_rp)
                sell_there = calculate_sell_price(dest, pname, self.player.skills.negotiation, self.player.skills.business)
                if sell_there > buy_here:
                    profit += (sell_there - buy_here)
                    cargo_used += 1

            if profit > 0:
                routes.append((dest, days, fuel_cost, profit))

        routes.sort(key=lambda x: x[3] / max(1, x[2]), reverse=True)  # Sort by profit/fuel ratio

        for i, (dest, days, fuel_cost, profit) in enumerate(routes[:10], 1):
            profit_per_fuel = profit / fuel_cost if fuel_cost > 0 else 0
            color = C.BRIGHT_GREEN if profit_per_fuel > 10 else (C.GREEN if profit_per_fuel > 5 else C.YELLOW)
            print(f"  {C.BRIGHT_YELLOW}{i}.{C.RESET} {C.WHITE}{dest.name:<20}{C.RESET} "
                  f"{C.CYAN}{days}d{C.RESET} | {C.RED}{fuel_cost} fuel{C.RESET} | "
                  f"{color}${profit:,} profit{C.RESET} | "
                  f"{C.GREEN}{profit_per_fuel:.0f}/fuel{C.RESET}")

        if not routes:
            print(f"  {C.DIM}No profitable routes found from here.{C.RESET}")

        print(f"\n  {C.DIM}[1-10] Select route  [Q] Back to city{C.RESET}")

        choice = prompt_input("  Choice: ").strip().upper()

        if choice.isdigit():
            idx = int(choice) - 1
            if 0 <= idx < len(routes):
                dest, days, fuel_cost, profit = routes[idx]
                print(f"  {C.CYAN}Route: {city.name} -> {dest.name} ({days} days){C.RESET}")
                print(f"  {C.GREEN}Estimated profit: ${profit:,}{C.RESET}")
                if prompt_yes_no("  Travel now?"):
                    self._travel_to(dest)
                return
        elif choice == "Q":
            self._goto("city")

    def _show_travel_animation(self, source_name: str, dest_name: str, days: int):
        """Show an ASCII art travel animation, 1 day = ~3 seconds, skippable."""
        # Wave frames for ocean travel
        wave_frames = [
            ['  ~~~~   ~~~~~~~~   ~~~~   ~~~~~~~~   ~~~~',
             ' ~~~~~~  ~~~~~~~~  ~~~~~~  ~~~~~~~~  ~~~~~~',
             '~~~~~~~~ ~~~~~~~~ ~~~~~~  ~~~~~~~~ ~~~~~~~~'],
            ['   ~~~~ ~~~~~~~~   ~~~~ ~~~~~~~~   ~~~~  ',
             '  ~~~~~~ ~~~~~~~~  ~~~~~~ ~~~~~~~~  ~~~~~~ ',
             ' ~~~~~~~~ ~~~~~~~ ~~~~~~~ ~~~~~~~ ~~~~~~~~'],
            [' ~~~~   ~~~~~~~~   ~~~~   ~~~~~~~~   ~~~~',
             '~~~~~~  ~~~~~~~~  ~~~~~~~  ~~~~~~~~  ~~~~~~',
             '  ~~~~~~ ~~~~~~~ ~~~~~~~~  ~~~~~~ ~~~~~~~~'],
        ]
        
        # Ship art frames
        ship_frames = [
            ['        |~~|',
             '   __/  ||  \\__',
             '  /  \\==||==/  \\',
             ' (====)``(====)',
             '  \\__/    \\__/'],
            ['         |~~|',
             '    __/  ||  \\__',
             '   /  \\==||==/  \\',
             '  (====)``(====)',
             '   \\__/    \\__/'],
        ]
        
        for day_num in range(1, days + 1):
            day_start = time.time()
            for frame_idx in range(3):  # 3 animation frames per day
                elapsed = time.time() - day_start
                if elapsed >= 2.5:  # Skip after 2.5 seconds per day
                    break
                clear_screen()
                w = get_terminal_width()
                
                # Header
                print(f"\n  {C.BOLD}{C.BRIGHT_CYAN}VOYAGE{C.RESET}")
                print(f"  {C.WHITE}{source_name}{C.RESET} -> {C.BRIGHT_GREEN}{dest_name}{C.RESET}")
                print(f"  {C.GRAY}{'=' * 50}{C.RESET}")
                print()
                
                # Day counter
                progress = day_num / days
                filled = int(30 * progress)
                empty = 30 - filled
                print(f"  Day {day_num}/{days}  [{C.BRIGHT_GREEN}{'#' * filled}{C.DIM}{'.' * empty}{C.RESET}]")
                print()
                
                # Ship animation
                ship = ship_frames[frame_idx % 2]
                for line in ship:
                    print(f"    {C.BRIGHT_CYAN}{line}{C.RESET}")
                print()
                
                # Waves
                wave = wave_frames[frame_idx % 3]
                for line in wave:
                    print(f"  {C.CYAN}{line}{C.RESET}")
                print()
                
                # Status
                print(f"  {C.DIM}Sailing through open waters...{C.RESET}")
                print(f"  {C.GRAY}{'=' * 50}{C.RESET}")
                print(f"  {C.DIM}Press any key to skip animation{C.RESET}")
                
                # Non-blocking read for skip
                skipped = False
                if sys.platform == 'win32':
                    if msvcrt and msvcrt.kbhit():
                        msvcrt.getch()
                        skipped = True
                else:
                    if select.select([sys.stdin], [], [], 0.1)[0]:
                        sys.stdin.read(1)
                        skipped = True
                if skipped:
                    # Advance remaining days instantly
                    remaining = days - day_num
                    for _ in range(remaining):
                        self.player.advance_day()
                    return
                time.sleep(0.8)  # ~0.8s per frame
            
            # Advance day
            self.player.advance_day()

    def _travel_to(self, destination: City):
        """Execute travel to destination city."""
        source = self._city()
        if destination.id == source.id:
            print(f"  {C.YELLOW}You are already here!{C.RESET}")
            wait_for_key()
            return

        # Calculate actual travel days using BFS
        path = find_path_bfs(self.world.cities, source.id, destination.id)
        if not path or len(path) < 2:
            days = source.connections.get(destination.id, 999)
        else:
            days = 0
            for k in range(len(path) - 1):
                a, b = path[k], path[k + 1]
                days += self.world.cities[a].connections.get(b, 1)
        fuel_cost = days * 3

        if days >= 999:
            print(f"  {C.RED}No route found to {destination.name}!{C.RESET}")
            wait_for_key()
            return
        if self.player.ship.fuel_capacity < fuel_cost:
            print(f"  {C.RED}Not enough fuel! Need {fuel_cost}, have {self.player.ship.fuel_capacity}{C.RESET}")
            wait_for_key()
            return

        # Calculate estimated profit from cargo
        cargo_profit = 0
        for pname, qty in self.player.inventory.cargo.items():
            rp = self._pass_recent_purchases()
            buy_price = calculate_buy_price(self._city(), pname, self.player.skills.negotiation, self.player.skills.business, rp)
            sell_price = calculate_sell_price(destination, pname, self.player.skills.negotiation, self.player.skills.business)
            cargo_profit += max(0, sell_price - buy_price) * qty

        # Show travel summary with profit estimate
        print(f"\n  {C.CYAN}Travel to {destination.name}?{C.RESET}")
        print(f"  Days: {days} | Fuel: {fuel_cost} | Crew morale may decrease")
        if cargo_profit > 0:
            print(f"  {C.BRIGHT_GREEN}Estimated cargo profit: +${cargo_profit:,}{C.RESET}")
        elif self.player.inventory.total_cargo() > 0:
            print(f"  {C.DIM}Cargo may lose value at this destination{C.RESET}")
        if not prompt_yes_no("  Proceed?"):
            return

        # Show travel animation
        self._show_travel_animation(source.name, destination.name, days)

        # Execute travel
        self.player.ship.fuel_capacity -= fuel_cost
        self.player.current_city_id = destination.id

        # Reset anti-farming counters on travel to new city
        self._recent_purchases.clear()
        self._recent_sales.clear()

        if destination.id not in self.player.cities_visited:
            self.player.cities_visited.append(destination.id)

        # Random encounters during travel
        encounter_chance = 0.3 + self.player.heat / 200
        if self.player.ship.radar > 0:
            encounter_chance *= (1 - self.player.ship.radar / 100)

        self.travel_events_resolved = []
        num_encounters = 0
        for day in range(days):
            if random.random() < encounter_chance / days:
                num_encounters += 1

        for _ in range(min(num_encounters, 3)):
            event = generate_travel_event(self.player.skills.get_all(), self.player.heat, self.player.difficulty)
            resolved = self._resolve_travel_event(event)
            if resolved:
                self.travel_events_resolved.append(resolved)
            # Check if player died
            if self.player.ship.hp <= 0:
                self.player.alive = False
                self._goto("gameover")
                return

        # Weekly price updates — major supply/demand/rarity shifts
        if self.player.week > self.player.last_event_week:
            self.player.last_event_week = self.player.week
            self.economy.generate_weekly_events(self.world.cities)
            update_prices(self.world.cities, weekly=True)
            self.news_today, self.price_effects = generate_newspaper(self.world.cities, self.player.day)
            self._apply_price_effects()

        print(f"\n  {C.BRIGHT_GREEN}Arrived at {destination.name}!{C.RESET}")
        wait_for_key()
        self._goto("city")

    def _resolve_travel_event(self, event: TravelEvent) -> Optional[dict]:
        """Resolve a travel event with player choices."""
        clear_screen()
        print(f"\n  {C.BOLD}{C.BRIGHT_RED}⚔️  ENCOUNTER!{C.RESET}")
        print(f"  {C.BOLD}{C.YELLOW}{event.title}{C.RESET}")
        print(f"  {C.WHITE}{event.description}{C.RESET}")
        print()

        # Show choices
        for i, (choice_text, _) in enumerate(event.choices, 1):
            print(f"    {C.BRIGHT_YELLOW}[{i}]{C.RESET} {choice_text}")

        choice = prompt_input("\n  Choice: ").strip()
        idx = int(choice) - 1 if choice.isdigit() else -1

        if 0 <= idx < len(event.choices):
            choice_key = event.choices[idx][1]
            outcome = event.outcomes.get(choice_key, {})

            print(f"\n  {C.CYAN}{outcome.get('description', 'Nothing happens.')}{C.RESET}")

            # Apply effects
            if "damage" in outcome:
                self.player.ship.take_damage(outcome["damage"])
                print(f"  {C.RED}Ship took {outcome['damage']} damage!{C.RESET}")
            if "fuel_cost" in outcome:
                self.player.ship.fuel_capacity = max(0, self.player.ship.fuel_capacity - outcome["fuel_cost"])
            if "money" in outcome:
                self.player.inventory.money += outcome["money"]
                print(f"  {C.BRIGHT_GREEN}Gained ${outcome['money']:,}{C.RESET}")
            if "money_cost" in outcome:
                self.player.inventory.money = max(0, self.player.inventory.money - outcome["money_cost"])
                print(f"  {C.RED}Lost ${outcome['money_cost']:,}{C.RESET}")
            if "heat" in outcome:
                self.player.add_heat(outcome["heat"])
                if outcome["heat"] > 0:
                    print(f"  {C.RED}Heat +{outcome['heat']}{C.RESET}")
                else:
                    print(f"  {C.GREEN}Heat {outcome['heat']}{C.RESET}")
            if "time_cost" in outcome:
                for _ in range(outcome["time_cost"]):
                    self.player.advance_day()
            if "lose_cargo_pct" in outcome:
                pct = outcome["lose_cargo_pct"]
                lost_items = {}
                for pname, qty in list(self.player.inventory.cargo.items()):
                    lost = max(1, int(qty * pct))
                    self.player.inventory.remove_cargo(pname, lost)
                    lost_items[pname] = lost
                if lost_items:
                    items_str = ", ".join(f"{qty}x {name}" for name, qty in lost_items.items())
                    print(f"  {C.RED}Lost cargo: {items_str}{C.RESET}")
            if "random_cargo" in outcome:
                product = random.choice(ALL_PRODUCTS)
                qty = random.randint(1, 5)
                if self.player.inventory.total_cargo() + qty <= self.player.ship.cargo_capacity:
                    self.player.inventory.add_cargo(product.name, qty)
                    print(f"  {C.BRIGHT_GREEN}Found {qty}x {product.name}!{C.RESET}")
            if "confiscate" in outcome:
                # Confiscate some illegal goods
                for pname in list(self.player.inventory.cargo.keys()):
                    product = None
                    for p in ALL_PRODUCTS:
                        if p.name == pname:
                            product = p
                            break
                    if product and not product.legal:
                        qty = self.player.inventory.cargo[pname]
                        self.player.inventory.remove_cargo(pname, qty)
                        print(f"  {C.RED}Confiscated {qty}x {pname}!{C.RESET}")
                        break
            if "reputation" in outcome:
                for group, amount in outcome["reputation"].items():
                    self.player.reputation.adjust(group, amount)
            if "moral" in outcome:
                print(f"  {C.DIM}{outcome['moral']}{C.RESET}")

            # Handle combat
            if outcome.get("combat"):
                num_enemies = outcome.get("combat_enemies", 1)
                is_boss = outcome.get("combat_boss", False)
                self.combat_state = spawn_encounter(1.5 if is_boss else 1.0)
                self.combat_log = []
                self._goto("combat")
                return {"event": event.title, "choice": choice_key, "outcome": outcome}

            wait_for_key()
            return {"event": event.title, "choice": choice_key, "outcome": outcome}

        return None

    # ─── COMBAT SCREEN ──────────────────────────────────────────────

    def _screen_combat(self):
        # Player uses equipped weapon in all encounters
        equipped = self.player.inventory.get_equipped()
        if not self.combat_state:
            self._goto("city")
            return

        clear_screen()
        equipped = self.player.inventory.get_equipped()
        weapon_name = equipped.weapon_def.name if equipped else "Fists"

        for line in draw_combat_scene(
            self.player.ship.hp, self.player.ship.max_hp,
            self.combat_state.enemies, self.combat_log, weapon_name
        ):
            print(line)

        print()
        print(f"  {C.BRIGHT_YELLOW}[1]{C.RESET} Attack  |  {C.BRIGHT_YELLOW}[2]{C.RESET} Defend  |  {C.BRIGHT_YELLOW}[3]{C.RESET} Use Item  |  {C.BRIGHT_YELLOW}[4]{C.RESET} Flee")
        print(f"  {C.DIM}[W] Switch weapon  |  [R] Reload{C.RESET}")

        choice = prompt_input("  Action: ").strip().upper()

        if choice == "1":
            self._combat_attack()
        elif choice == "2":
            self._combat_defend()
        elif choice == "3":
            self._combat_use_item()
        elif choice == "4":
            self._combat_flee()
        elif choice == "W":
            self._combat_switch_weapon()
        elif choice == "R":
            self._combat_reload()

        # Check combat end
        if self.combat_state.all_dead:
            self._combat_victory()
        elif self.player.ship.hp <= 0:
            self.player.alive = False
            self._goto("gameover")

    def _combat_attack(self):
        equipped = self.player.inventory.get_equipped()
        if not equipped:
            self.combat_log.append("You punch with your bare fists!")
            dmg, crit, desc = calc_damage(5, 60, 0, 0.05)
        else:
            # Check ammo
            if equipped.current_ammo <= 0:
                if not self.player.consume_ammo(equipped):
                    self.combat_log.append(f"No ammo for {equipped.weapon_def.name}! Switch weapon or reload.")
                    return
            else:
                equipped.use_ammo(1)

            # Consume crew bonus
            crew_bonus = sum(c.combat_bonus for c in self.player.crew if c.in_combat)
            ship_weapon_bonus = self.player.ship.upgrades.get("weapons", 0)

            total_dmg = equipped.effective_damage + crew_bonus + ship_weapon_bonus
            total_acc = equipped.effective_accuracy + crew_bonus

            dmg, crit, desc = calc_damage(total_dmg, total_acc, 0, equipped.weapon_def.crit_chance, equipped.weapon_def.armor_pierce)
            equipped.damage_condition(0.02)

            # Splash damage
            if equipped.weapon_def.splash > 0:
                for enemy in self.combat_state.alive_enemies:
                    splash_dmg = max(1, dmg // 2)
                    enemy["hp"] = max(0, enemy["hp"] - splash_dmg)
                self.combat_log.append(f"💥 Splash damage hits all enemies!")

        # Pick target (lowest HP enemy)
        alive = self.combat_state.alive_enemies
        if alive:
            target = min(alive, key=lambda e: e["hp"])
            target["hp"] = max(0, target["hp"] - dmg)
            self.combat_log.append(f"You hit {target['def'].name} for {dmg}! {desc}")

            if target["hp"] <= 0:
                self.combat_log.append(f"☠️  {target['def'].name} is defeated!")
                self.player.skills.improve("combat", 2)

        self.player.skills.improve("combat", 1)
        self._combat_enemy_turn()

    def _combat_defend(self):
        self.combat_log.append("You take a defensive stance! Damage reduced this turn.")
        self.player.ship.armor += 5  # Temporary
        self._combat_enemy_turn()
        self.player.ship.armor -= 5

    def _combat_use_item(self):
        # Use bandages or medkit
        bandages = self.player.inventory.cargo.get("Bandages", 0)
        painkillers = self.player.inventory.cargo.get("Painkillers", 0)

        if bandages > 0:
            self.player.inventory.remove_cargo("Bandages", 1)
            heal = random.randint(10, 25)
            self.player.ship.heal(heal)
            self.combat_log.append(f"Used bandages. Healed {heal} HP!")
        elif painkillers > 0:
            self.player.inventory.remove_cargo("Painkillers", 1)
            heal = random.randint(5, 15)
            self.player.ship.heal(heal)
            self.combat_log.append(f"Used painkillers. Healed {heal} HP!")
        else:
            self.combat_log.append("No healing items available!")
            return

        self._combat_enemy_turn()

    def _combat_flee(self):
        nav = self.player.skills.navigation
        success = random.random() * 100 < (30 + nav)
        if success:
            self.combat_log.append("You managed to flee!")
            self.combat_state.fled = True
            self._goto("city")
        else:
            self.combat_log.append("Failed to flee!")
            self._combat_enemy_turn()

    def _combat_switch_weapon(self):
        weapons = self.player.inventory.weapons
        print(f"\n  Weapons:")
        for i, w in enumerate(weapons):
            eq = " [E]" if i == self.player.inventory.equipped_weapon else ""
            print(f"    [{i + 1}] {w.weapon_def.name} ({w.weapon_def.weapon_type.value}) - Cond: {w.condition:.0%}{eq}")

        choice = prompt_input("  Select weapon: ").strip()
        if choice.isdigit():
            idx = int(choice) - 1
            if 0 <= idx < len(weapons):
                self.player.inventory.equip_weapon(idx)
                self.combat_log.append(f"Switched to {weapons[idx].weapon_def.name}")

    def _combat_reload(self):
        equipped = self.player.inventory.get_equipped()
        if not equipped:
            self.combat_log.append("Nothing to reload!")
            return
        if equipped.weapon_def.ammo_type:
            ammo_count = self.player.inventory.get_ammo_count(equipped.weapon_def.ammo_type)
            if ammo_count > 0:
                used = equipped.reload(ammo_count)
                self.player.inventory.remove_ammo(equipped.weapon_def.ammo_type, used)
                self.combat_log.append(f"Reloaded! +{used} rounds")
            else:
                self.combat_log.append("No ammo available!")

    def _combat_enemy_turn(self):
        for enemy in self.combat_state.alive_enemies:
            edef = enemy["def"]
            ship_armor = self.player.ship.armor
            crew_defense = sum(c.combat_bonus // 2 for c in self.player.crew if c.in_combat)

            dmg, crit, desc = calc_damage(
                edef.damage, edef.accuracy,
                ship_armor + crew_defense,
                edef.damage / 200,  # crit chance based on enemy power
            )
            if dmg > 0:
                actual = self.player.ship.take_damage(dmg)
                self.combat_log.append(f"{edef.name} hits you for {actual}! {desc}")
            else:
                self.combat_log.append(f"{edef.name} misses!")

        # Update round
        self.combat_state.round_num += 1

    def _combat_victory(self):
        clear_screen()
        print(f"\n  {C.BOLD}{C.BRIGHT_GREEN}🏆 VICTORY!{C.RESET}")
        print()

        total_money = 0
        for enemy in self.combat_state.enemies:
            edef = enemy["def"]
            loot_min, loot_max = edef.loot_money
            money = random.randint(loot_min, loot_max)
            total_money += money
            print(f"  {C.WHITE}{edef.name}{C.RESET}: {C.BRIGHT_GREEN}+${money:,}{C.RESET}")

            # Loot item
            if random.random() < edef.loot_chance and edef.loot_item:
                print(f"    {C.CYAN}Found: {edef.loot_item}{C.RESET}")

        self.player.inventory.money += total_money
        self.player.total_profit += total_money
        self.player.total_kills += len(self.combat_state.enemies)

        print(f"\n  {C.BOLD}Total loot: {C.BRIGHT_GREEN}${total_money:,}{C.RESET}")
        self.combat_state = None
        self.combat_log = []
        wait_for_key()
        self._goto("city")

    # ─── CREW SCREEN ────────────────────────────────────────────────

    def _screen_crew(self):
        clear_screen()
        w = get_terminal_width()

        for line in draw_status_bar(self.player, w):
            print(line)

        print(f"\n  {C.BOLD}{C.BRIGHT_WHITE}👥 CREW MANAGEMENT{C.RESET}")
        print(f"  {C.GRAY}{'─' * (w - 4)}{C.RESET}")

        if self.player.crew:
            for i, c in enumerate(self.player.crew, 1):
                hp_bar = draw_health_bar(c.hp, c.max_hp, 10)
                morale_bar = draw_progress_bar(c.morale, 100, 10,
                    C.GREEN if c.morale > 60 else (C.YELLOW if c.morale > 30 else C.RED))
                combat = f"{C.BRIGHT_RED}[COMBAT]{C.RESET}" if c.in_combat else ""
                traits_str = ", ".join(c.traits[:2])

                print(f"  {C.BRIGHT_YELLOW}{i}.{C.RESET} {C.BOLD}{c.name}{C.RESET} — {C.CYAN}{c.role}{C.RESET} {combat}")
                print(f"     HP: {hp_bar} {c.hp}/{c.max_hp} | Morale: {morale_bar} {c.morale}%")
                print(f"     Skill: {c.skill} | Salary: ${c.salary}/day | Loyalty: {c.loyalty}")
                print(f"     Traits: {C.DIM}{traits_str}{C.RESET}")
                print(f"     {C.GRAY}{'─' * (w - 6)}{C.RESET}")
        else:
            print(f"  {C.DIM}No crew members. Hire some at the crew hall!{C.RESET}")

        print()
        print(f"  {C.DIM}Total daily salary: ${sum(c.salary for c in self.player.crew)}/day{C.RESET}")
        print()
        print(f"  {C.BRIGHT_YELLOW}[H]{C.RESET} Hire crew  |  {C.BRIGHT_YELLOW}[F]{C.RESET} Fire crew  |  {C.BRIGHT_YELLOW}[C]{C.RESET} Toggle combat role  |  {C.BRIGHT_YELLOW}[Q]{C.RESET} Back")

        choice = prompt_input("  Choice: ").strip().upper()

        if choice == "H":
            self._hire_crew()
        elif choice == "F":
            self._fire_crew()
        elif choice == "C":
            self._toggle_combat_crew()
        elif choice == "Q":
            self._goto("city")

    def _hire_crew(self):
        from game.player import generate_random_crew
        available = generate_random_crew(3)
        print(f"\n  {C.BOLD}Available for hire:{C.RESET}")
        for i, c in enumerate(available, 1):
            print(f"    {C.BRIGHT_YELLOW}{i}.{C.RESET} {c.name} ({c.role}) — Skill: {c.skill}, Salary: ${c.salary}/day")

        choice = prompt_input("  Hire which? [Q to cancel]: ").strip().upper()
        if choice.isdigit():
            idx = int(choice) - 1
            if 0 <= idx < len(available):
                if len(self.player.crew) >= 12:
                    print(f"  {C.RED}Crew is full! (max 12){C.RESET}")
                else:
                    hire_cost = available[idx].salary * 10
                    if self.player.inventory.money >= hire_cost:
                        self.player.inventory.money -= hire_cost
                        self.player.crew.append(available[idx])
                        print(f"  {C.BRIGHT_GREEN}Hired {available[idx].name}! (Signing bonus: ${hire_cost:,}){C.RESET}")
                    else:
                        print(f"  {C.RED}Can't afford the signing bonus!{C.RESET}")
                wait_for_key()

    def _fire_crew(self):
        if not self.player.crew:
            return
        choice = prompt_input("  Fire which crew member? [number]: ").strip()
        if choice.isdigit():
            idx = int(choice) - 1
            if 0 <= idx < len(self.player.crew):
                name = self.player.crew[idx].name
                del self.player.crew[idx]
                print(f"  {C.YELLOW}Fired {name}.{C.RESET}")
                wait_for_key()

    def _toggle_combat_crew(self):
        for i, c in enumerate(self.player.crew, 1):
            status = f"{C.RED}[COMBAT]{C.RESET}" if c.in_combat else f"{C.DIM}[SUPPORT]{C.RESET}"
            print(f"    {i}. {c.name} ({c.role}) {status}")

        choice = prompt_input("  Toggle which? [number]: ").strip()
        if choice.isdigit():
            idx = int(choice) - 1
            if 0 <= idx < len(self.player.crew):
                self.player.crew[idx].in_combat = not self.player.crew[idx].in_combat

    # ─── SHIP SCREEN ────────────────────────────────────────────────

    def _screen_ship(self):
        clear_screen()
        w = get_terminal_width()
        ship = self.player.ship

        for line in draw_status_bar(self.player, w):
            print(line)

        print(f"\n  {C.BOLD}{C.BRIGHT_WHITE}🚢 {ship.name}{C.RESET}")
        print(f"  {C.GRAY}{'─' * (w - 4)}{C.RESET}")

        hp_bar = draw_health_bar(ship.hp, ship.max_hp, 20)
        fuel_bar = draw_progress_bar(ship.fuel_capacity, ship.fuel_capacity, 20, C.CYAN)
        cargo_used = self.player.inventory.total_cargo()

        stats = [
            f"  Hull:        {hp_bar} {ship.hp}/{ship.max_hp}",
            f"  Fuel:        {fuel_bar} {ship.fuel_capacity}/{ship.fuel_capacity}",
            f"  Cargo:       {C.CYAN}{cargo_used}/{ship.cargo_capacity}{C.RESET}",
            f"  Speed:       {C.WHITE}{ship.speed}{C.RESET}",
            f"  Armor:       {C.WHITE}{ship.armor}{C.RESET}",
            f"  Hidden:      {C.WHITE}{ship.hidden_capacity}{C.RESET} units",
            f"  Radar:       {C.WHITE}{ship.radar}%{C.RESET} encounter avoidance",
            f"  Auto-repair: {C.WHITE}{ship.autorepair}{C.RESET} HP/day",
        ]
        for s in stats:
            print(s)

        print(f"\n  {C.BOLD}Upgrades:{C.RESET}")
        from game.data import SHIP_UPGRADES
        for i, upgrade in enumerate(SHIP_UPGRADES, 1):
            owned = ship.upgrades.get(upgrade["stat"], 0)
            cost_mult = 1 + owned * 0.5
            cost = int(upgrade["cost"] * cost_mult)
            status = f"{C.BRIGHT_GREEN}✓ Owned x{owned}{C.RESET}" if owned else f"{C.BRIGHT_GREEN}${cost:,}{C.RESET}"
            print(f"    {C.BRIGHT_YELLOW}{i}.{C.RESET} {upgrade['name']:<25} {upgrade['desc']:<35} {status}")

        # Refuel option
        city = self._city()
        fuel_price = city.fuel_price
        max_refuel = ship.fuel_capacity
        print(f"\n  {C.BRIGHT_YELLOW}[F]{C.RESET} Refuel ship (${fuel_price}/unit, current fuel: {ship.fuel_capacity})")
        # Repair option
        repair_cost = int((ship.max_hp - ship.hp) * 5)
        print(f"\n  {C.BRIGHT_YELLOW}[R]{C.RESET} Repair hull (${repair_cost:,})")
        print(f"  {C.BRIGHT_YELLOW}[Q]{C.RESET} Back")

        choice = prompt_input("  Choice: ").strip().upper()

        if choice == "Q":
            self._goto("city")
        elif choice == "F":
            fuel_price = city.fuel_price
            amt_str = prompt_input(f"  Refuel how many units? (Max: {ship.fuel_capacity}, Price: ${fuel_price}/unit): ").strip()
            if amt_str.isdigit():
                amt = int(amt_str)
                total = amt * fuel_price
                if self.player.inventory.money >= total and amt > 0:
                    self.player.inventory.money -= total
                    ship.fuel_capacity += amt
                    print(f"  {C.BRIGHT_GREEN}Refueled {amt} units for ${total:,}{C.RESET}")
                else:
                    print(f"  {C.RED}Not enough money or invalid amount!{C.RESET}")
            wait_for_key()
        elif choice == "R":
            if repair_cost > 0 and self.player.inventory.money >= repair_cost:
                self.player.inventory.money -= repair_cost
                ship.hp = ship.max_hp
                print(f"  {C.BRIGHT_GREEN}Ship fully repaired!{C.RESET}")
            elif repair_cost <= 0:
                print(f"  {C.GREEN}Ship is already at full health!{C.RESET}")
            else:
                print(f"  {C.RED}Not enough money!{C.RESET}")
            wait_for_key()
        elif choice.isdigit():
            idx = int(choice) - 1
            if 0 <= idx < len(SHIP_UPGRADES):
                upgrade = SHIP_UPGRADES[idx]
                owned = ship.upgrades.get(upgrade["stat"], 0)
                cost = int(upgrade["cost"] * (1 + owned * 0.5))
                if self.player.inventory.money >= cost:
                    self.player.inventory.money -= cost
                    ship.apply_upgrade(upgrade["stat"], upgrade["value"])
                    print(f"  {C.BRIGHT_GREEN}Installed {upgrade['name']}!{C.RESET}")
                else:
                    print(f"  {C.RED}Not enough money! Need ${cost:,}{C.RESET}")
                wait_for_key()

    # ─── BANK SCREEN ────────────────────────────────────────────────

    def _screen_bank(self):
        clear_screen()
        w = get_terminal_width()

        for line in draw_status_bar(self.player, w):
            print(line)

        print(f"\n  {C.BOLD}{C.BRIGHT_YELLOW}🏦 BANK{C.RESET}")
        print(f"  {C.GRAY}{'─' * (w - 4)}{C.RESET}")
        print(f"  Wallet: {C.BRIGHT_GREEN}${self.player.inventory.money:,}{C.RESET}")
        print(f"  Account: {C.CYAN}${self.bank.bank.balance:,}{C.RESET}")
        print(f"  Debt: {C.RED}${self.bank.bank.debt:,}{C.RESET} / $10,000 max")
        print(f"  Interest Rate: {C.YELLOW}{self.bank.bank.interest_rate*100:.1f}%{C.RESET} (charged every 3-4 days)")
        # Debt danger warning
        if self.bank.bank.debt >= 8000:
            print(f"  {C.RED}{C.BOLD}DANGER: Debt over $8,000 = GAME OVER! Repay immediately!{C.RESET}")
        elif self.bank.bank.debt >= 5000:
            print(f"  {C.YELLOW}Warning: High debt level. Interest compounds quickly!{C.RESET}")
        print(f"  Interest Rate: {C.YELLOW}{self.bank.bank.interest_rate*100:.1f}%{C.RESET} (charged every 3-4 days)")
        # Debt danger warning
        if self.bank.bank.debt >= 8000:
            print(f"  {C.RED}{C.BOLD}DANGER: Debt over $8,000 = GAME OVER! Repay immediately!{C.RESET}")
        elif self.bank.bank.debt >= 5000:
            print(f"  {C.YELLOW}Warning: High debt level. Interest compounds quickly!{C.RESET}")

        if self.bank.bank.investments:
            print(f"\n  {C.BOLD}Investments:{C.RESET}")
            for name, amount in self.bank.bank.investments.items():
                print(f"    {C.WHITE}{name}{C.RESET}: {C.BRIGHT_GREEN}${amount:,}{C.RESET}")

        print()
        print(f"  {C.BOLD}Actions:{C.RESET}")
        print(f"    {C.BRIGHT_YELLOW}[1]{C.RESET} Deposit money")
        print(f"    {C.BRIGHT_YELLOW}[2]{C.RESET} Withdraw money")
        print(f"    {C.BRIGHT_YELLOW}[3]{C.RESET} Take a loan {C.DIM}(max $10,000){C.RESET}")
        print(f"    {C.BRIGHT_YELLOW}[4]{C.RESET} Repay loan")
        print(f"    {C.BRIGHT_YELLOW}[5]{C.RESET} Invest")
        print(f"    {C.BRIGHT_YELLOW}[Q]{C.RESET} Back")

        choice = prompt_input("  Choice: ").strip().upper()

        if choice == "1":
            amt = prompt_input("  Amount to deposit: $").strip()
            if amt.isdigit() and self.bank.bank.deposit(int(amt)):
                self.player.inventory.money -= int(amt)
                print(f"  {C.BRIGHT_GREEN}Deposited ${int(amt):,}{C.RESET}")
                wait_for_key()
        elif choice == "2":
            amt = prompt_input("  Amount to withdraw: $").strip()
            if amt.isdigit() and self.bank.bank.withdraw(int(amt)):
                self.player.inventory.money += int(amt)
                print(f"  {C.BRIGHT_GREEN}Withdrew ${int(amt):,}{C.RESET}")
                wait_for_key()
        elif choice == "3":
            amt = prompt_input("  Loan amount: $").strip()
            if amt.isdigit():
                self.bank.bank.take_loan(int(amt))
                self.player.bank_debt = self.bank.bank.debt
                self.player.inventory.money += int(amt)
                print(f"  {C.BRIGHT_GREEN}Loan approved! +${int(amt):,}{C.RESET}")
                wait_for_key()
        elif choice == "4":
            amt = prompt_input(f"  Repay how much? (debt: ${self.bank.bank.debt:,}): $").strip()
            if amt.isdigit():
                if self.bank.bank.repay_loan(int(amt)):
                    self.player.bank_debt = self.bank.bank.debt
                    self.player.inventory.money -= int(amt)
                    print(f"  {C.BRIGHT_GREEN}Loan repaid!{C.RESET}")
                wait_for_key()
        elif choice == "5":
            print(f"\n  {C.BOLD}Investment Options:{C.RESET}")
            for i, inv in enumerate(INVESTMENT_OPTIONS, 1):
                risk_color = C.GREEN if inv.risk_level == "low" else (C.YELLOW if inv.risk_level == "medium" else C.RED)
                print(f"    {i}. {inv.name} — {inv.description}")
                print(f"       Risk: {risk_color}{inv.risk_level}{C.RESET} | Min: ${inv.min_investment:,} | Return: ~{inv.expected_return*100:.0f}%/month")
            inv_choice = prompt_input("  Invest in which? [Q]: ").strip().upper()
            if inv_choice.isdigit():
                idx = int(inv_choice) - 1
                if 0 <= idx < len(INVESTMENT_OPTIONS):
                    inv = INVESTMENT_OPTIONS[idx]
                    amt = prompt_input(f"  Amount to invest (min ${inv.min_investment:,}): $").strip()
                    if amt.isdigit() and int(amt) >= inv.min_investment:
                        if self.bank.bank.invest(inv.name, int(amt)):
                            self.player.inventory.money -= int(amt)
                            print(f"  {C.BRIGHT_GREEN}Invested ${int(amt):,} in {inv.name}!{C.RESET}")
                        wait_for_key()
        elif choice == "Q":
            self._goto("city")

    # ─── WAREHOUSE SCREEN ───────────────────────────────────────────

    def _screen_warehouse(self):
        clear_screen()
        city = self._city()
        w = get_terminal_width()

        for line in draw_status_bar(self.player, w):
            print(line)

        wh = self.bank.warehouses.get(city.id)

        print(f"\n  {C.BOLD}{C.BRIGHT_WHITE}📦 WAREHOUSE — {city.name}{C.RESET}")
        print(f"  {C.GRAY}{'─' * (w - 4)}{C.RESET}")

        if wh:
            print(f"  Capacity: {wh.used_capacity}/{wh.capacity}")
            print(f"  Security: Level {wh.security_level} | Guards: {wh.guards}")
            print(f"  Monthly cost: ${wh.monthly_cost}")
            print()

            if wh.goods:
                print(f"  {C.BOLD}Stored goods:{C.RESET}")
                for pname, qty in sorted(wh.goods.items()):
                    print(f"    {C.WHITE}{pname:<20} x{qty}{C.RESET}")
            else:
                print(f"  {C.DIM}Warehouse is empty.{C.RESET}")

            print()
            print(f"  {C.BRIGHT_YELLOW}[S]{C.RESET} Store cargo  |  {C.BRIGHT_YELLOW}[R]{C.RESET} Retrieve  |  {C.BRIGHT_YELLOW}[U]{C.RESET} Upgrade  |  {C.BRIGHT_YELLOW}[G]{C.RESET} Hire guard  |  {C.BRIGHT_YELLOW}[Q]{C.RESET} Back")

            choice = prompt_input("  Choice: ").strip().upper()

            if choice == "S":
                pname = prompt_input("  Product name: ").strip()
                if pname in self.player.inventory.cargo:
                    qty = int(prompt_input("  Quantity: ").strip() or "1")
                    stored = wh.store(pname, qty)
                    self.player.inventory.remove_cargo(pname, stored)
                    print(f"  {C.BRIGHT_GREEN}Stored {stored}x {pname}{C.RESET}")
                    wait_for_key()
            elif choice == "R":
                pname = prompt_input("  Product name: ").strip()
                if pname in wh.goods:
                    qty = int(prompt_input("  Quantity: ").strip() or "1")
                    retrieved = wh.retrieve(pname, qty)
                    if self.player.inventory.total_cargo() + retrieved <= self.player.ship.cargo_capacity:
                        self.player.inventory.add_cargo(pname, retrieved)
                        print(f"  {C.BRIGHT_GREEN}Retrieved {retrieved}x {pname}{C.RESET}")
                    else:
                        print(f"  {C.RED}Not enough cargo space!{C.RESET}")
                    wait_for_key()
            elif choice == "U":
                cost = wh.capacity * 20
                if self.player.inventory.money >= cost:
                    self.player.inventory.money -= cost
                    wh.upgrade_capacity(cost)
                    print(f"  {C.BRIGHT_GREEN}Warehouse upgraded! Capacity: {wh.capacity}{C.RESET}")
                else:
                    print(f"  {C.RED}Need ${cost:,}{C.RESET}")
                wait_for_key()
            elif choice == "G":
                cost = wh.hire_guards()
                if cost > 0 and self.player.inventory.money >= cost:
                    self.player.inventory.money -= cost
                    print(f"  {C.BRIGHT_GREEN}Guard hired! Security level: {wh.security_level}{C.RESET}")
                elif cost == 0:
                    print(f"  {C.YELLOW}Max guards reached!{C.RESET}")
                else:
                    print(f"  {C.RED}Not enough money!{C.RESET}")
                wait_for_key()
            elif choice == "Q":
                self._goto("city")
        else:
            cost = 3000
            print(f"  {C.DIM}No warehouse in this city.{C.RESET}")
            print(f"  {C.BRIGHT_YELLOW}[B]{C.RESET} Buy warehouse (${cost:,})  |  {C.BRIGHT_YELLOW}[Q]{C.RESET} Back")

            choice = prompt_input("  Choice: ").strip().upper()
            if choice == "B":
                if self.player.inventory.money >= cost:
                    self.player.inventory.money -= cost
                    self.bank.buy_warehouse(city.id, city.name)
                    print(f"  {C.BRIGHT_GREEN}Warehouse purchased!{C.RESET}")
                else:
                    print(f"  {C.RED}Not enough money!{C.RESET}")
                wait_for_key()
            elif choice == "Q":
                self._goto("city")

    # ─── MARKET INTELLIGENCE SCREEN ────────────────────────────────

    def _screen_market_intelligence(self):
        """Show market intelligence -- cheapest cities per item, profit opportunities."""
        clear_screen()
        w = get_terminal_width()
        current_city = self._city()

        for line in draw_status_bar(self.player, w):
            print(line)

        print(f"\n  {C.BOLD}{C.BRIGHT_YELLOW}MARKET INTELLIGENCE{C.RESET}")
        print(f"  {C.DIM}Where to buy cheap, where to sell high{C.RESET}")
        print(f"  {C.GRAY}{'=' * (w - 4)}{C.RESET}")

        # --- Section 1: Best buy opportunities from current city inventory ---
        if self.player.inventory.cargo:
            print(f"\n  {C.BOLD}{C.BRIGHT_GREEN}YOUR CARGO -- Best Sell Prices:{C.RESET}")
            print(f"  {C.GRAY}{'-' * (w - 4)}{C.RESET}")
            print(f"  {C.CYAN}{'Product':<18} {'Qty':>4} {'Bought':>8} {'Best City':<20} {'Sell':>8} {'Profit':>10}{C.RESET}")
            print(f"  {C.GRAY}{'-' * (w - 4)}{C.RESET}")

            for pname, qty in sorted(self.player.inventory.cargo.items()):
                # Find the city with the highest sell price for this product
                best_city = None
                best_price = 0
                worst_price = 999999
                for city in self.world.cities:
                    if pname in city.prices:
                        sp = calculate_sell_price(city, pname, self.player.skills.negotiation, self.player.skills.business)
                        if sp > best_price:
                            best_price = sp
                            best_city = city
                        if sp < worst_price:
                            worst_price = sp

                # Find buy price at current city
                bought_at_rp = self._pass_recent_purchases()
                bought_at = calculate_buy_price(current_city, pname, self.player.skills.negotiation, self.player.skills.business, bought_at_rp)

                if best_city and best_city.id != current_city.id:
                    profit_per_unit = best_price - bought_at
                    total_profit = profit_per_unit * qty
                    color = C.BRIGHT_GREEN if total_profit > 0 else C.BRIGHT_RED
                    print(f"  {C.WHITE}{pname:<18}{C.RESET} {qty:>4} {C.GRAY}${bought_at:>7,}{C.RESET} "
                          f"{C.BRIGHT_CYAN}{best_city.name:<20}{C.RESET} ${best_price:>7,} "
                          f"{color}{'+' if total_profit >= 0 else ''}{total_profit:>9,}{C.RESET}")
                else:
                    print(f"  {C.WHITE}{pname:<18}{C.RESET} {qty:>4} {C.GRAY}${bought_at:>7,}{C.RESET} "
                          f"{C.DIM}{current_city.name:<20}{C.RESET} {C.DIM}${best_price:>7,}{C.RESET} {C.DIM}{'+' if best_price > bought_at else ''}{best_price - bought_at:>9,}{C.RESET}")
        else:
            print(f"\n  {C.DIM}No cargo in inventory. Buy something to see profit opportunities!{C.RESET}")

        # --- Section 2: Cheapest items at current city vs. most expensive elsewhere ---
        print(f"\n  {C.BOLD}{C.BRIGHT_YELLOW}BUY LOW -- Cheapest Items Here:{C.RESET}")
        print(f"  {C.GRAY}{'-' * (w - 4)}{C.RESET}")
        print(f"  {C.CYAN}{'Product':<18} {'Here':>8} {'Expensive At':<20} {'Price':>8} {'Margin':>10}{C.RESET}")
        print(f"  {C.GRAY}{'-' * (w - 4)}{C.RESET}")

        # Find items that are cheap here and expensive elsewhere
        buy_opportunities = []
        for pname, price_here in current_city.prices.items():
            if price_here <= 0:
                continue
            best_sell = 0
            best_sell_city = None
            for city in self.world.cities:
                if city.id != current_city.id and pname in city.prices:
                    sell_p = calculate_sell_price(city, pname, self.player.skills.negotiation, self.player.skills.business)
                    if sell_p > best_sell:
                        best_sell = sell_p
                        best_sell_city = city

            if best_sell_city and best_sell > price_here:
                margin_pct = ((best_sell - price_here) / price_here) * 100
                buy_opportunities.append((pname, price_here, best_sell_city.name, best_sell, margin_pct))

        buy_opportunities.sort(key=lambda x: -x[4])  # Sort by margin %
        for pname, price_here, exp_city, exp_price, margin in buy_opportunities[:10]:
            margin_color = C.BRIGHT_GREEN if margin > 50 else (C.GREEN if margin > 20 else C.YELLOW)
            print(f"  {C.WHITE}{pname:<18}{C.RESET} {C.GREEN}${price_here:>7,}{C.RESET} "
                  f"{C.BRIGHT_RED}{exp_city:<20}{C.RESET} ${exp_price:>7,} "
                  f"{margin_color}{margin:>9.0f}%{C.RESET}")

        # --- Section 3: Active price effects from newspaper ---
        if self.price_effects:
            print(f"\n  {C.BOLD}{C.RED}ACTIVE MARKET DISRUPTIONS (from newspaper):{C.RESET}")
            print(f"  {C.GRAY}{'-' * (w - 4)}{C.RESET}")
            for pe in self.price_effects[:8]:
                color = C.BRIGHT_RED if pe['effect_type'] == 'surge' else C.BRIGHT_GREEN
                arrow = "^" if pe['effect_type'] == 'surge' else 'v'
                print(f"    {color}{arrow} {pe['product_name']:<18} in {pe['city_name']:<20} {C.DIM}{pe['effect_type']}{C.RESET}")

        print(f"\n  {C.GRAY}{'=' * (w - 4)}{C.RESET}")
        print(f"  {C.DIM}Tip: Buy items where they're cheap (green), travel to expensive cities (red) to sell!{C.RESET}")
        wait_for_key()
        self._goto("city")

    # ─── NEWSPAPER SCREEN ───────────────────────────────────────────

    def _screen_news(self):
        clear_screen()
        if not self.news_today:
            self.news_today, self.price_effects = generate_newspaper(self.world.cities, self.player.day)
            self._apply_price_effects()
        for line in draw_newspaper(self.news_today):
            print(line)
        # Show price effects
        if self.price_effects:
            print(f"\n  {C.BOLD}{C.BRIGHT_YELLOW}MARKET IMPACT:{C.RESET}")
            for pe in self.price_effects[:5]:
                color = C.BRIGHT_RED if pe['effect_type'] == 'surge' else C.BRIGHT_GREEN
                arrow = "UP" if pe['effect_type'] == 'surge' else "DOWN"
                print(f"    {color}{pe['product_name']} prices in {pe['city_name']} -- {arrow}{C.RESET}")
        wait_for_key()
        self._goto("city")

    def _apply_price_effects(self):
        """Apply price effects from newspaper articles to city markets."""
        if not self.price_effects or not self.world:
            return
        for pe in self.price_effects:
            city_name = pe.get('city_name', '')
            product_name = pe.get('product_name', '')
            effect_type = pe.get('effect_type', '')
            magnitude = pe.get('magnitude', 1.0)
            for city in self.world.cities:
                if city.name == city_name and product_name in city.prices:
                    if effect_type == 'surge':
                        city.prices[product_name] = int(city.prices[product_name] * magnitude)
                    elif effect_type == 'drop':
                        city.prices[product_name] = max(1, int(city.prices[product_name] * magnitude))
                    break

    # ─── INVENTORY SCREEN ───────────────────────────────────────────

    def _screen_inventory(self):
        clear_screen()
        w = get_terminal_width()

        for line in draw_status_bar(self.player, w):
            print(line)

        print(f"\n  {C.BOLD}{C.BRIGHT_WHITE}🎒 INVENTORY{C.RESET}")
        print(f"  {C.GRAY}{'─' * (w - 4)}{C.RESET}")

        # Cargo
        print(f"\n  {C.BOLD}Cargo ({self.player.inventory.total_cargo()}/{self.player.ship.cargo_capacity}):{C.RESET}")
        if self.player.inventory.cargo:
            for pname, qty in sorted(self.player.inventory.cargo.items()):
                product = None
                for p in ALL_PRODUCTS:
                    if p.name == pname:
                        product = p
                        break
                legal = f"{C.GREEN}✓{C.RESET}" if (product and product.legal) else f"{C.RED}✗{C.RESET}"
                weight = f"{product.weight * qty:.1f}kg" if product else "?"
                name_color = C.RED if (product and not product.legal) else C.WHITE
                print(f"    {legal} {name_color}{pname:<22}{C.RESET} x{qty:<6} {C.DIM}{weight}{C.RESET}")
        else:
            print(f"  {C.DIM}No cargo.{C.RESET}")

        # Ammo
        print(f"\n  {C.BOLD}Ammunition:{C.RESET}")
        if self.player.inventory.ammo:
            for aname, qty in sorted(self.player.inventory.ammo.items()):
                print(f"    {C.CYAN}{aname:<22} x{qty}{C.RESET}")
        else:
            print(f"  {C.DIM}No ammunition.{C.RESET}")

        # Weapons
        print(f"\n  {C.BOLD}Weapons:{C.RESET}")
        for i, w_inst in enumerate(self.player.inventory.weapons):
            eq = f"{C.BRIGHT_GREEN}[EQUIPPED]{C.RESET} " if i == self.player.inventory.equipped_weapon else ""
            ammo_info = ""
            if w_inst.weapon_def.ammo_type:
                ammo_info = f" | Ammo: {w_inst.current_ammo}/{w_inst.weapon_def.magazine_size}"
            print(f"    {eq}{C.WHITE}{w_inst.weapon_def.name}{C.RESET} "
                  f"({w_inst.weapon_def.weapon_type.value}) "
                  f"| Dmg: {w_inst.effective_damage:.0f} "
                  f"| Cond: {w_inst.condition:.0%}{ammo_info}")

        print()
        wait_for_key()
        self._goto("city")

    # ─── FACTIONS SCREEN ────────────────────────────────────────────

    def _screen_factions(self):
        clear_screen()
        w = get_terminal_width()

        for line in draw_status_bar(self.player, w):
            print(line)

        print(f"\n  {C.BOLD}{C.BRIGHT_WHITE}🤝 FACTION RELATIONSHIPS{C.RESET}")
        print(f"  {C.GRAY}{'─' * (w - 4)}{C.RESET}")

        if self.faction_mgr:
            for name, rel in sorted(self.faction_mgr.relations.items()):
                # Find faction info
                info = next((f for f in FACTIONS if f["name"] == name), {})
                desc = info.get("desc", "")

                if rel.standing > 50:
                    status = f"{C.BRIGHT_GREEN}Allied{C.RESET}"
                    bar_color = C.GREEN
                elif rel.standing > 0:
                    status = f"{C.GREEN}Friendly{C.RESET}"
                    bar_color = C.GREEN
                elif rel.standing > -50:
                    status = f"{C.YELLOW}Neutral{C.RESET}"
                    bar_color = C.YELLOW
                else:
                    status = f"{C.RED}Hostile{C.RESET}"
                    bar_color = C.RED

                bar_len = int(abs(rel.standing) / 10)
                if rel.standing >= 0:
                    bar = f"{bar_color}{'█' * bar_len}{'░' * (10 - bar_len)}{C.RESET}"
                else:
                    bar = f"{bar_color}{'░' * (10 - bar_len)}{'█' * bar_len}{C.RESET}"

                print(f"  {C.BOLD}{name:<22}{C.RESET} {bar} {status} ({rel.standing:+d})")
                if desc:
                    print(f"    {C.DIM}{desc}{C.RESET}")

        print()
        wait_for_key()
        self._goto("city")

    # ─── SKILLS SCREEN ──────────────────────────────────────────────

    def _screen_skills(self):
        clear_screen()
        w = get_terminal_width()

        for line in draw_status_bar(self.player, w):
            print(line)

        print(f"\n  {C.BOLD}{C.BRIGHT_WHITE}📊 SKILLS{C.RESET}")
        print(f"  {C.GRAY}{'─' * (w - 4)}{C.RESET}")

        skills = self.player.skills.get_all()
        for name, value in sorted(skills.items(), key=lambda x: x[1], reverse=True):
            bar = draw_progress_bar(value, 100, 20,
                C.GREEN if value > 60 else (C.YELLOW if value > 30 else C.RED))
            level = "Expert" if value > 80 else ("Skilled" if value > 50 else ("Novice" if value > 20 else "Beginner"))
            print(f"  {name.title():<16} {bar} {value:>3}/100 ({level})")

        print()
        wait_for_key()
        self._goto("city")

    # ─── CHARACTER SCREEN ────────────────────────────────────────────

    def _screen_character(self):
        clear_screen()
        w = get_terminal_width()

        for line in draw_status_bar(self.player, w):
            print(line)

        print(f"\n  {C.BOLD}{C.BRIGHT_WHITE}👤 CHARACTER SHEET{C.RESET}")
        print(f"  {C.GRAY}{'─' * (w - 4)}{C.RESET}")
        print()

        # Basic info
        print(f"  {C.BOLD}Name:{C.RESET}       {C.WHITE}{self.player.name}{C.RESET}")
        print(f"  {C.BOLD}Difficulty:{C.RESET} {C.YELLOW}{self.player.difficulty.title()}{C.RESET}")
        if self.player.character_background:
            print(f"  {C.BOLD}Background:{C.RESET}  {C.CYAN}{self.player.character_background}{C.RESET}")
        print()

        # Core stats
        print(f"  {C.BOLD}{C.BRIGHT_YELLOW}Core Stats:{C.RESET}")
        if self.player.character_stats:
            stat_info = [
                ("trade", "Trade", C.BRIGHT_GREEN, "Buy/sell prices, negotiation, business"),
                ("travel", "Travel", C.BRIGHT_CYAN, "Fuel efficiency, navigation, encounters"),
                ("attack", "Attack", C.BRIGHT_RED, "Combat damage, crits, intimidation"),
                ("defense", "Defense", C.BRIGHT_YELLOW, "Armor, damage reduction, morale"),
            ]
            for stat_name, label, color, desc in stat_info:
                value = self.player.character_stats.get(stat_name, 10)
                bar_width = value // 2
                bar = f"{color}{'█' * bar_width}{'░' * (20 - bar_width)}{C.RESET}"
                print(f"    {label:<10} {bar} {color}{value:>3}{C.RESET}/40  {C.DIM}{desc}{C.RESET}")
        else:
            print(f"    {C.DIM}No character stats (legacy save){C.RESET}")
        print()

        # Perks
        print(f"  {C.BOLD}{C.BRIGHT_YELLOW}Perks:{C.RESET}")
        if self.player.character_perks:
            for perk in self.player.character_perks:
                if hasattr(perk, 'name'):
                    print(f"    {C.GREEN}✓{C.RESET} {C.BOLD}{perk.name}{C.RESET} — {perk.effect}")
                else:
                    print(f"    {C.GREEN}✓{C.RESET} {C.WHITE}{perk}{C.RESET}")
        else:
            print(f"    {C.DIM}No perks selected{C.RESET}")
        print()

        # Derived stats
        print(f"  {C.BOLD}{C.BRIGHT_YELLOW}Derived Stats:{C.RESET}")
        days_played = self.player.day + (self.player.month - 1) * 30 + (self.player.year - 1) * 365
        print(f"    Days survived:    {C.WHITE}{days_played}{C.RESET}")
        print(f"    Total profit:     {C.BRIGHT_GREEN}${self.player.total_profit:,}{C.RESET}")
        print(f"    Trades made:      {C.WHITE}{self.player.total_trades}{C.RESET}")
        print(f"    Kills:            {C.RED}{self.player.total_kills}{C.RESET}")
        print(f"    Cities visited:   {C.WHITE}{len(self.player.cities_visited)}{C.RESET}")
        print(f"    Heat level:       {C.RED}{self.player.heat}{C.RESET}/100")
        print()

        wait_for_key()
        self._goto("city")

    # ─── MISSIONS SCREEN ────────────────────────────────────────────

    def _screen_missions(self):
        clear_screen()
        w = get_terminal_width()

        for line in draw_status_bar(self.player, w):
            print(line)

        print(f"\n  {C.BOLD}{C.BRIGHT_WHITE}📋 FACTION MISSIONS{C.RESET}")
        print(f"  {C.GRAY}{'─' * (w - 4)}{C.RESET}")
        print()

        # Active missions
        active = getattr(self.player, 'active_missions', [])
        if active:
            print(f"  {C.BOLD}{C.BRIGHT_YELLOW}Active Missions:{C.RESET}")
            for i, mission in enumerate(active, 1):
                faction = mission.get('faction', 'Unknown')
                desc = mission.get('desc', 'Unknown mission')
                reward = mission.get('reward', 0)
                standing = mission.get('standing', 0)
                print(f"    {C.BRIGHT_YELLOW}{i}.{C.RESET} {C.BOLD}{faction}{C.RESET} — {desc}")
                print(f"       Reward: {C.BRIGHT_GREEN}${reward:,}{C.RESET} | Standing: {C.GREEN}+{standing}{C.RESET}")
                print()
        else:
            print(f"  {C.DIM}No active missions.{C.RESET}")
            print()

        # Available missions from factions
        print(f"  {C.BOLD}{C.BRIGHT_YELLOW}Available Missions:{C.RESET}")
        print(f"  {C.DIM}Visit faction leaders to accept missions{C.RESET}")
        print()

        # Show faction status
        if self.faction_mgr:
            for name, rel in sorted(self.faction_mgr.relations.items()):
                info = next((f for f in FACTIONS if f["name"] == name), {})
                if rel.standing >= 0 and not rel.is_hostile:
                    status_color = C.GREEN if rel.standing > 0 else C.YELLOW
                    print(f"    {status_color}• {name}{C.RESET} ({rel.standing:+d}) — {C.DIM}{info.get('desc', '')}{C.RESET}")
        print()

        # Mission board
        print(f"  {C.BRIGHT_YELLOW}[A]{C.RESET} Accept new mission  |  {C.BRIGHT_YELLOW}[C]{C.RESET} Complete mission  |  {C.BRIGHT_YELLOW}[Q]{C.RESET} Back")

        choice = prompt_input("  Choice: ").strip().upper()

        if choice == "A":
            self._accept_mission()
        elif choice == "C":
            self._complete_mission()
        elif choice == "Q":
            self._goto("city")

    def _accept_mission(self):
        """Offer a mission from a friendly faction."""
        if not self.faction_mgr:
            print(f"  {C.RED}No faction data available.{C.RESET}")
            wait_for_key()
            return

        # Find factions with positive standing
        friendly = [(name, rel) for name, rel in self.faction_mgr.relations.items()
                     if rel.standing >= -20 and not rel.is_hostile]

        if not friendly:
            print(f"  {C.RED}No factions willing to offer you missions.{C.RESET}")
            wait_for_key()
            return

        print(f"\n  {C.BOLD}Select a faction:{C.RESET}")
        for i, (name, rel) in enumerate(friendly, 1):
            print(f"    {C.BRIGHT_YELLOW}{i}.{C.RESET} {name} (Standing: {rel.standing:+d})")

        choice = prompt_input("  Select faction [Q to cancel]: ").strip().upper()
        if choice == "Q" or not choice.isdigit():
            return

        idx = int(choice) - 1
        if 0 <= idx < len(friendly):
            faction_name, rel = friendly[idx]
            mission = self.faction_mgr.get_faction_mission(faction_name)
            if mission:
                print(f"\n  {C.BOLD}{faction_name} offers:{C.RESET}")
                print(f"    {C.WHITE}{mission['desc']}{C.RESET}")
                print(f"    Reward: {C.BRIGHT_GREEN}${mission['reward']:,}{C.RESET} | Standing: {C.GREEN}+{mission['standing']}{C.RESET}")
                if 'heat' in mission:
                    print(f"    {C.RED}Heat: +{mission['heat']}{C.RESET}")
                if 'money_cost' in mission:
                    print(f"    Cost: {C.RED}${mission['money_cost']:,}{C.RESET}")
                print()

                if prompt_yes_no("  Accept this mission?"):
                    if not hasattr(self.player, 'active_missions'):
                        self.player.active_missions = []
                    # Pick a random target city for the mission
                    target_city = random.choice(self.world.cities) if self.world else None
                    mission_data = {
                        'faction': faction_name,
                        'type': mission['type'],
                        'desc': mission['desc'],
                        'reward': mission['reward'],
                        'standing': mission['standing'],
                        'heat': mission.get('heat', 0),
                        'money_cost': mission.get('money_cost', 0),
                        'target_city_id': target_city.id if target_city else -1,
                        'target_city_name': target_city.name if target_city else 'Unknown',
                        'completed': False,
                    }
                    self.player.active_missions.append(mission_data)
                    print(f"  {C.BRIGHT_GREEN}Mission accepted!{C.RESET}")
                else:
                    print(f"  {C.YELLOW}Mission declined.{C.RESET}")
            else:
                print(f"  {C.DIM}No missions available from this faction.{C.RESET}")
            wait_for_key()

    def _complete_mission(self):
        """Complete an active mission."""
        active = getattr(self.player, 'active_missions', [])
        if not active:
            print(f"  {C.DIM}No active missions to complete.{C.RESET}")
            wait_for_key()
            return

        print(f"\n  {C.BOLD}Select mission to complete:{C.RESET}")
        for i, mission in enumerate(active, 1):
            target = mission.get('target_city_name', 'Unknown')
            status = f"{C.GREEN}[COMPLETE]{C.RESET}" if mission.get('completed') else f"{C.YELLOW}[IN PROGRESS]{C.RESET}"
            print(f"    {C.BRIGHT_YELLOW}{i}.{C.RESET} {mission['faction']} — {mission['desc']}")
            print(f"       Target: {C.CYAN}{target}{C.RESET} | {status}")

        choice = prompt_input("  Select mission [Q to cancel]: ").strip().upper()
        if choice == "Q" or not choice.isdigit():
            return

        idx = int(choice) - 1
        if 0 <= idx < len(active):
            mission = active[idx]

            # Check completion requirements based on mission type
            can_complete = True
            reasons = []

            # Check if player is in the target city
            target_id = mission.get('target_city_id', -1)
            if target_id >= 0 and self.player.current_city_id != target_id:
                can_complete = False
                reasons.append(f"Must be in {mission.get('target_city_name', 'target city')}")

            # Check money cost
            if mission.get('money_cost', 0) > self.player.inventory.money:
                can_complete = False
                reasons.append(f"Need ${mission['money_cost']:,} for mission cost")

            # Check cargo requirements for delivery missions
            if mission.get('type') == 'delivery' and mission.get('cargo_required'):
                for cargo_name, qty_needed in mission['cargo_required'].items():
                    if self.player.inventory.cargo.get(cargo_name, 0) < qty_needed:
                        can_complete = False
                        reasons.append(f"Need {qty_needed}x {cargo_name}")

            if not can_complete:
                print(f"\n  {C.RED}Cannot complete mission:{C.RESET}")
                for reason in reasons:
                    print(f"    {C.DIM}• {reason}{C.RESET}")
                wait_for_key()
                return

            # Apply costs
            if mission.get('money_cost', 0) > 0:
                self.player.inventory.money -= mission['money_cost']
                print(f"  {C.RED}Paid ${mission['money_cost']:,} mission cost{C.RESET}")

            # Apply rewards
            self.player.inventory.money += mission['reward']
            print(f"  {C.BRIGHT_GREEN}Received ${mission['reward']:,} reward{C.RESET}")

            # Apply standing change
            if self.faction_mgr:
                self.faction_mgr.adjust_standing(mission['faction'], mission['standing'])
                print(f"  {C.GREEN}{mission['faction']} standing +{mission['standing']}{C.RESET}")

            # Apply heat
            if mission.get('heat', 0) > 0:
                self.player.add_heat(mission['heat'])
                print(f"  {C.RED}Heat +{mission['heat']}{C.RESET}")

            # Remove mission
            active.pop(idx)
            self.player.active_missions = active
            print(f"\n  {C.BRIGHT_GREEN}Mission completed!{C.RESET}")
            wait_for_key()

    # --- CRIME SCREEN -------------------------------------------------------------

    def _screen_crimes(self):
        """Crime screen with different mini-games for each crime type."""
        from game.qte import trigger_crime_minigame, CRIME_MINIGAMES
        from game.crime import CRIME_TYPES as crime_info
        
        while True:
            clear_screen()
            w = get_terminal_width()
            
            for line in draw_status_bar(self.player, w):
                print(line)
            
            print(f"\n{C.BOLD}{C.RED}{Box.TL}{Box.H * (w - 2)}{Box.TR}{C.RESET}")
            print(f"{C.RED}{Box.V}{C.RESET} {C.BOLD}{C.BRIGHT_RED}CRIMES - Quick Cash, High Risk{C.RESET}" + " " * max(0, w - 40) + f"{C.RED}{Box.V}{C.RESET}")
            print(f"{C.RED}{Box.LT}{Box.H * (w - 2)}{Box.RT}{C.RESET}")
            
            print(f"\n  Wanted Level: {C.RED}{chr(9733) * wanted}{chr(9734) * (5 - wanted)}{C.RESET} | Heat: {C.YELLOW}{self.player.heat}/100{C.RESET}")
            print()
            
            game_names = {
                "codebreaker": "Code Breaker", "quickmatch": "Memory Match",
                "unscramble": "Word Puzzle", "number_sort": "Safe Cracker",
                "reflex": "Reflex Test", "dice": "Dice Roll", "combat": "Combat"
            }
            
            crime_list = []
            for crime_key, (game_type, _desc) in CRIME_MINIGAMES.items():
                info = crime_info.get(crime_key, {"heat": 5, "severity": 1})
                game_name = game_names.get(game_type, game_type.replace("_", " ").title())
                crime_list.append((crime_key, game_name, info))
            
            print(f"  {C.BOLD}{C.CYAN}{chr(35):>3} {chr(9):1} {'Crime':<22} {'Mini-Game':<20} {'Heat':>6} {'Severity':>10}{C.RESET}")
            print(f"  {C.GRAY}{Box.H * (w - 4)}{C.RESET}")
            
            for i, (crime_key, game_name, info) in enumerate(crime_list, 1):
                print(f"  {C.BRIGHT_YELLOW}{i:>3}{C.RESET} {C.WHITE}{crime_key.replace(chr(95), chr(32)).title():<22}{C.RESET} "
                      f"{C.CYAN}{game_name:<20}{C.RESET} "
                      f"{C.RED}+{info.get('heat', 5):>4}{C.RESET} "
                      f"{C.YELLOW}{chr(9679) * info.get('severity', 1)}{chr(9678) * (5 - info.get('severity', 1))}{C.RESET}")
            
            print(f"  {C.GRAY}{Box.H * (w - 4)}{C.RESET}")
            print()
            print(f"  {C.BRIGHT_YELLOW}[1-13]{C.RESET} Commit crime  |  {C.BRIGHT_YELLOW}[Q]{C.RESET} Back")
            
            choice = prompt_input("  Choice: ").strip().upper()
            
            if choice == "Q":
                break
            
            if choice.isdigit():
                idx = int(choice) - 1
                if 0 <= idx < len(crime_list):
                    crime_key = crime_list[idx][0]
                    result = trigger_crime_minigame(crime_key, self.player)
                    
                    if result["success"]:
                        self.player.inventory.money += result["money"]
                    self.player.add_heat(result["heat_gain"])
                    self.player.wanted_level = min(5, self.player.heat // 20)
                    if self.player.wanted_level >= 5:
                        print(f"\n  {C.RED}Wanted level maxed out!{C.RESET}")
                    
                    wait_for_key()

    # ─── GAME OVER ──────────────────────────────────────────────────

    def _screen_gameover(self):
        clear_screen()
        print(f"""
{C.RED}{C.BOLD}
  ╔══════════════════════════════════════════════╗
  ║              GAME OVER                       ║
  ║                                              ║
  ║   Your journey has come to an end...         ║
  ╚══════════════════════════════════════════════╝
{C.RESET}

  {C.BOLD}Final Stats:{C.RESET}
  Name:             {C.WHITE}{self.player.name}{C.RESET}
  Days survived:    {self.player.day + (self.player.month - 1) * 30 + (self.player.year - 1) * 365}
  Final wealth:     {C.BRIGHT_GREEN}${self.player.inventory.money:,}{C.RESET}
  Total profit:     {C.BRIGHT_GREEN}${self.player.total_profit:,}{C.RESET}
  Cities visited:   {len(self.player.cities_visited)}
  Trades made:      {self.player.total_trades}
  Kills:            {self.player.total_kills}
  Heat level:       {self.player.heat}
""")
        wait_for_key("  Press Enter to return to title...")
        self._goto("title")
