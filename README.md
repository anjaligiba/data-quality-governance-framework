# Data Quality & Governance Framework — Retail Banking Domain

A hands-on data management project demonstrating **data quality profiling, data lineage, and governance reporting** for a customer & transaction dataset — built to mirror the kind of work a Data Management Consultant performs within a bank.

---

## Project Overview

Banks rely on trustworthy data for decisions, reporting, and regulatory compliance. This project simulates a realistic retail-banking data environment with two source systems, profiles the data against **DAMA-DMBoK data quality dimensions**, identifies issues, maps data lineage, and produces a stakeholder-ready governance report.

**Business question:** *How healthy is our customer and transaction data, and where should remediation be prioritised?*

---

## Data Sources (simulated)

| Source | System | Records |
|--------|--------|---------|
| `customers_raw.csv` | CRM (customer master) | ~2,040 |
| `transactions_raw.csv` | Core banking | ~6,000 |

Deliberate, realistic data quality issues were injected: missing values, invalid emails, malformed IBANs, future dates of birth, duplicate customers, negative amounts, and orphan transactions (broken lineage links).

---

## Data Quality Dimensions Assessed (DAMA-DMBoK)

| Dimension | Example Rule |
|-----------|--------------|
| **Completeness** | Email & channel must not be null |
| **Validity** | Email format, IBAN length, DOB in the past, positive amounts |
| **Uniqueness** | Customer ID must be unique (no duplicates) |
| **Consistency** | Currency must be in the approved list |
| **Integrity (Lineage)** | Every transaction must link to a valid customer |

---

## Key Findings

- **Overall data quality score: 96.4%**
- **Completeness is the weakest dimension (91.6%)** — driven by 1,182 transactions with a missing channel and 115 customers without an email.
- **133 orphan transactions** reference customers not in the master — a **broken data lineage link** requiring remediation.
- **40 duplicate customer records** undermine the "single source of truth".
- 53 customers have an **impossible future date of birth**, and 63 emails are malformed.

---

## Recommendations (Governance Actions)

1. **Enforce completeness at point of entry** — make channel and email mandatory fields in source systems.
2. **Fix the lineage break** — investigate the 133 orphan transactions with the core banking team; add a referential-integrity check at ingestion.
3. **Deduplicate the customer master** — implement a matching rule on name + DOB + IBAN.
4. **Add validation rules** — reject future DOBs and malformed IBAN/email at capture.
5. **Stand up a recurring data quality scorecard** — track these dimensions monthly and report to Finance & Risk stakeholders.

---

## Tech Stack

- **Python** (pandas, numpy) — data profiling engine
- **Matplotlib** — governance dashboard
- **CSV / JSON** — data dictionary & lineage metadata

---

## Files

| File | Purpose |
|------|---------|
| `generate_data.py` | Creates the simulated messy banking dataset |
| `data_quality_check.py` | Runs the DAMA quality checks & scores them |
| `dashboard.py` | Builds the visual quality dashboard |
| `data_quality_report.csv` | Full rule-level results |
| `dimension_summary.csv` | Scores aggregated by dimension |
| `data_dictionary.json` | Metadata & lineage map |
| `dashboard.png` | Visual summary dashboard |

---

## What This Demonstrates

This project maps directly to core data management consulting skills: **data quality management, data lineage, requirements analysis, regulatory awareness, and stakeholder storytelling** — translating raw data into clear, prioritised actions.

*Built by Anjali Balan — Rotterdam, Netherlands*
