"""
All game data definitions: products, categories, city names, factions, events, etc.
"""
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Tuple
import random


# ─── Product Categories ─────────────────────────────────────────────

class Category(Enum):
    FOOD = "Food"
    AGRICULTURE = "Agriculture"
    CONSTRUCTION = "Construction"
    INDUSTRIAL = "Industrial"
    TECHNOLOGY = "Technology"
    LUXURY = "Luxury"
    MEDICAL = "Medical"
    MILITARY = "Military"
    BLACK_MARKET = "Black Market"
    NARCOTICS = "Narcotics"
    WILDLIFE = "Wildlife"
    ENERGY = "Energy"


@dataclass
class ProductDef:
    name: str
    category: Category
    base_price: int
    weight: float       # kg per unit
    volume: float       # m³ per unit
    legal: bool = True
    volatility: float = 0.3   # 0-1, how much price swings
    rarity: float = 0.5       # 0-1, how rare (affects availability)


# ─── All Products ───────────────────────────────────────────────────

ALL_PRODUCTS: List[ProductDef] = []

def _add(name, cat, price, weight=1.0, volume=0.5, legal=True, vol=0.3, rarity=0.5):
    ALL_PRODUCTS.append(ProductDef(name, cat, price, weight, volume, legal, vol, rarity))

# Food
_add("Rice", Category.FOOD, 12, 0.5, 0.3, vol=0.1, rarity=0.2)
_add("Wheat", Category.FOOD, 10, 0.5, 0.3, vol=0.1, rarity=0.2)
_add("Corn", Category.FOOD, 11, 0.5, 0.3, vol=0.1, rarity=0.2)
_add("Grain", Category.FOOD, 8, 0.5, 0.4, vol=0.08, rarity=0.1)
_add("Barley", Category.FOOD, 9, 0.4, 0.3, vol=0.08, rarity=0.1)
_add("Oats", Category.FOOD, 7, 0.4, 0.3, vol=0.08, rarity=0.1)
_add("Beans", Category.FOOD, 14, 0.5, 0.3, vol=0.15, rarity=0.2)
_add("Salt", Category.FOOD, 8, 0.3, 0.2, vol=0.05, rarity=0.1)
_add("Sugar", Category.FOOD, 18, 0.4, 0.2, vol=0.15, rarity=0.2)
_add("Coffee", Category.FOOD, 45, 0.4, 0.3, vol=0.4, rarity=0.4)
_add("Tea", Category.FOOD, 30, 0.3, 0.2, vol=0.25, rarity=0.3)
_add("Chocolate", Category.FOOD, 55, 0.3, 0.3, vol=0.35, rarity=0.4)
_add("Honey", Category.FOOD, 40, 0.5, 0.3, vol=0.2, rarity=0.35)
_add("Cheese", Category.FOOD, 35, 0.8, 0.4, vol=0.25, rarity=0.3)
_add("Milk", Category.FOOD, 8, 1.0, 0.5, vol=0.1, rarity=0.15)
_add("Eggs", Category.FOOD, 15, 0.3, 0.4, vol=0.15, rarity=0.15)
_add("Fish", Category.FOOD, 22, 1.2, 0.5, vol=0.3, rarity=0.25)
_add("Shrimp", Category.FOOD, 48, 0.8, 0.4, vol=0.4, rarity=0.35)
_add("Beef", Category.FOOD, 38, 1.5, 0.6, vol=0.2, rarity=0.3)
_add("Pork", Category.FOOD, 30, 1.3, 0.5, vol=0.2, rarity=0.25)
_add("Chicken", Category.FOOD, 20, 1.0, 0.4, vol=0.15, rarity=0.2)
_add("Flour", Category.FOOD, 10, 0.5, 0.3, vol=0.1, rarity=0.15)
_add("Cooking Oil", Category.FOOD, 25, 0.8, 0.4, vol=0.15, rarity=0.2)
_add("Wine", Category.FOOD, 65, 1.2, 0.5, vol=0.35, rarity=0.4)
_add("Beer", Category.FOOD, 20, 1.0, 0.5, vol=0.2, rarity=0.2)
_add("Whiskey", Category.FOOD, 90, 1.0, 0.5, vol=0.4, rarity=0.45)
_add("Rum", Category.FOOD, 55, 1.0, 0.5, vol=0.3, rarity=0.35)
_add("Vodka", Category.FOOD, 50, 1.0, 0.5, vol=0.3, rarity=0.3)

