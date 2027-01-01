# entrynav-ccap source review (2026-12-27)

Source: user-supplied `entrynav-ccap(1).zip` from the CarPlay contact.
Archive SHA-256: `c278c5c5e697148517ab238372aead57e934ef206fbcb68e0fbd6e026d31b8ec`.
Archived tree: `references/entrynav-ccap-2026-12-27/entrynav-ccap/`.
Review scope: source, tests, README and the included SSH memo. No car, head
unit, iPhone, Windows host or QEMU HMI was used. No Windows helper, installer
or firmware script was executed.

## Short verdict

The upload is a substantive research codebase, not a stub. It contains a
Python AirPlay/CarPlay receiver and simulator, a Windows/WSL wired-USB layer,
a native C99 core with an HMI plugin, and a Chinese SSH unlock memo. The
archive is text-only; no firmware, private keys or certificates are bundled.

It is not a drop-in head-unit CarPlay solution. The tested receiver runs on
the laptop. Its MFi authentication uses a user-supplied software certificate
and private key, or a fake test oracle; the real HU's Apple authentication
chip is not used. The package contains its own ACP 2.0B/2.0C I2C driver, but
that driver is not connected to the Python stack or built into the HMI
plugin, and it implements only a SHA-1/MFi2-style path, not the MFi3/P-256
path required by the Python wired-USB code. Our own payload
(`installer/payload/en1_carplay`) already contains a real Apple-chip path
(`acp_open`, `acp_probe`, `acp_cert`, `acp_sign`); the friend's ACP driver is
therefore a redundant, less robust reimplementation, not new capability.

Host tests pass: 150 Python tests, 0 failures/errors, 4 skipped; and the C
host tests pass. They are self-consistency tests with the repository's own
simulator. They do not validate real-iPhone interoperability. The README
claims a real-iPhone laptop test and explicitly says that no HU hardware
validation was done. No log or artifact for that real-device test is in the
archive.

The SSH memo's main new lead (a DID 3003 coding-bit gate for F028) is a
four-byte table-alignment error. It analyzes RID A048, not F028. The real
F028 Start gate still requires session `0x60` plus SecurityAccess level
`0x15`; this was confirmed in the 010_006_018 and 130_026.001 gateway images.
No new root or SSH route was confirmed.

New for our project: a native EntryNav1 HMI plugin (unverified and currently
ABI-risky), plus a complete wired receiver reference and simulator. The HMI
plugin targets the older 010_006_019 HMI and depends on the missing
`entrynav-vdev` repository; compatibility with our 130_026.001 HMI is
unproven, and its hard-coded 130_026 ABI constants would corrupt memory if it
were loaded there.

## 1. Source, integrity and method

- Archive: 79 entries, 71 text files and 8 directories, 359,163 bytes
  compressed, 1,321,748 bytes uncompressed, 34,745 lines. No binaries,
  firmware images, media, archives, symlinks, path traversal, duplicate
  names or encrypted entries.
- Inventory is dominated by `src/entrynav_ccap/` (21 files, 643,741 bytes),
  `core/` (27 files, 288,666 bytes), `tests/` (8 files, 170,485 bytes) and
  `scripts/` (8 files, 135,549 bytes). The archive is byte-identical to the
  extracted tree.
- The ZIP has no `.git` directory. Its comment contains commit ID
  `132481008254bbff7c4331876202d5c78150a05d`, consistent with a Git-archive
  snapshot. Neither this commit nor the names `entrynav-ccap` / `entrynav-vdev`
  were found publicly on GitHub on 2026-12-27. Authorship remains unverified.
- File-level attribution to `valinet/nbt-aacp` commit
  `fbab094af6425d777185ce775d89d484ea487dd1` (`src/carplay/cp_screen.c`,
  GPL-3.0-only) was checked and is credible. The blanket upstream
  "GPL-3.0-only" description is imprecise: the upstream project is
  PolyForm Noncommercial 1.0.0 overall, with `src/carplay/` under GPLv3.
- Method: static source read of all major modules and scripts, review of the
  README and SSH memo, execution of the repository's own Python and C host
  tests, archive-integrity and secret scans, and a targeted independent
  check of the oldest gateway image for the SSH claim. The Windows helper
  and all device-dependent paths were reviewed statically only.
- Not done: ARM build of `libEntryNavCarPlay.so` or `cp_usb_switch_entrynav`,
  real iPhone or Windows run, QEMU with the missing `entrynav-vdev`, real
  HU, real I2C ACP access.

Full archive metadata and hashes: [QUELLE.md](../references/entrynav-ccap-2026-12-27/QUELLE.md)
and `references/entrynav-ccap-2026-12-27/SHA256SUMS`.

## 2. Verification performed

### 2.1 Host tests

| Test group | Result |
|---|---|
| Python unittest suite (`tests/run_tests.py`) | 150 tests, 0 failed, 0 errors, 4 skipped, 9.89 s |
| C parser tests | ALL PASS |
| C screen tests | 52 checks, 0 failed |
| C core unit tests | 179 checks, 0 failed |
| C USB NCM tests | 261 checks passed |
| Host `make -C core all` | succeeded |
| Native plugin | host syntax-only check passed; ARM build NOT run |

The three skipped file-MFi/MFi3 tests require an external `../offline-mfi`
identity, and one integration test requires the missing sibling
`entrynav-vdev`. No ARM cross-compiler or `entrynav-vdev/build/010_006_019/tree`
sysroot was present, so the plugin and the real-HU USB binary could not be
built. The plugin is excluded from the default host test targets; there is
no native plugin test in the suite.

### 2.2 What the tests establish, and what they do not

The repository has a real AirPlay/HAP-style implementation, not stubs:
TLV8, SRP-6a over the 3072-bit group, pair-setup and pair-verify state
machines, HKDF channel keys, ChaCha20-Poly1305 framing, screen-header
parsing, RTP AEAD and H.264 AVCC-to-Annex-B conversion. X25519, Ed25519,
ChaCha20-Poly1305 and AES-128-CTR delegate to `cryptography` or OpenSSL
`libcrypto` through ctypes; SRP and the state machines are custom
([crypto.py](../references/entrynav-ccap-2026-12-27/entrynav-ccap/src/entrynav_ccap/crypto.py)).
The key labels and directions match public AirPlay implementations.

