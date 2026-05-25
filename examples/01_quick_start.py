"""
Quick-start example: login, check dashboard, list urgent domains.

Usage:
    python examples/01_quick_start.py
"""
import os
from certwarden import CertWardenClient

BASE_URL = os.getenv("CERTWARDEN_URL", "https://app.certwarden.com")
EMAIL    = os.getenv("CERTWARDEN_EMAIL", "you@example.com")
PASSWORD = os.getenv("CERTWARDEN_PASSWORD", "your-password")


def main():
    with CertWardenClient(base_url=BASE_URL) as cw:
        # Authenticate — the returned token is stored automatically
        cw.auth.login(EMAIL, PASSWORD)
        print("Logged in ✓")

        # Dashboard summary
        stats = cw.dashboard.get()
        print(f"\nAccount summary:")
        print(f"  Clients:   {stats.total_clients}")
        print(f"  Domains:   {stats.total_domains}")
        print(f"  Healthy:   {stats.healthy}")
        print(f"  Expiring soon:    {stats.expiring_soon}")
        print(f"  Expiring critical: {stats.expiring_critical}")
        print(f"  Expired:   {stats.expired}")
        print(f"  Errors:    {stats.error}")

        # Urgent domains
        if stats.urgent_domains:
            print(f"\n⚠  Urgent domains ({len(stats.urgent_domains)}):")
            for d in stats.urgent_domains:
                ssl_info = (
                    f"SSL {d.ssl_status} ({d.ssl_days_remaining}d)"
                    if d.ssl_days_remaining is not None
                    else f"SSL {d.ssl_status}"
                )
                print(f"  [{d.overall_status.upper():18}] {d.domain_name}  — {ssl_info}")
        else:
            print("\n✓ No urgent domains")


if __name__ == "__main__":
    main()
