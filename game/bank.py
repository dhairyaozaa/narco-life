"""
Bank, warehouse, and storage systems.
"""
from dataclasses import dataclass, field
from typing import Dict, List, Optional
import random


@dataclass
class BankAccount:
    """Player's bank account."""
    balance: int = 0
    debt: int = 0
    interest_rate: float = 0.05  # 5% per month
    savings_rate: float = 0.02   # 2% per month
    investments: Dict[str, int] = field(default_factory=dict)  # name -> amount invested
    insurance_active: bool = False
    insurance_cost: int = 500

    def deposit(self, amount: int) -> bool:
        """Deposit money. Returns False if insufficient funds."""
        if amount <= 0:
            return False
        self.balance += amount
        return True

    def withdraw(self, amount: int) -> bool:
        """Withdraw money. Returns False if insufficient funds."""
        if amount <= 0 or amount > self.balance:
            return False
        self.balance -= amount
        return True

    def take_loan(self, amount: int) -> bool:
        """Take a loan. Max loan $10,000. Interest rate rises with total debt."""
        if amount <= 0:
            return False
        # Cap total debt at $10,000
        max_loan = 10000
        if self.debt + amount > max_loan:
            amount = max(0, max_loan - self.debt)
            if amount <= 0:
                return False
        self.debt += amount
        self.balance += amount
        # Scaling interest: base 5%, +1.5% per $1000 of total debt
        self.interest_rate = 0.05 + (self.debt / 1000) * 0.015
        return True

    def repay_loan(self, amount: int) -> bool:
        """Repay part of the loan."""
        if amount <= 0:
            return False
        actual = min(amount, self.debt, self.balance)
        self.debt -= actual
        self.balance -= actual
        return actual > 0

    def invest(self, name: str, amount: int) -> bool:
        """Invest money in a fund."""
        if amount <= 0 or amount > self.balance:
            return False
        self.balance -= amount
        self.investments[name] = self.investments.get(name, 0) + amount
        return True

    def apply_periodic_interest(self):
        """Apply small interest charge every 3-4 days. Major penalties handled in player.advance_day()."""
        if self.debt > 0:
            # Small base interest (1-2% per period) - actual 10-20% penalty handled in player.advance_day()
            period_rate = self.interest_rate * 0.02
            interest = max(1, int(self.debt * period_rate))
            self.debt += interest
            # Recalculate rising interest rate
            self.interest_rate = 0.05 + (self.debt / 1000) * 0.015
            return interest
        return 0

    def monthly_interest(self):
        """Apply monthly interest charges, savings, and investment returns."""
        if self.debt > 0:
            interest = int(self.debt * self.interest_rate)
            self.debt += interest
            # Recalculate rising interest rate
            self.interest_rate = 0.05 + (self.debt / 1000) * 0.015

        if self.balance > 0:
            savings = int(self.balance * self.savings_rate)
            self.balance += savings

        for name in list(self.investments.keys()):
            returns = random.uniform(-0.1, 0.15)
            self.investments[name] = int(self.investments[name] * (1 + returns))


@dataclass
class Warehouse:
    """A warehouse in a city for storing goods."""
    city_id: int
    city_name: str
    capacity: int = 50
    goods: Dict[str, int] = field(default_factory=dict)
    guards: int = 0
    security_level: int = 1  # 1-5
    monthly_cost: int = 100

    @property
    def used_capacity(self) -> int:
        return sum(self.goods.values())

    def store(self, product_name: str, quantity: int) -> int:
        """Store goods. Returns amount actually stored."""
        space = self.capacity - self.used_capacity
        stored = min(quantity, space)
        if stored > 0:
            self.goods[product_name] = self.goods.get(product_name, 0) + stored
        return stored

    def retrieve(self, product_name: str, quantity: int) -> int:
        """Retrieve goods. Returns amount actually retrieved."""
        available = self.goods.get(product_name, 0)
        retrieved = min(quantity, available)
        if retrieved > 0:
            self.goods[product_name] -= retrieved
            if self.goods[product_name] <= 0:
                del self.goods[product_name]
        return retrieved

    def upgrade_capacity(self, cost: int) -> bool:
        """Upgrade warehouse capacity."""
        self.capacity += 25
        self.security_level = min(5, self.security_level + 1)
        return True

    def hire_guards(self) -> int:
        """Hire a guard. Returns cost."""
        if self.guards >= 5:
            return 0
        self.guards += 1
        self.security_level = min(5, self.security_level + 1)
        return 200 + self.guards * 50

    def check_theft(self) -> Dict[str, int]:
        """Check if any goods were stolen (returns stolen items)."""
        theft_chance = max(0, 20 - self.security_level * 3 - self.guards * 5)
        stolen = {}
        if random.random() * 100 < theft_chance:
            # Steal a random item
            if self.goods:
                item = random.choice(list(self.goods.keys()))
                qty = random.randint(1, min(3, self.goods[item]))
                stolen[item] = qty
                self.goods[item] -= qty
                if self.goods[item] <= 0:
                    del self.goods[item]
        return stolen


@dataclass
class Investment:
    """An investment option available at the bank."""
    name: str
    description: str
    min_investment: int
    risk_level: str  # "low", "medium", "high"
    expected_return: float  # per month
    volatility: float  # how much the return varies


INVESTMENT_OPTIONS = [
    Investment(
        name="Government Bonds",
        description="Safe government-backed securities",
        min_investment=1000,
        risk_level="low",
        expected_return=0.02,
        volatility=0.005,
    ),
    Investment(
        name="Trade Route Fund",
        description="Invest in established trade routes",
        min_investment=2000,
        risk_level="low",
        expected_return=0.03,
        volatility=0.01,
    ),
    Investment(
        name="Shipping Company",
        description="Invest in a shipping company",
        min_investment=5000,
        risk_level="medium",
        expected_return=0.05,
        volatility=0.03,
    ),
    Investment(
        name="Mining Venture",
        description="High-risk mining operation",
        min_investment=3000,
        risk_level="medium",
        expected_return=0.06,
        volatility=0.05,
    ),
    Investment(
        name="Tech Startup",
        description="Invest in an emerging tech company",
        min_investment=4000,
        risk_level="high",
        expected_return=0.10,
        volatility=0.08,
    ),
    Investment(
        name="Smuggling Ring",
        description="Invest in underground operations (illegal!)",
        min_investment=2000,
        risk_level="high",
        expected_return=0.15,
        volatility=0.12,
    ),
]


@dataclass
class BankingSystem:
    """Complete banking and storage system."""
    bank: BankAccount = field(default_factory=BankAccount)
    warehouses: Dict[int, Warehouse] = field(default_factory=dict)  # city_id -> Warehouse
    investments: Dict[str, int] = field(default_factory=dict)  # investment_name -> amount invested

    def buy_warehouse(self, city_id: int, city_name: str) -> int:
        """Buy a warehouse in a city. Returns cost."""
        if city_id in self.warehouses:
            return 0
        cost = 3000 + random.randint(0, 2000)
        if self.bank.balance >= cost:
            self.bank.balance -= cost
            self.warehouses[city_id] = Warehouse(city_id=city_id, city_name=city_name)
            return cost
        return -1  # Can't afford

    def get_warehouse(self, city_id: int) -> Optional[Warehouse]:
        return self.warehouses.get(city_id)

    def monthly_maintenance(self):
        """Apply monthly costs to all warehouses."""
        for wh in self.warehouses.values():
            wh.monthly_cost = 100 + wh.capacity // 10 + wh.guards * 50
            self.bank.balance -= wh.monthly_cost
            # Check for theft
            wh.check_theft()
