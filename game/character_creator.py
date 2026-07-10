"""
Character creation system with stat allocation and backgrounds.
"""
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Tuple
import random


# ─── Backgrounds ───────────────────────────────────────────────────

@dataclass
class Background:
    name: str
    description: str
    stat_bonuses: Dict[str, int]  # stat_name -> bonus
    starting_items: List[str] = field(default_factory=list)
    starting_money_mod: float = 1.0  # multiplier on base starting money
    flavor_text: str = ""

BACKGROUNDS = [
    Background(
        name="Street Urchin",
        description="Grew up in the slums, learned to survive by any means necessary",
        stat_bonuses={"trade": -5, "travel": 5, "attack": 10, "defense": 5},
        starting_money_mod=0.7,
        flavor_text="The streets taught you everything — how to fight, how to run, and how to disappear."
    ),
    Background(
        name="Merchant's Child",
        description="Born into a trading family, learned the art of the deal",
        stat_bonuses={"trade": 15, "travel": 5, "attack": -5, "defense": 0},
        starting_money_mod=1.3,
        flavor_text="Your father's ledger was your bedtime story. Numbers never lie."
    ),
    Background(
        name="Ex-Soldier",
        description="Former military, discharged under mysterious circumstances",
        stat_bonuses={"trade": 0, "travel": 5, "attack": 15, "defense": 10},
        starting_money_mod=0.9,
        flavor_text="They trained you to kill. Now you use those skills to survive."
    ),
    Background(
        name="Smuggler's Apprentice",
        description="Learned the trade routes from a master smuggler",
        stat_bonuses={"trade": 5, "travel": 15, "attack": 0, "defense": 5},
        starting_money_mod=1.1,
        flavor_text="Every port has a secret entrance. You know them all."
    ),
    Background(
        name="Fence",
        description="Specialized in moving stolen goods through legitimate channels",
        stat_bonuses={"trade": 10, "travel": 0, "attack": 5, "defense": 10},
        starting_money_mod=1.2,
        flavor_text="Everything has a buyer. You just need to find them."
    ),
    Background(
        name="Bounty Hunter",
        description="Made a living hunting down wanted men",
        stat_bonuses={"trade": -5, "travel": 10, "attack": 10, "defense": 5},
        starting_money_mod=1.0,
        flavor_text="The bounty board was your menu. Every name was a meal."
    ),
    Background(
        name="Disgraced Noble",
        description="Once wealthy and powerful, now stripped of everything",
        stat_bonuses={"trade": 10, "travel": 0, "attack": 0, "defense": 10},
        starting_money_mod=1.5,
        flavor_text="They took your title, your lands, your name. But they couldn't take your ambition."
    ),
    Background(
        name="Orphan",
        description="No family, no history, no ties — completely free",
        stat_bonuses={"trade": 5, "travel": 10, "attack": 5, "defense": 5},
        starting_money_mod=0.8,
        flavor_text="When you have nothing, you have nothing to lose."
    ),
    Background(
        name="Former Pirate",
        description="Retired from piracy, looking for a quieter life (or so you say)",
        stat_bonuses={"trade": 0, "travel": 15, "attack": 10, "defense": 0},
        starting_money_mod=1.1,
        flavor_text="The sea was your home. Now you seek a different kind of treasure."
    ),
    Background(
        name="Chemist",
        description="Expert in chemistry — useful for... certain products",
        stat_bonuses={"trade": 10, "travel": 0, "attack": 0, "defense": 5},
        starting_money_mod=1.2,
        starting_items=["Research Chemicals"],
        flavor_text="Knowledge is power. Your knowledge happens to be... volatile."
    ),
    Background(
        name="Forger",
        description="Master of documents, identities, and currency",
        stat_bonuses={"trade": 10, "travel": 5, "attack": -5, "defense": 10},
        starting_money_mod=1.0,
        starting_items=["Fake Passports"],
        flavor_text="Paper is the most valuable currency. You print it yourself."
    ),
    Background(
        name="Drifter",
        description="Wanderer with no past and no future — just the open road",
        stat_bonuses={"trade": 0, "travel": 10, "attack": 5, "defense": 5},
        starting_money_mod=0.9,
        flavor_text="The horizon calls. You always answer."
    ),
]


# ─── Stats ─────────────────────────────────────────────────────────

@dataclass
class CharacterStats:
    """The four core stats that affect gameplay."""
    trade: int = 10      # Affects buy/sell prices, negotiation, business events
    travel: int = 10     # Affects fuel efficiency, navigation, encounter avoidance
    attack: int = 10     # Affects combat damage, crit chance, intimidation
    defense: int = 10    # Affects armor, damage reduction, crew morale
    
    STAT_DESCRIPTIONS = {
        "trade": "Affects buy/sell prices, negotiation success, and market events",
        "travel": "Affects fuel efficiency, navigation success, and encounter avoidance",
        "attack": "Affects combat damage, critical hits, and intimidation checks",
        "defense": "Affects damage reduction, crew protection, and survival",
    }
    
    STAT_COLORS = {
        "trade": "bright_green",
        "travel": "bright_cyan",
        "attack": "bright_red",
        "defense": "bright_yellow",
    }
    
    def to_dict(self) -> Dict[str, int]:
        return {
            "trade": self.trade,
            "travel": self.travel,
            "attack": self.attack,
            "defense": self.defense,
        }
    
    def apply_to_skills(self, skills):
        """Apply stat bonuses to player skills."""
        # Trade -> negotiation, business, smuggling
        skills.negotiation += self.trade // 3
        skills.business += self.trade // 3
        skills.smuggling += self.trade // 5
        
        # Travel -> navigation, stealth
        skills.navigation += self.travel // 2
        skills.stealth += self.travel // 5
        
        # Attack -> combat, intimidation
        skills.combat += self.attack // 2
        skills.intimidation += self.attack // 5
        
        # Defense -> leadership, engineering
        skills.leadership += self.defense // 3
        skills.engineering += self.defense // 5


