# Can EntryNav1 host wired CarPlay?

22 December 2026 · Application packages 0000225E and 00002466, version 130.026.001

**Decision** — retain Terminal UI as a possible place for BMW to manage focus and controls. There is no verified supported interface for a new application to supply decoded frames. Remote HMI can describe a BMW-style page, but no generic CarPlay video path was found there. Neither framework implements the missing phone receiver. No coding, installation or hardware purchase is justified by these results.

## 1. What TerminalUIApp actually is

Confirmed by parsing the two plugin descriptors under `hmi/data/ro/Plugins/TerminalUIApp` in 2466. The manifest declares an automatically started App, a static library and asynchronous callbacks. Its companion descriptor declares one TerminalUI application with an entry button, a focus event, a terminal state, two toolbar buttons, labels and a fallback for no compatible device. The images ZIP is empty. This is a built-in app with a descriptor. The XML supplies no generic executable or stream input.

Confirmed in 225E HmiMain3D — separate audio and video requests, availability, refusal, grant and removal handling, notification of the connected device, video viewport, full-screen and split-screen changes, focus transfer back to ID4, and removal of a displaced user's channel. There is even a diagnostic for a video grant arriving after the app is inactive. These are static observations of names and messages. They do not establish which features are active on a particular car.

The A4A terminal dispatcher explicitly references iPod Out mode. The head unit, USB auxiliary service and Apple plugin share references to screen information, rotary/button events and VBI data. BMW's [historical account of iPod Out](https://www.press.bmwgroup.com/global/article/attachment/T0097413EN/146010#page=25) describes an iDrive-controlled phone experience. Legacy device interaction is a better explanation for this evidence than native CarPlay. VBI references alone do not prove the physical video wiring. Preserve all existing device authorisation and parked/driving restrictions.

## 2. Remote HMI and display ownership

