# SSH installer for the 130.026.001 software-decoder route

`carplay130.py` is the one-command helper for people who already have **root
SSH** on their EntryNav1 (usually with the head-unit root password). It
automates the sequence documented in
[../docs/REPRODUCE.md](../docs/REPRODUCE.md):

1. validate the third-party 130 native CarPlay bundle and the decoder binaries,
2. patch the daemon reproducibly (OMX ABI, input buffer count, 4 MB buffer),
3. upload everything to `/tmp/carplay130-sw` on the head unit,
4. add the temporary IPv6 `usb0` rules and start the daemon with the shim,
5. wait for the iPhone to reach `CarPlayStartSession`,
6. install the HMI plugin and restart `HMI.service`,
7. verify shim/plugin mappings, print status, or clean up again.

It changes only volatile files under `/tmp`, the HMI plugin directory, the HMI
service state and temporary firewall rules. It does **not** flash firmware,
change coding, install a persistent service, or touch `/aufs`.

## What you still need to supply

1. **The third-party 130.026.001 native CarPlay bundle directory** containing:
   - `entrynav_carplayd_entrynav`
   - `libEntryNavCarPlay.so`
   - `EntryNavCarPlay.manifest`
   - `CarPlay.xml`

   The binaries are not in this repository. The tool checks these hashes and
   refuses other files:

   | File | SHA-256 |
   |---|---|
   | `entrynav_carplayd_entrynav` | `43546736dfa797323bab3082f38487b52a093b50cd77cf75ae879308be561fbe` |
   | `libEntryNavCarPlay.so` | `4ea712edaf4d1f43e024f465e58b9522997663811417c6170752aacd8b5402ec` |

2. **`libnvomx.so` and `h264sb`** built from `decoder/` (see
   [../docs/SOFTWARE-DECODER.md](../docs/SOFTWARE-DECODER.md)). From the
   repository root, `ZIG_BIN=/path/to/zig ./decoder/build-all.sh` builds
   FFmpeg 7.1.1 and both binaries into `decoder/build/`. By default the tool
   looks there; pass `--decoder-dir`, `--libnvomx` or `--h264sb` to use other
   locations. The final offline-validated builds hashed to
   `879bcc399db0676fc543a716e17009f4deac6470827a50f977714562a0c92b35`
   (`libnvomx.so`) and
   `651da229abc346699988da7201eeb352c87190f0fa9e3a21559db37ec0a61de7`
   (`h264sb`). `h264sb` rebuilds byte-identically with the documented
   toolchain. A freshly built `libnvomx.so` normally has a different file hash
   because its debug sections contain the new source paths; in a verified
   rebuild all executable and writable sections were byte-identical. Pass
   `--allow-unverified-decoder` to accept your own rebuild after checking it;
   `decoder/build-all.sh` prints the right command.

3. Root SSH access to the head unit (password or key) and the system `ssh`
   client. Python 3.9 or newer is required locally.

## Quick start

```sh
# From the repository root. Keep the password out of shell history if possible:
read -rsp 'Head-unit root password: ' ENTRYNAV_ROOT_PASSWORD; echo
export ENTRYNAV_ROOT_PASSWORD

# Offline validation: checks bundle/decoder hashes and patches the daemon in a temp dir.
python3 ssh-install/carplay130.py check \
  --bundle /path/to/entrynav-carplay-130_026_001-armv7 \
  --decoder-dir /path/to/decoder/build

# Full run: stage, start, wait for the phone, install the HMI plugin.
python3 ssh-install/carplay130.py all \
  --host 169.254.x.x \
  --bundle /path/to/entrynav-carplay-130_026_001-armv7 \
  --decoder-dir /path/to/decoder/build \
  --maxfps 30 --yes

# When finished:
python3 ssh-install/carplay130.py cleanup --host 169.254.x.x --yes --purge
```

`--maxfps` accepts 15..60 (default 30) and is passed to the daemon as
`--max-fps`; the value is advertised to the iPhone as `maxFPS` in the AirPlay
`/info` display record. The daemon is patched through all three stages
(v2, alloc4m, maxfps); `check` reports the final maxfps daemon hash.

