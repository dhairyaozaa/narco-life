"""
Terminal UI rendering engine: colors, box drawing, tables, progress bars, ASCII maps.
"""
import os
import re
import sys
import time
from typing import List, Dict, Optional, Tuple


def strip_ansi(text: str) -> str:
    """Remove ANSI escape codes from text for accurate length calculation."""
    return re.sub(r'\033\[[0-9;]*m', '', text)


# ─── ANSI Color Codes ───────────────────────────────────────────────

class C:
    """Color codes for terminal output."""
    RESET = "\033[0m"
    BOLD = "\033[1m"
    DIM = "\033[2m"
    ITALIC = "\033[3m"
    UNDERLINE = "\033[4m"
    BLINK = "\033[5m"
    INVERSE = "\033[7m"

    # Foreground
    BLACK = "\033[30m"
    RED = "\033[31m"
    GREEN = "\033[32m"
    YELLOW = "\033[33m"
    BLUE = "\033[34m"
    MAGENTA = "\033[35m"
    CYAN = "\033[36m"
    WHITE = "\033[37m"
    GRAY = "\033[90m"
    BRIGHT_RED = "\033[91m"
    BRIGHT_GREEN = "\033[92m"
    BRIGHT_YELLOW = "\033[93m"
    BRIGHT_BLUE = "\033[94m"
    BRIGHT_MAGENTA = "\033[95m"
    BRIGHT_CYAN = "\033[96m"
    BRIGHT_WHITE = "\033[97m"

    # Background
    BG_BLACK = "\033[40m"
    BG_RED = "\033[41m"
    BG_GREEN = "\033[42m"
    BG_YELLOW = "\033[43m"
    BG_BLUE = "\033[44m"
    BG_MAGENTA = "\033[45m"
    BG_CYAN = "\033[46m"
    BG_WHITE = "\033[47m"
    BG_GRAY = "\033[100m"
    BG_BRIGHT_RED = "\033[101m"
    BG_BRIGHT_GREEN = "\033[102m"
    BG_BRIGHT_YELLOW = "\033[103m"
    BG_BRIGHT_BLUE = "\033[104m"
    BG_BRIGHT_MAGENTA = "\033[105m"
    BG_BRIGHT_CYAN = "\033[106m"
    BG_BRIGHT_WHITE = "\033[107m"


# ─── Box Drawing Characters ─────────────────────────────────────────

class Box:
    """Unicode box drawing characters."""
    TL = "╔"
    TR = "╗"
    BL = "╚"
    BR = "╝"
    H = "═"
    V = "║"
    LT = "╠"
    RT = "╣"
    TT = "╦"
    BT = "╩"
    PLUS = "╬"
    # Single line
    tl = "┌"
    tr = "┐"
    bl = "└"
    br = "┘"
    h = "─"
    v = "│"
    lt = "├"
    rt = "┤"
    tt = "┬"
    bt = "┴"
    plus = "┼"
    # Heavy
    H2 = "━"
    V2 = "┃"
    # Blocks
    FULL = "█"
    THREE_Q = "▓"
    HALF = "▒"
    QUARTER = "░"
    # Arrows
    UP = "▲"
    DOWN = "▼"
    LEFT = "◄"
    RIGHT = "►"
    STAR = "★"
    DOT = "●"
    DIAMOND = "◆"
    HEART = "♥"
    # Misc
    BULLET = "•"
    ELLIPSIS = "…"


def clear_screen():
    """Clear the terminal screen."""
    os.system('cls' if os.name == 'nt' else 'clear')


def get_terminal_width() -> int:
    """Get terminal width."""
    try:
        return os.get_terminal_size().columns
    except:
        return 80


def get_terminal_height() -> int:
    """Get terminal height."""
    try:
        return os.get_terminal_size().lines
    except:
        return 24


# ─── Drawing Functions ──────────────────────────────────────────────

def draw_box_top(width: int, color: str = C.CYAN) -> str:
    return f"{color}{Box.TL}{Box.H * (width - 2)}{Box.TR}{C.RESET}"


def draw_box_bottom(width: int, color: str = C.CYAN) -> str:
    return f"{color}{Box.BL}{Box.H * (width - 2)}{Box.BR}{C.RESET}"


