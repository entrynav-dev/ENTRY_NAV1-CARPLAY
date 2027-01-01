# 26 Car FLIC Hardware Failure and HFS+ Route Assessment (2026-12-28)

Target: F31 EntryNav 1 (HU_ENTRYNAV, SW 130.026.001, CAFD
`00000DED_003_015_041`), parked, ignition on, charger connected.

Status at 21:04 CET: **no root, no SSH, no `FLIC_CAR26` marker**. TCP 3490 is
open on HU `eth0` (`203.0.113.10`), TCP 22 is closed, and the head unit is
stable after the USB playback tests. The FLIC USB route is **structurally
blocked by the audio-only player pipeline** and will not be retried with further
USB payload variants. The next root-capable route is the HFS+ CVE-2012-2319
workqueue exploit from the 130.008.003 field work; a 26-specific port is not yet
built because the external exploit generator and kernel audit material are not
in this workspace and no 26 `vmlinux`/symbol table has been recovered yet.

## 1. Result in one paragraph

The head-unit media service (`vmostAuxInUSB`, PID 628) really did open
`/media/284E-634B/p.mp4`, and `decodebin2` did instantiate the stock FLIC
decoder and expose its `video/x-raw-rgb` pad. The player's
`CMassStorageBackend::onPadAdded` handler links only `audio/x-raw*` pads and
logs `video pad ... ignored`; the video pad has no peer. The FLIC decoder
allocates its output buffer with `gst_pad_alloc_buffer_and_set_caps()` **before**
calling `flx_decode_chunks()`. With no peer, GStreamer returns
`GST_FLOW_NOT_LINKED`, so the FLIC chunk decoder never runs and no exploit
writes occur. This is independent of frame ordering: both the original W1
payload (exploit frame last, 301 frames) and a payload-first rebuild (one
16,412-byte frame, no pre-frames) produced the same `not-linked` failure and
neither armed the GOT. Four `buildCurrentPlayingDirectoryPath` executions in
the payload-first capture should have fired an armed `g_uri_unescape_string`
slot; all four logged the normal `/media/.../p.mp4` path and no command
literal, proving the GOT was never armed.

## 2. Live captures and physical actions

All times are CET. Three raw DLT captures were recorded with
`tools/car26_dlt_media_capture.py`; each was converted offline with
`tools/car26_media_capture_events.py`.

| Capture | Window | Physical action and result |
| --- | --- | --- |
| 1 | XX:XX:XX:XX:XX:XX | User replugged the stick; HMI recognized it and attempted playback at 20:16:36; the HMI reported no visible playback/error after the initial attempt. Capture recorded `playTrack`, `onPadAdded`, video pad ignored and `not-linked`. |
| 2 | XX:XX:XX:XX:XX:XX | Two replug/Play cycles (device reinit 20:30:11 and 20:31:05); no visible playback or error. Capture recorded `playTrack` at 20:30:25 and 20:31:17, several further Play attempts (14 total), no root markers. |
| 3 | XX:XX:XX:XX:XX:XX | Payload-first rebuild `p-first.mp4` copied to the stick as `p.mp4`; device reinit 20:43:46, playback 20:43:48, repeated Play at 20:44:11/12. Still no visible playback/error, no FLIC marker, TCP 22 closed. |

### 2.1 What the raw captures contain

Capture 1 (20:16:36 attempt):

- `vmostAuxInUSB` set the source to `/media/284E-634B/p.mp4` and ran
  `playTrack` -> `buildCurrentPlayingDirectoryPath`.
- `[tid=2055 I: onPadAdded @ 1290] new pad 'src0' from msd_decoder`.
- `caps struct 0: video/x-raw-rgb`.
- `video pad 'video/x-raw-rgb' ignored`.
- `GST error from msd_src: 'Internal data flow error.'` with debug info
  `gstbasesrc.c(2627): gst_base_src_loop (): /GstPipeline:pipeline/GstFileSrc:msd_src: streaming task paused, reason not-linked (-1)`.
- `PC_SetCurrentTrack failed, error -1 (GST stream error: GST_STREAM_ERROR_FAILED)`.
- `setPlayState old = MMStatusReady, new = MMStatusError`; subsequent
  `PC_Play ignored due to MMStatusError`.
- Cover-art extraction ran via TagLib (`ExtractAlbumCoverSync`), not GStreamer,
  and returned no cover art.

