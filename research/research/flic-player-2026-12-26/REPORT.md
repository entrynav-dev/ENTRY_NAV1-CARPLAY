# FLIC USB Trigger and Playback Path - EntryNav 1 (HUTR=0)

W3 / shared task `task-3`. 2026-12-26. No hardware was touched; no exploit or
installer file was edited. All artifacts written by this workstream are under
`research/flic-player-2026-12-26/`.

Target: stock EntryNav 1 (HU_ENTRYNAV, ROUTE, AFS SW 130.026.001), HUTR=0,
USB mass storage (MSD) path through `vmostAuxInUSB` (`User=media`). All addresses
below are for the extracted 130_026_001 binaries.

## 1. Result

- **File**: one FAT32 USB stick, root folder, one regular file named `p.mp4`
  (lowercase extension, no leading dot, no other suffix after `.mp4`). No other
  supported media files on the stick. No tags/ID3/MP4 metadata are needed; the
  file is recognised by its FLIC content at playback time.
- **Size**: the decoder cannot reach any frame unless the file is larger than
  the filesrc read size of 4096 bytes. More precisely, `gst_flxdec_chain` only
  parses the 128-byte FLIC header in the first chain call; frames are decoded
  only in a later chain call, which requires a second filesrc buffer. Empirical
  qemu boundary: 4078 bytes -> no decode (exit 0); 4100 bytes -> frame decoded
  (SIGABRT from the hijack payload). Keep the builder output unchanged
  (currently about 6.9 KB with 300 pre-frames; the decodebin2 calibration uses
  the 512..12288-byte size bucket / PAD_TO=8192). Do not ship <= 4096 bytes and
  do not change size bucket without recalibrating a known-layout payload.
- **`.mp4` is the best choice**, but not for the reason assumed so far:
  `MP4` is in the **audio** extension list of `libauxin-mcm`, not in its video
  list. The Bullet indexer also accepts `.mp4`. `.avi`, `.mkv`, `.mov`, `.m4v`
  and `.fli/.flc` are not accepted by both layers.
- **UI**: press MEDIA, select the USB source/stick. If playback does not start
  by itself, open the **Directory** (folder) view or the audio/music list and
  select the entry shown as `p` (the title/filename has the extension stripped).
  Avoid the Video category: the mcm POSIX video filter
  (`isSupportedVideoFile`) rejects `.mp4`; whether a DB-backed Video view
  additionally hides it is bench-unknown.
- **Auto-play**: on a fresh stick with no LUM data, `CMsdDevice::onDeviceReady`
  only prepares an autoplay playlist (`autoplay()`) and does not start playback
  by itself. When the USB source is allocated/activated,
  `CSimAuxiliaryInput::restoreLumPlaystate()` calls
  `onTrackInformation_set(m_currentTrack + 1)`, which is 1 when no LUM exists,
  and starts the first track of that playlist. With a single FLIC file in the
  root, that first track is the FLIC. Bench-verify whether the head unit
  auto-selects the USB source on insert; selecting the USB source should
  already start the FLIC if the autoplay playlist is [p.mp4].
- **Deterministic replay triggers**:
  - `g_uri_unescape_string` target (flic-argsite rank 1): play the FLIC once and
    wait for EOS. For a single-track non-LUM playlist `CPlaylist::getNextEntry`
    wraps to index 0; `MMOnFinishedPlayingTrack` calls `reportNewTrackInfo` and
    `playTrack(0, false)`, which re-enters `buildCurrentPlayingDirectoryPath`
    and calls `g_uri_unescape_string(raw URL)`. If EOS is not reached or the
    auto-advance path crashes on unresolved slots, a second manual Play of the
    same file reaches the same call site. No replug is needed.
  - `g_file_test` target (flic-argsite rank 2): needs LUM data plus a replug (or
    a reboot resume after a clean shutdown). Play the FLIC once, remove the
    stick while `vmostAuxInUSB` is still the same process (saves LUM state in
    RAM), reinsert the stick: `restoreLumPlaylist` finds the LUM entry and calls
    `g_file_test(URL, EXISTS)` / `G_FILE_TEST_IS_REGULAR` for MSD.
