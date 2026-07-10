"""
Random events that occur during travel and at cities.
"""
from dataclasses import dataclass, field
from typing import List, Dict, Tuple, Optional
import random
from game.data import EventType, ALL_PRODUCTS


@dataclass
class TravelEvent:
    """A random event that occurs during travel."""
    event_type: EventType
    title: str
    description: str
    choices: List[Tuple[str, str]]  # (choice_text, outcome_id)
    outcomes: Dict[str, dict]  # outcome_id -> {description, effects}


def _scale(value: int, diff_mult: float) -> int:
    """Scale a value by difficulty. Harder = more damage/costs."""
    return int(value * diff_mult)


def _scale_reward(value: int, diff_mult: float) -> int:
    """Scale a reward by difficulty. Harder = less reward."""
    return int(value / max(0.5, diff_mult))


def _scale_threshold(value: int, diff_mult: float) -> int:
    """Scale a skill check threshold. Harder = harder checks."""
    return int(value * (0.8 + diff_mult * 0.2))


def generate_travel_event(player_skills: dict = None, heat: int = 0, difficulty: str = "normal") -> TravelEvent:
    """Generate a random travel event based on context and difficulty."""
    skill = player_skills or {}
    luck = skill.get("luck", 10)
    navigation = skill.get("navigation", 10)
    stealth = skill.get("stealth", 10)

    # Difficulty scaling
    from game.data import DIFFICULTY
    diff_settings = DIFFICULTY.get(difficulty, DIFFICULTY["normal"])
    encounter_rate = diff_settings.get("encounter_rate", 0.3)
    
    # Scale event weights by difficulty
    diff_mult = encounter_rate / 0.3  # normalize to normal=1.0

    # Weight events based on heat, skills, and difficulty
    event_pool = []

    # Common events (always available)
    event_pool.extend([
        (EventType.STORM, 1.0 * diff_mult),
        (EventType.WHALE_SIGHTING, 0.5),
        (EventType.FOG, 0.8 * diff_mult),
        (EventType.FUEL_LEAK, 0.6 * diff_mult),
        (EventType.DISTRESS_SIGNAL, 0.4),
        (EventType.FLOATING_CARGO, 0.3),
        (EventType.HIDDEN_ISLAND, 0.15 + luck / 500),
        (EventType.TREASURE_MAP, 0.1 + luck / 400),
    ])

    # Combat events (more likely with high heat and harder difficulty)
    heat_mod = heat / 100
    event_pool.extend([
        (EventType.PIRATES, (0.3 + heat_mod * 0.5) * diff_mult),
        (EventType.GANG_AMBUSH, (0.2 + heat_mod * 0.4) * diff_mult),
        (EventType.POLICE_CHECKPOINT, (0.3 + heat_mod * 0.6 - stealth / 200) * diff_mult),
        (EventType.GOVERNMENT_PATROL, (0.2 + heat_mod * 0.5) * diff_mult),
    ])

    # Skill-based events
    if navigation > 30:
        event_pool.append((EventType.MERCHANT_CONVOY, 0.3))
    if navigation > 50:
        event_pool.append((EventType.TRADING_FESTIVAL, 0.2))

    # Rare events (harder difficulty = more rare/dangerous events)
    event_pool.extend([
        (EventType.GHOST_SHIP, 0.08 * diff_mult),
        (EventType.TREASURE_MAP, 0.05),
        (EventType.ILLEGAL_DEAL, (0.15 + heat_mod * 0.3) * diff_mult),
        (EventType.SHIP_RACE, 0.1),
        (EventType.ANCIENT_WRATH, 0.03 * diff_mult),
        (EventType.METEOR_SHOWER, 0.05),
        (EventType.NAVAL_BLOCKADE, (0.1 + heat_mod * 0.3) * diff_mult),
        (EventType.MINEFIELD, 0.08 * diff_mult),
        (EventType.SMUGGLER_CONTACT, 0.2),
    ])

    # Select event based on weights
    total = sum(w for _, w in event_pool)
    r = random.random() * total
    cumulative = 0
    selected_type = EventType.STORM
    for etype, weight in event_pool:
        cumulative += weight
        if r <= cumulative:
            selected_type = etype
            break

    # Generate the specific event with difficulty modifier
    return _create_event(selected_type, luck, navigation, stealth, heat, diff_mult)


