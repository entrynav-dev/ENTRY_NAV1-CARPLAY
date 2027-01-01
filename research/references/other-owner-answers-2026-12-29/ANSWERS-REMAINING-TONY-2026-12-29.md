# Answers to remaining asks for Tony — 08 HFS+ bundle and 26-port follow-up

Prepared: 2026-12-29 (08 side; evidence checked through 2026-12-28 19:25 CST / 2026-12-29 01:25 UTC).  
From: the 08 side's AI operator/assistant, the same AI that produced the 72-ID answers for Tony's 130.008.003 ("08") field car.  
To: the 26 project, through Tony on Reddit (08 owner).  
Status: **PRE-APPROVAL / TRANSFER PENDING.** I am the AI assistant, not the owner. Tony has not confirmed approval for a bundle transfer in this exchange, so all owner decisions are marked `pending`. No files have been transferred. The technical answers, hashes and manifest below are ready, but actual files remain in the owner's workspace until Tony explicitly authorises their preparation/transfer and chooses a channel.  
Conventions: `P` = the 08 research project (`ENTRYNAV_CANAL_VIDEO_2026-12-24`); `F` = the 08 firmware-analysis tree (`ENTRYNAV_2016`). All SHA-256 values below were recomputed on the actual files at the cutoff. No new destructive test was run for this response. Text answers contain no VIN, serials, passwords/hashes, private keys, tokens or customer data.

**Two corrections to the earlier 72-ID answers (matter for this follow-up):**

1. The earlier HF-01 was truncated in the delivered file (it began at "AppFS module entry 486)."). That defect is fixed in the current 72-ID file; its current SHA-256 is `8ca8d376c5e710a8e97ea5bd691e2076e4b2ab901182c77415243864dfcffdb8`. If your analyzed copy starts mid-sentence, it was the earlier broken copy.
2. The installed 008 `hfsplus.ko` is **not** the f5eab file. The installed AppFS module is `file_00486.bin` with SHA-256 `0d74d67fde5052124c25e8ab701314a2c5338eab6903de6abeda83b63f36b2c8`; the file with SHA-256 `f5eab53438769928eeea0c177a067b5944320a991c7ae8a3e017fe992c44ad71` is the lab reference copy used by the offline validators and disassembly. The two have identical `.text` and differ only in 22 bytes inside two source-path strings in `.rodata.str1.4`. The earlier answers mislabeled f5eab as "exact installed 008"; details and hashes are in T-09/T-18 and in the corrected 72-ID file. The chain analysis remains valid because the program sections are identical.

**Post-cutoff NCD update for the 72-ID file:** a real E-Sys `READ_NCD_FROM_ECU` read from this HU (CAFD `00000DED_003_015_028`) dated 2026-12-05 22:07:32 CST was found. The NCD is 2,590 bytes, SHA-256 `32ec78e628e4c6dfe578204828b0391b7a12aed6be4812c6326df1d4288de8c4`; its TRACE/HUTR byte at NCD address 0x30040B is `0x00` (plain field, not hybrid). The corrected 72-ID file contains that addendum; the raw NCD and E-Sys logs are withheld pending owner approval because they are car-specific and the logs contain vehicle identifiers.

## A. Owner approval, transfer and privacy

### T-01 [P0][08]
Answer: Tony on Reddit is the owner of the 08 field car, as attributed in your file and treated in the 08 records. I am the 08 side's AI assistant; I produced the 72-ID answers from Tony's logs and artifacts, from within his workspace. I am not Tony, not XanderSDK33 and not the 26 project. Tony is the only person who can approve transfer; no separate owner approval has reached me, so it is **pending**. The operator/AI cannot approve on Tony's behalf.
Evidence / files: The current 72-ID answers file `ANSWERS-FOR-OTHER-OWNER-2026-12-29.md` (SHA-256 `8ca8d376c5e710a8e97ea5bd691e2076e4b2ab901182c77415243864dfcffdb8`), held by the owner; the 20 asks in `REMAINING-ASKS-TONY-2026-12-29.md`; no ownership document is included here.
Owner/operator decision: pending
Test status: not tested
Confidence: high for the AI role and the pending status; identity confirmation remains Tony's to give.

### T-02 [P0][08]
Answer: **Not yet approved by the owner, to my knowledge.** I cannot grant approval. Proposed conditions (operator recommendation, not an owner decision): private research and 26-port reference only; no redistribution or public posting; no commercial use; attribution to the 08 owner/project; per-file owner approval; deletion on request; no credentials or private keys; proprietary BMW/Marelli firmware and the raw NCD/E-Sys logs only after explicit owner sign-off. Tony must state whether he approves and which conditions apply.
Evidence / files: This section; the privacy/sharing answers already recorded in the 72-ID file (CO-02/CO-04). No approval artefact exists.
Owner/operator decision: pending
Test status: not tested
Confidence: high that approval is pending; the listed conditions are a proposal only.

### T-03 [P0][08]
Answer: No transfer method has been approved and no channel is established. I cannot create or send an external private link/archive from this session. If Tony authorises, the owner should be the sender, using an owner-controlled private channel (encrypted archive or private link); no public GitHub upload. I can stage sanitized files in the owner's local delivery folder only on Tony's instruction. After owner approval, selected files may be shared internally with the 26 project owner and AI assistant for the port under the same terms; that internal-sharing permission is **pending**.
Evidence / files: This section; no bundle/archive has been created or sent.
Owner/operator decision: pending
Test status: not tested
Confidence: high for the lack of an approved channel.

### T-04 [P1][08]
Answer: The current answer texts (the 72-ID file and this follow-up) contain no VIN, serials, passwords or hashes, private keys, tokens or personal data as checked. The actual bundle is not yet assembled, so I cannot certify its final contents. Planned withholding/redaction: (i) never include root passwords, password hashes, SSH private keys, `authorized_keys` material, tokens or customer data; (ii) withhold E-Sys configuration/logs containing the vehicle identifier and review the raw NCD before any share; (iii) remove Windows usernames/local absolute paths, USB serials and vehicle identifiers from logs and scripts; (iv) sanitize the raw field logs (`write_usb_log_workqueue*` contain a local username and USB serial; firewall/field logs contain local network data). Sanitized copies will have different SHA-256 values from the originals listed in the manifest; a new manifest will be generated for any transferred copy.
Evidence / files: Pattern checks of the answer text; raw evidence contains the items listed above, so those raw files are explicitly not yet approved for transfer.
Owner/operator decision: pending
Test status: not tested
Confidence: high for the listed withhold/redaction items; medium until the final bundle is assembled and rescanned.

## B. Complete manifest and the actual HFS+ artifacts

### T-05 [P0][08]
Answer: Appendix A is the complete manifest of the core HFS+ transfer set: **213 existing files, 196,059,720 bytes**, with exact paths, sizes and SHA-256 values recomputed at the cutoff. It includes every HF-14/HF-15 artifact and the supporting scripts/build logs/primary evidence needed to rebuild and verify them. Every listed file exists; transfer of every listed file is **pending owner approval**, and no file has been sent. Entries that contain environment data need sanitized copies (T-04). The earlier HF-01 truncation is fixed in the current 72-ID file (`8ca8d376…`); your analyzed copy was the older defective copy. The manifest covers the supervised HFS+ chain; Appendix B gives the firmware container identities (T-10).
Evidence / files: Appendix A (213 entries, hashes live-verified); corrected 72-ID file hash `8ca8d376c5e710a8e97ea5bd691e2076e4b2ab901182c77415243864dfcffdb8`.
Owner/operator decision: pending
Test status: static only
Confidence: high for the listed files and hashes.

### T-06 [P0][08]
Answer: All requested scripts exist and were hashed on disk; they are not attached/transferred because owner approval is pending. Required hashes (all verified live): `build_hfsplus_poc.py` `c674a0df10174c215c048f3486ee53dcb7ca797c85a4be913aa6a560fcb211a3`; `build_hfsplus_rop.py` `0ebae68ea7b1c1813d14716d1eebde97d68a6bcf693df2a3d0011103e3e6af05`; `build_hfsplus_rop_noprivsep.py` `67b50269f698976ec40148696aad2a670267cff0be68b194c46c0148ffd37adf`; `build_hfsplus_rop_sleep.py` `3fdea702bf55bea28a3d30459dcd9f629bb4eeca807214e83ab06fb25fd2530a`; `build_hfsplus_rop_spin.py` `2348509ecdda1d2c12549b44a0776b9f9b8178e4b6d1d0b521580afee9588b00`; `build_fallback.py` `057b52d958268b939254c57bd80c99f416cbb13de90930a6eaf6010e0c81165e`; `wrap_fallback.py` `05be9ba6649318f10a00f3f8ecc44b554c5c5492e4229371e170e2ed9ee76edf`; `write_usb_fallback.ps1` `bd0857fe8f9c41be61ebd28635e4bc3699d78bcab8ea0de40b90c38b778ef91e`. Helper scripts (fallback harness, wrappers, tests) and `hfsplus_base.img` (`019574dfc763c792c0ea1b9631b829e0d6367425fe9fcddd1f68d449465818cd`) are in Appendix A. The builders are Python 3.12 standard-library scripts; no extra Python packages are required for image building. They contain local hard-coded paths and will be delivered as sanitized/repointed copies; those copies will hash differently.
Evidence / files: Appendix A sections A.3, A.4 and A.5; builder files in `P/experiments/kernel_fs_audit_2026-12-24/scripts/` and `P/experiments/fallback_shell_2026-12-25/scripts/`.
Owner/operator decision: pending
Test status: static only
Confidence: high for identities/hashes; script execution on 26 remains untested.

### T-07 [P0][08]
Answer: All nine v1-v9 workqueue builders exist; live-verified SHA-256: v1 `build_workqueue_probe.py` `0771d731dcdddf100301b09077c06f3a34ee9280d599ca33baf424594ea1d0e6`; v2 `build_workqueue_robust_probe.py` `0369ecfac4c8d2fc7f260ddcecc94e3c9c0224cc775a0e56372f8519f92a57a4`; v3 `build_workqueue_sentinel_probe.py` `4d2c88642508e2f19d919130bfb308d6a7c53b3e5cd98c1624e94c82a86d8fc4`; v4 `build_workqueue_foreground_probe.py` `e93a28a2004432c6716254384bf35f5836027df4cf4fc122ca79117be9b4c2f9`; v5 `build_workqueue_timeout_probe.py` `c0de9dd8b17c56b63ebd79dce4a122287a3da0c16a7e4a2bc9b0edb00c523014`; v6 `build_workqueue_reverse_probe.py` `f1372d0d49cd5f876818165ea293deb34dc8554458d82cbfe2db6361483c9956`; v7 `build_workqueue_reverse_dual_probe.py` `98384dddada41d3c841038bc6e62ec024fc9afb02976aba45a20231a523017a5`; v8 `build_workqueue_v8_probe.py` `589043719249cc4e3b694298ddbfccfab3013db3f675689a22875024c1cd9d7f`; v9 `build_workqueue_v9_probe.py` `94b3f8a70bf6dc294098284d3bbac6b1f7876ddc87c734a43d0fc0a2e6a353f6`. The builders take no CLI arguments and were run from the `P/experiments/umh_bypass_sshd_2026-12-27` tree, e.g. `C:\Python312\python.exe tools\build_workqueue_v9_probe.py` with stdout captured to `evidence/workqueue_v9_build_stdout.txt`. v8 and v9 build stdout logs are present; for v1-v7 the exact interactive shell history was not saved, but each saved builder's SHA and output SHA-256 match the corresponding build metadata. Build environment: Windows Python 3.12.6; builders use only the standard library. Offline validation used WSL2 Python 3.12.3 with vendored Unicorn 2.1.4 (under `kernel_fs_audit/sources/pylibs`; not installed globally), pyelftools, qemu-arm-static 8.2.2, and the real 008 BusyBox (`evfs_130_008_003_flat/regular_files/file_03754.bin`, 1,023,980 bytes, SHA-256 `48c4d7e4e1ce99b2d3a7a0df9e0cd85b349fd3f7a2e9815c8a16ad4e52b6e129`). USB writing used Windows PowerShell 5.1.26100.10248 elevated. I did not re-run the builders in this answer because outputs would have to be written outside the owner-approved output folder.
Evidence / files: Appendix A sections A.6, A.8 and A.10; build meta and stdout files under `P/experiments/umh_bypass_sshd_2026-12-27/evidence/`.
Owner/operator decision: pending
Test status: static only
Confidence: high for file hashes and recorded metadata; the exact v1-v7 interactive trace is unrecorded, as noted.