- **Persistence**: LUM state is written to disk only when PSM reports
  `Prepare2Stop` (ignition/sleep shutdown) through `shutdownCb`. A pure replug
  only updates in-memory LUM data; that survives only if the same
  `vmostAuxInUSB` process stays alive. `mm_auxin_usb12/13.service` has no
  `Restart=`, so a crash of the FLIC decoder target process is not automatically
  recovered by systemd.

## 2. Evidence base

| Binary | Role |
|---|---|
| `extract/afs_root/1410191851/app_fs/media/bin/vmostAuxInUSB` | USB media service (`-i 12/13`, `User=media`) |
| `.../media/lib/libauxin-mcm.so.0.0.1` | extension filters, MSD scan, browse, LUM glue |
| `.../media/lib/libauxin-player.so.0.0.1` | `CMassStorageBackend`: filesrc + decodebin2 |
| `.../media/lib/gstreamer-0.10/libgstflxdec.so` | GStreamer 0.10.31 FLIC decoder |
| `.../media/lib/gstreamer-0.10/libgstcoreelements.so` | `filesrc` |
| `.../media/lib/libauxin-serializer.so.0.0.1` | JSON persistence for LUM |
| `.../media/lib/libbullet-core.so.K_1.0.2` | USB media indexer (flying_fish) |
| `.../media/bin/bullet`, `bullet.service` | indexer daemon, `User=media` |
| `extract/evfs_root/1608752697/ev_fs/...` | passwd (`media` home `/home/media`), units, PSM |

Methods: ARM disassembly (objdump/radare2), Ghidra 12.2 decompilation, string
and relocation extraction, static extension-list extraction. Tools added:
`tools/arm_refs.py`, `tools/arm_strings_movt.py`. Evidence: `evidence/` and
`evidence/` (the large Ghidra working directory `work/` was pruned after
extraction; the report quotes the relevant lines).

## 3. Listing and indexing constraints

### 3.1 Extension filters (all based on the substring after the last `.`)

- `MCMUtils::isSupportedAudioFile` (`libauxin-mcm` 0x9075c), accepted:
  `MP3 MP4 M4A WMA FLAC WAV AAC M4B MPG MPEG ASF 3GP 3G2 3GPP M4P M4R AC3 AMR`.
- `MCMUtils::isSupportedVideoFile` (`libauxin-mcm` 0x90538), accepted:
  `WMV OGV M2V M4V AWB FLV DIVX MOV MPA MP2 MKV AVI OGA OGG` (the `OGX` branch is
  dead code and always returns 0). `MP4`, `MPG`, `MPEG`, `ASF` are **not** here.
- `libbullet-core` (MSD/indexer) extension whitelist: `.mp3 .m4b .m4a .wma .aac
  .wav .mpg .mpeg .asf .m4p .flac .m4r .mp4` plus playlists `.m3u .m3u8 .pls
  .asx .wpl`. Hidden files and unsupported extensions are skipped (`[IPPA]
  Excluding hidden file`, `[IPPA] Excluding file with unsupported extension`).
- `scanMSDDirectoryRecursively` (`libauxin-mcm` 0x4b09c) only calls
  `isSupportedAudioFile` (0x4b578). Files failing it are skipped by the scan and
  therefore cannot become the autoplay candidate. `MP4` passes, so `.mp4` is
  accepted as audio here.
- `CMediaContentManager::RetrievePlaylistFromBrowseSync` (0x843c4, POSIX folder
  list used by `CMultimediaContentManager::getDirectoryContent`): adds a file if
  (`flags & 1` and audio filter passes) or (`flags & 0x80` and video filter
  passes). `getDirectoryContent` for MSD calls this with `flags = 1` and a
  500-entry limit while indexing is incomplete, and uses a Bullet metadata query
  once indexing is complete. `.mp4` passes the audio filter; it never passes a
  video-only (`0x80`) filter.
- `TagLib` failure on FLIC content is tolerated: the MSD miner logs a fallback
  error and still stores a `MetaDataInfo` using `stat` data. In the POSIX browse
  path the track gets `title = filename without extension` and `filename =
  filename without extension`; `URL` is the raw full path.

### 3.2 Consequence for `.mp4` and alternatives

