"""
Dynamic newspaper and news system -- lore-heavy, immersive articles.
Articles can directly affect item prices in cities.
"""
import random
import string
from typing import List, Dict, Tuple, Optional


class SafeFormatter(string.Formatter):
    """A formatter that ignores missing keys instead of raising KeyError."""
    def get_field(self, field_name, args, kwargs):
        try:
            return super().get_field(field_name, args, kwargs)
        except (KeyError, IndexError):
            return field_name, field_name


def _safe_format(template: str, **kwargs) -> str:
    """Format a string, ignoring missing placeholders."""
    fmt = SafeFormatter()
    return fmt.format(template, **kwargs)


# Lore-heavy headline templates with narrative depth
# Each template has: (headline_template, category, price_effect_type)
# price_effect_type: "surge" = prices go up, "drop" = prices go down, None = no effect
NEWS_TEMPLATES = [
    # Economy - trade and markets
    ("{product} shortage in {city} -- prices expected to surge", "economy", "surge"),
    ("{city} celebrates harvest festival -- {product} surplus drives prices down", "economy", "drop"),
    ("{city} port authority raises fuel prices by {pct}%", "economy", None),
    ("{product} warehouse fire in {city} -- supply chains disrupted for weeks", "economy", "surge"),
    ("New trade agreement boosts {product} demand across {region}", "economy", None),
    ("{city} imports record amount of {product} -- warehouses overflowing", "economy", "drop"),
    ("{product} exports from {city} hit all-time high -- merchants celebrate", "economy", None),
    ("{city} stock exchange reaches all-time high -- speculators rush in", "economy", None),
    ("{product} prices hit all-time low -- traders scramble to buy", "economy", "drop"),
    ("{city} announces free port status -- trade boom expected", "economy", None),
    ("Fuel crisis hits {city} -- rationing implemented across the district", "economy", None),
    ("{city} opens new trade route to {city2} -- journey shortened by days", "economy", None),

    # Crime - underworld events
    ("{faction} raids shipping lane near {city} -- cargo lost at sea", "crime", "surge"),
    ("Coast Guard crackdown in {city} -- smugglers on high alert", "crime", "surge"),
    ("{product} counterfeit ring busted in {city} -- {amount} in fake goods seized", "crime", None),
    ("{faction} offers bounties on rival smugglers -- blood price set", "crime", None),
    ("Pirates sighted near {city} -- shipping insurance rates soar", "crime", "surge"),
    ("Underground casino bust in {city} -- {amount} seized from back rooms", "crime", None),
    ("New smuggling route discovered through {city} -- word spreads fast", "crime", "drop"),
    ("{faction} and {faction2} clash in {city} streets -- bystanders flee", "crime", "surge"),
    ("Massive drug bust in {city} -- {amount} in narcotics seized by authorities", "crime", "surge"),
    ("Cargo ship sunk by unidentified attackers near {city}", "crime", "surge"),
    ("{faction} leader arrested in {city} -- power vacuum ensues", "crime", None),
    ("{product} ban proposed in {city} -- black market prices rise overnight", "crime", "surge"),

    # Politics - faction and government
    ("{faction} signs peace treaty with {city} authorities -- uneasy calm follows", "politics", "drop"),
    ("{city} governor declares state of emergency -- martial law threatened", "politics", "surge"),
    ("{city} bans all weapons -- citizens outraged, black market thrives", "politics", "surge"),
    ("{faction} threatens trade embargo on {city} -- merchants brace for impact", "politics", "surge"),
    ("{city} mayor found guilty of corruption -- sentenced to hard labor", "politics", None),
    ("New governor of {city} promises crackdown on smuggling", "politics", "surge"),

    # Disaster - world events
    ("{city} suffers earthquake -- infrastructure damaged, trade halted", "disaster", "surge"),
    ("Storm destroys {city} harbor -- repair costs mount into the millions", "disaster", "surge"),
    ("Floods ravage {city} farmlands -- food prices skyrocket across the region", "disaster", "surge"),
    ("Plague sweeps through {city} -- medical supplies in desperate shortage", "disaster", "surge"),
    ("Wildfire threatens {city} outskirts -- evacuation orders issued", "disaster", None),

    # Discovery - adventure and lore
    ("{product} discovered in ancient ruins near {city} -- archaeologists stunned", "discovery", "drop"),
    ("Legendary treasure reportedly found near {city} -- fortune seekers arrive", "discovery", None),
    ("Ancient map found in {city} library -- hints at hidden trade routes", "discovery", "drop"),
    ("Ghost ship spotted near {city} -- superstition spreads among dock workers", "discovery", None),
    ("{city} celebrates founding day with lavish festival", "discovery", None),
]