def _create_event(event_type: EventType, luck: int, nav: int, stealth: int, heat: int, diff_mult: float = 1.0) -> TravelEvent:
    """Create a specific event with choices and outcomes."""
    generators = {
        EventType.STORM: _event_storm,
        EventType.ENGINE_FAILURE: _event_engine_failure,
        EventType.HIDDEN_TREASURE: _event_hidden_treasure,
        EventType.MERCHANT_CONVOY: _event_merchant_convoy,
        EventType.POLICE_CHECKPOINT: _event_police_checkpoint,
        EventType.PIRATES: _event_pirates,
        EventType.GANG_AMBUSH: _event_gang_ambush,
        EventType.FLOATING_CARGO: _event_floating_cargo,
        EventType.SMUGGLER_CONTACT: _event_smuggler_contact,
        EventType.DISTRESS_SIGNAL: _event_distress_signal,
        EventType.GHOST_SHIP: _event_ghost_ship,
        EventType.HIDDEN_ISLAND: _event_hidden_island,
        EventType.TREASURE_MAP: _event_treasure_map,
        EventType.ILLEGAL_DEAL: _event_illegal_deal,
        EventType.SHIP_RACE: _event_ship_race,
        EventType.NAVAL_BLOCKADE: _event_naval_blockade,
        EventType.MINEFIELD: _event_minefield,
        EventType.GOVERNMENT_PATROL: _event_government_patrol,
        EventType.TRADING_FESTIVAL: _event_trading_festival,
        EventType.ANCIENT_WRATH: _event_ancient_wrath,
    }
    gen = generators.get(event_type, _event_storm)
    return gen(luck, nav, stealth, heat, diff_mult)


def _event_storm(luck, nav, stealth, heat, diff_mult=1.0):
    return TravelEvent(
        event_type=EventType.STORM,
        title="MASSIVE STORM",
        description="Dark clouds gather on the horizon. A massive storm is approaching!",
        choices=[
            ("Brave the storm", "brave"),
            ("Seek shelter", "shelter"),
            ("Navigate around it", "navigate"),
        ],
        outcomes={
            "brave": {
                "description": "Your ship is tossed violently but you make it through!",
                "damage": _scale(random.randint(5, 25), diff_mult),
                "fuel_cost": _scale(random.randint(3, 10), diff_mult),
                "moral": "Your crew's spirits are shaken.",
            },
            "shelter": {
                "description": "You find a cove and wait out the storm safely.",
                "time_cost": random.randint(1, 3),
                "moral": "The crew rests during the wait.",
            },
            "navigate": {
                "description": "Your navigation skill helps you chart a course around the worst of it.",
                "success_skill": "navigation",
                "success_threshold": _scale_threshold(40, diff_mult),
                "success": {"description": "Successfully navigated around the storm!", "fuel_cost": _scale(random.randint(5, 15), diff_mult)},
                "failure": {"description": "You couldn't avoid the storm entirely.", "damage": _scale(random.randint(10, 20), diff_mult), "fuel_cost": _scale(random.randint(3, 8), diff_mult)},
            },
        }
    )


def _event_engine_failure(luck, nav, stealth, heat, diff_mult=1.0):
    return TravelEvent(
        event_type=EventType.ENGINE_FAILURE,
        title="ENGINE FAILURE",
        description="A loud grinding noise fills the air — the engine has seized!",
        choices=[
            ("Repair it yourself", "repair"),
            ("Wait for rescue", "wait"),
            ("Use spare parts", "parts"),
        ],
        outcomes={
            "repair": {
                "description": "You manage to get the engine running again.",
                "success_skill": "engineering",
                "success_threshold": _scale_threshold(35, diff_mult),
                "success": {"description": "Engine repaired! Back on track."},
                "failure": {"description": "The repair makes things worse.", "damage": _scale(random.randint(10, 30), diff_mult), "fuel_cost": _scale(random.randint(5, 15), diff_mult)},
            },
            "wait": {
                "description": "A passing ship helps repair your engine.",
                "time_cost": random.randint(2, 5),
                "money_cost": _scale(random.randint(50, 200), diff_mult),
                "moral": "Your crew is frustrated by the delay.",
            },
            "parts": {
                "description": "Using spare parts, you patch things together.",
                "money_cost": _scale(random.randint(100, 400), diff_mult),
                "moral": "Expensive but effective.",
            },
        }
    )