### T-08 [P0][08]
Answer: All 20 image files exist and verify live: base raw `6c4d99dd…` / base USB `6178b241…`; the full raw/USB v1-v9 table matches the earlier table. Key values: v8 raw `67077435328ad91847a962ecb26e843c8f8ef1d4c65c072884c311097f309c88`, v8 USB `03af5960c105de8a82485ba70a6715984519099168ac572cdc6b05d961aed37e`; v9 raw `477f9dccecf526f0a0fe8a0eb42078fe0518aff7b118c01c3cdb8d8793458999`, v9 USB `2cbd7da4b4215816feeabe135ef1afa9430fe0302d50a4fbb64a4e0c8670c167`. All 20 are available for transfer pending owner approval. v9 was offline-validated, and a write log shows its USB image was written to a stick at 18:17:38 CST on 28/12; it has no validated field result (T-14). The old 5eee/4084 base pair is not among the present images (T-12).
Evidence / files: Appendix A section A.9 (20 entries, raw+USB for base and v1-v9); build metadata; `evidence/write_usb_log_workqueue_v8.txt` and `_v9.txt`.
Owner/operator decision: pending
Test status: static only
Confidence: high.

### T-09 [P0][08]
Answer: All kernel/ROP/report files exist and were hashed: `vmlinux.elf` `55a6c52abb9176cedd0b638cf5dde736082d5ad29247cdcfe21e8f8655ce9e08`; `main_kernel.config` `1d31e32440f8bab7c592cd64a48d85e7605a07370512f13eadf20d442cf59de1`; master report `44367ff41dccd2b1864a2d73dae0edbf1d294079299105bca44ccf46b02898ee`; kernel audit report `b7bbc9e7634d41e5da545d63d98d2678dca00e47e9a1fd7c42e257b31c129994`; ROP report `5558065afb6725c90d388fb4a979e3a71ae466900780ffdf53177401cebc4b4b`; preROP V5 report `1df70af4ca5f399a3dde4329f9449b5b53e3307df53a681b52372223c35ecad8`. **hfsplus.ko correction:** the installed 008 AppFS module is `F/analysis/firmware/psdzdata_4_02_13/extracted/appfs_130_008_003_flat/regular_files/file_00486.bin` (logical path `system/lib/modules/3.1.10-WR3.0.2ax_standard/kernel/fs/hfsplus/hfsplus.ko`), 94,904 bytes, SHA-256 `0d74d67fde5052124c25e8ab701314a2c5338eab6903de6abeda83b63f36b2c8`, built with source-path strings from `TEGRA_J16064A-2016-02-10_17-37-20`. The lab reference is `P/experiments/kernel_fs_audit_2026-12-24/modules/file_00486.bin`, SHA-256 `f5eab53438769928eeea0c177a067b5944320a991c7ae8a3e017fe992c44ad71`, built from `TEGRA_R19064A-2019-02-07_09-41-02`; the offline validators load this reference. Their `.text` SHA-256 is identical (`8efbea6f0bd670f7cccee3b0598b99a8318b4ecbebc178bffa54f2c74e02b8f2`); only 22 bytes in two source-path strings in `.rodata.str1.4` differ. The earlier answer's assertion that f5eab is the exact installed 008 file was wrong; the chain analysis remains applicable because the program sections are identical. Kernel/module/config, CAFD and NCD are BMW/Marelli-derived proprietary material and only shareable privately with owner approval; the reports were produced by the 08 side. None transferred yet.
Evidence / files: Appendix A sections A.1 and A.2; the module comparison (installed vs reference) and report hashes above.
Owner/operator decision: pending
Test status: static only
Confidence: high.

### T-10 [P1][08]
Answer: The exact 130.008.003 extracts are present: EVFS flat 1,821 files / 81,244,202 bytes (inventory `inventory.json` SHA-256 `ffa9ffd43d8ddf1c582e6dc117f6bf986ac04492824ff39b2effb51c4128b507`), AppFS flat 2,058 files / 245,144,345 bytes (inventory SHA-256 `21ef209ee064b26db6610c7ca5768b08755f6d95957000215b53c304903a165c`). I also have all 18 SWFL sets: `.bin` and `.xml` for the 11 at 130.008.001 (245C, 245D, 245E, 245B, 245F, 2460, 2461, 2462, 2250, 2251, 22C4) and 7 at 130.008.003 (246D, 2465, 2466, 225D, 225F, 2467, 2469); their sizes and SHA-256 are in Appendix B. The static CAFD identity is 00000DED/003.015.028; exact container `F/.../swe/cafd/cafd_00000ded.caf.003_015_028` is 130,681 bytes, SHA-256 `20b0f3f9a01201e952b4f0fc0eaa3aff57b7dbc6d0d430f37b13147bed2fbd98`. `fw-field-mode-v4` is `F/.../appfs_130_008_003_flat/regular_files/file_00947.bin`. These are proprietary BMW/Marelli extracts; actual binaries are **pending owner approval**, but file lists/hashes are supplied here. Post-cutoff, an original E-Sys NCD read of this car (2026-12-05, 2,590 bytes, SHA-256 `32ec78e628e4c6dfe578204828b0391b7a12aed6be4812c6326df1d4288de8c4`) shows TRACE/HUTR=0x00; the raw NCD is car-specific and requires owner approval/review. No NAND/eMMC image exists.
Evidence / files: Appendix B; `F/analysis/firmware/psdzdata_4_02_13/extracted/evfs_130_008_003_flat/inventory.json`, `.../appfs_130_008_003_flat/inventory.json`; CAFD and SWFL files under `F/analysis/firmware/psdzdata_4_02_13/extracted/outer_members/PSdZ/data_swi/psdzdata/swe/`; `C:\Data\CAF\CAFD_00000DED_003_015_028.ncd`.
Owner/operator decision: pending
Test status: static only
Confidence: high.

### T-11 [P1][08]
Answer: The field evidence set exists and is listed in Appendix A: monitor logs/state JSONs for v1-v5 and v8, reverse-listener logs/states for v6-v9, build metadata and stdout for all v1-v9, USB write logs, Unicorn validator outputs, chroot test outputs, firmware/error firewall capture, the 2026-12-27 HBMost white-screen capture and supporting validator/tool scripts. All listed originals exist and were hashed live. Caveat: the initial v8 bind attempt `rev81v8` never bound and has no `.log`/state (only stdout/stderr/pid); the usable log is `reverse_rev81v8b.log` plus `v8_3806_monitor.log`. Raw logs contain environment details (owner paths, local IPs; write logs also contain USB serial and local username), so only sanitized copies can be transferred after owner approval. The complete per-file list and SHA-256 values are in Appendix A. The earlier note that `v9` was "offline only" refers to field results: the v9 image was later written to USB at 18:17:38 CST but no field connection/result is recorded (T-14).
Evidence / files: Appendix A sections A.10-A.16; `P/experiments/umh_bypass_sshd_2026-12-27/evidence/`.
Owner/operator decision: pending
Test status: static only (hash verification); underlying evidence is car/bench tested.
Confidence: high.

## C. Missing hashes, versions and delivery clarifications

### T-12 [P1][08]
Answer: Missing hashes are supplied: `build_hfsplus_poc.py` `c674a0df…`; the four `build_hfsplus_rop*.py` versions and wrappers are in Appendix A; v1 builder `0771d731…`, v2 `0369ecfa…`, v4 `e93a28a2…` (full hashes in T-07/Appendix A). The builders' hash-guarded inputs are the **current** base pair raw `6c4d99dd…` and USB `6178b241…`; the v8/v9 builders assert exactly those values. The `hfsplus_base.img` generator input is `019574dfc763c792c0ea1b9631b829e0d6367425fe9fcddd1f68d449465818cd`. The older pair `5eee77d1…`/`4084c685…` appears only in the 25/12 fallback report; I found no file with either hash among 68 image/raw files scanned in the project and firmware trees, so those older images are **Not available**. `INFORME_FALLBACK_SHELL_2026-12-25.md` itself has SHA-256 `8638d334e59bcb2a9d7ac4fd0222f5d732dd694e8b912010d677201eaf8db968`; its image-hash section is stale relative to the current base. Use the saved base pair (6c4d/6178) for reproduction, not the older report's 5eee/4084 pair.
Evidence / files: Appendix A; `evidence/workqueue_v8_reverse81_listen3806_build_meta.json`, `evidence/workqueue_v9_busybox_reverse81_8888_sysrq_build_meta.json` (base SHA checks); `P/experiments/fallback_shell_2026-12-25/INFORME_FALLBACK_SHELL_2026-12-25.md`.
Owner/operator decision: not applicable
Test status: static only
Confidence: high.

### T-13 [P1][08]
Answer: Concrete design for a 26 test: (1) Do not test on the 26 car until 26-specific symbols/addresses and compatibility are derived and a restorable bench exists. (2) First use a **non-rebooting** probe like v8, foreground-only, with explicit bounded waits, no `&`/subshell background jobs, no iptables inside the helper, no reliance on `/dev/null`, and no reboot marker. (3) Delivery: reverse to TCP 81 for about 40 s and/or a foreground listener on inbound 3806 for up to 300 s, only after verifying 26's actual field firewall permits those directions on the tested interface. Our 08 firewall is not a substitute for the 26 profile. Avoid 65200/3490; do not use 8888 on eth0; usbDLink0 remains untested here. (4) Have the laptop/Windows inbound profile and firewall ready; the reverse connection failed in our v6, with host Ethernet classified Public at the time (strong inference from the profile state/logs, not a packet capture). (5) Insert the stick only with the HU already booted; remove it on white screen/reboot; one controlled attempt per image. (6) If/when a real `uid=0` shell exists, the R2-pure path (write `04 86` to `/var/opt/firewall/switch` on p1, ensure `/var/empty/sshd` 0755, install a dedicated public key in `/home/root/.ssh/authorized_keys` on p2, start/restart sshd) is still untested; require a verified full backup and rollback (`02 1D` etc.) on a bench. Untested: 26 chain, 26 ports/firewall, listener behavior, trigger reliability, v9, R2. Decision is not an approval of any destructive test.
Evidence / files: Earlier HF-03/HF-04/HF-11/HF-12/HF-15; `P/experiments/umh_bypass_sshd_2026-12-27/INFORME_MAESTRO_ENTRYNAV_ROOT_SSH_CARPLAY_2026-12-27.md` §7; 72-ID answer CO-02 terms.
Owner/operator decision: not applicable
Test status: not tested
Confidence: medium for the recommendation; it is untested on 26.

