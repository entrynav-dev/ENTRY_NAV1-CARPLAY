# FLIC Path-Injection Fallback - Directory/Separator Command Design (2026-12-26)

W9 / shared task `task-9`. No hardware was touched. No exploit, installer or
firmware file was edited. All artifacts are under
`research/flic-pathinject-2026-12-26/`.

Lead decision at hand-off: the installer default is W1 `w1-cmd` (single
`p.mp4`, `c_str` gadget, command inside the payload). The URL/path trick in
this report is a research **fallback** only. The report therefore documents
what would be needed if `w1-url` is ever promoted; it does not propose changing
the default installer.

## 1. Result

The directory-name command injection is technically sound and was executed
locally end to end through the shell, `x.sh`, the stock `bootstrap.sh` and a mock
root stage. The original example `/media/usb0/...` is wrong: the stock CEConn
mounts a FAT stick at `/media/<ID_FS_UUID>` (or `/media/mass-storage<N>` when
the UUID is empty). A mount-name-independent command was built and tested:

```text
/media/<mount>/flic;sh$IFS$(find$IFS/media$IFS-name${IFS}flicx.sh);#/flicx.mp4
```

It expands to three shell steps:

1. `/media/<mount>/flic` fails ("not found").
2. `find /media -name flicx.sh` locates the helper at the mount root;
   `sh /media/<mount>/flicx.sh` runs it.
3. `#/flicx.mp4` is a comment. The real FLIC file exists at the literal path
   below the two directories and is what the media browser plays.

The two braces in `${IFS}` before `flicx.sh` are mandatory: `$IFSflicx.sh`
parses as the variable `IFSflicx` and makes `find` receive `-name.sh` (observed).
The same USB tree and launcher work for the `g_file_test` call site (requires
LUM priming plus replug) and for the better `g_uri_unescape_string` call site
(auto-advance or replay, no replug).

Hard blockers are unchanged and listed in section 7: the W1 resolver is still
experimental, the HMI has never been seen navigating these names, no real vfat
mount was possible in the container, and the service process must survive the
FLIC payload until the next trigger.

## 2. Verified target facts

### 2.1 `g_file_test` call site and preconditions

Binary: `vmostAuxInUSB` (non-PIE, ARM), SHA-256
`98a9136fcab605cd4003358a9b48f691139a9a0c7458492c6887aac61311eb88`.

- `CSimAuxiliaryInput::restoreLumPlaylist` at `0xc6374` (argsite report).
- The two calls are at `0xc7744` and `0xc7778`, both with
  `CTrackInfo::getURL().c_str()` as the first argument.

```text
c7740: mov r1, #1          ; G_FILE_TEST_IS_REGULAR
c7744: bl g_file_test@plt
c7774: mov r1, #0x10       ; G_FILE_TEST_EXISTS
c7778: bl g_file_test@plt
```

The disassembly values are 1 and 0x10. GLib's enum is
`G_FILE_TEST_IS_REGULAR = 1`, `G_FILE_TEST_EXISTS = 16`; some peer reports swap
these labels, the code order is regular-then-exists. Both calls are reached
only when:

- the device is MSD (`usbDevice()->type() == 3`);
- one of the four saved LUM entries matches `usbDevice()->id()` and the device
  type;
- the restored LUM playlist is non-NULL;
- the saved `CurrentTrackID` is found in that playlist.

If any condition fails, the code falls back to `autoplay()` and never reaches
either `g_file_test` call. With the GOT slot rewritten to `system`, the first
call becomes `system(URL)`:

- `x.sh` exit status 0 -> `system` returns 0 -> the second `g_file_test` is
  skipped and the function falls into the autoplay branch. The command already
  ran once.
- non-zero exit status -> the second call also becomes `system(URL)`; the
  command runs again. `x.sh` therefore exits 0 itself and is idempotent.

This is the same raw URL that `g_uri_unescape_string` receives in
`buildCurrentPlayingDirectoryPath` (`0xca1bc`, argsite rank 1). The fallback
design uses one tree and one launcher for either target.

### 2.2 Track URL is a raw absolute path

