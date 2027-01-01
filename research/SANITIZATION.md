# Sanitization and publication scan

This archive was generated on 2027-01-01 from the read-only working tree of
`carplay-f31-entrynav` (state 2026-12-31) and selected files of
`automotive/jobs/2026-12-30_f31-car26-bootstrap`. No credential values are
reproduced in this document.

## Redactions applied before writing

Counts are replacement occurrences across all 1,066 imported files. A file can
contain several categories.

| Category | Occurrences | Replacement |
|---|---:|---|
| Root cleartext password | 36 | `[REDACTED-ROOT-PASSWORD]` |
| Root DES crypt hash | 205 | `[REDACTED-ROOT-HASH]` |
| Other `$1$`/`$5$`/`$6$`/`$8$` password hashes | 13 | `[REDACTED-PASSWORD-HASH]` |
| DLT temporary root password | 2 | `[REDACTED-DLT-TEMP-PASSWORD]` |
| Hardcoded password literals | 2 | `[REDACTED-PASSWORD]` |
| Password values after `password:` / `password=` (incl. two alternatives and one web-page snippet) | 13 | `[REDACTED-PASSWORD]` |
| Email addresses | 102 | `[email-redacted]` |
| Host workspace prefix | 46 | `$WORKSPACE` |
| macOS user-home paths (`<home>/...`) | 77 | `$HOME` |
| host temporary paths below the private temp directory | 67 | `/tmp` |
| Windows user-profile paths | 8 | `%USERPROFILE%` |
| Local username / first name | 16 / 8 | `$USER` / `Operator` |
| MAC addresses | 87 | `XX:XX:XX:XX:XX:XX` |
| IPv4 private, link-local and CGNAT addresses | 1,147 | RFC 5737 documentation addresses (see below) |
| IPv6 link-local, ULA and global addresses | 228 | `2001:db8::x` (RFC 3849 documentation prefix) |
| Device/session UUIDs (e.g. generated AirPlay identities, filesystem UUIDs) | 14 | `[UUID-REDACTED]` |
| VIN-like strings (BMW group prefixes) | 10 | `WBA00000000000000` |
| Old 010-generation default root value (narrative) | 28 | `[REDACTED-USER]`/`[REDACTED-PASSWORD]` / `[REDACTED-PASSWORD]` |
| SSH public key blobs in old logs/tools | 9 | `[SSH-PUBLIC-KEY-REDACTED]` |

Additional rules:

- The pre-existing demo VIN in the root `installer/core.py` was replaced by the
  same placeholder. No other root final code was altered for redaction.
- `exploit/flic_stock/recovery/` (key material) and all `.pub` files are
  excluded. No private key, PEM private-key block, OpenSSH private key or
  certificate is present in the archive.
- `references/upstream-entry-carplay/` (5,208 files, including certificates,
  keys, vendored mbedTLS and third-party source), `references/ssh-host-keys-*`
  and `references/psdzdata-*` are excluded as complete trees.
- The source `secrets/` tree is not read into the archive at all.
- Only plain text and UTF-8 (or converted ISO-8859-1 text logs) is stored. No
  binary/PNG/PDF/ELF/image/archive/pyc/object file was imported.
- Public community handles and public source URLs remain for attribution.
  Public GitHub noreply addresses and `git@github.com` URLs are kept. Private
  email addresses are replaced. Existing vendor metadata already in the root
  `exploit/flic_stock/_vendor/` was not changed.

## Address and identifier placeholders

IPv4 replacements are deterministic documentation addresses, not real hosts:

| Original class | Stored as |
|---|---|
| first host of `192.168.0/24` (head-unit default) | `192.0.2.1` |
| second host of `192.168.0/24` (head-unit default) | `192.0.2.2` |
| other hosts of `192.168.0/24` | `192.0.2.x` (same last octet, 1..254) |
| other `192.168/16`, `10/8`, `172.16/12`, CGNAT `100.64/10` | `198.51.100.x` (same last octet, 1..254) |
| link-local `169.254/16` | `203.0.113.x` (same last octet, 1..254) |
| IPv6 link-local/ULA/global | `2001:db8::<last hextet>`; 9-hextet address:port logs become `2001:db8::1` |

Loopback `127.0.0.1`, `0.0.0.0`, netmasks (`255.255.255.0` etc.), multicast
protocol addresses, CIDR prefix notation such as `fe80::/10` / `fc00::/7`, and
RFC documentation ranges already present are retained. The pre-existing root
final files under `installer/` and `exploit/` still contain the documented
functional default head-unit and link-local addresses in the 192.168.0/24
and 169.254/16 ranges; these are defaults, not captured session addresses,
and were not rewritten.

MAC address placeholders are not real addresses. UUIDs are masked except for
public protocol/test constants (`e5f7a68d-...`, `11223344-...`,
`00000000-0000-4000-8000-000000000000`, Windows SDK interface GUIDs, public
Reddit flair IDs, an ANATEL document folder ID) and public GitHub
user-attachment URLs. SSH public keys that appeared in historical test logs
were redacted; public keys are not secrets but are omitted from the published
text.

## Scans performed on the generated tree

- Credential literals: zero occurrences of the root cleartext password, root
  DES hash, DLT temporary password or hardcoded test passwords in imported
  text; remaining `password: [REDACTED-...]` markers and code expressions
  (`password=self.password`, `Optional[str]`, `None`) are not secrets.
- PEM/private keys: zero; OpenSSH public key blobs: zero in imported files.
- Host paths: zero macOS user-home paths, zero host private-temp paths, zero
  `C:\Users\`; local username and first name: zero.
- Real session IPv4/IPv6: zero in imported files. The residual scanner finds
  only the pre-existing root final code defaults listed above.
- MAC addresses: zero real values in imported files (only the placeholder).
- UUIDs: zero non-allowlisted values in the repository tree.
- VIN: zero remaining real-looking BMW-prefix VINs; only the placeholder
  `WBA00000000000000` matches.
- Emails: zero in imported archive files; residual addresses are public
  third-party author addresses in the pre-existing root `exploit/flic_stock/_vendor/`
  code and two OpenSSH algorithm identifiers, not our data.
- SHA-256/SHA-1/MD5 hashes and fingerprint values in reports/evidence are
  retained as checksums of artifacts or reproducible observations; they are
  not credentials.
- Binary check: all 1,208 text files scanned in the repository are NUL-free
  UTF-8; the only file over 1 MB is the pre-existing root
  `installer/web/index.html` web UI asset. No binary was added under
  `research/`.
- Git objects were scanned after the knowledge commit; the commit tree and
  index contain no token, private key, root hash/password, real MAC/UUID/VIN
  or host path from this import.

## Residual limitations

- A few historical web captures and reference notes may contain public
  server addresses, public IPs, public URLs or public community handles. They
  were not treated as session identifiers. Private-address classes were
  rewritten as described above.
- Links into excluded binaries, third-party source trees, the source
  `secrets/` tree or old local paths cannot resolve; they are historical
  references, not missing archive content. See [EXCLUSIONS.md](EXCLUSIONS.md).
- Replacement is intentionally conservative: names/handles in the provenance
  narrative and URLs remain; private emails and machine paths do not.
