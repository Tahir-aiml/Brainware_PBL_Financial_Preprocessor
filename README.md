# Financial Data Preprocessor

A standard-library Python 3 pipeline for financial ledger validation, normalization, and custom exception handling, built for the Brainware University B.Tech CSE (AI & ML) Lab Assignment (**Course Code: BTA38101** — Topic 22).

## Overview

Raw financial feeds often arrive with embedded formatting symbols (`$`, commas), inconsistent date strings, or missing mandatory fields. This project demonstrates defensive ETL preprocessing using only Python's standard library (`decimal`, `datetime`, `random`) without external datasets or third-party dependencies.

### Key Features

- **Custom Exception Hierarchy**:
  - `FinancialDataError(Exception)` — shared base class for uniform fault catching.
  - `MissingLedgerFieldError(FinancialDataError)` — raised when any mandatory field (`tx_id`, `date`, `currency`, `amount`) is `None` or blank.
  - `MalformedCurrencyError(FinancialDataError)` — raised when monetary amounts or calendar dates fail strict parsing.
- **Exception Chaining (PEP 3134)**: Preserves low-level `decimal.InvalidOperation` and `ValueError` root causes via `raise ... from err`.
- **Exact Base-10 Arithmetic**: Uses `decimal.Decimal` quantized to `0.01` with `ROUND_HALF_UP` to prevent binary floating-point rounding drift.
- **ISO-8601 Date Normalization**: Parses `DD/MM/YYYY` (and `YYYY-MM-DD`) into canonical `YYYY-MM-DD` strings.
- **Seeded Synthetic Ledger (`seed=42`)**: `generate_raw_ledger(30)` deterministically injects valid records, malformed currency tokens, and missing-field entries so batch processing continues uninterrupted.

## Directory Structure

```text
Brainware_PBL_Financial_Preprocessor/
|-- financial_preprocessor.py   # Core preprocessor, custom exceptions & seeded simulator
|-- test_preprocessor.py        # Assert-based unit tests for valid & error branches
|-- server.py                   # Standard-library HTTP server (string-based API)
|-- index.html                  # Minimal web interface
|-- sample_output.txt           # Recorded 30-transaction console execution log
`-- README.md                   # Project overview and usage instructions
```

## Execution Guide

Ensure Python 3.10 or newer is installed. From inside `Brainware_PBL_Financial_Preprocessor/`:

1. Run the 30-transaction preprocessing pipeline:
   ```bash
   python financial_preprocessor.py
   ```
2. Run the assert-based verification suite:
   ```bash
   python test_preprocessor.py
   ```
3. Launch the minimal web interface:
   ```bash
   python server.py
   ```
   Then open `http://127.0.0.1:8000` in your browser.

## Expected Test Output

```text
All financial preprocessor assertions passed successfully.
```
