# Integration and reuse review

[Revisions, activity and coverage](UPSTREAM.md). Implementation descriptions are confirmed in source or documentation. Operational success is community-reported. Recommendations are inferences. No upstream code incorporated.

## Closest offline work

[SimonRenggli1](https://github.com/SimonRenggli1/entrynav1-carplay/tree/65d494a736a34c15d68a7163cd90b93fb477a883) targets the right generation. The [GPL-3.0-only mock](https://github.com/SimonRenggli1/entrynav1-carplay/blob/65d494a736a34c15d68a7163cd90b93fb477a883/src/en1_hal_mock.c) counts video bytes and PCM frames and can refuse routes. Reuse the refusal and shutdown test ideas. Counters cannot measure frame presentation, underruns or OEM preemption. The real adapters and permitted launch path are missing.

Its upstream [deathwalker80/entry-carplay](https://github.com/deathwalker80/entry-carplay/tree/76ab8437b00e70c895f20b2e43af9a723c04f460) targets EntryNav2 and descends from NBT work. Its README reports competing factory access during reconnect. Require a supported arbitration mechanism. Defer transport code selection until Apple terms are confirmed. GPL-3.0-only core, separate PolyForm Noncommercial HMI and HUD programs. No installer reuse.

## EntryNav2 Linux projects

[EntryNav2-CarPlay](https://github.com/oguzkarcan/EntryNav2-CarPlay) separates C++11 protocol handling in src/core from src/platform adapters. A Media menu plugin hands off to a daemon. The [wired design](https://github.com/oguzkarcan/EntryNav2-CarPlay/blob/main/docs/USB_WIRED.md) uses USB multiplexing/iAP2, userspace NCM over usbfs and TAP for IPv6, then AirPlay session control and media. The [target profile](https://github.com/oguzkarcan/EntryNav2-CarPlay/blob/main/docs/TARGET_HARDWARE.md) explains missing kernel NCM support. Study session boundaries, HID mapping, framing tests and disconnect handling. Do not assume TAP privileges or reuse authentication bindings.

In [src/platform](https://github.com/oguzkarcan/EntryNav2-CarPlay/tree/main/src/platform), evo_video, omap_dmabuf and evo_ilm couple hardware decode to libxsvideo, OMAP DRM buffers and LayerManager. evo_knob and evo_input_bridge handle controller differences. Audio defaults to factory Bluetooth. Direct speaker routing via BMW services and ALSA is experimental. Microphone capture and echo handling have separate adapters. The [vehicle ledger](https://github.com/oguzkarcan/EntryNav2-CarPlay/blob/main/docs/VEHICLE_FACTS.md) describes authentication hardware on one F20 and service conflicts that can disrupt Bluetooth. Reject approaches that displace factory services. Open reports [#47](https://github.com/oguzkarcan/EntryNav2-CarPlay/issues/47) and [#24](https://github.com/oguzkarcan/EntryNav2-CarPlay/issues/24) motivate key and call tests.

[Deployment scripts](https://github.com/oguzkarcan/EntryNav2-CarPlay/tree/main/scripts/deploy) include a service, USB rules, backed-up files, directory tracking, a manifest and uninstall rehearsal. Reuse the verification pattern only. Installation requires privileged filesystem changes. The README declares GPL-3.0-or-later with PolyForm Noncommercial platform exceptions. Audit file headers and THIRD_PARTY_NOTICES before selecting any component.

[EntryNav2 Android Auto](https://github.com/Jiraiya43/EntryNav2-Android-Auto/blob/main/docs/ARCHITECTURE.md) separates HmiMain3D's EntryAad plugin, supervisor and projection service. Its core handles session/channel state. Platform code uses vMOST, coding-dependent CCS key layouts, LayerManager, route arbitration and timed ALSA playback. [Installation](https://github.com/Jiraiya43/EntryNav2-Android-Auto/blob/main/docs/INSTALLATION.md) depends on system locations and a compatible host. Adapt focus loss, crash containment, route release and compatibility testing concepts. AA protocol and binaries have no direct role. PolyForm Noncommercial 1.0.0.

## Original NBT

[JayJay3071](https://github.com/JayJay3071/nbt-android-auto/blob/main/docs/CARPLAY.md) describes an F30 receiver using its Apple chip, separate decoder and bounded retries. [Decoder](https://github.com/JayJay3071/nbt-android-auto/blob/main/docs/DECODER.md) documents FFmpeg software decode and NVIDIA EARLYVIDEO presentation. [Parking return](https://github.com/JayJay3071/nbt-android-auto/blob/main/docs/PARKING-RETURN.md) shows why verifying camera appearance is insufficient. Test dismissal and focus restoration independently.

[Valinet](https://github.com/valinet/nbt-aacp/blob/main/docs/FORK-CHANGES.md) shares ancestry with JayJay3071. Count common code once. The fork documents split-screen testing and changes to USB sound routing. Its [CarPlay notes](https://github.com/valinet/nbt-aacp/blob/main/docs/CARPLAY.md) describe cp_ncm framing and an in-process lwIP IPv6 stack. Study host tests and retry limits. Replace QNX USB, audio, plugin, launch and video paths. Neither desktop installer/uninstaller applies. Reject terminating stock media handlers. Both trees mix GPL-3.0-only and PolyForm Noncommercial code. Check each NOTICE and release permissions separately.

## External receiver contingency

[Open Headunit](https://github.com/andreknieriem/open-headunit) has Android native and box modes. CarPlayNativeSession uses phone transport with a userspace network stack. CarPlayBoxLinkSession handles a separate receiver with heartbeat state. Its Android USB, rendering and audio environment cannot run unchanged here. Review AGPLv3 and component notices. No credential imports planned.

[Node CarPlay](https://github.com/rhysmorgan134/node-CarPlay/blob/master/src/modules/DongleDriver.ts) implements WebUSB-style input/output, headers, payloads and heartbeats. Typed messages separate video, audio and user commands. Node and browser wrappers handle microphone data. MIT code and mocks may help validate a desktop receiver interface. Confirm exact model, licensing and support first. A USB receiver for Android hosts differs from a wireless adapter needing existing wired CarPlay. A receiver could move phone negotiation off the HU. It still needs authorised executable access, display, audio, microphone and focus. Defer purchases.
