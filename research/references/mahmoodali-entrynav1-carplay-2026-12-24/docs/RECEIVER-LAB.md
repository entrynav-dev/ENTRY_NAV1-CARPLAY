# EntryNav1 receiver feasibility

## 1. Can HmiMain3D host a Media plugin?

No supported third-party registration mechanism established. Local read-only metadata covers SWFL 0000225E and 00002466 version 130.026.001 only. Of 984 ELF objects, the direct dynamic dependencies show the following relationships.

| Object | Bytes | Evidence |
|---|---:|---|
| libAppFramework.A.so | 41,092 | Only HmiMain3D links it directly. Depends on CoreFramework and runtime libraries. |
| libCoreFramework.A.so | 75,604 | Direct consumers are AppFramework and HmiMain3D. Its own dependencies are runtime libraries. |
| HmiMain3D | 19,018,668 | Links both ARM libraries. The general dynamic loader dependency says nothing about an app contract. |

The HMI plugin directory contains a TerminalUI static library declaration, a UI descriptor and an empty archive. No standalone HMI plugin ELF or SDK headers identified there. Plugin objects elsewhere belong to other subsystems. Dynamic dependencies cannot exclude optional modules or capabilities in other packages. [BMW's documented smartphone SDK](https://www.press.bmwgroup.com/usa/article/detail/T0128439EN_US/bmw-connecteddrive-2012) does not establish native registration. To change this conclusion, obtain a first-generation SDK or supported example covering launch, resource arbitration and shutdown.

## 2. Display

The [EntryNav2 project](https://github.com/oguzkarcan/EntryNav2-CarPlay) separates a menu plugin and receiver service. Its OMAP video and Wayland integration cannot be assumed to work with the observed NVIDIA, X11/XCB, WAL, EGL and GLES dependencies. Even a common LayerManager name gives no evidence of a compatible interface. TerminalUI's menu describes focus and controls. Who can supply frames is still unknown. See [framework evidence](FRAMEWORK.md).

## 3. Standalone components

No upstream source imported or executed. The HID implementation credits DiPlay under GPL-3.0. Review each file before future reuse, including separately licensed platform files.

| Component | Finding and lab scope |
|---|---|
| [Knob reports](https://github.com/oguzkarcan/EntryNav2-CarPlay/blob/main/tests/test_airplay_hid.cpp) | Independent Python adapter checks relative wheel movement with select held followed by neutral. Only rotation enters the guest. Button and touch behaviour remain untested. |
| [Screen stream](https://github.com/oguzkarcan/EntryNav2-CarPlay/blob/main/include/carplay/screen_stream.hpp) | Codec configuration and frames can be tested independently of the final display. Test clips here exercise only a host decoder. |
| USB, audio and receiver service | Require supported session, role switching, audio and mic ownership. No live phone session or audio implementation. |

Reviewed Git blob prefixes for README, HID header, HID source, HID tests and screen header respectively are 7edba605903d, 71bb88b7d2e1, 43caa26d7d95, 567b9adc9087 and ef94f35e485f.

## 4. ARM simulation

An original Cortex-A9 guest accepts a scripted input trace. Each five-byte response gives connection, request, active resources, blocking conditions and menu selection. Overlapping interruptions invalidate earlier grants. The host renders selected points from the trace. Event labels are scripted and resource lights are guest outputs. The replay is synthetic and has no BMW runtime, real camera, phone or CarPlay session.

## 5. Hardware

The T20 Baseline warning in the local decoder is a risk. [Apple's archived presentation, slide 53](https://devstreaming-cdn.apple.com/videos/wwdc/2016/722x2eefo3u2rp8k8qs/722/722_developing_carplay_systems_part_1.pdf?dl=1#page=53) identifies H.264 High Profile level 3.1. Seek a vendor capability matrix or approved isolated decoder test on the exact hardware. Host playback cannot establish embedded support, sustained throughput or display dimensions. The 800 × 480 lab size is illustrative.

Legacy iPod support and a coding label cannot determine authentication component eligibility. Confirm hardware fitment and role switching with supplier documentation and eligibility through [Apple MFi](https://mfi.apple.com/faqs). No firmware update justified by these results.