Capture 2 (two cycles) counted 14 `playTrack` events, 21 `onPadAdded` frames,
28 GST-error frames and zero `FLIC_CAR26` or `flic_stock` markers. Every attempt
ended in the same `not-linked` error. Multiple Play presses after the first
failure still entered `buildCurrentPlayingDirectoryPath`; if the W1 GOT had
been armed at any point, the next such call would have executed the embedded
command.

Capture 3 (payload-first) counted 8 `playTrack` events, 12 `onPadAdded` frames,
16 GST-error frames, 4 normal `Build Current playing directory path from
/media/284E-634B/p.mp4` log lines, and **zero** lines containing the embedded
command. The event extractor records this explicitly as
`normal_media_path_logs: 4`, `armed_command_literal_logs: 0`,
`FLIC_CAR26: 0`.

At 21:02 CET the vehicle state was rechecked: TCP 3490 OPEN, TCP 22 timeout.
The 20:29 FLIC watcher ran until its 1800 s timeout at 20:59 and never saw SSH
22 or a FLIC root marker. No root/SSH is claimed.

## 3. Why the FLIC payload cannot arm

### 3.1 The player links only audio caps

Ghidra decompilation of `libauxin-player.so.0.0.1` against the 130.026.001
binaries (ELF symbol address; Ghidra image base was `0x10000`):

- `CMassStorageBackend::onPadAdded` at ELF 0x61618 confirms two prefix tests:
  `audio/x-raw` and `video/x-raw`. For the audio prefix it links to the audio
  path; for the video prefix it only logs
  `video pad '%s' ignored` (string at file offset 0x88ed0). There is no branch
  that links a video pad.
- `CMassStorageBackend::createPipeline` at ELF 0x5fa54 creates the source,
  `decodebin2`, `audioconvert`, `volume` and `alsasink` elements. It does not
  create an `msd_vsink` element.
- `msd_vsink` exists only as a string at file offset 0x88cf4, referenced only
  by `CMassStorageBackend::isVideoSinkInPipeline` at ELF 0x60ef4 (a
  `gst_bin_get_by_name` lookup). No code in the library creates that element.
  `updateOverlay` (ELF 0x60f28) is consequently unreachable for this pipeline.
- The HMI log for the FLIC attempt confirms the player classified the file as
  audio: `[DevExBase] Is MedaiType Video 0`,
  `Is MediaType Audio 1`, and
  `CMultimediaEntertainmentInfoUpdaterUSB::setVideoAvailable(0)`.

### 3.2 GStreamer allocates output before decoding FLIC chunks

The target uses GStreamer core 0.10.36 and `gst-plugins-good` FLIC plugin
0.10.31. In `gst_flxdec_chain` (source
`gst-plugins-good-0.10.31/gst/flx/gstflxdec.c`, lines 559-619):

1. The decoder waits for a complete FLIC frame (`avail >= flxfh.size`).
2. It calls `gst_pad_alloc_buffer_and_set_caps(flxdec->srcpad, ...)`.
3. Only if that returns `GST_FLOW_OK` does it call
   `flx_decode_chunks(...)`, convert the frame and call `gst_pad_push`.

In GStreamer core (`gstreamer-0.10.36/gst/gstpad.c`,
`gst_pad_alloc_buffer_full` around lines 3132-3145), a src pad with
`GST_PAD_PEER(pad) == NULL` takes the `no_peer` path and returns
`GST_FLOW_NOT_LINKED` without allocating a buffer. Because
`CMassStorageBackend::onPadAdded` ignored the FLIC video pad, it has no peer.
Therefore step 3 is never reached: `flx_decode_chunks`, `flx_decode_delta_fli`
and every FLIC exploit write are skipped. The `not-linked` error seen in all
three captures is the upstream propagation of that failed push.

This also explains why a benign FLIC file reached the HMI error path quickly:
the error is produced at the first frame output allocation, not at a later
decoder stage and not because of an invalid container.

### 3.3 Payload ordering cannot fix an unlinked output pad

The original `p.mp4` used 300 benign warm-up frames followed by one large
payload frame (frame 300 of 301; frame size 16,412 bytes). A natural hypothesis
was that the first warm-up frame failed on output and stopped the stream before
frame 300. To test that, a payload-first build was made with:

```
python3 exploit/flic_stock/build_usb_payload.py \
  --out .../car26-flic/p-first.mp4 \
  --exploit w1-cmd \
  --root-stage exploit/flic_stock/root_stage_car26.sh \
  --pubkey-file ~/.f31-carplay-installer/ssh/id_rsa.pub \
  --filename p.mp4 \
  --pre-frames 0
```

Result and verification:

