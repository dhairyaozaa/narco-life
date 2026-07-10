"""
Save and load game state with multiple slots and metadata.
"""
import json
import os
import time
from typing import Optional, Dict, Any, List


SAVE_DIR = "saves"


def ensure_save_dir():
    """Create save directory if it doesn't exist."""
    if not os.path.exists(SAVE_DIR):
        os.makedirs(SAVE_DIR)


def save_game(state: dict, slot: str = "autosave") -> bool:
    """Save game state to a file."""
    ensure_save_dir()
    filepath = os.path.join(SAVE_DIR, f"{slot}.json")
    try:
        with open(filepath, 'w') as f:
            json.dump(state, f, indent=2, default=str)
        return True
    except Exception as e:
        print(f"Error saving game: {e}")
        return False


def load_game(slot: str = "autosave") -> Optional[dict]:
    """Load game state from a file."""
    filepath = os.path.join(SAVE_DIR, f"{slot}.json")
    if not os.path.exists(filepath):
        return None
    try:
        with open(filepath, 'r') as f:
            return json.load(f)
    except Exception as e:
        print(f"Error loading game: {e}")
        return None


def get_save_slots() -> List[Dict[str, Any]]:
    """List all save slots with metadata."""
    ensure_save_dir()
    slots = []
    for f in os.listdir(SAVE_DIR):
        if f.endswith('.json'):
            name = f[:-5]
            filepath = os.path.join(SAVE_DIR, f)
            try:
                mtime = os.path.getmtime(filepath)
                size = os.path.getsize(filepath)
                
                # Try to load metadata from the save file
                metadata = get_save_metadata(name)
                
                slots.append({
                    "name": name,
                    "file": filepath,
                    "time": time.strftime('%Y-%m-%d %H:%M', time.localtime(mtime)),
                    "time_sort": mtime,
                    "size": size,
                    "player_name": metadata.get("player_name", "Unknown"),
                    "day": metadata.get("day", 0),
                    "month": metadata.get("month", 0),
                    "year": metadata.get("year", 0),
                    "money": metadata.get("money", 0),
                    "difficulty": metadata.get("difficulty", "normal"),
                    "alive": metadata.get("alive", True),
                })
            except Exception:
                slots.append({
                    "name": name,
                    "file": filepath,
                    "time": time.strftime('%Y-%m-%d %H:%M', time.localtime(mtime)),
                    "time_sort": mtime,
                    "size": size,
                })
    return sorted(slots, key=lambda x: x['time_sort'], reverse=True)


def get_save_metadata(slot: str) -> Dict[str, Any]:
    """Extract metadata from a save file without loading everything."""
    filepath = os.path.join(SAVE_DIR, f"{slot}.json")
    if not os.path.exists(filepath):
        return {}
    try:
        with open(filepath, 'r') as f:
            data = json.load(f)
        
        return {
            "player_name": data.get("name", "Unknown"),
            "day": data.get("day", 0),
            "month": data.get("month", 0),
            "year": data.get("year", 0),
            "money": data.get("inventory", {}).get("money", 0),
            "difficulty": data.get("difficulty", "normal"),
            "alive": data.get("alive", True),
            "city_id": data.get("current_city_id", 0),
            "heat": data.get("heat", 0),
            "total_trades": data.get("total_trades", 0),
        }
    except Exception:
        return {}


def delete_save(slot: str) -> bool:
    """Delete a save file."""
    filepath = os.path.join(SAVE_DIR, f"{slot}.json")
    if os.path.exists(filepath):
        os.remove(filepath)
        return True
    return False


def rename_save(old_slot: str, new_slot: str) -> bool:
    """Rename a save file."""
    old_path = os.path.join(SAVE_DIR, f"{old_slot}.json")
    new_path = os.path.join(SAVE_DIR, f"{new_slot}.json")
    if os.path.exists(old_path):
        try:
            os.rename(old_path, new_path)
            return True
        except Exception:
            return False
    return False


def copy_save(source_slot: str, dest_slot: str) -> bool:
    """Copy a save file."""
    source_path = os.path.join(SAVE_DIR, f"{source_slot}.json")
    dest_path = os.path.join(SAVE_DIR, f"{dest_slot}.json")
    if os.path.exists(source_path):
        try:
            import shutil
            shutil.copy2(source_path, dest_path)
            return True
        except Exception:
            return False
    return False