`CMediaContentManager::RetrievePlaylistFromBrowseSync` (`libauxin-mcm` at
`0x843c4`) builds the full path for each directory entry as
`dirPath + "/" + d_name` and calls `CTrackInfo::setURL(fullPath)` at `0x848e4`
and `0x8499c`. There is no `file://` prefix and no percent encoding. Confirmed
independently by flic-argsite (`research/flic-argsite-2026-12-26/REPORT.md`,
section 4.1) and by the decompilation used there.

`buildCurrentPlayingDirectoryPath` does apply the regex `/media/(.+)/.+` and
later `g_uri_unescape_string(URL)`; neither changes a path that contains only
`; $ ( ) { } # - .` and no `%`. The URL used as the first argument to the
hijacked call is the full path, not a title or a URI.

### 2.3 Mount path: `/media/<ID_FS_UUID>`, not `/media/usb0`

This was verified from the stock `ceconn` binary and its configuration; it is
the most important correction to the task brief.

- `ceconn/etc/platform.conf`:
  `MOUNTPOINT_ROOT_DIRECTORY=/media/`,
  `MASS_STORAGE_DIRECTORY_PREFIX=mass-storage`,
  `MOUNT_POINT_UID=2017`, `MOUNT_POINT_GID=2017`, `MOUNT_READONLY=YES`.
- `C_MassStorageDeviceWorker::ComposeNewMountPoint` at `0xa1f34`:
  - worker constructor stores the root at `+0x88` and the prefix at `+0x8c`;
  - UUID branch: `result = root + uuid` -> `/media/<ID_FS_UUID>`;
  - fallback branch: `result = root + prefix + counter` ->
    `/media/mass-storage<N>`;
  - debug strings: "UUID can not be used because is NULL. Composing a different
    mount-point name." and "Generated mount-point name: '%s'".
- `C_MassStorageDeviceWorker::MountPartition` at `0xa3210` logs "uuid '%s'"
  and calls `ComposeNewMountPoint` with that value.
- `vmostAuxInUSB` receives the resulting `mountPath` in the CEConn D-Bus
  `DeviceAttached` signal (`CDeviceManager::on_device_attached`, GValueArray
  index 3) and logs `mountPath = %s`. It has the regex `/media/(.+)/.+` but
  does not create the mount path.

My local FAT32 image had UUID `7FC1-4FD5` (blkid) and would be mounted at
`/media/7FC1-4FD5` by this code, not at a fixed USB name. The mount point and
the `media` user permissions (`uid=gid=2017`, vfat `umask=002`) mean the tree
is readable by `vmostAuxInUSB`. It is mounted read-only per config; reading,
`find` and `sh script` still work.

Consequence: a directory tree must not bake `/media/usb0` into its command.
The recommended command below is mount-name independent; the `find /media`
step resolves whatever CEConn named the mount.

### 2.4 LUM, replug and persistence conditions

- On stick removal, `CAbstractDevice::onDeviceRemoved` (`0x14ded0`) calls
  `CSimAuxiliaryInput::saveLumPlaylist` at `0x14dfe0` before resetting the
  current-track state. This updates the in-RAM LUM vector; the next attach in
  the same `vmostAuxInUSB` process can match it.
- The disk flush `saveLumDataToPersistentStorage` is called from `shutdownCb`
  (`0xbc8a8`), which runs on the PSM `Prepare2Stop` state (ignition/sleep
  shutdown). A pure replug does not write the JSON; a clean shutdown does.
- LUM storage is a JSON serializer (`libauxin-serializer.so.0.0.1`, jansson):
  base `getHomePath() + "/.json"`; per instance directory
  `/home/media/.json/AuxInUSB_0x0C/` (instance 12; instance 13 is `...0x0D/`);
  datasets `0.json`..`3.json`. `CJsonSerializer::setPlaylist` and
  `getPlaylist` call `CTrackInfo::getURL`/`setURL`, so the raw URL is stored as
  a JSON string and survives a round trip. (Corrected serializer name format:
  `AuxInUSB_0x0%X` with decimal instance number; see the evidence file.)
