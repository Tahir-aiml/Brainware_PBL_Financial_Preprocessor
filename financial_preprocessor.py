from datetime import datetime
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
import random


class FinancialDataError(Exception):
    """Base exception for all financial ledger preprocessing failures."""


class MissingLedgerFieldError(FinancialDataError):
    """Raised when a mandatory accounting field is missing or blank."""


class MalformedCurrencyError(FinancialDataError):
    """Raised when an amount or date cannot be parsed into valid financial types."""


def generate_raw_ledger(n_records=30):
    """Simulate raw incoming financial ledger rows with controlled fault injection."""
    ledger = []
    for idx in range(1, n_records + 1):
        tx_id = f"TX-{1000 + idx}"
        outcome = random.choice(["valid", "bad_currency", "missing_field"])
        if outcome == "valid":
            raw_amt = random.choice(["$1,250.50", "840.255", "$99.90", "3,410.00"])
            ledger.append(
                {
                    "tx_id": tx_id,
                    "date": "16/12/2026",
                    "currency": "USD",
                    "amount": raw_amt,
                }
            )
        elif outcome == "bad_currency":
            bad_amt = random.choice(["$12.4.99", "USD_ERR", "N/A", "--45.00"])
            ledger.append(
                {
                    "tx_id": tx_id,
                    "date": "16/12/2026",
                    "currency": "USD",
                    "amount": bad_amt,
                }
            )
        else:
            ledger.append(
                {
                    "tx_id": tx_id,
                    "date": "",
                    "currency": "USD",
                    "amount": "500.00",
                }
            )
    return ledger


def _parse_iso_date(raw_date):
    """Parse DD/MM/YYYY or YYYY-MM-DD date string into canonical ISO-8601 format."""
    cleaned = str(raw_date).strip()
    try:
        return datetime.strptime(cleaned, "%d/%m/%Y").strftime("%Y-%m-%d")
    except ValueError:
        return datetime.strptime(cleaned, "%Y-%m-%d").strftime("%Y-%m-%d")


def preprocess_record(row):
    """Validate mandatory fields and normalize amount (Decimal) and date (ISO-8601)."""
    for field in ("tx_id", "date", "currency", "amount"):
        val = row.get(field)
        if val is None or str(val).strip() == "":
            raise MissingLedgerFieldError(
                f"[{row.get('tx_id', 'UNKNOWN')}] Missing field: '{field}'"
            )

    sanitized_amt = str(row["amount"]).strip().replace("$", "").replace(",", "")
    try:
        parsed_amount = Decimal(sanitized_amt).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        )
        parsed_date = _parse_iso_date(row["date"])
    except (InvalidOperation, ValueError) as err:
        raise MalformedCurrencyError(
            f"[{row['tx_id']}] Invalid monetary/date format '{row['amount']}': {err}"
        ) from err

    return {
        "tx_id": str(row["tx_id"]).strip(),
        "date": parsed_date,
        "currency": str(row["currency"]).strip().upper(),
        "amount": parsed_amount,
    }


def run_batch(n_records=30, seed=42):
    """Run seeded ledger generation and defensive batch preprocessing."""
    random.seed(seed)
    rows = generate_raw_ledger(n_records)
    summary = {"valid": 0, "currency_error": 0, "missing_field": 0}
    total_volume = Decimal("0.00")
    cleaned_records = []

    for row in rows:
        try:
            clean = preprocess_record(row)
            summary["valid"] += 1
            total_volume += clean["amount"]
            cleaned_records.append(clean)
            print(
                f"{clean['tx_id']}: VALID -> {clean['date']} | "
                f"{clean['currency']} {clean['amount']}"
            )
        except MissingLedgerFieldError as err:
            summary["missing_field"] += 1
            print(f"QUARANTINE (MISSING) -> {err}")
        except MalformedCurrencyError as err:
            summary["currency_error"] += 1
            print(f"QUARANTINE (FORMAT) -> {err}")

    print(f"Summary: {summary} | Cleaned Total Volume: USD {total_volume}")
    return cleaned_records, summary, total_volume


if __name__ == "__main__":
    run_batch()