# Category -> product categories affected by price effects
CATEGORY_PRODUCT_MAP = {
    "economy": ["Food", "Agriculture", "Construction", "Industrial", "Technology", "Energy"],
    "crime": ["Black Market", "Narcotics", "Military"],
    "politics": ["Military", "Black Market", "Luxury"],
    "disaster": ["Food", "Agriculture", "Medical", "Construction"],
    "discovery": ["Luxury", "Technology", "Wildlife"],
}


def generate_newspaper(cities: list, player_day: int) -> Tuple[List[dict], List[dict]]:
    """
    Generate a newspaper with 5-7 lore-heavy articles.
    Returns: (articles, price_effects)
    price_effects is a list of dicts: {city_name, product_name, effect_type, magnitude}
    """
    articles = []
    price_effects = []
    num_articles = random.randint(5, 7)
    used_templates = set()

    for _ in range(num_articles):
        # Pick a unique template
        available = [(i, t) for i, t in enumerate(NEWS_TEMPLATES) if i not in used_templates]
        if not available:
            break
        idx, (template, category, effect_type) = random.choice(available)
        used_templates.add(idx)

        # Fill in template variables
        city = random.choice(cities)
        city2 = random.choice([c for c in cities if c.id != city.id])
        product = random.choice([
            "Coffee", "Electronics", "Steel", "Diamonds", "Rice", "Gold",
            "Cocaine", "Cotton", "Cloth", "Grain", "Cannabis",
            "Oil", "Copper", "Lithium", "Silk", "Painkillers",
            "Bandages", "Wood", "Bricks", "Nails",
        ])
        factions = [
            "Merchant Guild", "Buccaneers", "Black Serpents",
            "Iron Brotherhood", "Crimson Tide", "Night Owls",
            "Dock Rats", "Silent Syndicate",
        ]
        faction = random.choice(factions)
        faction2 = random.choice([f for f in factions if f != faction])

        headline = _safe_format(
            template,
            product=product, city=city.name, city2=city2.name,
            faction=faction, faction2=faction2, region=city.region,
            pct=random.randint(5, 30),
            amount=f"${random.randint(10000, 500000):,}",
        )

        # Generate body and impact
        body, impact = _generate_article_body(category, headline, city.name, faction, product)

        articles.append({
            "headline": headline,
            "body": body,
            "impact": impact,
            "category": category,
            "day": player_day,
            "affected_city": city.name,
            "affected_product": product,
            "effect_type": effect_type,
        })

        # Generate price effect if applicable
        if effect_type and random.random() < 0.6:  # 60% chance the headline actually affects prices
            magnitude = random.uniform(1.2, 1.6) if effect_type == "surge" else random.uniform(0.5, 0.8)
            price_effects.append({
                "city_name": city.name,
                "city_id": city.id,
                "product_name": product,
                "effect_type": effect_type,
                "magnitude": magnitude,
                "headline": headline,
            })

    return articles, price_effects