def draw_box_line(text: str, width: int, color: str = C.CYAN, align: str = "left") -> str:
    """Draw a box with text inside."""
    content_width = width - 4  # 2 for borders, 2 for padding
    # Strip ANSI codes for length calculation
    import re
    clean = re.sub(r'\033\[[0-9;]*m', '', text)
    text_len = len(clean)

    if align == "center":
        padding = max(0, content_width - text_len)
        left = padding // 2
        right = padding - left
        return f"{color}{Box.V}{C.RESET} {' ' * left}{text}{' ' * right} {color}{Box.V}{C.RESET}"
    elif align == "right":
        padding = max(0, content_width - text_len)
        return f"{color}{Box.V}{C.RESET} {' ' * padding}{text} {' ' * (content_width - text_len - padding)} {color}{Box.V}{C.RESET}"
    else:  # left
        padding = max(0, content_width - text_len)
        return f"{color}{Box.V}{C.RESET} {text}{' ' * padding} {color}{Box.V}{C.RESET}"


def draw_separator(width: int, color: str = C.CYAN) -> str:
    return f"{color}{Box.LT}{Box.H * (width - 2)}{Box.RT}{C.RESET}"


def draw_box(content_lines: List[str], width: int = 60, title: str = "", color: str = C.CYAN) -> List[str]:
    """Draw a complete box with optional title."""
    lines = []
    lines.append(draw_box_top(width, color))
    if title:
        title_text = f" {title} "
        lines.append(draw_box_line(f"{C.BOLD}{title_text}{C.RESET}", width, color, "center"))
        lines.append(draw_separator(width, color))
    for line in content_lines:
        lines.append(draw_box_line(line, width, color))
    lines.append(draw_box_bottom(width, color))
    return lines


def draw_progress_bar(value: float, max_val: float, width: int = 20,
                       filled_color: str = C.GREEN, empty_color: str = C.GRAY,
                       filled_char: str = Box.FULL, empty_char: str = Box.QUARTER) -> str:
    """Draw a progress bar."""
    ratio = max(0, min(1, value / max_val)) if max_val > 0 else 0
    filled = int(width * ratio)
    empty = width - filled
    return f"{filled_color}{filled_char * filled}{empty_color}{empty_char * empty}{C.RESET}"


def draw_health_bar(current: int, maximum: int, width: int = 15) -> str:
    """Draw a colored health bar (green->yellow->red)."""
    ratio = current / maximum if maximum > 0 else 0
    if ratio > 0.6:
        color = C.GREEN
    elif ratio > 0.3:
        color = C.YELLOW
    else:
        color = C.RED
    return draw_progress_bar(current, maximum, width, color)


def draw_heat_bar(heat: int, width: int = 15) -> str:
    """Draw the heat indicator bar."""
    ratio = heat / 100
    if ratio < 0.3:
        color = C.GREEN
    elif ratio < 0.6:
        color = C.YELLOW
    elif ratio < 0.8:
        color = C.RED
    else:
        color = f"{C.RED}{C.BOLD}"
    return draw_progress_bar(heat, 100, width, color)


def draw_table(headers: List[str], rows: List[List[str]], widths: List[int],
                header_color: str = C.CYAN, row_colors: List[str] = None) -> List[str]:
    """Draw an ASCII table."""
    lines = []

    # Header
    header_line = " "
    for i, h in enumerate(headers):
        w = widths[i] if i < len(widths) else 15
        header_line += f"{header_color}{C.BOLD}{h:<{w}}{C.RESET} "
    lines.append(header_line)

    # Separator
    sep = " "
    for w in widths:
        sep += f"{header_color}{Box.H * (w + 1)}{C.RESET}"
    lines.append(sep)

    # Rows
    for ri, row in enumerate(rows):
        color = C.WHITE
        if row_colors and ri < len(row_colors):
            color = row_colors[ri]
        elif ri % 2 == 0:
            color = C.BRIGHT_WHITE
        else:
            color = C.WHITE

        line = " "
        for i, cell in enumerate(row):
            w = widths[i] if i < len(widths) else 15
            # Strip ANSI for length
            import re
            clean = re.sub(r'\033\[[0-9;]*m', '', cell)
            padding = max(0, w - len(clean))
            line += f"{color}{cell}{' ' * padding}{C.RESET} "
        lines.append(line)

    return lines