# ─── Perks ─────────────────────────────────────────────────────────

@dataclass
class Perk:
    name: str
    description: str
    cost: int  # points to unlock
    effect: str  # description of game effect
    stat_requirement: Optional[Tuple[str, int]] = None  # (stat, min_value)

PERKS = [
    Perk("Iron Stomach", "Can consume questionable goods without penalty", 2,
         "+10% resistance to poisoning events", ("defense", 15)),
    Perk("Silver Tongue", "Natural charmer and negotiator", 2,
         "+15% better buy/sell prices", ("trade", 15)),
    Perk("Road Warrior", "Extremely efficient at travel", 2,
         "-20% fuel consumption", ("travel", 15)),
    Perk("Quick Draw", "Faster on the trigger", 2,
         "+10% critical hit chance", ("attack", 15)),
    Perk("Street Smarts", "Knows the shortcuts and back alleys", 3,
         "+25% to all navigation checks", None),
    Perk("Loaded Pockets", "Always has cash on hand", 3,
         "Start with +50% money", None),
    Perk("Teflon", "Nothing sticks to this one", 3,
         "-20% heat gain", None),
    Perk("Pack Mule", "Can carry more cargo", 3,
         "+30% cargo capacity", None),
]


# ─── Character Creator ─────────────────────────────────────────────

@dataclass
class CharacterCreator:
    """Interactive character creation."""
    name: str = ""
    background: Optional[Background] = None
    stats: CharacterStats = field(default_factory=CharacterStats)
    perks: List[Perk] = field(default_factory=list)
    allocated_points: int = 20  # Total points to distribute
    used_points: int = 0
    perk_points: int = 3  # Points for perks
    
    def get_total_stat_points(self) -> int:
        """Total points invested in stats."""
        return (self.stats.trade - 10) + (self.stats.travel - 10) + \
               (self.stats.attack - 10) + (self.stats.defense - 10)
    
    def get_available_stat_points(self) -> int:
        """Remaining stat points to allocate."""
        return self.allocated_points - self.get_total_stat_points()
    
    def adjust_stat(self, stat_name: str, delta: int):
        """Adjust a stat by delta, checking limits."""
        current = getattr(self.stats, stat_name)
        new_val = current + delta
        # Stats must be between 1 and 40
        if 1 <= new_val <= 40:
            # Check if we have points available
            if delta > 0 and self.get_available_stat_points() < delta:
                return False
            setattr(self.stats, stat_name, new_val)
            return True
        return False
    
    def apply_background(self, background: Background):
        """Apply background bonuses to stats."""
        self.background = background
        for stat, bonus in background.stat_bonuses.items():
            current = getattr(self.stats, stat)
            setattr(self.stats, stat, max(1, min(40, current + bonus)))
    
    def can_add_perk(self, perk: Perk) -> bool:
        """Check if player can add this perk."""
        if perk in self.perks:
            return False
        if self.perk_points < perk.cost:
            return False
        if perk.stat_requirement:
            stat_name, min_val = perk.stat_requirement
            if getattr(self.stats, stat_name) < min_val:
                return False
        return True
    
    def add_perk(self, perk: Perk) -> bool:
        """Add a perk if available."""
        if self.can_add_perk(perk):
            self.perks.append(perk)
            self.perk_points -= perk.cost
            return True
        return False
    
    def remove_perk(self, perk: Perk) -> bool:
        """Remove a perk and refund points."""
        if perk in self.perks:
            self.perks.remove(perk)
            self.perk_points += perk.cost
            return True
        return False
    
    def get_starting_money(self, base_amount: int) -> int:
        """Calculate starting money with background modifier."""
        mult = self.background.starting_money_mod if self.background else 1.0
        # Loaded Pockets perk
        for perk in self.perks:
            if perk.name == "Loaded Pockets":
                mult *= 1.5
        return int(base_amount * mult)
    
    def get_cargo_bonus(self) -> int:
        """Get extra cargo from perks."""
        for perk in self.perks:
            if perk.name == "Pack Mule":
                return 12  # +30% of base 40
        return 0
    
    def get_fuel_modifier(self) -> float:
        """Get fuel consumption modifier from perks."""
        for perk in self.perks:
            if perk.name == "Road Warrior":
                return 0.8
        return 1.0
    
    def get_heat_modifier(self) -> float:
        """Get heat gain modifier from perks."""
        for perk in self.perks:
            if perk.name == "Teflon":
                return 0.8
        return 1.0
