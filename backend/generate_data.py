from pathlib import Path
import random
from datetime import datetime, timedelta
import pandas as pd

random.seed(42)

OUT = Path(__file__).parent / "data"
OUT.mkdir(exist_ok=True)

merchants = [
    ("M001", "BayMart Online"), ("M002", "Coastal Foods"), ("M003", "Mangalore Tech"),
    ("M004", "Green Basket"), ("M005", "Urban Threads"), ("M006", "Campus Books"),
    ("M007", "Namma Electronics"), ("M008", "SeaView Hotels"), ("M009", "Kaveri Health"),
    ("M010", "Cloud Kitchen")
]

rows = []
base = datetime(2026, 8, 1)

for i in range(1, 201):
    merchant_id, merchant = random.choice(merchants)
    amount = round(random.uniform(250, 25000), 2)
    day = base + timedelta(days=random.randint(0, 20))
    ref = f"pay_{100000+i}"
    order = f"ord_{200000+i}"
    status = "captured"

    rows.append({
        "transaction_id": ref,
        "order_id": order,
        "merchant_id": merchant_id,
        "merchant_name": merchant,
        "amount": amount,
        "transaction_date": day.strftime("%Y-%m-%d"),
        "payment_method": random.choice(["UPI", "CARD", "NETBANKING"]),
        "status": status,
        "source": "payments"
    })

payments = pd.DataFrame(rows)

# Create a settlement source derived from payments.
settlements = payments[[
    "transaction_id", "merchant_id", "merchant_name", "amount", "transaction_date"
]].copy()
settlements["settlement_id"] = [f"set_{300000+i}" for i in range(1, len(settlements)+1)]
settlements["settlement_date"] = pd.to_datetime(settlements["transaction_date"]) + pd.to_timedelta(
    [random.choice([1, 1, 2, 2, 3]) for _ in range(len(settlements))], unit="D"
)

# Introduce controlled exceptions.
# 1) Amount mismatch
for idx in [17, 51, 112, 164]:
    settlements.loc[idx, "amount"] = round(float(settlements.loc[idx, "amount"]) - random.choice([25, 50, 100]), 2)

# 2) Date drift
for idx in [29, 88, 140]:
    settlements.loc[idx, "transaction_date"] = (
        pd.to_datetime(settlements.loc[idx, "transaction_date"]) + timedelta(days=6)
    ).strftime("%Y-%m-%d")

# 3) Missing settlement
settlements = settlements.drop(index=[72, 151]).reset_index(drop=True)

# 4) Duplicate settlement
dup = settlements.iloc[[35]].copy()
dup["settlement_id"] = "set_duplicate_035"
settlements = pd.concat([settlements, dup], ignore_index=True)

# 5) Reference corruption
for idx in [44, 119, 177]:
    settlements.loc[idx, "transaction_id"] = str(settlements.loc[idx, "transaction_id"]).replace("pay_", "txn_")

payments.to_csv(OUT / "payments.csv", index=False)
settlements.to_csv(OUT / "settlements.csv", index=False)

print(f"Generated {len(payments)} payment records and {len(settlements)} settlement records")