- The LUM entry must match the device ID and type on reattach. Whether the
  DeviceID is stable across replug was not verified; it is a bench item.
- The service units have no `Restart=` and a crash loses the GOT arming. The
  payload must leave `vmostAuxInUSB` alive until the trigger (unplug/replug for
  `g_file_test`, or EOS/second `playTrack` for `g_uri_unescape_string`).

### 2.5 Listing and playback constraints

The media-trigger workstream (flic-player) verified:

- `.mp4` is accepted by the mcm **audio** extension filter and by the Bullet
  whitelist; `scanMSDDirectoryRecursively` uses the audio filter.
- The mcm POSIX **video** filter rejects `.mp4`. The HMI "Video" category must
  not be used. The usable views are Directory/Folder or Music/all audio.
- In the POSIX folder listing, the URL is the raw path and the displayed title
  is the basename without extension (`flicx.mp4` -> `flicx`).
- Files of 4096 bytes or less do not reach a FLIC frame; the resolver payload
  must stay above 4096 bytes (current ~7 KB).
- TagLib fails on FLIC content but the indexer stores a fallback record; no
  metadata is required.

With a nested tree the normal "only file at the mount root" autoplay shortcut
cannot be relied on; the owner must open the Directory view and navigate. The
UI text in section 6 reflects this.

## 3. Command design

### 3.1 FAT constraints

VFAT long names forbid `" * / : < > ? \ |` and control characters. They allow
`; $ ( ) { } # - . _ , + = @ ~ ! ' [ ]`. A slash cannot appear inside a
component; every `/` in the command string comes from a path separator. A helper
script at the USB root therefore supplies the payload; the FLIC file itself
sits at the end of the path.

FAT LFN names are stored as UTF-16 and returned by Linux vfat unchanged
(ASCII here). Avoid trailing spaces and dots; none of the names below use
them. Every component is well under 255 bytes.

### 3.2 Variant A (recommended): literal `/media`, two folders, mount-name independent

USB root (dedicated FAT32 stick, one partition):

```text
<usb root>/
  flicx.sh
  flic;sh$IFS$(find$IFS/
    media$IFS-name${IFS}flicx.sh);#/
      flicx.mp4
```

The resulting raw track URL is:

```text
/media/<mount>/flic;sh$IFS$(find$IFS/media$IFS-name${IFS}flicx.sh);#/flicx.mp4
```

Shell walk-through with `/bin/sh -c <URL>`:

```text
/media/<mount>/flic          command word -> ENOENT (harmless)
;                            statement separator
sh$IFS$(find$IFS/media$IFS-name${IFS}flicx.sh)
  inner: find$IFS/media$IFS-name${IFS}flicx.sh
       -> find /media -name flicx.sh  (field split on default IFS)
       -> /media/<mount>/flicx.sh
  outer: sh /media/<mount>/flicx.sh
;#/flicx.mp4                 comment to end of line
```

Notes:

- `$IFS` is not set in the service environment files and defaults to
  space/tab/newline in POSIX sh. The command uses it for every space in the
  injected text.
- `${IFS}` is required when the next character is a name character
  (`-name${IFS}flicx.sh`). `$IFSflicx` is a different variable name. My first
  test failed exactly this way (`find: unrecognized: -name.sh`); the evidence
  keeps that negative run.
- `find` is `/bin/find -> /bin/busybox` in the EVFS and `/bin` is in the
  service PATH (`/opt/media/etc/environment`). `/bin/sh` is BusyBox ash.
- `find /media` must return exactly one helper. Use one stick and one copy of
  `flicx.sh`. Multiple partitions/sticks with the same helper would make `sh`
  treat extra paths as positional arguments. A unique script name is chosen
  for this reason.
- `find` traverses the entire `/media`; the tree is tiny. Stderr is suppressed
  in the launcher.
- No `|`, `*`, `?`, `<`, `>` or `$()` needs to appear literally in the
  command except the single `$(...)`; the command text is made entirely from
  permitted FAT characters and path separators.
- The first failed command prints `/bin/sh: /media/<mount>/flic: not found`.
  It is harmless; the separator after it is handled by the shell.

