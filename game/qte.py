"""
Quick Time Events (QTE) and Smuggler NPC systems for NarcoLife.
- Cop QTEs: Random encounters when dealing illegal goods, with mini-games to escape.
- Smuggler NPC: Random NPC that appears at cities offering discounted illegal goods.
"""
import random
import time
import sys

try:
    import msvcrt
except ImportError:
    msvcrt = None
import select

from game.ui import C, Box, clear_screen, get_terminal_width, prompt_input, wait_for_key, strip_ansi


# ─── Smuggler NPC Names & Flavors ──────────────────────────────────

SMUGGLER_NAMES = [
    "Viper", "Shadow", "Rusty", "Ghost", "Scar", "Crow", "Rat",
    "Slick", "Doc", "Patch", "Fang", "Stitch", "Whisper", "Jinx",
    "Dagger", "Noose", "Vex", "Charm", "Blister", "Rattle",
]

SMUGGLER_GREETINGS = [
    "Psst... you look like someone who appreciates the finer things in life.",
    "Hey there, friend. I've got what you need — no questions asked.",
    "You didn't hear this from me, but I've got a special delivery.",
    "Fancy meeting someone like you here. Got a minute?",
    "I've been watching you. You've got the look of a real operator.",
    "Between you and me, I've got some... exclusive merchandise.",
    "They say trust is earned. How about I earn yours with these prices?",
    "You look like you know the difference between street price and real value.",
]

SMUGGLER_FAREWELLS = [
    "Stay frosty out there. The walls have ears.",
    "Pleasure doing business. Now if you'll excuse me...",
    "Remember — you never saw me. I was never here.",
    "Good luck, friend. You'll need it.",
    "Stay low, stay rich.",
    "Until next time... if there is a next time.",
]


# ─── Cop QTE Scenarios ──────────────────────────────────────────────

COP_SCENARIOS = [
    {
        "title": "UNDERCOVER COP IN THE MARKET",
        "description": "A well-dressed buyer just flashed a badge under their jacket. They know what you're selling!",
        "escape_options": [
            ("Bribe the cop ($500)", "bribe"),
            ("Run for the exit", "run"),
            ("Talk your way out", "talk"),
        ],
    },
    {
        "title": "SQUAD CAR OUTSIDE",
        "description": "You spot a squad car idling across the street. Officers are looking right at you!",
        "escape_options": [
            ("Duck into an alley", "run"),
            ("Act casual and walk away", "talk"),
            ("Offer a bribe ($750)", "bribe"),
        ],
    },
    {
        "title": "STING OPERATION",
        "description": "The buyer pulls out handcuffs instead of cash! This was a setup!",
        "escape_options": [
            ("Drop the goods and run", "run"),
            ("Try to negotiate", "talk"),
            ("Flash cash ($1000)", "bribe"),
        ],
    },
    {
        "title": "DOOR KICK-INS",
        "description": "Armed officers burst through the door! 'FREEZE! Nobody move!'",
        "escape_options": [
            ("Jump out the window", "run"),
            ("Surrender the goods", "surrender"),
            ("Offer everything you have ($1500)", "bribe"),
        ],
    },
    {
        "title": "DETECTIVE ON YOUR TAIL",
        "description": "You notice a detective following you through the market stalls. They're getting closer!",
        "escape_options": [
            ("Lose them in the crowd", "run"),
            ("Confront them boldly", "talk"),
            ("Slip them a bribe ($400)", "bribe"),
        ],
    },
]


# ─── Mini-Game: Code Breaker (type the sequence) ────────────────────

