# FLIC Verification 2026-12-26

Verdict: **PASS**. No release-blocking FAIL found.

Independent verification of the F31 EntryNav 1 HUTR=0 / FLIC installer path,
the 0.7.0 package, UI, docs and security. No real hardware was used. No
commit, push or AirDrop overwrite was performed by the verifier.

## Environment and artifacts

- Linux x86-64 container, Python 3.11.2, qemu-arm-static, no head unit.
- Stale candidate (pre-docs-edit): `/tmp/f31-candidate-0.7.0-flic-package.zip`
  and `/tmp/f31-candidate-0.7.0.zip`, 16,870,078 bytes, SHA-256
  `32adcd5c60b52517914f89614aa71017a0ad43a3360d28e2203fb1fba10921e8`.
- Final source-built ZIP: `/tmp/f31-verify-final.zip`, 16,870,143 bytes,
  SHA-256 `05ca46a4b1373046eabbb3d37ccf68d67fe5d6bb321188679824539b00999dcc`.
  The lead's `/tmp/f31-final-candidate.zip` has the same size and hash.
- Candidate vs final: only `wissen/FLIC-COMPLETION-PLAN-2026-12-26.md` differs
  (the final docs edit). All other 257 entries are identical.
- AirDrop ZIP is still the old file: 16,007,205 bytes, SHA-256
  `24e5e702ae50c879ee07c9f6821b21efa82c4356b974eeadbfa30a9160e7cfc1`.
  The verifier did not overwrite it; the lead must copy the final ZIP.

## 1. Installer tests

Command:

```bash
python3 -m unittest discover -s installer/tests -p 'test_*.py'
```

Result after the final docs edit: `Ran 92 tests in 16.452s` / `OK`.
Result before the docs edit: `Ran 92 tests in 19.676s` / `OK`.

FLIC backend tests alone:

```bash
python3 -m unittest installer.tests.test_flic_backend -v
```

Result: `Ran 22 tests in 4.984s` / `OK`.

## 2. FLIC stock test suite

Command:

```bash
./exploit/flic_stock/run_tests.sh
```

Result: `EXIT=0`, `real 1m52.143s`.

Key markers observed in the run log:

- `PASS rce: uid=0(root) gid=0(root) groups=0(root) FLIC_RCE_OK`
- `FLIC_STOCK_BOOTSTRAP uid=0 file=/tmp/flictest/p.mp4 root_bytes=12966`
- `authorized_keys staged at .../home/root/.ssh/authorized_keys`
- `FLIC_STOCK_ROOT_STAGE_DONE uid=0`
- The test asserts the installer key appears exactly once in
  `authorized_keys` and the bench key is absent.
- W1 `w1-cmd` bench run: `FLIC_STOCK_BOOTSTRAP uid=0`,
  `FLIC_STOCK_ROOT_STAGE_DONE uid=0`, `FLIC_STOCK_ROOT_STAGE_DONE` marker.
- The `w1-cmd` qemu run exits 127 with the expected ld.so assertion after
  `system()`; the bootstrap/root-stage markers are the proof, as designed.
- BusyBox ash root-stage run, UID 65534 PSM mock branch, hotplug READY/TIMEOUT
  and module rename/insmod fallback all passed.

Side effect: the run refreshed 9 evidence files under
`exploit/flic_stock/evidence/` (abs_write_got_segv, hijack_abort_decodebin2,
hijack_abort_direct, module_enable_fallback, resolver_system_calls,
root_payload_qemu, root_stage_busybox, root_stage_hotplug,
w1_builder_bench_qemu). Not reverted; the ZIP excludes evidence.

## 3. W1 tests

Command:

```bash
./exploit/flic_stock/tests/run_w1_tests.sh
```

Result: `EXIT=0`, `real 0m53.578s`, `== W1 tests OK`.

Key markers:

- `marker: W1_BOOTSTRAP_OK uid=0 file=/tmp/w1/media/p.mp4`
- decodebin2 embedded command: `uid=0(root) gid=0(root) groups=0(root)`
- `VERIFY OK mode=pathinject arm=g_uri_unescape_string n=101`
- `VERIFY OK mode=getter arm=g_file_test n=8`
- `VERIFY OK mode=fixed arm=g_uri_unescape_string n=101`

Side effect: the run refreshed 3 evidence files
(w1_embedded_cmd_decodebin2.txt, w1_selfcontained_command_direct.txt,
w1_selfcontained_direct.log). Not reverted.

## 4. Clean offline builder and default builder resolution

Final ZIP extracted to `/tmp/f31-verify-final-extract`. Clean venv
`/tmp/f31-verify-venv` (Python 3.11.2) confirmed to have neither `elftools`
nor `typing_extensions`. Working directory `/tmp/f31-verify-cwd` (outside the
bundle). Environment had `PYTHONPATH`, `F31_FLIC_BUILDER` and
`F31_FLIC_BUILDER_ARGS` unset.