### 3.3 Variant B (optional): one folder, uses `$PWD` as slash source

```text
<usb root>/
  flicx.sh
  flic;sh${IFS}$(find${IFS}${PWD}media${IFS}-name${IFS}flicx.sh);#/
    flicx.mp4
```

URL:

```text
/media/<mount>/flic;sh${IFS}$(find${IFS}${PWD}media${IFS}-name${IFS}flicx.sh);#/flicx.mp4
```

`${PWD}` expands to `/` if the media process works in `/`. The service has no
`WorkingDirectory=` and the binary imports no `chdir`/`daemon` call, and
systemd's default working directory is `/`; in the chroot test with `cwd=/` the
variant worked. This is not hardware-proven. If the process ever changes cwd,
the command silently searches the wrong directory. Variant A has no such
dependency and is therefore the recommended fallback.

### 3.4 Is a single-file or one-directory variant possible?

- A true single-file upload is not practical. The shell must execute something
  after the `;`; the FLIC file cannot be both a valid FLIC stream at offset 0
  and a shell script, and redirection/pipe characters are forbidden in FAT
  names. At least the helper (`flicx.sh`) is needed, plus the FLIC file and
  the directories that carry the command.
- Variant A needs two directories because a literal `/` cannot be placed in a
  filename and the command needs `/media`; the path separators supply those
  slashes.
- Variant B reduces this to one directory by generating `/` from `$PWD`.
- Shell variables such as `$IFS` (space), `$PWD` (slash) and command
  substitution are the only way to build the needed shell syntax from FAT
  names. `%`, `~` and backticks were not needed and add failure modes.

### 3.5 Return value of `system()`

- `g_uri_unescape_string` call site: the return value is stored in
  `RaiiHandle<char,...>` and used as `char *`. `system()` returns an `int`.
  Exit 0 becomes NULL and is handled by the URL-preserving fallback; a nonzero
  small integer would be treated as a pointer and likely crash. The launcher
  must always exit 0.
- `g_file_test` call site: 0 means false, nonzero means true. Exit 0 runs the
  command once and falls back to autoplay; nonzero runs the command twice.
- The launcher logs and exits 0 even when the payload file or bootstrap is
  missing. It is idempotent via `/tmp/flic_stock_root_done`.

## 4. `x.sh` launcher and FLIC extraction

Files: [`x.sh.template`](x.sh.template) and [`make_tree.py`](make_tree.py).

The installer would generate `flicx.sh` with two substitutions:

- `@FLIC_PATH_EXPR@`: a shell word made of `"$M"` plus single-quoted directory
  names and file name, e.g.

```sh
F="$M"/'flic;sh$IFS$(find$IFS'/'media$IFS-name${IFS}flicx.sh);#'/'flicx.mp4'
```

- `@BOOT_OFFSET@`: offset of `bootstrap.sh` inside the FLIC file.

Launcher logic:

1. `M=${0%/*}` recovers `/media/<mount>` from `$0` (the injected command starts
   it as `sh /media/<mount>/flicx.sh`); fallback `/media` only if `$0` has no
   slash.
2. Exit 0 immediately if `/tmp/flic_stock_root_done` exists.
3. Check the exact FLIC path exists.
4. `dd if="$F" of=/tmp/flicx_boot bs=1 skip="$BOOT_OFFSET"`; `chmod 755`;
   require non-empty.
5. `sh /tmp/flicx_boot "$F"`; `bootstrap.sh` receives the FLIC path and
   extracts `root_stage.sh` at `@ROOT_OFFSET@`, then runs it directly if uid 0
   or calls the psmd `CreateNewUser` injection.
6. `exit 0` always.

