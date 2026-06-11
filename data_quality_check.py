"""
Data Quality Profiling & Governance Engine
Runs DAMA-style data quality dimension checks (completeness, validity,
uniqueness, consistency, integrity) and produces a scored report + lineage map.
"""
import pandas as pd
import numpy as np
import re
import json
from datetime import datetime

cust = pd.read_csv('customers_raw.csv')
txn  = pd.read_csv('transactions_raw.csv')

results = []

def add(dataset, column, dimension, rule, total, failed):
    passed = total - failed
    score = round(100 * passed / total, 2) if total else 0
    results.append({
        'dataset': dataset, 'column': column, 'dimension': dimension,
        'rule': rule, 'records_checked': total, 'records_failed': failed,
        'quality_score_pct': score
    })

# ===== CUSTOMER CHECKS =====
# Completeness
add('customers','email','Completeness','Email must not be null',
    len(cust), cust['email'].isna().sum())
add('customers','kyc_status','Completeness','KYC status must not be null',
    len(cust), cust['kyc_status'].isna().sum())

# Validity - email format
email_re = re.compile(r'^[^@\s]+@[^@\s]+\.[^@\s]+$')
invalid_email = cust['email'].dropna().apply(lambda x: not bool(email_re.match(str(x)))).sum()
add('customers','email','Validity','Email must match standard format',
    cust['email'].notna().sum(), invalid_email)

# Validity - DOB not in future
cust['date_of_birth'] = pd.to_datetime(cust['date_of_birth'], errors='coerce')
future_dob = (cust['date_of_birth'] > pd.Timestamp.now()).sum()
add('customers','date_of_birth','Validity','Date of birth must be in the past',
    len(cust), future_dob)

# Validity - IBAN length (NL IBAN = 18 chars)
def bad_iban(x):
    x = str(x).replace(' ','')
    return len(x) < 15
bad_ibans = cust['iban'].apply(bad_iban).sum()
add('customers','iban','Validity','IBAN must meet minimum length',
    len(cust), bad_ibans)

# Uniqueness - duplicate customer_id
dup_cust = cust.duplicated(subset=['customer_id']).sum()
add('customers','customer_id','Uniqueness','Customer ID must be unique',
    len(cust), dup_cust)

# ===== TRANSACTION CHECKS =====
# Completeness - channel
add('transactions','channel','Completeness','Channel must not be null',
    len(txn), txn['channel'].isna().sum())

# Validity - amount > 0
bad_amt = (txn['amount'] <= 0).sum()
add('transactions','amount','Validity','Transaction amount must be positive',
    len(txn), bad_amt)

# Integrity - referential: customer_id must exist in master
valid_ids = set(cust['customer_id'].unique())
orphans = (~txn['customer_id'].isin(valid_ids)).sum()
add('transactions','customer_id','Integrity (Lineage)',
    'Every transaction must link to a valid customer',
    len(txn), orphans)

# Consistency - currency in allowed list
allowed_ccy = {'EUR','USD','GBP'}
bad_ccy = (~txn['currency'].isin(allowed_ccy)).sum()
add('transactions','currency','Consistency','Currency must be in approved list',
    len(txn), bad_ccy)

# ===== BUILD REPORT =====
report = pd.DataFrame(results)
report.to_csv('data_quality_report.csv', index=False)

# Overall score per dimension
dim_summary = report.groupby('dimension').agg(
    avg_score=('quality_score_pct','mean'),
    total_failed=('records_failed','sum')
).round(2).reset_index()
dim_summary.to_csv('dimension_summary.csv', index=False)

overall = round(report['quality_score_pct'].mean(), 2)

print("="*60)
print("DATA QUALITY REPORT — Customer & Transaction Domain")
print("="*60)
print(report.to_string(index=False))
print("\n" + "="*60)
print("QUALITY BY DIMENSION")
print("="*60)
print(dim_summary.to_string(index=False))
print(f"\nOVERALL DATA QUALITY SCORE: {overall}%")

# Save metadata / data dictionary
data_dict = {
    "domain": "Retail Banking — Customer & Transactions",
    "generated": datetime.now().strftime("%Y-%m-%d"),
    "sources": {
        "customers_raw.csv": "CRM system (customer master data)",
        "transactions_raw.csv": "Core banking system (transaction records)"
    },
    "data_lineage": {
        "transactions.customer_id": "FK -> customers.customer_id (master)",
        "note": "Orphan transactions indicate a broken lineage link requiring remediation"
    },
    "overall_score": overall
}
with open('data_dictionary.json','w') as f:
    json.dump(data_dict, f, indent=2)
print("\nArtifacts written: data_quality_report.csv, dimension_summary.csv, data_dictionary.json")
