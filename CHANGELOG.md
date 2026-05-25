# Changelog

All notable changes to the CertWarden Python SDK are documented here.

This project follows [Semantic Versioning](https://semver.org/) and
[Keep a Changelog](https://keepachangelog.com/) conventions.

---

## [Unreleased]

## [0.1.0] — 2024-01-15

### Added

- Initial release of the CertWarden Python SDK.
- `CertWardenClient` — synchronous HTTP client backed by `httpx`.
  - Bearer token and API key authentication.
  - Automatic token storage after `auth.login()` / `auth.register()`.
  - Context-manager support (`with CertWardenClient(...) as cw:`).
- **`auth`** resource — `register`, `login`, `me`, `update_me`,
  `change_password`, `upload_logo`, `delete_logo`.
- **`clients`** resource — full CRUD, portal token management (Agency),
  status page configuration (Agency).
- **`domains`** resource — full CRUD, manual check trigger, DNS change log,
  historical snapshots (Pro/Agency), subdomain discovery.
- **`dashboard`** resource — account-wide aggregate statistics and
  urgent-domains list.
- **`api_keys`** resource — list, create, delete (Pro/Agency).
- **`import_domains`** resource — CSV file, Cloudflare API token,
  Namecheap API key (Pro/Agency).
- **`team`** resource — member management and invitation flow (Agency).
- **`portal`** resource — read-only client portal by magic-link token.
- **`status`** resource — public white-label status page by slug.
- **`reports`** resource — branded PDF download with optional file save.
- Typed dataclass models for all response objects, with `from_dict` factories.
- Typed exception hierarchy:
  `CertWardenError` → `AuthenticationError`, `PermissionError`,
  `NotFoundError`, `ValidationError`, `RateLimitError`, `ServerError`,
  `TransportError`.
- Comprehensive test suite (100+ tests) using `respx` for HTTP mocking.
- Example scripts in `examples/`.

[Unreleased]: https://github.com/certwarden/certwarden-python/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/certwarden/certwarden-python/releases/tag/v0.1.0
