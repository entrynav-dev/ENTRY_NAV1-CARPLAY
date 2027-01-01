# Phase 1 — EntryNav1 HMI compatibility

Paths are relative to offline SWFL images, not verified vehicle mount points. Package version 130.026.001. No target software executed.

## ABI

The Windows project stores the original pairs in `private/firmware-45511/`. Files reconstructed in memory were read with Linux file, readelf -W -h -A -d -l -V and, for the frameworks, nm -D -C --defined-only. Local metadata is in `private/abi-summary.json`.

All three are stripped ELF32 little-endian ARM EABI5, ARMv7-A, VFPv3-D16. Tag_ABI_VFP_args specifies VFP registers (hard-float calling convention). The raw flags 0x05000002 alone do not establish this. HmiMain3D reports CPU 7-A, interpreter `/lib/ld-linux.so.3` and GNU/Linux 3.1.10. Both libraries report Cortex-A9. Use the hard-float family for offline ABI comparison. A stock cross compiler cannot guarantee a matching sysroot or loader.

| Offline file | Required symbol version labels |
|---|---|
| `225e/hmi/bin/HmiMain3D` | GLIBC_2.4, GLIBC_2.7, GLIBCXX_3.4, GLIBCXX_3.4.5, GLIBCXX_3.4.9, GLIBCXX_3.4.14, CXXABI_1.3, GCC_3.4, GCC_3.5 |
| `225e/hmi/lib/libAppFramework.A.so` | GLIBC_2.4, GLIBCXX_3.4, CXXABI_1.3, GCC_3.5 |
| `225e/hmi/lib/libCoreFramework.A.so` | GLIBC_2.4, GLIBCXX_3.4, CXXABI_1.3, GCC_3.5 |

These are imported symbol versions. Exact installed runtime releases remain unknown.

## Framework dependencies and names

CoreFramework directly needs libstdc++.so.6, libm.so.6, libc.so.6 and libgcc_s.so.1. AppFramework needs exactly those plus libCoreFramework.A.so. Among 260 and 539 defined dynamic symbol lines in AppFramework and CoreFramework respectively, case-insensitive substring counts for vmost, input, zbe, iap2, dbus and commonapi are all zero. This name check cannot rule out generic dispatch, indirect use or internal functions.

HmiMain3D directly needs both frameworks, libX11.so.6, libxcb.so.1, libEGL.so, libGLESv2.so, libwal2d.so, libvmostclient.so.1, libvmost.so.1, libdbus-1.so.3, libdbus-glib-1.so.2, libsystemd-daemon.so.0, libglib-2.0.so.0, libgthread-2.0.so.0, libgobject-2.0.so.0, libdlt.so.2, libcrypto.so.1.0.0, libdl.so.2, librt.so.1, libpthread.so.0, libfribidi.so, libDevIL.so, libiwnn.so.1 and the same four runtime libraries. No direct Wayland, ILM or GStreamer dependency appears on these three objects.

## Startup and menu

`225e/hmi/contrib/lib/systemd/system/HMI.service` specifies Type=simple and DISPLAY=:0.0. No explicit WAYLAND_DISPLAY, ILM_*, LD_LIBRARY_PATH, EnvironmentFile, User, Group or SupplementaryGroups observed in that unit. Effective permissions, inherited variables and overrides are unverified. It requires LayerManager.service and vmostd.socket, wants videoserver.service, orders after LayerManager.service, vmostd.service and videoserver.service and before multi-user.target. The service name alone does not establish GENIVI or a protocol version.

`2466/hmi/data/ro/Plugins/TerminalUIApp/` has three files. TerminalUIApp.terminalui (561 bytes) starts with 3c 3f 78 6d 6c, an XML declaration. It describes an App with {staticLibrary}, autoStart and asyncCallbacks true, an ICE type and a local TerminalUIApp.xml descriptor. The image ZIP is empty. No shared object in this directory.

TerminalUIApp.xml (3,385 bytes) maps an entry button to a terminal state through an HMI action. A focus event targets that state. There are two toolbar button actions and two labels. Neither descriptor supplies a raw rotary or steering-wheel mapping, external executable path, explicit socket endpoint or video buffer interface. The ICE label cannot establish a concrete transport by itself.