# Agriculture
_add("Cloth", Category.AGRICULTURE, 6, 0.2, 0.5, vol=0.08, rarity=0.1)
_add("Linen", Category.AGRICULTURE, 8, 0.2, 0.4, vol=0.1, rarity=0.12)
_add("Jute", Category.AGRICULTURE, 5, 0.3, 0.6, vol=0.06, rarity=0.1)
_add("Cotton", Category.AGRICULTURE, 15, 0.3, 0.8, vol=0.2, rarity=0.2)
_add("Tobacco", Category.AGRICULTURE, 35, 0.2, 0.3, vol=0.3, rarity=0.3)
_add("Rubber", Category.AGRICULTURE, 28, 0.6, 0.5, vol=0.2, rarity=0.25)
_add("Wood", Category.AGRICULTURE, 20, 5.0, 2.0, vol=0.1, rarity=0.15)
_add("Bamboo", Category.AGRICULTURE, 12, 2.0, 1.5, vol=0.1, rarity=0.2)
_add("Leather", Category.AGRICULTURE, 45, 0.8, 0.4, vol=0.25, rarity=0.3)
_add("Wool", Category.AGRICULTURE, 22, 0.4, 0.8, vol=0.15, rarity=0.2)
_add("Animal Feed", Category.AGRICULTURE, 8, 1.0, 0.6, vol=0.1, rarity=0.1)
_add("Seeds", Category.AGRICULTURE, 15, 0.1, 0.1, vol=0.2, rarity=0.2)
_add("Fertilizer", Category.AGRICULTURE, 18, 1.5, 0.8, vol=0.15, rarity=0.15)

# Construction
_add("Nails", Category.CONSTRUCTION, 4, 0.3, 0.1, vol=0.05, rarity=0.08)
_add("Rope", Category.CONSTRUCTION, 6, 0.4, 0.3, vol=0.06, rarity=0.08)
_add("Sand", Category.CONSTRUCTION, 3, 5.0, 2.0, vol=0.03, rarity=0.05)
_add("Steel", Category.CONSTRUCTION, 42, 8.0, 1.0, vol=0.2, rarity=0.25)
_add("Iron Ore", Category.CONSTRUCTION, 25, 10.0, 1.5, vol=0.1, rarity=0.15)
_add("Copper", Category.CONSTRUCTION, 55, 7.0, 0.8, vol=0.25, rarity=0.3)
_add("Aluminium", Category.CONSTRUCTION, 38, 3.0, 0.8, vol=0.2, rarity=0.25)
_add("Cement", Category.CONSTRUCTION, 15, 8.0, 1.0, vol=0.05, rarity=0.1)
_add("Glass", Category.CONSTRUCTION, 30, 2.0, 0.8, vol=0.3, rarity=0.2)
_add("Bricks", Category.CONSTRUCTION, 12, 10.0, 2.0, vol=0.05, rarity=0.1)
_add("Concrete", Category.CONSTRUCTION, 10, 12.0, 2.0, vol=0.05, rarity=0.1)
_add("Lumber", Category.CONSTRUCTION, 22, 4.0, 3.0, vol=0.1, rarity=0.15)
_add("Stone", Category.CONSTRUCTION, 18, 15.0, 3.0, vol=0.05, rarity=0.1)
_add("Marble", Category.CONSTRUCTION, 85, 10.0, 1.5, vol=0.4, rarity=0.45)
_add("Granite", Category.CONSTRUCTION, 55, 12.0, 2.0, vol=0.3, rarity=0.35)

# Industrial
_add("Soap", Category.INDUSTRIAL, 5, 0.2, 0.15, vol=0.05, rarity=0.08)
_add("Paper", Category.INDUSTRIAL, 4, 0.1, 0.2, vol=0.05, rarity=0.08)
_add("Tape", Category.INDUSTRIAL, 3, 0.1, 0.1, vol=0.06, rarity=0.07)
_add("Wire", Category.INDUSTRIAL, 8, 0.3, 0.2, vol=0.08, rarity=0.1)
_add("Plastic", Category.INDUSTRIAL, 20, 0.5, 0.5, vol=0.15, rarity=0.15)
_add("Microchips", Category.INDUSTRIAL, 120, 0.05, 0.01, vol=0.5, rarity=0.5)
_add("Circuit Boards", Category.INDUSTRIAL, 180, 0.1, 0.02, vol=0.45, rarity=0.5)
_add("Lithium Batteries", Category.INDUSTRIAL, 95, 0.8, 0.3, vol=0.4, rarity=0.45)
_add("Electric Motors", Category.INDUSTRIAL, 150, 3.0, 0.8, vol=0.35, rarity=0.4)
_add("Engines", Category.INDUSTRIAL, 450, 20.0, 3.0, vol=0.3, rarity=0.5)
_add("Generators", Category.INDUSTRIAL, 380, 15.0, 2.5, vol=0.25, rarity=0.45)
_add("Solar Panels", Category.INDUSTRIAL, 280, 5.0, 2.0, vol=0.3, rarity=0.4)
_add("Machinery", Category.INDUSTRIAL, 320, 25.0, 4.0, vol=0.2, rarity=0.4)
_add("Industrial Chemicals", Category.INDUSTRIAL, 65, 2.0, 0.5, vol=0.3, rarity=0.3)
_add("Motors", Category.INDUSTRIAL, 110, 4.0, 1.0, vol=0.3, rarity=0.35)
_add("Bearings", Category.INDUSTRIAL, 45, 0.5, 0.2, vol=0.2, rarity=0.2)
_add("Pipes", Category.INDUSTRIAL, 28, 5.0, 2.0, vol=0.1, rarity=0.15)