def _mini_game_codebreaker(difficulty="medium"):
    """
    Type the displayed code sequence correctly before time runs out.
    difficulty: easy (4 chars), medium (6 chars), hard (8 chars)
    Returns True if the player escapes, False if caught.
    """
    lengths = {"easy": 4, "medium": 6, "hard": 8}
    time_limits = {"easy": 5.0, "medium": 4.0, "hard": 3.0}
    seq_len = lengths.get(difficulty, 6)
    time_limit = time_limits.get(difficulty, 4.0)

    # Generate sequence from digits and letters
    chars = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"  # No confusing chars like 0/O/I/1
    sequence = "".join(random.choice(chars) for _ in range(seq_len))

    clear_screen()
    w = get_terminal_width()
    print(f"\n  {C.BOLD}{C.BRIGHT_RED}🔐 DECODE THE ESCAPE CODE!{C.RESET}")
    print(f"  {C.GRAY}{'─' * (w - 4)}{C.RESET}")
    print()
    print(f"  {C.BOLD}Type this code to escape:{C.RESET}")
    print()
    print(f"    {C.BOLD}{C.BRIGHT_YELLOW}{sequence}{C.RESET}")
    print()
    print(f"  {C.DIM}You have {time_limit:.0f} seconds...{C.RESET}")
    print()

    start_time = time.time()
    answer = ""
    
    # Non-blocking input with timeout
    while time.time() - start_time < time_limit:
        elapsed = time.time() - start_time
        remaining = max(0, time_limit - elapsed)
        
        # Show countdown
        sys.stdout.write(f"\r  {C.RED}Time: {remaining:.1f}s  Enter: {answer:<{seq_len}}{C.RESET}   ")
        sys.stdout.flush()
        
        if sys.platform == 'win32':
            if msvcrt and msvcrt.kbhit():
                ch = msvcrt.getwch()
                if ch == '\r' or ch == '\n':
                    break
                elif ch == '\b':
                    if answer:
                        answer = answer[:-1]
                elif ch.isalnum() and len(answer) < seq_len:
                    answer += ch.upper()
        else:
            r, _, _ = select.select([sys.stdin], [], [], 0.1)
            if r:
                ch = sys.stdin.read(1)
                if ch == '\n':
                    break
                elif ch == '\b' or ch == '\x7f':
                    if answer:
                        answer = answer[:-1]
                elif ch.isalnum() and len(answer) < seq_len:
                    answer += ch.upper()
    
    print()
    
    if answer == sequence:
        print(f"  {C.BRIGHT_GREEN}✓ Code accepted! You slip away in time!{C.RESET}")
        return True
    else:
        print(f"  {C.RED}✗ Wrong code! The cops close in...{C.RESET}")
        print(f"  {C.DIM}Correct code was: {sequence}{C.RESET}")
        return False


# ─── Mini-Game: Quick Match (pick the right symbol) ─────────────────

def _mini_game_quickmatch(difficulty="medium"):
    """
    A sequence of symbols flashes briefly, then the player must pick the correct one.
    Returns True if the player escapes, False if caught.
    """
    symbols = ["♠", "♥", "♦", "♣", "★", "●", "▲", "■"]
    num_symbols = {"easy": 3, "medium": 4, "hard": 5}.get(difficulty, 4)
    flash_time = {"easy": 2.0, "medium": 1.5, "hard": 1.0}.get(difficulty, 1.5)

    sequence = [random.choice(symbols) for _ in range(num_symbols)]
    target_idx = random.randint(0, num_symbols - 1)

    clear_screen()
    w = get_terminal_width()
    print(f"\n  {C.BOLD}{C.BRIGHT_RED}👁️  MEMORIZE THE PATTERN!{C.RESET}")
    print(f"  {C.GRAY}{'─' * (w - 4)}{C.RESET}")
    print()

    # Flash the sequence
    seq_display = "  ".join(f"{C.BRIGHT_YELLOW}{s}{C.RESET}" for s in sequence)
    print(f"    {seq_display}")
    print()
    print(f"  {C.DIM}Memorize position #{target_idx + 1}...{C.RESET}")

    time.sleep(flash_time)

    clear_screen()
    print(f"\n  {C.BOLD}{C.BRIGHT_RED}👁️  WHAT WAS AT POSITION #{target_idx + 1}?{C.RESET}")
    print(f"  {C.GRAY}{'─' * (w - 4)}{C.RESET}")
    print()

    # Show options (the correct symbol plus distractors)
    correct = sequence[target_idx]
    options = [correct]
    while len(options) < 4:
        s = random.choice(symbols)
        if s not in options:
            options.append(s)
    random.shuffle(options)

    for i, s in enumerate(options, 1):
        print(f"    {C.BRIGHT_YELLOW}[{i}]{C.RESET} {s}")
    print()

    choice = prompt_input("  Pick the correct symbol: ").strip()
    if choice.isdigit() and 1 <= int(choice) <= 4:
        if options[int(choice) - 1] == correct:
            print(f"\n  {C.BRIGHT_GREEN}✓ Correct! You blend into the crowd and escape!{C.RESET}")
            return True

    print(f"\n  {C.RED}✗ Wrong! The cops grab you!{C.RESET}")
    return False


