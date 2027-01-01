# CPC200-CCPA review for HU_ENTRYNAV

**Decision** — retain the isolated simulator. No in-car deployment or dongle purchase justified by this evidence. Reviewed d4b7100, an intermediate snapshot and ac51408. No live phone, bridge, vehicle or vendor library was exercised.

## Evidence tied to this car

The E-Sys inventory identifies HWEL 00001703_004_003_003, CAFD 00000DED_003_015_041 and SWFL 225E, 2466, 2465 and 246D at 130.026.001. The individual SWFL versions establish the firmware comparison. The F056 integration level alone would not. Identifiers establish neither hardware options nor coding activation. The local readout does not confirm REMOTE_HMI, TERMINAL_UI or panel resolution.

| Priority | Finding | Consequence |
|---|---|---|
| Blocker | The [kernel audit](CAPABILITY-AUDIT.md) shows Tegra USB host support, with standard Tegra OTG and device NCM disabled. | A USB-host dongle could avoid the direct phone role swap. No evidence confirms a compatible endpoint layout, power, interface ownership or completed bridge handshake on this car. |
| Blocker | The factory sample is Baseline 3.0 and the T20 GStreamer diagnostic restricts H.264 to Baseline. Community protocol notes report High Profile streams. | The renderer requests AVC and planar YUV420. It does not establish a Baseline stream or negotiate the AVC profile. Rewriting SPS cannot remove CABAC or other unsupported tools. Real compressed samples and compatible output memory layout are required to validate the decoder. |
| Blocker | The [graphics inventory](HMI-PROFILE.md) confirms X11, EGL, ILM, OMX and two display configurations. The program defaults to 800×480 and uses hand-declared interfaces. | Neither this panel's geometry nor a supported app lifecycle, resource grants or immediate preemption for reverse, parking and warnings has been established. Do not assume the separate focus lab protects the daemon. |
| High | The [audio inventory](CAPABILITY-AUDIT.md) confirms dev_a4a_multimedia, dev_navigation and dev_mic are JACK-backed aliases. A separate call route is present. | Names alone cannot establish call priority, concurrent prompt mixing, sample conversion, microphone authorisation or echo cancellation. No observed vehicle input feeds send_key. |
| High | The receiver reads the active USB descriptor and accepts one vendor-specific bulk pair with no alternate settings. Session::open sends the initial Open message only. Session::tick shares the synchronous adapter loop. Community reports describe additional setup traffic. | The simulator exercises short transfers and rejects ambiguous, incomplete, non-vendor and busy interfaces. There is no captured handshake proving the bridge starts, or that the two-second heartbeat survives blocking I/O. Phases 0 and 13 end the phone session. Phase 8 can start a keyframe timer. |
| Medium | An ARM hard-float ELF with the observed interpreter links against local runtime libraries. No complete target SDK. | Matching symbol names and versions cannot validate C signatures, vendor OMX structures, indirect dependencies or service availability. The mock-stream option scans Annex B metadata. FFmpeg and host EGL run in a separate test. |

## Regressions

The initial working snapshot accepted simulated mic and playback requests outside a phone session. With the updated session logic in ac51408, checks cover disconnected audio, overlapping Siri and call events in both orders, and capture invalidation on reconnect.

A separate test reproduced the last frame of phone A being drawn again before phone B's first decoder submission. Hiding the surface left the texture and pending callbacks alive. The adapter loop now retires video at the session boundary and creates a fresh decoder only when the next stream begins. The regression checks tear-down order and a new submission before redraw. This is independent of actual BMW resource priority.

Direct hardware mode is disabled in the offline executable. Tests run carplayd.sim with fake devices and inspect the linked ELF without running it. No proprietary overlay IDs are required.

## Installation decision after 0475cce

**Hold installation.** Hardware mode exits with status 3. The dynamic binary is a link check. No installer was produced. The static simulator is the only build that runs the adapter loop. The tests cannot establish a supported application launch, device performance or recovery.

The first useful hardware evidence would be a representative, authorised CPC200-CCPA session on a separate host with synthetic media. Record bridge firmware, sustained video profile and coding tools after the preview, actual framing and endpoint layout. Do not collect phone identity, credentials or personal content. Check that startup, heartbeat and reconnect agree with the implemented Open-only sequence. If the stream requires coding tools beyond T20 capability, stop before vehicle integration.

| Remaining question | Evidence needed before recommending installation |
|---|---|
| Can this head unit run and remove the app safely? | Documented supported lifecycle and a proven independent [recovery procedure](RECOVERY.md) on a matching spare. |
| Does native presentation work? | Matching bench hardware decodes sustained representative bridge video with correct buffer layout and no SPS relabelling. Demonstrate an approved display grant and immediate release for reverse, parking and warnings, including a stalled renderer. |
| Is the driver interface usable? | Approved input path, working menu exit, independent call, media and navigation routing, mic release on disconnect, and normal OEM behaviour after failure. |
| Does the complete session survive faults? | Physical USB disconnect and reconnect, interruption during startup, repeated cold boots and verified removal on a matching spare under the [recovery procedure](RECOVERY.md). |

The simulator now rejects unsanctioned microphone sends and invalidates the stream after an incomplete header or payload. The run loop stops sending after a failed heartbeat. The USB transport still uses synchronous timed transfers. Passing these checks does not establish heartbeat timing under real USB or decoder load.