# Technology
_add("Phones", Category.TECHNOLOGY, 350, 0.2, 0.05, vol=0.4, rarity=0.45)
_add("Laptops", Category.TECHNOLOGY, 650, 1.5, 0.3, vol=0.4, rarity=0.5)
_add("Gaming PCs", Category.TECHNOLOGY, 900, 5.0, 0.5, vol=0.35, rarity=0.55)
_add("Servers", Category.TECHNOLOGY, 1200, 10.0, 1.0, vol=0.3, rarity=0.55)
_add("GPUs", Category.TECHNOLOGY, 500, 0.5, 0.1, vol=0.6, rarity=0.6)
_add("CPUs", Category.TECHNOLOGY, 280, 0.1, 0.02, vol=0.5, rarity=0.5)
_add("RAM", Category.TECHNOLOGY, 85, 0.05, 0.01, vol=0.45, rarity=0.4)
_add("Storage Drives", Category.TECHNOLOGY, 75, 0.2, 0.05, vol=0.35, rarity=0.35)
_add("Networking Equipment", Category.TECHNOLOGY, 120, 1.0, 0.3, vol=0.3, rarity=0.35)
_add("Drones", Category.TECHNOLOGY, 450, 2.0, 0.5, vol=0.45, rarity=0.55)
_add("Robots", Category.TECHNOLOGY, 1800, 15.0, 2.0, vol=0.35, rarity=0.65)
_add("Satellites", Category.TECHNOLOGY, 5000, 50.0, 10.0, vol=0.2, rarity=0.8)

# Luxury
_add("Diamonds", Category.LUXURY, 4500, 0.01, 0.01, vol=0.3, rarity=0.85)
_add("Gold", Category.LUXURY, 2200, 1.0, 0.05, vol=0.25, rarity=0.7)
_add("Silver", Category.LUXURY, 350, 1.0, 0.1, vol=0.2, rarity=0.5)
_add("Emeralds", Category.LUXURY, 3800, 0.01, 0.01, vol=0.35, rarity=0.8)
_add("Rubies", Category.LUXURY, 5200, 0.01, 0.01, vol=0.4, rarity=0.85)
_add("Pearls", Category.LUXURY, 800, 0.05, 0.02, vol=0.3, rarity=0.65)
_add("Luxury Watches", Category.LUXURY, 1500, 0.1, 0.05, vol=0.5, rarity=0.6)
_add("Designer Clothing", Category.LUXURY, 450, 0.5, 0.3, vol=0.4, rarity=0.45)
_add("Sports Cars", Category.LUXURY, 8500, 1500.0, 10.0, vol=0.15, rarity=0.7)
_add("Paintings", Category.LUXURY, 2800, 3.0, 1.0, vol=0.55, rarity=0.7)
_add("Rare Books", Category.LUXURY, 650, 1.5, 0.5, vol=0.5, rarity=0.55)
_add("Antiques", Category.LUXURY, 1200, 5.0, 1.5, vol=0.4, rarity=0.6)
_add("Perfume", Category.LUXURY, 180, 0.3, 0.15, vol=0.35, rarity=0.35)
_add("Rare Whiskey", Category.LUXURY, 350, 1.0, 0.5, vol=0.45, rarity=0.65)
_add("Vintage Wine", Category.LUXURY, 420, 1.2, 0.5, vol=0.5, rarity=0.6)