Remote HMI has application permissions, provisioning, menu mapping, image resources, focus and app disposal references. The A4A Terminal UI and RHMI adapter names suggest these frameworks cooperate. [AAIdrive](https://github.com/BimmerGestalt/AAIdrive) illustrates how an eligible phone application can present functions through BMW Connected Apps. Neither that example nor a dynamic image resource demonstrates a low-latency video surface. The F48's ability to run a particular approved phone app is untested.

The display path has three distinct questions.

| Question | Result |
|---|---|
| Can BMW give a device screen focus? | Strong static evidence in TerminalUIApp and HmiMain3D. |
| Can software decode the required video? | An NVIDIA OMX decoder exists. A T20 Baseline-only diagnostic appears alongside the H.264 decoder messages. Apple's [WWDC16 slides, page 53](https://devstreaming-cdn.apple.com/videos/wwdc/2016/722x2eefo3u2rp8k8qs/722/722_developing_carplay_systems_part_1.pdf?dl=1#page=53) specify hardware H.264 High Profile Level 3.1. This is a material risk. Check current licensed requirements and actual hardware before declaring incompatibility. |
| Can a new receiver submit frames to the surface? | Unknown. HMI.service depends on LayerManager and orders startup after videoserver. HmiMain3D links X11, WAL, EGL and GLES. Nothing inspected establishes a supported external producer contract or an authorised native app loader. |

[Apple's later guidance](https://developer.apple.com/videos/play/wwdc2023/10150/) retains H.264 compatibility. A software-only decode fallback would require both performance evidence and confirmation against current programme requirements.

## 3. Comparison with upstream implementations

Project architecture is documented in the linked sources. Run results are upstream reports. No upstream binary was installed or run.

| Project | What supplies the BMW interface | What actually receives and presents the phone |
|---|---|---|
| [JayJay3071 NBT](https://github.com/JayJay3071/nbt-android-auto) and [valinet NBT](https://github.com/valinet/nbt-aacp) | Both READMEs describe a TerminalUI page in Remote HMI. Shared ancestry means this is one architectural precedent. | A separate [receiver](https://github.com/valinet/nbt-aacp/blob/main/docs/CARPLAY.md) manages iAP2, accessory authentication, USB networking, session and audio. A [decoder](https://github.com/JayJay3071/nbt-android-auto/blob/main/docs/DECODER.md) uses FFmpeg and NBT's NVIDIA EARLYVIDEO window. QNX/x86 display, microphone and hardware interfaces do not transfer to EntryNav1. |
| [oguzkarcan EntryNav2](https://github.com/oguzkarcan/EntryNav2-CarPlay) | Media plugin and independent daemon. | Receiver core plus Alpine-specific libxsvideo, OMAP buffers, LayerManager, BMW controls and audio. The [maintainer](https://github.com/oguzkarcan/EntryNav2-CarPlay/issues/15#issuecomment-7784135286) excludes a first-generation port. |
| [Jiraiya43 Android Auto](https://github.com/Jiraiya43/EntryNav2-Android-Auto/blob/main/docs/ARCHITECTURE.md) and [deathwalker80 EntryNav2](https://github.com/deathwalker80/entry-carplay/blob/main/hmiapp/README.md) | HmiMain3D Media plugins coordinate focus and separate projection processes. | Useful separation of menu, lifecycle, controller and video. Their platform adapters and installation processes are specific to the successor. |
| [SimonRenggli1 EntryNav1](https://github.com/SimonRenggli1/entrynav1-carplay) | Simulated hardware. | ARM build and mocks. No demonstrated EntryNav1 deployment. |
| [Open Headunit](https://github.com/andreknieriem/open-headunit) and [Node CarPlay](https://github.com/rhysmorgan134/node-CarPlay) | Independent host software. | An external receiver can handle the phone side. It cannot add a BMW screen owner, supported launch mechanism or controller path. Open Headunit also documents a separate native mode. |

## 4. Inputs and audio

The terminal key handler references rotary detents, four directions, press/release and track skip. Corresponding button and rotary state references occur in vmostAuxInUSB and the Apple plugin. Some long presses are explicitly ignored. HmiMain3D separately references steering-wheel mode, phone, roller and track actions. There is no proof every key reaches a terminal app. Preserve BMW's original voice, call, parking and menu behaviours. Forward nothing without focus.

Both AudioRoutingManagerDevices XML variants describe 40 sources each. These include TUI_1_Ent, A4A entertainment and interrupt mixing, microphone speech, call, ring, navigation and emergency mute. The dedicated TUI entertainment route is a promising lead for playback. It grants no known microphone permission. Apple's [resource model](https://developer.apple.com/videos/play/wwdc2016/723/) needs separate media, prompts, calls and voice treatment. A viable adapter must release playback and mic independently, respect BMW priority and demonstrate echo cancellation. Never assume a menu switch releases audio automatically.

## 5. Apple and USB

The [Apple MFi FAQ](https://mfi.apple.com/faqs) lists CarPlay, iAP2 and authentication components. [Apple's wired architecture](https://developer.apple.com/videos/play/wwdc2016/722/) describes USB role change and independent media/session software. The local cdc_ncm host driver proves neither physical role switching nor an approved session. The legacy chip configuration label, iPod Out authentication and iAP library names do not prove that an eligible chip is populated, that iAP2 works, or that Apple permits use for CarPlay. No authentication material was collected. A receiver requires current authorised programme documentation and a supported accessory integration.

## 6. Isolated ARM test

The [original C model](../tools/focus_lab.c) runs only under QEMU user mode on the workstation. It simulates independent grants, suppresses input without screen focus, closes the mic at voice end, rejects stale grants and drops resources on interruption. It deliberately requires a fresh request after interruption. No hardware events, frames, calls or USB data enter the model. This is a conservative test policy, not a claim about BMW runtime behaviour.

[Run and validation details](TESTING.md). A static guest avoids dependence on a guessed libc or loader. It validates instruction targeting and test logic only. It does not exercise firmware, a BMW API, actual authentication, screen timing, hardware decoding or audio.

## Practical next decision

Prioritise evidence of a manufacturer-supported video producer interface and authorised native application lifecycle. If those exist, verify the decoder profile with an original test clip on matching isolated hardware and obtain confirmation of Apple eligibility. Until then the sensible work is offline. Do not spend money on another firmware package to look for a coding switch.

## 7. Separate renderer feasibility

The menu, the running receiver and the owner of the display surface are three different roles. Current best design hypothesis for EntryNav1 is a manufacturer-approved application with a separate renderer, subject to both lifecycle and graphics support. A menu entry alone cannot start a new receiver or deliver its frames.

### Reproducible comparison

In the existing static inventory of 984 ELF objects, count direct dependencies by exact library name. 26 link libwal2d.so, eight link libEGL.so and nine link libGLESv2.so. Intersecting all three sets gives exactly five programs.

| Package | Clients |
|---|---|
| 0000225E | HmiMain3D, NavigationMapViewer, NavigationGuidanceViewer |
| 00002466 | DevCtrlBrowser, Connectivity |

Only HmiMain3D directly links libxcb.so.1. The two navigation viewers share the three graphics dependencies without directly linking the HMI AppFramework. That supports considering a separate rendering process. It does not establish whether the viewers own surfaces, render offscreen or receive buffers from another component. The OMX plugin links EGL but its dependency list cannot establish a compatible decoder output format or buffer handoff.

No data-bearing file in the two reconstructed packages has a basename starting with libwal2d, libEGL, libGLESv2, LayerManager or videoserver. Inventory scope excludes empty entries and unresolved links. This is a client-side view. Absence here makes no claim about the installed system.

### What would establish feasibility

1. Obtain a first-generation approved launch example with explicit lifecycle support. [BMW's A4A description](https://www.press.bmwgroup.com/global/article/detail/T0143547EN/bmw-connecteddrive%3A-bmw-announces-new-apps?language=en) covers integrated phone apps only.
2. Verify a supported focus-bound surface with a documented buffer format, presentation timing and revocation. Require loss of focus to retire queued frames and restore the vehicle display even if the producer stops responding.
3. Only after those interfaces are established, test a generated colour pattern and profile clips in an approved isolated environment before considering phone integration.

The matching catalogue labels 0000245B HMI ENTRYNAV and 00002465 Early Video File System at 130.026.001. These are candidates for offline documentation or metadata review only. Their labels neither locate the missing libraries nor prove equivalence to NBT EARLYVIDEO. No additional package retrieved.

Source refresh, Git blob prefixes for the linked comparison in section 3: oguzkarcan README 7edba605903d, Jiraiya43 architecture d57cbd8f6544, deathwalker80 HMI README cad35516cb0b, valinet README 248ffbe241f2 and [decoder](https://github.com/valinet/nbt-aacp/blob/main/docs/DECODER.md) 8d55f712177c, SimonRenggli1 README 44d361a38946.
