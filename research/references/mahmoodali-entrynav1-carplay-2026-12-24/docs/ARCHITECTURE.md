# Proposed isolation model

BMW remains the owner of presentation and vehicle functions. Use a supported optional Media entry only if the matching framework exposes registration and focus events. No binary patches. A small adapter requests a separate unprivileged process over local IPC. Bound queue sizes and timeouts. Keep logs free of phone, location and authentication material.

The receiver owns session state. Adapters supply authorised USB and authentication, H.264 frames to a disposable surface, rotary/press/back and steering media events, and independent music, navigation, Siri and call streams. Open the microphone only for an active authorised voice or call session. Return BMW audio routes on interruption.

Idle → requested → foreground only after explicit focus grant. On reverse, parking, BMW warning, user exit or uncertain focus, yield display and controls immediately, preserve BMW tones and follow OEM audio priority. Resume only on fresh grant if previously active. Disconnect, timeout or crash releases the session and leaves BMW usable. Fail closed if independent cleanup or preemption cannot be guaranteed.