Test evidence: [`evidence/shell_pathinject.txt`](evidence/shell_pathinject.txt)
and [`evidence/target_ash_expansion.txt`](evidence/target_ash_expansion.txt).
A chroot with static x86-64 BusyBox (ash 1.35) ran the literal URL;
`flicx.sh` extracted a bootstrap at offset 8192 from a mock FLIC, the stock
`bootstrap.sh` extracted a mock root stage at offset 12288, and the root stage
reported `uid=0`. A second identical command produced no second launch.
The target EVFS BusyBox ash under `qemu-arm-static` (7.2.22) expanded the same
command text with function stubs and called `sh` with exactly
`/media/ABCD-1234/flicx.sh`; `sh -n` accepted the generated launcher. Child ARM
execs cannot run in the qemu container without binfmt_misc, which is why the
full filesystem run used BusyBox ash in chroot and the target ash test used
stubs.

Offset formatting: the generated launcher uses plain decimal. The stock builder
writes `@ROOT_OFFSET@` with `:06d` (e.g. `006144`); host GNU `dd` and BusyBox
`dd` both parse that as decimal (tested). The EVFS `/bin/dd` is a separate
GNU-style binary (not the BusyBox applet); it did not execute under the qemu
container, so its leading-zero parsing is a bench item. Using plain decimal for
both offsets removes the question.

FLIC size risk: appending `bootstrap.sh` and `root_stage.sh` after the resolver
payload increases the file from the ~7 KB resolver size to roughly 15-25 KB.
The known-layout builder already appends them and its qemu RCE test passed, but
the W1 resolver's heap/PLT behaviour after the FLIC frames must be re-tested
with the exact final file. If W1 needs a pure resolver file, make `flicx.sh`
self-contained with the root stage (or keep `bootstrap.sh` as a separate
file at the USB root) instead of extracting from the FLIC; the command and UI
layout are otherwise unchanged.

## 5. VFAT validation

The container lacks `CAP_SYS_ADMIN` and `/dev/fuse`, so a Linux vfat mount was
not possible. The filesystem was built and read with `mkfs.vfat`, `mtools`
(`mmd`, `mcopy`, `mdir`) and checked with `fsck.vfat`; evidence:
[`evidence/fat_image.txt`](evidence/fat_image.txt).

- `mkfs.vfat -F 32` accepted the image; `blkid` reported
  `UUID="7FC1-4FD5"`, `TYPE="vfat"` (an example of the CEConn mount name).
- `mmd`/`mcopy` created the exact long names. `mdir -/` shows:
  `flic;sh$IFS$(find$IFS`,
  `media$IFS-name${IFS}flicx.sh);#`, and `flicx.mp4` with 12503 bytes.
- `fsck.vfat -n` reported no errors.
- Reading the deep file back with `mcopy` matched the source SHA-256 exactly.
- Negative controls: mtools rejected `|`, `*`, `?`, `<`, `>`, `"`, `\` and a
  trailing dot. The names used in the tree contain only allowed characters.
- The negative/positive name tests and the readback prove the bytes and names
  are a valid FAT32 tree. Linux vfat's long-name read path is expected to
  expose the same names; the actual mount is a bench check.

The CEConn mount is read-only (`MOUNT_READONLY=YES`) with uid/gid 2017 and
umask 002. Reading the helper and FLIC with `find`, `dd` and `sh` requires no
write access to the stick.

## 6. Installer and UI changes (only if this fallback is promoted)

The current installer contract (`flic_prepare`) produces a single FLIC file and
the UI tells the owner to copy that file to the USB root and play it. The path
fallback changes the deliverable from one file to a tree.

### 6.1 Backend

- `flic_prepare` builds a ZIP (or directory) containing `flicx.sh` and the
  variant-A directory tree with `flicx.mp4`.
- It must use the installer's own public key
  (`~/.f31-carplay-installer/ssh/id_rsa.pub`) in the root stage, as before.
- It must obtain the two offsets from the FLIC builder and pass them to
  `make_tree.py` (or generate the launcher itself). The builder currently
  prints `boot_off` and `root_off`; adding a manifest/JSON return or an API
  call is cleaner than parsing stdout.
- State should expose `prepared`, the ZIP/tree path, filename, sha256, size,
  the chosen target symbol and the ordered UI steps; on failure it should
  report which builder step failed.
- The command/tree does not depend on the USB file-system UUID, so the
  installer must not assume or require `/media/usb0` or a fixed UUID.
- No OBD2 reset and no DLT/SSH attempts for this fallback; the existing FLIC
  no-DLT flow remains the trigger path.

### 6.2 ZIP and USB layout for the owner

The ZIP root (not a subfolder) contains:

```text
flicx.sh
flic;sh$IFS$(find$IFS/
  media$IFS-name${IFS}flicx.sh);#/
    flicx.mp4
