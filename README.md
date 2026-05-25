# CertWarden Python SDK

[![CI](https://github.com/certwarden/certwarden-python/actions/workflows/ci.yml/badge.svg)](https://github.com/certwarden/certwarden-python/actions/workflows/ci.yml)
[![PyPI](https://img.shields.io/pypi/v/certwarden)](https://pypi.org/project/certwarden/)
[![Python](https://img.shields.io/pypi/pyversions/certwarden)](https://pypi.org/project/certwarden/)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

Typed, synchronous Python client for the [CertWarden](https://certwarden.app) domain
and SSL/TLS certificate monitoring API.

---

## Features

- **Full API coverage** — auth, clients, domains, dashboard, API keys, import, team,
  portal, status pages, and PDF reports.
- **Typed models** — all responses deserialize into Python dataclasses with
  proper `datetime` fields. No raw dict juggling.
- **Typed exceptions** — `AuthenticationError`, `PermissionError`, `NotFoundError`,
  `ValidationError`, `RateLimitError`, `ServerError`, `TransportError`.
- **Zero magic** — plain synchronous `httpx` under the hood. No frameworks, no
  event loops required.
- **Context-manager support** — `with CertWardenClient(...) as cw:` for clean resource cleanup.

---

## Requirements

- Python 3.9 or later
- `httpx >= 0.24`

---

## Installation

```bash
pip install certwarden
```

---

## Authentication

### Email/password (interactive scripts)

```python
from certwarden import CertWardenClient

cw = CertWardenClient(base_url="https://app.certwarden.com")
cw.auth.login("you@example.com", "your-password")
# Token is stored automatically; all subsequent calls are authenticated.
```

### API key (CI pipelines, Pro/Agency tier)

```python
import os
from certwarden import CertWardenClient

cw = CertWardenClient(
    base_url="https://app.certwarden.com",
    api_key=os.environ["CERTWARDEN_API_KEY"],
)
```

---

## Quick-start

```python
from certwarden import CertWardenClient

with CertWardenClient(base_url="https://app.certwarden.com") as cw:
    cw.auth.login("you@example.com", "password")

    # Dashboard summary
    stats = cw.dashboard.get()
    print(f"{stats.total_domains} domains · {stats.expired} expired · {stats.error} errors")

    # Iterate clients → domains
    for client in cw.clients.list():
        print(f"\n{client.name}")
        for domain in cw.domains.list(client.id):
            print(
                f"  {domain.domain_name:40}  "
                f"SSL {domain.ssl_days_remaining}d  "
                f"[{domain.overall_status}]  "
                f"Grade {domain.security_grade or '?'}"
            )

    # Trigger a manual re-check
    domain = cw.domains.trigger_check(domain_id=42)
    print(f"Check triggered — status: {domain.overall_status}")
```

---

## Resources

### `cw.auth`

| Method | Description |
|--------|-------------|
| `register(email, password, name=None)` | Create account; returns `TokenResponse` |
| `login(email, password)` | Authenticate; stores token |
| `me()` | Returns `User` |
| `update_me(**kwargs)` | Partial update of profile |
| `change_password(current, new)` | Change password |
| `upload_logo(file_path)` | Upload PNG/JPEG logo |
| `delete_logo()` | Remove logo |

### `cw.clients`

| Method | Description |
|--------|-------------|
| `list()` | All clients |
| `get(client_id)` | Single client |
| `create(name, ...)` | New client |
| `update(client_id, ...)` | Partial update |
| `delete(client_id)` | Delete client + domains |
| `create_portal_token(client_id)` | Generate magic link (Agency) |
| `delete_portal_token(client_id)` | Revoke token (Agency) |
| `update_status_page(client_id, ...)` | Configure status page (Agency) |

### `cw.domains`

| Method | Description |
|--------|-------------|
| `list(client_id)` | Domains for a client |
| `list_all()` | All domains account-wide |
| `get(domain_id)` | Single domain (all check fields) |
| `create(client_id, domain_name, ...)` | Add domain + trigger check |
| `update(domain_id, ...)` | Update notes |
| `delete(domain_id)` | Delete domain |
| `trigger_check(domain_id)` | Force an immediate re-check |
| `get_dns_changes(domain_id)` | DNS change log |
| `get_history(domain_id, days=90)` | Historical snapshots (Pro/Agency) |
| `get_subdomains(domain_id)` | Subdomain discovery results |

### `cw.dashboard`

| Method | Description |
|--------|-------------|
| `get()` | `DashboardStats` with aggregate counts + urgent domains |

### `cw.api_keys` *(Pro/Agency)*

| Method | Description |
|--------|-------------|
| `list()` | All API keys |
| `create(name)` | New key — **full key only shown here** |
| `delete(key_id)` | Deactivate key |

### `cw.import_domains` *(Pro/Agency)*

| Method | Description |
|--------|-------------|
| `from_csv(client_id, file_path)` | Import from CSV file |
| `from_cloudflare(client_id, api_token, zone_id=None)` | Import from Cloudflare |
| `from_namecheap(client_id, api_key, api_user, client_ip=None)` | Import from Namecheap |

### `cw.team` *(Agency)*

| Method | Description |
|--------|-------------|
| `list_members()` | All team members |
| `update_member_role(member_id, role)` | Change role (`admin`/`viewer`) |
| `remove_member(member_id)` | Remove from team |
| `invite(email, role="viewer")` | Send invite email |
| `list_invitations()` | Pending invitations |
| `revoke_invitation(invitation_id)` | Cancel invite |

### `cw.portal`

| Method | Description |
|--------|-------------|
| `get(token)` | Read-only portal view by magic-link token (no auth required) |

### `cw.status`

| Method | Description |
|--------|-------------|
| `get(slug)` | Public status page by slug (no auth required) |

### `cw.reports`

| Method | Description |
|--------|-------------|
| `download(client_id, save_path=None)` | Download branded PDF; returns bytes |

---

## Error handling

```python
from certwarden import (
    CertWardenClient,
    AuthenticationError,
    PermissionError,
    NotFoundError,
    RateLimitError,
)

cw = CertWardenClient(base_url="https://app.certwarden.com")

try:
    cw.auth.login("wrong@example.com", "bad-password")
except AuthenticationError as e:
    print(f"Bad credentials: {e.detail}")

try:
    cw.domains.get(999999)
except NotFoundError as e:
    print(f"Domain not found (HTTP {e.status_code})")

try:
    cw.api_keys.create("CI")     # raises on Free tier
except PermissionError as e:
    print("API keys require Pro/Agency tier")
```

All SDK exceptions inherit from `CertWardenError` and carry `.status_code` and
`.detail` attributes.

---

## Tiers

| Feature | Free | Pro | Agency |
|---------|------|-----|--------|
| Domain limit | 5 | Unlimited | Unlimited |
| Client limit | 1 | Unlimited | Unlimited |
| API keys | ❌ | ✅ | ✅ |
| Bulk import | ❌ | ✅ | ✅ |
| Historical snapshots | ❌ | ✅ | ✅ |
| Team seats | ❌ | ❌ | ✅ |
| Client portal | ❌ | ❌ | ✅ |
| Public status pages | ❌ | ❌ | ✅ |

---

## Examples

See [`examples/`](examples/) for ready-to-run scripts:

| Script | What it shows |
|--------|--------------|
| `01_quick_start.py` | Login, dashboard, urgent domains |
| `02_api_key_auth.py` | API key auth, iterate all domains |
| `03_add_domains_and_monitor.py` | Create client, add domains, poll checks |
| `04_expiry_report.py` | Expiry report suitable for cron / CI |
| `05_bulk_import_and_report.py` | Cloudflare import + PDF download |

---

## Development

```bash
git clone https://github.com/certwarden/certwarden-python
cd certwarden-python
pip install -e ".[dev]"

# Run tests
pytest

# Run tests with coverage
pytest --cov=certwarden --cov-report=term-missing
```

---

## License

MIT — see [LICENSE](LICENSE).