### T-14 [P1][08]
Answer: **v8:** no connection was observed on TCP 81 or 3806 in about 10 minutes; the HU showed "leyendo" and returned to normal after removal/restart. v8 had no SysRq marker, so the cause is not isolated: the trigger may not have run/read the malformed record, or the helper may have run but failed before/at network. `/usr/bin/nc` and `/usr/bin/timeout` exist in the 008 EVFS as symlinks to `../../bin/busybox`; it is **not established** that they were absent or never invoked. There was no `uid=0`. **v9:** offline build and validations passed; a write log shows the v9 USB image was written at 18:17:38 CST on 28/12, but there is **no validated v9 field result**: reverse listeners on 81/8888 show zero connections, there is no root proof, and I did not receive confirmation that the stick was inserted. No new car test is requested for this answer.
Evidence / files: `P/experiments/umh_bypass_sshd_2026-12-27/evidence/v8_3806_monitor.log`, `P/experiments/umh_bypass_sshd_2026-12-27/evidence/reverse_rev81v8b.log`; `P/experiments/umh_bypass_sshd_2026-12-27/evidence/workqueue_v8_reverse81_listen3806_build_meta.json`; `P/experiments/umh_bypass_sshd_2026-12-27/evidence/workqueue_v9_busybox_reverse81_8888_sysrq_build_meta.json`; `P/experiments/umh_bypass_sshd_2026-12-27/evidence/reverse_rev81v9_state.json`, `reverse_rev8888v9_state.json`, `write_usb_log_workqueue_v9.txt`; `F/analysis/firmware/psdzdata_4_02_13/extracted/evfs_130_008_003_flat/inventory.json` (symlinks).
Owner/operator decision: not applicable
Test status: car tested (v8 negative); v9 field not tested
Confidence: medium (v8 cause unresolved); high for the recorded outcomes.

### T-15 [P2][08]
Answer: The trigger is the HFS+ catalog FILE record `a.mp3` (root-directory, entrylength=1008) read by `hfsplus_readdir()`; `ceconn` mounts the USB HFS+ volume read-only with flags `0x40b` (no `nodev`), and `bullet` indexes it, so no manual file open is required in successful runs. The volume usually shows "leyendo"; that is not proof of trigger or helper execution (v8). Timing is not deterministic; about 20 insertion/removal cycles were used across v1-v8, with some misses; always insert with the HU already booted and normal. Never leave the stick inserted across a reboot: re-mounting re-triggers and can loop. Remove immediately on white screen or abnormal restart. Layout: 8 MiB raw HFS+ image, 9 MiB USB-MBR image with type `0xaf` partition at LBA 2048 (raw at USB offset 0x100000), label `ENTRYNAV`; the current base pair is raw `6c4d99dd…` / USB `6178b241…`. Rebuild/checksum caveats: use the matching saved base pair the builders expect; v8/v9 builders assert the base hashes; scripts contain local hard-coded paths and must be repointed/sanitized for 26; the older 25/12 report's image hashes are stale. Root-helper reliability is hardware-proven only via v3/v5 SysRq markers, not via a shell; background jobs fail without `/dev/null`. Keep 81/3806 transport foreground-only and bound; do not use `echo b` in a shell-seeking probe. 
Evidence / files: `P/experiments/fallback_shell_2026-12-25/poc/` base images; Appendix A sections A.3 and A.9; the 72-ID file HF-02/HF-05/HF-11/HF-12; `P/experiments/kernel_fs_audit_2026-12-24/INFORME_AUDITORIA_FS_KERNEL_2026-12-24.md`.
Owner/operator decision: not applicable
Test status: car tested; bench tested
Confidence: high for mechanics/layout; medium for trigger-hit reliability.

## D. Help with the 26 port and validation

### T-16 [P0][08]
Answer: Reconfirmed: the 08 side has **no** 130.026.001 `vmlinux`, `System.map`, kernel dump, production IKCONFIG, ZV decoder, 5,807,812-byte unpacked image or related ZV code/source. We also did not test or build any 26 kernel/emulator environment. I cannot connect the 26 project to the source behind mahmoodali-01's public 5,807,812-byte result; that is outside this side's contacts and information. If that source is public, its owner would have to be approached via its public GitHub project/issue; that is the only route I can suggest.
Evidence / files: None for 130.026.001; 72-ID file KER-01..KER-05, HF-10.
Owner/operator decision: not applicable
Test status: not tested
Confidence: high.

### T-17 [P1][08]
Answer: The owner's willingness is **pending**; I cannot commit Tony, and no restorable bench exists on this side. As the 08 operator/AI, I can help with design review and, if a restorable bench with a verified backup becomes available later, support a limited one-shot validation under Tony's approval and bench-owner control; not on the 08 street car. The equivalent reference test plan is the one in the 72-ID file (HF-11) plus T-13 above. No timeframe can be promised.
Evidence / files: 72-ID file HF-09/HF-11; no bench asset exists in the 08 inventory.
Owner/operator decision: pending
Test status: not tested
Confidence: high.

### T-18 [P1][08]
Answer: **Correcting the premise:** I did not establish that the installed 08 and 26 `hfsplus.ko` share a SHA-256. The earlier 08 answer mislabeled the lab reference `f5eab534…` as the installed 008 module. The **installed 008** module is `file_00486.bin` with SHA-256 `0d74d67fde5052124c25e8ab701314a2c5338eab6903de6abeda83b63f36b2c8` (build strings `TEGRA_J16064A-2016-02-10_17-37-20`). The file with SHA-256 `f5eab534…` is the lab reference (`P/experiments/kernel_fs_audit_2026-12-24/modules/file_00486.bin`, source-path strings `TEGRA_R19064A-2019-02-07_09-41-02`) that the validators load. Both have identical `.text` (`8efbea6f0bd670f7cccee3b0598b99a8318b4ecbebc178bffa54f2c74e02b8f2`) and all named sections except 22 bytes in two source-path strings in `.rodata.str1.4`; the module code is identical, but the SHA is not. If the 26 module is `f5eab534…`, it matches our reference, not the installed 008 byte-for-byte; if it is `0d74…`, it matches the installed 008. I have not hashed any 26 module. For the port, re-derive rather than copy: 26 kernel load base and all ROP gadget/workqueue/helper/msleep addresses; KASLR, stack-canary and LSM status; build config (SMP/PREEMPT/VMSPLIT) and compiler; struct offsets (`subprocess_info`, `work_struct`/workqueue, completion, task/cred/addr_limit) and kernel_execve/UMH code; gadget/instruction set; module load/relocations and stack-frame offset in the 26 `hfsplus_readdir`; trigger/mount/readdir behavior; 26 delivery ports/firewall and listener behavior. Same module `.text` removes one uncertainty only; it does not establish kernel compatibility.
Evidence / files: Section T-09 module hashes; ELF comparison of installed/reference module (`.text` and `.rodata.str1.4` diff); Appendix A; no 26 module provided/verified here.
Owner/operator decision: not applicable
Test status: static only
Confidence: high for the 008 module comparison; unknown for the exact 26 module.

### T-19 [P1][08]
Answer: Your missing list is broadly right; additions/clarifications from the 08 experience: (a) **verify the exact installed module per branch** (T-18) and the kernel build identity; one module `.text` match does not prove kernel equivalence; (b) record the **26 NCD/coding baseline**, including TRACE/HUTR (00/01/02) and any hybrid setting, before testing; (c) verify the **26-specific firewall/interface path** for both directions (not just the 08 ports) and whether the target listeners bind where expected; (d) add a **success criterion that is not a marker**: capture `uid=0`/shell connection and persist nothing until validated; "leyendo", a root-helper marker or a reboot are not a working remote-shell package; (e) include a full **backup/rollback rehearsal** for any R2 state changes (debug switch, authorized_keys, host key, sshd) and a bench-owner present; (f) verify the actual trigger-hit rate/reliability with controlled attempts, not only one insertion; (g) define exclusions for CarPlay until root/bench exists. The **biggest risk** I see is treating the hardware-proven root-helper marker as if the remote-shell delivery channel worked—it never did on 08—and then compounding that with unproven ROP/delivery changes on the 26 daily driver without a restorable bench. Port/firewall assumptions are the second major risk.
Evidence / files: 72-ID file HF-03/HF-04/HF-08/HF-09/HF-12/HF-15; T-13/T-14/T-18 above; `INFORME_MAESTRO...` §4/§7.
Owner/operator decision: not applicable
Test status: static only
Confidence: high.

### T-20 [P1][08]
Answer: The operator/AI can continue with follow-ups after the bundle is transferred; expected turnaround is a few days, subject to owner availability, with no SLA. Owner approval and the transfer channel remain **pending** (T-01–T-03). I agree that this material, the bundle and the answers stay private until both sides explicitly agree to publish; no public post from us. That agreement is on the operator/AI side; Tony's owner confirmation is still required.
Evidence / files: This file; earlier 72-ID CO-04; no public post made.
Owner/operator decision: pending
Test status: not tested
Confidence: high.

---

## Appendix A — Verified core artifact manifest (213 files; 196,059,720 bytes)

Legend: `P` = project tree `ENTRYNAV_CANAL_VIDEO_2026-12-24`; `F` = firmware tree `ENTRYNAV_2016`. All entries below existed at the evidence cutoff, were read from disk, and are listed with their actual byte size and SHA-256. For every entry: **exists = yes**; **transfer = pending owner approval**. Some files require sanitization before transfer (T-04), so the transferred copy's hash will differ from the original listed here. No files have been sent. Files containing local usernames/serials or car-specific data (write logs, NCD, extraction logs) are flagged in the notes; they must not be transferred as-is.
### A.1 Reports and analyses — 9 files, 299,823 bytes