| Property | Value |
| --- | --- |
| Size | 16,540 bytes |
| FLIC header | 128 bytes, frames=1, width=0x100, height=0 |
| Single frame | offset 128, size 16,412, type 0xF1FA, 14 chunks |
| Boot offset / root stage offset | 532 / 2,366 |
| Embedded bootstrap / root stage | 1,834 / 14,174 bytes |
| Command | `f=$(find "/media" -name "p.mp4"|head -1);[ -n "$f" ]&&dd if="$f" of=/tmp/b bs=1 skip=000532 2>/dev/null;sh /tmp/b "$f";#` |
| SHA-256 | `76925232956137b166d9e8ee7269724ddde8ab1b70d7477fd201a7ecb84b2896` |
| Static verifier | PASS, fixed mode, arm `g_uri_unescape_string`, command at 0x197020, c_str gadget 0xb4d84 |

The payload frame was made first so that the decoder's frame-complete wait
returns until the whole 16,412-byte frame is buffered, and all 14 chunks are
decoded before the frame's first output push. That still cannot help, because
the output buffer allocation in step 2 fails before chunk decoding. The
hardware test confirmed the predicted result: the same `not-linked` error,
normal path logs, no GOT arm, no marker, no SSH.

### 3.4 Trigger path is present and would fire if armed

`CSimAuxiliaryInput::buildCurrentPlayingDirectoryPath` in `vmostAuxInUSB`
(decompiled at
`research/flic-argsite-2026-12-26/decompiled2/000c9a74.c`, function address
0xc9a74) takes the MSD `/media/(.+)/.+` branch, calls `std::string::c_str()`
for its log line and then unconditionally calls `g_uri_unescape_string` for
the current track URL (decompiled source lines 142-165). The W1 fixed mode
redirects the `c_str` GOT to a gadget returning the stored command and arms
`g_uri_unescape_string@got` to PLT0.

If either payload had armed the GOT, the next `playTrack` (each replug and each
Play press observed in the captures) would have done the following:

1. The `std::string::c_str()` call in the preceding log line would have returned
   the command pointer instead of the temporary URL string, so the log would
   have shown the embedded command text.
2. `g_uri_unescape_string` would have resolved `__libc_system` via the fake
   relocation and executed the command.

All captures show the normal `/media/284E-634B/p.mp4` in the log line, including
four such calls in the payload-first capture after the first failed playback.
Therefore the GOT was never armed, and no command or PSM call occurred. The
absence of `FLIC_CAR26` and the closed TCP 22 are consistent with this.

## 4. Secondary media and remote paths checked

- **Cover art / metadata:** `ExtractAlbumCoverSync` runs in `libauxin-mcm` and
  uses TagLib. In the captures it attempted to read `p.mp4`, found no cover art
  and returned. It did not instantiate `flxdec`. The GStreamer `tagreadbin`
  metadata path in `libauxin-mcm` is not invoked by the MSD playback flow; no
  tagreadbin or live-metadata log line appeared in any capture. Prior static
  analysis also concluded that the indexer cover-art pipeline does not load
  the FLIC decoder.
- **USB video flow:** `vmostAuxInUSB` contains the video service classes
  (`CSelectVideoFile`, `CCurrentVideoFileInfo`) inherited from the AuxIn
  interface, but `CSimAuxiliaryInput::onSelectVideoFile_startResult` at
  0xd21a8 only logs and returns 0. No code creates `msd_vsink`, and
  `onPadAdded` ignores video caps. The video UI code in HMI is therefore not a
  usable FLIC pipeline on this head unit.
- **DLT remote paths:** `dlt-daemon` 2.9.0 is reachable on 3490, but the raw
  TCP client path processes only DLT control requests; it does not feed the
  user/client ringbuffer. CVE-2020-36244 (issue #265, heap overflow in
  `dlt_buffer_push3`/`dlt_buffer_write_block`) requires a connected local DLT
  user (or a ringbuffer block larger than the current buffer size) and is not
  reachable through the raw TCP client interface in the audited version. The
  earlier DLT boot-race, `dlt-system` 0x1001 stub, FD_SET/RLIMIT, and DHCP
  audits remain closed.
- **LayerManager 0x1001 injection:** the OOB primitive depends on the second
  X11 display being allocated immediately after the 8192-byte trap array
  during first renderer wake-up. On the running HMI the display is already
  open; the prior qemu preopen test showed the overflow hits another heap chunk
  and can kill the service. No in-process path to close/reset the display slot
  or restart LayerManager while keeping eth0 up has been found.
- **Screenapp 0x2001:** only a screenshot callback running as `logging`, with
  fixed `/var/screenshot/` path generation and no command/file-write primitive.

