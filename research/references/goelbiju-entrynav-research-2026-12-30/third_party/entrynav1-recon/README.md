# entrynav1-recon (vendored)

This directory contains an unmodified copy of `en2_recon.py` from:

- Upstream: <https://github.com/ulascansenturk/entrynav1-recon>
- Commit: `64be0173667116aaabc847e93b79b62136a6672a`
- Retained license: [MIT](LICENSE), Copyright (c) 2026 Ulaşcan Şentürk
- File SHA-256: `4c6afd7370b67fd89b0aff86c857dd4b90b0a046a8b209bccffba079c75c0c69`

Upstream describes it as read-only ENET diagnostic reconnaissance for
HU_ENTRYNAV. It discovers the gateway, reads UDS identifiers from head unit
`0x63` and decodes the F101 SVK list. It does not code, flash or attempt
SecurityAccess.

Only the script and license are copied here. Upstream's sample findings and
vehicle data are intentionally not duplicated. The upstream owner retains
copyright in the script.

Example:

```sh
python3 third_party/entrynav1-recon/en2_recon.py \
  --out reports/private/en2_recon.json
```
