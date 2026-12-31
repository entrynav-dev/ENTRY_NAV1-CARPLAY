# Installer web UI and step wiring (0.10.0)

> Note: this sanitized repository does not include `installer/build_bundle.py`,
the unit tests, release EXEs or the bundled Windows/FLIC assets referenced
below. See `../docs/INSTALLER.md`.

Status: 2026-12-27. UI file: `installer/web/index.html`. All UI text is
English. This document is for development and wiring; it is not a user manual.

## One file and how to update it

`index.html` contains the layout, CSS, JavaScript, fonts, textures and the 3D
assets. It loads no remote page resources on startup; the E-SYS manual PDF is
only an external link opened by the user. The backend API and token are
unchanged by UI-only edits.

Update procedure:

1. Edit `installer/web/index.html`. The Start page and the step list are at the
   top of the script, between the `TUTORIAL STEPS ... EDIT HERE` markers
   (`START`, `TUTORIAL`, `PARTS`).
2. Keep the step `id` values stable. `state.steps` from `/api/state` uses the
   same names. See the step table below.
3. For a source run, start `f31_carplay_installer.py` and hard-reload the page.
   The page polls `/api/state` (every 1.5 s, or 0.7 s while a task runs) and
   patches the DOM in place.
4. `python3 installer/build_bundle.py` copies `installer/web/` into the source
   ZIP. Rebuild the source ZIP and both labeled EXEs after UI changes. Each
   EXE embeds `web/` as data in its PyInstaller one-file archive; replacing an
   `index.html` outside the EXE does not change a frozen EXE.
5. Run the tests and the self-test. `installer/tests/test_installer.py` checks
   the web asset and the API flow. The release notes list the final checks.

`installer/web/STEPS.md` is documentation only. It ships in the bundle as data
and is not read by the backend at runtime.

## Build variants

- `installer/build_bundle.py --variant with-esys|without-esys` writes
  `variant.txt` into the staged bundle. The default is `with-esys`. The frozen
  EXE and the source bundle read this file; a source run without the file
  defaults to `with-esys`.
- `core.detect_build_variant()` also accepts `F31_BUILD_VARIANT` for local
  tests. `core.build_variant_info()` returns `{variant, label, esys}` and is
  exposed as `state.build`; the boolean is also in `state.features.esys`.
- The without-ESYS variant hides all E-SYS controls (`esysAvailable()` in the
  UI) and `_require_esys_manual()` rejects `hutr_scan`, `hutr_prepare` and
  `hutr_restore`. `state.steps["prepare.coding"]` still comes from automatic
  coding or open SSH/DLT; the manual E-SYS path is absent.
- The two labeled release EXEs (`with-ESYS` and `without-ESYS`) live in the
  private repository under `dist/` and are mirrored in AirDrop. Both embed the
  coding keys; the source ZIP and `coding_keys.json` do not.
- `--version` prints `(with E-SYS)` or `(without E-SYS)`; `--self-test` includes
  `variant=with-esys` or `variant=without-esys`.

## Start page and the two-click flow

- The page before the first step is `START`: id `start`, title "What you need",
  button "Start", scene `tour`. It is not part of `TUTORIAL`.
- The backend exposes `state.features.esys` and `state.build`
  (`variant`, `label`, `esys`). The `with-esys` build shows both manual and
  automatic choices and all E-SYS fallback links. The `without-esys` build
  hides the E-SYS mode button, E-SYS panels, fallback links and the Details
  E-SYS section, and the backend rejects `hutr_*` actions. Both builds keep
  the automatic two-click path and the port selector.
- The `start` control renders two choices:
  - hybrid mode: "Automatic (no E-SYS)" or "E-SYS manual (optional)";
  - laptop ports: "Two ports" or "One port".
  Automatic mode is the default when `state.direct.available` is true. When it
  is false (for example a source build without coding keys), automatic is
  disabled; a with-ESYS build selects E-SYS manual with a warning, while a
  without-ESYS build shows the automatic-only warning.
- **Click 1:** `begin()` marks the run as begun, stores that in sessionStorage
  and, in automatic mode, sends the `auto_prepare` action. It does not send
  any action in E-SYS manual mode, and it does not start automatic preparation
  while the USB stick path is active (`stickPath(S)`); the stick steps are
  used instead. It also does not send `auto_prepare` while the direct coding
  state is locked after an unconfirmed restore (`directUncertain()`); the
  backend rejects that action as well.