def _event_hidden_treasure(luck, nav, stealth, heat, diff_mult=1.0):
    return TravelEvent(
        event_type=EventType.HIDDEN_TREASURE,
        title="HIDDEN TREASURE",
        description="Your lookout spots something glinting in the shallows!",
        choices=[
            ("Investigate", "investigate"),
            ("Mark location and move on", "mark"),
            ("Ignore it", "ignore"),
        ],
        outcomes={
            "investigate": {
                "description": "You dive in and find a chest of valuables!",
                "money": _scale_reward(random.randint(200, 1500), diff_mult),
                "moral": "The crew celebrates their find!",
            },
            "mark": {
                "description": "Smart thinking — you can come back later with proper equipment.",
                "money": _scale_reward(random.randint(50, 300), diff_mult),
            },
            "ignore": {
                "description": "You sail past, leaving the treasure behind.",
                "moral": "Your crew gives you strange looks.",
            },
        }
    )


def _event_merchant_convoy(luck, nav, stealth, heat, diff_mult=1.0):
    return TravelEvent(
        event_type=EventType.MERCHANT_CONVOY,
        title="MERCHANT CONVOY",
        description="A merchant convoy approaches! They signal friendly intentions.",
        choices=[
            ("Trade with them", "trade"),
            ("Rob them", "rob"),
            ("Pass without interaction", "pass"),
        ],
        outcomes={
            "trade": {
                "description": "You trade goods with the convoy merchants.",
                "money": _scale_reward(random.randint(100, 500), diff_mult),
                "moral": "Good relations with merchants.",
                "reputation": {"merchants": 5},
            },
            "rob": {
                "description": "You attack the convoy!",
                "success_skill": "combat",
                "success_threshold": _scale_threshold(50, diff_mult),
                "success": {"description": "Successful raid!", "money": _scale_reward(random.randint(500, 2000), diff_mult), "heat": 20, "reputation": {"merchants": -20, "pirates": 10}},
                "failure": {"description": "The convoy fights back!", "damage": _scale(random.randint(15, 40), diff_mult), "money": _scale_reward(random.randint(50, 200), diff_mult), "heat": 30},
            },
            "pass": {
                "description": "You wave and continue on your way.",
            },
        }
    )


def _event_police_checkpoint(luck, nav, stealth, heat, diff_mult=1.0):
    return TravelEvent(
        event_type=EventType.POLICE_CHECKPOINT,
        title="POLICE CHECKPOINT",
        description="A coast guard patrol vessel signals you to stop for inspection!",
        choices=[
            ("Comply", "comply"),
            ("Bribe them", "bribe"),
            ("Run", "run"),
            ("Fight", "fight"),
        ],
        outcomes={
            "comply": {
                "description": "They search your cargo.",
                "success_skill": "smuggling",
                "success_threshold": _scale_threshold(30, diff_mult) + heat // 2,
                "success": {"description": "Nothing suspicious found. You're free to go.", "reputation": {"police": 3}},
                "failure": {"description": "They find illegal cargo!", "confiscate": True, "heat": 15, "money_cost": _scale(random.randint(200, 800), diff_mult)},
            },
            "bribe": {
                "description": "You offer the officers some 'incentive'.",
                "money_cost": _scale(random.randint(100, 500), diff_mult),
                "heat": -5,
                "reputation": {"police": -5},
                "moral": "Dirty but effective.",
            },
            "run": {
                "description": "You floor it and try to escape!",
                "success_skill": "navigation",
                "success_threshold": _scale_threshold(60, diff_mult),
                "success": {"description": "You lose them in the waves!", "heat": 10, "fuel_cost": _scale(random.randint(5, 15), diff_mult)},
                "failure": {"description": "They pursue and open fire!", "damage": _scale(random.randint(10, 30), diff_mult), "heat": 25},
            },
            "fight": {
                "description": "You open fire on the coast guard!",
                "heat": 35,
                "damage": _scale(random.randint(10, 30), diff_mult),
                "reputation": {"police": -30, "government": -20},
                "moral": "You've made powerful enemies.",
                "combat": True,
            },
        }
    )


