"""
Example: create a client, add domains, wait for checks, print a summary.
Demonstrates the create → poll → read pattern.

Usage:
    python examples/03_add_domains_and_monitor.py
"""
import os
import time
from certwarden import CertWardenClient

BASE_URL = os.getenv("CERTWARDEN_URL", "https://app.certwarden.com")
EMAIL    = os.getenv("CERTWARDEN_EMAIL", "you@example.com")
PASSWORD = os.getenv("CERTWARDEN_PASSWORD", "your-password")

DOMAINS = [
    "example.com",
    "github.com",
    "python.org",
]


def wait_for_check(cw: CertWardenClient, domain_id: int, timeout: int = 120) -> None:
    """Poll until the domain's overall_status is no longer 'unknown'."""
    deadline = time.time() + timeout
    while time.time() < deadline:
        d = cw.domains.get(domain_id)
        if d.overall_status != "unknown":
            return
        time.sleep(3)
    print(f"  (timed out waiting for check on domain {domain_id})")


def main():
    with CertWardenClient(base_url=BASE_URL) as cw:
        cw.auth.login(EMAIL, PASSWORD)

        # Create a throwaway client for this demo
        client = cw.clients.create(
            "SDK Demo Client",
            contact_email=EMAIL,
            notes="Created by 03_add_domains_and_monitor.py",
        )
        print(f"Created client: {client.name} (id={client.id})")

        created_ids = []
        for hostname in DOMAINS:
            d = cw.domains.create(client.id, hostname)
            created_ids.append(d.id)
            print(f"  Added {hostname} (id={d.id}, status={d.overall_status})")

        print("\nWaiting for background checks to complete…")
        for domain_id in created_ids:
            wait_for_check(cw, domain_id)

        print("\nResults:")
        print(f"{'Domain':40} {'Overall':15} {'SSL':10} {'Reg':10} Grade")
        print("-" * 90)
        for domain_id in created_ids:
            d = cw.domains.get(domain_id)
            ssl = (
                f"{d.ssl_days_remaining}d ({d.ssl_status})"
                if d.ssl_days_remaining is not None
                else d.ssl_status
            )
            reg = (
                f"{d.reg_days_remaining}d ({d.reg_status})"
                if d.reg_days_remaining is not None
                else d.reg_status
            )
            print(
                f"{d.domain_name:40} {d.overall_status:15} {ssl:20} {reg:20}"
                f" {d.security_grade or '?'}"
            )

        # Cleanup
        print(f"\nDeleting client {client.name}…")
        cw.clients.delete(client.id)
        print("Done.")


if __name__ == "__main__":
    main()