def draw_ascii_map(cities: list, current_city_id: int, selected_id: int = -1,
                    width: int = 70, height: int = 20, player_pos: Tuple[int, int] = None) -> List[str]:
    """Draw an ASCII map of all cities."""
    # Create blank map
    grid = [[' ' for _ in range(width)] for _ in range(height)]

    # Find city bounds
    if not cities:
        return ["No cities to display"]

    min_x = min(c.map_x for c in cities)
    max_x = max(c.map_x for c in cities)
    min_y = min(c.map_y for c in cities)
    max_y = max(c.map_y for c in cities)

    # Map city positions to grid
    city_positions = {}
    for city in cities:
        gx = int((city.map_x - min_x) / max(1, max_x - min_x) * (width - 6)) + 2
        gy = int((city.map_y - min_y) / max(1, max_y - min_y) * (height - 4)) + 1
        gx = max(1, min(width - 2, gx))
        gy = max(0, min(height - 1, gy))
        city_positions[city.id] = (gx, gy)

    # Draw connections first
    drawn_connections = set()
    for city in cities:
        for other_id, days in city.connections.items():
            key = tuple(sorted([city.id, other_id]))
            if key in drawn_connections:
                continue
            drawn_connections.add(key)
            if city.id in city_positions and other_id in city_positions:
                x1, y1 = city_positions[city.id]
                x2, y2 = city_positions[other_id]
                # Simple line drawing
                _draw_line(grid, x1, y1, x2, y2, width, height, Box.DOT)

    # Draw cities
    for city in cities:
        if city.id not in city_positions:
            continue
        gx, gy = city_positions[city.id]

        # Choose symbol
        if city.id == current_city_id:
            symbol = f"{C.BRIGHT_GREEN}{C.BOLD}@{C.RESET}"
            label = f"{C.BRIGHT_GREEN}{C.BOLD}[{city.name}]{C.RESET}"
        elif city.id == selected_id:
            symbol = f"{C.BRIGHT_YELLOW}{C.BOLD}*{C.RESET}"
            label = f"{C.BRIGHT_YELLOW}{city.name}{C.RESET}"
        else:
            # Size based on population
            if city.population > 200000:
                symbol = f"{C.CYAN}O{C.RESET}"
            elif city.population > 50000:
                symbol = f"{C.BRIGHT_CYAN}o{C.RESET}"
            else:
                symbol = f"{C.GRAY}o{C.RESET}"
            label = f"{C.WHITE}{city.name}{C.RESET}"

        grid[gy][gx] = symbol
        # Store label mapping for later
        city_positions[city.id] = (gx, gy, label)

    # Convert grid to lines
    lines = []
    for row in grid:
        lines.append("".join(row))

    return lines


def _draw_line(grid, x1, y1, x2, y2, max_x, max_y, char):
    """Draw a simple line on the grid."""
    dx = abs(x2 - x1)
    dy = abs(y2 - y1)
    sx = 1 if x1 < x2 else -1
    sy = 1 if y1 < y2 else -1
    err = dx - dy
    x, y = x1, y1
    steps = 0
    while steps < 50:
        if 0 <= x < max_x and 0 <= y < max_y:
            if grid[y][x] == ' ':
                grid[y][x] = char
        if x == x2 and y == y2:
            break
        e2 = 2 * err
        if e2 > -dy:
            err -= dy
            x += sx
        if e2 < dx:
            err += dx
            y += sy
        steps += 1