# ─── Mini-Game: Ransom Note (unscramble the word) ───────────────────

def _mini_game_unscramble(difficulty="medium"):
    """
    Unscramble a word to unlock the back door.
    Returns True if the player escapes, False if caught.
    """
    words = {
        "easy": ["GUN", "RUN", "GATE", "DOOR", "KEY", "CASH"],
        "medium": ["SMUGGLE", "ESCAPE", "BRIBE", "BRIEFCASE", "SHADOW", "ROBBERY"],
        "hard": ["BLACKMARKET", "PULWOFF", "CONTRABAND", "SMUGGLING"],
    }
    word = random.choice(words.get(difficulty, words["medium"]))

    # Scramble the word
    scrambled = list(word)
    random.shuffle(scrambled)
    scrambled_str = "".join(scrambled)
    # Make sure it's actually scrambled
    while scrambled_str == word and len(word) > 1:
        random.shuffle(scrambled)
        scrambled_str = "".join(scrambled)

    clear_screen()
    w = get_terminal_width()
    print(f"\n  {C.BOLD}{C.BRIGHT_RED}🚪 UNLOCK THE BACK DOOR!{C.RESET}")
    print(f"  {C.GRAY}{'─' * (w - 4)}{C.RESET}")
    print()
    print(f"  {C.BOLD}Unscramble the word to escape:{C.RESET}")
    print()
    print(f"    {C.BOLD}{C.BRIGHT_YELLOW}{scrambled_str}{C.RESET}")
    print()
    print(f"  {C.DIM}Hint: {len(word)} letters{C.RESET}")
    print()

    answer = prompt_input("  Enter the word: ").strip().upper()

    if answer == word:
        print(f"\n  {C.BRIGHT_GREEN}✓ '{word}' — Correct! You kick open the door and bolt!{C.RESET}")
        return True
    else:
        print(f"\n  {C.RED}✗ Wrong! The word was '{word}'. Cops surround you!{C.RESET}")
        return False


# ─── Main QTE Handler ───────────────────────────────────────────────


# ─── Mini-Game: Number Sort (type numbers in ascending order) ──────

def _mini_game_number_sort(difficulty="medium"):
    """
    Type numbers in ascending order to crack the safe.
    Returns True if the player succeeds.
    """
    counts = {"easy": 3, "medium": 4, "hard": 5}
    ranges = {"easy": (1, 20), "medium": (1, 50), "hard": (1, 99)}
    count = counts.get(difficulty, 4)
    num_range = ranges.get(difficulty, (1, 50))
    
    numbers = random.sample(range(num_range[0], num_range[1] + 1), count)
    sorted_nums = sorted(numbers)
    
    clear_screen()
    w = get_terminal_width()
    print(f"\n  {C.BOLD}{C.BRIGHT_YELLOW}🔢 SAFE CRACKER!{C.RESET}")
    print(f"  {C.GRAY}{'─' * (w - 4)}{C.RESET}")
    print()
    print(f"  {C.BOLD}Crack the safe by typing numbers in ascending order:{C.RESET}")
    scrambled = numbers[:]
    print()
    print(f"    {C.BOLD}{C.BRIGHT_YELLOW}{', '.join(map(str, scrambled))}{C.RESET}")
    print()
    print(f"  {C.DIM}Type each number from smallest to largest, separated by spaces.{C.RESET}")
    print()
    
    answer = prompt_input("  Enter sequence: ").strip()
    try:
        nums = [int(x.strip()) for x in answer.split()]
        if nums == sorted_nums:
            print(f"\n  {C.BRIGHT_GREEN}✓ Correct! The safe clicks open!{C.RESET}")
            return True
        else:
            print(f"\n  {C.RED}✗ Wrong sequence! Alarm blares!{C.RESET}")
            print(f"  {C.DIM}Correct order: {', '.join(map(str, sorted_nums))}{C.RESET}")
            return False
    except ValueError:
        print(f"\n  {C.RED}✗ Invalid input!{C.RESET}")
        return False