## Media in the application packages

* `2466/media/lib/gstreamer-0.10/libgstomx.so` and `2466/system/lib/firmware/libnvmmlite_video.so` are the main video candidates. The latter sits alongside libnvmmlite_audio.so and libnvmmlite_msaudio.so. Codec names or diagnostics cannot establish a working High Profile decoder.
* `2466/ceconn/lib/ceconn/plugins/` contains libBMWiAP.so.0.0.1 and libApple_plugin.so.0.0.1. No verified iAP2 session.
* `2466/system/lib/modules/3.1.10-WR3.0.2ax_standard/kernel/drivers/net/usb/cdc_ncm.ko` is a module. Its presence does not establish runtime loading or USB role switching.
* `2466/system/etc/AudioRoutingManagerDevices.xml` and AudioRoutingManagerDevices_D5_2.xml, `2466/system/share/alsa/init/` and libgstalsa.so are present. No confirmed ALSA media or voice PCM names from these files.

## Deployment decision

No verified plugin contract. A fabricated header would risk ABI failure. Running a library from temporary storage provides no process isolation. Signal dispositions are process-wide and arbitrary stack tracing or unloading is unsafe in a fatal signal handler. See [signal(7)](https://man7.org/linux/man-pages/man7/signal.7.html) and [signal-safety(7)](https://man7.org/linux/man-pages/man7/signal-safety.7.html). Keep the standalone simulator isolated from the vehicle.

## Additional package results

Four matching pairs in private/graphics-45511 from PSdZData 4.55.11 Full, same SWFL version 130.026.001. All eight members passed CRC32 and repeat SHA-256 comparison. This verifies extraction consistency only. No BMW signature validation. Local media-inventory.txt under private lists 181 matching data-bearing paths from the three reconstructed application and system trees.

| SWFL | Offline scope |
|---|---|
| 0000245B HMI ENTRYNAV | 4,557 bytes, two segments. No ELF marker or selected graphics names. Contents otherwise unidentified. |
| 00002465 Early Video | Eight ASCII length bytes followed by LZMA and a 396-byte trailer. Expanded to 48,758,784 bytes of UBI. The UBIFS metadata scan found 1,813 inodes with data blocks. The single repeated child ID mapped to tune2fs and e2label. Counted its data once. No mount or journal replay. |
| 0000246D APPKERN | ANDROID! boot image header, kernel size 4,367,598, ramdisk and second stage sizes zero. No separate filesystem identified. Kernel internals unverified. |
| 0000225F HMI_EVA | LZMA to 362,455,040-byte tar with 450 regular files including Lua and GLSL resources. No matching library filenames or raw ELF markers. No scripts executed. |

### System services in 2465/lib/systemd/system/

| Unit | Static declarations |
|---|---|
| LayerManager.service | D-Bus type, wants X.service, requires dbus.service, after both. DISPLAY=:0.0 and environment file /etc/lmparameters.par. LayerManagerService references LM_PARAMS. Both 800x480 and 1280x480 parameter files are present. Active configuration unknown. |
| vmostd.service | Simple service, wants and follows dlt.service, requires vmostd.socket. VMOST_WATCHDOG_ENABLE=1. The vmostd command has no additional arguments. |
| vmostd.socket | Stream socket activation declared. |
| videoserver.service | Requires and follows vmostd.service and dbus.service. Simple service via systemd-launcher. |

Service ordering is a dependency graph, not an observed boot trace. Live endpoint and injection details excluded.

### Graphics and video

The missing link is now confirmed by readelf. HmiMain3D directly requires libwal2d.so, which directly requires libilmClient.so, libGLESv2.so, libX11.so.6 and libEGL.so. The Early Video image supplies the following paths under 2465/usr/.

* bin/LayerManagerService, share/dbus-1/system-services/org.genivi.layermanagementservice.service
* lib/libwal2d.so, lib/libilmClient.so, lib/libLayerManagerCommands.so, lib/libLayerManagerGraphicGLESv2.so, lib/libEGL.so, lib/libGLESv2.so
* lib/layermanager/renderer/libTegra2Renderer.so, lib/layermanager/libWal2dScene.so, lib/layermanager/communicator/libGenericCommunicator.so and lib/layermanager/ipcmodules/libDbusIpcModule.so
* lib/libnvomx.so, lib/libnvomxilclient.so, lib/libnvmm_video.so, lib/libnvmmlite.so, lib/libnvmm.so and lib/libnvmedia.so

No libilmControl or libwayland filename found. The ILM client SONAME is unversioned. Neither the exact API revision nor a supported third-party presentation contract is established. The graphics evidence supports GENIVI Layer Management and X11. The installed renderer selection is untested. The NVIDIA OMX library includes the component name OMX.Nvidia.h264.decode. This does not establish High Profile support or real-time decoding. The system image also contains lib/ld-2.15.so, lib/libc-2.15.so and lib/libstdc++.so.6.0.14. These filenames narrow the likely runtime versions without proving live resolution.

### Audio and USB

2465/etc/asound.conf contains PCM definitions dev_tui, dev_a4a_multimedia, dev_es_usb, dev_navigation, dev_tts, dev_mic, dev_speech_internal_capture and dev_speech_internal_playback. These are configuration names. Availability, permissions and actual routing remain untested. The image includes lib/libasound.so.2.0.0. Generic udev files contain Apple or network references. No dedicated iap2-named file or confirmed CarPlay accessory session found.

The evidence supports internal rendering and audio services. No approved receiver lifecycle, video surface allocation or CarPlay authentication established. No compatible plugin header, vehicle deployment script or vehicle test produced.

## Independent renderer assessment

Early Video is the catalogue name for a filesystem. The recovered files include videoserver.service and earlyvideo assets. No standalone EarlyVideo.service or documented third-party layer allocation contract identified. The LayerManager unit sets DISPLAY and references an environment file. The videoserver unit contains no explicit Environment assignment. Neither observation establishes the effective environment or display rights of a new process.

The [GENIVI reference controller](https://github.com/GENIVI/gdp-hmi/blob/master/src/gdp-hmi-controller.cpp) separately manages surface creation notifications, layer ordering and input focus. A client library alone cannot establish vehicle policy. A legitimate renderer must yield to vehicle priorities without relying on an overlay.

The packaged 2465/usr/share/earlyvideo/eva_asset/eva_ani_0x00_07.264 is 292,245 bytes. The SPS profile bytes 42 c0 1e match [RFC 6184](https://www.rfc-editor.org/rfc/rfc6184#section-8.1). Host FFprobe confirmed Constrained Baseline level 3.0, 800 by 480, yuv420p. This is evidence about one encoded asset only. It cannot establish decoder limits, the installed display, EGL buffer sharing or CPU cost. Compare the archived [Apple requirements, slide 53](https://devstreaming-cdn.apple.com/videos/wwdc/2016/722x2eefo3u2rp8k8qs/722/722_developing_carplay_systems_part_1.pdf?dl=1#page=53).

## Hardware and renderer follow-up

Early Video includes lib/systemd/system/variant.d/features/HasAppleAuth. Its hardware-variant conditions indicate a configurable capability. They do not identify a populated chip on this board. The curated media inventory contains the Apple plugin. The wider application inventory also contains BMWiAP and an Apple auxiliary library. Generic I2C tooling and legacy iPod functions cannot establish iAP2 or CarPlay authorisation. No dedicated iap2d identified. No bridge purchase justified.

Neither videoserver nor libvideoserverFrmwrk.so directly declares X11, EGL, GLES or ILM dependencies. videoserver links libvideoserverFrmwrk.so. Indirect use remains possible. Direct Environment directives in the layer manager and vMOST units specify DISPLAY=:0.0 and VMOST_WATCHDOG_ENABLE=1 respectively. No such directive in videoserver.service. No camera surface IDs or vehicle overlay integration investigated.

The offline check uses a freestanding ARM program with no runtime dependencies. A separate link-only ELF verifies the four direct library names and requested interpreter, then is discarded. It allows unresolved dependencies of the shared objects, so it does not establish a usable sysroot or symbol compatibility. The native host EGL test uses its own private pbuffer, no ILM calls and no BMW runtime. The compiler version alone cannot predict minimum glibc requirements.
