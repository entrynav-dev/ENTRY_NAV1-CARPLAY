# Field answer: WHITE SCREEN, HU status and Windows Public profile (2026-12-28)

Source: field answer received from the project lead on 2026-12-28. The
original author is not named in the supplied text.

## What the WHITE SCREEN was

- The screen is neither an indicator of an exploit nor proof of root access.
- Execution flow: HBMost.service -> OnFailure=msr-fake-action@HBMost.service
  -> msr-lobby.sh -> msr-whitescreen.sh HBMost.service 60 -> dlt-whitescreen.
- harmanmost was running as the hbcom user and terminated with Signal 6
  (SIGABRT) in the timerServer thread. HBMost.service has WatchdogSec=180 and
  HB_ENABLE_ABORT_ON_WATCHDOG_ERROR=1, so both a watchdog failure and an
  internal abort are consistent with the observation.
- The root cause of the SIGABRT remains unknown, as does a possible
  connection to the USB device or the media state. There is no dmesg log or
  core dump from the HU.
- msr-whitescreen.sh displays the process, signal, CrashID and LC time; the
  MSR then initiates a reset. msr-lobby.sh has WHITESCR_TIMEOUT=60 and runs
  msr-action.sh after 45 seconds. The LC time of 661.22 s suggests that the
  service had been running for about 661 seconds (about 18:31:18), but this
  is an inference.
- After the white screen the HU reappeared at 203.0.113.189 at 18:53:35,
  lost the connection at 18:55:56 and returned again at 18:57:53. It is not
  known whether this was an MSR reset, a helper restart, a power cycle or an
  HBMost failure. This remains open.

## Windows Public profile

- On reconnection Windows reclassified the Ethernet connection as Public.
  In that profile AllowInboundRules=False causes Windows to ignore the rules
  that allow traffic on ports 81 and 8888, and it logs no blocks either.
  The profile was corrected to Private at 18:59:35, which is why the
  watchdog was left active.
- If the HU restarts and the profile reverts to Public, any reverse
  connection from the helper is lost without a trace. The echo b from v7
  could potentially create a loop. The pattern aligns with the observed
  cycles, but there is no direct proof that the helper attempted to connect
  while the profile was Public.

## Open points

- Root cause of the HBMost SIGABRT; logs, dmesg and core dump are missing.
- Cause of the HU connection cycles after the white screen.
- Whether the helper attempted a reverse connection while Windows was on the
  Public profile.
- Which process or listener is associated with ports 81 and 8888.
- Exact content and effect of the echo b command in v7.
