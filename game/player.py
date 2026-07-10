"""
Player state, inventory, ship, and progression.
"""
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple
import random
from game.combat import WeaponInstance, WeaponDef, ALL_WEAPONS, AmmoType, AMMO_PRICES
from game.data import ALL_PRODUCTS, ProductDef, Category


@dataclass
class PlayerShip:
    """Player's ship stats and upgrades."""
    name: str = "The Wanderer"
    cargo_capacity: int = 40
    fuel_capacity: int = 75
    speed: int = 3
    armor: int = 10
    hp: int = 100
    max_hp: int = 100
    # Upgrade levels
    upgrades: Dict[str, int] = field(default_factory=dict)
    # Hidden compartment capacity
    hidden_capacity: int = 0
    # Radar (chance to avoid encounters)
    radar: int = 0
    # Auto repair per day
    autorepair: int = 0
    # Morale bonus from luxury quarters
    morale_bonus: int = 0

    def apply_upgrade(self, stat: str, value: int):
        if stat == "cargo":
            self.cargo_capacity += value
        elif stat == "hidden":
            self.hidden_capacity += value
        elif stat == "speed":
            self.speed += value
        elif stat == "armor":
            self.armor += value
        elif stat == "fuel_max":
            self.fuel_capacity += value
        elif stat == "radar":
            self.radar += value
        elif stat == "medbay":
            pass  # Handled in crew healing
        elif stat == "morale":
            self.morale_bonus += value
        elif stat == "autorepair":
            self.autorepair += value
        elif stat == "weapons":
            pass  # Handled in combat
        elif stat == "drones":
            pass  # Handled in events
        self.upgrades[stat] = self.upgrades.get(stat, 0) + 1

    def take_damage(self, dmg: int) -> int:
        """Apply damage, return actual damage after armor."""
        reduced = max(0, dmg - self.armor // 4)
        self.hp = max(0, self.hp - reduced)
        return reduced

    def heal(self, amount: int):
        self.hp = min(self.max_hp, self.hp + amount)


@dataclass
class CrewMember:
    name: str
    role: str
    skill: int       # 1-100
    morale: int      # 0-100
    salary: int      # per day
    loyalty: int     # 0-100
    experience: int
    hp: int = 100
    max_hp: int = 100
    traits: List[str] = field(default_factory=list)
    in_combat: bool = False

    @property
    def combat_bonus(self) -> int:
        bonus = self.skill // 5
        if "Brave" in self.traits:
            bonus += 10
        if "Ruthless" in self.traits:
            bonus += 5
        if "Cowardly" in self.traits:
            bonus -= 15
        if self.morale > 80:
            bonus += 10
        elif self.morale < 30:
            bonus -= 10
        return max(0, bonus)


@dataclass
class PlayerInventory:
    """Player's cargo, weapons, ammo, and money."""
    money: int = 0
    cargo: Dict[str, int] = field(default_factory=dict)  # product_name -> quantity
    cargo_cost_basis: Dict[str, int] = field(default_factory=dict)  # product_name -> total cost paid
    cargo_weight: float = 0.0
    weapons: List[WeaponInstance] = field(default_factory=list)
    ammo: Dict[str, int] = field(default_factory=dict)  # ammo_type_name -> count
    # Equipped weapon index (-1 = fists)
    equipped_weapon: int = -1

    def total_cargo(self) -> int:
        return sum(self.cargo.values())

    def total_weight(self) -> float:
        weight = 0.0
        for name, qty in self.cargo.items():
            product = _get_product(name)
            if product:
                weight += product.weight * qty
        return weight

    def add_cargo(self, product_name: str, quantity: int, unit_cost: int = 0) -> bool:
        """Add cargo. Optionally track unit cost for profit/loss calculation."""
        self.cargo[product_name] = self.cargo.get(product_name, 0) + quantity
        if quantity > 0 and unit_cost > 0:
            self.cargo_cost_basis[product_name] = self.cargo_cost_basis.get(product_name, 0) + (unit_cost * quantity)
        if self.cargo[product_name] <= 0:
            del self.cargo[product_name]
            if product_name in self.cargo_cost_basis:
                del self.cargo_cost_basis[product_name]
        return True

    def remove_cargo(self, product_name: str, quantity: int, sell_price: int = 0) -> int:
        """Remove cargo. Returns profit/loss if sell_price is provided."""
        if product_name not in self.cargo:
            return 0
        qty = min(quantity, self.cargo[product_name])
        profit = 0
        if qty > 0 and sell_price > 0:
            # Calculate cost basis per unit
            total_cost = self.cargo_cost_basis.get(product_name, 0)
            total_qty = self.cargo[product_name]
            cost_per_unit = total_cost // total_qty if total_qty > 0 else 0
            # Reduce cost basis proportionally
            cost_removed = cost_per_unit * qty
            self.cargo_cost_basis[product_name] = max(0, total_cost - cost_removed)
            profit = (sell_price - cost_per_unit) * qty
        self.cargo[product_name] -= qty
        if self.cargo[product_name] <= 0:
            del self.cargo[product_name]
            if product_name in self.cargo_cost_basis:
                del self.cargo_cost_basis[product_name]
        return profit

    def get_cost_basis(self, product_name: str) -> int:
        """Get the cost basis (price paid per unit) for a product."""
        qty = self.cargo.get(product_name, 0)
        if qty <= 0:
            return 0
        return self.cargo_cost_basis.get(product_name, 0) // qty

    def add_ammo(self, ammo_type_name: str, quantity: int):
        self.ammo[ammo_type_name] = self.ammo.get(ammo_type_name, 0) + quantity

    def remove_ammo(self, ammo_type_name: str, quantity: int) -> bool:
        if self.ammo.get(ammo_type_name, 0) >= quantity:
            self.ammo[ammo_type_name] -= quantity
            if self.ammo[ammo_type_name] <= 0:
                del self.ammo[ammo_type_name]
            return True
        return False

    def get_ammo_count(self, ammo_type: AmmoType) -> int:
        return self.ammo.get(ammo_type.value, 0)

    def equip_weapon(self, index: int):
        if 0 <= index < len(self.weapons):
            self.equipped_weapon = index

    def get_equipped(self) -> Optional[WeaponInstance]:
        if 0 <= self.equipped_weapon < len(self.weapons):
            return self.weapons[self.equipped_weapon]
        return None


@dataclass
class PlayerSkills:
    """Player skill levels (improve through use)."""
    negotiation: int = 10
    intimidation: int = 5
    smuggling: int = 5
    navigation: int = 15
    engineering: int = 5
    leadership: int = 10
    combat: int = 5
    business: int = 10
    stealth: int = 5
    luck: int = 5

    def improve(self, skill: str, amount: int = 1):
        current = getattr(self, skill, 0)
        setattr(self, skill, min(100, current + amount))

    def get_all(self) -> Dict[str, int]:
        return {
            "negotiation": self.negotiation,
            "intimidation": self.intimidation,
            "smuggling": self.smuggling,
            "navigation": self.navigation,
            "engineering": self.engineering,
            "leadership": self.leadership,
            "combat": self.combat,
            "business": self.business,
            "stealth": self.stealth,
            "luck": self.luck,
        }


@dataclass
class Reputation:
    """Reputation with different groups."""
    citizens: int = 0        # -100 to 100
    police: int = 0
    government: int = 0
    pirates: int = 0
    merchants: int = 0
    factions: Dict[str, int] = field(default_factory=dict)

    def adjust(self, group: str, amount: int):
        if hasattr(self, group):
            current = getattr(self, group)
            setattr(self, group, max(-100, min(100, current + amount)))
        elif group in self.factions:
            self.factions[group] = max(-100, min(100, self.factions[group] + amount))


@dataclass
class Player:
    """Complete player state."""
    name: str = "Unknown Trader"
    ship: PlayerShip = field(default_factory=PlayerShip)
    inventory: PlayerInventory = field(default_factory=PlayerInventory)
    skills: PlayerSkills = field(default_factory=PlayerSkills)
    reputation: Reputation = field(default_factory=Reputation)
    crew: List[CrewMember] = field(default_factory=list)
    # Current location
    current_city_id: int = 0
    # Game time
    day: int = 1
    week: int = 1
    month: int = 1
    year: int = 1
    # Heat system
    heat: int = 0            # 0-100
    wanted_level: int = 0    # 0-5 stars
    # Stats
    total_profit: int = 0
    total_trades: int = 0
    total_kills: int = 0
    cities_visited: List[int] = field(default_factory=list)
    # Track purchase cost basis for profit/loss
    cargo_cost_basis: Dict[str, int] = field(default_factory=dict)  # product_name -> total cost paid
    
    # Warehouse cities
    warehouses: List[int] = field(default_factory=list)
    # Difficulty
    difficulty: str = "normal"
    # Alive?
    alive: bool = True
    # Bank
    bank_balance: int = 0
    bank_debt: int = 0
    # Day 7 events trigger
    last_event_week: int = 0
    # Character creation data
    character_stats: Optional[Dict[str, int]] = None
    character_background: Optional[str] = None
    character_perks: List = field(default_factory=list)
    # Active faction missions
    active_missions: List = field(default_factory=list)
    # Anti-farming: track recent trades per city
    recent_trades: Dict[str, int] = field(default_factory=dict)  # city_id -> count

    def advance_day(self):
        """Advance game time by one day."""
        self.day += 1
        if self.day > 30:
            self.day = 1
            self.month += 1
        if self.month > 12:
            self.month = 1
            self.year += 1
        if self.day % 7 == 0:
            self.week += 1

        # Pay crew salaries
        total_salary = sum(c.salary for c in self.crew)
        self.inventory.money -= total_salary

        # Loan penalty every 3-4 days: 10-20% of actual loan amount if not paid
        if self.bank_debt > 0 and self.day % 3 == 0:
            penalty_pct = random.uniform(0.10, 0.20)
            penalty = max(10, int(self.bank_debt * penalty_pct))
            # Try to auto-pay from wallet first
            auto_payment = min(self.bank_debt, min(self.inventory.money, penalty))
            if auto_payment > 0:
                self.inventory.money -= auto_payment
                self.bank_debt -= auto_payment
                remaining_penalty = penalty - auto_payment
            else:
                remaining_penalty = penalty
            if remaining_penalty > 0:
                self.bank_debt += remaining_penalty

        # Bankruptcy check: debt exceeds $8000
        if self.bank_debt >= 8000:
            self.alive = False

        # Heat decay
        if self.heat > 0:
            self.heat = max(0, self.heat - 1)

        # Crew morale decay
        for c in self.crew:
            if random.random() < 0.1:
                c.morale = max(0, c.morale - 1)

        # Ship auto-repair
        if self.ship.autorepair > 0:
            self.ship.heal(self.ship.autorepair)

        # Crew healing (if medbay)
        for c in self.crew:
            if c.hp < c.max_hp:
                heal_rate = 5
                if any(u == "medbay" for u in self.ship.upgrades):
                    heal_rate = 10
                c.hp = min(c.max_hp, c.hp + heal_rate)

    def add_heat(self, amount: int):
        # Apply Teflon perk modifier if present
        modifier = 1.0
        for perk in self.character_perks:
            if hasattr(perk, 'name') and perk.name == "Teflon":
                modifier = 0.8
                break
        adjusted = int(amount * modifier)
        self.heat = min(100, self.heat + adjusted)
        self.wanted_level = min(5, self.heat // 20)

    def has_ammo_for(self, weapon: WeaponInstance) -> bool:
        if weapon.weapon_def.ammo_type is None:
            return True
        return self.inventory.get_ammo_count(weapon.weapon_def.ammo_type) > 0

    def consume_ammo(self, weapon: WeaponInstance) -> bool:
        if weapon.weapon_def.ammo_type is None:
            return True
        if weapon.use_ammo(1):
            return True
        # Try from inventory
        if self.inventory.remove_ammo(weapon.weapon_def.ammo_type.value, 1):
            weapon.current_ammo += 1
            weapon.use_ammo(1)
            return True
        return False


def _get_product(name: str) -> Optional[ProductDef]:
    for p in ALL_PRODUCTS:
        if p.name == name:
            return p
    return None


def generate_random_crew(count: int = 3) -> List[CrewMember]:
    """Generate random crew members for hire."""
    from game.data import CREW_ROLES, CREW_TRAITS, CREW_NAMES_FIRST, CREW_NAMES_LAST

    crew = []
    used_roles = set()
    for _ in range(count):
        # Pick unique role
        available_roles = [r for r in CREW_ROLES if r not in used_roles]
        if not available_roles:
            break
        role = random.choice(available_roles)
        used_roles.add(role)

        first = random.choice(CREW_NAMES_FIRST)
        last = random.choice(CREW_NAMES_LAST)
        name = f"{first} {last}"

        skill = random.randint(20, 70)
        morale = random.randint(40, 80)
        salary = random.randint(5, 25) + skill // 5
        loyalty = random.randint(30, 70)
        exp = random.randint(0, 50)

        num_traits = random.randint(1, 3)
        traits = random.sample(CREW_TRAITS, num_traits)

        member = CrewMember(
            name=name, role=role, skill=skill, morale=morale,
            salary=salary, loyalty=loyalty, experience=exp,
            traits=traits,
        )
        crew.append(member)

    return crew


def create_starting_player(name: str, difficulty: str = "normal") -> Player:
    """Create a new player with starting gear."""
    from game.data import DIFFICULTY
    settings = DIFFICULTY.get(difficulty, DIFFICULTY["normal"])

    player = Player(name=name, difficulty=difficulty)
    player.ship = PlayerShip()
    player.inventory = PlayerInventory(money=settings["start_money"])
    player.ship.fuel_capacity = settings["start_fuel"]
    player.ship.cargo_capacity = settings["start_cargo"]

    # Starting weapon — a cheap 9mm
    starting_weapon = ALL_WEAPONS[0]  # Cheap 9mm
    player.inventory.weapons.append(WeaponInstance(
        weapon_def=starting_weapon,
        current_ammo=4,
        condition=0.7,
    ))
    player.inventory.equipped_weapon = 0

    # Starting crew
    player.crew = generate_random_crew(2)

    # Give some starting ammo — very limited!
    from game.combat import AmmoType
    player.inventory.ammo["9mm Rounds"] = 8

    # Starting cargo
    player.inventory.add_cargo("Rice", 5)
    player.inventory.add_cargo("Salt", 3)

    return player