# Medical
_add("Gauze", Category.MEDICAL, 4, 0.05, 0.05, vol=0.03, rarity=0.08)
_add("Cotton Balls", Category.MEDICAL, 3, 0.03, 0.05, vol=0.02, rarity=0.06)
_add("Painkillers", Category.MEDICAL, 25, 0.1, 0.05, vol=0.15, rarity=0.2)
_add("Antibiotics", Category.MEDICAL, 45, 0.1, 0.05, vol=0.2, rarity=0.3)
_add("Vaccines", Category.MEDICAL, 120, 0.2, 0.1, vol=0.3, rarity=0.45)
_add("Insulin", Category.MEDICAL, 95, 0.1, 0.05, vol=0.25, rarity=0.4)
_add("Bandages", Category.MEDICAL, 12, 0.1, 0.1, vol=0.05, rarity=0.1)
_add("Surgical Equipment", Category.MEDICAL, 450, 3.0, 0.8, vol=0.35, rarity=0.5)
_add("Blood Bags", Category.MEDICAL, 85, 0.5, 0.3, vol=0.2, rarity=0.4)
_add("Medical Oxygen", Category.MEDICAL, 35, 5.0, 4.0, vol=0.1, rarity=0.25)
_add("Medical Masks", Category.MEDICAL, 8, 0.02, 0.01, vol=0.1, rarity=0.1)
_add("Wheelchairs", Category.MEDICAL, 180, 10.0, 2.0, vol=0.15, rarity=0.35)
_add("Hospital Beds", Category.MEDICAL, 550, 50.0, 5.0, vol=0.1, rarity=0.4)

# Military
_add("Ammunition", Category.MILITARY, 35, 0.3, 0.1, legal=False, vol=0.3, rarity=0.4)
_add("Body Armor", Category.MILITARY, 280, 5.0, 1.0, vol=0.35, rarity=0.45)
_add("Kevlar", Category.MILITARY, 150, 2.0, 0.5, vol=0.3, rarity=0.4)
_add("Night Vision", Category.MILITARY, 650, 0.8, 0.3, vol=0.5, rarity=0.55)
_add("Military Radios", Category.MILITARY, 420, 1.5, 0.4, vol=0.4, rarity=0.5)
_add("Military Vehicles", Category.MILITARY, 4500, 3000.0, 15.0, legal=False, vol=0.2, rarity=0.6)
_add("Explosives", Category.MILITARY, 380, 2.0, 0.5, legal=False, vol=0.5, rarity=0.55)
_add("Missile Components", Category.MILITARY, 2200, 8.0, 2.0, legal=False, vol=0.4, rarity=0.7)
_add("Drone Parts", Category.MILITARY, 280, 1.0, 0.3, vol=0.35, rarity=0.45)
_add("Weapon Parts", Category.MILITARY, 180, 1.5, 0.3, legal=False, vol=0.4, rarity=0.45)
_add("Stolen Military Hardware", Category.MILITARY, 5500, 15.0, 3.0, legal=False, vol=0.45, rarity=0.75)
_add("Chemical Weapons", Category.MILITARY, 9000, 5.0, 1.0, legal=False, vol=0.8, rarity=0.9)
_add("Unregistered Firearms", Category.MILITARY, 1200, 3.0, 0.5, legal=False, vol=0.5, rarity=0.55)
_add("Counterfeit Military ID", Category.MILITARY, 800, 0.05, 0.01, legal=False, vol=0.6, rarity=0.6)
_add("Stolen Armored Vehicle", Category.MILITARY, 15000, 5000.0, 20.0, legal=False, vol=0.15, rarity=0.8)

# Black Market
_add("Counterfeit Cash", Category.BLACK_MARKET, 150, 0.3, 0.1, legal=False, vol=0.5, rarity=0.45)
_add("Counterfeit IDs", Category.BLACK_MARKET, 200, 0.05, 0.01, legal=False, vol=0.6, rarity=0.5)
_add("Fake Passports", Category.BLACK_MARKET, 450, 0.05, 0.01, legal=False, vol=0.65, rarity=0.6)
_add("Stolen Jewelry", Category.BLACK_MARKET, 650, 0.2, 0.05, legal=False, vol=0.55, rarity=0.55)
_add("Stolen Electronics", Category.BLACK_MARKET, 280, 1.0, 0.3, legal=False, vol=0.4, rarity=0.4)
_add("Smuggled Weapons", Category.BLACK_MARKET, 550, 3.0, 0.8, legal=False, vol=0.5, rarity=0.55)
_add("Military Secrets", Category.BLACK_MARKET, 3500, 0.01, 0.01, legal=False, vol=0.7, rarity=0.8)
_add("Hacked Data", Category.BLACK_MARKET, 1800, 0.01, 0.01, legal=False, vol=0.65, rarity=0.7)
_add("Illegal Software", Category.BLACK_MARKET, 350, 0.01, 0.01, legal=False, vol=0.5, rarity=0.5)
_add("Human Organs", Category.BLACK_MARKET, 8500, 2.0, 0.5, legal=False, vol=0.8, rarity=0.85)
_add("Rare Artifacts", Category.BLACK_MARKET, 4200, 5.0, 1.0, legal=False, vol=0.6, rarity=0.75)
_add("Ancient Relics", Category.BLACK_MARKET, 7500, 3.0, 0.8, legal=False, vol=0.55, rarity=0.85)
_add("Stolen Art", Category.BLACK_MARKET, 5500, 4.0, 1.5, legal=False, vol=0.6, rarity=0.7)
_add("Kidnapped VIPs", Category.BLACK_MARKET, 12000, 50.0, 2.0, legal=False, vol=0.9, rarity=0.9)
_add("Fake Currency Plates", Category.BLACK_MARKET, 3000, 1.0, 0.3, legal=False, vol=0.65, rarity=0.75)
_add("Stolen Military Tech", Category.BLACK_MARKET, 8000, 3.0, 0.5, legal=False, vol=0.7, rarity=0.8)
_add("Contraband Tobacco", Category.BLACK_MARKET, 180, 0.5, 0.3, legal=False, vol=0.3, rarity=0.35)
_add("Bootleg Alcohol", Category.BLACK_MARKET, 120, 1.0, 0.5, legal=False, vol=0.25, rarity=0.3)
_add("Undeclared Cash Bundles", Category.BLACK_MARKET, 2000, 0.5, 0.1, legal=False, vol=0.6, rarity=0.6)
_add("Black Market Exotics", Category.BLACK_MARKET, 6000, 2.0, 0.5, legal=False, vol=0.75, rarity=0.8)