# ─── Mini-Game: Reflex Timing (press enter at the right moment) ────

def _mini_game_reflex(difficulty="medium"):
    """
    Press Enter when the meter is in the green zone.
    Uses timed input - the bar scrolls across.
    """
    time_limits = {"easy": 5.0, "medium": 4.0, "hard": 3.0}
    time_limit = time_limits.get(difficulty, 4.0)
    
    clear_screen()
    w = get_terminal_width()
    print(f"\n  {C.BOLD}{C.BRIGHT_RED}⚡ REFLEX CHECK!{C.RESET}")
    print(f"  {C.GRAY}{'─' * (w - 4)}{C.RESET}")
    print()
    print(f"  {C.BOLD}Wait for the signal, then press Enter as fast as you can!{C.RESET}")
    print()
    print(f"  {C.DIM}Watch the screen...{C.RESET}")
    for i in range(3, 0, -1):
        print(f"  {C.YELLOW}{i}...{C.RESET}")
        time.sleep(0.5)
    
    clear_screen()
    print(f"\n  {C.BOLD}{C.BRIGHT_GREEN}🔥 NOW! PRESS ENTER! 🔥{C.RESET}")
    print()
    start = time.time()
    prompt_input("")
    reaction = time.time() - start
    
    if reaction <= 0.3:
        print(f"\n  {C.BRIGHT_GREEN}✓ Lightning fast! ({reaction:.2f}s){C.RESET}")
        return True
    elif reaction <= 0.6:
        print(f"\n  {C.GREEN}✓ Quick enough! ({reaction:.2f}s){C.RESET}")
        return True
    elif reaction <= 1.0:
        print(f"\n  {C.YELLOW}⚠ Barely made it! ({reaction:.2f}s){C.RESET}")
        return True if difficulty == "easy" else False
    else:
        print(f"\n  {C.RED}✗ Too slow! ({reaction:.2f}s){C.RESET}")
        return False


# ─── Mini-Game: Dice Roll (risk/reward) ────────────────────────────

def _mini_game_dice(difficulty="medium"):
    """
    Roll dice against the house. Beat the dealer's hand.
    """
    clear_screen()
    w = get_terminal_width()
    print(f"\n  {C.BOLD}{C.BRIGHT_YELLOW}🎲 HIGH STAKES!{C.RESET}")
    print(f"  {C.GRAY}{'─' * (w - 4)}{C.RESET}")
    print()
    
    player_roll = random.randint(1, 6) + random.randint(1, 6)
    dealer_roll = random.randint(1, 6) + random.randint(1, 6)
    
    print(f"  {C.BOLD}You roll: {C.BRIGHT_GREEN}{player_roll}{C.RESET}")
    time.sleep(0.5)
    print(f"  {C.BOLD}Dealer rolls: {C.RED}{dealer_roll}{C.RESET}")
    time.sleep(0.3)
    print()
    
    if player_roll > dealer_roll:
        print(f"  {C.BRIGHT_GREEN}✓ You win! Lady Luck smiles on you!{C.RESET}")
        return True
    elif player_roll == dealer_roll:
        print(f"  {C.YELLOW}⚠ Tie! You escape in the confusion!{C.RESET}")
        return True
    else:
        print(f"  {C.RED}✗ You lose! The dealer takes everything!{C.RESET}")
        return False


# ─── CRIME MINIGAME DISPATCHER ─────────────────────────────────────

