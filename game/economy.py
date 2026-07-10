"""
Economy system: dynamic pricing, supply/demand, market events.
"""
from dataclasses import dataclass, field
from typing import Dict, List, Tuple, Optional
import random
from game.data import ALL_PRODUCTS, Category, ProductDef, EconomyType


@dataclass
class MarketEvent:
    """An event that affects market prices in a city."""
    name: str
    description: str
    affected_products: List[str]  # empty = random
    affected_categories: List[Category]  # empty = random
    supply_mod: float = 1.0
    demand_mod: float = 1.0
    price_mod: float = 1.0
    duration_days: int = 7
    days_remaining: int = 0


# ─── Market Event Templates ────────────────────────────────────────

MARKET_EVENT_TEMPLATES = [
    # Natural disasters
    {
        "name": "Flood",
        "desc_template": "Devastating floods hit {city} — supplies disrupted",
        "supply_mod": 0.5, "demand_mod": 1.3, "price_mod": 1.4,
        "categories": [Category.FOOD, Category.AGRICULTURE],
        "duration": 14,
    },
    {
        "name": "Drought",
        "desc_template": "Drought cripples {city}'s agricultural output",
        "supply_mod": 0.4, "demand_mod": 1.2, "price_mod": 1.5,
        "categories": [Category.FOOD, Category.AGRICULTURE],
        "duration": 21,
    },
    {
        "name": "Earthquake",
        "desc_template": "Earthquake devastates {city} — infrastructure destroyed",
        "supply_mod": 0.3, "demand_mod": 1.5, "price_mod": 1.6,
        "categories": [Category.CONSTRUCTION, Category.INDUSTRIAL],
        "duration": 10,
    },
    {
        "name": "Tsunami",
        "desc_template": "Tsunami batters {city} harbor — shipping halted",
        "supply_mod": 0.4, "demand_mod": 1.4, "price_mod": 1.5,
        "categories": [Category.CONSTRUCTION, Category.ENERGY],
        "duration": 7,
    },
    {
        "name": "Wildfire",
        "desc_template": "Wildfire rages near {city} — evacuation underway",
        "supply_mod": 0.6, "demand_mod": 1.3, "price_mod": 1.3,
        "categories": [Category.AGRICULTURE, Category.LUXURY],
        "duration": 5,
    },
    # Economic events
    {
        "name": "Harvest Festival",
        "desc_template": "{city} celebrates harvest — food prices drop",
        "supply_mod": 1.8, "demand_mod": 0.8, "price_mod": 0.6,
        "categories": [Category.FOOD, Category.AGRICULTURE],
        "duration": 7,
    },
    {
        "name": "Trade Agreement",
        "desc_template": "New trade deal boosts {city}'s economy",
        "supply_mod": 1.3, "demand_mod": 1.2, "price_mod": 0.9,
        "categories": [],  # All categories
        "duration": 14,
    },
    {
        "name": "Embargo",
        "desc_template": "Trade embargo imposed on {city} — prices surge",
        "supply_mod": 0.5, "demand_mod": 1.1, "price_mod": 1.8,
        "categories": [],
        "duration": 21,
    },
    {
        "name": "Strike",
        "desc_template": "Workers strike in {city} — production halted",
        "supply_mod": 0.4, "demand_mod": 1.0, "price_mod": 1.6,
        "categories": [Category.INDUSTRIAL, Category.CONSTRUCTION],
        "duration": 10,
    },
    {
        "name": "Tech Boom",
        "desc_template": "Tech sector booms in {city} — electronics in demand",
        "supply_mod": 0.8, "demand_mod": 1.5, "price_mod": 1.3,
        "categories": [Category.TECHNOLOGY, Category.INDUSTRIAL],
        "duration": 14,
    },
    {
        "name": "Gold Rush",
        "desc_template": "Gold rush draws prospectors to {city}",
        "supply_mod": 0.6, "demand_mod": 1.8, "price_mod": 1.5,
        "categories": [Category.LUXURY, Category.CONSTRUCTION],
        "duration": 30,
    },
    # Security events
    {
        "name": "Police Crackdown",
        "desc_template": "Major police crackdown in {city} — illegal goods seized",
        "supply_mod": 0.3, "demand_mod": 1.2, "price_mod": 2.0,
        "categories": [Category.NARCOTICS, Category.BLACK_MARKET, Category.MILITARY],
        "duration": 14,
    },
    {
        "name": "Gang War",
        "desc_template": "Gang war erupts in {city} — chaos reigns",
        "supply_mod": 0.6, "demand_mod": 1.3, "price_mod": 1.4,
        "categories": [Category.MILITARY, Category.MEDICAL],
        "duration": 10,
    },
    {
        "name": "Pirate Raid",
        "desc_template": "Pirates raid {city} — shipments plundered",
        "supply_mod": 0.5, "demand_mod": 1.4, "price_mod": 1.5,
        "categories": [Category.LUXURY, Category.TECHNOLOGY],
        "duration": 7,
    },
    {
        "name": "Smuggling Bust",
        "desc_template": "Major smuggling bust in {city} — black market disrupted",
        "supply_mod": 0.4, "demand_mod": 1.3, "price_mod": 1.7,
        "categories": [Category.NARCOTICS, Category.BLACK_MARKET],
        "duration": 14,
    },
    # Medical events
    {
        "name": "Epidemic",
        "desc_template": "Epidemic spreads through {city} — medical supplies needed",
        "supply_mod": 0.5, "demand_mod": 2.0, "price_mod": 1.8,
        "categories": [Category.MEDICAL, Category.FOOD],
        "duration": 21,
    },
    {
        "name": "Vaccine Discovery",
        "desc_template": "New vaccine developed in {city} — medical prices drop",
        "supply_mod": 1.5, "demand_mod": 0.7, "price_mod": 0.7,
        "categories": [Category.MEDICAL],
        "duration": 14,
    },
    # Energy events
    {
        "name": "Oil Spill",
        "desc_template": "Oil spill near {city} — energy prices spike",
        "supply_mod": 0.3, "demand_mod": 1.5, "price_mod": 1.8,
        "categories": [Category.ENERGY],
        "duration": 10,
    },
    {
        "name": "Mining Discovery",
        "desc_template": "Rich mineral deposit found near {city}",
        "supply_mod": 1.8, "demand_mod": 1.0, "price_mod": 0.7,
        "categories": [Category.CONSTRUCTION, Category.ENERGY],
        "duration": 30,
    },
    # Luxury events
    {
        "name": "Fashion Week",
        "desc_template": "{city} hosts luxury fashion week — designer goods in demand",
        "supply_mod": 0.7, "demand_mod": 1.6, "price_mod": 1.4,
        "categories": [Category.LUXURY],
        "duration": 7,
    },
    {
        "name": "Antique Auction",
        "desc_template": "Major antique auction in {city} — rare items sought",
        "supply_mod": 0.6, "demand_mod": 1.5, "price_mod": 1.3,
        "categories": [Category.LUXURY],
        "duration": 3,
    },
]