def draw_city_info_panel(city, prices_dict: dict, selected_product: str = None,
                          width: int = 35) -> List[str]:
    """Draw city info panel showing goods and rates."""
    lines = []

    # City header
    lines.append(f"{C.BOLD}{C.CYAN}{city.name}{C.RESET}")
    lines.append(f"{C.GRAY}{city.backstory}{C.RESET}")
    lines.append(f"{C.WHITE}Region: {C.BRIGHT_CYAN}{city.region}{C.RESET}")
    lines.append(f"{C.WHITE}Economy: {C.YELLOW}{city.economy_type.value}{C.RESET}")
    lines.append("")

    # City stats
    pop_str = f"{city.population:,}"
    lines.append(f"  Population:  {C.BRIGHT_WHITE}{pop_str}{C.RESET}")
    wealth_bar = draw_progress_bar(city.wealth, 1.0, 10, C.GOLD if hasattr(C, 'GOLD') else C.YELLOW)
    lines.append(f"  Wealth:      {wealth_bar}")
    crime_bar = draw_progress_bar(city.crime_level, 1.0, 10, C.RED)
    lines.append(f"  Crime:       {crime_bar}")
    police_bar = draw_progress_bar(city.police_presence, 1.0, 10, C.BLUE)
    lines.append(f"  Police:      {police_bar}")
    lines.append(f"  Fuel:        {C.YELLOW}${city.fuel_price}{C.RESET}/unit")
    lines.append(f"  Tax Rate:    {C.WHITE}{int(city.tax_rate * 100)}%{C.RESET}")
    lines.append(f"  Port Size:   {'★' * city.port_size}{'☆' * (5 - city.port_size)}")
    lines.append("")

    # Goods and rates (the key feature!)
    lines.append(f"  {C.BOLD}{C.BRIGHT_YELLOW}MARKET RATES{C.RESET}")
    lines.append(f"  {C.GRAY}{'─' * (width - 4)}{C.RESET}")

    # Sort products by price
    sorted_products = sorted(prices_dict.items(), key=lambda x: x[1], reverse=True)

    for product_name, price in sorted_products:
        if product_name in prices_dict:
            # Determine if cheap/expensive
            from game.data import ALL_PRODUCTS
            base_price = 100
            for p in ALL_PRODUCTS:
                if p.name == product_name:
                    base_price = p.base_price
                    break

            ratio = price / base_price if base_price > 0 else 1

            if ratio < 0.6:
                indicator = f"{C.BRIGHT_GREEN}▼▼{C.RESET}"
                color = C.BRIGHT_GREEN
            elif ratio < 0.85:
                indicator = f"{C.GREEN}▼{C.RESET}"
                color = C.GREEN
            elif ratio > 1.4:
                indicator = f"{C.BRIGHT_RED}▲▲{C.RESET}"
                color = C.BRIGHT_RED
            elif ratio > 1.15:
                indicator = f"{C.RED}▲{C.RESET}"
                color = C.RED
            else:
                indicator = f"{C.GRAY}─{C.RESET}"
                color = C.WHITE

            # Highlight selected
            if selected_product == product_name:
                line = f"  {C.BG_YELLOW}{C.BLACK}{product_name:<20} ${price:>7,} {indicator} {C.RESET}"
            else:
                line = f"  {C.WHITE}{product_name:<20} {color}${price:>7,}{C.RESET} {indicator}"

            lines.append(line)

    return lines


def draw_sidebar(items: List[Tuple[str, str]], title: str = "MENU",
                  width: int = 25, selected: int = 0) -> List[str]:
    """Draw a sidebar menu."""
    lines = []
    lines.append(f"{C.BOLD}{C.CYAN}╔{'═' * (width - 2)}╗{C.RESET}")
    lines.append(f"{C.CYAN}║{C.RESET} {C.BOLD}{title:^{width - 4}}{C.RESET} {C.CYAN}║{C.RESET}")
    lines.append(f"{C.CYAN}╠{'═' * (width - 2)}╣{C.RESET}")

    for i, (key, label) in enumerate(items):
        if i == selected:
            lines.append(f"{C.CYAN}║{C.RESET} {C.BRIGHT_GREEN}{C.BOLD}▸ [{key}] {label}{C.RESET}{' ' * max(0, width - len(label) - len(key) - 7)} {C.CYAN}║{C.RESET}")
        else:
            lines.append(f"{C.CYAN}║{C.RESET}   [{key}] {C.WHITE}{label}{C.RESET}{' ' * max(0, width - len(label) - len(key) - 6)} {C.CYAN}║{C.RESET}")

    lines.append(f"{C.CYAN}╚{'═' * (width - 2)}╝{C.RESET}")
    return lines