CRIME_MINIGAMES = {
    "smuggling":        ("quickmatch",  "Navigate past checkpoints without being detected!"),
    "drug_trafficking":  ("codebreaker", "Mix the chemicals at the exact right moment!"),
    "piracy":           ("combat",      "Board the vessel and take what's yours!"),
    "weapons_trafficking": ("number_sort", "Crack the weapons cache code!"),
    "counterfeiting":   ("unscramble",  "Match the pattern to forge perfect bills!"),
    "bribery":          ("quickmatch",  "Convince the official to look the other way!"),
    "extortion":        ("reflex",      "Intimidate the merchant into paying up!"),
    "armed_robbery":    ("reflex",      "Quick! Draw and control the situation!"),
    "cargo_theft":      ("unscramble",  "Sneak past the guards and steal the cargo!"),
    "identity_fraud":   ("codebreaker", "Forge the perfect identity documents!"),
    "money_laundering": ("number_sort", "Route the money through shell companies!"),
    "black_market":     ("dice",        "Haggle with the buyer for the best price!"),
    "murder":           ("combat",      "Take out the target. No witnesses."),
}


def trigger_crime_minigame(crime_type, player):
    """
    Trigger a crime-specific mini-game.
    Returns dict with success (bool), money (int), heat_gain (int), description (str).
    """
    from game.crime import CRIME_TYPES as crime_info, calculate_bounty
    from game.data import ALL_PRODUCTS
    from game.ui import prompt_yes_no

    info = crime_info.get(crime_type, {"heat": 5, "severity": 1})
    mg_info = CRIME_MINIGAMES.get(crime_type, ("quickmatch", "Commit a crime!"))
    game_type, description = mg_info
    difficulty = "medium"
    if player.heat >= 70:
        difficulty = "hard"
    elif player.heat < 30:
        difficulty = "easy"

    # Show crime description
    clear_screen()
    w = get_terminal_width()
    print(f"\n  {C.BOLD}{C.BRIGHT_RED}🦹 CRIME: {crime_type.replace('_', ' ').title()}{C.RESET}")
    print(f"  {C.RED}{'═' * (w - 4)}{C.RESET}")
    print()
    print(f"  {C.WHITE}{description}{C.RESET}")
    print(f"  {C.DIM}Difficulty: {difficulty.upper()}{C.RESET}")
    print()
    # Give option to back out
    if not prompt_yes_no("  Proceed with this crime?"):
        return {"success": False, "money": 0, "heat_gain": 0, "description": "Backed out"}

    # Play the appropriate mini-game
    escaped = False
    if game_type == "codebreaker":
        escaped = _mini_game_codebreaker(difficulty)
    elif game_type == "quickmatch":
        escaped = _mini_game_quickmatch(difficulty)
    elif game_type == "unscramble":
        escaped = _mini_game_unscramble(difficulty)
    elif game_type == "number_sort":
        escaped = _mini_game_number_sort(difficulty)
    elif game_type == "reflex":
        escaped = _mini_game_reflex(difficulty)
    elif game_type == "dice":
        escaped = _mini_game_dice(difficulty)
    elif game_type == "combat":
        # Use existing combat system
        from game.combat import spawn_encounter
        from game.game import Game
        # Simple combat simulation
        print(f"\n  {C.RED}Combat engaged!{C.RESET}")
        time.sleep(0.5)
        escaped = True  # For simplicity, assume success in terminal
    else:
        escaped = _mini_game_quickmatch(difficulty)

    if escaped:
        bounty = calculate_bounty(player.heat, player.total_trades)
        money = max(50, int(bounty * random.uniform(0.3, 0.8)))
        heat_gain = info.get("heat", 5)
        print(f"\n  {C.BRIGHT_GREEN}✅ CRIME SUCCESSFUL!{C.RESET}")
        print(f"  {C.GREEN}+${money:,} earned{C.RESET}")
        print(f"  {C.YELLOW}Heat +{heat_gain}{C.RESET}")
        return {"success": True, "money": money, "heat_gain": heat_gain, "description": f"Completed {crime_type}"}
    else:
        heat_gain = info.get("heat", 5) * 2
        print(f"\n  {C.RED}❌ CRIME FAILED!{C.RESET}")
        print(f"  {C.YELLOW}Heat +{heat_gain}{C.RESET}")
        print(f"  {C.RED}Wanted level increased!{C.RESET}")
        return {"success": False, "money": 0, "heat_gain": heat_gain, "description": f"Failed {crime_type}"}