# Narcotics
_add("Cannabis", Category.NARCOTICS, 45, 0.3, 0.3, legal=False, vol=0.3, rarity=0.3)
_add("Hash", Category.NARCOTICS, 120, 0.2, 0.1, legal=False, vol=0.35, rarity=0.4)
_add("Cocaine", Category.NARCOTICS, 850, 0.1, 0.05, legal=False, vol=0.5, rarity=0.6)
_add("Crack", Category.NARCOTICS, 620, 0.1, 0.05, legal=False, vol=0.55, rarity=0.55)
_add("Heroin", Category.NARCOTICS, 950, 0.1, 0.05, legal=False, vol=0.6, rarity=0.65)
_add("Opium", Category.NARCOTICS, 450, 0.2, 0.1, legal=False, vol=0.4, rarity=0.5)
_add("Methamphetamine", Category.NARCOTICS, 510, 0.1, 0.05, legal=False, vol=0.6, rarity=0.55)
_add("MDMA", Category.NARCOTICS, 380, 0.05, 0.03, legal=False, vol=0.45, rarity=0.5)
_add("LSD", Category.NARCOTICS, 250, 0.01, 0.01, legal=False, vol=0.7, rarity=0.55)
_add("Ketamine", Category.NARCOTICS, 420, 0.1, 0.05, legal=False, vol=0.5, rarity=0.5)
_add("Synthetic Drugs", Category.NARCOTICS, 300, 0.1, 0.05, legal=False, vol=0.55, rarity=0.45)
_add("Prescription Opioids", Category.NARCOTICS, 180, 0.1, 0.05, legal=False, vol=0.35, rarity=0.4)
_add("Research Chemicals", Category.NARCOTICS, 200, 0.1, 0.05, legal=False, vol=0.5, rarity=0.5)
_add("Fentanyl", Category.NARCOTICS, 1200, 0.05, 0.02, legal=False, vol=0.7, rarity=0.7)
_add("PCP", Category.NARCOTICS, 350, 0.08, 0.04, legal=False, vol=0.5, rarity=0.5)
_add("GHB", Category.NARCOTICS, 280, 0.1, 0.1, legal=False, vol=0.4, rarity=0.45)
_add("Mescaline", Category.NARCOTICS, 400, 0.05, 0.03, legal=False, vol=0.55, rarity=0.5)
_add("Psilocybin Mushrooms", Category.NARCOTICS, 320, 0.1, 0.1, legal=False, vol=0.45, rarity=0.4)
_add("Meth Powder", Category.NARCOTICS, 550, 0.1, 0.05, legal=False, vol=0.6, rarity=0.55)
_add("Black Tar Heroin", Category.NARCOTICS, 1100, 0.1, 0.05, legal=False, vol=0.65, rarity=0.7)
_add("Carfentanil", Category.NARCOTICS, 2500, 0.02, 0.01, legal=False, vol=0.8, rarity=0.85)

