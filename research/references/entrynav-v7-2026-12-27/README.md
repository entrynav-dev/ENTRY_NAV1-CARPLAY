# EntryNav v7 source reports (2026-12-27)

These two Spanish documents were supplied by the project lead on 2026-12-28.
They are the field reports from the external EntryNav root/SSH work that
reached the workqueue probe v1-v7 and the CarPlay decision. They are kept
verbatim; do not edit them in place.

| File | SHA-256 |
| --- | --- |
| `PLAN_CARPLAY_ENTRYNAV1_2026-12-27.md` | `9ebe6b48ab01e8a531740b0f8bdc8a9ae584b76ea6f5a936a2b96e2a88584d73` |
| `INFORME_LOGROS_Y_SONDA_WORKQUEUE_2026-12-27.md` | `7075c0d8d237c31d62a6500f0d9ebea917d5cd7c5974ffe595ae7faef22d26eb` |
| `FIELD-CLARIFICATION-2026-12-28.md` | `c711a7027e55306945bf5a65f5c0e8fabd3d44998ba6bccd48390da87333d280` |
| `FIELD-CLARIFICATION-2026-12-28-MASTER-REPORT.md` | `a532365c1ab8dbec3ddfb64e70677b6e84e0c6f361aaa7551eaa368066d43e21` |
| `FIELD-CLARIFICATION-2026-12-28-USB-ITERATIONS.md` | `7ef1a4782052d4de4f985921e66211c91007f1197b1fffdd5ba6eb6af0977b72` |
| `FIELD-CLARIFICATION-2026-12-28-TRIGGER-TIMING.md` | `0f2264e5d0bec16666677f12abd06fa8f69c191e4e09225dfaf3622623de4cbd` |
| `FIELD-ANSWER-2026-12-28-WHITE-SCREEN-AND-HU-STATUS.md` | `a03a7489591269c13c5057d05ab3d49e82e01f6bb4c8f5b54121ac5ac78a9d7c` |

`FIELD-CLARIFICATION-2026-12-28.md` records the project lead's 2026-12-28
clarification that the v7 white-screen HU was restarted manually by holding
the button for 30 seconds. The two original reports stay verbatim.

`FIELD-CLARIFICATION-2026-12-28-MASTER-REPORT.md` records that the project
lead does not know a separate master report and considers the supplied
material complete.

`FIELD-CLARIFICATION-2026-12-28-USB-ITERATIONS.md` records that the stick was
changed, reverted and reinserted about 20 times overall, often with a HU
restart and without a usable shell. The itemized reports cover only v1-v7.

`FIELD-CLARIFICATION-2026-12-28-TRIGGER-TIMING.md` records that restart
behaviour varied from about 8 s to about 45 s or no restart, and that the
stick sometimes had to be pulled during the restart.

`FIELD-ANSWER-2026-12-28-WHITE-SCREEN-AND-HU-STATUS.md` records the field
answer on the HBMost.service and msr-whitescreen chain, the harmanmost
SIGABRT in timerServer, the HU connection timeline, the Windows Public
profile that silently ignored ports 81/8888, and the v7 echo b loop risk.

The INFORME covers v1-v4. Its update note cites
`INFORME_MAESTRO_ENTRYNAV_ROOT_SSH_CARPLAY_2026-12-27.md` for v5-v7, the
field firewall, the Windows Public profile, the HBMost/MSR crash, the final
state and the v8/R2 plan. The project lead does not know a separate master
report (field clarification 2026-12-28); v5-v7 details beyond the update note
are not in this archive.

Neither source file contains the root password, a private key or a token.
The INFORME says the root credential was verified against the real
`/etc/shadow` of EVFS 130.008.003 and was passed to test tools through an
environment variable; the value is not reproduced.

Analysis: [../../reports/ENTRYNAV-V7-ROOT-SSH-CARPLAY-2026-12-27.md](../../reports/ENTRYNAV-V7-ROOT-SSH-CARPLAY-2026-12-27.md).