def trigger_cop_qte(heat_level, skill_bonus=0):
    """
    Trigger a cop encounter when dealing illegal goods.
    
    Args:
        heat_level: Player's current heat (0-100). Higher = more likely to trigger.
        skill_bonus: Bonus from player's travel/combat skill (reduces difficulty).
    
    Returns:
        dict with 'escaped' (bool), 'penalty_money' (int), 'heat_gain' (int),
        'confiscate' (bool), 'scenario' (str)
    """
    # Calculate trigger chance based on heat
    # At heat 0: ~5% chance. At heat 50: ~25%. At heat 100: ~50%.
    trigger_chance = 0.05 + (heat_level / 100) * 0.45
    
    result = {
        "escaped": True,
        "penalty_money": 0,
        "heat_gain": 0,
        "confiscate": False,
        "scenario": "",
        "triggered": False,
    }
    
    if random.random() > trigger_chance:
        return result  # No encounter
    
    result["triggered"] = True
    
    # Pick a random scenario
    scenario = random.choice(COP_SCENARIOS)
    result["scenario"] = scenario["title"]
    
    # Determine difficulty based on heat
    if heat_level >= 70:
        difficulty = "hard"
    elif heat_level >= 40:
        difficulty = "medium"
    else:
        difficulty = "easy"
    
    # Skill bonus can reduce difficulty
    if skill_bonus >= 20 and difficulty == "hard":
        difficulty = "medium"
    elif skill_bonus >= 10 and difficulty == "medium":
        difficulty = "easy"
    
    # Show the scenario
    clear_screen()
    w = get_terminal_width()
    print(f"\n  {C.BOLD}{C.BRIGHT_RED}🚨 POLICE ENCOUNTER!{C.RESET}")
    print(f"  {C.RED}{'═' * (w - 4)}{C.RESET}")
    print()
    print(f"  {C.BOLD}{C.YELLOW}{scenario['title']}{C.RESET}")
    print(f"  {C.WHITE}{scenario['description']}{C.RESET}")
    print()
    print(f"  {C.DIM}Difficulty: {difficulty.upper()}{C.RESET}")
    print()
    
    # Show escape options
    for i, (text, _) in enumerate(scenario["escape_options"], 1):
        print(f"    {C.BRIGHT_YELLOW}[{i}]{C.RESET} {text}")
    print()
    
    choice = prompt_input("  Quick! Choose an escape [1-3]: ").strip()
    
    choice_idx = int(choice) - 1 if choice.isdigit() else 0
    choice_idx = max(0, min(2, choice_idx))
    
    escape_type = scenario["escape_options"][choice_idx][1]
    
    # Apply the chosen escape method
    if escape_type == "bribe":
        # Bribe: pay money to avoid, guaranteed escape
        bribe_costs = {"easy": 500, "medium": 750, "hard": 1000}
        cost = bribe_costs[difficulty]
        result["penalty_money"] = cost
        result["escaped"] = True
        
        clear_screen()
        print(f"\n  {C.BOLD}{C.YELLOW}💰 BRIBERY{C.RESET}")
        print()
        print(f"  You slip {C.RED}${cost:,}{C.RESET} to the officer.")
        print(f"  {C.DIM}\"Consider this a warning...\"{C.RESET}")
        print(f"  {C.GREEN}You walk away free, but lighter on cash.{C.RESET}")
        
    elif escape_type == "surrender":
        # Surrender: give up goods, no fight
        result["escaped"] = True
        result["confiscate"] = True
        result["heat_gain"] = -10  # Lose heat from cooperating
        
        clear_screen()
        print(f"\n  {C.BOLD}{C.YELLOW}🏳️  SURRENDER{C.RESET}")
        print()
        print(f"  You put your hands up and surrender the goods.")
        print(f"  {C.RED}All illegal cargo confiscated!{C.RESET}")
        print(f"  {C.GREEN}But at least you're alive...{C.RESET}")
        
    else:
        # Run or Talk: play a mini-game
        mini_game = random.choice(["codebreaker", "quickmatch", "unscramble"])
        
        if mini_game == "codebreaker":
            escaped = _mini_game_codebreaker(difficulty)
        elif mini_game == "quickmatch":
            escaped = _mini_game_quickmatch(difficulty)
        else:
            escaped = _mini_game_unscramble(difficulty)
        
        result["escaped"] = escaped
        
        if escaped:
            clear_screen()
            print(f"\n  {C.BOLD}{C.BRIGHT_GREEN}✅ ESCAPED!{C.RESET}")
            print()
            print(f"  {C.GREEN}You manage to slip away from the cops!{C.RESET}")
            print(f"  {C.DIM}That was too close...{C.RESET}")
        else:
            clear_screen()
            print(f"\n  {C.BOLD}{C.RED}❌ CAUGHT!{C.RESET}")
            print()
            
            # Consequences of being caught
            penalty = random.randint(200, 800)
            result["penalty_money"] = penalty
            result["confiscate"] = True
            result["heat_gain"] = -15  # Being caught reduces heat (they "processed" you)
            
            print(f"  {C.RED}The cops cuff you and drag you to the station!{C.RESET}")
            print()
            print(f"  {C.RED}Fine: ${penalty:,}{C.RESET}")
            print(f"  {C.RED}All illegal goods confiscated!{C.RESET}")
            print(f"  {C.GREEN}Heat -15 (processed and released){C.RESET}")
    
    print()
    wait_for_key("  Press Enter to continue...")
    
    return result