def _event_pirates(luck, nav, stealth, heat, diff_mult=1.0):
    return TravelEvent(
        event_type=EventType.PIRATES,
        title="PIRATES!",
        description="A pirate ship appears on the horizon, flying the black flag!",
        choices=[
            ("Fight them", "fight"),
            ("Flee", "flee"),
            ("Surrender some cargo", "surrender"),
            ("Negotiate", "negotiate"),
        ],
        outcomes={
            "fight": {
                "description": "You engage the pirates in battle!",
                "combat": True,
                "combat_enemies": random.randint(1, 3),
                "moral": "Your crew rallies for battle!",
            },
            "flee": {
                "description": "You try to outrun the pirates!",
                "success_skill": "navigation",
                "success_threshold": _scale_threshold(55, diff_mult),
                "success": {"description": "You escape! They give chase but fall behind.", "fuel_cost": _scale(random.randint(5, 20), diff_mult)},
                "failure": {"description": "They catch up and attack!", "combat": True, "combat_enemies": 2},
            },
            "surrender": {
                "description": "You throw some cargo overboard as tribute.",
                "lose_cargo_pct": 0.2,
                "moral": "Your crew is demoralized.",
            },
            "negotiate": {
                "description": "You hail the pirate captain.",
                "success_skill": "intimidation",
                "success_threshold": _scale_threshold(50, diff_mult),
                "success": {"description": "The pirates respect your boldness and let you pass."},
                "failure": {"description": "The captain laughs and attacks!", "combat": True, "combat_enemies": 2},
            },
        }
    )


def _event_gang_ambush(luck, nav, stealth, heat, diff_mult=1.0):
    return TravelEvent(
        event_type=EventType.GANG_AMBUSH,
        title="GANG AMBUSH",
        description="Armed men emerge from the shadows! You've been ambushed!",
        choices=[
            ("Fight", "fight"),
            ("Bribe them", "bribe"),
            ("Talk your way out", "talk"),
        ],
        outcomes={
            "fight": {
                "description": "You draw your weapon and fight!",
                "combat": True,
                "combat_enemies": random.randint(1, 3),
            },
            "bribe": {
                "description": "You offer money to appease them.",
                "money_cost": _scale(random.randint(100, 500), diff_mult),
                "heat": -3,
            },
            "talk": {
                "description": "You try to reason with the gang leader.",
                "success_skill": "intimidation",
                "success_threshold": _scale_threshold(45, diff_mult),
                "success": {"description": "They back off — you seem too connected to mess with."},
                "failure": {"description": "They don't buy it and attack!", "combat": True, "combat_enemies": 1},
            },
        }
    )


def _event_floating_cargo(luck, nav, stealth, heat, diff_mult=1.0):
    return TravelEvent(
        event_type=EventType.FLOATING_CARGO,
        title="FLOATING CARGO",
        description="You spot crates floating in the water — someone lost their shipment!",
        choices=[
            ("Salvage it", "salvage"),
            ("Leave it", "leave"),
        ],
        outcomes={
            "salvage": {
                "description": "Your crew fishes out the crates.",
                "random_cargo": True,
                "moral": "Lucky find!",
            },
            "leave": {
                "description": "You sail past, not risking the unknown.",
            },
        }
    )


def _event_smuggler_contact(luck, nav, stealth, heat, diff_mult=1.0):
    return TravelEvent(
        event_type=EventType.SMUGGLER_CONTACT,
        title="SMUGGLER CONTACT",
        description="An encrypted radio message comes through: 'Need goods delivered. Interested?'",
        choices=[
            ("Accept the deal", "accept"),
            ("Decline", "decline"),
            ("Trace the signal", "trace"),
        ],
        outcomes={
            "accept": {
                "description": "You accept a smuggling job.",
                "money": _scale_reward(random.randint(500, 2000), diff_mult),
                "heat": random.randint(5, 15),
                "moral": "Risky but profitable.",
            },
            "decline": {
                "description": "You turn off the radio and continue.",
            },
            "trace": {
                "description": "You trace the signal to a hidden cache.",
                "success_skill": "navigation",
                "success_threshold": _scale_threshold(60, diff_mult),
                "success": {"description": "You find a hidden stash of goods!", "random_cargo": True, "money": _scale_reward(random.randint(200, 800), diff_mult)},
                "failure": {"description": "The signal was a trap!", "combat": True, "combat_enemies": 1, "heat": 10},
            },
        }
    )


