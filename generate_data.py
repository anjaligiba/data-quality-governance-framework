"""
Generate a realistic but messy banking-style customer & transaction dataset
with deliberate data quality issues, to demonstrate data quality profiling,
data lineage, and governance reporting.
"""
import pandas as pd
import numpy as np
from faker import Faker
import random

fake = Faker('nl_NL')
Faker.seed(42)
np.random.seed(42)
random.seed(42)

N = 2000

# ---- Source 1: Customer master (CRM system) ----
customers = []
for i in range(1, N+1):
    cid = f"CUST{i:05d}"
    name = fake.name()
    # Inject quality issues
    email = fake.email()
    if random.random() < 0.06:        # 6% missing emails
        email = None
    elif random.random() < 0.04:      # 4% invalid emails
        email = email.replace("@", "")
    dob = fake.date_of_birth(minimum_age=18, maximum_age=90)
    if random.random() < 0.03:        # 3% impossible future DOB
        dob = fake.date_between(start_date='today', end_date='+5y')
    country = random.choice(['NL','NL','NL','NL','BE','DE','FR'])
    iban = fake.iban()
    if random.random() < 0.05:        # 5% malformed IBAN
        iban = iban[:-3]
    kyc_status = random.choice(['VERIFIED','VERIFIED','VERIFIED','PENDING','EXPIRED'])
    customers.append([cid, name, email, dob, country, iban, kyc_status])

df_cust = pd.DataFrame(customers, columns=[
    'customer_id','full_name','email','date_of_birth','country','iban','kyc_status'])

# Inject duplicate customers (~2%)
dupes = df_cust.sample(frac=0.02, random_state=1).copy()
df_cust = pd.concat([df_cust, dupes], ignore_index=True)

# ---- Source 2: Transactions (Core banking system) ----
txns = []
valid_ids = df_cust['customer_id'].unique().tolist()
for t in range(1, N*3):
    tid = f"TXN{t:07d}"
    # 2% orphan transactions (customer_id not in master) -> lineage break
    if random.random() < 0.02:
        cid = f"CUST{random.randint(90000,99999):05d}"
    else:
        cid = random.choice(valid_ids)
    amount = round(np.random.exponential(250), 2)
    if random.random() < 0.01:        # 1% negative/zero amounts
        amount = round(-amount, 2)
    currency = random.choice(['EUR','EUR','EUR','USD','GBP'])
    date = fake.date_time_between(start_date='-1y', end_date='now')
    channel = random.choice(['ONLINE','ATM','BRANCH','MOBILE',None])  # some missing
    txns.append([tid, cid, amount, currency, date, channel])

df_txn = pd.DataFrame(txns, columns=[
    'transaction_id','customer_id','amount','currency','txn_datetime','channel'])

df_cust.to_csv('customers_raw.csv', index=False)
df_txn.to_csv('transactions_raw.csv', index=False)
print(f"Generated {len(df_cust)} customer rows and {len(df_txn)} transaction rows")