## 5. Next root-capable route: HFS+ CVE-2012-2319 workqueue

The external v1-v7 work on the 130.008.003 car documented a hardware-confirmed
root-command-execution chain:

```
crafted HFS+ image (CVE-2012-2319 stack overflow)
  -> kernel ROP pivot
  -> memcpy(stage2, M) -> schedule_work(M)
  -> kworker: __call_usermodehelper -> kernel_thread
  -> kernel_execve("/bin/sh", ["-c", script]) as root
```

In v3 the root helper demonstrably executed `/bin/sh` as root (the foreground
SysRq marker fired). The later network-delivery attempts failed because
background BusyBox jobs could not open `/dev/null` in the helper's namespace
and because field firewall ports/Windows profile differed; that is a delivery
problem, not a failure of root execution. A foreground root command that opens
an outbound connection to the laptop over an allowed path, or that directly
installs the SSH key/start sshd, would avoid the background-job issue.

### 5.1 The 26 module is vulnerable

The 130.026.001 AFS ships an **un-stripped**
`hfsplus.ko` at:

```
extract/afs_root/1410191851/app_fs/system/lib/modules/3.1.10-WR3.0.2ax_standard/kernel/fs/hfsplus/hfsplus.ko
```

SHA-256: `f5eab53438769928eeea0c177a067b5944320a991c7ae8a3e017fe992c44ad71`.

Its `hfsplus_readdir` is at 0x4a64. Disassembly shows:

- stack frame of 860 bytes; the catalog entry buffer is at `sp+40`, `strbuf` at
  `sp+560`, `hfs_find_data` at `sp+816`;
- `hfsplus_bnode_read` calls at 0x4bf8 and 0x4d3c copy `fd.entrylength` bytes
  into the stack entry buffer;
- only lower-bound checks (`entrylength < 248` for files, `< 88` for folders)
  exist **after** the reads at 0x4b30 and 0x4c38. There is no upper-bound check
  before either read.

The public fix for CVE-2012-2319 (Linux commit
`6f24f892871acc47b40dd594c63606a17c714f77`) adds
`if (fd.entrylength > sizeof(entry) || fd.entrylength < 0)` before those
`hfs_bnode_read` calls in `hfsplus_readdir` and in `hfsplus_rename_cat`. The
26 module is therefore in the vulnerable pre-fix state, and a catalog record
with an oversized `entrylength` can overwrite the stack frame and saved
return state.

### 5.2 What is missing to execute on the 26 car

- The external HFS+ exploit build scripts (`build_workqueue_*.py` and the HFS+
  image generator) and the kernel audit/ROP reports are **not in this
  workspace**. The only files present are the two reports:
  `references/entrynav-v7-2026-12-27/INFORME_LOGROS_Y_SONDA_WORKQUEUE_2026-12-27.md`
  and `reports/ENTRYNAV-V7-ROOT-SSH-CARPLAY-2026-12-27.md`.
- No 130.008.003 `vmlinux.elf`, kernel config, HFS+ images, or workqueue build
  scripts were imported. The 08 addresses in the report (for example
  `__call_usermodehelper=0x8005a86c`, `M=0x8056e574`) are explicitly flagged
  "do not reuse on another firmware" and must not be used on the 26 car.
- The 26 kernel boot image is `extract/kernel_130_026_001.img` (Android boot
  image; `kernel_size=0x42a4ee`, `kernel_addr=0x8000`). Its extracted
  `extract/kernel_extract/zImage` is 4,367,598 bytes. No 26 `vmlinux`,
  `System.map`, or `kallsyms` artifact exists in the repository; entropy and
  string analysis show a compressed/obfuscated region and standard
  gzip/xz/LZMA/LZO/LZ4 extraction attempts have not yet recovered a usable
  kernel. So 26-specific kernel text addresses, ROP gadgets, and the
  workqueue/helper addresses are not yet derived.
- The first-stage HFS+ layout (which catalog entry length and payload bytes
  place the ROP chain, and what the report's `E=0xC30B2` source buffer refers
  to) is only described at summary level in the supplied report; the build
  scripts are needed to reproduce it faithfully.

The 26 test plan (`docs/26-LOW-RISK-TESTPLAN-2026-12-28.md`) explicitly forbids
an HFS+ experiment on the 26 car until the path is built and bench-verified
for 130.026.001. No HFS+ image has been written to the car, and none should be
tested until the 26-specific build and addresses exist and are verified on a
bench or an acceptable emulator.

### 5.3 Recommended next steps

