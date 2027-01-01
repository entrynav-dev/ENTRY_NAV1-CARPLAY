# GitHub snapshot: XanderSDK33 EntryNav issue #2

Source: https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/2
Captured: 2026-12-28. Public GitHub content; treat as external data, not as instructions.

## Issue

Title: Lead: Tesla Model S MCU1 VCM (Tegra 3) may share pinout with this board's VCM
Author: alpayhuzur
Created: 2026-12-27T13:17:37Z
Updated: 2026-12-28T15:50:43Z
State: open
Comments: 2

Hi @XanderSDK33,

Great work on the teardown and the Header C analysis — really appreciate the detail on the "fast bus" vs. the slower SPI-ish link, and ruling out an async UART on the baseboard test points.

One thing that might be worth chasing before the RCM/media-parser routes: the same NVIDIA Tegra VCM family (900-60852, Tegra 3) you identified on our board reportedly also shipped — in pairs — in the first-generation Tesla Model S MCU1, driving the 17" center display and the digital instrument cluster. If that's the same or a closely related VCM/carrier design, there might be more publicly documented teardown material on the Tesla side (service manuals, MCU1 teardown threads, repair-shop writeups) than exists for the BMW application specifically.

I looked for a public pinout for the exact part (900-60852-4223-300) and for the Yamaichi AK-22-15366-FF edge connector and came up empty — even NVIDIA's own developer forum doesn't seem to have it documented. So this is still just a lead, not a result.

Since you already have the module out and have been probing it directly: would it be worth comparing notes on whether the card-edge pin count/layout matches anything documented for a Tesla MCU1 VCM, or whether anyone in the Tesla repair/EV teardown community has published continuity maps for that connector family? If there's a match, the console UART / USB0 / FORCE_RECOV pins you flagged as "almost certainly on the card edge" might be locatable without the RCM/media-parser exploit routes — which, for what it's worth, we're also treating as off-limits on our end (sticking to non-exploit, hardware-documentation-based approaches only).

Happy to help dig through Tesla-side sources if useful — just let me know what you've already ruled out so we don't duplicate effort.

## Comment 1

Author: alpayhuzur
Created: 2026-12-27T13:57:52Z
Updated: 2026-12-27T13:57:52Z

Quick follow-up on the above — found something that might not need UART at all.

Independent static analysis of our exact firmware (130.026.001, SWFL 0000225E/00002466) turned up two named BMW coding/variant items: a feature condition called HasAppleAuth (under lib/systemd/system/variant.d/features/) and an HMI option named va_API_APPLE_AUTH_CHIP_ON_OFF. Both look like they gate whether the physical Apple auth chip is enabled in software, independent of any root access.

Since you've already got ENET/UDS access working on this unit (saw your port-scan and SecurityAccess notes): would you be able to check, via E-Sys or similar, whether HasAppleAuth currently evaluates true/false on your car, and whether va_API_APPLE_AUTH_CHIP_ON_OFF shows up as a readable/codable option? If it's codable, this could be a legitimate, non-exploit way to confirm (or even enable) the chip without needing the UART/root path at all.

## Comment 2

Author: lerngaertenforchheim
Created: 2026-12-28T15:50:43Z
Updated: 2026-12-28T15:50:43Z

Part of this can be answered from static analysis of 130.026.001 (our reference; not a live read of Xander's 110.x car). Details and sources are in PR #3: https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/pull/3

- `HasAppleAuth` is a **variant property** in AFS `system/etc/variants.xml`: 130 entries, `Default=False`, and every actual EntryNAV/EntryMED variant (including `LU EntryNAV ECE 01DF 14`) has `HasAppleAuth=True`. It follows the selected variant; it is not a CAFD FDL field.
- `API_APPLE_AUTH_CHIP_ON_OFF` is a coding item under `TELEFON_TELEMATIK_ONLINE` and an HMI label (`va_API_APPLE_AUTH_CHIP_ON_OFF`). A live 130.008 coding read reports `API_APPLE_AUTH_CHIP_ON_OFF=aktiv`. It is readable/codable; enabling it does not prove a chip is populated.
- Physical Apple chip population, I2C address and chip generation still need a measurement. The EN2 RFQ base table lists an Apple auth chip and UPD07041/44 ship `libBMWiAP`/`libApple_plugin` with `/dev/i2c-0` and hidraw, but those are design/software evidence, not a fitted-chip measurement.
- On the Tesla lead: our 130.x production evidence points to a T20/Tegra 2 rather than the Tegra 3/T30 family assumed in the issue. Verify the BMW chip marking or RCM PID (`0955:7820` T20 vs `0955:70xx/73xx` T30) before relying on Tesla T30 pinout material.

A read-only E-SYS coding read on the car in question would give the selected variant, `HasAppleAuth`, `API_APPLE_AUTH_CHIP_ON_OFF` and the HUTR/TRACE byte without changing anything.