`.mp4` is the only common extension accepted by all three relevant layers
(mcm audio filter / scan, POSIX browse audio branch, Bullet whitelist) and is
the right default. `.mpg`, `.mpeg`, `.asf` are also accepted by the audio and
Bullet layers but are less common and some `.mpg` variants are treated as MPEG
video by tag readers; `.m4v`, `.avi`, `.mkv`, `.mov` are video-only for mcm and
are absent from the Bullet whitelist (they may appear in a POSIX folder view
with video flags but will not be scanned/indexed/autoplayed). `.fli`/`.flc` are
not listed anywhere.

### 3.3 Minimum size

- Listing/folder enumeration: no minimum. The POSIX browse lists a regular
  file by extension; a 0-byte `.mp4` would be enumerated. The indexer opens it
  with TagLib, falls back to `stat` and can still add a DB record.
- Playback trigger: must exceed 4096 bytes, see section 4.
- The installer should therefore use the payload builder output; size is
  determined by the FLIC frames and padding, not by the media metadata.

### 3.4 Filename rules

- Use a short ASCII basename, e.g. `p.mp4`. Extension must be the final suffix
  and lowercase (the mcm filter uppercases; the Bullet whitelist is lowercase).
- No leading `.` (hidden files are excluded by mcm scan/browse and Bullet).
- Avoid extra suffixes (`p.mp4.flx` ends in `.flx` and is rejected) and shell
  metacharacters in the default installer file. If the exploit variant needs a
  command in the path, flic-argsite documents putting it in a directory name;
  FAT32/VFAT forbids `" * / : < > ? \ |` in a component, allows `; $ { } # ! & '
  ( )`; leading/trailing spaces and dots are problematic. Whether such names
  survive CEConn mounting, Bullet indexing and HMI display unchanged is a bench
  unknown.
- The displayed title in the media browser is the basename without extension
  (`p`), not `p.mp4`.

## 4. Playback path, FLIC decoder and the 4096 boundary

Player path (`libauxin-player`):