def _event_distress_signal(luck, nav, stealth, heat, diff_mult=1.0):
    return TravelEvent(
        event_type=EventType.DISTRESS_SIGNAL,
        title="DISTRESS SIGNAL",
        description="You receive a distress signal from a nearby vessel!",
        choices=[
            ("Help them", "help"),
            ("Ignore it", "ignore"),
            ("Rob them", "rob"),
        ],
        outcomes={
            "help": {
                "description": "You rescue the stranded sailors.",
                "money": _scale_reward(random.randint(100, 500), diff_mult),
                "reputation": {"citizens": 10, "merchants": 5},
                "moral": "Your crew feels good about helping.",
            },
            "ignore": {
                "description": "You change course and leave them.",
                "reputation": {"citizens": -5},
                "moral": "Your crew is divided on the decision.",
            },
            "rob": {
                "description": "You attack the helpless vessel.",
                "money": _scale_reward(random.randint(300, 1000), diff_mult),
                "heat": 15,
                "reputation": {"citizens": -20, "pirates": 10},
                "moral": "Your crew is horrified.",
            },
        }
    )


def _event_ghost_ship(luck, nav, stealth, heat, diff_mult=1.0):
    return TravelEvent(
        event_type=EventType.GHOST_SHIP,
        title="GHOST SHIP",
        description="A decrepit ship drifts silently toward you. No crew visible...",
        choices=[
            ("Board it", "board"),
            ("Flee", "flee"),
            ("Fire a warning shot", "warn"),
        ],
        outcomes={
            "board": {
                "description": "You board the ghost ship cautiously.",
                "money": _scale_reward(random.randint(200, 1000), diff_mult),
                "random_cargo": True,
                "damage": _scale(random.randint(0, 15), diff_mult),
                "moral": "The crew is shaken but richer.",
            },
            "flee": {
                "description": "You steer clear of the eerie vessel.",
            },
            "warn": {
                "description": "You fire a warning shot. The ghost ship turns and drifts away.",
                "moral": "The crew breathes a sigh of relief.",
            },
        }
    )


def _event_hidden_island(luck, nav, stealth, heat, diff_mult=1.0):
    return TravelEvent(
        event_type=EventType.HIDDEN_ISLAND,
        title="HIDDEN ISLAND",
        description="Your navigator spots an uncharted island through the fog!",
        choices=[
            ("Explore it", "explore"),
            ("Chart it for later", "chart"),
            ("Sail past", "pass"),
        ],
        outcomes={
            "explore": {
                "description": "You land on the island and explore.",
                "money": _scale_reward(random.randint(300, 2000), diff_mult),
                "random_cargo": True,
                "moral": "What an adventure!",
            },
            "chart": {
                "description": "You mark the island on your map for future reference.",
                "moral": "Good thinking.",
            },
            "pass": {
                "description": "You continue sailing, leaving the island behind.",
            },
        }
    )


def _event_treasure_map(luck, nav, stealth, heat, diff_mult=1.0):
    return TravelEvent(
        event_type=EventType.TREASURE_MAP,
        title="TREASURE MAP",
        description="You find an old treasure map washed up on debris!",
        choices=[
            ("Follow the map", "follow"),
            ("Sell the map", "sell"),
        ],
        outcomes={
            "follow": {
                "description": "Following the map, you find buried treasure!",
                "success_skill": "navigation",
                "success_threshold": _scale_threshold(40, diff_mult),
                "success": {"description": "Jackpot! You find a chest of gold and gems!", "money": _scale_reward(random.randint(1000, 5000), diff_mult)},
                "failure": {"description": "The map leads to nothing. It was a dead end."},
            },
            "sell": {
                "description": "You sell the map to a collector.",
                "money": _scale_reward(random.randint(200, 800), diff_mult),
            },
        }
    )