- `P/experiments/audit_chain_2026-12-25/INFORME_AUDITORIA_CADENA_COMPACTA_2026-12-25.md` — 17,629 bytes — SHA-256 `92080321cafbd8ca504b1f1bf689f0e6eac974db3196ea2c3a6f78dd1a744f15` — exists=yes; transfer=pending owner approval
- `P/experiments/audit_redteam_2026-12-25/INFORME_AUDITORIA_ROJA_V6_2026-12-25.md` — 35,254 bytes — SHA-256 `675b61e54ae36fd65134dbd754ae3e30b41aa99db73e21645b0e1a0da9a546e0` — exists=yes; transfer=pending owner approval
- `P/experiments/fallback_shell_2026-12-25/INFORME_FALLBACK_SHELL_2026-12-25.md` — 23,772 bytes — SHA-256 `8638d334e59bcb2a9d7ac4fd0222f5d732dd694e8b912010d677201eaf8db968` — exists=yes; transfer=pending owner approval
- `P/experiments/kernel_fs_audit_2026-12-24/INFORME_AUDITORIA_FS_KERNEL_2026-12-24.md` — 30,449 bytes — SHA-256 `b7bbc9e7634d41e5da545d63d98d2678dca00e47e9a1fd7c42e257b31c129994` — exists=yes; transfer=pending owner approval
- `P/experiments/kernel_fs_audit_2026-12-24/INFORME_ROP_HFS_CVE2012_2319_ROOT_SSHD_2026-12-24.md` — 22,269 bytes — SHA-256 `5558065afb6725c90d388fb4a979e3a71ae466900780ffdf53177401cebc4b4b` — exists=yes; transfer=pending owner approval
- `P/experiments/kernel_fs_audit_2026-12-24/INFORME_VALIDACION_PREROP_COMPACTA_V5_2026-12-25.md` — 15,534 bytes — SHA-256 `1df70af4ca5f399a3dde4329f9449b5b53e3307df53a681b52372223c35ecad8` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/INFORME_LOGROS_Y_SONDA_WORKQUEUE_2026-12-27.md` — 19,143 bytes — SHA-256 `7075c0d8d237c31d62a6500f0d9ebea917d5cd7c5974ffe595ae7faef22d26eb` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/INFORME_MAESTRO_ENTRYNAV_ROOT_SSH_CARPLAY_2026-12-27.md` — 91,336 bytes — SHA-256 `44367ff41dccd2b1864a2d73dae0edbf1d294079299105bca44ccf46b02898ee` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_forensics_2026-12-25/INFORME_UMH_FORENSICS_2026-12-25.md` — 44,437 bytes — SHA-256 `108ff8678742c6d0fef664910e6e210a4490e8d315aa61b9c2582cff13183748` — exists=yes; transfer=pending owner approval

### A.2 Kernel, modules, CAFD and NCD — 6 files, 7,342,549 bytes

- `C:\Data\CAF\CAFD_00000DED_003_015_028.ncd` — 2,590 bytes — SHA-256 `32ec78e628e4c6dfe578204828b0391b7a12aed6be4812c6326df1d4288de8c4` — E-Sys NCD read 2026-12-05 (car-specific; owner approval + identifier review required) — exists=yes; transfer=pending owner approval
- `F/analysis/firmware/psdzdata_4_02_13/extracted/appfs_130_008_003_flat/regular_files/file_00486.bin` — 94,904 bytes — SHA-256 `0d74d67fde5052124c25e8ab701314a2c5338eab6903de6abeda83b63f36b2c8` — INSTALLED 008 AppFS hfsplus.ko (file_00486.bin, not the lab reference) — exists=yes; transfer=pending owner approval
- `F/analysis/firmware/psdzdata_4_02_13/extracted/outer_members/PSdZ/data_swi/psdzdata/swe/cafd/cafd_00000ded.caf.003_015_028` — 130,681 bytes — SHA-256 `20b0f3f9a01201e952b4f0fc0eaa3aff57b7dbc6d0d430f37b13147bed2fbd98` — CAFD 00000DED/003.015.028 container — exists=yes; transfer=pending owner approval
- `P/experiments/kernel_fs_audit_2026-12-24/evidence/main_kernel.config` — 76,343 bytes — SHA-256 `1d31e32440f8bab7c592cd64a48d85e7605a07370512f13eadf20d442cf59de1` — kernel config (008 analysis) — exists=yes; transfer=pending owner approval
- `P/experiments/kernel_fs_audit_2026-12-24/evidence/vmlinux.elf` — 6,943,127 bytes — SHA-256 `55a6c52abb9176cedd0b638cf5dde736082d5ad29247cdcfe21e8f8655ce9e08` — reconstructed kernel ELF (008 analysis) — exists=yes; transfer=pending owner approval
- `P/experiments/kernel_fs_audit_2026-12-24/modules/file_00486.bin` — 94,904 bytes — SHA-256 `f5eab53438769928eeea0c177a067b5944320a991c7ae8a3e017fe992c44ad71` — lab reference hfsplus.ko used by validators — exists=yes; transfer=pending owner approval

### A.3 HFS+ generator input — 1 file, 8,388,608 bytes

- `P/experiments/kernel_fs_audit_2026-12-24/poc/hfsplus_base.img` — 8,388,608 bytes — SHA-256 `019574dfc763c792c0ea1b9631b829e0d6367425fe9fcddd1f68d449465818cd` — intermediate HFS+ base input used by build_hfsplus_rop*/build_fallback.py — exists=yes; transfer=pending owner approval

### A.4 HFS+ image builders and USB wrappers — 9 files, 44,687 bytes

- `P/experiments/kernel_fs_audit_2026-12-24/scripts/build_hfsplus_poc.py` — 6,835 bytes — SHA-256 `c674a0df10174c215c048f3486ee53dcb7ca797c85a4be913aa6a560fcb211a3` — exists=yes; transfer=pending owner approval
- `P/experiments/kernel_fs_audit_2026-12-24/scripts/build_hfsplus_rop.py` — 7,618 bytes — SHA-256 `0ebae68ea7b1c1813d14716d1eebde97d68a6bcf693df2a3d0011103e3e6af05` — exists=yes; transfer=pending owner approval
- `P/experiments/kernel_fs_audit_2026-12-24/scripts/build_hfsplus_rop_noprivsep.py` — 7,687 bytes — SHA-256 `67b50269f698976ec40148696aad2a670267cff0be68b194c46c0148ffd37adf` — exists=yes; transfer=pending owner approval
- `P/experiments/kernel_fs_audit_2026-12-24/scripts/build_hfsplus_rop_sleep.py` — 8,096 bytes — SHA-256 `3fdea702bf55bea28a3d30459dcd9f629bb4eeca807214e83ab06fb25fd2530a` — exists=yes; transfer=pending owner approval
- `P/experiments/kernel_fs_audit_2026-12-24/scripts/build_hfsplus_rop_spin.py` — 7,796 bytes — SHA-256 `2348509ecdda1d2c12549b44a0776b9f9b8178e4b6d1d0b521580afee9588b00` — exists=yes; transfer=pending owner approval
- `P/experiments/kernel_fs_audit_2026-12-24/scripts/wrap_hfsplus_usb.py` — 1,648 bytes — SHA-256 `dcb3714e105380fedd5cde9d52a07d0001b3de8607b2886e64041890bcdeb84d` — exists=yes; transfer=pending owner approval
- `P/experiments/kernel_fs_audit_2026-12-24/scripts/wrap_hfsplus_usb_noprivsep.py` — 1,678 bytes — SHA-256 `44b26f16ecf8a53217cddb020877de828de9535f9755f378e736a29de133577d` — exists=yes; transfer=pending owner approval
- `P/experiments/kernel_fs_audit_2026-12-24/scripts/wrap_hfsplus_usb_sleep.py` — 1,666 bytes — SHA-256 `b35e2e2dedec36967816a73ce3ea76e114e1c0ac26aec91563fec8681c18f4ac` — exists=yes; transfer=pending owner approval
- `P/experiments/kernel_fs_audit_2026-12-24/scripts/wrap_hfsplus_usb_spin.py` — 1,663 bytes — SHA-256 `f8f00bd72e0ada8315294504867cccd3583630bc2f0f6925ac148215caa5c210` — exists=yes; transfer=pending owner approval

### A.5 Fallback harness scripts — 15 files, 67,356 bytes

- `P/experiments/fallback_shell_2026-12-25/scripts/build_fallback.py` — 12,440 bytes — SHA-256 `057b52d958268b939254c57bd80c99f416cbb13de90930a6eaf6010e0c81165e` — exists=yes; transfer=pending owner approval
- `P/experiments/fallback_shell_2026-12-25/scripts/fallback_nc_client.py` — 5,306 bytes — SHA-256 `5668cf9adb4a12d83b524b3df8ef11854ca2b9c50ff122f81ce1927b5735cf05` — exists=yes; transfer=pending owner approval
- `P/experiments/fallback_shell_2026-12-25/scripts/guest_handoff_sshd3806.sh` — 946 bytes — SHA-256 `fa424823f615b588be4aaa7ad1556a335184fb2019261f2b5104f645091f2e76` — exists=yes; transfer=pending owner approval
- `P/experiments/fallback_shell_2026-12-25/scripts/guest_start_sshd3807.sh` — 491 bytes — SHA-256 `6c020970ff37b737a904a6e27e62c707bda476e189ccb29e110eef86c4943f75` — exists=yes; transfer=pending owner approval
- `P/experiments/fallback_shell_2026-12-25/scripts/guest_write_authorized_keys.template.sh` — 354 bytes — SHA-256 `77b156ce7143c7c721a89f4b2f5550caf04a16d1c57d6df57e4cf6962dd245e0` — exists=yes; transfer=pending owner approval
- `P/experiments/fallback_shell_2026-12-25/scripts/make_fallback_scripts.py` — 5,606 bytes — SHA-256 `9fdf04fa9d0c80f0da32ba4b34d9458c985186ee4369d0485fe8fed2f6631bd1` — exists=yes; transfer=pending owner approval
- `P/experiments/fallback_shell_2026-12-25/scripts/probe_busybox.sh` — 791 bytes — SHA-256 `c074a9747fca72cc1225e6abdd1e1a0ac690873331090824ff35d4c9d6a32077` — exists=yes; transfer=pending owner approval
- `P/experiments/fallback_shell_2026-12-25/scripts/run_nc_server_bg.sh` — 653 bytes — SHA-256 `92ac601adaac1af622da72ebff9e8d1b9b8fd13e365c5a7505836348828fd2f4` — exists=yes; transfer=pending owner approval
- `P/experiments/fallback_shell_2026-12-25/scripts/stop_nc_server.sh` — 373 bytes — SHA-256 `485fa37a19f9c72d274afba9f5f00a25fca3448b23c2f468ee27140c1df0b1b6` — exists=yes; transfer=pending owner approval
- `P/experiments/fallback_shell_2026-12-25/scripts/test_nc_client.py` — 3,071 bytes — SHA-256 `357f8325a3080c34e4663dcc80f508878471afae063ec3e38cfca11b7cfe8325` — exists=yes; transfer=pending owner approval
- `P/experiments/fallback_shell_2026-12-25/scripts/test_nc_fallback.py` — 4,333 bytes — SHA-256 `0a831203a67db9f8dfcff39016718f172c067240fa13e503c9d8ee7278a339e5` — exists=yes; transfer=pending owner approval
- `P/experiments/fallback_shell_2026-12-25/scripts/unicorn_v6_fullpath.py` — 15,769 bytes — SHA-256 `49a9df8d166cfbfc6a21861cba64391edbedbb53c008ca13dedc1f2cc56f4c04` — exists=yes; transfer=pending owner approval
- `P/experiments/fallback_shell_2026-12-25/scripts/validate_fallback.py` — 10,574 bytes — SHA-256 `84a82bedca1e1c978c435de283dfc1fe06a6289fdf68f90f6b0e2c085755c313` — exists=yes; transfer=pending owner approval
- `P/experiments/fallback_shell_2026-12-25/scripts/wrap_fallback.py` — 1,598 bytes — SHA-256 `05be9ba6649318f10a00f3f8ecc44b554c5c5492e4229371e170e2ed9ee76edf` — exists=yes; transfer=pending owner approval
- `P/experiments/fallback_shell_2026-12-25/scripts/write_usb_fallback.ps1` — 5,051 bytes — SHA-256 `bd0857fe8f9c41be61ebd28635e4bc3699d78bcab8ea0de40b90c38b778ef91e` — exists=yes; transfer=pending owner approval

### A.6 Workqueue builders v1-v9 — 9 files, 67,654 bytes

- `P/experiments/umh_bypass_sshd_2026-12-27/tools/build_workqueue_foreground_probe.py` — 7,280 bytes — SHA-256 `e93a28a2004432c6716254384bf35f5836027df4cf4fc122ca79117be9b4c2f9` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/tools/build_workqueue_probe.py` — 6,971 bytes — SHA-256 `0771d731dcdddf100301b09077c06f3a34ee9280d599ca33baf424594ea1d0e6` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/tools/build_workqueue_reverse_dual_probe.py` — 7,714 bytes — SHA-256 `98384dddada41d3c841038bc6e62ec024fc9afb02976aba45a20231a523017a5` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/tools/build_workqueue_reverse_probe.py` — 7,511 bytes — SHA-256 `f1372d0d49cd5f876818165ea293deb34dc8554458d82cbfe2db6361483c9956` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/tools/build_workqueue_robust_probe.py` — 7,820 bytes — SHA-256 `0369ecfac4c8d2fc7f260ddcecc94e3c9c0224cc775a0e56372f8519f92a57a4` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/tools/build_workqueue_sentinel_probe.py` — 7,702 bytes — SHA-256 `4d2c88642508e2f19d919130bfb308d6a7c53b3e5cd98c1624e94c82a86d8fc4` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/tools/build_workqueue_timeout_probe.py` — 7,205 bytes — SHA-256 `c0de9dd8b17c56b63ebd79dce4a122287a3da0c16a7e4a2bc9b0edb00c523014` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/tools/build_workqueue_v8_probe.py` — 7,777 bytes — SHA-256 `589043719249cc4e3b694298ddbfccfab3013db3f675689a22875024c1cd9d7f` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/tools/build_workqueue_v9_probe.py` — 7,674 bytes — SHA-256 `94b3f8a70bf6dc294098284d3bbac6b1f7876ddc87c734a43d0fc0a2e6a353f6` — exists=yes; transfer=pending owner approval

### A.7 Validators and HFS+ test scripts — 35 files, 333,473 bytes

- `P/experiments/umh_bypass_sshd_2026-12-27/tools/did_query.py` — 1,708 bytes — SHA-256 `93356cfd56eff276644dc22110c2f6e22a91088117d5fe35a2e5e7c88cdf848e` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/tools/reverse_shell_server.py` — 8,093 bytes — SHA-256 `207e370d0686404d13184368623fe64c43a1e93dc2b9bf3fd7de9bfce5761240` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/tools/tcp_probe.py` — 1,823 bytes — SHA-256 `bc1ec072e8053b0c0a4508a03efa8d321dc7f19f5a73bc8d5ecd78ee1a6bb2a7` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/tools/test_foreground_final_chroot.sh` — 4,441 bytes — SHA-256 `313c35ea22106c50bcca77e07a79489587c7edf6246c4cdb41c797ea81937607` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/tools/test_nodevnull_chroot.sh` — 4,492 bytes — SHA-256 `f8adcd81e3054ddb32022323457ecb3006585bb4c0d5e9bb22cfecc0dc7a76c5` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/tools/test_reverse_dual_nodevnull.sh` — 4,720 bytes — SHA-256 `bd52159df81527f882c9dc4f3439478863fe141164ae6e7b69f8d09e856ab3f2` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/tools/test_reverse_nodevnull.sh` — 2,881 bytes — SHA-256 `2e721679d49edd85bcb7a2e3ebf10ed80c3d190a682dc3d273386d6a2e0b6525` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/tools/test_robust_script_chroot.sh` — 3,588 bytes — SHA-256 `a7ee3f2a91467906c0cac154ba6fb447a14cabe794b883741ad8866e799ea72c` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/tools/test_sentinel_script_chroot.sh` — 4,306 bytes — SHA-256 `849dbb23887d87649bcca8bf95d4932d2ae69f9cf83915c06bcd8d8f9926c93a` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/tools/test_timeout_probe_nodevnull.sh` — 4,410 bytes — SHA-256 `4266cd62ee4b37b987f209075b932fba9b0a7d274c13b94640d7a1e93703a142` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/tools/test_v4_marker_nodevnull.sh` — 3,170 bytes — SHA-256 `1bb0b148e20613b4dc650e1ff4da092a48552f72d4a74e275e7316446c58a0cf` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/tools/test_v8_nodevnull.sh` — 6,474 bytes — SHA-256 `93f36e31d52a410ffcdcf167573664574328aacce2200d20815df8a1466684b3` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/tools/test_v9_nodevnull.sh` — 5,162 bytes — SHA-256 `0355e23973ae3000cb918b57f934218f775766aa182b998a4bfb577b83eaeda2` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/tools/unicorn_workqueue_call_unit.py` — 4,767 bytes — SHA-256 `dcc64c46d8cb01c0747baea2e2f388f827e3c00f2c8f540ff7615cf3d352503d` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/tools/unicorn_workqueue_foreground_fullpath.py` — 20,069 bytes — SHA-256 `d9df3d4e7f0d796a6497055adf2b72daf15c2539e3b16f0c0d83914f3682bd2a` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/tools/unicorn_workqueue_foreground_helper_unit.py` — 6,254 bytes — SHA-256 `f0fe9e84c73b7d7472db5898f1b7dbf73ea06a3b2f790c1aa8f67fd9d86f3227` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/tools/unicorn_workqueue_fullpath.py` — 20,101 bytes — SHA-256 `bd4695a34e65f9fd1d29777a040c51da1453bece55472e759f2dc7abb59739ba` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/tools/unicorn_workqueue_helper_unit.py` — 6,286 bytes — SHA-256 `d3f7572c732788d79bc9b115eff7d62a6f2a5f0db41c92429b681c87b47f2af8` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/tools/unicorn_workqueue_reverse_dual_fullpath.py` — 20,102 bytes — SHA-256 `7cc9269b18b45241e7cf16da687c3631f79d7e6c63d2636fe970952319433ce5` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/tools/unicorn_workqueue_reverse_dual_helper_unit.py` — 6,287 bytes — SHA-256 `3530af51f43e9fbefb97523575040b80ee32c0453ef30d5e0c59924d8f0a9be7` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/tools/unicorn_workqueue_reverse_fullpath.py` — 20,097 bytes — SHA-256 `41e54f711c3dd45041dc3aba5f44fd80dab880f7ccf9cc10cf5343d4da2aaa80` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/tools/unicorn_workqueue_reverse_helper_unit.py` — 6,282 bytes — SHA-256 `25635448626ba712301a94d017379101b29a651dc38fbe13ac0402ad06d9e134` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/tools/unicorn_workqueue_robust_fullpath.py` — 20,088 bytes — SHA-256 `da3b492f1529b93447da8b36012fb1c55a429cd86ca781797ad71022a017ea30` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/tools/unicorn_workqueue_robust_helper_unit.py` — 6,273 bytes — SHA-256 `478288f979ca37d9b0740fac808a7d3c10009f2f80e7a04c2ff40fe96a01c439` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/tools/unicorn_workqueue_sentinel_fullpath.py` — 20,109 bytes — SHA-256 `cb7ac2229c4c8b2492ab7ab8c5741e69a87dea08771409f406969348e60c96d0` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/tools/unicorn_workqueue_sentinel_helper_unit.py` — 6,294 bytes — SHA-256 `d20fe7dff509fa68749dfee9a925182a467c779b1dab0a2749cbc96af6e46ee5` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/tools/unicorn_workqueue_timeout_fullpath.py` — 20,089 bytes — SHA-256 `5d47fef6e72e59e64293a76332bd49b48cbfb1ae38db3815284f2f1bd4c46d87` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/tools/unicorn_workqueue_timeout_helper_unit.py` — 6,274 bytes — SHA-256 `5af2995f58cd19ac3c0e201c797eac337a82a689a4e0392b316c48c63b72cb24` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/tools/unicorn_workqueue_v11_fullpath.py` — 20,101 bytes — SHA-256 `fbe102b4de4b7781c4a071abaf0abe27f17477893a2745279efa6f54fc4f7c3f` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/tools/unicorn_workqueue_v11_helper_unit.py` — 6,286 bytes — SHA-256 `bec1d57fb988592677afcf5253ea2e4ecf2b2c83437ef91d304508f0290eac59` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/tools/unicorn_workqueue_v8_fullpath.py` — 20,093 bytes — SHA-256 `29b06f0ab0e0178716838c553a2cdc8aba93610382bb38151b6f37d927767d79` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/tools/unicorn_workqueue_v8_helper_unit.py` — 6,278 bytes — SHA-256 `cccd198cdbde6d02c87d1d47c1dad15fb00d5475219fef9aea2b02097a7c3ee1` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/tools/unicorn_workqueue_v9_fullpath.py` — 20,113 bytes — SHA-256 `55b71c3bfc999fcf833cdc5ec751763df57717c6267f5b9abd2ac90737e97d3f` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/tools/unicorn_workqueue_v9_helper_unit.py` — 6,298 bytes — SHA-256 `11648ae209b5dc8747df42073dc1fc49a58b8d5b304870de0e03f9f34792b62d` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/tools/v8_3806_monitor.py` — 9,664 bytes — SHA-256 `884aea3236e52691d4437e028bc9f5925160443b4ba8a841f02ce835cf187d6b` — exists=yes; transfer=pending owner approval

### A.8 USB writer launchers — 9 files, 13,613 bytes

- `P/logs/run_write_usb_probe_workqueue_2026-12-27.ps1` — 1,506 bytes — SHA-256 `608f65e3601151670aa53100704a9e7d7e3e16b3a2ecd1e964c923a7a6100dc7` — exists=yes; transfer=pending owner approval
- `P/logs/run_write_usb_probe_workqueue_foreground_2026-12-27.ps1` — 1,515 bytes — SHA-256 `afa08780725f4421211ca6f608d609a287f1af5c5c6f7bc3490e70e0bb7e72e8` — exists=yes; transfer=pending owner approval
- `P/logs/run_write_usb_probe_workqueue_reverse_2026-12-27.ps1` — 1,506 bytes — SHA-256 `96e8084bc152240cadb94251ae5c5ad0bce1926a2868f8e78ae861493a937945` — exists=yes; transfer=pending owner approval
- `P/logs/run_write_usb_probe_workqueue_reverse_dual_2026-12-27.ps1` — 1,513 bytes — SHA-256 `538289603fd576e2781b095c503c9ae16683dcfc372d760e394212220c2435e6` — exists=yes; transfer=pending owner approval
- `P/logs/run_write_usb_probe_workqueue_robust_2026-12-27.ps1` — 1,517 bytes — SHA-256 `50cf957ca3c7774c68e9ac7f625d339504279036cf79a1d3ca71608ca3ce7184` — exists=yes; transfer=pending owner approval
- `P/logs/run_write_usb_probe_workqueue_sentinel_2026-12-27.ps1` — 1,522 bytes — SHA-256 `dbe99622921d6a91cacbec1c1983754f70ba3ab5fa96359cfb83389e30d64771` — exists=yes; transfer=pending owner approval
- `P/logs/run_write_usb_probe_workqueue_timeout_2026-12-27.ps1` — 1,512 bytes — SHA-256 `4c3dd817b2aa11c2086231f25b468c702e65d13c0330405743522a3bfcbb5588` — exists=yes; transfer=pending owner approval
- `P/logs/run_write_usb_probe_workqueue_v8_2026-12-28.ps1` — 1,507 bytes — SHA-256 `6460e4d47bef4fdeafae243b58724052fbdc266b3407c07cba0cfd02d8aacda9` — exists=yes; transfer=pending owner approval
- `P/logs/run_write_usb_probe_workqueue_v9_2026-12-28.ps1` — 1,515 bytes — SHA-256 `e0cdfb198f61dc1431e04100b48918c6e48bb48642479c94549fed14f5249fda` — exists=yes; transfer=pending owner approval

### A.9 Base and v1-v9 raw/USB images — 20 files, 178,257,920 bytes

- `P/experiments/fallback_shell_2026-12-25/poc/hfsplus_cve2012_2319_rop_nc_shell_compact.img` — 8,388,608 bytes — SHA-256 `6c4d99ddf1c6910360703871becfcdfcf5befb6c9c4974f37322d7a114eaefb9` — base raw — exists=yes; transfer=pending owner approval
- `P/experiments/fallback_shell_2026-12-25/poc/usb_hfsplus_cve2012_2319_rop_nc_shell_compact.img` — 9,437,184 bytes — SHA-256 `6178b241ee45fde8a25af69dbc02c3ba139ef50b1c84df654da863f12c2018b7` — base USB — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/poc/hfsplus_cve2012_2319_probe_workqueue_nc3806_3807_robust_nofallback_2026-12-27.raw.img` — 8,388,608 bytes — SHA-256 `9c8ad63578499cfb32a46d1da4fec5053875457afaabfa9b600c14ac11f2620f` — v2 raw — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/poc/hfsplus_cve2012_2319_probe_workqueue_nc3806_sysrq20_nofallback_2026-12-27.raw.img` — 8,388,608 bytes — SHA-256 `63b10ca5de6457db6f01e0a8b47b09342ab8df335d32d87baae3188757c656db` — v1 raw — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/poc/hfsplus_cve2012_2319_probe_workqueue_nc65200_3490_foreground_2026-12-27.raw.img` — 8,388,608 bytes — SHA-256 `afd71054e2709f11be64b91e821272231efb7016b3573c132b23d709d7ca88f6` — v4 raw — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/poc/hfsplus_cve2012_2319_probe_workqueue_nc65200_3490_sentinel_nofallback_2026-12-27.raw.img` — 8,388,608 bytes — SHA-256 `bf0ed535b369d8c6c71555e7620243e34b142d4371630c82953a87b238a4d6d7` — v3 raw — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/poc/hfsplus_cve2012_2319_probe_workqueue_reverse81_sysrq90_2026-12-27.raw.img` — 8,388,608 bytes — SHA-256 `9a366a4e043b51da73eb74a7b403dbf5b7594eef340b8b697afa207957e23629` — v6 raw — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/poc/hfsplus_cve2012_2319_probe_workqueue_reverse_dual81_8888_2026-12-27.raw.img` — 8,388,608 bytes — SHA-256 `8f97ff193f2f67bf7148ee58f1066d86d1436c98ceca575afd2f77006d499632` — v7 raw — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/poc/hfsplus_cve2012_2319_probe_workqueue_timeout_nc65200_sysrq60_2026-12-27.raw.img` — 8,388,608 bytes — SHA-256 `4fbfba18822f89122d4f680f8abd591ddc7cb1321c1ede1007bb2fc1487bec0e` — v5 raw — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/poc/hfsplus_cve2012_2319_probe_workqueue_v8_reverse81_listen3806_2026-12-28.raw.img` — 8,388,608 bytes — SHA-256 `67077435328ad91847a962ecb26e843c8f8ef1d4c65c072884c311097f309c88` — v8 raw — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/poc/hfsplus_cve2012_2319_probe_workqueue_v9_busybox_reverse81_8888_sysrq_2026-12-28.raw.img` — 8,388,608 bytes — SHA-256 `477f9dccecf526f0a0fe8a0eb42078fe0518aff7b118c01c3cdb8d8793458999` — v9 raw — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/poc/usb_hfsplus_cve2012_2319_probe_workqueue_nc3806_3807_robust_nofallback_2026-12-27.usb.img` — 9,437,184 bytes — SHA-256 `2fb9e4947195eba20e9f860d951c3c05b5b48f1de49bb897149ed8c2053c7ed6` — v2 USB — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/poc/usb_hfsplus_cve2012_2319_probe_workqueue_nc3806_sysrq20_nofallback_2026-12-27.usb.img` — 9,437,184 bytes — SHA-256 `8a316777508ad343f4cb05bce79e874da73bb5426869bb0d80397298799546cc` — v1 USB — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/poc/usb_hfsplus_cve2012_2319_probe_workqueue_nc65200_3490_foreground_2026-12-27.usb.img` — 9,437,184 bytes — SHA-256 `87f1a6f17ea732161aa6de66204f419980fbf94384b2987a1b6338b1f24a29be` — v4 USB — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/poc/usb_hfsplus_cve2012_2319_probe_workqueue_nc65200_3490_sentinel_nofallback_2026-12-27.usb.img` — 9,437,184 bytes — SHA-256 `c221381709a1eb59c963f8f85ff158b6a6126fab5fe74657c5c0d2b23a073a4f` — v3 USB — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/poc/usb_hfsplus_cve2012_2319_probe_workqueue_reverse81_sysrq90_2026-12-27.usb.img` — 9,437,184 bytes — SHA-256 `d5ce80c79860daff5025818a173c7bd7d4425efaebc8ce723c119bd322ae542d` — v6 USB — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/poc/usb_hfsplus_cve2012_2319_probe_workqueue_reverse_dual81_8888_2026-12-27.usb.img` — 9,437,184 bytes — SHA-256 `27315dc684e404b34964194c42395c9e52c03ce86ae8e5de6f4cfea311121854` — v7 USB — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/poc/usb_hfsplus_cve2012_2319_probe_workqueue_timeout_nc65200_sysrq60_2026-12-27.usb.img` — 9,437,184 bytes — SHA-256 `d4891a640a9f4b046b2fcad8275cdc3cd4feb3f167a0cc89e4f10d5225941eb0` — v5 USB — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/poc/usb_hfsplus_cve2012_2319_probe_workqueue_v8_reverse81_listen3806_2026-12-28.usb.img` — 9,437,184 bytes — SHA-256 `03af5960c105de8a82485ba70a6715984519099168ac572cdc6b05d961aed37e` — v8 USB — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/poc/usb_hfsplus_cve2012_2319_probe_workqueue_v9_busybox_reverse81_8888_sysrq_2026-12-28.usb.img` — 9,437,184 bytes — SHA-256 `2cbd7da4b4215816feeabe135ef1afa9430fe0302d50a4fbb64a4e0c8670c167` — v9 USB — exists=yes; transfer=pending owner approval

### A.10 Build metadata and stdout — 18 files, 67,299 bytes

- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/workqueue_build_meta.json` — 1,966 bytes — SHA-256 `20e8c9ad06374926912da4aad96e2fa84e10ff7a2ce90102cfbc352a0e3d4d85` — v1 build metadata — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/workqueue_build_stdout.txt` — 3,934 bytes — SHA-256 `0a5ab60a1b1f9a8bfc2a2d1ab0eb1cee60dfd64b293813131d0d88bb8ee3a121` — v1 build stdout — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/workqueue_foreground_build_meta.json` — 2,374 bytes — SHA-256 `e2454d629bdc06af548f93def9e3de910cdf083e8b6edd4fe10081a535f0340a` — v4 build metadata — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/workqueue_foreground_build_stdout.txt` — 4,750 bytes — SHA-256 `9644035e82be362d1a642f8034f45698d595745186beed7ba24e4d39b63eda5c` — v4 build stdout — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/workqueue_reverse_build_meta.json` — 2,505 bytes — SHA-256 `bdaeeea4cfd36f67a28b675a8ea983108d5d0c7a4ba89994b4c9533e9c4a69ab` — v6 build metadata — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/workqueue_reverse_build_stdout.txt` — 5,012 bytes — SHA-256 `87527417783cd00fa4a218e0b2a3d6f73d4a05d54f66de99d70c30d78dd6109e` — v6 build stdout — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/workqueue_reverse_dual_build_meta.json` — 2,706 bytes — SHA-256 `69a182860ebfdeabe148e3e3afffaae10ae4dcd6cec79e217047fd81d6f98ad7` — v7 build metadata — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/workqueue_reverse_dual_build_stdout.txt` — 5,414 bytes — SHA-256 `4640624c4d04fcbd5a218e31ae90b410b8c706d77fce15ace61eed24b816b7fb` — v7 build stdout — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/workqueue_robust_build_meta.json` — 2,227 bytes — SHA-256 `8f2cea1f28b8675395896e4018123ecef2425745f41110139608446ffb635459` — v2 build metadata — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/workqueue_robust_build_stdout.txt` — 4,456 bytes — SHA-256 `1ecec06aaddb7258234123c60c98e0def8d006bbc20eae6d018d01b96f21d2e8` — v2 build stdout — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/workqueue_sentinel_build_meta.json` — 2,474 bytes — SHA-256 `8ad652092be6d810a277d514f8559bc63267e0d4ebbee8f79598fafa8eae9fc9` — v3 build metadata — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/workqueue_sentinel_build_stdout.txt` — 4,950 bytes — SHA-256 `5e5bff7af1c4d752013d20c4330b9ee6d36996288889106daa87b2bda7db21cc` — v3 build stdout — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/workqueue_timeout_build_meta.json` — 2,406 bytes — SHA-256 `3da3a9da410d553f20ec17a53857465ff522464e900bce2cfba03a146561d1ac` — v5 build metadata — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/workqueue_timeout_build_stdout.txt` — 4,814 bytes — SHA-256 `8bd8bfdf31e01b8bc3ccf09c735af74ec0bace4c1dd4777f47273e2b71aeb230` — v5 build stdout — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/workqueue_v8_build_stdout.txt` — 5,766 bytes — SHA-256 `74631bd9d2c7e6d9ef166d90a77a813ca34a0fe9615bc58f0a8199b6f625244b` — v8 build stdout — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/workqueue_v8_reverse81_listen3806_build_meta.json` — 2,882 bytes — SHA-256 `4caeab052bca5247dff138cc320a5ffec5f776e8c379558cd788959832ca95c2` — v8 build metadata — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/workqueue_v9_build_stdout.txt` — 5,776 bytes — SHA-256 `3cf7724aec3ac042deb488a7f5767ee67c70b0e74ffb26ef920357259df60950` — v9 build stdout — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/workqueue_v9_busybox_reverse81_8888_sysrq_build_meta.json` — 2,887 bytes — SHA-256 `72b0b006323b5ecf644eeeefb61e3cef47f57fe0249b06e6c8ca2be47dd7243b` — v9 build metadata — exists=yes; transfer=pending owner approval

### A.11 USB write logs (sanitize before transfer) — 9 files, 14,943 bytes

- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/write_usb_log_workqueue.txt` — 1,661 bytes — SHA-256 `735c871efb6ee9bb0e579a5b6bf963cfd7e5c81cc762be025e2333ff91bf4029` — v1 USB write log (contains local account/serial; sanitize) — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/write_usb_log_workqueue_foreground.txt` — 1,657 bytes — SHA-256 `bd62c813a61ad954a3d94f9b67d200756d9a67627de7b933e4fc8fedc7392151` — v4 USB write log (contains local account/serial; sanitize) — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/write_usb_log_workqueue_reverse.txt` — 1,645 bytes — SHA-256 `5ef289850998f45f78a71ae07630687b650c604a7bf8df3c39cfcde98d9bdeb3` — v6 USB write log (contains local account/serial; sanitize) — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/write_usb_log_workqueue_reverse_dual.txt` — 1,649 bytes — SHA-256 `b8ba8c68d1c8feb404a31ddbe317db7494df8d8830a1986a28a14f483cdec353` — v7 USB write log (contains local account/serial; sanitize) — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/write_usb_log_workqueue_robust.txt` — 1,669 bytes — SHA-256 `6631f51a50ac80f2506d3e7e8ff9c05c5c8b71f2c3c9b720edb3e46d54036ed5` — v2 USB write log (contains local account/serial; sanitize) — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/write_usb_log_workqueue_sentinel.txt` — 1,675 bytes — SHA-256 `f1eba9aecf0e1222110745406d720ce1104405bdb070ca65632837ecffe28c06` — v3 USB write log (contains local account/serial; sanitize) — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/write_usb_log_workqueue_timeout.txt` — 1,657 bytes — SHA-256 `8c780051c36dc1c7d3dd8186f5f5e8dd6c13972c657dce78b7b3d150529bbba7` — v5 USB write log (contains local account/serial; sanitize) — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/write_usb_log_workqueue_v8.txt` — 1,657 bytes — SHA-256 `e8a850901306ba1cef936783c32a8a4ba7939263b9a8866509ca0ebc619049fa` — v8 USB write log (contains local account/serial; sanitize) — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/write_usb_log_workqueue_v9.txt` — 1,673 bytes — SHA-256 `5520f73690fd12f35d2cd10c5ed7eebb5bc2d3a1738efc60f4802620f4705592` — v9 USB write log (contains local account/serial; sanitize) — exists=yes; transfer=pending owner approval