```

Instructions:

1. Format a dedicated USB stick as FAT32 with one partition.
2. Extract the ZIP; copy the **contents** of the ZIP (not the ZIP and not an
   enclosing folder) to the USB root. The root must contain `flicx.sh` and the
   folder whose name begins with `flic;`. On Windows/macOS use normal
   extraction; the names contain `; $ ( ) { } #` and need long-file-name
   support (FAT32 has it).
3. Keep only this tree on the stick (no other media files, one copy of
   `flicx.sh`).
4. The car displays the file as `flicx` (the `.mp4` suffix is stripped in the
   title). `flicx.sh` is not a supported media extension and should not appear
   in the media list.

### 6.3 UI steps to show (draft)

1. "Insert the prepared USB stick. Press MEDIA and select the USB source."
2. "Open the **Directory / Folder** view (or the Music/audio list). Do **not**
   open the Video category."
3. "Open the only folder (its name begins with `flic;`), then open the only
   folder inside it. Select the entry `flicx` and press Play."
4. Trigger depending on the W1 target:
   - `g_uri_unescape_string` fallback: keep the stick in place until playback
     ends. The automatic advance at EOS re-enters `playTrack` and runs the
     command. If nothing happens, press Play/replay once.
   - `g_file_test` fallback: after playback has started and the FLIC payload
     has run, remove the stick and insert it again in the same drive; wait
     about 60 seconds. Do not remove it before the payload has run.
5. "Remove the stick, connect the DUB-E100/AX88772B adapter, connect the
   laptop and click `Install CarPlay`."

Do not tell the owner to autoplay or to use the Video category; the nested file
is unlikely to be the root autoplay track, and `.mp4` is rejected by the video
filter. The directory names are long; the "only folder" wording is intentional
so truncation on the HMI does not break the instruction. The UI can show the
exact tree as a diagram for reference.

## 7. Blockers, unknowns and bench gates

| Area | Status / confidence | Blocker or test |
|---|---|---|
| Shell command and mount-name independence | Verified locally (chroot BusyBox ash; target ash expansion) | Real HMI must allow selecting the nested file |
| Mount path `/media/<ID_FS_UUID>` | High; static CEConn proof + blkid of test image | Confirm on bench which instance/service owns the port and the exact mount string |
| Raw URL, no escaping | High; browse code + JSON serializer | Confirm Bullet DB-backed folder listing once indexing completes; POSIX path is proven |
| VFAT names | High for filesystem format; Linux mount untested in container | Mount on bench; check HMI display and selection of `; $ ( ) { } #` |
| `g_file_test` trigger | Medium; code path and onDeviceRemoved save verified | Same process across replug, DeviceID stability, LUM branch unresolved PLT slots, payload survival |
| `g_uri_unescape_string` trigger | Medium-high; call path verified; EOS depends on player | EOS auto-advance and unresolved PLT slots; manual replay is fallback |
| W1 resolver | Out of scope; experimental | Must actually call `system()` with the URL under ASLR; see flic-stock/argsite |
| FLIC trailer size | Unverified for resolver | If scripts are appended, run the W1 qemu test with the exact final file |
| `dd` leading-zero offset | Host GNU/BusyBox decimal; EVFS dd not runnable here | Use plain decimal and/or bench test the EVFS `/bin/dd` |
| Service cwd for variant B | Medium-high (`/` by systemd default, no chdir import) | Prefer variant A; verify only if variant B is wanted |
| HMI display/HMI path handling | Unknown | Bench: does the Directory view show and play the nested weird-named file? |

No failure was found in the local command, FAT name, serializer or extraction
paths. The remaining failures are hardware/trigger gates, not a flaw in the
directory-name encoding.

## 8. Confidence summary

