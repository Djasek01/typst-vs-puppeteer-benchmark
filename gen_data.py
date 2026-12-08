"""Generates N test invoices (JSON) used by every renderer.

All amounts are pre-computed and pre-formatted as strings, so Typst and
Puppeteer only do layout, not arithmetic. That keeps the comparison fair.
"""
import json
import random
import sys
from datetime import date, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA_DIR = HERE / "data"

PRODUCTS = [
    "Web development (hours)", "UI/UX design (hours)", "Hosting - monthly plan",
    "Domain renewal", "SSL certificate", "Database maintenance", "API integration",
    "Code review", "Technical consulting", "Mobile app support", "Data migration",
    "Performance audit", "Security audit", "Content update", "Training session",
    "Backup service", "Monitoring - monthly", "Bug fixing (hours)",
]
CUSTOMERS = [
    ("Acme d.o.o.", "Ilica 10, 10000 Zagreb, Croatia", "HR12345678901"),
    ("Blue River GmbH", "Hauptstrasse 5, 8010 Graz, Austria", "ATU12345678"),
    ("Nordwind AB", "Storgatan 3, 111 22 Stockholm, Sweden", "SE556677889901"),
    ("Sunny Apps Ltd", "12 High Street, London EC1A 1BB, UK", "GB123456789"),
]


def fmt(x: float) -> str:
    return f"{x:,.2f}"


def make_invoice(i: int, rng: random.Random) -> dict:
    issued = date(2026, 1, 1) + timedelta(days=rng.randint(0, 330))
    cust = rng.choice(CUSTOMERS)
    items, subtotal = [], 0.0
    for _ in range(rng.randint(12, 20)):
        qty = rng.randint(1, 40)
        price = round(rng.uniform(5, 250), 2)
        amount = qty * price
        subtotal += amount
        items.append({
            "description": rng.choice(PRODUCTS),
            "qty": str(qty),
            "unit_price": fmt(price),
            "amount": fmt(amount),
        })
    vat = subtotal * 0.25
    return {
        "number": f"2026-{i:04d}",
        "issued": issued.isoformat(),
        "due": (issued + timedelta(days=15)).isoformat(),
        "currency": "EUR",
        "seller": {
            "name": "Example Studio",
            "address": "Trg slobode 1, 42000 Varazdin, Croatia",
            "vat_id": "HR00000000000",
            "iban": "HR1210010051863000160",
        },
        "buyer": {"name": cust[0], "address": cust[1], "vat_id": cust[2]},
        "items": items,
        "vat_rate": "25",
        "subtotal": fmt(subtotal),
        "vat": fmt(vat),
        "total": fmt(subtotal + vat),
        "note": "Payment within 15 days. Please use the invoice number as the payment reference.",
    }


def main(n: int) -> None:
    DATA_DIR.mkdir(exist_ok=True)
    rng = random.Random(42)  # same data on every run
    for i in range(1, n + 1):
        path = DATA_DIR / f"invoice_{i:04d}.json"
        path.write_text(json.dumps(make_invoice(i, rng), indent=2), encoding="utf-8")
    print(f"Generated {n} invoices in {DATA_DIR}")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 100)
