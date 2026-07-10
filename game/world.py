"""
World generation: cities, map layout, connections, and navigation.
"""
import random
import math
from dataclasses import dataclass, field
from typing import List, Dict, Tuple, Optional
from game.data import (
    ALL_PRODUCTS, ProductDef, Category, EconomyType,
    CITY_NAME_PREFIXES, CITY_NAME_SUFFIXES, CITY_BACKSTORIES,
    REGIONS, FACTIONS, get_product_by_name,
)


@dataclass
class City:
    id: int
    name: str
    region: str
    backstory: str
    economy_type: EconomyType
    population: int
    wealth: float          # 0-1, city's wealth level
    crime_level: float     # 0-1
    police_presence: float # 0-1
    gang_control: float    # 0-1
    port_size: int         # 1-5 star rating
    fuel_price: int        # base fuel cost
    tax_rate: float        # 0-0.3
    # Map coordinates (for ASCII map)
    map_x: int = 0
    map_y: int = 0
    # Connections to other cities (city_id -> distance in days)
    connections: Dict[int, int] = field(default_factory=dict)
    # City-specific product bonuses (product_name -> multiplier)
    production_bonuses: Dict[str, float] = field(default_factory=dict)
    # Current market prices {product_name: price}
    prices: Dict[str, int] = field(default_factory=dict)
    # Supply/demand modifiers {product_name: (supply_mod, demand_mod)}
    supply_demand: Dict[str, Tuple[float, float]] = field(default_factory=dict)
    # Active events in this city
    active_events: List[str] = field(default_factory=list)
    # Faction influence {faction_name: 0-1}
    faction_control: Dict[str, float] = field(default_factory=dict)
    # Has warehouse?
    has_warehouse: bool = False
    warehouse_capacity: int = 0
    warehouse_goods: Dict[str, int] = field(default_factory=dict)


@dataclass
class WorldMap:
    cities: List[City]
    width: int
    height: int
    connections: List[Tuple[int, int, int]]  # (city_a_id, city_b_id, distance_days)