- **Click 2:** in the install step, "Install CarPlay" sends the `install`
  action directly. There is **no install confirmation modal** anymore.
  `doAction("install")` starts the task as soon as the button is enabled; the
  button is gated by the payload check and the running task, not by a dialog.
  Dialogs are used only for `rollback`, `hutr_prepare` and `hutr_restore` (and
  the separate E-SYS completed-coding confirmation).
- Once the run is begun, the mode and port buttons on the Start page are
  locked. In the coding step the mode can still be changed while idle ("Use
  E-SYS manual fallback" / "Use automatic coding instead"); port mode can be
  changed there and in Details while no task runs. `set_interface` and
  `set_one_port` reject changes while `state.task.running` is true; the HTTP
  handler returns an error instead of letting a second tab change the update.
- The stick path is explicit. A prepared FLIC file does not override the
  automatic network path. By default `stickPath` is true only when automatic
  coding is unavailable, a FLIC file is prepared and there is no root access;
  the USB-stick links set `ui.stick` to select the stick path by hand. The
  Start action runs automatic preparation only when `autoMode()` is true and
  `stickPath` is false.
- After an ordinary automatic failure the alerts show "Try automatic
  preparation again" and "Use E-SYS fallback". If the direct coding restore
  could not be confirmed, the UI instead shows "Coding restore not
  confirmed", hides or disables the retry controls and the E-SYS fallback,
  and offers only "Open the log". The backend rejects a direct retry with
  `Automatic coding is locked ... Do not resend coding.` Do not bypass this
  lock from a second tab.

## Step ids used now

`PARTS` groups the steps as prepare, stick, plug, connect, install, finish.

| ID | Part | Verified by (0.10.0) | Notes |
|---|---|---|---|
| `start` | - | Start page / `begin()` | Not in `TUTORIAL`; no check |
| `prepare.obd` | prepare | Backend `state.steps["prepare.obd"]` from `state.obd.ok`; or check `state.obd.ok`; action `obd_probe` | Auto preparation sets the OBD2 state after Start |
| `prepare.coding` | prepare | Backend `state.steps["prepare.coding"]` after automatic coding (`state.direct.status` = done or already_hybrid); or check for root / open SSH or DLT ("not needed"); in a with-ESYS build manual E-SYS uses the explicit confirmation or the USB-stick skip | E-SYS local NCD edits never auto-verify this step; E-SYS controls are hidden and backend actions rejected in a without-ESYS build |
| `stick.prepare` | stick | Backend `state.steps["stick.prepare"]` from `state.flic.prepared`; action `flic_prepare` | Only shown when the USB stick path is active (`stickPath`). That is the default only when automatic coding is unavailable, a FLIC file is prepared and there is no root access; the USB-stick links force `ui.stick` |
| `stick.copy` | stick | Person (`confirm`) | File path, size and SHA-256 come from `state.flic` |
| `stick.plug` | stick | Person | No USB-stick signal from the radio |
| `idrive.media` | stick | Person | No iDrive menu signal |
| `idrive.usb` | stick | Person | |
| `idrive.directory` | stick | Person | Directory / Folder / Music, not Videos |
| `idrive.play` | stick | Person | File name shown from `state.flic.filename` |
| `idrive.wait` | stick | 60-second timer | Counts only; no playback success signal |
| `stick.swap` | stick | Check `state.hu.ssh_open` or `dlt_open`; otherwise person | After the adapter swap; retest in Details if needed |
| `plug.cable` | plug | Backend `state.steps["plug.cable"]` from `state.network.armrest_ready`; otherwise check the selected active Ethernet interface | Automatic preparation sets it; hidden during the USB-stick path |
| `connect.network` | connect | Backend `state.steps["connect.network"]` from `state.network.configured`; or check `state.network.configured`; action `network_up` | |
| `connect.radio` | connect | Backend `state.steps["connect.radio"]` from SSH/DLT/link; or check `state.hu`; action `probe`; optional; `proves: 1` | Not required before Install; the install step triggers or requests the restart |
| `install.start` | install | Backend `state.steps["install.start"]` from root, running install or installed state; or check | "Install CarPlay"; `proves: 1`; `hero: "install"` |
| `install.access` | install | Backend `state.steps["install.access"]` from `state.access.root` plus method; or check | Root password field only when `needsPassword()` |
| `install.copy` | install | Backend `state.steps["install.copy"]` from `state.install.state == "done"`; or check | Install task progress comes from `state.install.steps` |
| `finish.service` | finish | Backend `state.steps["finish.service"]` from `state.test.done` and `service_active`; action `test` | Shows "The first service test failed; the automatic second test passed." when the second test succeeded after a first failure |
| `finish.ready` | finish | Last step; person/time | "CarPlay is installed"; "Disconnect the laptop" when the fixed address is set; no iDrive menu entry |

Old IDs removed in 0.10.0: `prepare.charger`, `prepare.esys`, `prepare.unplug`,
`plug.armrest`, `plug.adapter`. Do not add them back; the Start page covers the
charger, and `plug.cable` combines adapter and cable.

## Step fields

| Field | Purpose |
|---|---|
| `id` | Step name for `state.steps`, `F31.verify` and tests |
| `part` | Group shown in the part list; must match `PARTS` |
| `title`, `text` | Heading and instruction |
| `scene` | 3D scene name |
| `control` | Panel renderer name in `CONTROL` (`coding`, `install`, `access`, ...) |
| `check(S)` | Own test on `/api/state`; return `true`, a short string, or `false` |
| `action`, `actionLabel` | Backend action button (`data-action`) and label |
| `confirm` | Manual confirmation label when only a person can decide |
| `when(S)` | Hide the step when false |
| `optional` | May be skipped |
| `proves` | A pass here proves all earlier steps |
| `timer` | Countdown (the 60-second media wait) |
| `hero` | Large icon and title ("install" or "done") |
| `last` | Final step; no check |
| `how` | Rows shown under the text; row 1 lights up for the first 3D act |
| `signal` | Description shown in Details > Step wiring |
| `placeholder` | Marker for a step with no real signal; the wiring table shows it as Placeholder. Prefer an explicit person confirmation without pretending a sensor exists |

Verification precedence in `result(t)`: backend `state.steps[id]` first
(boolean or `{done, detail}`), then `check(S)`, then locally confirmed
`ui.hand[id]` (from a person, a timer, the E-SYS confirm or `F31.verify`).
If no backend entry exists for an ID, the step keeps its own check or manual
confirmation. `proves` and the latch only fill earlier steps; they do not
invent backend state.

## Real backend signals (`state.steps`)

`App.snapshot()` calls `_step_signals(data)` in `installer/core.py` and adds
`steps` to `/api/state`. Only backend-proven steps are emitted:

- `prepare.obd`: `obd.ran` and `obd.ok`;
- `prepare.coding`: `direct.status` in `done`, `already_hybrid` (automatic
  coding only; never from an E-SYS local NCD edit);
- `stick.prepare`: `flic.prepared`;
- `plug.cable`: `network.armrest_ready`;
- `connect.network`: `network.configured`;
- `connect.radio`: SSH 22 open, DLT 3490 open, or an active link;
- `install.start`: installed, running install task, or root access ready;
- `install.access`: root access, with the access method;
- `install.copy`: install state `done`;
- `finish.service`: test done and service active.

Everything not listed (USB stick and iDrive steps, E-SYS confirmation, finish,
and steps a person must confirm) is a real check or an explicit person
confirmation. The Details > Step wiring table shows the source for each step:
Backend, Signal, Live check, Placeholder or Choice.

## Automatic preparation (`state.auto` and `state.direct`)

- `state.direct.available` is true only when valid direct coding keys are
  loaded. The keys are not in the source ZIP; both labeled EXEs in the private
  repository `dist/` and AirDrop include them. Source runs therefore show
  automatic coding disabled.
- `state.direct` holds the direct coding result: status, message/error, VIN,
  HUTR, signature validity, backup path, update time, and the final fields
  `verified`, `verification`, `verification_attempts`, `restored`, `fallback`.
  The coding panel in the UI and Details > Automatic coding read it. The panel
  shows the Verification, Verification tests, Backup restore, Fallback and
  Backup rows. `autoMode()` is `!ui.esys && state.direct.available`.
- `state.auto` holds automatic preparation: status (`idle`, `running`, `done`,
  `error`), stage (`obd`, `coding`, `network`, `ready`), message, error and
  timestamps. The live line and alerts read it.
- The `auto_prepare` action runs OBD2/ENET discovery, validates the vehicle
  data (BTLD 00001ABA and CAFD 00000DED), reads and backs up coding, verifies
  the existing signature, writes HUTR 01 with a fresh signature, verifies the
  write with a full post-write readback test, runs a second read-only
  verification test if the first fails, resets the head unit and prepares the
  armrest network. If the write fails or both verification tests fail, the
  backend restores the original coding and CPS from the backup and verifies the
  restore; the outcome is in `state.direct` (`verified`, `verification`,
  `verification_attempts`, `restored`, `fallback`) and in the error/log text.
  The coding step and Details show the Verification, Verification tests,
  Backup restore, Fallback and Backup rows. The UI treats `state.direct` as
  the source of truth and must not show "written" before the backend reports
  done/already_hybrid.
- If the automatic restore could not be confirmed (`state.direct.restored` is
  false and `state.direct.error` or `state.direct.fallback` reports a restore
  failure), `directUncertain()` is true. Both the UI and `_act_auto_prepare`
  lock further automatic coding attempts. The car state is uncertain; the
  backup, log and error must be reviewed before any manual recovery. The lock
  is persisted in `coding_restore_uncertain.json` in the installer data folder,
  is loaded at startup, and also makes `_act_install` refuse to run and the UI
  disable the Install CarPlay button. A corrupt or unreadable lock file fails
  closed. Do not delete it until a manual car-side check has confirmed the
  coding state.
- In two-port mode the automatic network stage tries active Ethernet
  interfaces other than the OBD interface (preferring a newly appeared,
  link-local or unconfigured interface, and a previously configured selected
  interface). It configures one candidate, waits for DLT 3490 or SSH 22, and
  restores that interface's previous address before trying the next. It marks
  `state.network.armrest_ready` only after the head unit answers. In one-port
  mode the OBD stage adds the link-local address itself if the interface has
  none before discovery.
- In the automatic path, the backend `state.steps["prepare.coding"]` entry
  appears only after direct coding reports done or already_hybrid. The step
  can also complete from its own check when root or SSH/DLT is already open
  ("not needed"), or through the manual E-SYS confirmation in the E-SYS path.
  `state.auto` messages and `state.task` drive the live spinner; the UI never
  advances the step on its own.

## Install path, verification and safety rollback

- The install task does network, access, preflight, backup, upload, configure
  service, start service and test. `state.install.steps` is the progress list.
- **First service test:** after service start the installer polls for an
  active service (about 15 seconds in the current implementation).
- **Second service test:** if the first test fails, the installer runs a second
  test automatically (about 10 seconds); the user does not click again. If the
  second passes, the install is accepted and the UI adds "The first service
  test failed; the automatic second test passed."
- **Safety rollback:** if both tests fail, the install task runs the rollback
  script automatically. If that rollback script fails, the UI reports that the
  state is uncertain and the backup remains. Completion means the script
  exited with its success marker; it is not a per-file hash verification, so
  review the log. Test results and history are in `state.test.attempts` and
  `state.test.history`; the rollback outcome is in `state.rollback.state` and
  `state.rollback.message`. The install ends in an error state, not done.
  Details > Rollback remains the manual action while a backup is available.
- A prep dialog for "Install CarPlay" does not exist. Do not reintroduce one
  without changing this document and the tests.

## E-SYS manual fallback (`state.hutr`)

- The coding step renders the E-SYS guide when manual mode is active. It has
  three checkpoints: Read Coding Data in E-SYS (target F020, HU_ENTRYNAV),
  find the CAFD 00000DED NCD and set HUTR 00 -> 01 in the local file (backup
  and SHA-256 shown), then Save and Code NCD in E-SYS and confirm.
- Actions: `hutr_scan` (optional path), `hutr_prepare` (confirmed path; writes
  only the local NCD), `hutr_restore` (local backup). The confirmation dialog
  "Is the E-SYS coding finished?" sets the hand result only after the re-scan
  still shows HUTR 01. E-SYS still signs and writes the car.
- `state.hutr` holds the scan/prepare/restore state used by the panel and
  Details. `state.steps` deliberately does **not** mark `prepare.coding` done
  from a local NCD edit. The USB-stick fallback link marks the step with "USB
  stick fallback" and shows the `stick.*` steps.
- Links in the panel: `ESYS-HUTR-GUIDE-EN.md` (in-app guide), the public E-SYS
  manual PDF, and "Copy workshop request". The guide text lives in
  `docs/ESYS-HUTR-GUIDE-EN.md`.

## One-port and two-port flow

- `state.network.one_port` holds the mode. `POST /api/one_port` with
  `{"enabled": true|false}` changes it. Buttons appear on the Start page, in
  the coding step, in the OBD2 step, in the network step and in Details; they
  are disabled while `task.running` or a UI request is in flight.
- Two ports: keep the OBD2/ENET cable on its own laptop interface (169.254.x.x)
  and the armrest adapter on the second interface. Install can use the OBD2
  UDS reset.
- One port: use the only Ethernet port for OBD2/ENET first. After coding,
  unplug it from the laptop and connect the armrest adapter to the same port.
  The installer adds 169.254.254.253/16 itself, sends no OBD2 reset and may ask
  for an ignition cycle. There is no separate "Unplug the OBD2 cable" step.
- Automatic preparation waits for the cable swap in one-port mode and for the
  second interface in two-port mode. The install step repeats the mode note and
  the manual-restart hint only when the live access message asks for it.

## API surface used by the UI

- `GET /api/state`: full state, including `build`, `features`, `steps`,
  `direct`, `auto`, `hutr`, `network`, `obd`, `hu`, `access`, `install`,
  `test`, `rollback`, `task`, `logs`.
- `GET /api/doc?file=...`: Markdown documents for Help.
- `POST /api/action`: `{"action": "..."}` plus optional `password` and `path`.
  Actions: `refresh`, `network_up`, `network_down`, `probe`, `obd_probe`,
  `access`, `flic_prepare`, `hutr_scan`, `hutr_prepare`, `hutr_restore`,
  `auto_prepare`, `install`, `test`, `rollback`, `restart`. Only one task runs
  at a time; a second start returns 409.
- `POST /api/interface`: `{"name": "..."}`; `POST /api/one_port`:
  `{"enabled": bool}`. Both are rejected while a task runs.
- In demo mode (`--demo`) the same actions return simulated state and touch no
  files or networks on the car. Demo still requires the direct coding
  availability flag to be set by the demo setup; it is not a key test.

## Demo and F31 test API

- `--demo` sets a visible Demo marker, starts clean at the Start page and shows
  the full two-click flow (Start -> automatic preparation -> Install CarPlay),
  including network, install and test; HUTR/E-SYS actions exist only in the
  with-ESYS variant. It does not verify hardware, keys or the car, and a
  prepared FLIC file does not override the automatic path unless the stick
  fallback is selected.
- In the browser console:

```js
F31.steps();                         // ids, verified, by, detail, current
F31.verify("plug.cable", "manual");  // mark a step by hand
F31.reset("plug.cable");             // reopen one step
F31.reset();                         // reset the tutorial
F31.go("finish.service");            // show a step without verifying it
```

- sessionStorage key `f31_tutorial` keeps hand confirmations, latches, the
  stick path, `begun` and `esys`; "Start the tutorial again" in Details clears
  the local state. Reloading the page does not clear backend state.

## Editing checklist

- Keep every `id` matched by `_step_signals` and tests in sync.
- Do not claim automatic success before `state.direct` reports done or
  already_hybrid; do not claim install success before the service tests report
  done.
- Keep hidden steps tied to `when` (USB stick path) and keep `plug.cable` out of
  the USB-stick path.
- Keep "no install confirmation modal"; only rollback and HUTR/E-SYS actions
  ask for confirmation.
- After a UI change, rebuild the ZIP and EXE, run
  `python3 -m unittest discover -s installer/tests -p 'test_*.py' -v` and
  verify the demo flow in a browser. Real-car behavior remains a separate gate.
