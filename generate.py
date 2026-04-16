import csv
import random
from datetime import date, timedelta
from pathlib import Path

random.seed(42)

START = date(2025, 4, 1)
DAYS = 365
ROWS_PER_DAY = (2, 6)

REGIONS = ["North America", "Europe", "APAC", "LATAM", "MEA"]
CHANNELS = ["Web", "Mobile App", "Marketplace", "Retail Partner"]
CATEGORIES = {
    "Electronics": (80, 900),
    "Apparel": (20, 180),
    "Home & Kitchen": (15, 250),
    "Beauty": (10, 95),
    "Sports": (25, 400),
    "Books": (8, 45),
}
SEGMENTS = ["New", "Returning", "VIP"]
PAYMENT_METHODS = ["Credit Card", "PayPal", "Apple Pay", "Google Pay", "Bank Transfer"]

REGION_WEIGHTS = [0.38, 0.27, 0.20, 0.09, 0.06]
CHANNEL_WEIGHTS = [0.45, 0.35, 0.15, 0.05]
SEGMENT_WEIGHTS = [0.45, 0.45, 0.10]

def seasonality(d: date) -> float:
    base = 1.0
    if d.month in (11, 12):
        base = 1.45
    elif d.month in (6, 7):
        base = 1.15
    elif d.month in (1, 2):
        base = 0.85
    if d.weekday() in (5, 6):
        base *= 1.10
    return base

def pick(opts, weights=None):
    return random.choices(opts, weights=weights, k=1)[0]

out_path = Path(__file__).parent / "sales.csv"

with out_path.open("w", newline="") as f:
    w = csv.writer(f)
    w.writerow([
        "order_id", "order_date", "region", "country", "channel",
        "product_category", "product_sku", "customer_segment",
        "units", "unit_price", "discount_pct", "revenue", "cost",
        "profit", "payment_method", "is_returned",
    ])

    country_map = {
        "North America": ["USA", "Canada", "Mexico"],
        "Europe": ["UK", "Germany", "France", "Spain", "Italy", "Netherlands"],
        "APAC": ["Japan", "Australia", "Singapore", "India", "South Korea"],
        "LATAM": ["Brazil", "Argentina", "Chile", "Colombia"],
        "MEA": ["UAE", "South Africa", "Saudi Arabia", "Egypt"],
    }

    order_id = 100000
    for i in range(DAYS):
        d = START + timedelta(days=i)
        n_rows = int(random.randint(*ROWS_PER_DAY) * seasonality(d))
        for _ in range(n_rows):
            order_id += 1
            region = pick(REGIONS, REGION_WEIGHTS)
            country = pick(country_map[region])
            channel = pick(CHANNELS, CHANNEL_WEIGHTS)
            category = pick(list(CATEGORIES.keys()))
            lo, hi = CATEGORIES[category]
            unit_price = round(random.uniform(lo, hi), 2)
            units = random.choices([1, 2, 3, 4, 5], weights=[0.55, 0.25, 0.12, 0.05, 0.03])[0]
            segment = pick(SEGMENTS, SEGMENT_WEIGHTS)
            discount = 0.0
            if segment == "VIP":
                discount = random.choice([0.05, 0.10, 0.15])
            elif random.random() < 0.25:
                discount = random.choice([0.05, 0.10, 0.20])
            gross = unit_price * units
            revenue = round(gross * (1 - discount), 2)
            cost = round(gross * random.uniform(0.45, 0.70), 2)
            profit = round(revenue - cost, 2)
            sku = f"{category[:3].upper()}-{random.randint(1000, 9999)}"
            payment = pick(PAYMENT_METHODS)
            is_returned = random.random() < 0.04

            w.writerow([
                order_id, d.isoformat(), region, country, channel,
                category, sku, segment, units, f"{unit_price:.2f}",
                f"{discount:.2f}", f"{revenue:.2f}", f"{cost:.2f}",
                f"{profit:.2f}", payment, is_returned,
            ])

print(f"Wrote {out_path}")
