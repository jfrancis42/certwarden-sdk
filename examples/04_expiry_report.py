"""
Example: print a report of all domains expiring within N days.
Useful as a cron job or Slack/email alert script.

Usage:
    CERTWARDEN_API_KEY=ds_xxx EXPIRY_DAYS=30 python examples/04_expiry_report.py
"""
import os
import sys
from certwarden import CertWardenClient, Domain

BASE_URL     = os.getenv("CERTWARDEN_URL", "https://app.certwarden.com")
API_KEY      = os.environ["CERTWARDEN_API_KEY"]
EXPIRY_DAYS  = int(os.getenv("EXPIRY_DAYS", "30"))


def classify(domain: Domain) -> list[str]:
    issues = []
    if domain.ssl_days_remaining is not None and domain.ssl_days_remaining <= EXPIRY_DAYS:
        issues.append(f"SSL expires in {domain.ssl_days_remaining}d")
    if domain.reg_days_remaining is not None and domain.reg_days_remaining <= EXPIRY_DAYS:
        issues.append(f"Registration expires in {domain.reg_days_remaining}d")
    if domain.ssl_status in ("expired", "expiring_critical"):
        if domain.ssl_days_remaining is None:
            issues.append(f"SSL {domain.ssl_status}")
    if domain.blacklist_status == "listed":
        issues.append(f"BLACKLISTED on: {', '.join(domain.blacklist_listed_on or [])}")
    if domain.safe_browsing_status == "flagged":
        issues.append("Google Safe Browsing FLAGGED")
    return issues


def main():
    with CertWardenClient(base_url=BASE_URL, api_key=API_KEY) as cw:
        all_domains = cw.domains.list_all()

    problems: list[tuple[str, list[str]]] = []
    for d in all_domains:
        issues = classify(d)
        if issues:
            problems.append((d.domain_name, issues))

    if not problems:
        print(f"✓ No domains expiring within {EXPIRY_DAYS} days or with active issues.")
        sys.exit(0)

    print(f"⚠  {len(problems)} domain(s) need attention (threshold: {EXPIRY_DAYS} days):\n")
    for hostname, issues in sorted(problems):
        print(f"  {hostname}")
        for issue in issues:
            print(f"    • {issue}")

    sys.exit(1)   # non-zero for CI/cron alert pipelines


if __name__ == "__main__":
    main()