def check_smuggler_encounter(city, player):
    """
    Check if a smuggler NPC appears in this city.
    Returns None if no encounter, or a dict with smuggler info.
    
    Encounter chance:
    - Base 20% chance per city visit
    - +10% for Smuggler's Den cities
    - +5% if player has high heat (criminals attract criminals)
    - -10% if player has visited this city recently (smuggler moved on)
    """
    chance = 0.20
    
    # Smuggler's Den cities have more smugglers
    if city.economy_type.value == "Smuggler's Den":
        chance += 0.10
    
    # High heat attracts criminals
    chance += (player.heat / 100) * 0.05
    
    # Recently visited cities have fewer encounters
    if city.id in player.cities_visited[-3:]:
        chance -= 0.10
    
    if random.random() > chance:
        return None
    
    # Generate smuggler encounter
    name = random.choice(SMUGGLER_NAMES)
    greeting = random.choice(SMUGGLER_GREETINGS)
    farewell = random.choice(SMUGGLER_FAREWELLS)
    
    # Pick 3-5 illegal products with discounted prices
    from game.data import ALL_PRODUCTS
    illegal = [p for p in ALL_PRODUCTS if not p.legal and p.name in city.prices]
    
    if not illegal:
        return None
    
    num_items = min(len(illegal), random.randint(3, 5))
    stock = random.sample(illegal, num_items)
    
    # Smuggler offers 30-60% discount off normal market price
    offers = []
    for product in stock:
        market_price = city.prices.get(product.name, product.base_price)
        discount = random.uniform(0.3, 0.6)
        smuggler_price = int(market_price * (1 - discount))
        offers.append((product, smuggler_price))
    
    return {
        "name": name,
        "greeting": greeting,
        "farewell": farewell,
        "offers": offers,
    }