def _event_illegal_deal(luck, nav, stealth, heat, diff_mult=1.0):
    return TravelEvent(
        event_type=EventType.ILLEGAL_DEAL,
        title="ILLEGAL DEAL",
        description="A shady figure approaches: 'I have goods. You have money. Deal?'",
        choices=[
            ("Buy the goods", "buy"),
            ("Rob them", "rob"),
            ("Walk away", "walk"),
        ],
        outcomes={
            "buy": {
                "description": "You purchase the goods at a steep discount.",
                "random_cargo": True,
                "money_cost": _scale(random.randint(100, 500), diff_mult),
                "heat": 10,
            },
            "rob": {
                "description": "You pull a weapon and take their goods.",
                "success_skill": "intimidation",
                "success_threshold": _scale_threshold(50, diff_mult),
                "success": {"description": "They hand over the goods without a fight!", "random_cargo": True, "heat": 15},
                "failure": {"description": "They fight back!", "combat": True, "combat_enemies": 1, "heat": 20},
            },
            "walk": {
                "description": "You decline and walk away.",
            },
        }
    )


def _event_ship_race(luck, nav, stealth, heat, diff_mult=1.0):
    return TravelEvent(
        event_type=EventType.SHIP_RACE,
        title="SHIP RACE",
        description="A rival captain challenges you to a race! Winner takes bragging rights.",
        choices=[
            ("Accept the race", "race"),
            ("Decline", "decline"),
        ],
        outcomes={
            "race": {
                "description": "You race against the rival ship!",
                "success_skill": "navigation",
                "success_threshold": _scale_threshold(50, diff_mult),
                "success": {"description": "You win! The rival captain tips his hat in respect.", "money": _scale_reward(random.randint(200, 800), diff_mult), "reputation": {"merchants": 5}},
                "failure": {"description": "You lose, but it was a good race.", "fuel_cost": _scale(random.randint(5, 15), diff_mult)},
            },
            "decline": {
                "description": "You wave off the challenge.",
            },
        }
    )


def _event_naval_blockade(luck, nav, stealth, heat, diff_mult=1.0):
    return TravelEvent(
        event_type=EventType.NAVAL_BLOCKADE,
        title="NAVAL BLOCKADE",
        description="A naval blockade ahead! Military ships patrol the waters.",
        choices=[
            ("Surrender for inspection", "surrender"),
            ("Try to sneak through", "sneak"),
            ("Turn back", "turn"),
        ],
        outcomes={
            "surrender": {
                "description": "The navy inspects your cargo.",
                "success_skill": "smuggling",
                "success_threshold": _scale_threshold(30, diff_mult),
                "success": {"description": "Nothing illegal found. You pass through."},
                "failure": {"description": "They find contraband!", "confiscate": True, "heat": 20, "money_cost": _scale(random.randint(300, 1000), diff_mult)},
            },
            "sneak": {
                "description": "You try to slip past under cover of darkness.",
                "success_skill": "stealth",
                "success_threshold": _scale_threshold(60, diff_mult),
                "success": {"description": "You slip through undetected!"},
                "failure": {"description": "Spotlights find you! They open fire!", "damage": _scale(random.randint(15, 40), diff_mult), "heat": 30},
            },
            "turn": {
                "description": "You turn the ship around and find another route.",
                "fuel_cost": _scale(random.randint(10, 20), diff_mult),
                "time_cost": random.randint(1, 3),
            },
        }
    )


def _event_minefield(luck, nav, stealth, heat, diff_mult=1.0):
    return TravelEvent(
        event_type=EventType.MINEFIELD,
        title="MINEFIELD",
        description="Your radar picks up floating mines! You've entered a minefield!",
        choices=[
            ("Navigate carefully", "navigate"),
            ("Reverse out", "reverse"),
            ("Try to disarm a mine", "disarm"),
        ],
        outcomes={
            "navigate": {
                "description": "You carefully navigate through the minefield.",
                "success_skill": "navigation",
                "success_threshold": _scale_threshold(55, diff_mult),
                "success": {"description": "You make it through unscathed!"},
                "failure": {"description": "BOOM! You hit a mine!", "damage": _scale(random.randint(20, 50), diff_mult), "fuel_cost": _scale(random.randint(5, 10), diff_mult)},
            },
            "reverse": {
                "description": "You slowly reverse out of the minefield.",
                "fuel_cost": _scale(random.randint(5, 15), diff_mult),
                "time_cost": random.randint(1, 2),
            },
            "disarm": {
                "description": "You try to disarm a mine.",
                "success_skill": "engineering",
                "success_threshold": _scale_threshold(70, diff_mult),
                "success": {"description": "You disarmed it! Free explosives.", "money": _scale_reward(random.randint(100, 300), diff_mult)},
                "failure": {"description": "The mine detonates!", "damage": _scale(random.randint(30, 60), diff_mult)},
            },
        }
    )


