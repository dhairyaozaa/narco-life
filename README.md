# NarcoLife

**A terminal-based trading RPG set in the criminal underworld.**

Every bullet costs a fortune. Every deal could be your last.

---

## About

NarcoLife is a text-based trading and strategy game where you navigate a procedurally generated world of cities, buying and selling goods — both legal and illegal — while managing your crew, ship, finances, and heat level. Built entirely in Python with a rich terminal UI featuring ANSI colors, box-drawing characters, and ASCII art.

## Features

### Trading & Economy
- **Dynamic Pricing** — Prices shift based on supply, demand, and random events across 15+ cities
- **Legal & Illegal Markets** — Trade in everyday goods or risk it all on the Black Market
- **Market Intelligence** — Check price comparisons across all cities before you travel
- **Route Planner** — Find the most profitable multi-city trading routes
- **Newspaper** — Read daily headlines that hint at upcoming price changes

### Character & Progression
- **Character Creation** — Choose a background, allocate stats (Trade, Travel, Attack, Defense), and select perks
- **Skill System** — Improve skills through use: Negotiation, Combat, Smuggling, Navigation, and more
- **5 Backgrounds** — Ex-Military, Street Rat, Corporate Fugitive, Cartel Heir, Freedom Runner
- **10+ Perks** — Teflon, Ghost Protocol, Silver Tongue, and more

### Combat & Encounters
- **Turn-based Combat** — Fight pirates, bounty hunters, and military with a tactical combat system
- **Weapon Shop** — Buy pistols (Cheap 9mm, 9mm Pistol, Desert Eagle) and gear up
- **Ammo Depot** — Ammunition is scarce and expensive — choose your fights wisely
- **Crew Management** — Hire crew members with unique skills, traits, and morale

### World & Exploration
- **Procedurally Generated World** — 15+ cities across multiple regions with unique economies
- **ASCII World Map** — Navigate the world map with visual city markers
- **Travel Animations** — Watch your ship sail across the ocean
- **Travel Events** — Random encounters during travel: pirates, storms, smugglers, and more

### Crime & Heat
- **Heat System** — Committing crimes raises your Heat; high heat means more inspections and bounty hunters
- **Police QTEs** — Quick-time events when dealing illegal goods: bribe, run, or fight your way out
- **Faction System** — Build relationships with criminal organizations
- **Bounty System** — Accumulate bounties that attract increasingly dangerous enemies

### Banking & Storage
- **Bank** — Deposit, withdraw, invest, or take loans with rising interest rates
- **Warehouses** — Store goods across cities for later retrieval
- **Loan System** — Borrow money but watch out — debt over $8,000 means game over

### UI & Polish
- **Rich Terminal UI** — ANSI colors, box-drawing, progress bars, and ASCII art throughout
- **Multiple Save Slots** — Save and load your game progress
- **Status Bar** — Always see your money, cargo, heat, and health at a glance
- **Market Filters & Sort** — Filter by category, sort by price or profit margin, search by name

## Getting Started

### Requirements
- Python 3.8+
- Windows 10+ (for ANSI support) or Linux/macOS

### Running the Game

```bash
python main.py
```

### Running Tests

```bash
python -m pytest tests/test_all_features.py -v
```

## Controls

| Key | Action |
|-----|--------|
| `1-9` | Select menu options |
| `B#` | Buy item # |
| `S#` | Sell item # |
| `Q` | Go back / Quit |
| `Enter` | Confirm / Continue |
| `I` | Inventory |
| `F` | Filter |
| `T` | Search |
| `V` | Save Game |
| `L` | Load Game |

## Game Tips

- 📰 **Read the newspaper** — Headlines hint at which cities have cheap or expensive goods
- 🏦 **Use the bank wisely** — Take loans to bootstrap, but repay before debt hits $8,000
- 🔫 **Ammo is expensive** — Every bullet costs a fortune; avoid unnecessary fights
- 🏴 **Black Market = High Risk** — Illegal goods raise your Heat; carry them at your own peril
- 📦 **Build warehouses** — Store goods in key cities for arbitrage opportunities
- 👥 **Hire good crew** — Crew members improve your combat, negotiation, and travel capabilities
- 🗺️ **Plan your routes** — Use the Route Planner to maximize profit per fuel spent

## Project Structure

```
narcolife/
├── main.py              # Entry point
├── game/
│   ├── __init__.py      # Package init
│   ├── game.py          # Main game loop & screens
│   ├── player.py        # Player state, inventory, skills
│   ├── world.py         # World map generation
│   ├── economy.py       # Pricing & market dynamics
│   ├── combat.py        # Combat system, weapons, enemies
│   ├── qte.py           # Quick-time events & smuggler NPCs
│   ├── events.py        # Travel events
│   ├── news.py          # Newspaper generation
│   ├── crime.py         # Heat system, factions, crimes
│   ├── bank.py          # Banking & warehouse systems
│   ├── data.py          # Game data (products, items, etc.)
│   ├── character_creator.py  # Character creation system
│   ├── save_load.py     # Save/load functionality
│   └── ui.py            # Terminal UI helpers
├── tests/
│   └── test_all_features.py  # Comprehensive test suite (25 tests)
└── saves/               # Save game files
```

## License

This project is for educational and entertainment purposes.
