# Native CarPlay bundle scripts (Apache-2.0, reference)

These four shell scripts come from the third-party EntryNav1 native-CarPlay
deployment bundle for the 130.026.001 ARMv7 daemon. They carry an explicit
`SPDX-License-Identifier: Apache-2.0` header, so they are reproduced here
unmodified under the Apache License 2.0 (full text in
[../third_party/Apache-2.0.txt](../third_party/Apache-2.0.txt)). No copyright
holder is named in the files.

- `install.sh` - offline installer for the bundle layout
- `preflight-check.sh` - read-only pre-checks
- `uninstall.sh` - rollback / uninstall
- `carplay-start.sh` - daemon launcher

The rest of that bundle is **not** included here: the `entrynav_carplayd_entrynav`
and `libEntryNavCarPlay.so` binaries, `EntryNavCarPlay.manifest`, `CarPlay.xml`,
systemd units, `ceconn-custom.conf.tmpl` and the install READMEs have no
explicit license header in the copy examined, so their redistribution terms
were not verified. Do not expect `install.sh` to work without your own copy of
the complete bundle.

These scripts target `/aufs/kisu/entrynav_carplay` and a package layout that
the 130.026.001 test car does not provide for writes: `/aufs/kisu` is
read-only on that unit. The working test-car route stages the files under
`/tmp/carplay130-sw`; see [../docs/REPRODUCE.md](../docs/REPRODUCE.md). The
bundle scripts are included as reference for the daemon's expected layout and
install/rollback steps, not as the recommended route for the 26er car.