| Claim | Confidence |
|---|---|
| USB mass-storage track URL is a raw absolute path | High (static, two independent workstreams) |
| Mount path is `/media/<ID_FS_UUID>` or `/media/mass-storage<N>` | High (CEConn decompile + config + blkid) |
| The recommended command parses and runs a mount-root helper | High (tested BusyBox ash; target ash expansion) |
| `x.sh` can extract and run bootstrap/root from the FLIC | High locally with mock layout; production W1 payload not tested |
| FAT32 accepts the exact tree names | High (mkfs.vfat/mtools/fsck/readback); Linux vfat mount not tested |
| `g_file_test` branch can be reached after replug | Medium (static; process/DeviceID/unresolved-slot gates) |
| `g_file_test` branch can be reached after clean shutdown | Medium (disk LUM proven; next-boot resume path not tested) |
| `g_uri_unescape_string` auto-advance path | Medium-high (static; EOS/player behaviour not run end to end) |
| HMI can navigate the weird folder names | Unknown; bench required |
| W1 resolver works on the real HU | Unknown; out of scope |

## 9. Artifacts and reproduction

- [`REPORT.md`](REPORT.md) - this report.
- [`x.sh.template`](x.sh.template) - generated launcher template.
- [`make_tree.py`](make_tree.py) - builds the USB tree and x.sh from a FLIC file
  and offsets; supports variants A and B; writes a manifest beside the tree.
- [`run_tests.sh`](run_tests.sh) - runs all local tests.
- [`tests/build_mock_flic.py`](tests/build_mock_flic.py) - mock FLIC layout with
  the real stock bootstrap and a mock root stage.
- [`tests/test_shell.sh`](tests/test_shell.sh) - chroot end-to-end test.
- [`tests/test_target_ash.sh`](tests/test_target_ash.sh) - target EVFS BusyBox
  ash expansion test under qemu.
- [`tests/test_fat.sh`](tests/test_fat.sh) and
  [`tests/build_fat_image.py`](tests/build_fat_image.py) - FAT32 image test.
- [`poc/usb-variant-a/`](poc/usb-variant-a/) - inspectable variant-A tree.
- [`poc/usb-variant-b/`](poc/usb-variant-b/) - inspectable variant-B tree.
- [`evidence/shell_pathinject.txt`](evidence/shell_pathinject.txt) - full
  command, logs, markers and the unbraced-IFS negative run.
- [`evidence/target_ash_expansion.txt`](evidence/target_ash_expansion.txt) -
  target ash argument expansion.
- [`evidence/fat_image.txt`](evidence/fat_image.txt) - FAT image, mdir, fsck,
  blkid, readback hash and negative controls.
- [`evidence/mount_naming_and_lum.txt`](evidence/mount_naming_and_lum.txt) -
  CEConn mount-naming, URL and LUM evidence with hashes.
- [`ghidra/`](ghidra/) - ceconn and serializer decompilation logs.

Reproduce:

```bash
cd /workspace/carplay-f31-entrynav/research/flic-pathinject-2026-12-26
./run_tests.sh
```

Expected: "all path-injection tests PASSED". The tests need `chroot`,
`qemu-arm-static`, `mkfs.vfat`, `mtools`, `dosfstools`, and the static
`busybox` from `busybox-static`; they write only under this research directory.
The `poc/` trees contain the mock FLIC used for the shell test, not a real
exploit.

## 10. Recommendation for the lead

1. Keep the default W1 `w1-cmd` path as decided; do not switch the installer to
   the URL fallback on the basis of this report.
2. If `w1-url` becomes necessary, use variant A and the mount-name-independent
   command. Have W5 generate a ZIP/tree from `make_tree.py` instead of a single
   file, and use the UI wording in section 6.
3. Before any real-car test of the fallback, settle the bench items in section
   7: HMI folder display/selection, mount path, same-process replug and LUM,
   DeviceID stability, FLIC size/trailer with the resolver, and the EVFS dd
   offset parse.
4. Keep the helper `flicx.sh` exit status 0 and idempotent; this is required
   for both call sites.