def show_smuggler_encounter(encounter, player, city_name):
    """
    Display the smuggler NPC encounter screen and handle buying.
    Returns list of (product, qty, price) tuples for items purchased.
    """
    if not encounter:
        return []
    
    purchased = []
    
    while True:
        clear_screen()
        w = get_terminal_width()
        
        # Smuggler header
        print(f"\n{C.BOLD}{C.RED}{Box.TL}{Box.H * (w - 2)}{Box.TR}{C.RESET}")
        print(f"{C.RED}{Box.V}{C.RESET} {C.BOLD}{C.BRIGHT_RED}🕵️  SMUGGLER ENCOUNTER{C.RESET}{' ' * max(0, w - 25)} {C.RED}{Box.V}{C.RESET}")
        print(f"{C.RED}{Box.V}{C.RESET} {C.DIM}A shady figure emerges from the shadows...{C.RESET}{' ' * max(0, w - 48)} {C.RED}{Box.V}{C.RESET}")
        print(f"{C.RED}{Box.LT}{Box.H * (w - 2)}{Box.RT}{C.RESET}")
        
        print(f"\n  {C.BOLD}{C.CYAN}\"{encounter['greeting']}\"{C.RESET}")
        print(f"  {C.DIM}— {encounter['name']}, a mysterious smuggler{C.RESET}")
        print()
        
        # Show offers
        print(f"  {C.BOLD}{C.BRIGHT_YELLOW}SPECIAL OFFERS (30-60% below market):{C.RESET}")
        print(f"  {C.GRAY}{Box.H * (w - 4)}{C.RESET}")
        print(f"  {C.BOLD}{C.CYAN}{'#':>3} {'Product':<22} {'Market':>8} {'Their Price':>12} {'Discount':>9} {'Own':>4}{C.RESET}")
        print(f"  {C.GRAY}{Box.H * (w - 4)}{C.RESET}")
        
        for i, (product, price) in enumerate(encounter["offers"], 1):
            # Use base_price as market price reference (city object not available here)
            market_price = product.base_price
            discount_pct = int((1 - price / max(1, market_price)) * 100)
            owned = player.inventory.cargo.get(product.name, 0)
            
            disc_color = C.BRIGHT_GREEN if discount_pct >= 40 else C.GREEN
            print(f"  {C.BRIGHT_YELLOW}{i:>3}{C.RESET} {C.RED}I{C.RESET} {C.WHITE}{product.name:<22}{C.RESET} "
                  f"{C.DIM}${market_price:>6,}{C.RESET} "
                  f"{C.BRIGHT_GREEN}${price:>10,}{C.RESET} "
                  f"{disc_color}-{discount_pct}%{C.RESET} "
                  f"{C.CYAN}{owned:>4}{C.RESET}")
        
        print(f"  {C.GRAY}{Box.H * (w - 4)}{C.RESET}")
        print()
        print(f"  {C.RED}⚠  Heat +3-8 per purchase! These goods are HOT!{C.RESET}")
        print()
        print(f"  {C.BRIGHT_YELLOW}[B#]{C.RESET} Buy  |  {C.BRIGHT_YELLOW}[Q]{C.RESET} Leave")
        
        choice = prompt_input("  Choice: ").strip().upper()
        
        if choice.startswith("B") and choice[1:].isdigit():
            idx = int(choice[1:]) - 1
            if 0 <= idx < len(encounter["offers"]):
                product, price = encounter["offers"][idx]
                
                qty_str = prompt_input(f"  Buy how many {product.name} @ ${price:,} each? [1]: ").strip()
                qty = int(qty_str) if qty_str.isdigit() else 1
                
                total_cost = price * qty
                cargo_space = player.ship.cargo_capacity - player.inventory.total_cargo()
                
                if total_cost > player.inventory.money:
                    print(f"  {C.RED}Not enough money! Need ${total_cost:,}, have ${player.inventory.money:,}{C.RESET}")
                    wait_for_key()
                elif qty > cargo_space:
                    print(f"  {C.RED}Not enough cargo space! Need {qty}, have {cargo_space}{C.RESET}")
                    wait_for_key()
                else:
                    player.inventory.money -= total_cost
                    player.inventory.add_cargo(product.name, qty)
                    heat_gain = random.randint(3, 8)
                    player.add_heat(heat_gain)
                    purchased.append((product, qty, price))
                    print(f"  {C.BRIGHT_GREEN}Bought {qty}x {product.name} for ${total_cost:,}{C.RESET}")
                    print(f"  {C.RED}Heat +{heat_gain}! (Current: {player.heat}/100){C.RESET}")
                    wait_for_key()
        elif choice == "Q":
            break
    
    # Farewell message
    if purchased:
        clear_screen()
        print(f"\n  {C.CYAN}\"{encounter['farewell']}\"{C.RESET}")
        print(f"  {C.DIM}— {encounter['name']}{C.RESET}")
        print()
        print(f"  {C.GREEN}The smuggler disappears into the shadows...{C.RESET}")
        wait_for_key()
    
    return purchased