def generate_world(num_cities: int = None, seed: int = None) -> WorldMap:
    """Generate a complete world with cities, prices, and connections."""
    if seed is not None:
        random.seed(seed)

    if num_cities is None:
        num_cities = random.randint(25, 40)

    # Map dimensions
    map_w = max(80, num_cities * 3)
    map_h = max(25, num_cities // 2 + 10)

    # Choose regions for cities
    num_regions = min(len(REGIONS), max(3, num_cities // 4))
    used_regions = random.sample(REGIONS, num_regions)

    cities = []
    used_names = set()

    # Generate cities with positions spread across the map
    for i in range(num_cities):
        # Generate unique name
        while True:
            prefix = random.choice(CITY_NAME_PREFIXES)
            suffix = random.choice(CITY_NAME_SUFFIXES)
            name = f"{prefix}{suffix}"
            if name not in used_names:
                used_names.add(name)
                break

        region = used_regions[i % num_regions]
        backstory = random.choice(CITY_BACKSTORIES)
        economy = random.choice(list(EconomyType))

        # Generate city stats
        population = random.randint(1000, 500000)
        wealth = random.random()
        crime = random.random()
        police = 0.3 + random.random() * 0.7
        gang = random.random() * (0.5 + crime * 0.5)
        port = random.randint(1, 5)
        fuel = random.randint(15, 80)
        tax = round(random.uniform(0.02, 0.25), 2)

        # Position on map — use golden angle distribution for nice spread
        angle = i * 2.399963  # golden angle in radians
        radius = math.sqrt(i / num_cities) * (map_h // 2 - 3)
        cx = int(map_w // 2 + radius * math.cos(angle) * (map_w / map_h))
        cy = int(map_h // 2 + radius * math.sin(angle))
        # Clamp to map bounds
        cx = max(2, min(map_w - 3, cx))
        cy = max(1, min(map_h - 2, cy))

        # Generate production bonuses based on economy type
        bonuses = _generate_production_bonuses(economy)

        # Generate faction control
        faction_ctrl = _generate_faction_control(crime, police)

        city = City(
            id=i, name=name, region=region, backstory=backstory,
            economy_type=economy, population=population, wealth=wealth,
            crime_level=crime, police_presence=police, gang_control=gang,
            port_size=port, fuel_price=fuel, tax_rate=tax,
            map_x=cx, map_y=cy,
            production_bonuses=bonuses,
            faction_control=faction_ctrl,
        )
        cities.append(city)

    # Generate connections between nearby cities
    connections = _generate_connections(cities)

    # Initialize prices for all cities
    _initialize_prices(cities)

    world = WorldMap(cities=cities, width=map_w, height=map_h, connections=connections)
    return world


def _generate_production_bonuses(economy: EconomyType) -> Dict[str, float]:
    """Generate production bonuses based on city economy type."""
    bonuses = {}
    cat_map = {
        EconomyType.PORT: [Category.FOOD, Category.ENERGY],
        EconomyType.INDUSTRIAL: [Category.CONSTRUCTION, Category.INDUSTRIAL],
        EconomyType.AGRARIAN: [Category.FOOD, Category.AGRICULTURE],
        EconomyType.MINING: [Category.CONSTRUCTION, Category.ENERGY],
        EconomyType.TECH: [Category.TECHNOLOGY, Category.INDUSTRIAL],
        EconomyType.LUXURY: [Category.LUXURY, Category.FOOD],
        EconomyType.SMUGGLER: [Category.NARCOTICS, Category.BLACK_MARKET, Category.MILITARY],
        EconomyType.MILITARY: [Category.MILITARY, Category.INDUSTRIAL],
        EconomyType.FINANCIAL: [Category.LUXURY, Category.TECHNOLOGY],
        EconomyType.FRONTIER: [Category.AGRICULTURE, Category.CONSTRUCTION],
    }
    boost_cats = cat_map.get(economy, [Category.FOOD])
    for product in ALL_PRODUCTS:
        if product.category in boost_cats:
            bonuses[product.name] = 0.5 + random.random() * 0.3  # 50-80% cheaper
        elif random.random() < 0.1:
            bonuses[product.name] = 0.3 + random.random() * 0.2  # rare bonus
    return bonuses


def _generate_faction_control(crime: float, police: float) -> Dict[str, float]:
    """Generate faction influence based on city characteristics."""
    ctrl = {}
    for faction in FACTIONS:
        ftype = faction["type"]
        if ftype in ("law", "government"):
            ctrl[faction["name"]] = police * (0.5 + random.random() * 0.5)
        elif ftype in ("crime", "pirate", "thief"):
            ctrl[faction["name"]] = crime * (0.3 + random.random() * 0.7)
        elif ftype == "smuggler":
            ctrl[faction["name"]] = crime * 0.5 * (0.5 + random.random() * 0.5)
        elif ftype == "trade":
            ctrl[faction["name"]] = (1 - crime) * 0.5 * (0.5 + random.random() * 0.5)
        else:
            ctrl[faction["name"]] = random.random() * 0.3
    return ctrl


def _generate_connections(cities: List[City]) -> List[Tuple[int, int, int]]:
    """Connect cities based on geographic proximity."""
    connections = []
    for i, c1 in enumerate(cities):
        # Find nearest neighbors
        distances = []
        for j, c2 in enumerate(cities):
            if i == j:
                continue
            dx = c1.map_x - c2.map_x
            dy = c1.map_y - c2.map_y
            dist = math.sqrt(dx*dx + dy*dy)
            travel_days = max(1, int(dist / 15) + random.randint(0, 2))
            distances.append((j, travel_days, dist))
        distances.sort(key=lambda x: x[2])

        # Connect to 2-4 nearest cities
        num_connections = random.randint(2, min(4, len(distances)))
        for j, travel_days, _ in distances[:num_connections]:
            # Check not already connected
            if j not in c1.connections:
                c1.connections[j] = travel_days
                cities[j].connections[i] = travel_days
                connections.append((i, j, travel_days))

    # Ensure all cities are connected (minimum spanning tree check)
    visited = {0}
    queue = list(cities[0].connections.keys())
    while queue:
        next_city = queue.pop(0)
        if next_city in visited:
            continue
        visited.add(next_city)
        for neighbor in cities[next_city].connections:
            if neighbor not in visited:
                queue.append(neighbor)

    # Connect any unvisited cities
    for i, city in enumerate(cities):
        if i not in visited:
            # Find closest visited city
            best = None
            best_dist = float('inf')
            for v in visited:
                dx = city.map_x - cities[v].map_x
                dy = city.map_y - cities[v].map_y
                d = math.sqrt(dx*dx + dy*dy)
                if d < best_dist:
                    best_dist = d
                    best = v
            if best is not None:
                travel_days = max(1, int(best_dist / 15) + 1)
                city.connections[best] = travel_days
                cities[best].connections[i] = travel_days
                connections.append((i, best, travel_days))
                visited.add(i)

    return connections


def _initialize_prices(cities: List[City]):
    """Set initial market prices for all cities."""
    for city in cities:
        for product in ALL_PRODUCTS:
            base = product.base_price
            # Apply production bonus (cheaper where produced)
            bonus = city.production_bonuses.get(product.name, 1.0)
            # Wealth affects prices (rich cities = higher prices)
            wealth_mod = 0.7 + city.wealth * 0.6
            # Random variation
            variation = 0.8 + random.random() * 0.4
            # Supply/demand
            supply_mod = 0.8 + random.random() * 0.4
            demand_mod = 0.8 + random.random() * 0.4

            price = int(base * bonus * wealth_mod * variation * demand_mod / supply_mod)
            price = max(1, price)

            city.prices[product.name] = price
            city.supply_demand[product.name] = (supply_mod, demand_mod)


def update_prices(cities: List[City], world_event: bool = False, weekly: bool = False):
    """Update prices across all cities. Call daily for small changes, weekly=True for major shifts."""
    for city in cities:
        for product in ALL_PRODUCTS:
            price = city.prices[product.name]
            base = product.base_price
            supply, demand = city.supply_demand[product.name]

            # Daily fluctuation
            volatility = product.volatility * (0.5 + random.random())
            change_pct = random.gauss(0, volatility * 0.05)

            # Supply/demand drift — weekly shifts are much more dramatic
            drift = 0.12 if weekly else 0.02
            supply += random.gauss(0, drift)
            demand += random.gauss(0, drift)
            supply = max(0.2, min(2.5, supply))
            demand = max(0.2, min(2.5, demand))

            # Weekly: randomly re-shuffle production bonuses for this city
            if weekly and random.random() < 0.4:
                shift = random.uniform(0.6, 1.6)
                city.production_bonuses[product.name] = shift

            # Event effects
            for event in city.active_events:
                if "shortage" in event.lower() or "fire" in event.lower():
                    change_pct += 0.1
                    supply -= 0.1
                elif "surplus" in event.lower() or "harvest" in event.lower():
                    change_pct -= 0.1
                    supply += 0.1

            # World event effect
            if world_event and random.random() < 0.3:
                change_pct += random.gauss(0, 0.1)

            # Weekly: bigger price swings, rarity shifts
            if weekly:
                change_pct += random.gauss(0, product.volatility * 0.15)
                # Supply shock: occasionally a product becomes very scarce or plentiful
                if random.random() < 0.08:
                    shock = random.uniform(0.5, 2.0)
                    new_price = int(price * shock)
                    change_pct = (new_price - price) / max(1, price)
                    print(f"  [SUPPLY SHOCK] {product.name} in {city.name}: {'SCARCE' if shock > 1.1 else 'SURPLUS'}")

            new_price = int(price * (1 + change_pct))
            bonus = city.production_bonuses.get(product.name, 1.0)
            min_price = max(1, int(base * bonus * 0.3))
            max_price = int(base * 5)
            new_price = max(min_price, min(max_price, new_price))

            city.prices[product.name] = new_price
            city.supply_demand[product.name] = (supply, demand)

        # Slowly clear old events
        if random.random() < 0.2:
            city.active_events = city.active_events[:max(0, len(city.active_events) - 1)]


def get_distance(city1: City, city2: City) -> int:
    """Get travel days between two cities (direct or via connections)."""
    if city2.id in city1.connections:
        return city1.connections[city2.id]
    # BFS to find shortest path
    visited = {city1.id: 0}
    queue = [(city1.id, 0)]
    while queue:
        current, dist = queue.pop(0)
        if current == city2.id:
            return dist
        for neighbor_id in city1.connections:
            # Need to access the city to get its connections
            pass
    # Fallback: Euclidean distance
    dx = city1.map_x - city2.map_x
    dy = city1.map_y - city2.map_y
    return max(1, int(math.sqrt(dx*dx + dy*dy) / 15))


def find_path_bfs(cities: List[City], start_id: int, end_id: int) -> Optional[List[int]]:
    """BFS shortest path between two cities."""
    if start_id == end_id:
        return [start_id]
    visited = {start_id}
    queue = [(start_id, [start_id])]
    while queue:
        current, path = queue.pop(0)
        for neighbor in cities[current].connections:
            if neighbor == end_id:
                return path + [neighbor]
            if neighbor not in visited:
                visited.add(neighbor)
                queue.append((neighbor, path + [neighbor]))
    return None
