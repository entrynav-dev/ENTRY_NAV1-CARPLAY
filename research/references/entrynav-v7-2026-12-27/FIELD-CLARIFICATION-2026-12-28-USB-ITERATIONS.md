# Field clarification: repeated USB stick iterations (2026-12-28)

The project lead reported on 2026-12-28 that the USB stick was changed and
reverted about 20 times during the attempts, often with a HU restart, without
reaching a usable root shell or SSH. The two Spanish reports document only
the phases v1-v7 in detail; the other iterations are not itemized, so their
images, observables and exact count are not available in this archive.

Consequence: a HU restart alone is not a success signal. v7 is one attempt
among many, not a final reliability result. The useful next test is one stick
with a local root action and a clear observable (root marker, SSH port, or
interactive shell), not another blind cycle.