def serialize_player(player) -> dict:
    """Serialize player state to a dict for saving."""
    return {
        "name": player.name,
        "difficulty": player.difficulty,
        "day": player.day,
        "month": player.month,
        "year": player.year,
        "heat": player.heat,
        "wanted_level": player.wanted_level,
        "total_profit": player.total_profit,
        "total_trades": player.total_trades,
        "total_kills": player.total_kills,
        "cities_visited": player.cities_visited,
        "warehouses": player.warehouses,
        "bank_balance": player.bank_balance,
        "bank_debt": player.bank_debt,
        "alive": player.alive,
        "current_city_id": player.current_city_id,
        "last_event_week": player.last_event_week,
        # Character stats (if they exist)
        "character_stats": getattr(player, 'character_stats', None),
        "character_background": getattr(player, 'character_background', None),
        "character_perks": [p.name for p in getattr(player, 'character_perks', [])],
        # Active missions
        "active_missions": getattr(player, 'active_missions', []),
        # Ship
        "ship": {
            "name": player.ship.name,
            "cargo_capacity": player.ship.cargo_capacity,
            "fuel_capacity": player.ship.fuel_capacity,
            "speed": player.ship.speed,
            "armor": player.ship.armor,
            "hp": player.ship.hp,
            "max_hp": player.ship.max_hp,
            "upgrades": player.ship.upgrades,
            "hidden_capacity": player.ship.hidden_capacity,
            "radar": player.ship.radar,
            "autorepair": player.ship.autorepair,
            "morale_bonus": player.ship.morale_bonus,
        },
        # Inventory
        "inventory": {
            "money": player.inventory.money,
            "cargo": player.inventory.cargo,
            "ammo": player.inventory.ammo,
            "equipped_weapon": player.inventory.equipped_weapon,
            "weapons": [
                {
                    "name": w.weapon_def.name,
                    "current_ammo": w.current_ammo,
                    "condition": w.condition,
                }
                for w in player.inventory.weapons
            ],
        },
        # Skills
        "skills": player.skills.get_all(),
        # Reputation
        "reputation": {
            "citizens": player.reputation.citizens,
            "police": player.reputation.police,
            "government": player.reputation.government,
            "pirates": player.reputation.pirates,
            "merchants": player.reputation.merchants,
            "factions": player.reputation.factions,
        },
        # Crew
        "crew": [
            {
                "name": c.name,
                "role": c.role,
                "skill": c.skill,
                "morale": c.morale,
                "salary": c.salary,
                "loyalty": c.loyalty,
                "experience": c.experience,
                "hp": c.hp,
                "max_hp": c.max_hp,
                "traits": c.traits,
                "in_combat": c.in_combat,
            }
            for c in player.crew
        ],
        # Metadata for quick loading
        "metadata": {
            "player_name": player.name,
            "day": player.day,
            "month": player.month,
            "year": player.year,
            "money": player.inventory.money,
            "difficulty": player.difficulty,
            "alive": player.alive,
        }
    }


def deserialize_player(data: dict, world):
    """Deserialize player from saved data."""
    from game.player import Player, PlayerShip, PlayerInventory, PlayerSkills, Reputation, CrewMember
    from game.combat import WeaponInstance, ALL_WEAPONS

    p = Player()
    p.name = data["name"]
    p.difficulty = data.get("difficulty", "normal")
    p.day = data.get("day", 1)
    p.month = data.get("month", 1)
    p.year = data.get("year", 1)
    p.heat = data.get("heat", 0)
    p.wanted_level = data.get("wanted_level", 0)
    p.total_profit = data.get("total_profit", 0)
    p.total_trades = data.get("total_trades", 0)
    p.total_kills = data.get("total_kills", 0)
    p.cities_visited = data.get("cities_visited", [])
    p.warehouses = data.get("warehouses", [])
    p.bank_balance = data.get("bank_balance", 0)
    p.bank_debt = data.get("bank_debt", 0)
    p.alive = data.get("alive", True)
    p.current_city_id = data.get("current_city_id", 0)
    p.last_event_week = data.get("last_event_week", 0)

    # Character creation data
    if data.get("character_stats"):
        p.character_stats = data["character_stats"]
    if data.get("character_background"):
        p.character_background = data["character_background"]
    if data.get("character_perks"):
        from game.character_creator import PERKS
        p.character_perks = [perk for perk in PERKS if perk.name in data["character_perks"]]
    p.active_missions = data.get("active_missions", [])

    # Ship
    ship_data = data.get("ship", {})
    p.ship = PlayerShip()
    for key in ["name", "cargo_capacity", "fuel_capacity", "speed", "armor", "hp", "max_hp",
                 "upgrades", "hidden_capacity", "radar", "autorepair", "morale_bonus"]:
        if key in ship_data:
            setattr(p.ship, key, ship_data[key])

    # Inventory
    inv_data = data.get("inventory", {})
    p.inventory = PlayerInventory()
    p.inventory.money = inv_data.get("money", 0)
    p.inventory.cargo = inv_data.get("cargo", {})
    p.inventory.ammo = inv_data.get("ammo", {})
    p.inventory.equipped_weapon = inv_data.get("equipped_weapon", -1)
    for w_data in inv_data.get("weapons", []):
        weapon_def = None
        for wd in ALL_WEAPONS:
            if wd.name == w_data["name"]:
                weapon_def = wd
                break
        if weapon_def:
            p.inventory.weapons.append(WeaponInstance(
                weapon_def=weapon_def,
                current_ammo=w_data.get("current_ammo", 0),
                condition=w_data.get("condition", 1.0),
            ))

    # Skills
    skills_data = data.get("skills", {})
    p.skills = PlayerSkills()
    for key in ["negotiation", "intimidation", "smuggling", "navigation", "engineering",
                 "leadership", "combat", "business", "stealth", "luck"]:
        if key in skills_data:
            setattr(p.skills, key, skills_data[key])

    # Reputation
    rep_data = data.get("reputation", {})
    p.reputation = Reputation()
    for key in ["citizens", "police", "government", "pirates", "merchants"]:
        if key in rep_data:
            setattr(p.reputation, key, rep_data[key])
    p.reputation.factions = rep_data.get("factions", {})

    # Crew
    p.crew = []
    for c_data in data.get("crew", []):
        c = CrewMember(
            name=c_data["name"],
            role=c_data["role"],
            skill=c_data.get("skill", 30),
            morale=c_data.get("morale", 50),
            salary=c_data.get("salary", 10),
            loyalty=c_data.get("loyalty", 50),
            experience=c_data.get("experience", 0),
            hp=c_data.get("hp", 100),
            max_hp=c_data.get("max_hp", 100),
            traits=c_data.get("traits", []),
            in_combat=c_data.get("in_combat", False),
        )
        p.crew.append(c)

    return p