# Wildlife
_add("Ivory", Category.WILDLIFE, 1800, 2.0, 0.3, legal=False, vol=0.4, rarity=0.7)
_add("Rhino Horn", Category.WILDLIFE, 5500, 1.5, 0.2, legal=False, vol=0.35, rarity=0.85)
_add("Tiger Pelts", Category.WILDLIFE, 2200, 3.0, 1.0, legal=False, vol=0.4, rarity=0.8)
_add("Rare Birds", Category.WILDLIFE, 800, 0.5, 0.3, legal=False, vol=0.3, rarity=0.6)
_add("Exotic Fish", Category.WILDLIFE, 350, 0.3, 0.2, vol=0.25, rarity=0.45)
_add("Snake Venom", Category.WILDLIFE, 1200, 0.1, 0.05, legal=False, vol=0.55, rarity=0.65)
_add("Rare Mushrooms", Category.WILDLIFE, 280, 0.1, 0.1, vol=0.35, rarity=0.5)
_add("Medicinal Herbs", Category.WILDLIFE, 95, 0.2, 0.2, vol=0.2, rarity=0.3)
_add("Pangolin Scales", Category.WILDLIFE, 3000, 1.0, 0.2, legal=False, vol=0.5, rarity=0.8)
_add("Exotic Reptile Eggs", Category.WILDLIFE, 1500, 0.3, 0.2, legal=False, vol=0.45, rarity=0.7)
_add("Illegal Bear Bile", Category.WILDLIFE, 4500, 0.2, 0.1, legal=False, vol=0.6, rarity=0.8)

# Energy
_add("Coal", Category.ENERGY, 22, 8.0, 2.0, vol=0.1, rarity=0.1)
_add("Oil", Category.ENERGY, 65, 1.0, 0.5, vol=0.3, rarity=0.2)
_add("Diesel", Category.ENERGY, 45, 0.8, 0.4, vol=0.25, rarity=0.15)
_add("Petrol", Category.ENERGY, 38, 0.7, 0.4, vol=0.2, rarity=0.15)
_add("Natural Gas", Category.ENERGY, 30, 0.3, 0.8, vol=0.2, rarity=0.15)
_add("Uranium", Category.ENERGY, 8500, 5.0, 0.3, legal=False, vol=0.3, rarity=0.9)
_add("Nuclear Fuel Rods", Category.ENERGY, 12000, 8.0, 0.5, legal=False, vol=0.25, rarity=0.95)
_add("Hydrogen Cells", Category.ENERGY, 280, 0.5, 0.3, vol=0.35, rarity=0.5)
_add("Biofuel", Category.ENERGY, 35, 0.8, 0.5, vol=0.2, rarity=0.25)


# ─── City Data ──────────────────────────────────────────────────────

CITY_NAME_PREFIXES = [
    "Black", "Iron", "Crimson", "Shadow", "Dark", "Dead", "Ghost", "Silver",
    "Gold", "Red", "Blue", "White", "Deep", "Cold", "Wild", "Lost",
    "Broken", "Scarred", "Bloody", "Silent", "Ancient", "Rusted", "Storm",
    "Ash", "Bone", "Cinder", "Raven", "Thorn", "Viper", "Wolf",
]

CITY_NAME_SUFFIXES = [
    "water", "port", "haven", "ford", "reach", "gate", "harbor", "shore",
    "bay", "cove", "island", "point", "landing", "dock", "wharf", "hollow",
    "crest", "vale", "peak", "ridge", "falls", "crossing", "bend", "bluff",
    "rock", "stone", "hill", "moor", "marsh", "dune",
]

CITY_BACKSTORIES = [
    "Once a thriving port, now a den of smugglers",
    "Built on the bones of an ancient empire",
    "A city that never sleeps, always scheming",
    "Ruled by an iron-fisted merchant council",
    "Where the law is whatever you can afford",
    "A beacon of civilization in untamed waters",
    "Powered by greed and gunpowder",
    "The crossroads of every major trade route",
    "A city of masks — everyone hides something",
    "Old money whispers, new money screams",
    "Fog rolls in daily, and so do the criminals",
    "The government pretends this city doesn't exist",
    "Built on a volcano of corruption and cash",
    "Where every alley has a story and a secret",
    "A paradise for those who can pay the price",
    "The last stop before uncharted waters",
    "Where revolution was born and never left",
    "Famous for its markets and its murderers",
    "A city that trades in everything — including people",
    "The jewel of the southern trade routes",
]


# ─── Economy Types ──────────────────────────────────────────────────

class EconomyType(Enum):
    PORT = "Port City"
    INDUSTRIAL = "Industrial Hub"
    AGRARIAN = "Agrarian Town"
    MINING = "Mining Town"
    TECH = "Tech Center"
    LUXURY = "Luxury Resort"
    SMUGGLER = "Smuggler's Den"
    MILITARY = "Military Outpost"
    FINANCIAL = "Financial Center"
    FRONTIER = "Frontier Town"