That does not make it an independently validated iPhone client:

- The end-to-end tests run the repository's own receiver against its own
  simulator. SRP client and server, AEAD encrypt/decrypt and MFi signing and
  verification are implemented in the same module or mutually permissive
  test doubles. The "wire vector" test models an upstream host-side test
  that also uses a fake MFi chip. There are no captures, no published Apple
  vectors and no external peer in the suite.
- The simulator accepts the mock certificate `b"test certificate"` and a
  padded SHA-1 value, or any self-signed DER certificate whose own key
  verifies the signature. It does not check an Apple MFi CA chain, expiry,
  revocation or chip binding
  ([sim.py](../references/entrynav-ccap-2026-12-27/entrynav-ccap/src/entrynav_ccap/sim.py#L606-L616)).
  `verify_with_pkcs7` is likewise leaf-only. `auth_verified=True` in this
  repository is a self-consistency flag, not proof of Apple authentication.
- The file-MFi tests skip when the external identity is absent and otherwise
  hard-code a 607-byte certificate length. They demonstrate one external
  identity's format, not acceptance by an iPhone.
- The one substantial byte-level screen test uses a fixed public SPS/PPS
  vector and a fixed Annex-B expectation. That part is useful independent
  evidence for the parser; the crypto and MFi interop are not independently
  anchored.

One concrete interoperability risk was found in the SRP transcript. The
repository pads A and B to 384 bytes in M1: `H(N)^H(g), H(user), salt,
PAD(A), PAD(B), K`
([crypto.py:683-687](../references/entrynav-ccap-2026-12-27/entrynav-ccap/src/entrynav_ccap/crypto.py#L683-L687)).
The upstream client this repository says it models, and public descriptions
of Apple's ADK variant, use the unpadded `tob(A)` / `tob(B)` form for M1.
The repo's own client uses the same padded form, so its tests cannot detect
the difference. This would fail intermittently (about when A or B has a
leading zero byte), not always. This is a plausible compatibility bug, not a
proven iPhone failure; an external vector or real-iPhone test is needed.

### 2.3 Real-device claim

`README.md:283-286` says all validation is offline/host/WSL2/QEMU, that the
wired path was tested on a real iPhone through the laptop WSL2 A1 path, and
that HU hardware had not been tested. The first and third statements are
consistent with the code. The real-iPhone claim is not reproducible from
the archive: there is no hardware log, no iPhone capture, no MFi identity,
and no test that runs the Windows helper. Treat it as an author report, not
as project evidence.

## 3. Architecture: what actually runs where

| Domain | What runs there |
|---|---|
| Windows host (default A1 path) | `entrynav_usb_prepare.py`: USB descriptor/config switching, temporary HKLM edits, driver binding, Apple service start, persistent firewall rule. `entrynav_carkit_bridge.py`: Apple `MobileDevice.dll` via `AMDeviceSecureStartService("com.apple.carkit.service")`. |
| WSL2 / laptop | `win_wired.py` finds the mirrored NCM interface; `usb_session.py` runs iAP2/MFi3; the Python AirPlay receiver, ffmpeg video decode and `entrynav-vdev` SHM/JSONL bridge run here. |
| Native Linux / usbfs path | `usb_wired.py`, `usb_mux.py`, `lockdown.py`, `iap2_usb.py`, then the same Python receiver. This is the path used on the laptop without Windows; it is not a head-unit port. |
| iPhone | USB device, Trust dialog, lockdownd, CarKit service, MFi verification, AirPlay client. No iPhone code is in the archive. |
| HU EntryNav1 | The C HMI plugin (`libEntryNavCarPlay.so`) and USB Layer-1 switch binary (`cp_usb_switch_entrynav`). There is no complete C usbmux/lockdown/iAP2/AirPlay stack. The C ACP I2C module is not called by either path. |

Our existing payload is separate from this archive:
`installer/payload/en1_carplay` is an ARM executable exporting `acp_open`,
`acp_open_wait`, `acp_probe`, `acp_cert`, `acp_major` and `acp_sign`, and
the upstream reference `references/upstream-entry-carplay/src/cp_acp.c`
implements the real `/dev/i2c-N` Apple-chip path. The friend's source adds no
new chip authentication capability; its C ACP code is an unwired
reimplementation. The payload manifest has no EntryNav1 HMI plugin, so the
plugin is the one clearly new HMI piece.

`README.md` calls the wired chain "Windows thin Layer 1 + WSL2 mirrored Layer
2/3" (`README.md:247-256`). On the default A1 path the repository's own
`lockdown.py` and `usb_mux.py` are not used; Apple's Windows MobileDevice
stack performs lockdown and TLS, while the Python code sends iAP2 and MFi3.

The Python receiver requires Python >= 3.9 and either `cryptography` or a
system OpenSSL with raw X25519/Ed25519 and ChaCha20-Poly1305 APIs. First-time
Lockdown pairing imports `cryptography` unconditionally ([lockdown.py](../references/entrynav-ccap-2026-12-27/entrynav-ccap/src/entrynav_ccap/lockdown.py#L416-L450)).
The HU rootfs described in the memo has no documented Python 3.9 or such an
OpenSSL, and the C99 core does not implement AirPlay, SRP, RTP or RTSP. The
receiver is therefore not deployable on the HU as supplied. Video is decoded
by an ffmpeg subprocess into the sibling `entrynav-vdev` shared-memory ring;
the C Tegra submit function is explicitly unavailable. The receiver path
only instantiates a WAV dump sink; the ALSA sink class exists but is unused,
and the microphone uplink is a generated 440 Hz sine unless an external PCM
source is supplied.

## 4. Apple authentication chip versus software MFi identity

This is the key limit of the package for our car.

- The Python real-iPhone path requires `FileMfiAcpOracle`: a user-supplied
  `certificate.p7b` plus `identity.pk8` (ECDSA P-256) kept outside the
  repository. It signs the `/auth-setup` challenge and the iAP2 `0xAA02`
  challenge on the laptop. It does not open `/dev/i2c-0`, does not call the
  C ACP code and does not use the HU chip.
- `MockAcpOracle` is explicitly simulator-only. `usb_session.py` rejects it
  for real wired sessions and requires protocol major >= 3 and a raw-digest
  signer. The generic receiver, however, silently falls back to the mock if
  no identity is found; its startup line prints `mock-acp`, but the README
  warning is easy to miss.
- The C tree contains `cp_acp_linux.c/.h`: a clean-room ACP 2.0B/2.0C I2C
  driver for `/dev/i2c-0`, addresses 0x10/0x11, with certificate read,
  challenge write and signature poll, plus a mock ops table. This is the
  only code in the package that resembles a HU-chip interface. Its limits
  are material:
  - It is ACP 2.0B/2.0C with SHA-1 helper and protocol major 2. It does not
    implement the SHA-256 pre-hash / P-256 MFi3 operation that the Python
    wired path requires.
  - It has no production caller. The only call sites are tests and the
    mock-only exports in `rx_screen_pipe.c`; the HMI plugin does not link or
    call it. The only real-I2C test opens a nonexistent path and expects
    `UNAVAILABLE`.
  - It has never been exercised on a real chip or a HU. The register map is
    described as derived from `libBMWiAP.so` forensic layout, not from a
    hardware capture.
  - It is also less robust than the working upstream driver in our
    `installer/payload/en1_carplay`: no version/protocol validation, no
    open/contention retry while stock iAP2 may use the chip, no mutex,
    a shorter 3-second status poll, a loose completion test, a 256-byte
    challenge limit (upstream uses 128), and no guard against a malformed
    certificate length walking page registers past 0x3A
    (`core/cp_acp_linux.c:287-431`
    in the archived source; compare
    [cp_acp.c](../references/upstream-entry-carplay/src/cp_acp.c#L87-L211)).
    Those are latent until the driver is wired in.
- Our payload already contains the real chip path. The exported symbols
  `acp_open`, `acp_open_wait`, `acp_probe`, `acp_cert`, `acp_major` and
  `acp_sign` were verified in `installer/payload/en1_carplay`; upstream
  `cp_acp.c` implements `/dev/i2c-%u`, contention retry and ACP probing.
  Therefore the friend's C ACP code is not a new Apple-chip capability.
- The iPhone still validates the certificate and signature. A clue
  certificate without its Apple-issued matching private key cannot be used
  as a software identity, and a self-signed or mock certificate will be
  rejected. The software-identity model is not a cryptographic bypass of
  the Apple chip; it is a different, file-based model.

Consequence: the package supports a laptop receiver with a valid external
MFi identity; it does not implement the real HU's Apple-chip trust anchor.
The real HU's authentication chip remains the open hardware gate. Our
project should not treat this package as a way around that gate.

## 5. Native C core and HMI plugin

### 5.1 What the C core is

- The C99 core covers screen parsing, screen-pipe integration, HID, Kombi/HUD
  maneuver mapping, RHMI framing, a USB NCM parser and USB configuration
  switch, an ACP abstraction and the HMI plugin. It is not a full CarPlay
  receiver. `rx_core.c` states that the real CarPlay transport/auth is
  abstract and would need QNX usbdi, an Apple ACP 2.0B I2C chip, a CDC NCM /
  AirPlay peer and ChaCha20-Poly1305 unseal
  ([rx_core.c:459-464](../references/entrynav-ccap-2026-12-27/entrynav-ccap/core/rx_core.c#L459-L464)).
  `cp_hw_tegra_submit` in `cp_hw_tegra.c` is a stub returning unavailable;
  the only C display path that is real is the screen parser.
- The Makefile separates the components sharply. The plugin target compiles
  only `entrynav_carplay_plugin.c`; the real-HU USB binary compiles only the
  `_start` shim, `cp_usb_switch.c` and `cp_usb_ncm.c`; the ACP driver, screen
  parser, HID, Kombi and RHMI modules go only into `libcp_core` and host
  tests. The Python receiver uses its own screen parser, HID/Kombi code and
  protocol stack; its C-core loading call looks for parser symbols but is not
  the main path. The vdev compositor/ZBE services (`hff_replay`,
  `p3r3_mock_imc`) are in the missing sibling repository.
- Hardware coverage is thin. Tegra probe/open can load libraries and create
  an ILM layer, but video submission is an explicit unavailable stub. ALSA is
  an `aplay` subprocess (and only if `/dev/snd` exists). There is no MOST/CAN
  implementation. The C USB tests use synthesized descriptors, and the ARM parser/screen tests
  are not run on an HU. The real-hardware paths remain untested.

### 5.2 HMI plugin ABI: new, but unsafe as supplied

- The plugin is a real EntryNav1-style shim, not an invented interface. Its
  4-argument `bmw::PluginApp` constructor symbol and the `pluginAppInfo`
  `create`/`destroy` offsets (+0x0C/+0x10) match the EntryNav1 130_026
  libraries. The working upstream `hmiapp` is EntryNav2 ABI (7-argument
  constructor, 34 slots), so this really is a new EntryNav1 capability for
  our project. It was written for the older 010_006_019 HMI; no 010 HMI
  library is in our workspace to verify its constants.
- On our 130_026.001 target, the plugin's hard-coded constants are provably
  wrong and would corrupt memory:
  - `CarPlayPlugin` reserves only 304 bytes for the BMW object
    ([entrynav_carplay_plugin.c:38, 91-100](../references/entrynav-ccap-2026-12-27/entrynav-ccap/core/entrynav_carplay_plugin.c#L38-L100)).
    The 130_026 `bmw::PluginApp` constructor writes through `[r4,#324]`, so
    construction overwrites the plugin's `pthread_mutex_t io_lock` and
    following fields. Any locked IPC call or thread join then uses a
    corrupted mutex.
  - The plugin copies 27 vtable slots and hooks `handleEventWithMap` at slot
    24. The 130_026 vtable has 28 primary slots; slot 24 is
    `updateModelWithMap` and `handleEventWithMap` is slot 25. The hook
    installs a four-argument event callback over a three-argument model
    callback and leaves one slot uncopied. It does no validation of the
    original slot contents before overwriting them
    ([entrynav_carplay_plugin.c:55-56, 760-828](../references/entrynav-ccap-2026-12-27/entrynav-ccap/core/entrynav_carplay_plugin.c#L55-L56)).
  Do not load this plugin on 130_026.001. Whether the 010_006_019 ABI matches
  the 304-byte/27-slot assumptions is unverified; the target HMI binary is
  missing from our workspace.
- Lifecycle and threading risks also exist independent of the size mismatch:
  - the plugin's IPC send holds its mutex while doing a blocking send/write
    with no timeout; a stalled Python peer can block an HMI callback thread
    and make destroy hang;
  - the reader thread and `destroy` can race over the fd and the object
    (use-after-free is possible if a model/trigger command triggers teardown
    synchronously);
  - the plugin calls framework methods off the HMI dispatcher, and it does
    not validate that the vtable slots are the expected functions.
  These are conditional on the framework's actual behavior; the code has no
  test or loader harness.
- The ARM build uses `-nostdlib -shared -fPIC`, VFPv3-D16, no NEON, custom
  `_start` for the USB binary, `_FORTIFY_SOURCE=0`, and a sysroot from
  `entrynav-vdev/build/010_006_019/tree`. The old glibc/loader assumptions
  are plausible against the 010 EVFS, and the rebuild script checks symbol
  versions/ELF attributes. It never loads the plugin. No ARM compiler,
  sysroot or HMI test was available here; the host syntax check is not an
  ABI test.
- Its IPC contract is a line-delimited JSON stream over
  `/tmp/entrynav-rhmi.sock` (overridable with `ENTRYNAV_RHMI_IPC`). The plugin
  connects as a client and handles `model` and `trigger` commands from that
  socket. The Python RHMI bridge is the server. There is no authentication
  on this local channel. The predictable `/tmp` path plus the fallback
  `open(..., O_RDWR|O_NOCTTY)` when connect fails can follow a local
  symlink; the Python server unlinks its socket path before binding.
- The host C tests do not cover the plugin, its HMI ABI, its IPC, the USB
  switch binary or ARM execution. The test count of 179 core checks includes
  mock ACP behavior, not real ACP I2C.

### 5.3 HMI protocol and option gaps

- The Python "Etch-C RHMI" code is not Apache Etch-C. It sends JSON after an
  8-byte `0xDEADBEEF`/length prefix, with custom method names such as
  `rhmi_create` ([rhmi_etch.py:33-102](../references/entrynav-ccap-2026-12-27/entrynav-ccap/src/entrynav_ccap/rhmi_etch.py#L33-L102)).
  The included mock server speaks the same format. There is no evidence the
  real HmiMain3D accepts this path; the native plugin uses direct BMW
  methods instead.
- The generated XML/manifest is not the same shape as the 130_026 reference
  `TerminalUIApp.xml` (for example `applicationType="Multimedia"`,
  `raDataModel`, `optionComponents`, `hmiState`). The validator checks only
  its own schema, so passing its unit test does not mean the OEM parser will
  accept it ([rhmi_xml.py:99-275](../references/entrynav-ccap-2026-12-27/entrynav-ccap/src/entrynav_ccap/rhmi_xml.py#L99-L275)).
- Most OPTION settings are cosmetic in the shipped entry points:
  `start_at_boot` is stored but never consulted; display mode, decoder
  mode, drive side and rounded corners do not reach the compositor or
  receiver; restart callbacks are not wired in the CLI. The README's "all
  settings persisted" statement is conditional on an operator-supplied
  settings path.
- The native plugin and Python receiver need the missing `entrynav-vdev`
  for real video/control integration. A protocol-only test can run without
  it; a visual HMI test or default plugin build cannot.

## 6. Relationship to our virtual-HMI evidence

The new source matches the setup in our existing
[ENTRYNAV-VDEV-EVIDENCE-2026-12-27.md](../docs/ENTRYNAV-VDEV-EVIDENCE-2026-12-27.md):
target firmware 010_006_019, a sibling `entrynav-vdev` compositor, 1280x480
HMI, laptop receiver and certificate-based CarPlay authentication. The
Makefile's default sysroot points to the same 010_006_019 tree
(`core/Makefile`), and the README describes the same QEMU/vdev/HMI setup.

This is very likely the receiver/plugin side of the code that produced the
previous external session log. It is not proof of identity: the external
report did not include code hashes, its transport/auth fields were redacted,
and the sibling `entrynav-vdev` host repository is still not present. It
fills an evidentiary gap (the earlier report said source code was not
supplied) but does not upgrade the earlier self-reported 11,236-frame run
into a project test. In particular, our own target 130_026.001 / HWEL
000019FA is not what this plugin was built against; the source is a virtual
bench reference, not a real-car result.

## 7. The included SSH memo

The memo (`entrynav-ssh-unlock.md`) is a detailed, offline static analysis
write-up. It contains useful descriptions of partition layout, the debug
manager switch and known dead ends, but its headline new access route does
not survive verification. No executable exploit or credential is included.

### 7.1 Claim status

| Memo claim | Status | Comment |
|---|---|---|
| Target HU is HWEL 000019FB / 001.002.001; actual target software may be `010.012.001` / `010.011.013` | Unverified and not our car | Our reference car is 130.026.001 / HWEL 000019FA; the memo's own reference table is 010_006.018/019 and 130_026.001. Do not transfer addresses across these units without checking. |
| Route 1A: F028 Start can pass in default session/security state when DID 3003 byte 6 bit 5 is set; helper `0xDAA48` has path A (DID 3003) or path B (0x60/0x15) | REFUTED | The memo misaligns the RoutineControl table by four bytes. The described helper belongs to A048, not F028. The true F028 callback checks only session 0x60 + level 0x15 for Start. See 7.2. |
| Route 1B: session 0x60 + SecurityAccess level 0x15 -> F028 | True for F028, already known | Our gateway analysis and tests remain valid; the L5 private key is still missing. The memo adds no key. |
| Route 1C: vmostcdcfb `0x2DEF0` / `SetMMFactoryCoding` could set DID 3003 byte 6 and open F028 | Not an F028 path | `SetMMFactoryCoding` is a known coding copier. In 130_026.001, `2E 40 21` itself requires session 0x60 and level 0x15; no external trigger for the helper is proven. DID 3003 is not read by the true F028 callback. |
| Route 2: `kisuswagnt` libarchive flags `0xE7`, string "SWUP Signature verifcation is bypassed" at `0xF0188`; might allow unsigned extraction | Open old-version lead; not demonstrated | The string and signature question are already in [NEW-FINDINGS-2026-12-27.md](../docs/NEW-FINDINGS-2026-12-27.md) for 130_026.001. Our 130_026 calls are at VA `0x93768/0x938E0/0x93ACC` and the string is at file offset `0xF39FC`, not the memo's `0x8F048.../0xF0188`. The branch is controlled by an internal field initialized to 1 and no file/environment writer was found. No reachability or extraction-before-verification was shown. |
| Route 3: `earlystarter::Startusbrecovery` at `0x9DB0` can load EHCI and exec `/usr/bin/sshd` | Already known old branch | Our contact notes already record `Startusbrecovery` in the UPD07032 / 110 branch, without a caller. In 010_006_019 it is at `0x9DB0`; in 130_026 at `0xA0D4`, also unreferenced. Not a new current-firmware route. |
| Switch algorithm `v != 541 && v % 617 == 541`; debug generation `617*(rand()%105)+541` | Correct, already known | Verified independently in `debug_mode_manager-3.9.0`: the code divides the `rand()` value by 105, then multiplies by 617 and adds 541 (debug) or 233 (field). Our docs had a `%617` typo; corrected in this review. |
| SSH login credentials/config still need checking | Behind our repository | The memo lists this as an open task; our repository already has verified root credential hashes for the relevant reference builds. The values are deliberately not repeated here. |
| StopRoutine subfunction 2 unsupported; status query can return a locally synthesized 00 without executing Linux | Correct, already known | Matches [gateway-bypass-2026-12-25.md](../docs/gateway-bypass-2026-12-25.md). |

Two memo observations are real but do not make a route: the MMFactory
`Telefon_Telematik_Online` file really has byte 6 = `0x20`, while the active
and default files have `0x00` (confirmed for 130_026, 130_016 and
010_006_019); and the outer SID-31 service mask does allow session `01` /
security state `00`. The F028 callback is an additional gate. When it
returns `0xF5`, the common response builder emits NRC `0x7E`; the outer
access-table mask does not override it. The MMFactory bit is not read by the
true F028 callback, and no FDL parameter name for it was established.

### 7.2 Why the DID 3003/F028 claim is wrong

The Gateway RoutineControl table uses records `{callback32, RID16, pad16}`;
the project already verified that layout and that the callback is at
record+0 and the RID at record+4
([27d, lines 37-44](../references/contact-2026-12-23/27d_entrynav_mcu_f028_dispatch_gate.md#L37-L44)).
For 130_026.001 the table starts at `0x4D7E0`, with 42 entries. Entry 32 at
`0x4D8E0` is `00 0D DB C0 F0 28 00 00`: callback `0xDDBC0`, RID F028. Entry
33 at `0x4D8E8` is `00 0D D9 90 A0 48 00 00`: callback `0xDD990`, RID A048.
The memo's "new version entry `0x4D8E4` -> `0xDD990`" uses the RID half of
entry 32 and the callback of entry 33. `0xDD990` belongs to A048; our project
had already recorded this exact trap in `27d`.

The memo's older reference is 010_006_018. I rebuilt the 010_006_018
Gateway/Vehiclecontroller/Maincontroller image from the owner's PSdZData
(`SWFL 0000245C/245D/245E`, segments from the XML, SHA-256 of the rebuilt
1,310,720-byte image: `91882afd454a85155ff79ad4cfb08b347d68f3177aadec0082e690529575ff35`).
Its table starts at `0x4EE94`; entry 32 at `0x4EF94` is
`00 0D E0 78 F0 28 00 00`: callback `0xDE078`, RID F028. Entry 33 at
`0x4EF9C` is `00 0D DD 70 A0 48 00 00`: callback `0xDDD70`, RID A048. The
memo uses `0x4EF98`, the RID half of entry 32, and calls the next callback
`0xDDD70` "the F028 handler".

I decompiled the old image with Ghidra as PowerPC BE VLE (`PowerPC:BE:64:VLE-32addr`,
base address 0x40000). The true F028 function at `0xDE078` is:

```
if (subfunc == 1) {
    if (length == 4) {
        if (option == 1) {
            if (session_getter() == 0x60 && level_getter() == 0x15) status = 0;
            else status = 0xF5;
        } else status = 0;       /* stop/status bypass, no getters */
    } else status = 2;
} else if (subfunc == 2) status = 0xF1;
else if (subfunc == 3) { if (length == 3) status = 0; else status = 2; }
```

There is no DID 3003 read in this function. The function at `0xDDD70` (A048)
calls helper `0xDAA48`, whose fallback at `0xDAA48` calls `0xDA9E8` after the
session/level test fails; that is where the DID 3003 / 0x3D logic lives. A048
is another RoutineControl function. Its gate cannot be applied to F028.

This also corrects a mistake in our own committed note: section 1 of
[NEW-FINDINGS-2026-12-27.md](../docs/NEW-FINDINGS-2026-12-27.md) previously
called `0xDDD70` the older F028 callback and attributed helper `0xDAA48` to
F028. That was the same misalignment. It has been corrected in this review;
the true old callback is `0xDE078`. The old-version gate conclusion remains
true, but its cited function was wrong.

Caveat: 010_006_018 was checked; the memo also names 010_006_019. The 019
gateway components use a different SWFL set, so 019 was not independently
rebuilt here. The 130_026.001 mapping is checked and refutes the memo's
"new version" mapping as well. There is no reason from the common table
layout to expect 019 to differ, but it is not asserted as measured.

The full Ghidra run is archived as
`research/f028-crypto/analysis/gateway_010_006_018_f028.log`
(SHA-256 `a0fd83ebc8e6f4540e0f750dbed4d8a4777e47bd0a43508ccb34e2580676e2fc`).

### 7.3 Consequences

- Do not test `31 01 F0 28 01` on the strength of the DID 3003 claim. The
  true Start gate remains session 0x60 + level 0x15.
- Route 2 (old KISU/SWUP) and Route 3 (`earlystarter`) remain unproven old
  leads, not new findings. No unsigned SWUP path or caller was shown.
- The 0x0486 switch value and the `v % 617 == 541` automatic-mode behavior
  are already understood; the memo provides no new write primitive to set
  the switch.
- No new L5 key, no new debug gate and no new SSH credential were provided.
- One low-priority open point remains from the memo: whether
  `/00_integrity/A-3.xmlf` covers `/var` or `/home` if rootfs rather than
  `/var` is modified was not checked. It is not needed for the switch
  fallback, which writes `/var`.

## 8. Corrections to our own repository

This review found two factual issues in our own notes:

1. The old 010_006_018 F028 callback was recorded as `0xDDD70` / helper
   `0xDAA48` in `docs/NEW-FINDINGS-2026-12-27.md`; the verified callback is
   `0xDE078`, and `0xDAA48` belongs to A048. The entry has been corrected.
2. The debug switch generator was written as `617*(rand()%617)+541` in
   `docs/obd2-enet-und-stock-2026-12-26.md` and
   `docs/GESAMTSTAND-2026-12-25.md`; the same wrong formula and 1/617 edge
   note were in `docs/SSH-FREIGABE-ABGLEICH-2026-12-27.md`. The binary
   divides by 105; the friend's memo had the correct `%105`. All three
   documents were corrected to `617*(rand()%105)+541` and 1/105.

No new route or exploit follows from these corrections. They remove an
incorrect callback attribution that could otherwise send the next session
back to the wrong function, and they correct the RNG formula.

## 9. Security and robustness findings

No backdoor, dropper, credential stealer, exfiltration, downloader,
obfuscation or hidden telemetry was found. Network endpoints are localhost,
mDNS multicast and iPhone link-local. The significant issues below are
design and deployment risks in the code, not hidden behavior. Severity is
conditional on exposure and on running this code as an operator.

| ID | Finding | Trigger and impact | Evidence |
|---|---|---|---|
| S1 | Elevated Windows helper executes a user-writable script and user-located Python; trusts a user-writable journal | An administrator approves the helper's UAC prompt; a previous writer of the script/journal can get code or constrained registry writes as admin. Requires UAC approval and write access. | `win_wired.py:94-111`, `entrynav_usb_prepare.py:1125-1231, 1843-1851` |
| S2 | `--result-file` gives the elevated helper an arbitrary file write | User invokes prepare with a chosen path; the elevated process writes JSON over an existing file as admin (and can target UNC paths). Requires UAC approval. | `entrynav_usb_prepare.py:1833-1840, 1888, 1900-1908` |
| S3 | TLS client accepts any certificate and silently allows plaintext | On the native usbfs or legacy usbmuxd path, a local/LAN MITM can impersonate the iPhone. A peer returning `EnableSessionSSL=False` or `EnableServiceSSL=False` downgrades the session to plaintext. The default Windows Apple bridge does not use this TLS class. | `lockdown.py:120-122, 723-726, 758, 772-776` |
| S4 | Persistent host changes and incomplete cleanup | `prepare` creates a persistent Hyper-V firewall rule for all link-local peers/protocols and force-binds inbox UsbNcm to the iPhone NCM node; `restore` removes neither. A crash can leave registry edits behind, and some errors are reported while overall `ok` is still true. | `entrynav_usb_prepare.py:414-489, 1274-1295, 1704-1785, 1806-1811`; compare `README.md:251-254` |
| S5 | Unauthenticated RTSP control plane | When the receiver is reachable by any peer (not only a trusted point-to-point link), `/command`, `RECORD`, `TEARDOWN`, `SETUP` and `/auth-setup` are accepted without a completed pair-verify session. `TEARDOWN` kills the live session; `RECORD` can switch display ownership; iAP2 commands can inject navigation/HUD text, call state and focus changes. | `receiver.py:593-698, 996-1021, 1470-1479` |
| S6 | Pre-auth resource exhaustion and unbounded framing | An unpaired client can open SETUP connections that leave event/timing threads or sockets behind, send unbounded RTSP headers/bodies, or supply an overlong SRP A that raises an uncaught OverflowError. A connection flood also costs one thread per socket. | `receiver.py:513-591, 703-753`; `protocol.py:151-176`; `crypto.py:671-672, 708-716` |
| S7 | Batch launchers interpolate arguments into `wsl -u root -e bash -c` | Local command injection in `.cmd`/`.sh` wrappers when arguments or a repository path contain shell metacharacters; `rebuild.cmd` and `carplay-live.cmd` run inside WSL as root. Python callers use argument lists and `shlex.quote`; the wrappers do not. | `rebuild.cmd:11`; `carplay-live.cmd:36, 38-46`; `prepare-usb.cmd:28` |
| S8 | MFi validation is weak by design in tests and generic paths | The generic receiver falls back to the deterministic mock; the simulator accepts any self-signed leaf, and the real-USB path only checks major >= 3 and signer shape before the iPhone rejects. Do not treat `auth_verified` or a clue certificate as trust. | `receiver.py:248-254`; `sim.py:606-616`; `usb_session.py:55-69`; `crypto.py:1460-1534` |
| S9 | SRP M1 padding risk may cause intermittent real-iPhone pairing failures | Padded A/B transcript differs from the upstream ADK-style unpadded form; self-tests share the same convention. Not a security bypass; an interoperability bug until proven against an iPhone. | `crypto.py:683-687, 713-719, 736-749`; compare `sim.py`/tests using same module |
| S10 | Non-ASCII route-guidance strings can break the HUD/ZBE path | A German street name is UTF-8 decoded and then sent to `ZbeClient.send_cmd`, which encodes ASCII; `UnicodeEncodeError` tears down the event/RTSP connection. Tests use ASCII names only. | `protocol.py:1110-1114, 1251-1257`; `vdev_bridge.py:460-462` |
| S11 | Lower-priority hygiene items | iPhone serial/UDID is printed unmasked by some CLI/helper outputs; NTP timing replies are accepted without source/request validation; RTP has no replay/SSRC check; the HMI plugin's local JSON channel has no authentication; the HMI plugin writes diagnostic text to stderr. | `usb_wired.py:1204-1245`; `entrynav_usb_prepare.py:1586, 1773`; `receiver.py:1033-1091`; `audio.py:76-90, 433-450`; `entrynav_carplay_plugin.c:460-540` |
| S12 | 32-bit integer overflow in the C screen parser can become a huge memcpy | In the 32-bit ARM parser, a NAL length prefix of `0xFFFFFFFF` makes `at + len` and `o + 4 + len` wrap, so both bounds tests pass and `memcpy` is called with the huge length. Reachable only if the ARM C parser (`cp_screen_pipe_arm` or future ARM integration) is exposed to untrusted screen frames; the Python receiver uses its own parser and the plugin does not include this one. | `core/nbt_screen_parse.c:95-107`; `core/rx_screen.c:124-170` |
| S13 | HMI plugin ABI would corrupt memory on 130_026.001 | The plugin reserves 304 bytes for an object whose 130_026 constructor writes through +324, overwriting its own mutex and fields; it copies 27 vtable slots although 130_026 has 28 and hooks slot 24 with a function for slot 25. Also has blocking IPC writes and a teardown/reader-thread race. Proven for 130_026 from the local HMI library; unverified for 010_006_019. Do not load on our target as-is. | `core/entrynav_carplay_plugin.c:38, 55-56, 91-100, 760-828, 883-928`; 130_026 `libAppFramework.A.so` vtable/constructor |
| S14 | Predictable local paths and unsafe file opens | The plugin fallback opens `/tmp/entrynav-rhmi.sock` read/write if connect fails, so a local symlink can redirect writes from the HMI process; the Python server unlinks a caller-supplied socket path before binding; `VideoShmRing` uses `O_CREAT` without `O_EXCL`/`O_NOFOLLOW` and mode 0666, so a pre-existing symlink at a user-supplied path is followed and other local users can alter displayed frames. | `entrynav_carplay_plugin.c:261-311`; `rhmi_app.py:529-538, 571-575`; `vdev_bridge.py:105-122` |

Deployment notes:

- The RTSP findings are much less severe when the receiver is bound only to
  loopback or a point-to-point iPhone link. They become relevant if the
  WSL2 mirrored interface or `--bind` is exposed to a LAN, if
  `auto_show_on_record` is enabled, or if the HMI/compositor is live.
- The Windows helper is a host-administration tool, not a sandboxed app.
  Do not run it on a primary Windows host without a backup and a cleanup
  plan; use a disposable VM for experiments. The README's "registry values
  rolled back" statement covers only the four journaled values.
- H.264 is decoded by ffmpeg from a peer stream. Decoder memory-safety bugs
  are a real attack surface; there is no sandbox or resource limit.
- `--annexb-out` and `--wav-out` can grow without a size limit; monitor
  storage on a small device.

## 10. Licensing, provenance and documentation claims

- Root license is GPL-3.0-only. Per-file SPDX counts: 36 Apache-2.0, 16 MIT,
  11 GPL-3.0-only; one code file (`scripts/windows/prepare-usb.cmd`) has no
  SPDX header. MIT and Apache-2.0 are compatible with GPLv3 in principle,
  but the documentation is internally inconsistent.
- NOTICE lists only 36 of the 63 SPDX-tagged code files. It omits 27 licensed
  files (19 Apache-2.0 and 8 MIT). No MIT or Apache-2.0 license text is
  present; the text files also lack copyright lines. The README claim that
  NOTICE summarizes every file is therefore false.
- The most serious issue is potential GPL contamination in files tagged
  Apache-2.0. `iap2_usb.py` describes itself as a "Clean-room Python port"
  of GPL-3.0-only `valinet/nbt-aacp` (`cp_iap2.c`), GPL-3.0 LinuxPlay and
  GPL-3.0 WinXPlay. `usb_mux.py` and `lockdown.py` have similar "port" or
  "verified against" wording. The "clean-room" labels in NOTICE and README
  are not supportable for those files. The C ACP header also says its
  register layout comes from a proprietary BMW library, not only public
  specs.
- Treat the Python stack's license status as unresolved. If we copy any of
  it, treat the affected files as GPL-3.0-only, preserve attribution and do
  not present them as Apache-2.0 clean-room code without review.
- "Zero third-party Python dependencies" is true only for the import subset.
  First-time USB pairing imports `cryptography` unconditionally; ffmpeg,
  aplay, `ip`, `modprobe`, system OpenSSL and Windows Apple drivers are
  runtime dependencies not declared in `pyproject.toml`.
- No real secret material was found. Mock material (`test certificate`,
  0xA5-padded fake signature, fixed PIN 3939), public SPS/PPS vectors and
  generated runtime keys are clearly test data. `.gitignore` excludes
  offline MFi identity and state directories.

Assessment of origin: a single-commit private snapshot, not a simple
repackage or malware; the breadth, layered architecture and hardware
details make it substantive research/engineering code. Heavy AI assistance
is plausible but unproven. The commit ID in the ZIP comment is not public;
authorship cannot be established from the archive.

## 11. What is new, and what to do next

### New and useful

1. **An EntryNav1 HMI plugin (new capability, unverified and ABI-risky).**
   This is the one clearly new HMI piece for our F31: a real EntryNav1-style
   `libEntryNavCarPlay.so` using the 4-argument ABI, where our imported
   upstream plugin is EntryNav2 ABI. It is built for 010_006_019, needs the
   missing sibling `entrynav-vdev`, and has the 130_026 object-size/vtable
   defects above. The "Etch-C" path is JSON with a magic header, not Apache
   Etch-C; the XML and OPTION behaviour are also unproven/cosmetic.
2. **A complete wired receiver reference and simulator.** The Python stack
   and the USB/Apple-Windows layer are useful for protocol shape, test
   scaffolding and debugging, subject to the compatibility, licensing and
   security caveats above. They are not the missing native HU CarPlay
   receiver.
3. **A likely source match for the earlier virtual-HMI evidence.** The code
   target, sysroot name and README match the 010_006_019 setup; this supplies
   the receiver/plugin side while `entrynav-vdev` remains missing. It does
   not replace the self-reported log with a reproducible project test.

### Not new or not a solution

- The SSH memo's DID 3003 F028 bypass is refuted; the true gate is unchanged.
- SWUP/libarchive, `SetMMFactoryCoding` and `earlystarter` add no proven new
  access route; the stale/old-version leads remain old leads.
- No new Apple-chip implementation: our existing
  `installer/payload/en1_carplay` already exports real ACP functions and
  contains `/dev/i2c-N` code; the friend's C ACP driver is unwired and weaker, and its
  tested Python path uses a software/mock identity.
- A software MFi certificate is not an equivalent of the HU's Apple chip and
  a clue certificate alone will not authenticate to an iPhone.
- The package contains no L5 key, no MFi private key, no firmware, no new
  car-side install path and no validated HU runtime.

### Recommended next steps

1. **Do not deploy this source to the car or HU as-is.** Keep it as a
   reference/testbench source. Do not run the Windows helper on a primary
   host without backups; prefer a disposable VM if the Windows path is
   needed.
2. **If we want the HMI bench:** obtain the `entrynav-vdev` repository (or
   ask the contact for it), build the plugin with its 010_006_019 sysroot,
   and run the 8-act/QEMU sequence. Before loading it anywhere, measure the
   actual 010 `PluginApp` constructor and vtable; fix the 304-byte object
   size, 27/28-slot copy and slot 24/25 mapping. Do not load the current
   build on our 130_026.001 HMI.
3. **For the real-HU Apple chip:** no new chip work is contributed by this
   source. Our existing payload already contains the chip path (upstream
   `references/upstream-entry-carplay/src/cp_acp.c` and the `acp_*` exports
   in `installer/payload/en1_carplay`). The friend's C ACP reimplementation
   is ACP 2.0B/C SHA-1 only and is not wired in; keep using the existing
   chip path and treat any MFi3 adapter work as separate.
4. **SSH:** drop the DID 3003 route from the test list. The working leads
   remain the existing L5/session-0x60 path, SWDL/L3 work where applicable,
   FLIC/DLT and hardware access. If the old KISU/libarchive route is still
   interesting, verify the old version's `SIGNVERIFYOPTION` and branch
   reachability statically before any bench file is fed.
5. **Fix documentation and tests before reuse:** resolve the license labels
   and NOTICE, add external protocol/MFi vectors, add negative tests for
   unauthenticated RTSP and malformed framing, and remove or guard the
   insecure Windows helper paths. If the C parser is ever used on ARM, add
   explicit overflow-safe bounds checks for the NAL length prefix. Ask the
   contact for the actual repository URL/history and any real-iPhone logs;
   the current commit is not public.
6. **Our repo corrections:** the old F028 callback and RNG formula have been
   fixed in our notes; see section 8. The source archive is preserved with
   hashes for future reference.

## Appendix A: Test commands and selected output

Executed against the archived source tree on 2026-12-27:

```bash
# Python
PYTHONPATH=src python3 tests/run_tests.py --json /tmp/ccap-tests.json
# 150 tests, 0 failed, 0 errors, 4 skipped, 9.89 s

# C host (in a temporary copy)
make -C core test
# parser_test: ALL PASS
# screen_tests: 52 checks, 0 failed
# cp_unit_tests: 179 checks, 0 failed
# cp_usb_ncm_test: all 261 checks passed
make -C core all
# exit 0
```

No ARM compiler (`arm-linux-gnueabihf-gcc`) or `entrynav-vdev` sysroot was
available. `entrynav_carplay_plugin.c` and `entrynav_crt_start.c` passed a
host syntax-only compiler check, not an ARM link or runtime test.

## Appendix B: F028/table evidence and addresses

- 130_026.001 gateway image: `research/f028-crypto/bin/gateway_130_026.bin`,
  SHA-256 `6de5425a554f72514147bd0de22c8d79272e5e64f9c7f70f92ff1e90bba60bb0`.
  Table `0x4D7E0`, 42 entries. Entry 32 at `0x4D8E0`:
  `00 0D DB C0 F0 28 00 00` -> callback `0xDDBC0`, RID F028. Entry 33 at
  `0x4D8E8`: `00 0D D9 90 A0 48 00 00` -> callback `0xDD990`, RID A048.
- 010_006_018 rebuilt image: SHA-256
  `91882afd454a85155ff79ad4cfb08b347d68f3177aadec0082e690529575ff35`,
  built from PSdZData SWFL 0000245C/245D/245E (XML segments, libucl NRV2B).
  Table `0x4EE94`, 42 entries. Entry 32 at `0x4EF94`:
  `00 0D E0 78 F0 28 00 00` -> callback `0xDE078`, RID F028. Entry 33 at
  `0x4EF9C`: `00 0D DD 70 A0 48 00 00` -> callback `0xDDD70`, RID A048.
- Ghidra VLE decompilation of `0xDE078`: F028 Start (subfunction 1, length
  4, option 1) checks `0x15179C` for `0x60` and `0x1517DC` for `0x15`; no
  DID 3003 access. `0xDDD70` (A048) calls `0xDAA48` and `0xDAAB4`; helper
  `0xDAA48` falls back to `0xDA9E8`, which contains the 0x3D/DID-3003 logic.
- Full log: `research/f028-crypto/analysis/gateway_010_006_018_f028.log`,
  SHA-256 `a0fd83ebc8e6f4540e0f750dbed4d8a4777e47bd0a43508ccb34e2580676e2fc`.
- Correction status: true F028 gate remains session `0x60` + level `0x15`
  in both the checked references. No test frame was sent to a car.

## Appendix C: Key source paths and hashes

- Original ZIP: `entrynav-ccap(1).zip`, 359,163 bytes, SHA-256
  `c278c5c5e697148517ab238372aead57e934ef206fbcb68e0fbd6e026d31b8ec`.
- Archived copy: [entrynav-ccap-2026-12-27.zip](../references/entrynav-ccap-2026-12-27/entrynav-ccap-2026-12-27.zip).
- Extracted tree: [entrynav-ccap/](../references/entrynav-ccap-2026-12-27/entrynav-ccap/README.md).
- Archive metadata: [QUELLE.md](../references/entrynav-ccap-2026-12-27/QUELLE.md),
  `SHA256SUMS`.
- README claims: `README.md:5, 89-95, 247-263, 285-286` in the archived tree.
- Tests: `tests/run_tests.py`; C `core/Makefile` and `core/tests/`.
- SSH memo: [entrynav-ssh-unlock.md](../references/entrynav-ccap-2026-12-27/entrynav-ccap/entrynav-ssh-unlock.md).