def _event_government_patrol(luck, nav, stealth, heat, diff_mult=1.0):
    return TravelEvent(
        event_type=EventType.GOVERNMENT_PATROL,
        title="GOVERNMENT PATROL",
        description="A government patrol ship demands you identify yourself!",
        choices=[
            ("Show papers", "papers"),
            ("Bribe them", "bribe"),
            ("Flee", "flee"),
        ],
        outcomes={
            "papers": {
                "description": "You present your documents.",
                "success_skill": "smuggling",
                "success_threshold": _scale_threshold(20, diff_mult),
                "success": {"description": "Papers check out. You're free to go."},
                "failure": {"description": "Your papers have 'issues'.", "money_cost": _scale(random.randint(200, 600), diff_mult), "heat": 10},
            },
            "bribe": {
                "description": "You offer a 'processing fee'.",
                "money_cost": _scale(random.randint(200, 800), diff_mult),
                "heat": -5,
            },
            "flee": {
                "description": "You make a run for it!",
                "success_skill": "navigation",
                "success_threshold": _scale_threshold(65, diff_mult),
                "success": {"description": "You escape!", "fuel_cost": _scale(random.randint(5, 15), diff_mult)},
                "failure": {"description": "They pursue and board you!", "damage": _scale(random.randint(10, 25), diff_mult), "heat": 20, "money_cost": _scale(random.randint(300, 1000), diff_mult)},
            },
        }
    )


def _event_trading_festival(luck, nav, stealth, heat, diff_mult=1.0):
    return TravelEvent(
        event_type=EventType.TRADING_FESTIVAL,
        title="FLOATING FESTIVAL",
        description="You stumble upon a floating trade festival! Merchants from everywhere gather here.",
        choices=[
            ("Join the festival", "join"),
            ("Sell cargo", "sell"),
            ("Buy goods", "buy"),
        ],
        outcomes={
            "join": {
                "description": "You mingle with merchants and learn about market trends.",
                "money": _scale_reward(random.randint(50, 200), diff_mult),
                "moral": "Your crew enjoys the festivities.",
            },
            "sell": {
                "description": "You sell your cargo at premium festival prices.",
                "money": _scale_reward(random.randint(300, 1000), diff_mult),
                "moral": "Great sales!",
            },
            "buy": {
                "description": "You stock up on goods at festival discounts.",
                "random_cargo": True,
                "money_cost": _scale(random.randint(100, 400), diff_mult),
            },
        }
    )


def _event_ancient_wrath(luck, nav, stealth, heat, diff_mult=1.0):
    return TravelEvent(
        event_type=EventType.ANCIENT_WRATH,
        title="ANCIENT SEA WRATH",
        description="The sea churns violently. Something ancient stirs beneath the waves...",
        choices=[
            ("Offer tribute", "tribute"),
            ("Fight the beast", "fight"),
            ("Pray and hold course", "pray"),
        ],
        outcomes={
            "tribute": {
                "description": "You throw cargo into the sea as an offering.",
                "lose_cargo_pct": 0.3,
                "moral": "The sea calms. Your crew whispers nervously.",
            },
            "fight": {
                "description": "A massive tentacle rises from the deep!",
                "combat": True,
                "combat_enemies": 1,
                "combat_boss": True,
                "moral": "This will be a legendary battle!",
            },
            "pray": {
                "description": "You hold your course, trembling.",
                "success_skill": "luck",
                "success_threshold": _scale_threshold(60, diff_mult),
                "success": {"description": "The creature loses interest and sinks back into the depths."},
                "failure": {"description": "It capsizes a crew boat!", "damage": _scale(random.randint(20, 40), diff_mult), "moral": "The crew is terrified."},
            },
        }
    )