@dataclass
class Economy:
    """Tracks global economy state and events."""
    active_events: Dict[int, List[MarketEvent]] = field(default_factory=dict)  # city_id -> events
    global_trend: float = 1.0  # 1.0 = normal, >1 = inflation, <1 = deflation
    trade_disruptions: List[str] = field(default_factory=list)

    def generate_weekly_events(self, cities: list, difficulty: float = 1.0):
        """Generate new market events for cities (called every 7 days)."""
        # Number of events based on world size
        num_events = max(3, len(cities) // 5)
        affected_cities = random.sample(cities, min(num_events, len(cities)))

        for city in affected_cities:
            template = random.choice(MARKET_EVENT_TEMPLATES)
            affected_products = self._pick_affected_products(template)

            event = MarketEvent(
                name=template["name"],
                description=template["desc_template"].format(city=city.name),
                affected_products=affected_products,
                affected_categories=template.get("categories", []),
                supply_mod=template["supply_mod"],
                demand_mod=template["demand_mod"],
                price_mod=template["price_mod"],
                duration_days=template.get("duration", 7),
                days_remaining=template.get("duration", 7),
            )

            if city.id not in self.active_events:
                self.active_events[city.id] = []
            self.active_events[city.id].append(event)

            # Add to city's active events list
            if event.description not in city.active_events:
                city.active_events.append(event.description)

        # Global trend shift
        self.global_trend += random.gauss(0, 0.05)
        self.global_trend = max(0.5, min(2.0, self.global_trend))

    def _pick_affected_products(self, template: dict) -> List[str]:
        """Pick specific products affected by an event."""
        cats = template.get("categories", [])
        if not cats:
            return []  # Affects all products

        products = [p.name for p in ALL_PRODUCTS if p.category in cats]
        if not products:
            return []
        return random.sample(products, min(3, len(products)))

    def apply_city_event_prices(self, city_id: int, city):
        """Apply event modifiers to city prices."""
        events = self.active_events.get(city_id, [])
        for event in events:
            for product in ALL_PRODUCTS:
                if not event.affected_products or product.name in event.affected_products:
                    if not event.affected_categories or product.category in event.affected_categories:
                        current = city.prices[product.name]
                        new_price = int(current * event.price_mod)
                        new_price = max(1, new_price)
                        city.prices[product.name] = new_price

    def tick_events(self):
        """Reduce event durations, remove expired events."""
        expired = []
        for city_id, events in self.active_events.items():
            for event in events:
                event.days_remaining -= 1
                if event.days_remaining <= 0:
                    expired.append((city_id, event))
            self.active_events[city_id] = [e for e in events if e.days_remaining > 0]

        for city_id, event in expired:
            if city_id in self.active_events:
                if not self.active_events[city_id]:
                    del self.active_events[city_id]

    def get_city_events(self, city_id: int) -> List[MarketEvent]:
        return self.active_events.get(city_id, [])

    def get_price_modifier(self, city_id: int, product_name: str) -> float:
        """Get combined price modifier from all active events."""
        events = self.active_events.get(city_id, [])
        modifier = self.global_trend
        for event in events:
            if not event.affected_products or product_name in event.affected_products:
                modifier *= event.price_mod
        return modifier


def calculate_buy_price(city, product_name: str, player_negotiation: int = 10, player_business: int = 10,
                         player_recent_purchases: int = 0) -> int:
    """Calculate the price player pays to buy a product."""
    base = city.prices.get(product_name, 100)
    # Tax
    tax = 1 + city.tax_rate
    # Negotiation discount
    discount = 1 - (player_negotiation / 500)
    # Business skill bonus
    business_mod = 1 - (player_business / 1000)
    # Anti-farming: each recent purchase in this city makes next one slightly more expensive
    farming_penalty = 1 + (player_recent_purchases * 0.02)

    price = int(base * tax * discount * business_mod * farming_penalty)
    return max(1, price)


def calculate_sell_price(city, product_name: str, player_negotiation: int = 10, player_business: int = 10,
                          player_recent_sales: int = 0) -> int:
    """Calculate the price player receives when selling a product."""
    base = city.prices.get(product_name, 100)
    # Tax on sales
    tax = 1 - (city.tax_rate * 0.5)
    # Negotiation markup
    markup = 1 + (player_negotiation / 400)
    # Business skill bonus
    business_mod = 1 + (player_business / 800)
    # Buy-sell spread (you always sell for less than buy)
    spread = 0.75
    # Anti-farming: each recent sale gives slightly worse price
    farming_penalty = 1 - (player_recent_sales * 0.01)
    farming_penalty = max(0.75, farming_penalty)

    price = int(base * tax * markup * business_mod * spread * farming_penalty)
    return max(1, price)


def get_market_availability(city, product_name: str) -> float:
    """Returns 0-1 indicating how available a product is in this city."""
    # Base availability
    base = 0.5 + random.random() * 0.5

    # Production bonus = more available
    bonus = city.production_bonuses.get(product_name, 1.0)
    if bonus < 0.7:
        base *= 1.3  # Produced here = more available

    # Events affect availability
    for event_name in city.active_events:
        if "shortage" in event_name.lower() or "fire" in event_name.lower():
            base *= 0.4
        elif "surplus" in event_name.lower() or "harvest" in event_name.lower():
            base *= 1.5

    return min(1.0, base)
