# Security and data handling

This repository exists to share the CarPlay engineering work without
publishing firmware, credentials or vehicle-specific data.

## Never publish

- Firmware images, extracted file systems, stock BMW software, libraries,
  applications, or patched derivatives of stock binaries.
- MFi certificates or private keys, pairing records, tokens, API keys,
  passwords, password hashes or root credentials.
- VINs, phone identifiers, UDIDs, serial numbers, IP or MAC addresses from a
  real car or phone, private personal contact details or emails, home
  directory paths, or raw uncurated session logs, state dumps and diagnostic
  evidence. Curated, sanitized excerpts explicitly published under `research/`
  are allowed; their rules and residual scan are documented in
  `research/SANITIZATION.md`.
- Anything whose license is unclear or incompatible with GPL-3.0-only.

The published tools read credentials only from the environment or from the
operator at runtime (`ENTRYNAV_ROOT_PASSWORD` for the EVFS finalize and SSH
installer tools). Operator-supplied EVFS material (`l3keys/`, `exploit/stock/`)
is git-ignored. Keep passwords, hashes, keys and tokens out of Git, shell
history, issues and logs.

## Working with the car

The EVFS exploit flashes firmware; the other tools can write vehicle coding,
install services and change network configuration. Use them only on hardware
you own or are explicitly authorized to service. Keep a charger connected, take
backups, and have a recovery path before flashing or running the tools. The
software-decoder chain stages files under `/tmp` and is not persistent; the
watchdog is a test cleanup aid, not a recovery product.

## Reporting

If you find credentials, personal data, firmware or other excluded material
in this repository, do not open a public issue with the contents. Report it
privately to the repository maintainers (for example, through a GitHub
security advisory) with the path and a short description, and allow time for
removal before any public disclosure.