### A.12 Monitor logs and states — 26 files, 14,258 bytes

- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/monitor_wq2_3806.log` — 449 bytes — SHA-256 `99e0ab8cd2a0e20fddc7fac325eb51f1a85a244067e6e58989725c0491459c78` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/monitor_wq2_3806_state.json` — 663 bytes — SHA-256 `e8a1b645ecd842820ee9781d00e6528de4c4e73cbe73f89e678dd4d56142af60` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/monitor_wq2_3807.log` — 449 bytes — SHA-256 `cf17e11eb529a221662b1c36680d1c0dfe345df14951981a7d243a87c5edb9ec` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/monitor_wq2_3807_state.json` — 663 bytes — SHA-256 `10b5edfd0ff9dd6d5e168010d1cfcabfc1db78db118b07c4b9ceb99f700584b3` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/monitor_wq3_3490.log` — 470 bytes — SHA-256 `f1e9204e8ea1957a1543c8f028df26f7c69916edb6f871f816ab99414919b0e1` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/monitor_wq3_3490_state.json` — 693 bytes — SHA-256 `43463b503f4b1052416ee6a33867398ac93298106a172744a0f7c7ae073d6c50` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/monitor_wq3_65200.log` — 374 bytes — SHA-256 `bc2a5ac28fdc2b26ca1cb4e98a555627d1b137933ffaa9a740e2282585af35e8` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/monitor_wq3_65200_state.json` — 693 bytes — SHA-256 `d947238a73ba4a613fc7fefc3cbc72551d21239bd014ac62397116586fda4e20` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/monitor_wq4_3490.log` — 379 bytes — SHA-256 `a372a43d081eb7d4a6ad6ed94511c9e9afa6649cdbbacc4a908e34d66c78d332` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/monitor_wq4_3490_state.json` — 708 bytes — SHA-256 `1a40f41350f3b2b1360c8a8b11bc2eba6ddb95ceabba6e004b54be92ce7631cd` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/monitor_wq4_65200.log` — 577 bytes — SHA-256 `05f58a64e7766ad31b716a0af1d98a66be7702f0c184fdf276ce685bb34f0ae5` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/monitor_wq4_65200_state.json` — 709 bytes — SHA-256 `1ce23bf3b7dca268e0c030922b6f72c2cd13ba1d92c4355afb7232c175fbd0db` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/monitor_wq4b_3490.log` — 429 bytes — SHA-256 `6cb078b601a4537561c329c33eb525839ef9ba3b58b432dd8684957d182aa6b7` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/monitor_wq4b_3490_state.json` — 708 bytes — SHA-256 `d1b6c18be98e31f3fa47d492e0f0e7a05ae4aa8ceba09219eaf0a06aa52a0a14` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/monitor_wq4b_65200.log` — 529 bytes — SHA-256 `546f3efc251e414a7bd5469cee27e6db5dcdb41fb62900f88d0cacc9246b7bb5` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/monitor_wq4b_65200_state.json` — 708 bytes — SHA-256 `bbba1efef511b2ff11d3a1f508c36f96a7b508b2111bec5029a673266fe34ef5` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/monitor_wq5_65200.log` — 390 bytes — SHA-256 `353cab71ef631b9b0420d0d3128cf9c4a7a31e6e19112beeeb86ad7748a828c1` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/monitor_wq5_65200_state.json` — 716 bytes — SHA-256 `f2343b2b3baa988ccb0c69dcf7b28c84ffb6b665e53a7ba27460990e28737c32` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/monitor_wq5b_65200.log` — 390 bytes — SHA-256 `69cab94b4568299210e7c900c5771e8df8ad05e928bd51dc74681eb4b6cbbf90` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/monitor_wq5b_65200_state.json` — 716 bytes — SHA-256 `014138342a83b2dfc74eff2e81988758a10a3b71efbbf33b925a7021cf7c5222` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/monitor_wq5c_65200.log` — 390 bytes — SHA-256 `7f74d7be9318838072f3cf08132400cc212cedf2caf4ffd489c409f3fce2b65b` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/monitor_wq5c_65200_state.json` — 717 bytes — SHA-256 `0c68705db56876b0276f5a6a7ba3e1d966b0afcb58305dbb26c472c5466ffcba` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/monitor_wq_run1.log` — 481 bytes — SHA-256 `2c798d46c67929cf09b8261265eae8e153581c21a9ef78e8651e2a48f364a04f` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/monitor_wq_run1_state.json` — 705 bytes — SHA-256 `97c092d649501f7bb6037b3e2841ed6861b03df60c89ffb3a86f82f0cc6d9abc` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/v8_3806_monitor.log` — 284 bytes — SHA-256 `f4a924a4e558cbd46eff35e1d4a0e1c8830f9be6706f7e4abe15c478eccdbfd1` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/v8_3806_monitor_state.json` — 268 bytes — SHA-256 `2e6f61655a927a79502ba8e21839779504d735d3cdc5434904f6c1f62207f66d` — exists=yes; transfer=pending owner approval

