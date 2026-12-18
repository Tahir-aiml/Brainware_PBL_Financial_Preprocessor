from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path

from financial_preprocessor import (
    FinancialDataError,
    MalformedCurrencyError,
    MissingLedgerFieldError,
    preprocess_record,
)

BASE_DIR = Path(__file__).resolve().parent
INDEX_PATH = BASE_DIR / "index.html"


def parse_record_string(raw_text):
    """Parse a 4-line string payload into a ledger row dictionary using string ops."""
    normalized_text = raw_text.replace("\r\n", "\n").replace("\r", "\n")
    parts = normalized_text.split("\n")
    padded = (parts + ["", "", "", ""])[:4]
    return {
        "tx_id": padded[0].strip(),
        "date": padded[1].strip(),
        "currency": padded[2].strip(),
        "amount": padded[3].strip(),
    }


def evaluate_row(row):
    """Run preprocess_record on a single row and return a structured result dict."""
    try:
        cleaned = preprocess_record(row)
        return {
            "status": "VALID",
            "tx_id": cleaned["tx_id"],
            "normalized": {
                "tx_id": cleaned["tx_id"],
                "date": cleaned["date"],
                "currency": cleaned["currency"],
                "amount": str(cleaned["amount"]),
            },
            "message": f"{cleaned['date']} | {cleaned['currency']} {cleaned['amount']}",
            "error_type": None,
            "cause": None,
        }
    except MissingLedgerFieldError as err:
        return {
            "status": "QUARANTINE (MISSING)",
            "tx_id": row.get("tx_id") or "UNKNOWN",
            "normalized": None,
            "message": str(err),
            "error_type": type(err).__name__,
            "cause": None,
        }
    except MalformedCurrencyError as err:
        return {
            "status": "QUARANTINE (FORMAT)",
            "tx_id": row.get("tx_id") or "UNKNOWN",
            "normalized": None,
            "message": str(err),
            "error_type": type(err).__name__,
            "cause": repr(err.__cause__) if err.__cause__ else None,
        }
    except FinancialDataError as err:
        return {
            "status": "QUARANTINE",
            "tx_id": row.get("tx_id") or "UNKNOWN",
            "normalized": None,
            "message": str(err),
            "error_type": type(err).__name__,
            "cause": None,
        }


class PreprocessorHandler(BaseHTTPRequestHandler):
    """Minimal HTTP handler serving the UI and string-based preprocessing endpoint."""

    def _send_bytes(self, status_code, content_type, data):
        self.send_response(status_code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _send_json(self, status_code, payload):
        body = json.dumps(payload).encode("utf-8")
        self._send_bytes(status_code, "application/json; charset=utf-8", body)

    def do_GET(self):
        path = self.path.split("?", 1)[0]
        if path in ("/", "/index.html"):
            if not INDEX_PATH.exists():
                self._send_bytes(404, "text/plain; charset=utf-8", b"index.html not found")
                return
            self._send_bytes(200, "text/html; charset=utf-8", INDEX_PATH.read_bytes())
            return

        self._send_json(404, {"error": "Not found"})

    def do_POST(self):
        path = self.path.split("?", 1)[0]
        if path != "/api/preprocess":
            self._send_json(404, {"error": "Not found"})
            return

        length = int(self.headers.get("Content-Length", "0") or "0")
        raw_body = self.rfile.read(length).decode("utf-8", errors="replace")
        row = parse_record_string(raw_body)
        self._send_json(200, evaluate_row(row))

    def log_message(self, format, *args):
        pass


def main(host="127.0.0.1", port=8000):
    server = ThreadingHTTPServer((host, port), PreprocessorHandler)
    print(f"Financial Data Preprocessor running at http://{host}:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
