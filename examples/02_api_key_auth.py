"""
Example: authenticate with an API key (Pro/Agency tier) instead of email/password.
Useful for CI pipelines, cron jobs, and non-interactive scripts.

Usage:
    CERTWARDEN_API_KEY=ds_xxxx python examples/02_api_key_auth.py
"""
import os
from certwarden import CertWardenClient

BASE_URL = os.getenv("CERTWARDEN_URL", "https://app.certwarden.com")
API_KEY  = os.environ["CERTWARDEN_API_KEY"]   # fail fast if missing


def main():
    # Pass api_key= instead of calling auth.login()
    with CertWardenClient(base_url=BASE_URL, api_key=API_KEY) as cw:
        me = cw.auth.me()
        print(f"Authenticated as: {me.email} (tier: {me.tier})")

        for client in cw.clients.list():
            print(f"\nClient: {client.name}")
            domains = cw.domains.list(client.id)
            for d in domains:
                grade = d.security_grade or "?"
                print(
                    f"  {d.domain_name:40s}  "
                    f"SSL:{d.ssl_days_remaining or '?':>4} d  "
                    f"Reg:{d.reg_days_remaining or '?':>4} d  "
                    f"Grade:{grade}  "
                    f"[{d.overall_status}]"
                )


if __name__ == "__main__":
    main()