1. Obtain from the field team, if possible, the external HFS+ workqueue
   generator scripts, the kernel audit/ROP reports, the 08 `vmlinux.elf` and
   `hfsplus.ko` (for reference only), and the working HFS+ images. Do not place
   them on the 26 car.
2. Recover the 26 kernel symbols and build the 26-specific HFS+ image and ROP
   chain; validate the trigger and helper path on a bench or emulator before
   touching the 26 car.
3. If the external material cannot be obtained, reconstruct the HFS+ image and
   first-stage ROP from the public CVE-2012-2319 fix and the unstripped 26
   `hfsplus.ko`, but only after the 26 kernel image/symbol problem is solved
   and with an explicit risk decision for car testing.
4. Do not run further FLIC USB payload tests; the unlinked-pad condition cannot
   be influenced by file content on this audio-only player.

## 6. Evidence and reproducibility

All paths are relative to the private repository root.

New files in `references/car26-2026-12-28-evidence/`:

| File | Purpose |
| --- | --- |
| `dlt-media-capture-20261228-201435.raw.gz` / `.summary.json` | Original 300 s capture, initial failed playback at 20:16:36 |
| `dlt-media-capture-20261228-202905.raw.gz` / `.summary.json` | Two replug/Play cycles at 20:30-20:31 |
| `dlt-media-capture-20261228-204022.raw.gz` / `.summary.json` | Payload-first attempt at 20:43-20:44 |
| `dlt-media-capture-20261228-*-events.txt` | Offline key-event extracts (stream offset + text) for the three captures |
| `flic-car26-p-first.mp4` | Payload-first W1 build (`--pre-frames 0`, 16,540 bytes) |
| `flic-car26-p-first-build-verify.txt` | Build output, offsets, command and static verifier PASS |
| `libauxin-player-ghidra-pad-video-decompile.txt` | Ghidra decompilation of `onPadAdded`, `createPipeline`, `isVideoSinkInPipeline`, `updateOverlay` and related functions |
| `libauxin-player-ghidra-video-refs.txt` | Image base, block map, video functions and string cross-references (including the sole `msd_vsink` reference) |
| `gstreamer-0.10-unlinked-pad-code.txt` | GStreamer 0.10.36/0.10.31 source excerpts for the alloc-before-decode and no-peer paths |

New scripts in `scripts/car26-2026-12-28/`:

- `car26_dlt_media_capture.py` - raw DLT media capture and keyword scan.
- `car26_media_capture_events.py` - offline DLT frame walker and decisive-event
  extractor. It reports `normal_media_path_logs`,
  `armed_command_literal_logs`, and keyword counts.

Reproduction:

```
python3 -u tools/car26_dlt_media_capture.py --host 203.0.113.10 --duration 300
python3 tools/car26_media_capture_events.py \
  --raw re/car26-2026-12-28-evidence/dlt-media-capture-20261228-204022.raw.gz \
  --out /tmp/dlt-media-capture-20261228-204022-events.txt
```

Key source references:

- `gstreamer-0.10.36/gst/gstpad.c`, `gst_pad_alloc_buffer_full`: no-peer path
  returns `GST_FLOW_NOT_LINKED`.
- `gst-plugins-good-0.10.31/gst/flx/gstflxdec.c`, `gst_flxdec_chain`:
  `gst_pad_alloc_buffer_and_set_caps` precedes `flx_decode_chunks`.
- Linux 3.1.10 `fs/hfsplus/dir.c`, `hfsplus_readdir`.
- CVE-2012-2319 fix:
  `https://github.com/torvalds/linux/commit/6f24f892871acc47b40dd594c63606a17c714f77`.
- External workqueue report:
  `references/entrynav-v7-2026-12-27/INFORME_LOGROS_Y_SONDA_WORKQUEUE_2026-12-27.md`.

## 7. Non-claims and caveats

- No root shell, SSH login, psmd `CreateNewUser` call, shadow modification, or
  FLIC root-stage execution occurred on the 26 car in this span.
- The 26 car was not reset or re-coded during this span. The temporary DLT
  watcher timed out at 20:59; TCP 3490 remained open and TCP 22 closed at 21:02.
- The HFS+ workqueue chain is hardware-proven on the 130.008.003 car per the
  external reports, not on the 26 car. Its 26 port is **not executed** and must
  not be treated as ready.
- No 130.008.003 image, HFS+ image, installer, or address was used on the 26
  car. The 26 `hfsplus.ko` inspection used only 26 assets in this repository.
- Credentials remain separate under `secrets/`; no password or private key is
  included in this report, the captures, the scripts, or the knowledge DB.
