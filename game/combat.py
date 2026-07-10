"""
Combat system with weapons, ammo, and turn-based fighting.
"""
from dataclasses import dataclass, field
from enum import Enum
from typing import List, Dict, Optional, Tuple
import random


# ─── Weapon Types ───────────────────────────────────────────────────

class WeaponType(Enum):
    RANGED = "Ranged"


class AmmoType(Enum):
    NINE_MM = "9mm Rounds"
    FORTY_FIVE = ".45 ACP"
    FORTY_FOUR = ".44 Magnum Rounds"


# ─── Weapon Definitions ─────────────────────────────────────────────

@dataclass
class WeaponDef:
    name: str
    weapon_type: WeaponType
    damage: int           # base damage per hit
    accuracy: int         # 0-100, hit chance
    range_val: int        # 1=melee, 2=short, 3=medium, 4=long, 5=extreme
    ammo_type: Optional[AmmoType]  # None for melee
    magazine_size: int    # shots before reload (0 for melee/single-use)
    weight: float         # kg
    cost: int             # buy price
    rarity: float = 0.5   # 0-1 availability
    crit_chance: float = 0.1
    armor_pierce: float = 0.0  # 0-1, ignores this fraction of armor
    splash: int = 0       # 0 = single target, >0 = splash damage radius
    single_use: bool = False
    description: str = ""


ALL_WEAPONS: List[WeaponDef] = []

def _w(name, wtype, dmg, acc, rng, ammo, mag, weight, cost, rarity=0.5, crit=0.1, ap=0.0, splash=0, single_use=False, desc=""):
    ALL_WEAPONS.append(WeaponDef(name, wtype, dmg, acc, rng, ammo, mag, weight, cost, rarity, crit, ap, splash, single_use, desc))

# ── Pistols Only ──
_w("Cheap 9mm", WeaponType.RANGED, 10, 65, 3, AmmoType.NINE_MM, 8, 0.8, 300, 0.3, 0.08, 0.0, desc="A worn-down 9mm — better than bare knuckles")
_w("9mm Pistol", WeaponType.RANGED, 15, 75, 3, AmmoType.NINE_MM, 12, 0.9, 600, 0.5, 0.1, 0.05, desc="Standard 9mm service pistol")
_w("Desert Eagle", WeaponType.RANGED, 25, 70, 3, AmmoType.FORTY_FIVE, 7, 1.4, 1500, 0.7, 0.15, 0.1, desc="A chrome .50 AE hand cannon — raw stopping power")


# ─── Ammo Prices ────────────────────────────────────────────────────

AMMO_PRICES: Dict[AmmoType, int] = {
    AmmoType.NINE_MM: 450,         # per box of 8 — expensive!
    AmmoType.FORTY_FIVE: 580,      # per box of 6 — premium rounds
    AmmoType.FORTY_FOUR: 720,       # per box of 5 — hand cannon ammo costs a fortune
}

AMMO_QTY_PER_PURCHASE: Dict[AmmoType, int] = {
    AmmoType.NINE_MM: 8,
    AmmoType.FORTY_FIVE: 6,
    AmmoType.FORTY_FOUR: 5,
}


# ─── Player Weapon Inventory ────────────────────────────────────────

@dataclass
class WeaponInstance:
    """A specific weapon the player owns."""
    weapon_def: WeaponDef
    current_ammo: int = 0
    condition: float = 1.0  # 0.0-1.0, affects damage and accuracy

    @property
    def effective_damage(self) -> float:
        return self.weapon_def.damage * self.condition

    @property
    def effective_accuracy(self) -> float:
        return self.weapon_def.accuracy * self.condition

    def use_ammo(self, amount: int = 1) -> bool:
        if self.current_ammo >= amount:
            self.current_ammo -= amount
            return True
        return False

    def reload(self, ammo_amount: int) -> int:
        """Reload as much as possible. Returns ammo used."""
        space = self.weapon_def.magazine_size - self.current_ammo
        used = min(ammo_amount, space)
        self.current_ammo += used
        return used

    def damage_condition(self, amount: float = 0.02):
        self.condition = max(0.1, self.condition - amount)

    def repair(self, amount: float = 0.1):
        self.condition = min(1.0, self.condition + amount)


# ─── Enemy Definitions ─────────────────────────────────────────────

@dataclass
class EnemyDef:
    name: str
    hp: int
    damage: int
    accuracy: int
    armor: int
    loot_money: Tuple[int, int]  # min, max
    loot_item: Optional[str] = None
    loot_chance: float = 0.0
    description: str = ""
    is_boss: bool = False
    can_flee: bool = True