def draw_status_bar(player, width: int = 70) -> List[str]:
    """Draw the top status bar showing player info."""
    lines = []
    fuel_bar = draw_health_bar(player.ship.fuel_capacity, player.ship.fuel_capacity, 10)
    hp_bar = draw_health_bar(player.ship.hp, player.ship.max_hp, 10)
    heat_bar = draw_heat_bar(player.heat, 10)

    lines.append(f"{'═' * width}")
    lines.append(f" {C.BOLD}{C.BRIGHT_WHITE}{player.name}{C.RESET} "
                  f"{C.GRAY}|{C.RESET} "
                  f"{C.BRIGHT_GREEN}${player.inventory.money:,}{C.RESET} "
                  f"{C.GRAY}|{C.RESET} "
                  f"Cargo: {C.CYAN}{player.inventory.total_cargo()}/{player.ship.cargo_capacity}{C.RESET} "
                  f"{C.GRAY}|{C.RESET} "
                  f"Fuel: {fuel_bar} "
                  f"{C.GRAY}|{C.RESET} "
                  f"Hull: {hp_bar} "
                  f"{C.GRAY}|{C.RESET} "
                  f"Heat: {heat_bar}")
    lines.append(f" Day {player.day} | Month {player.month} | Year {player.year} "
                  f"{C.GRAY}|{C.RESET} "
                  f"Wanted: {'★' * player.wanted_level}{'☆' * (5 - player.wanted_level)} "
                  f"{C.GRAY}|{C.RESET} "
                  f"Crew: {len(player.crew)}")
    lines.append(f"{'═' * width}")
    return lines


def draw_newspaper(articles: List[dict], width: int = 60) -> List[str]:
    """Draw a newspaper-style display."""
    lines = []
    lines.append(f"{C.BOLD}{C.BRIGHT_WHITE}{Box.H * width}{C.RESET}")
    lines.append(f"{C.BOLD}{C.BRIGHT_RED}{Box.H * ((width - 22) // 2)}{Box.STAR}{Box.H} THE NARCO LIFE TIMES {Box.H}{Box.STAR}{Box.H * ((width - 22) // 2)}{C.RESET}")
    lines.append(f"{C.BOLD}{C.BRIGHT_WHITE}{Box.H * width}{C.RESET}")
    lines.append(f"{C.GRAY}{'Day ' + str(articles[0].get('day', '?')) if articles else 'Edition unknown':^{width}}{C.RESET}")
    lines.append(f"{C.GRAY}{'─' * width}{C.RESET}")
    lines.append("")

    for article in articles[:8]:
        headline = article.get("headline", "Breaking News")
        body = article.get("body", "")
        impact = article.get("impact", "")

        lines.append(f"  {C.BOLD}{C.BRIGHT_YELLOW}{headline}{C.RESET}")
        if body:
            lines.append(f"  {C.WHITE}{body}{C.RESET}")
        if impact:
            lines.append(f"  {C.DIM}{C.ITALIC}{impact}{C.RESET}")
        lines.append(f"  {C.GRAY}{'─' * (width - 4)}{C.RESET}")
        lines.append("")

    lines.append(f"{C.BOLD}{C.BRIGHT_WHITE}{Box.H * width}{C.RESET}")
    return lines


