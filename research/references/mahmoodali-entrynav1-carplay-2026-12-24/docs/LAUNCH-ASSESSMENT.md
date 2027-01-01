# Can EntryNav1 launch our receiver?

**Purchase decision — hold.** No supported native application launch path has been established for HU_ENTRYNAV on the firmware examined. A CPC200-CCPA transports projection data. It cannot provide that missing capability.

## Routes investigated

| Route | Evidence | Outcome |
|---|---|---|
| BMW Apps or A4A | [BMW's description](https://www.press.bmwgroup.com/global/article/detail/T0143547EN/bmw-connecteddrive%3A-bmw-announces-new-apps?language=en) covers smartphone applications integrated with iDrive. | This may support a companion application. It supplies no documented mechanism here for starting an ARM Linux process or presenting arbitrary H.264 frames. |
| TerminalUIApp | The [local descriptors](HMI-PROFILE.md) identify a static app. A repeat check of the 225E and 2466 plugin paths found one staticLibrary marker and no ELF plugin in those paths. | A menu entry alone cannot establish a loadable plugin interface. This does not rule out other manufacturer interfaces. |
| Separate native process | Factory video and HMI processes use shared platform services. Our executable has compatible ARM attributes and the expected interpreter name. | Most useful route to ask BMW or the supplier about. The factory processes do not grant an external app the same launch or display rights. |
| Community implementation | The [EntryNav1 project](https://github.com/SimonRenggli1/entrynav1-carplay) describes its hardware layer as a mock. [Cross-generation review](PROJECTS.md) covers the other platforms. | No reproducible approved EntryNav1 launch demonstration found. |

## What now passes locally

The static test executable built by `make startup-test` exercises the actual non-simulator ARM entry assembly and main function from the receiver. A test stub checks stack alignment and argument passing before calling main. No dynamic loader, BMW library, vehicle interface, USB device or graphical display is involved. This is a QEMU test artifact only.

For the private firmware inventory, the local extractor read ELF dynamic sections in memory from 225E, 2466 and 2465 version 130.026.001. The index maps a library name to records containing relative path, file digest and DT_NEEDED names. Run the following in the existing WSL lab to repeat the comparison.

```sh
python3 tools/check_daemon_abi.py build/carplayd private/arm-lab/abi private/launch-deps.json
```

The nine directly linked libraries expand to 24 distinct names at startup. Including libnvomx.so brings the total to 40. All 40 names have candidate providers without conflicting digests. The loader candidate reports ld-linux.so.3. This check cannot prove the installed symlink, runtime search order, indirect symbol versions, dynamic plugins, permissions or effective availability on the head unit. The dynamic executable remains unexecuted.

## Decision before buying a dongle

First obtain an approved launch mechanism for this exact head unit. Ask for a manufacturer development image, supported application package or supervised engineering bench. If available, demonstrate a minimal program starting and exiting on a matching spare before connecting a phone. It should have no audio, video, vehicle or persistent storage requirements. Confirm return to stock and the [independent recovery path](RECOVERY.md). Demonstrate display priority, controls and audio separately before a receiver trial. A successful adapter session on a PC cannot satisfy the launch requirement.

## Authorized access research

The search covered public owner, repair and developer documentation. No source reviewed documents a supported SSH account or independent native application deployment for the F48 HU_ENTRYNAV with HWEL 00001703_004_003_003 and HMI 130.026.001. This leaves the access question open. It cannot establish that the SSH service is present, absent or reachable on a particular vehicle.

* [BMW's workshop guide](https://bmwtechinfo.bmwgroup.com/tisUI/assets/site_information.pdf#page=2) describes ISTA diagnosis and programming through AOS. It provides no basis to buy a workshop subscription for terminal access.
* [BMW's head-unit guide](https://static.nhtsa.gov/odi/tsbs/2018/MC-10154755-9999.pdf#page=13) distinguishes the first generation from ENTRY EVO. [Issue 90](https://github.com/JayJay3071/nbt-android-auto/issues/90) concerns a non-navigation unit. The reported F11 hardware 19F7 differs from this F48's 1703. A similar software branch cannot establish compatibility.
* [Marelli's contact page](https://marelli.com/en/contacts.html) links to a [product technology enquiry form](https://cloud.marketing.marelli.com/product-technology). This is a routing contact only. No developer access offer or eligibility was verified. The draft below has not been sent.

### Enquiry draft for BMW or the original supplier

> I am evaluating a local application for the first-generation Magneti Marelli BMW HU_ENTRYNAV used in the F48, with HWEL 00001703_004_003_003 and HMI software 130.026.001. Is there an authorized developer SSH service for this hardware and build? If unavailable, is there a supported developer programme, evaluation image or supervised bench that permits an independently built ARM Linux application to start and exit on this unit? If so, could you provide the relevant SDK, package approval process, lifecycle and display arbitration documentation, and recovery procedure? The initial test only needs a non-graphical application that reports its version and exits. Please distinguish native head-unit execution from smartphone BMW Apps integration.