ENEMY_TYPES: List[EnemyDef] = [
    EnemyDef("Drunk Sailor", 30, 8, 45, 0, (10, 50), "Rum", 0.3, "A belligerent sailor with a bottle in hand"),
    EnemyDef("Petty Thief", 25, 10, 55, 0, (15, 60), "Counterfeit IDs", 0.2, "Fast but fragile"),
    EnemyDef("Smuggler Guard", 45, 15, 60, 5, (30, 100), "Smuggled Weapons", 0.25, "Armed and dangerous"),
    EnemyDef("Pirate Grunt", 40, 14, 55, 3, (25, 80), "Rum", 0.3, "Standard pirate fodder"),
    EnemyDef("Bounty Hunter", 55, 18, 65, 10, (50, 150), "Night Vision", 0.2, "Professional killer"),
    EnemyDef("Police Officer", 50, 12, 60, 15, (10, 40), None, 0.0, "Well-armored, calls backup"),
    EnemyDef("Coast Guard Agent", 60, 14, 65, 20, (5, 30), None, 0.0, "Tough government agent"),
    EnemyDef("Gang Enforcer", 65, 20, 60, 8, (40, 120), "Weapon Parts", 0.3, "Muscular and relentless"),
    EnemyDef("Elite Pirate", 70, 22, 68, 12, (80, 200), "Gold", 0.15, "Seasoned sea dog"),
    EnemyDef("Military Patrol", 80, 18, 70, 25, (20, 60), None, 0.0, "Heavily armored, disciplined"),
    EnemyDef("Assassin", 45, 30, 80, 5, (100, 300), "Fake Passports", 0.2, "Glass cannon, deadly accurate"),
    EnemyDef("Mutineer", 50, 16, 58, 5, (30, 90), "Knife", 0.2, "Your own crew gone rogue"),
    EnemyDef("Sea Monster", 120, 25, 50, 15, (200, 500), "Snake Venom", 0.4, "A massive creature of the deep", is_boss=True),
    EnemyDef("Pirate Captain", 100, 28, 72, 18, (300, 800), "Rare Whiskey", 0.3, " commands a crew of cutthroats", is_boss=True),
    EnemyDef("Corrupt Admiral", 110, 22, 75, 30, (500, 1000), "Military Secrets", 0.5, "The law itself turned criminal", is_boss=True),
    EnemyDef("Ghost Pirate", 90, 35, 85, 10, (150, 400), "Ancient Relics", 0.3, "Supernatural terror of the seas", is_boss=True),
]


# ─── Combat State ───────────────────────────────────────────────────

@dataclass
class CombatState:
    """Tracks an active combat encounter."""
    enemies: List[dict]  # {"def": EnemyDef, "hp": int, "max_hp": int}
    player_turn: bool = True
    round_num: int = 0
    fled: bool = False
    won: bool = False
    loot: List[str] = field(default_factory=list)
    loot_money: int = 0
    crew_damaged: List[str] = field(default_factory=list)

    @property
    def alive_enemies(self) -> List[dict]:
        return [e for e in self.enemies if e["hp"] > 0]

    @property
    def all_dead(self) -> bool:
        return len(self.alive_enemies) == 0


def spawn_encounter(difficulty: float = 1.0) -> CombatState:
    """Create a random combat encounter based on difficulty."""
    # Pick number of enemies
    roll = random.random()
    if roll < 0.15 * difficulty:
        num = random.randint(3, 5)
    elif roll < 0.4 * difficulty:
        num = random.randint(2, 3)
    else:
        num = 1

    enemies = []
    for _ in range(num):
        # Scale enemy selection by difficulty
        available = [e for e in ENEMY_TYPES if not e.is_boss or random.random() < 0.1 * difficulty]
        template = random.choice(available)
        scale = 0.8 + random.random() * 0.4 * difficulty
        hp = int(template.hp * scale)
        enemies.append({
            "def": template,
            "hp": hp,
            "max_hp": hp,
        })

    return CombatState(enemies=enemies, player_turn=True)


def calc_damage(attacker_damage: int, attacker_accuracy: int, defender_armor: int,
                crit_chance: float = 0.1, armor_pierce: float = 0.0) -> Tuple[int, bool, str]:
    """
    Calculate combat damage.
    Returns (damage_dealt, was_critical, description).
    """
    # Hit check
    hit_roll = random.randint(1, 100)
    effective_armor = max(0, defender_armor * (1.0 - armor_pierce))

    if hit_roll > attacker_accuracy:
        return 0, False, "MISS"

    # Base damage with variance
    variance = 0.8 + random.random() * 0.4
    base_dmg = attacker_damage * variance

    # Critical hit
    crit = random.random() < crit_chance
    if crit:
        base_dmg *= 1.8

    # Armor reduction
    armor_reduction = effective_armor * (0.5 + random.random() * 0.5)
    final_dmg = max(1, int(base_dmg - armor_reduction))

    desc = "CRITICAL HIT!" if crit else f"Hit for {final_dmg} damage"
    return final_dmg, crit, desc


def get_weapon_shop_stock(difficulty: float = 1.0) -> List[Tuple[WeaponDef, int]]:
    """Generate available weapons at a shop. Returns list of (weapon, price)."""
    stock = []
    # Always show all 3 pistols with slight price variation
    for w in ALL_WEAPONS:
        price_mult = 0.8 + random.random() * 0.6
        stock.append((w, int(w.cost * price_mult)))
    return stock


def get_ammo_shop_stock() -> List[Tuple[AmmoType, int, int]]:
    """Generate ammo available. Returns list of (ammo_type, price_per_pack, qty_per_pack)."""
    stock = []
    for ammo_type, price in AMMO_PRICES.items():
        qty = AMMO_QTY_PER_PURCHASE[ammo_type]
        # Some ammo types might not always be available
        if random.random() < 0.7:
            price_var = int(price * (0.8 + random.random() * 0.4))
            stock.append((ammo_type, price_var, qty))
    return stock