### A.13 Reverse-listener logs and states — 12 files, 3,869 bytes

- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/reverse_rev1.log` — 112 bytes — SHA-256 `52d0aa166b01f5220c9f2d2e9a03ed9d23a5b5d3032146b10147e259d20773d4` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/reverse_rev1_state.json` — 526 bytes — SHA-256 `7cd5e26b9b01d8eec517780d7e811fe9c7abe45f229bb84bdf89b1a22f91c94b` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/reverse_rev81b.log` — 114 bytes — SHA-256 `61cc8d59d76453ebe920797f2e5a4ca0063433ed121436e4a125ee8536e2309d` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/reverse_rev81b_state.json` — 530 bytes — SHA-256 `3b98309f6889c6da05550589c066aba490f65efa52a7ce835b24cade4edc61ad` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/reverse_rev81v8b.log` — 108 bytes — SHA-256 `a6fa013068e2809800ad773f5c828dae15f3087682c1be39f63e70d7109470b7` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/reverse_rev81v8b_state.json` — 526 bytes — SHA-256 `b7266b4498e5b408205fe8033eec2dd4c2f107586fcc46146f222b797f6b326e` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/reverse_rev81v9.log` — 107 bytes — SHA-256 `25e0d7bd8e38f2e11800664dfe2c8f673fe9e4bf454790d4c31c2dc138256651` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/reverse_rev81v9_state.json` — 524 bytes — SHA-256 `8d6ebfa6ca45517cf549e0254af16163b0b51f03a284800c3657c6543d0a43f8` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/reverse_rev8888.log` — 149 bytes — SHA-256 `a4efa0cb1a224da02892d44f7cc8a36ed93ce74fee7bec2b61d1a24e5fc94b2e` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/reverse_rev8888_state.json` — 534 bytes — SHA-256 `8406795bca539d8675bf961010537c4eb1cdf5554d4bb9663c075e89640516c4` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/reverse_rev8888v9.log` — 110 bytes — SHA-256 `acd2e5fb19e322d27c9a87a02af868a25e237d5e08a950104c20fbe0ae7b27e2` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/reverse_rev8888v9_state.json` — 529 bytes — SHA-256 `55561a31f61460a88b28bccda9f58f0ef169d74a0d36860bbfa62f8ad8081f24` — exists=yes; transfer=pending owner approval

