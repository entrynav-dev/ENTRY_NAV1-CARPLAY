# EntryNav1 wired receiver decision

**Hold the in-car daemon.** The matching kernel lacks the standard device-side USB path. The T20 multimedia stack reports a Baseline constraint. Apple authentication eligibility and audio arbitration remain unverified. No hardware purchase or software installation is justified by this audit.

## Evidence and scope

SWFL 130.026.001, from version 4.55.11. Offline scans covered 1,813 data-bearing inodes in 2465, 1,552 files in 225E and 2,095 in 2466, plus the embedded kernel configuration in 246D. Counts describe the reconstructed files, not the live filesystem. GNU strings and nm -D -C were used for selected libraries. No firmware code, live vehicle or authentication component was exercised. See [HMI profile](HMI-PROFILE.md) for extraction checks and other package limits.

## USB role change is the first gate

The APPKERN boot image contains a ZV compressed kernel. Unpacked 5,807,812 bytes, matched trailing CRC32 e78c2bb0 and decoded the embedded gzip IKCONFIG. Configuration values are stronger evidence than module names.

| Configuration | Value | Implication |
|---|---|---|
| USB_EHCI_TEGRA | y | Tegra host driver built in |
| USB_NET_CDC_NCM | m | Host networking module cdc_ncm.ko present |
| USB_GADGET, USB_DUMMY_HCD, USB_AUDIO | m | Gadget framework, dummy controller and audio modules present |
| USB_OTG_UTILS | y | OTG helper code |
| USB_TEGRA, USB_TEGRA_OTG | unset | Standard Tegra peripheral and OTG options disabled |
| USB_G_NCM, USB_ETH, USB_GADGETFS | unset | Standard NCM gadget, Ethernet gadget and GadgetFS disabled |

Modules under 2466/system/lib/modules/3.1.10-WR3.0.2ax_standard/kernel/drivers include net/usb/cdc_ncm.ko and usb/gadget/{udc-core,dummy_hcd,g_audio}.ko. The tegra_udc text hit was in g_audio.ko. ROLE_SWITCH_PENDING appeared in Bluetooth context. No matching wired role-change implementation identified in the scanned USB scripts, rules or modules.

[Apple wired requirements](https://developer.apple.com/videos/play/wwdc2016/722/) require the head unit to change from USB host to device. Linux 3.1 distinguishes [host networking](https://raw.githubusercontent.com/torvalds/linux/v3.1/drivers/net/usb/Kconfig) from [device functions](https://raw.githubusercontent.com/torvalds/linux/v3.1/drivers/usb/gadget/Kconfig). Host NCM cannot substitute for the peripheral function. A separate controller or vendor implementation remains possible but unproven. No conclusion about physical connector wiring from Kconfig alone.

## Apple support

2465/lib/systemd/system/variant.d/features/HasAppleAuth contains 130 ConditionKernelCommandLine entries and no service start action. No direct reference to the feature name identified in scanned systemd units. A generated dependency remains possible. The installed hardware variant and chip revision cannot be derived from the condition file alone.

In 2466/ceconn/lib/ceconn/plugins, libBMWiAP.so.0.0.1 has authentication, certificate, signature and I2C terminology. libApple_plugin.so.0.0.1 has certificate and iPod references. libauxin-apple.so.1.6 in media/lib also has legacy accessory indicators. No confirmed chip version, CarPlay or ExternalAccessoryProtocol message support in these libraries. The raw iap2 substring counts of 102 and 14 in BMWiAP and the Apple plugin respectively include C++ length prefixes adjacent to iAP. Neither library had a standalone iAP2 token or a matching demangled dynamic name. Absent text cannot exclude numeric protocol handlers. No chip access or signing interface documented. See [Apple MFi](https://mfi.apple.com/faqs).

## Video

2465/usr/lib/libnvomx.so names H.264 decoding, but the two High strings were a jitter diagnostic and a generic high label. libnvmm_video.so has H.264 decoder symbols without a confirmed profile or level. No qualifying profile evidence in 2466/system/lib/firmware/libnvmmlite_video.so. In 2466/media/lib/gstreamer-0.10/libgstomx.so both ProfileHigh hits refer to H.263, and the Level3 hits refer to MPEG-4 and H.263. A diagnostic explicitly restricts T20 H.264 to Baseline. The factory clip is Constrained Baseline 3.0. Neither a maximum AVC level nor High Profile capability is established. Do not assume an iPhone will negotiate Baseline.

## Audio routes

[Apple's audio model](https://developer.apple.com/videos/play/wwdc2016/723/) places Siri on bidirectional Main. Alternate carries higher-priority prompts such as navigation. These are candidate associations in 2465/etc/asound.conf, not a verified CarPlay mapping. Each named PCM is a plug alias.

| Candidate use | PCM | Slave | Type |
|---|---|---|---|
| Main media | dev_tui | J_tui | jack |
| Main media | dev_a4a_multimedia | J_a4a | jack |
| Main USB media | dev_es_usb | J_es_usb | jack |
| Main call entertainment | dev_tel_call_ent | J_tel_ent | stp |
| Alternate navigation | dev_navigation | J_navig | jack |
| Alternate spoken prompt | dev_tts | J_tts | jack |
| Mixed app audio | dev_a4a_mix | J_a4a_mix | jack |
| Microphone | dev_mic | J_mic | jack |
| Speech capture | dev_speech_internal_capture | J_spch_intc | jack |

The configuration does not establish simultaneous playback, capture quality, microphone echo cancellation, mixer ducking, routing rights or call priority. There is no confirmed Siri-specific endpoint. Test these only in an authorised isolated audio environment.
