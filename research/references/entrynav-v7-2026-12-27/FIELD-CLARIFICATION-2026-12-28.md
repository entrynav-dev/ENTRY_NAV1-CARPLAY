# Field clarification: v7 white-screen restart (2026-12-28)

The project lead clarified on 2026-12-28 that when the v7 probe produced the
white screen, the head unit was restarted manually by holding the button for
30 seconds. The head unit then came back at `.150.189`.

This is a manual reset. It is not an automatic recovery and not the SysRq
marker reboot that proved the helper in v3. The exact button was not named in
the clarification.

The update note in `INFORME_LOGROS_Y_SONDA_WORKQUEUE_2026-12-27.md` only said
that the HU rebooted and ended at `.150.189`. This field note adds the manual
action and is kept separately so the two original source reports remain
verbatim.
