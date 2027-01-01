# Field clarification: variable USB trigger and restart timing (2026-12-28)

The project lead reported on 2026-12-28 that restart behaviour with the
research USB stick was inconsistent:

- sometimes the HU restarted directly with the stick inserted;
- sometimes the stick had to be pulled out of the center console during the
  restart;
- sometimes the HU did not restart at all;
- restart time varied from about 8 seconds to about 45 seconds; in the long
  case the stick was briefly recognized before the restart.

These observations are not tied to a specific v-image or payload in the
available material. They mean a restart is not a reliable success signal and
that trigger timing and USB state need to be measured per run.