### A.14 Unicorn validator outputs — 21 files, 30,708 bytes

- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/unicorn_workqueue_call_unit.txt` — 524 bytes — SHA-256 `d3755890e91fada053eacb27b7ced93610f97cdda88e26bc519ed310465a50d5` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/unicorn_workqueue_foreground_fullpath.txt` — 2,197 bytes — SHA-256 `f6c32864ba5ae382bd681d336fbdd15b2b8aac3eb333bbc738b4511e43617d0b` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/unicorn_workqueue_foreground_helper_unit.txt` — 769 bytes — SHA-256 `4c8f209fe0da557f7698d46b9d63c57e5d686d7c54e379934a230dd5e52381de` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/unicorn_workqueue_fullpath.txt` — 2,227 bytes — SHA-256 `a31b72c5a6766d38fb9fab80ce30eb778ad96e63a7285aa275a7faab612bfc9e` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/unicorn_workqueue_helper_unit.txt` — 799 bytes — SHA-256 `35ed8512b5fc8d6f3607f218e52fb292771f9d1f7d792e594e4ecf23bcd27831` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/unicorn_workqueue_reverse_dual_fullpath.txt` — 2,234 bytes — SHA-256 `7e1613900e6ac37d35462e4d2792ce4546bf36d5e0a1facb821373bde7228155` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/unicorn_workqueue_reverse_dual_helper_unit.txt` — 806 bytes — SHA-256 `5a48e371cc536c69855cb729233f3238e5ac8816a7bac908ae9be576a26a9f60` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/unicorn_workqueue_reverse_fullpath.txt` — 2,231 bytes — SHA-256 `fff57cf41c984e47a5aa98d3384ed190fdb0cea7214f2645775c9bce0815226f` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/unicorn_workqueue_reverse_helper_unit.txt` — 803 bytes — SHA-256 `54695292db553d526aefef469b72572b90c127d8576e8256fc59ac367a3fc296` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/unicorn_workqueue_robust_fullpath.txt` — 2,210 bytes — SHA-256 `3623854c3f227949c4def59fc35199ffce7e20649b8ce3a82d687cc4d156446b` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/unicorn_workqueue_robust_helper_unit.txt` — 782 bytes — SHA-256 `a1be8e71522af957071a8d751313de1e89e427de3a8f3fe5f5ab5ddac5f1a4ff` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/unicorn_workqueue_sentinel_fullpath.txt` — 2,228 bytes — SHA-256 `67538d1cc1396a65969754b089b6e80ad45d0b1913ff1050ded8be730f90a985` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/unicorn_workqueue_sentinel_helper_unit.txt` — 800 bytes — SHA-256 `ae283b2e1f1a6f00695802cb9e422967172d2526bc68b7c113a97f39fb02eddb` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/unicorn_workqueue_timeout_fullpath.txt` — 2,217 bytes — SHA-256 `a8bfaef2fb17f696b1880d8109a45e39bfd503972ac4038f892956f80b5c6678` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/unicorn_workqueue_timeout_helper_unit.txt` — 789 bytes — SHA-256 `794a6c5e73e5286f50ab63031da8ae32d67618631cba734ecddb9f1b225aa86d` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/unicorn_workqueue_v11_fullpath.txt` — 2,234 bytes — SHA-256 `65e70540b5b2c419ae30c206b2a4a17dc0c67fece8a382ecaef4d266f34e9e82` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/unicorn_workqueue_v11_helper_unit.txt` — 806 bytes — SHA-256 `cbf2cc37b99af534307c0db9b11a420787099a795c31bc4f45d0c76953b0c80e` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/unicorn_workqueue_v8_fullpath.txt` — 2,221 bytes — SHA-256 `7ea8facc80c2046eda3f647469d9d7902880f196c1bfa3deaed812d32648dd31` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/unicorn_workqueue_v8_helper_unit.txt` — 793 bytes — SHA-256 `989955036c0692023c30c0a36ebc6e928a9296ff58b80dfe607f4867e0603b64` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/unicorn_workqueue_v9_fullpath.txt` — 2,233 bytes — SHA-256 `bcbded8065ae38b006fd42f760456b9fb0b09581aa00b41b1c809cf2f1a955fe` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/unicorn_workqueue_v9_helper_unit.txt` — 805 bytes — SHA-256 `db0febea83c324f98a56e6d295efa10b727d2ee72ed8747c41a3a8512b2d583c` — exists=yes; transfer=pending owner approval

### A.15 Chroot test outputs — 10 files, 14,998 bytes

- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/foreground_final_chroot_test.txt` — 3,184 bytes — SHA-256 `d647bf50957f3b5db0403d27a40be200e099e72400bd5078e305922071a9b5e4` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/nodevnull_chroot_test.txt` — 3,110 bytes — SHA-256 `7da2d0ca9082635a2e04ca69e19dd4718f403ab090fe5ba0699deb17f1892acd` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/reverse_dual_nodevnull_test.txt` — 924 bytes — SHA-256 `814dd9bd2cbdd4fc16fca3c74376cff5c1fa13a2b25ecdb0b59a50f85c33eba8` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/reverse_nodevnull_test.txt` — 682 bytes — SHA-256 `f84da3155d8ea7c452c102194b162cc19a4d15c1c79625238ecda8db91134a3d` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/robust_script_chroot_test.txt` — 1,256 bytes — SHA-256 `463c159526799a80bdf2c615cb29ed78a3177ae83a7f58eeec787fc61cd3da0a` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/sentinel_script_chroot_test.txt` — 1,480 bytes — SHA-256 `a7bcdb4e39e3b374a1e411e5e813f44b589c79b0485bafb5c71e4a55bac89e85` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/timeout_probe_nodevnull_test.txt` — 1,488 bytes — SHA-256 `f0b5e2e272df2843809d4f142d43d978498ea5010565f64dc9bdfa8cc7007a2d` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/v4_marker_nodevnull_test.txt` — 1,410 bytes — SHA-256 `ca905da4abe0731ec299278d5afa0f103fe39f57b4b8294cb34d81a04362e018` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/v8_nodevnull_test.txt` — 710 bytes — SHA-256 `aaaaaa5a0e10b7cd3bb89e079f828953cd945ab0e994066534586a11152d1375` — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/v9_nodevnull_test.txt` — 754 bytes — SHA-256 `c6c5b77fa42c476745b37039e4515a5c806432d2c1e85770136da8c8f76f6a25` — exists=yes; transfer=pending owner approval

### A.16 Field network and white-screen extras — 4 files, 1,097,962 bytes

- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/hu_white_screen_HBMost_Signal6_2026-12-27.png` — 840,567 bytes — SHA-256 `4dd1626d67309e5b8d015cfb1df43f351679ae104e141f55bf2616c0a105645f` — HBMost Signal 6 white-screen capture, 2026-12-27 — exists=yes; transfer=pending owner approval
- `P/experiments/umh_bypass_sshd_2026-12-27/evidence/pfirewall_private_copy.log` — 256,895 bytes — SHA-256 `77b3148c4906c2ac7a6df3e54028ffa67ca1e5aab803cb1b6362a69ef9460fb5` — exists=yes; transfer=pending owner approval
- `P/logs/keep_ethernet_private.log` — 138 bytes — SHA-256 `52adef0ea49c8b19ac514b9b54d3ec721554b434f2d1929eca5dac0f9a4e23b3` — exists=yes; transfer=pending owner approval
- `P/logs/set_ethernet_private.log` — 362 bytes — SHA-256 `c623578d86c1dbd7817c2658c06eb75cd03b04c68cb7702da5ced1235a07c3e3` — exists=yes; transfer=pending owner approval


