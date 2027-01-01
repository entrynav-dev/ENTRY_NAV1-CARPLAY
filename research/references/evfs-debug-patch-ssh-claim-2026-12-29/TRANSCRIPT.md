# Group-call screen-share screenshots - transcript of the technical report

Received in this session: 2026-12-29 at ~23:21-23:22 CET.
Original names: `Bildschirmfoto 2026-12-29 um 23.20.58.png`,
`Bildschirmfoto 2026-12-29 um 23.21.02.png` and
`Bildschirmfoto 2026-12-29 um 23.22.01.png`.
Normalized copies archived here:
`screenshot-2026-12-29-2320-58.webp` (SHA-256
`2d14dfee2def8e1dc255e5b620c398b7dcf9d694560a239afbca59f76350524c`)
`screenshot-2026-12-29-2321-02.webp` (SHA-256
`a63602fd7cbfb72197cdab0e7ca94b7e365b2e29273148cca29fd8975c25d5da`)
and `screenshot-2026-12-29-2322-01.webp` (SHA-256
`3017eec0219b084ce583008220ef54080d2f7d0f9ce2b667a925d5d3d2be8f6b`).

All three screenshots show a WhatsApp group video call with screen sharing. The
raw images include the call/chat UI with participant names and a phone
number; the third also contains a non-technical desktop notification. These
identifiers are **not transcribed here** and the raw images are
private-repository evidence only. `visible-report-2320-58.png`,
`visible-report-2321-02.png` and `visible-report-2322-01.png` are crops of
the technical text alone.

The shared screen shows a long message/report in a chat. The first two
screenshots show overlapping scroll positions; the third (23:22:01) shows the report from
the middle of the kernel/persistence paragraph through the "Verified live:"
heading. The top of the report and the code block after "Verified live:" are
not visible in full.

## Report text as visible (verbatim, line breaks normalised where the screen wraps)

> [cut off] rebooted/changed IP, or whether the old sshd has stopped responding after the failed legacy handshake.
>
> The HU's IP is back to 0.0.0.0 with session still 81 82  -  it appears to have reset (possibly from an sshd crash/kernel issue during the legacy handshake or normal bench sleep). I'll wait for its boot cycle and see whether SSH returns.
>
> The HU has rebooted and is back with a renewed IP 203.0.113.163, SSH 22 and DLT 3490 open. The earlier login timeouts were because I was using the old IP while the unit was mid-reboot. I'll now pin the host key and try the actual root login again.
>
> Root login is confirmed: `uid=0(root)` on `armv7l`, kernel `3.1.10-WR3.0.2ax_standard`. The HU also rebooted once after the patch and SSH came back, confirming the debug selection persisted. I'll replace the placeholder hash in the notes with the actual value.
>
> Success  -  SSH is open on the ENET interface and root login works.
>
> What was done:
>
> - Patched EVFS `debug_mode_manager-3.9.0` at `0xAC20`:
>   - old: `f0 4f 2d e9 95 de 4d e2`
>   - new: `00 00 a0 e3 1e ff 2f e1`  -  `mov r0,#0; bx lr`
> - This forces `check_debug_mode()` to return debug, so the boot `automatic` path enables sshd and installs the debug firewall.
> - Rebuilt the EVFS UBIFS node/CRC, UBI image, and LZMA SWFL; flashed it via the captured EntryNav1 UDS flash sequence.
> - The flash completed after ~1,238 seconds and the HU rebooted successfully.
> - `CheckMemory` returned `71 01 02 02 01` as expected because the stock SWE descriptor was preserved  -  it did not prevent boot.
>
> Verified live:
>
> ```
> SSH-2.0-OpenSSH_5.2
> uid=0(root) gid=0(root) groups=0(root),1(sys),6(disk),10(wheel),2026(src)
> [... next line cut off at bottom of screenshot]
> ```
>
> Code block

## Observations

- The third screenshot (23:22:01) is a full-desktop capture. Its technical
  crop starts at "rebooted once after the patch and SSH came back,
  confirming the debug selection persisted. I'll replace the placeholder
  hash in the notes with the actual value.", then shows "Success - SSH is
  open on the ENET interface and root login works.", the "What was done"
  bullets and "Verified live:"; the snippet below that heading is cut off.
  It confirms the persistence/success wording but adds no new technical
  artifact beyond the two earlier screenshots.
- The report says the HU's IP went to 0.0.0.0 with "session still 81 82"
  (screenshot 23:20:58) and that it reset, possibly from an sshd crash/kernel
  issue during the "legacy handshake" or normal bench sleep. It then
  rebooted, came back on 203.0.113.163 with SSH 22 and DLT 3490 open.
- "Root login is confirmed" and "uid=0(root) on armv7l, kernel
  3.1.10-WR3.0.2ax_standard" are reported in the text; the visible `Verified
  live` snippet shows `SSH-2.0-OpenSSH_5.2` and a `uid=0(root)` line.
- No unit model, HWEL/BTLD/SWFL ID, branch, VIN, flash-file hash, script,
  command log, proof of signature handling, or recovery path is visible.
  The report has no explicit date/time in the text; the screenshots were
  taken on 2026-12-29 at 23:20-23:22 CET.
- Project-owner context supplied separately at ~23:32 CET is **not part of
  the screen-shared report**. It is recorded verbatim and with caveats in
  [USER-CONTEXT.md](USER-CONTEXT.md).