- `CMassStorageBackend::createSourceElement` (0x5ed08): `gst_element_factory_make
  ("filesrc", "msd_src")`. No `blocksize` property is set; the GStreamer 0.10
  filesrc default is 4096 bytes ([gstfilesrc.c 0.10: `DEFAULT_BLOCKSIZE
  4*1024`](https://git.ti.com/cgit/glsdk/gstreamer0-10/tree/gst/elements/gstfilesrc.c?id=f9bafab28fee8f790600791f930a712ffeab1143)).
- `CMassStorageBackend::setSourceFile` (0x5ed70): logs `file path = %s` and sets
  the filesrc `location` property to the raw track URL (no `file://`).
- `CMassStorageBackend::createPipeline` (0x5fa54): creates a pipeline with
  `wrsprerolltimeout` plus `decodebin2` named `msd_decoder` and
  `audio/x-raw` pad handling; audio chain is `audioconvert` - `volume` -
  `alsasink`. `decodebin2` selects `libgstflxdec.so` by content typefind
  (`video/x-fli`), independent of the `.mp4` extension.
- `setCurrentTrack` stores the URL in a `PC_SetCurrentTrack` command; playback
  only starts on the HMI command path (`playTrack`, which requires source
  activity 2 to call `gMediaPlayer->play()`).

FLIC decoder chain (`libgstflxdec.so`, decompiled `FUN_00012330`):

- On the first chain call the data is pushed to a `GstAdapter`. While the
  header is not parsed, the decoder requires at least 0x80 bytes, copies the
  128-byte header, validates magic `0xAF11`, `0xAF12` or `0xAF44`, sets up
  dimensions, framebuffers and the header-parsed flag. It does **not** decode
  any frame in this call.
- Frame decoding happens only in a subsequent chain call (`header parsed`
  state): it peeks 6 bytes, requires frame type `0xF1FA`, waits until the whole
  frame is available (`adapter_available >= frame_size`), and calls the chunk
  decoder (`flx_decode_chunks`, which reaches `flx_decode_delta_fli`). If no
  second buffer arrives, no frame is decoded.
- Because filesrc reads 4096 bytes per buffer, a file <= 4096 bytes produces
  only one chain call (header only) and then EOS. A file > 4096 bytes produces
  a second buffer and therefore a second chain call, which processes frames
  retained in the adapter.

Empirical no-hardware validation (`tools/test_blocksize_boundary.sh`,
`evidence/blocksize_boundary.txt`): stock 130.026.001 `gst-launch-0.10` + stock
plugins under `qemu-arm-static`, pipeline `filesrc ! decodebin2 ! fakesink`
(default filesrc blocksize), hijack payload `g_free@got -> abort@plt`:

| FLIC size | pre-frames | result |
|---|---|---|
| 4078 bytes | 178 | exit 0, EOS, no frame decoded |
| 4100 bytes | 179 | exit 134 (SIGABRT from hijack), frame decoded |

Minimum theoretical size is 4097 bytes (128-byte header + at least one complete
frame in the first 4096-byte buffer tail). For the actual exploit use the
builder's calibrated size: `flic_stock.py` files with 300 pre-frames are about
6966 bytes and the qemu decodebin2 harness was calibrated with the default
4096 blocksize and PAD_TO=8192. Keep the file in the same size bucket; do not
resize without recalibrating.

## 5. Owner UI path and installer instructions

HMI activity names present in `HmiMain3D` show the USB media browser has
separate activities including `CMultimediaActivity_CID_CT_CDMM_EX_USB`,
`..._EX_USB_Directory`, `..._EX_USB_Video`, `..._EX_USB_Playlists`,
`..._EX_USB_CurrentPlaylist`, `..._EX_USB_AudioBooks`, `..._EX_USB_Podcasts`.
The exact menu labels are language resources and were not decoded. The
`EX_USB_Video` is a separate Video category; the mcm POSIX video filter does
not accept `.mp4` (whether that category additionally uses a DB query is a
bench unknown). Use Directory/Music.

Recommended owner steps (also the text the installer UI should show):

1. "Prepare the USB stick: FAT32, one partition. The CarPlay trigger file is in
   the root folder and is the only media file on the stick (`p.mp4`; the car
   displays it as `p`)."
2. "Park the car, switch on the head unit and wait until it has fully booted.
   Insert the stick into the USB port."
3. "Press MEDIA, select the USB stick / USB source. If playback starts by
   itself, wait - do not press anything else."
4. "If it does not start: open Directory / Folder (or the Music / audio list),
   do not open Videos. Select the entry `p` and press the controller (Play)."
5. "Keep the stick inserted and the unit powered for at least 60 seconds.
   Do not remove the stick or switch off the car during this time."
6. For a Plan-B build (replug variant): "After the wait, remove the stick and
   insert it again into the same port; keep it inserted and wait another 60
   seconds." (Only if W1 ships the g_file_test/replug variant.)

Notes for the installer UI text:

- Do not mention "Video" or "Filme" as the target menu.
- Mention that the entry has no `.mp4` suffix visible because the player strips
  the extension for the title/filename.
- On first insert the unit can auto-play track 1 when the USB source is
  activated; with only the FLIC on the stick this is the trigger file. This is
  expected, not an error.

## 6. LUM persistence and auto-play / resume behaviour

| Action | Code path | Persists where |
|---|---|---|
| First device attach after service start | `CDeviceManager::on_device_attached` (0x14ea98) clears `.data` flag `0x197a34` and calls `loadLumDataFromPersistentStorage` | reads `<home>/.json/AuxInUSB_0x0C/0..3.json` (instance 12; `0x0D` for instance 13) into RAM |
| Device label extracted | `CMsdDevice::onDeviceLabelExtracted` (0x152bfc) -> `restoreLumPlaylist(false)` | RAM only |
| Device ready | `CMsdDevice::onDeviceReady` (0x152f68) -> `restoreLumPlaylist(true)` if autoplay object ID present | RAM only |
| Player reports MMStatus Error (7) while `playStartCount < playlist.size()` | `MMOnNewStatus` (0xbd7b4) -> `saveLumPlaystate()`, then advance/skip | RAM `CLastUserModeData` vector; single-track playlist has `playStartCount == size`, so no skip |
| Source activity start | `onSourceActivity_startResult` (0xcef44) -> `saveLumPlaystate()` in two branches (0xcf7f8, 0xcf9c0) | RAM only |
| USB stick removed | `CAbstractDevice::onDeviceRemoved` (0x14ded0): `saveLumPlaystate()` if source activity != 0, then `saveLumPlaylist()` | RAM only |
| PSM `Prepare2Stop` | `state_change_complete_handler` (0x15dd1c) -> `shutdownCb` (0xbc8a8) -> `saveLumPlaylist()` + `saveLumDataToPersistentStorage()` | JSON flushed to disk |

Details:

- LUM data is a vector of up to 4 `CLastUserModeData` entries, keyed by device
  ID and device type. Serializer base is `$HOME/.json` (`media` user home is
  `/home/media`); the dataset directory is `AuxInUSB_0x0%X` of
  `gFBlockInstanceID` (string at 0x160524; flic-pathinject). The instance ID
  is decimal 12 or 13 from `-i 12/13`, so `%X` gives `C` or `D`: instance 12
  uses `/home/media/.json/AuxInUSB_0x0C/`, instance 13 uses
  `/home/media/.json/AuxInUSB_0x0D/`. Each dataset index 0..3 is one JSON
  object file (`0.json`, ...). Fields written:
  `TimeStamp`, `DeviceID`, `DeviceType`, `RandomState`, `RepeatState`,
  `CurrentTrackTime`, `CurrentTrackTotalTime`, `CurrentTrackID`,
  `AudioFilterType`, `AudioFilterSize`, `AudioFilter`, `PlaylistCategory`,
  `Playlist`. The JSON serializer writes `.json.new` and renames it to `.json`.
- `restoreLumPlaylist` matches `DeviceID` and `DeviceType`, clones the saved
  playlist, marks it as LUM playlist, looks up `CurrentTrackID` in the playlist,
  and for `usbDevice()->type() == 3` (MSD) calls `g_file_test(URL, EXISTS)`
  (0xc7744) and then `g_file_test(URL, REGULAR)` (0xc7778) on the saved track's
  raw URL. If no entry matches, it falls back to `autoplay()` (built from
  `autoplayObjectID()`, the first directory with supported media, or the
  partition root when the FLIC is the only file there). It does not start
  playback itself.
- Normal successful PLAYING status does not call `saveLumPlaystate()` in
  `MMOnNewStatus`; it is saved on error/skip, on source activity branches, and
  above all in `onDeviceRemoved` (when source activity is non-zero). So a
  successful play followed by stick removal has a saved playstate even without
  an error status. The `MMOnNewStatus` error branch increments
  `m_playStartCount` and only saves/skips while it is smaller than the playlist
  size (for a 1-track playlist it equals the size and does nothing there).
- `restoreLumPlaystate()` is called from source allocation/activity handling
  (`resultAckPhysicalAllocate`, `onSourceActivity_startResult`). It calls
  `onTrackInformation_set(m_currentTrack + 1)`; with no LUM entry this is 1 and
  starts the first track of the current (autoplay) playlist; with a matching
  LUM entry it resumes the saved track index. `onTrackInformation_set` returns
  early if the playlist is empty and reports "track not found" if the index is
  outside the playlist.
- The first-attach load is one-shot per process (`0x197a34` is initialised to 1
  in `.data`, cleared on first attach). A replug in the same process therefore
  keeps the in-RAM LUM vector that `onDeviceRemoved` just updated and does not
  reload stale JSON.
- `mm_auxin_usb12.service` and `mm_auxin_usb13.service`: `Type=simple`, no
  `Restart=`, `OnFailure=msr-fake-action@%n.service`, `TimeoutSec=40`,
  `WatchdogSec=180`. A crashing FLIC target process is not automatically
  restarted by the unit; `OnFailure` runs `msr-lobby.sh`, whose exact effect on
  the media service is not verified here. A service restart would lose the GOT
  arming and the in-RAM LUM state.

### 6.1 Minimal trigger sequences

**A. EOS auto-advance or manual replay (no replug) - best for the
`g_uri_unescape_string` target**

1. Single `.mp4` FLIC file in the USB root (only media file).
2. Owner selects it once (or the source activation auto-plays it as track 1).
3. The FLIC payload runs during playback and arms the target GOT slot.
4. The player reaches EOS. `MMOnFinishedPlayingTrack` calls `getNextEntry`
   (wraps to 0 for a single-track playlist), `reportNewTrackInfo`, and
   `playTrack(0, false)`.
5. `playTrack` -> `buildCurrentPlayingDirectoryPath` ->
   `g_uri_unescape_string(raw URL)` (0xca1bc) triggers the armed resolver.
6. If EOS/auto-advance is not reached or the EOS path hits unresolved PLT slots,
   press Play or select the same file again while the service is alive; the
   same `buildCurrentPlayingDirectoryPath` call site runs on every `playTrack`.
   The mount path must match `/media/(.+)/.+`; otherwise the MSD branch in
   `buildCurrentPlayingDirectoryPath` does not call `g_uri_unescape_string`.
   flic-pathinject verified CEConn mounts FAT sticks at `/media/<ID_FS_UUID>`
   (e.g. `/media/50B5-8CF0`) or `/media/mass-storage<N>`, not `/media/usb0`;
   command-carrying directories must live under that mount point.

**B. LUM replug - for the `g_file_test` target**

1. Single `.mp4` FLIC file in the USB root; play it once (as above).
2. While `vmostAuxInUSB` is alive, remove the stick. `onDeviceRemoved` saves the
   current track/playstate (if source activity is non-zero) and the playlist
   into the in-RAM LUM vector.
3. Reinsert the same stick in the same process. On label extraction,
   `CMsdDevice::onDeviceLabelExtracted` calls `restoreLumPlaylist(false)`.
4. Matching DeviceID/DeviceType, saved playlist and current track are found;
   for MSD type 3 this calls `g_file_test(URL, EXISTS)` then `REGULAR`.
   If the payload armed `g_file_test@got`, the resolver triggers at step 4
   (before playback of the track).
5. Bench conditions: the FLIC payload must not kill the service before removal;
   the same device ID/type must be reported on replug; unresolved PLT slots in
   the LUM branch must not abort the process first.

**C. Reboot/ignition resume (after a clean Prepare2Stop)**

- If the FLIC track was current when the head unit shut down (PSM
  `Prepare2Stop`), `shutdownCb` flushes the playlist + playstate JSON. On the
  next attach `loadLumDataFromPersistentStorage` runs again (new process),
  `restoreLumPlaylist` accepts the saved track (MSD URL must still exist), and
  source activation can auto-play the saved track via `restoreLumPlaystate`.
  This is a last-user-mode resume, not an additional first-time trigger: the
  data only exists after the FLIC was already played once. It is also the only
  way LUM data survives across a reboot; the in-RAM replug state is not flushed
  at device removal.

### 6.2 Warm-up / benign track first?

- Plan A (`g_uri`): not required by the call path. `buildCurrentPlayingDirectoryPath`
  already runs on the first `playTrack`, before the FLIC decoder writes. It
  resolves `g_uri_unescape_string` and the other PLT slots on that path before
  arming (the resolver re-arms the slot to its lazy resolver). A benign track
  first can resolve EOS-path slots (`reportNewTrackInfo`, `g_utf8_validate`,
  `getNextEntry`, `getPrevEntry`) before arming, which reduces resolver risk,
  but changes which URL is passed on auto-advance (the next track's URL, not
  the FLIC's). It is only useful if the command is carried in the shared
  directory name and if bench shows unresolved-slot aborts; otherwise keep the
  playlist single-track so auto-advance wraps to the FLIC itself.
- Plan B (`g_file_test`): a prior LUM restore cycle (a previous play/remove/
  replug with a matching entry) resolves slots that are first used in the LUM
  branch (`setLUMplaylist`, `getEntry(string, ...)`). That is a bench reliability
  option, not part of the minimal sequence. The most direct warm-up is the
  intended FLIC play itself followed by the replug.
- There is no need to play a separate benign track to make the FLIC file listed
  or playable; the indexer accepts `.mp4` directly and falls back when TagLib
  fails.

## 7. Indexer and special characters

- `.mp4`-named FLIC is accepted by the mcm scan (audio filter) and by the
  Bullet indexer. TagLib fails to parse the FLIC bytes as MP4 and logs
  `Couldn't get metadata using Taglib for trackID %d`; the item still gets a
  `MetaDataInfo` fallback via `stat`, so it can still be listed in DB-backed
  views. In POSIX folder browsing the title/filename is derived from the file
  name without extension.
- Filenames with shell metacharacters in the basename or a parent directory
  name are not filtered by the extension checks (only hidden-file and
  extension checks are visible). VFAT allows `; $ { } # ! & ' ( )`; it forbids
  `" * / : < > ? \ |`. The URL is raw, so metacharacters would survive into
  `g_file_test(URL)` and `g_uri_unescape_string(URL)` if the mount/display
  pipeline preserves them. Bench must verify: FAT32 mount by CEConn, Bullet
  path handling, HMI display/selection, any URL escaping before storage, and
  max path length. `getFileDisplayName` uses GIO display names; no escaping is
  added in `RetrievePlaylistFromBrowseSync` (URL is copied from the raw path).

## 8. No-hardware validation performed and remaining bench work

Validated without hardware:

- Static extraction of all three extension lists and the filter call graph.
- Static proof of the mcm scan, POSIX browse, player filesrc/decodebin2 chain,
  FLIC header/frame split, LUM load/save/restore paths, and service unit facts.
- qemu boundary test with stock binaries: 4078-byte hijack file does not decode;
  4100-byte file decodes and triggers the hijack. Repro:
  `research/flic-player-2026-12-26/tools/test_blocksize_boundary.sh` (needs the
  patched `gst-launch-hf` and registry under `/tmp/flic-stock-tests`, which
  `exploit/flic_stock/run_tests.sh` creates).
- Existing flic-stock qemu evidence for the full decodebin2 hijack path with a
  > 4096-byte file.

Must be tested on the real head unit (bench):

1. Insert the stick with `p.mp4` in the root; does the unit list it under
   Directory/Music (and confirm it is absent under Video)?
2. Does selecting the USB source auto-play the FLIC as track 1, or is a manual
   Directory selection required?
3. Is the title displayed as `p`; is the file still listed with special
   characters in its name or in a parent directory?
4. After playing the FLIC once, is `vmostAuxInUSB` still alive? Does the unit
   reach EOS and auto-advance (`g_uri` variant), or does it crash/report a
   decode error first?
5. Replug test: does `onDeviceRemoved` run for the MSD stick, is LUM state
   saved, does the same `vmostAuxInUSB` instance handle the reattach, and does
   `restoreLumPlaylist` call `g_file_test` on the saved URL?
6. Ignition-off/on test: is the LUM JSON
   `/home/media/.json/AuxInUSB_0x0C/0.json` (instance 12) or
   `/home/media/.json/AuxInUSB_0x0D/0.json` (instance 13) written (needs
   shell/root once available or an strace/persistence check), and does
   auto-resume play the FLIC on the next boot? Record which service instance
   handles the USB port.
7. Mount path shape: confirm it matches `/media/<ID_FS_UUID>/...` (required for
   the `g_uri_unescape_string` call site in `buildCurrentPlayingDirectoryPath`).
8. Whether `OnFailure=msr-fake-action` stalls the media stack or triggers any
   auto-restart after a payload crash.

## 9. Files

- `research/flic-player-2026-12-26/REPORT.md` - this report.
- `tools/arm_refs.py`, `tools/arm_strings_movt.py` - static helper scripts for
  ARM PC-relative and movw/movt string/xref resolution.
- `tools/test_blocksize_boundary.sh` - reproducible qemu boundary test.
- `evidence/blocksize_boundary.txt`, `blocksize_pre178.log`,
  `blocksize_pre179.log`, `hijack_pre178_4078B.flx`, `hijack_pre179_4100B.flx` -
  boundary-test output.
- `work/` - working disassembly/decompilation logs; pruned after extraction
  to save space (about 131 MB freed; the report contains the needed quotes and
  addresses). Re-running the analysis recreates them; the boundary test only
  needs a small `work/boundary` directory.

## 10. Cross references

- flic-pathinject: CEConn mount naming (`/media/<ID_FS_UUID>` or
  `/media/mass-storage<N>`) and the concrete LUM dataset paths
  `/home/media/.json/AuxInUSB_0x0C/` (instance 12) / `.../AuxInUSB_0x0D/`
  (instance 13).
- flic-argsite (W2): `research/flic-argsite-2026-12-26/REPORT.md` - PLT/GOT
  call-site ranking, raw URL evidence, EOS/LUM trigger plans, unresolved-slot
  risk and `CPlaylist::getNextEntry` wrap behaviour.
- flic-stock (W1): `exploit/flic_stock/README.md`,
  `docs/flic-stock-2026-12-25.md` - payload generator, qemu calibration,
  decodebin2 PAD_TO/size bucket.
- `docs/FLIC-COMPLETION-PLAN-2026-12-26.md` - overall phase plan and the
  hardware gate (`.mp4` list/playback on stock head unit).