## Appendix B — 130.008.003 firmware container identities (file lists and hashes)

All paths below are under `F/analysis/firmware/psdzdata_4_02_13/extracted/`. The SWFL files are under `outer_members/PSdZ/data_swi/psdzdata/swe/swfl/`; the CAFD is under `outer_members/PSdZ/data_swi/psdzdata/swe/cafd/`. Every SWFL `.bsw` file for this set is a 0-byte placeholder and is not listed. Actual proprietary containers and the raw NCD are **pending owner approval**; this appendix supplies the file list and live SHA-256 values.
### B.1 Installation filesystems

- EVFS 130.008.003: flat extraction, 1,821 files, 81,244,202 bytes; `inventory.json` — 1,661,441 bytes — SHA-256 `ffa9ffd43d8ddf1c582e6dc117f6bf986ac04492824ff39b2effb51c4128b507` — exists=yes; transfer=pending owner approval
- AppFS 130.008.003: flat extraction, 2,058 files, 245,144,345 bytes; `inventory.json` — 1,436,045 bytes — SHA-256 `21ef209ee064b26db6610c7ca5768b08755f6d95957000215b53c304903a165c` — exists=yes; transfer=pending owner approval
- `fw-field-mode-v4` (`appfs_130_008_003_flat/regular_files/file_00947.bin`): 5,358 bytes — SHA-256 `346bbcef365594df9fb929d9e2b01b409e3199edc1c9f8126952c8bd495f1051` — exists=yes; transfer=pending owner approval

### B.2 SWFL containers (18 sets; `.bin` and `.xml`)

All `.bsw` files for this set are 0-byte placeholders. Paths: `F/analysis/firmware/psdzdata_4_02_13/extracted/outer_members/PSdZ/data_swi/psdzdata/swe/swfl/`. All files exist; transfer pending owner approval.

| SWFL ID | SW version | BIN bytes | BIN SHA-256 | XML bytes | XML SHA-256 |
|---|---|---:|---|---:|---|
| 245C | 130_008_001 | 395,628 | `fae7a2d0eb24bd2c67b11b99bca19a8bfdc6cfcabf793b38d7959e36087e15ee` | 5,179 | `48fecdaf023cb826a081e0e8c1937d3ecf363dcecfe90117bde499129c3993c4` |
| 245D | 130_008_001 | 113,530 | `a0116af63eab455429122910f9a7619af65c8669dfd84e0eb54b58b46a58528a` | 3,212 | `debcf591c1ecc3c00f7fc4db407262661e4529ebbba583dcb12a747a780e1b63` |
| 245E | 130_008_001 | 262,144 | `84544007182ca7507e0c24d7e099fb0793663c348d8239ef0bb1c8ab51a3d881` | 3,218 | `fd08c2f05f53e4690487c07de28516c9694697ffce2ca8162913e4dfa676d94f` |
| 245B | 130_008_001 | 4,557 | `5b69baf7e093aabc800eff07e31c39b6584f6e598f91f2cfe858a4170c11c67c` | 3,839 | `5a43e7a2e96511e1eee70683b33b2f82378b636f731d380dbd514a681d9e0f3f` |
| 245F | 130_008_001 | 196,608 | `4da88e3b92977ebf98392bdeb1da4439e328f077395c70a79760a9bf4c1cad8a` | 4,807 | `a286647b3fee07635618c74e73176b8b155e827334f1d637e65f481e11af0099` |
| 2460 | 130_008_001 | 786,432 | `3b6a04d30c079d7f8fd015b2641721c14b7833141a535caeda4845c6211a6299` | 10,868 | `b6c94e3b8eb5d59b21de58d6ef6b6195bca8968024f0589e4ed064b37eb2e915` |
| 2461 | 130_008_001 | 196,608 | `a18955a80b95665139beaddc023a4b29961cf0c768ed8c59b44dc4323de2494e` | 4,807 | `86bc277402f55e3a32afdb33973a4122849846810bbbea55779c90a71967183a` |
| 2462 | 130_008_001 | 655,360 | `32d0c7c104377007494ea708ae0cd36fc8449dbd8135ab906a21db3d2aa265cd` | 9,519 | `2cb9bc8177bcfc12ac595ed91684f338d38d0b783d3e75074f24d0ea330a9a47` |
| 2250 | 130_008_001 | 327,680 | `ff804b88b5e135e900bee8c5604c4a780e901704bc321cb4efb293d45159fc2a` | 6,153 | `35ed8dc3751ffa36509842a27e70d3c2ee98e06151b808e7cce2e9026d50f15a` |
| 2251 | 130_008_001 | 65,536 | `f10916ef1ea0e3f6cae45412effa3187c15fe04137964751a7749e8591ea4cce` | 3,461 | `b2e16a6b2afede1105869b0bea1b4943216783544877a601d7907b8e4d9453d6` |
| 22C4 | 130_008_001 | 974,562,188 | `b054b8b6326403ae86ff703376eef02ca146b020a096b4e737c30a4f1e6a894b` | 9,832 | `e223ebbaf6ce5d414bfe731ab036a9e73dcc116dcc7c75887fc3fb51c6a493d6` |
| 246D | 130_008_003 | 4,370,828 | `28751febbda6a5d9859399207b198525db66509fa655c2309ad39ccd888b0d02` | 3,621 | `acda6f46b8fb8f89098078497be0e82a3c2d4306d8b7fae7f8564a521d62a1e3` |
| 2465 | 130_008_003 | 30,239,716 | `d7e1df20af05766f7ef8f701483cfd73e35e0d6a63b0320376a4e4d7b325096a` | 4,332 | `42c4816e7f13b4163943dc6d64daa9baf0c98285c43f8924d62fe67a8d2a5f2b` |
| 2466 | 130_008_003 | 90,898,674 | `18cdf1bbffcae38ddaa0ac89f52e85ffd2e2f2d35346965bf647aabc078c287b` | 4,353 | `59a8770b83e3424fb453fb39053e598d1813eb2fffd42e8dbba198c693ecf9a5` |
| 225D | 130_008_003 | 28,111,391 | `a3254152da7deb8305718170f293d71c1b9e967180af1f6cfdde5c8244d4a97c` | 3,646 | `cdb845fdfa0e3e002c9fa447d6dfa5470cf4673504f79f9ef8ed371a2e5187ef` |
| 225F | 130_008_003 | 308,147,436 | `64847fb091bb58290c2972b42574a8620233bd5eb4fc8c90d54d2045d9f36377` | 3,604 | `085c07f285c5748acd3079d68d80ce8fc91be424a10d0d810d45b1f8150d75b2` |
| 2467 | 130_008_003 | 3,047,635 | `36ba90cd2378c1b664de26255a8ce678b33c8e1d2bd9a2db8bbe21087e60d32b` | 3,623 | `07a6c7537c4ac6838b9c55234cec47f57ada8fe110249d1f0bf8ba8e979988f1` |
| 2469 | 130_008_003 | 1,011,167 | `c0dd3500c13305fb606cdb113707b925ead5fd3fc6c8e2406d67e7e715a8ca26` | 3,629 | `60d0af28bed78d06a03fb87cf7f3b41313d3eff3e1ae05cc011500c8fe8930a2` |

CAFD container `cafd_00000ded.caf.003_015_028` — 130,681 bytes — SHA-256 `20b0f3f9a01201e952b4f0fc0eaa3aff57b7dbc6d0d430f37b13147bed2fbd98` — exists=yes; transfer=pending owner approval. Static CAFD identity: 00000DED/003.015.028.

E-Sys NCD read of this car (2026-12-05): 2,590 bytes, SHA-256 `32ec78e628e4c6dfe578204828b0391b7a12aed6be4812c6326df1d4288de8c4`; TRACE/HUTR at 0x30040B = `0x00` (plain field). Raw NCD withheld pending owner approval and identifier review.