Connect and unlock the iPhone when the tool waits for `CarPlayStartSession`.
The plugin is installed only after that, so the stock iDrive stays visible
while the phone pairs.

Other password options: `--password-stdin` (first stdin line) or `--password`
(visible in process list/history; avoid). Without a password the tool uses
SSH key/agent authentication. `--host-key-file` pins the head unit's OpenSSH
public key; otherwise the first connection is accepted and stored in
`~/.entrynav-carplay-ssh/known_hosts`.

## Subcommands

| Command | What it does |
|---|---|
| `check` | Local only: validate bundle/decoder, patch the daemon through the maxFPS stage, rewrite the plugin manifest, print hashes. No SSH. |
| `stage` | Upload the final maxfps-patched daemon (staged as `entrynav_carplayd_entrynav.alloc4m`), plugin, shim, helper, manifest and XML to `/tmp/carplay130-sw` and verify checksums. |
| `start` | Refuse if a daemon/plugin exists; add temporary `usb0` IPv6 rules; start the daemon with `--max-fps <--maxfps>`; require `ready mode=usb` and the shim mapped. |
| `wait-session` | Wait for `CarPlayStartSession` in the daemon log (default 300 s). |
| `install-plugin` | Require a running daemon and a started session (or `--force`); copy manifest/XML to the HMI plugin directory; restart HMI; require the plugin mapped. |
| `status` | Read-only summary: daemon, shim, helper, HMI/ceconn, plugin directory, iPhone USB presence, firewall rules, log milestones. |
| `stop` | Stop the daemon by PID and matching helper processes. |
| `cleanup` | Stop daemon; move only our plugin directory away; restart HMI; remove only firewall rules we added; optional `--purge` removes `/tmp/carplay130-sw`. |
| `all` | `stage` -> `start` -> `wait-session` -> `install-plugin`. |

The default remote staging directory is `/tmp/carplay130-sw`; `--remote-dir`
must stay under `/tmp`. `--yes` skips the confirmation prompt. In a
non-interactive shell the tool refuses to continue without `--yes`.

## What it changes and what it does not

- Creates `/tmp/carplay130-sw` (tmpfs; cleared on reboot) and `/tmp/entrynav-rhmi.sock`.
- Adds temporary rules `-A INPUT -i usb0 -j ACCEPT` and
  `-A OUTPUT -o usb0 -j ACCEPT` if missing, and records markers; `cleanup`
  removes only rules it added.
- Installs `/var/opt/hmi/data/rw/Plugins/EntryNavCarPlay/EntryNavCarPlay.manifest`
  and `CarPlay.xml` pointing at `/tmp/carplay130-sw/libEntryNavCarPlay.so`, then
  restarts `HMI.service`. `cleanup` moves the directory to
  `/tmp/EntryNavCarPlay.disabled.<timestamp>` and restarts HMI again.
- No firmware, coding, `/aufs`, `/opt`, or permanent systemd unit is touched.

## Known issues of the result

The automation reproduces the tested command sequence, not a finished
product. The new decoder generation is offline-validated only; its live test
is pending. In the earlier live run video worked with visible H.264
artifacts, there was no audio, latency was high and sessions frequently
reset/crashed (often correlated with the Blitzer speed-camera app
auto-starting over CarPlay); occasional head-unit reboots were observed
during audio experiments. The result is not persistent across a reboot.
Read the top-level [README](../README.md) before running it.

## Verification status of this script

The underlying commands come from the project automation that ran on the test
car on 2026-12-31. This standalone script was validated locally: bundle and
decoder hashes, daemon patching against the real bundle, manifest rewriting,
`sh -n` syntax of every remote script, and the SSH option/askpass assembly
with a fake `ssh`. **It has not yet been run end-to-end against a head unit as
this packaged script.** Treat the first run like the manual test: parked car,
charger connected, backup/recovery path, and check `status`/logs.

For units without root SSH (HUTR=0), this tool does not apply. The earlier
experimental FLIC/USB fallback was removed because it does not work on
hardware; see
[../research/reports/CAR26-FLIC-BLOCKER-2026-12-28.md](../research/reports/CAR26-FLIC-BLOCKER-2026-12-28.md).

License: GPL-3.0-only, like the repository.