def _generate_article_body(category: str, headline: str, city: str = "", faction: str = "", product: str = "") -> tuple:
    """Generate article body and impact text with narrative depth."""
    if category == "economy":
        bodies = [_safe_format(b, city=city, product=product) for b in ECONOMY_BODIES]
        impacts = [
            "Market prices will fluctuate significantly -- watch for buying opportunities.",
            "Smart traders can profit by moving goods between affected cities.",
            "Supply chains disrupted -- prices in neighboring regions may spike.",
            "Economic ripple effects expected to last weeks. Long-term investors should take note.",
            "This could reshape trade routes across the entire region.",
        ]
    elif category == "crime":
        bodies = [_safe_format(b, city=city, faction=faction, product=product) for b in CRIME_BODIES]
        impacts = [
            "Increased patrols expected in the area -- avoid carrying illegal cargo.",
            "Other criminal groups may fill the power vacuum -- new alliances possible.",
            "Travel through the region may be dangerous -- consider armed escort.",
            "The underworld balance has shifted -- old allies may become new enemies.",
            "Local authorities are on high alert -- reduce heat before entering the city.",
        ]
    elif category == "politics":
        bodies = [_safe_format(b, city=city, faction=faction, product=product) for b in POLITICS_BODIES]
        impacts = [
            "Trade regulations may change in affected cities -- stay informed.",
            "Faction relationships will shift -- new opportunities for the connected.",
            "Political instability creates both danger and opportunity for traders.",
            "The new order favors some factions over others -- choose your allies wisely.",
            "Government crackdowns often follow political upheaval -- keep a low profile.",
        ]
    elif category == "disaster":
        bodies = [_safe_format(b, city=city, product=product) for b in DISASTER_BODIES]
        impacts = [
            "Supply chains disrupted -- prices for affected goods will surge.",
            "Rebuilding creates demand for construction materials and medical supplies.",
            "Travel through the area is inadvisable until roads are cleared.",
            "Refugees from the disaster zone may create demand in neighboring cities.",
            "Disaster relief shipments present both profit and humanitarian opportunities.",
        ]
    else:  # discovery
        bodies = [_safe_format(b, city=city, product=product, faction=faction) for b in DISCOVERY_BODIES]
        impacts = [
            "Those in the know stand to profit handsomely -- act before the crowds arrive.",
            "The discovery has attracted attention from powerful groups -- move fast or lose out.",
            "First movers will have a significant advantage in the coming days.",
            "Ancient sites often contain more than meets the eye -- bring supplies and friends.",
            "The discovery could change the economic landscape of the entire region.",
        ]

    return random.choice(bodies), random.choice(impacts)


# Lore-heavy body templates
ECONOMY_BODIES = [
    "Market analysts at the {city} Exchange predict turbulent days ahead as supply chains waver. Veteran traders recall the Great Shortage of '09, when {product} vanished from shelves for months. Those who stocked up early made fortunes. Those who didn't lost everything.",
    "The regional trade network is shifting. New routes bypass {city}, leaving merchants scrambling to find buyers. Sources inside the Merchant Guild say a secret meeting was held at the Old Warehouse on Crimson Dock.",
    "Economic experts weigh in: 'This isn't just a price fluctuation. This is the beginning of a new era in regional commerce. Those who understand the patterns will thrive.'",
    "Dock workers in {city} report unusual activity at Warehouse District 7. Shipping manifests show massive transfers of {product} under sealed government orders.",
    "The {city} Mercantile Board held an emergency session. Behind closed doors, the city's wealthiest families debated price controls on {product}.",
]

CRIME_BODIES = [
    "Witnesses report seeing armed individuals in the {city} docks at midnight. The {faction} are known to operate in the area.",
    "The investigation is ongoing. Captain Morales of the {city} Coast Guard has placed three ships on alert. 'We know who did this,' he told reporters.",
    "Former members of the {faction} describe a culture of fear and loyalty. 'You don't leave the organization. You either climb or you disappear.'",
    "The rival factions have been quiet since the incident -- too quiet, according to local authorities.",
    "A dockworker who witnessed the raid spoke anonymously: 'This was personal. Someone had a score to settle, and {city} was just the stage.'",
]

POLITICS_BODIES = [
    "Political analysts say this could reshape regional dynamics. The balance of power has been fragile for years.",
    "Public reaction has been mixed. In the {city} markets, traders expressed cautious optimism.",
    "The decision will take effect immediately, though enforcement remains questionable.",
    "Inside the {city} governor's palace, negotiations continued past midnight.",
    "The new policy has divided {city} into factions. Supporters wave banners while detractors gather at the harbor.",
]

DISASTER_BODIES = [
    "Emergency services are responding, but the scale of devastation has overwhelmed local resources.",
    "Survivors describe walls of water crashing through the streets, carrying away everything in their path.",
    "The full extent of the damage is still being assessed. Rebuilding could take months.",
    "Local fishermen were the first to raise the alarm. 'The sea turned black,' old Captain Haddad recounted.",
    "Government relief agencies have established emergency shelters. But supplies are running low.",
]

DISCOVERY_BODIES = [
    "Details are still emerging but excitement is building. The ruins date back to the Pre-Contact era.",
    "Experts are skeptical but intrigued. 'Extraordinary claims require extraordinary evidence.'",
    "Those who act quickly may benefit greatly. Already, merchants from across the region are arriving.",
    "Old-timers whisper that the site has been cursed since the ancient empire fell.",
    "The discovery has attracted attention from powerful groups across the region.",
]
