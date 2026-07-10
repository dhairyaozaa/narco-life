"""
Crime, heat, faction relations, and enforcement systems.
"""
from dataclasses import dataclass, field
from typing import Dict, List, Optional
import random


@dataclass
class CrimeRecord:
    """A record of a crime committed by the player."""
    crime_type: str
    city_name: str
    day: int
    severity: int  # 1-5
    discovered: bool = False
    evidence: int = 0  # 0-100, chance of discovery


CRIME_TYPES = {
    "smuggling": {"heat": 5, "severity": 1, "reputation": {"merchants": 5, "police": -5}},
    "drug_trafficking": {"heat": 15, "severity": 3, "reputation": {"merchants": -10, "police": -15, "citizens": -10}},
    "piracy": {"heat": 20, "severity": 4, "reputation": {"merchants": -20, "pirates": 15, "police": -25}},
    "weapons_trafficking": {"heat": 12, "severity": 3, "reputation": {"merchants": 5, "police": -10}},
    "counterfeiting": {"heat": 8, "severity": 2, "reputation": {"merchants": -5, "police": -8}},
    "bribery": {"heat": 3, "severity": 1, "reputation": {"police": -3, "government": -5}},
    "extortion": {"heat": 7, "severity": 2, "reputation": {"citizens": -10, "merchants": -5}},
    "murder": {"heat": 25, "severity": 5, "reputation": {"citizens": -30, "police": -30}},
    "cargo_theft": {"heat": 8, "severity": 2, "reputation": {"merchants": -15}},
    "identity_fraud": {"heat": 5, "severity": 2, "reputation": {"government": -10}},
    "money_laundering": {"heat": 6, "severity": 2, "reputation": {"government": -8, "merchants": 3}},
    "black_market": {"heat": 10, "severity": 3, "reputation": {"police": -12, "merchants": 5}},
    "bribery_official": {"heat": 10, "severity": 3, "reputation": {"government": -15, "police": -10}},
}


@dataclass
class FactionRelation:
    """Player's relationship with a faction."""
    name: str
    standing: int = 0       # -100 to 100
    missions_completed: int = 0
    is_hostile: bool = False
    is_ally: bool = False

    def adjust(self, amount: int):
        self.standing = max(-100, min(100, self.standing + amount))
        self.is_hostile = self.standing < -50
        self.is_ally = self.standing > 50


@dataclass
class WantedStatus:
    """Player's wanted status with law enforcement."""
    level: int = 0          # 0-5 stars
    bounty: int = 0         # total bounty on player's head
    cities_banned: List[str] = field(default_factory=list)
    warrants: List[str] = field(default_factory=list)
    investigations: List[str] = field(default_factory=list)

    def add_warrant(self, city: str, crime: str):
        warrant = f"{city}: {crime}"
        if warrant not in self.warrants:
            self.warrants.append(warrant)

    def add_investigation(self, city: str):
        if city not in self.investigations:
            self.investigations.append(city)


class HeatSystem:
    """Manages the player's heat level and enforcement responses."""

    @staticmethod
    def get_heat_description(heat: int) -> str:
        if heat < 10:
            return "Unknown — nobody notices you"
        elif heat < 20:
            return "Suspicious — locals watch you closely"
        elif heat < 40:
            return "Notorious — wanted in some areas"
        elif heat < 60:
            return "Dangerous — bounty hunters are looking"
        elif heat < 80:
            return "Most Wanted — military patrols hunt you"
        else:
            return "NATIONAL MANHUNT — nowhere is safe"

    @staticmethod
    def get_enforcement_response(heat: int, police_presence: float) -> dict:
        """Determine what enforcement actions occur based on heat."""
        response = {
            "roadblocks": False,
            "inspections": False,
            "bribe_cost_mult": 1.0,
            "bounty_hunters": False,
            "military_patrols": False,
            "elite_pursuit": False,
        }

        if heat >= 20:
            response["inspections"] = True
            response["bribe_cost_mult"] = 1.5
        if heat >= 40:
            response["roadblocks"] = True
            response["bribe_cost_mult"] = 2.0
        if heat >= 50:
            response["bounty_hunters"] = True
        if heat >= 70:
            response["military_patrols"] = True
            response["bribe_cost_mult"] = 3.0
        if heat >= 90:
            response["elite_pursuit"] = True

        # Police presence modifier
        response["bribe_cost_mult"] *= (0.5 + police_presence)

        return response

    @staticmethod
    def check_inspection_result(smuggling_skill: int, heat: int, has_illegal: bool) -> dict:
        """Check if a cargo inspection discovers illegal goods."""
        detection_chance = 30 + heat // 2
        smuggling_reduction = smuggling_skill * 0.5
        final_chance = max(5, detection_chance - smuggling_reduction)

        discovered = has_illegal and random.random() * 100 < final_chance

        return {
            "discovered": discovered,
            "chance": final_chance,
            "description": "They found your contraband!" if discovered else "Nothing suspicious found.",
        }


class FactionManager:
    """Manages faction relationships and interactions."""

    def __init__(self, faction_names: List[str]):
        self.relations: Dict[str, FactionRelation] = {}
        for name in faction_names:
            self.relations[name] = FactionRelation(name=name)

    def adjust_standing(self, faction_name: str, amount: int):
        if faction_name in self.relations:
            self.relations[faction_name].adjust(amount)

    def get_hostile_factions(self) -> List[str]:
        return [name for name, rel in self.relations.items() if rel.is_hostile]

    def get_ally_factions(self) -> List[str]:
        return [name for name, rel in self.relations.items() if rel.is_ally]

    def get_faction_mission(self, faction_name: str) -> Optional[dict]:
        """Generate a faction mission."""
        if faction_name not in self.relations:
            return None

        missions = [
            {"type": "delivery", "desc": "Deliver cargo to a specific city", "reward": 500, "standing": 10},
            {"type": "smuggle", "desc": "Smuggle goods past checkpoints", "reward": 1000, "standing": 15, "heat": 10},
            {"type": "eliminate", "desc": "Eliminate a rival faction member", "reward": 2000, "standing": 20, "heat": 15},
            {"type": "protect", "desc": "Protect a convoy from pirates", "reward": 800, "standing": 12},
            {"type": "steal", "desc": "Steal valuable goods from a rival", "reward": 1500, "standing": 18, "heat": 12},
            {"type": "espionage", "desc": "Gather intelligence on a rival faction", "reward": 750, "standing": 8},
            {"type": "bribe", "desc": "Bribe an official to look the other way", "reward": 400, "standing": 5, "money_cost": 200},
        ]

        # Weight by faction type
        return random.choice(missions)


def commit_crime(crime_type: str, city_name: str, player_day: int) -> CrimeRecord:
    """Record a crime committed by the player."""
    info = CRIME_TYPES.get(crime_type, CRIME_TYPES["smuggling"])
    return CrimeRecord(
        crime_type=crime_type,
        city_name=city_name,
        day=player_day,
        severity=info["severity"],
        evidence=random.randint(20, 80),
    )


def calculate_bounty(total_heat: int, crimes_committed: int) -> int:
    """Calculate the bounty on the player's head."""
    base = total_heat * 10
    crime_bonus = crimes_committed * 100
    return base + crime_bonus


def get_inspection_cost(bribe_cost_mult: float, heat: int) -> int:
    """Calculate cost to bribe officials during inspection."""
    base = 100 + heat * 5
    return int(base * bribe_cost_mult)