Command:

```bash
env -u PYTHONPATH -u F31_FLIC_BUILDER -u F31_FLIC_BUILDER_ARGS \
  /tmp/f31-verify-venv/bin/python \
  /tmp/f31-verify-final-extract/F31-CarPlay-Installer/exploit/flic_stock/build_usb_payload.py \
  --out /tmp/f31-verify-data/p-final.mp4 \
  --pubkey-file /tmp/f31-verify-data/installer_id_rsa.pub --filename p.mp4
```

Output:

```text
wrote /tmp/f31-verify-data/p-final.mp4 (21932 bytes) exploit=w1-cmd
  default=auto selected=w1-cmd
  command (120 chars): f=$(find "/media" -name "p.mp4"|head -1);[ -n "$f" ]&&dd if="$f" of=/tmp/b bs=1 skip=007132 2>/dev/null;sh /tmp/b "$f";#
  pubkey=/tmp/f31-verify-data/installer_id_rsa.pub (380 chars)
  boot_off=7132 root_off=8966 bootstrap=1834 root_stage=12966
  trailer=last FLX frame (frame size extended, not appended)
```

- Payload size: 21,932 bytes.
- Payload SHA-256:
  `104a8958479f134375ff622c0a0c8d71bc60c03c3428d331a399e4b490319915`.
- Identical to the build from the stale candidate extraction.
- Independent FLX parse: 301 frames; last frame at offset 6728, declared size
  15,204, ends at EOF 21,932, covers `boot_off=7132`; bootstrap starts with
  `#!/bin/sh` at 7132; installer public key present; bench public key absent.
- Command has the `;#` guard and is 120 characters.

Default builder resolution from the extracted ZIP:

```python
import flic
flic.default_builder_path()
# /tmp/f31-verify-final-extract/F31-CarPlay-Installer/exploit/flic_stock/build_usb_payload.py
flic.prepare(data_dir, installer_public_key)
# 21932 bytes, SHA-256 104a8958..., message includes "exploit=w1-cmd"
# and "Not yet verified on real hardware"
```

## 5. Installer backend exercise

Using the extracted final ZIP in the clean venv, a temporary data dir and an
installer key:

- Non-demo `start_action("flic_prepare")`: task `flic_prepare`, no error,
  `state["flic"]["prepared"] = true`, filename `p.mp4`, size 21,932, SHA-256
  `104a8958...`, message contains `exploit=w1-cmd` and
  `Not yet verified on real hardware`. The produced file is byte-identical to
  the direct builder output.
- Prepared FLIC + no SSH/DLT: `_act_install` raises `InstallerError` with the
  five FLIC steps; `acquire_stock_attempt` and `_try_obd_reset` are not called.
- Prepared FLIC + SSH key: install completes; access method `ssh-key`;
  preflight, backup, upload, start_service and test are called once; no
  OBD/stock attempt.
- Demo mode: placeholder prepared without running an external builder; with
  `F31_FLIC_BUILDER` pointing at a missing path, demo still succeeds.

## 6. UI checks

- `node --check` on the extracted inline script: OK.
- FLIC result panel has exactly five `<li>` owner steps.
- Step 3: keep the stick inserted and the unit powered for at least 60 seconds.
- Step 4: after the wait, remove the stick and connect the adapter.
- No instruction to remove the stick before the 60 s wait.
- FLIC panel and steps contain no OBD/DLT instructions.
- Display title is derived: `stripExtension(flicName)`; default `p.mp4` shows
  as `p`.
- JS syntax and escaping: FLIC fields are passed through `esc()`.

Minor notes (not blockers):

- UI step 2 hardcodes the visible `.mp4` suffix. The title is derived, but a
  non-default `F31_FLIC_FILENAME` with another extension would show the wrong
  suffix text.
- The fail-fast error message includes the negative status "no OBD2 reset was
  sent" and "DLT (3490) is open yet". This is informational, not an OBD/DLT
  instruction; the FLIC panel and steps themselves have no OBD/DLT text.
- Release notes/guide/quickstart expand the owner flow into 6-7 numbered
  steps (including the installer click and connect step), while the UI panel
  has five. The content is consistent.

## 7. ZIP contents and packaging

- Final ZIP: 258 entries, 16,870,143 bytes, SHA-256
  `05ca46a4b1373046eabbb3d37ccf68d67fe5d6bb321188679824539b00999dcc`.
- No entries for `tests/`, `evidence/`, `__pycache__/`, `.pyc`, `.git`,
  `secrets/`, `id_rsa`, `.pem` or `.key`.
- Contains `flic.py`, `exploit/flic_stock/build_usb_payload.py`,
  `flic_stock.py`, `bootstrap.sh`, `root_stage.sh`, `vmostAuxInUSB`,
  `recovery/id_rsa.pub`, `_vendor/elftools/...`,
  `_vendor/typing_extensions.py`, bundle-root `elftools/...`,
  `typing_extensions.py`, `VERSION.txt` (0.7.0), `core.py`
  (`APP_VERSION = "0.7.0"`).
