# Tony bundle status, script reproduction and root-helper/shell answer (2026-12-29)

Date: 2026-12-29 03:30 CET (02:30 UTC)
Status: approval reported by the project lead; **no bundle bytes received**;
v1-v9 reproduction harness added, original builders still pending.
Private repository only. No public post.

## 1. Approval and transfer status

- The project lead stated on 2026-12-29 at about 03:05 CET that Tony's
  approval for everything had been obtained, and asked for every piece of
  information to be pushed to the private GitHub repo.
- That approval is recorded, but it did not transfer any files to this Mac.
  The last local receipt remains the follow-up Markdown answers file
  (`ANSWERS-REMAINING-TONY-2026-12-29.md`, SHA-256 `db85773d...ac6f0e`,
  88,063 bytes, downloaded 02:36 CET).
- Searches after that timestamp found:
  - `Downloads` contains only the four Markdown files from this project
    (questions, asks and two answer documents), latest at 02:36 CET.
  - No file with the known artifact sizes exists anywhere under the home
    directory: no 8,388,608-byte HFS+ image, no 9,437,184-byte USB image,
    no 6,943,127-byte `vmlinux.elf`, no `build_hfsplus*` or
    `build_workqueue*` script, no `hfsplus_base.img`.
  - The only 94,904-byte `hfsplus.ko` on the Mac is our extracted 26 AFS
    module (`f5eab534...ad71`); the 08 installed `file_00486.bin`
    (`0d74d67f...`) is not here.
  - No transfer link, archive or download directory was supplied.
- Tony's manifest therefore remains **213 files, 196,059,720 bytes, all
  `transfer=pending owner approval`** in the archived answer text.
- Still missing besides the bundle: the corrected 72-ID answers file
  (expected SHA-256 `8ca8d376c5e710a8e97ea5bd691e2076e4b2ab901182c77415243864dfcffdb8`,
  with fixed HF-01 and NCD addendum) and the raw 08 NCD.

## 2. Why the original Python scripts cannot be output yet

The answer texts contain filenames, sizes and SHA-256 values, not source
code. Specifically:

- They list nine `build_workqueue_*.py` builders (v1-v9), five
  `build_hfsplus_rop*.py` builders, `build_fallback.py`, wrappers and
  35 validator/test scripts, but none of those files is present.
- Full payload commands are printed only for v3, v4, v5, v7 and v8. The
  exact full command is omitted for v1, v2, v6 (the answer itself uses
  `exec ...`) and v9.
- The base raw/USB images (`6c4d99dd...efb9` / `6178b241...18b7`) are
  hash-guarded builder inputs and are not here.
- The full stage-1/pivot and struct-layout note
  (`INFORME_ROP_HFS_CVE2012_2319_ROOT_SSHD_2026-12-24.md`,
  `5558065a...ec4b4b`) and the 08 `vmlinux.elf` and `main_kernel.config`
  are not here. The transferred follow-up gives only the stage-2 ROP
  summary (22 words) and fixed 08 addresses.
- SHA-256 hashes cannot be inverted into source or image bytes. Generating
  new scripts and calling them "Tony's" would be fabrication.

## 3. Root-helper execution and shell answer

- **Root-helper execution:** hardware-proven only on Tony's 08 car in v3
  and v5, through a foreground SysRq marker that required the helper to run
  `/bin/sleep` and write the root-only `/proc/sysrq-trigger`. v6's restart
  is consistent with the same marker but is inferred. It was never a
  shell: no listener, SSH, interactive shell, `uid=0` capture or transcript
  exists in the record.
- **Can we replicate it now?** No. The 08 chain requires the un-transferred
  `vmlinux.elf`, reference `hfsplus.ko`, base raw/USB pair, builders and
  validators, plus the 08 hardware or a bench. Our 26 module has the same
  `.text`, but 26 kernel addresses and the full stage-1 chain are not
  derived. The 26 car is not a restorable bench and must not be used for a
  first write test.
- **Can we get a shell?** Not from any existing v1-v9 version; none ever
  yielded one. A new delivery design or R2-pure (debug switch `04 86`,
  `authorized_keys`, sshd) still has to be built and bench-tested after a
  proven root helper. No such package exists to replicate.
- When the bundle arrives, the first feasible replication is the original
  v3/v5 helper proof in the supplied Unicorn/chroot validators, then on a
  bench; the 26 HFS+ port requires its own kernel/ZV work.

## 4. What was added now

- [repro/tony_hfsplus](../repro/tony_hfsplus/README.md): a tested
  reproduction harness built from the transferred information:
  - ordered v1-v9 catalog with exact payloads where printed and explicit
    gap markers where not;
  - 213-file manifest parser and bundle verifier;
  - per-version preflight listing every missing required artifact;
  - raw/USB structural verifier (MBR `0xaf` at LBA 2048, HFS+ header, raw
    embedded at `0x100000`, SHA-256);
  - reverse-listener/forward-poll field monitor whose only success exit is
    a connected shell with `uid=0(root)`;
  - 15 passing stdlib tests.
- The harness does **not** contain or reconstruct the original builders. It
  is the executable intake/test layer that becomes fully usable once the
  213 files are present.

## 5. Manifest anomaly: v11 validators

Appendix A lists four v11 files:

- `tools/unicorn_workqueue_v11_fullpath.py`
- `tools/unicorn_workqueue_v11_helper_unit.py`
- `evidence/unicorn_workqueue_v11_fullpath.txt`
- `evidence/unicorn_workqueue_v11_helper_unit.txt`

There is **no v10 or v11 builder, image, raw/USB pair, build metadata or
field result** in Appendix A, and neither answer text mentions v11. This
suggests at least one further offline build exists beyond v9. Request its
source, images and field results from Tony before treating v9 as final.

## 6. Next steps

1. Obtain the approved 213-file bundle and corrected 72-ID file, either as
   a local folder/archive or a transfer link. Put it in a local drop
   directory; no files are currently here.
2. Ask Tony for the v10/v11 builder, images and field result if they exist.
3. Run `verify-bundle` and `preflight`; require all 213 originals OK.
4. Only then review/commit the sanitized or approved originals privately,
   run the supplied Unicorn/chroot validators and attempt the v3/v5
   root-helper replication on a restorable 08/bench.
5. Do not claim a shell until a new delivery/R2 build is bench-validated
   and a real `uid=0` shell transcript is captured.

No public post was made.