def draw_combat_scene(player_hp: int, player_max_hp: int, enemies: List[dict],
                       combat_log: List[str], player_weapon: str = "Fists") -> List[str]:
    """Draw the combat scene."""
    width = 60
    lines = []

    lines.append(f"{C.RED}{C.BOLD}╔{'═' * (width - 2)}╗{C.RESET}")
    lines.append(f"{C.RED}{C.BOLD}║{'COMBAT':^{width - 2}}║{C.RESET}")
    lines.append(f"{C.RED}{C.BOLD}╠{'═' * (width - 2)}╣{C.RESET}")

    # Player info
    hp_bar = draw_health_bar(player_hp, player_max_hp, 20)
    lines.append(f"{C.RED}{C.BOLD}║{C.RESET} {C.BRIGHT_WHITE}You:{C.RESET} {hp_bar} {C.WHITE}{player_hp}/{player_max_hp} HP{C.RESET}{' ' * max(0, width - 50)}{C.RED}{C.BOLD}║{C.RESET}")
    lines.append(f"{C.RED}{C.BOLD}║{C.RESET} {C.GRAY}Weapon: {C.BRIGHT_CYAN}{player_weapon}{C.RESET}{' ' * max(0, width - len(player_weapon) - 12)}{C.RED}{C.BOLD}║{C.RESET}")
    lines.append(f"{C.RED}{C.BOLD}╠{'─' * (width - 2)}╣{C.RESET}")

    # Enemies
    lines.append(f"{C.RED}{C.BOLD}║{C.RESET} {C.RED}{C.BOLD}ENEMIES:{C.RESET}{' ' * (width - 12)}{C.RED}{C.BOLD}║{C.RESET}")
    for i, enemy in enumerate(enemies):
        name = enemy.get("name", "Unknown")
        hp = enemy.get("hp", 0)
        max_hp = enemy.get("max_hp", 100)
        hp_bar = draw_health_bar(hp, max_hp, 15)
        alive = f"{C.BRIGHT_RED}●{C.RESET}" if hp > 0 else f"{C.DIM}○{C.RESET}"
        status = f"{hp_bar} {hp}/{max_hp}" if hp > 0 else f"{C.DIM}DEAD{C.RESET}"
        lines.append(f"{C.RED}{C.BOLD}║{C.RESET} {alive} {name:<20} {status}{' ' * max(0, width - len(name) - 25)}{C.RED}{C.BOLD}║{C.RESET}")

    lines.append(f"{C.RED}{C.BOLD}╠{'─' * (width - 2)}╣{C.RESET}")

    # Combat log (last 5 entries)
    lines.append(f"{C.RED}{C.BOLD}║{C.RESET} {C.GRAY}BATTLE LOG:{C.RESET}{' ' * (width - 15)}{C.RED}{C.BOLD}║{C.RESET}")
    for log_entry in combat_log[-5:]:
        # Truncate if too long
        entry = log_entry[:width - 6]
        lines.append(f"{C.RED}{C.BOLD}║{C.RESET} {C.WHITE}{entry}{C.RESET}{' ' * max(0, width - len(entry) - 5)}{C.RED}{C.BOLD}║{C.RESET}")

    lines.append(f"{C.RED}{C.BOLD}╠{'═' * (width - 2)}╣{C.RESET}")

    # Actions
    actions = [
        "[1] Attack", "[2] Defend", "[3] Use Item", "[4] Flee"
    ]
    action_line = f"{C.RED}{C.BOLD}║{C.RESET} "
    for a in actions:
        action_line += f"{C.BRIGHT_YELLOW}{a}{C.RESET}  "
    action_line += f"{' ' * max(0, width - len(action_line) - 3)}{C.RED}{C.BOLD}║{C.RESET}"
    lines.append(action_line)

    lines.append(f"{C.RED}{C.BOLD}╚{'═' * (width - 2)}╝{C.RESET}")
    return lines


def prompt_input(message: str = "> ", color: str = C.BRIGHT_YELLOW) -> str:
    """Get input from user with colored prompt."""
    try:
        return input(f"\n{color}{message}{C.RESET}").strip()
    except (EOFError, KeyboardInterrupt):
        return "quit"


def prompt_choice(options: List[str], message: str = "Choice", allow_empty: bool = False) -> int:
    """Get a numeric choice from user."""
    for i, opt in enumerate(options, 1):
        print(f"  {C.BRIGHT_YELLOW}{i}{C.RESET}. {opt}")

    while True:
        try:
            choice = prompt_input(f"{message} [1-{len(options)}]: ")
            if not choice and allow_empty:
                return -1
            idx = int(choice) - 1
            if 0 <= idx < len(options):
                return idx
        except (ValueError, EOFError):
            pass
        print(f"  {C.RED}Invalid choice. Try again.{C.RESET}")


def prompt_yes_no(message: str = "Continue?") -> bool:
    """Get yes/no confirmation."""
    choice = prompt_input(f"{message} [Y/n]: ").lower()
    return choice in ("y", "yes", "")


def wait_for_key(message: str = "Press Enter to continue..."):
    """Wait for user to press Enter."""
    try:
        input(f"\n{C.DIM}{message}{C.RESET}")
    except (EOFError, KeyboardInterrupt):
        pass
