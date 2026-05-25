"""
Example: bulk-import domains from a Cloudflare account, then download a PDF report.
Pro/Agency tier required.

Usage:
    CERTWARDEN_API_KEY=ds_xxx CF_TOKEN=yyy python examples/05_bulk_import_and_report.py
"""
import os
from pathlib import Path
from certwarden import CertWardenClient

BASE_URL   = os.getenv("CERTWARDEN_URL", "https://app.certwarden.com")
API_KEY    = os.environ["CERTWARDEN_API_KEY"]
CF_TOKEN   = os.environ["CF_TOKEN"]          # Cloudflare Zone:Read API token
CLIENT_ID  = int(os.getenv("CLIENT_ID", "1"))
REPORT_OUT = os.getenv("REPORT_PDF", "report.pdf")


def main():
    with CertWardenClient(base_url=BASE_URL, api_key=API_KEY) as cw:
        # Import all Cloudflare zones into the target client
        print(f"Importing domains from Cloudflare into client {CLIENT_ID}…")
        result = cw.import_domains.from_cloudflare(CLIENT_ID, CF_TOKEN)
        print(
            f"  Imported: {result.imported}  "
            f"Skipped: {result.skipped}  "
            f"Errors: {len(result.errors)}"
        )
        if result.errors:
            print("  Errors:")
            for e in result.errors:
                print(f"    • {e}")

        # Download a branded PDF report for the client
        print(f"\nDownloading PDF report to {REPORT_OUT}…")
        cw.reports.download(CLIENT_ID, save_path=REPORT_OUT)
        size_kb = Path(REPORT_OUT).stat().st_size // 1024
        print(f"  Saved {size_kb} KB → {REPORT_OUT}")


if __name__ == "__main__":
    main()