# ─── Factions ───────────────────────────────────────────────────────

FACTIONS = [
    {"name": "Merchant Guild", "type": "trade", "desc": "Legitimate traders with deep pockets", "color": "gold"},
    {"name": "Buccaneers", "type": "pirate", "desc": "Ruthless pirates who prey on shipping lanes", "color": "red"},
    {"name": "Black Serpents", "type": "crime", "desc": "A secretive crime syndicate", "color": "dark_red"},
    {"name": "Iron Brotherhood", "type": "military", "desc": "Ex-military mercenaries for hire", "color": "gray"},
    {"name": "Crimson Tide", "type": "crime", "desc": "Violent drug empire", "color": "crimson"},
    {"name": "Night Owls", "type": "thief", "desc": "Master thieves and burglars", "color": "dark_gray"},
    {"name": "Dock Rats", "type": "smuggler", "desc": "Local dock workers who smuggle on the side", "color": "brown"},
    {"name": "Silent Syndicate", "type": "crime", "desc": "High-end criminal organization", "color": "silver"},
    {"name": "Enforcers", "type": "law", "desc": "Private security contractor", "color": "blue"},
    {"name": "Coast Guard", "type": "law", "desc": "Government maritime authority", "color": "light_blue"},
    {"name": "Government", "type": "government", "desc": "The ruling authority", "color": "white"},
    {"name": "Military", "type": "military", "desc": "Armed forces presence", "color": "dark_green"},
]


# ─── Random Events ──────────────────────────────────────────────────

class EventType(Enum):
    STORM = "Storm"
    ENGINE_FAILURE = "Engine Failure"
    HIDDEN_TREASURE = "Hidden Treasure"
    MERCHANT_CONVOY = "Merchant Convoy"
    POLICE_CHECKPOINT = "Police Checkpoint"
    PIRATES = "Pirates"
    GANG_AMBUSH = "Gang Ambush"
    FLOATING_CARGO = "Floating Cargo"
    SMUGGLER_CONTACT = "Smuggler Contact"
    DISTRESS_SIGNAL = "Distress Signal"
    WHIRLPOOL = "Whirlpool"
    MUTINY = "Mutiny"
    DISEASE = "Disease"
    FIRE = "Fire"
    MECHANICAL_BREAKDOWN = "Mechanical Breakdown"
    WHALE_SIGHTING = "Whale Sighting"
    FOG = "Dense Fog"
    NAVAL_BLOCKADE = "Naval Blockade"
    MINEFIELD = "Minefield"
    GOVERNMENT_PATROL = "Government Patrol"
    GHOST_SHIP = "Ghost Ship"
    HIDDEN_ISLAND = "Hidden Island"
    TREASURE_MAP = "Treasure Map"
    ILLEGAL_DEAL = "Illegal Deal"
    SHIP_RACE = "Ship Race"
    FUEL_LEAK = "Fuel Leak"
    METEOR_SHOWER = "Meteor Shower"
    DOLPHINEscort = "Dolphin Escort"
    TRADING_FESTIVAL = "Floating Festival"
    ANCIENT_WRATH = "Ancient Sea Wrath"


# ─── Crew Roles ─────────────────────────────────────────────────────

CREW_ROLES = [
    "Navigator", "Mechanic", "Cook", "Medic", "Smuggler",
    "Mercenary", "Engineer", "Lookout", "Accountant", "Lawyer",
    "Quartermaster",
]

CREW_TRAITS = [
    "Loyal", "Greedy", "Brave", "Cowardly", "Skilled", "Clumsy",
    "Charismatic", "Ruthless", "Honest", "Deceitful", "Calm",
    "Hot-headed", "Resourceful", "Lazy", "Dedicated", "Paranoid",
]

CREW_NAMES_FIRST = [
    "Jack", "Maria", "Chen", "Olga", "Rashid", "Yuki", "Pierre",
    "Amara", "Viktor", "Sofia", "Diego", "Aisha", "Lars", "Mei",
    "Tomasz", "Fatima", "Boris", "Ingrid", "Kwame", "Zara",
    "Hector", "Nadia", "Viktor", "Leila", "Dmitri", "Anya",
    "Joaquin", "Suki", "Emeka", "Katya",
]

CREW_NAMES_LAST = [
    "Blackwood", "Stormborn", "Ironside", "Deepwater", "Ravencrest",
    "Ashford", "Crossbones", "Nightfall", "Goldhand", "Redmoon",
    "Saltwind", "Dread", "Copper", "Shark", "Vane",
    "Mercer", "Drake", "Pike", "Stone", "Bones",
]