- Only `recovery/id_rsa.pub` is present; the bench private key body is absent
  from every entry. PEM header strings appear only inside the payload binary
  and the Windows OpenSSH binaries (normal binary strings, not key material).
- Source vs ZIP hashes match for `flic.py`, `core.py`, the builder scripts,
  `bootstrap.sh` and `root_stage.sh`.
- Vendored metadata: pyelftools 0.33, typing_extensions 4.16.0, licenses and
  `VENDORED-MODULES.md` present.

## 8. Documentation claims

Checked README.md, installer/README.md, docs/CARPLAY-GUIDE-EN.md,
docs/QUICKSTART-EN.md, docs/INSTALLER-0.7.0-RELEASE-NOTES-EN.md and
docs/FLIC-COMPLETION-PLAN-2026-12-26.md.

- All current docs mark the FLIC route experimental and untested on real
  hardware.
- No CarPlay HMI/display/audio/touch result is claimed.
- `vmostAuxInUSB` is described as statically verified only; the real vmost
  runtime and hardware are explicitly unverified.
- qemu end-to-end evidence is claimed only for the gst-launch/decodebin2
  bench, with installer bootstrap uid=0, key installed once and mocked root
  stage DONE; this matches the test logs.
- The unresolved PLT-slot risk and the global `c_str` gadget effect (176 call
  sites) are documented in the release notes, guide, quickstart and installer
  README.
- Release-note numbers (21,932 bytes, 120-character command, `boot_off=7132`)
  match the independent build.
- Version 0.7.0 is consistent in the current installer, README, guide,
  quickstart, release notes, plan and VERSION.txt. Older historical docs still
  mention 0.6.3, which is expected.

No overclaim found.

## 9. Security review

- No new private key or secret was added in the diff or untracked files. The
  existing bench private key `exploit/flic_stock/recovery/id_rsa` is
  gitignored and excluded from the ZIP; only its public key is packaged.
- `installer/flic.py`: public key is passed to the builder through a temporary
  file, not a shell string; the builder is invoked with an argv list; the
  public key is validated for prefix/single-line and the builder validates
  base64/type and strips comments; filenames are validated by the builder's
  `[A-Za-z0-9._-]+` regex; `F31_FLIC_BUILDER` and `F31_FLIC_BUILDER_ARGS` are
  explicit local overrides; normal mode has no mock fallback.
- `build_usb_payload.py`: `--search-root` and `--filename` are validated and
  quoted in the generated command; the public key is normalized to
  `<type> <base64>` and rejects single quotes; the command is embedded, not
  executed at build time.
- `root_stage.sh`: privileged operations are limited to remounting `/home`
  and `/opt`, chmod/chown under `/home/root/.ssh` and host keys, creating
  `/var/empty/sshd` and `/run/sshd`, starting `sshd`, renaming
  `no-asix.ko`/`no-edimax_asix.ko`, modprobe/insmod, iptables `-C`/`-I`,
  ifconfig and a bounded hotplug helper. No `rm`, `dd`, `mkfs`, `reboot`,
  `poweroff`, `kill`, `debug_mode_manager` or DLT use.
- `bootstrap.sh`: extracts the root stage from the same file and runs it
  directly as root or through the psmd `CreateNewUser` injection; no network
  download.
- Vendor import path: `flic_stock.py` inserts `_vendor` and the bundle root
  into `sys.path`; the clean-venv test proves offline import without
  `PYTHONPATH` or system pyelftools.

## 10. Unresolved risks (documented, not release blockers)

- No real EntryNav 1 hardware run; no CarPlay display, audio, touch or HMI
  result.
- The real `vmostAuxInUSB` runtime is unverified; only static verification
  and qemu bench runs exist.
- Unresolved PLT-slot risk: only the armed slot has a valid fake relocation;
  an unresolved slot before the target call can abort in `ld.so`.
- The `c_str` gadget affects 176 call sites globally.
- Hardware gates: `/opt` remount and module names, real udev/hotplug timing,
  OpenSSH 5.2p1 sshd and key/PAM login, iptables/field firewall, psmd D-Bus
  path, USB media trigger/indexing of `p.mp4`, adapter swap, 192.0.2.2
  reachability, and the install/test/rollback run on the head unit.
- HUTR is still unread; the route is for units with HUTR=0 symptoms.
- Existing Windows UAC test remains outstanding.

## Closing

PASS. The final source-built ZIP is 16,870,143 bytes with SHA-256
`05ca46a4b1373046eabbb3d37ccf68d67fe5d6bb321188679824539b00999dcc`, matching
the lead's rebuild. The lead should copy this ZIP to AirDrop, commit and push.
