# test_preprocessor.py — Deterministic Assertion Suite
from decimal import Decimal
import io
from contextlib import redirect_stdout
from financial_preprocessor import (
    preprocess_record,
    run_batch,
    FinancialDataError,
    MissingLedgerFieldError,
    MalformedCurrencyError,
)


def run_tests():
    # 1. Valid record normalization check
    clean = preprocess_record(
        {"tx_id": "TX-01", "date": "16/12/2026", "currency": "usd", "amount": "$1,250.555"}
    )
    assert clean == {
        "tx_id": "TX-01",
        "date": "2026-12-16",
        "currency": "USD",
        "amount": Decimal("1250.56"),
    }

    # 1b. ISO-8601 date input pass-through check
    clean_iso = preprocess_record(
        {"tx_id": "TX-01B", "date": "2026-12-16", "currency": "usd", "amount": "840.255"}
    )
    assert clean_iso == {
        "tx_id": "TX-01B",
        "date": "2026-12-16",
        "currency": "USD",
        "amount": Decimal("840.26"),
    }

    # 2. Missing field exception & base-class inheritance check
    try:
        preprocess_record(
            {"tx_id": "TX-02", "date": "", "currency": "USD", "amount": "100.00"}
        )
        raise AssertionError("Expected MissingLedgerFieldError")
    except MissingLedgerFieldError as err:
        assert isinstance(err, FinancialDataError)

    # 2b. None / absent required field check
    try:
        preprocess_record({"tx_id": "TX-02B", "date": "16/12/2026", "currency": "USD"})
        raise AssertionError("Expected MissingLedgerFieldError")
    except MissingLedgerFieldError as err:
        assert isinstance(err, FinancialDataError)

    # 3. Malformed currency exception & exception chaining (__cause__) check
    try:
        preprocess_record(
            {"tx_id": "TX-03", "date": "16/12/2026", "currency": "USD", "amount": "$12.4.9"}
        )
        raise AssertionError("Expected MalformedCurrencyError")
    except MalformedCurrencyError as err:
        assert isinstance(err, FinancialDataError)
        assert err.__cause__ is not None

    # 3b. Invalid calendar date exception chaining check
    try:
        preprocess_record(
            {"tx_id": "TX-04", "date": "31/02/2026", "currency": "USD", "amount": "100.00"}
        )
        raise AssertionError("Expected MalformedCurrencyError")
    except MalformedCurrencyError as err:
        assert isinstance(err, FinancialDataError)
        assert err.__cause__ is not None

    # 4. Seeded 30-transaction batch determinism & metrics check (seed=42)
    with redirect_stdout(io.StringIO()):
        cleaned, summary, total_volume = run_batch(n_records=30, seed=42)
    assert len(cleaned) == 9
    assert summary == {"valid": 9, "currency_error": 9, "missing_field": 12}
    assert sum(summary.values()) == 30
    assert total_volume == Decimal("8462.94")

    print("All financial preprocessor assertions passed successfully.")


if __name__ == "__main__":
    run_tests()