# ─── Ship Upgrades ──────────────────────────────────────────────────

SHIP_UPGRADES = [
    {"name": "Cargo Hold", "desc": "+20 cargo capacity", "cost": 5000, "stat": "cargo", "value": 20},
    {"name": "Hidden Compartments", "desc": "Hide 15 units from inspections", "cost": 8000, "stat": "hidden", "value": 15},
    {"name": "Engine Upgrade", "desc": "+2 speed, -10% fuel use", "cost": 12000, "stat": "speed", "value": 2},
    {"name": "Armor Plating", "desc": "+25 combat defense", "cost": 15000, "stat": "armor", "value": 25},
    {"name": "Fuel Tank Extension", "desc": "+30 fuel capacity", "cost": 6000, "stat": "fuel_max", "value": 30},
    {"name": "Radar System", "desc": "Avoid 40% of encounters", "cost": 10000, "stat": "radar", "value": 40},
    {"name": "Medical Bay", "desc": "Heal crew 2x faster", "cost": 7000, "stat": "medbay", "value": 1},
    {"name": "Luxury Quarters", "desc": "+15% crew morale", "cost": 9000, "stat": "morale", "value": 15},
    {"name": "Auto Repair", "desc": "Self-repair 5 HP/day", "cost": 11000, "stat": "autorepair", "value": 5},
    {"name": "Weapon Mounts", "desc": "+30 combat power", "cost": 18000, "stat": "weapons", "value": 30},
    {"name": "Drone Launch Pad", "desc": "Scout ahead, find treasure", "cost": 20000, "stat": "drones", "value": 1},
]


# ─── Newspaper Headlines Templates ──────────────────────────────────

NEWS_TEMPLATES = [
    "{product} shortage in {city} — prices expected to surge",
    "{city} celebrates harvest festival — {product} surplus",
    "{faction} raids shipping lane near {city}",
    "Coast Guard crackdown in {city} — smugglers on high alert",
    "{city} port authority raises fuel prices by {pct}%",
    "{product} warehouse fire in {city} — supply disrupted",
    "{faction} signs peace treaty with {city} authorities",
    "New trade agreement boosts {product} demand across {region}",
    "{city} suffers earthquake — infrastructure damaged",
    "{product} discovered in ancient ruins near {city}",
    "{faction} leader arrested in {city} — power vacuum ensues",
    "{city} imports record amount of {product}",
    "{product} ban proposed in {city} — black market prices rise",
    "Storm destroys {city} harbor — repair costs mount",
    "{faction} and {faction2} clash in {city} streets",
    "{city} opens new trade route to {city2}",
    "{product} counterfeit ring busted in {city}",
    "{city} governor declares state of emergency",
    "{product} exports from {city} hit all-time high",
    "{faction} offers bounties on rival smugglers",
]


# ─── Difficulty Settings ────────────────────────────────────────────

DIFFICULTY = {
    "easy": {
        "start_money": 5000,
        "start_cargo": 60,
        "start_fuel": 100,
        "price_volatility": 0.7,
        "encounter_rate": 0.15,
        "heat_decay": 2,
        "label": "Easy",
        "desc": "Forgiving markets, fewer patrols",
    },
    "normal": {
        "start_money": 2000,
        "start_cargo": 40,
        "start_fuel": 75,
        "price_volatility": 1.0,
        "encounter_rate": 0.3,
        "heat_decay": 1,
        "label": "Normal",
        "desc": "A fair challenge for aspiring tycoons",
    },
    "hard": {
        "start_money": 800,
        "start_cargo": 30,
        "start_fuel": 50,
        "price_volatility": 1.5,
        "encounter_rate": 0.45,
        "heat_decay": 0.5,
        "label": "Hard",
        "desc": "Ruthless world, aggressive law enforcement",
    },
    "ironman": {
        "start_money": 500,
        "start_cargo": 25,
        "start_fuel": 40,
        "price_volatility": 2.0,
        "encounter_rate": 0.5,
        "heat_decay": 0.3,
        "label": "Ironman",
        "desc": "Permadeath, no saves, pure survival",
    },
}


# ─── World Regions ──────────────────────────────────────────────────

REGIONS = [
    "Northern Waters", "Southern Isles", "Eastern Shores", "Western Frontier",
    "The Abyss", "Coral Archipelago", "Frozen Straits", "Emerald Coast",
    "Iron Gulf", "Sapphire Basin", "Crimson Straits", "Shadow Deep",
]


def get_product_by_name(name: str) -> ProductDef:
    for p in ALL_PRODUCTS:
        if p.name == name:
            return p
    raise ValueError(f"Unknown product: {name}")