## CPC200-CCPA protocol comparison

Reviewed the public capture reports at revision 1182bd26995199de724c071b612d49bdf88a2ac4 against carplayd 6bdebba. All local packets were synthetic. No upstream program ran, and no raw capture or firmware was imported.

* [Video framing](https://github.com/lvalen91/CPC200-CCPA_resources/blob/1182bd26995199de724c071b612d49bdf88a2ac4/documentation/02_Protocol_Reference/video_protocol.md#L60-L81) places the presentation timestamp at offset 0x1C. Its 1 kHz counter can be zero or far larger than the H.264 payload. The old parser discarded a synthetic 45-byte frame with PTS 136351. The receiver now uses the common header length minus the 20-byte subheader. Zero dimensions are rejected early. It does not yet schedule presentation from PTS.
* [USB session end](https://github.com/lvalen91/CPC200-CCPA_resources/blob/1182bd26995199de724c071b612d49bdf88a2ac4/documentation/02_Protocol_Reference/usb_protocol.md#L1257-L1297) can be a four-byte zero phase without physical disconnection. The old simulation continued capture and playback. The same teardown now covers both end events. New video still requires Plugged and a video packet. Neither an early ready phase nor a malformed phase is enough to open a session.
* [Audio commands](https://github.com/lvalen91/CPC200-CCPA_resources/blob/1182bd26995199de724c071b612d49bdf88a2ac4/documentation/02_Protocol_Reference/audio_protocol.md#L138-L166) include navigation completion 0x10 in addition to stop 0x07. Both clear navigation state. The simulator verifies route selection, not volume ducking on BMW.
* [Startup observations](https://github.com/lvalen91/CPC200-CCPA_resources/blob/1182bd26995199de724c071b612d49bdf88a2ac4/documentation/02_Protocol_Reference/inbound_session_sequence.md#L28-L44) include more settings and control traffic than the local Open message. These observations do not establish which writes are necessary for a particular adapter. Do not replay configuration changes blindly.
* [Video passthrough](https://github.com/lvalen91/CPC200-CCPA_resources/blob/1182bd26995199de724c071b612d49bdf88a2ac4/documentation/02_Protocol_Reference/video_protocol.md#L350-L377) and [profile comparison](https://github.com/lvalen91/CPC200-CCPA_resources/blob/1182bd26995199de724c071b612d49bdf88a2ac4/documentation/02_Protocol_Reference/video_protocol.md#L1004-L1023) leave a T20 compatibility risk. The reported Android Auto Baseline sample is not evidence of Baseline CarPlay. An 800 by 480 preview cannot establish the steady-state stream profile.
* [Recovery messages](https://github.com/lvalen91/CPC200-CCPA_resources/blob/1182bd26995199de724c071b612d49bdf88a2ac4/documentation/02_Protocol_Reference/usb_protocol.md#L140-L160) distinguish outbound keyframe requests from unrelated inbound data. The simulator sends an empty 0x0C after decoder corruption, counted frame loss or successful decoder restart. It limits requests to one per two seconds per stream and clears pending requests on a state change. This interval is a local choice. The inbound direction never triggers a request. The bridge clock now runs in the main thread during cooperative decoder waits and between mic sends. A blocking vendor or USB call can still delay it. No actual adapter response or timing has been measured.

## Startup comparison after 737f5e1

The [Linux receiver](https://github.com/lvalen91/carlink_linux/blob/fbbfa59400dac4704f34a5d76e745080ce7d6338/crates/carlink/src/source/ccpa.rs#L267-L322) sends command 12 after a CarPlay encoder delay. The simulator starts a 2500 ms timer on the first tick following phase 8 with a phone present. An Annex B IDR marker, a recovery request or session end suppresses the command. Recognising a marker does not establish successful decoding. The existing recovery message type 12 remains separate. Phase 13 closes the local session until a new Plugged event.

The [reference setup](https://github.com/lvalen91/carlink_linux/blob/fbbfa59400dac4704f34a5d76e745080ce7d6338/crates/carlink/src/source/ccpa.rs#L477-L548) includes settings beyond Open. Their necessity and effects on this firmware remain unknown. Bench verification should establish whether Open alone reaches phase 8, time to first IDR and the sustained picture profile.

## Offline checks after 336de6d

The [adapter reference](https://github.com/lvalen91/CPC200-CCPA_resources/blob/1182bd26995199de724c071b612d49bdf88a2ac4/documentation/02_Protocol_Reference/usb_protocol.md) describes vendor class 0xFF and bulk endpoints 0x83 and 0x02. The simulator also exercises interface 4 with 0x86 and 0x05. The latter is an invented fixture. No driver is detached or alternate setting selected. The target exports the three new descriptor functions. The local C declarations still require independent ABI confirmation. A new Plugged event closes the previous phone session even if Unplugged was absent. Duplicate Plugged events will therefore interrupt ongoing audio until restarted.

For a private raw Annex B video file, run `python tools/check_bridge_video.py private/sample.h264` with FFmpeg on PATH. This reads the entire clip via stdin, including profile changes after the preview. Exit 1 indicates a listed risk, 2 means the check could not establish usable header evidence, and 0 means none of the listed flags was detected. It does not validate every frame, level limits, decoder throughput or hardware support. A mixed Baseline, High, Baseline synthetic clip retained the High warning. No representative phone recording was available.
