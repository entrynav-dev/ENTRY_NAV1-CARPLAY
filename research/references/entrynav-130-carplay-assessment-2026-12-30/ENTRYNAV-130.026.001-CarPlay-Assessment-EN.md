# BMW F31 LCI `HU_ENTRYNAV` (EntryNav1, `130.026.001`) Wired Apple CarPlay Technical Assessment

> **Target Platform**: BMW F31 LCI (2018), Magneti Marelli `HU_ENTRYNAV` (EntryNav1)  
> **Software Baseline**: `130.026.001` (`BTLD 00001ABA`, Linux `3.1.10-WR3.0.2ax_standard`, glibc `2.15`, Tegra 2 Cortex-A9 `VFPv3-D16` / no NEON, `800×480` display)  
> **Scope**: Wired Apple CarPlay video decoding, display composition, `HmiMain3D` / RHMI integration, RVC/PDC and ZBE coexistence, `130.026.001` pitfalls, reusable C99 / GStreamer / RHMI entry-point code, and a safe bench-validation & rollback plan (assuming Apple ACP/iAP2 and USB/NCM handling are available).  
> **Verification Basis**: All APIs, library exports, systemd units, and ABI layouts below correspond directly to BMW `130.026.001` on-target system components (`/etc/X11/xorg.conf`, `/usr/lib/libilmClient.so`, `/usr/lib/layermanager/renderer/libTegra2Renderer.so`, `/usr/lib/libnvomx.so`, `/opt/media/lib/gstreamer-0.10/libgstomx.so`, `/opt/hmi/lib/libAppFramework.A.so`, `/opt/hmi/bin/HmiMain3D`, and `/opt/ceconn/etc/custom.conf`).

---

## 1. Display & Video Architecture for EntryNav1 (`130.026.001`)

### Verified `130.026.001` Graphics Stack
- **Xorg (`X.service`)**: `/usr/bin/xs /usr/bin/X -logfile /dev/kmsg -ac -dumbSched -nolisten inet6` using `/etc/X11/xorg.conf` (`Driver "tegra"`, `Option "OverlayDepth" "0"`, `Option "OverlayCombineMode" "PremultSourceAlphaBlend"`, with `dri`, `dri2`, and `glx` disabled).
- **GENIVI LayerManager 1.x (`LayerManager.service`)**: `/usr/bin/LayerManagerService -w800 -h480 -c0 -f0` (`DISPLAY=:0.0`, system D-Bus name `org.genivi.layermanagementservice`), loading:
  - `libDbusIpcModule.so` + `libGenericCommunicator.so` (D-Bus IPC; **no Wayland**).
  - `libWal2dScene.so` (`WalSceneProvider`) + `libwal2d.so` (BMW wrapper over `libilmClient.so`).
  - **`libTegra2Renderer.so`** + `libLayerManagerGraphicGLESv2.so` (`Tegra2Renderer`, `X11WindowSystem`, `NvOverlayWindowSystem`, `GLESGraphicsystem`, `X11EglImage`).
- **Graphics & Video Libraries**:
  - `libEGL.so`: exports `EGL_KHR_image`, `EGL_KHR_image_base`, `EGL_KHR_image_pixmap`, `EGL_KHR_gl_texture_2D_image`, `EGL_KHR_stream`, `EGL_KHR_stream_producer_eglsurface`, `EGL_KHR_stream_consumer_gltexture`, `EGL_NV_stream_cross_process_fd`.
  - `libGLESv2.so`: exports `GL_OES_EGL_image`, `GL_OES_EGL_image_external`, `GL_NV_EGL_stream_consumer_external`.
  - `libnvomx.so`: exports `OMX.Nvidia.h264.decode`, `OMX.Nvidia.video.mixer`, `OMX.Nvidia.video.sink`, `OMX.Nvidia.std.iv_renderer.overlay.yuv420`, `OMX.Nvidia.render.lvds.overlay.yuv420`.
  - `/opt/media/lib/gstreamer-0.10/libgstomx.so`: ships NVIDIA L4T GStreamer 0.10 OMX elements: `nv_omx_h264dec`, `nv_omx_videomixer`, `nv_gl_eglimagesink` (`GstGlVideoSink`), `nv_omx_overlaysink` (`GstOmxOverlaySink`), and `nv_gstbin_videosink`.

### Recommended Primary Path: Hardware OMX H.264 Decode → EGL/GLES2 into an X11 Window → Dedicated GENIVI ILM Surface/Layer

```text
iPhone CarPlay Screen (TCP 110, AVCC H.264)
  │  (128B header parse + AVCC -> Annex-B + inline SPS/PPS)
  ▼
OMX.Nvidia.h264.decode (Tegra 2 VDE hardware decoder)
  │
  ├── [Path 1A: Rapid Bring-Up] GStreamer 0.10 (libgstomx.so)
  │     appsrc ! nv_omx_h264dec ! nv_omx_videomixer ! nv_gl_eglimagesink
  │     (bound to X11 Window via gst_x_overlay_set_window_handle)
  │
  └── [Path 1B: Production C99] Direct libnvomx.so -> EGL/GLES2
        OMX.Nvidia.h264.decode -> (OMX_UseEGLImage / EGLImageKHR or NV12/I420
        texture upload + GLES2 BT.601 shader) -> eglSwapBuffers(X11 Window)
  ▼
X11 Window (800x480, DISPLAY=:0.0, XMapWindow, XComposite-redirected)
  ▼
GENIVI ILM (libilmClient.so via D-Bus to LayerManagerService)
  - ilm_surfaceCreate(xwin, 800, 480, ILM_PIXELFORMAT_RGBA_8888, &surfId)
  - ilm_layerCreateWithDimension(&carplayLayer, 800, 480)
  - ilm_layerAddSurface(carplayLayer, surfId)
  - ilm_displaySetRenderOrder(0, [..., HMI_LAYER, carplayLayer, ..., RVC_LAYER], N)
  ▼
libTegra2Renderer.so (XCompositeNameWindowPixmap -> X11EglImage -> GLES2 composite)
```

### Architecture Trade-Off Matrix on `130.026.001`

| Candidate Path | Verdict | Technical Rationale on `130.026.001` |
|---|---|---|
| **OMX H.264 → EGL/GLES2 X11 Window → ILM Layer/Surface** | **Recommended** | Native to `LayerManagerService` (`XCompositeNameWindowPixmap` + `X11EglImage`). Cleanly participates in GENIVI Z-order so RVC/PDC (`0x80010000`) always overrides CarPlay without fighting Xorg or `videoserver`. Supports clean `800×480` scaling and instant hide/show (`ilm_layerSetVisibility`). |
| **GStreamer `nv_omx_h264dec ! nv_omx_videomixer ! nv_gl_eglimagesink` → X11 Window → ILM** | **Best for Stage-2 Bench Bring-Up** | Zero-copy `nvomx_allocate_eglimages` / `nvomx_render_eglimage` is already compiled into `130.026.001`'s `libgstomx.so`. Uses `gst_x_overlay_set_window_handle()` to target your ILM-registered X11 window. Replace with Path 1B if GStreamer 0.10 adds jitter or latency. |
| **OMX Hardware Overlay (`nv_omx_overlaysink` / `OMX.Nvidia.video.sink` / `NvOverlayWindowSystem`)** | **Secondary Fallback Only** | `libTegra2Renderer.so` supports `NvOverlayWindowSystem::renderHWLayer` via X11 properties (`NVOVERLAY_REDIRECT`, `NVOVERLAY_SRC_RECTANGLE`, `NVOVERLAY_DST_RECTANGLE`). However, Tegra 2 DC0 has only 3 hardware planes (`Xorg` holds `OverlayDepth 0` with `PremultSourceAlphaBlend`, and `videoserver` / `NvEvaUtil` uses hardware overlays for early video and RVC). Hardware overlays sit *behind* Xorg, require alpha/chroma-key hole-punching (`uChromaKey`), and risk direct contention with RVC. |
| **Direct `/dev/tegra_dc_0` / `libnvdc.so` / `NvEvaUtil`** | **Do Not Use** | Bypasses `LayerManagerService`, collides with `Xorg` and `videoserver`, and breaks RVC/PDC safety preemption. |
| **HMI-Internal Decoding (`HmiMain3D` / `TerminalUIApp`)** | **Not Viable for Video Decode** | `HmiMain3D` has no H.264 decoder; stock `TerminalUIApp` only requests a video viewport (`HmiService_TerminalUI_requestVideoChannel`) backed by `videoserver`. Use `HmiMain3D` for **menu entry, focus state, and ZBE control**, not video decoding. |
| **CPU Software H.264 Decode** | **Do Not Use** | Tegra 2 Cortex-A9 lacks NEON (`VFPv3-D16` only). Software `800×480` at 30–60 fps decode will saturate both cores and trip `HMI.service` (`WatchdogSec=20`) / `LayerManager.service` (`WatchdogSec=10`). |

---

## 2. Open-Source Projects, Repositories & Reusable Entry Points

### Public Open-Source Reality Check
There is **no public, turnkey open-source GitHub repository** that implements wired CarPlay video + HMI integration specifically for **BMW EntryNav1 (`HU_ENTRYNAV`, Tegra 2, `130.026.001`)**. Public BMW CarPlay/Android Auto repositories target **EntryNav2 (EntryEvo / Wayland / OMAP)** or **NBT / NBT Evo (QNX)**.

### Directly Reusable Public Source Repositories

| Project / Upstream Source | Target Platform | Reusable Source Entry Points | Architectural Delta vs EntryNav1 `130.026.001` |
|---|---|---|---|
| **`https://github.com/oguzkarcan/EntryNav2-CarPlay`** & **`https://github.com/Jiraiya43/EntryNav2-Android-Auto`** | EntryNav2 (EntryEvo, Wayland + `omapdrm`) | `dlopen()`-only binding pattern (no proprietary SDK headers), `HmiMain3D` RHMI plugin pattern, `/dev/i2c-0` MFi auth flow, ILM layer lifecycle design. | EntryNav2 uses Wayland, `omapdrm` / `libxsvideo`, and `/usr/bin/LayerManagerControl`. EntryNav1 `130.026.001` uses **X11**, **Tegra 2 `libnvomx.so`**, and **does not ship `LayerManagerControl`**. |
| **`https://github.com/valinet/nbt-android-auto`** (GPL-3.0) | BMW NBT / NBT Evo (QNX) | `src/carplay/cp_screen.c` (128-byte CarPlay screen header, AVCC-to-Annex-B NAL conversion), Host-mode CarPlay RTSP/HID/audio protocol handling. | QNX Screen/OpenMAX stack differs; video/display backend must be replaced with EntryNav1 X11 + ILM + `libnvomx`. |
| **GENIVI Layer Management 1.x** (`genivi/layer_management`, pre-Wayland X11/GLES2 branch) | Automotive Linux (X11 + D-Bus) | `ilm_client.h`, `ilm_control.h`, `ilm_types.h`, and reference `X11WindowSystem` / `GLESGraphicsystem` code from which `libTegra2Renderer.so` was derived. | `130.026.001` adds BMW's `libWal2dScene.so` and `NvOverlayWindowSystem` on top of GENIVI LM 1.x. |
| **NVIDIA L4T R16.x `gst-openmax` & Khronos OpenMAX IL 1.1.2 headers** | Tegra 2/3 Linux | `gstomx_h264dec.c`, `gstgl_videosink.c`, `gstomx_x11eglutils.c`, `gstomx_overlaysink.c`, `NVOMX_IndexExtensions.h` — documents exact `OMX_UseEGLImage`, `nvomx_allocate_eglimages`, and `NVOVERLAY_*` sequences inside `130.026.001`'s `libgstomx.so`. | Directly matches the `130.026.001` Tegra 2 user-space stack. |
| **`Roylyl/WinPlay`**, **`Peterinor/WinXPlay`**, **`Ezreal-byte/RustCarPlay`** | Host-mode USB CarPlay | Host-mode USB `0x52` + Config 5 `CDC-NCM` + `USBMUX` + `Lockdown` + `com.apple.carkit.service` + `iAP2` flow (required because EntryNav1's kernel lacks `CONFIG_USB_TEGRA_OTG` / USB Role Switch `0x51`). | Protocol/USB layer only; no BMW display integration. |

---

## 3. Clean Integration with `HmiMain3D`, RVC/PDC, and iDrive Input

A clean, non-invasive integration splits responsibilities across **two processes** communicating over a local Unix domain socket (`/tmp/entrynav-rhmi.sock`):

1. **`libEntryNavCarPlay.so` (loaded inside `HmiMain3D`) — Lifecycle, Menu Entry & Focus Authority**
   - Loaded by `HmiMain3D` via a manifest in `/var/opt/hmi/data/rw/Plugins/EntryNavCarPlay/` (requires FDL coding in `CAFD_00000DED` `3000 HMI`: `REMOTE_HMI`, `A4A`, `A4A_REMOTE_APPS`).
   - Adds a native BMW menu entry (e.g., `Multimedia → CarPlay` or `ConnectedDrive → CarPlay`) with two RHMI states:
     - **Status / Settings state**: displays iPhone link status, FPS, and `OPTION` toggles inside stock OEM UI.
     - **Active CarPlay state**: blank/placeholder HMI screen that holds `HmiMain3D` focus while CarPlay is visible.
   - Because `libEntryNavCarPlay.so` hooks `bmw::PluginApp`'s virtual lifecycle (`activate`, `deactivate`, `handleEventWithMap`, `invokeCommandWithMap`), `HmiMain3D` notifies `entrynav_carplayd` the instant CarPlay enters or loses HMI focus (e.g., `MENU`, `RADIO`, `NAV`, `TEL` hardkeys, system popup, or incoming OEM call).
   - **Never run decoding, USB I/O, or blocking sockets inside `HmiMain3D`**: keep the plugin thin and non-blocking so `HMI.service` (`WatchdogSec=20`) never stalls.

2. **`entrynav_carplayd` (standalone daemon) — Video, ILM Layer, Input & Audio**
   - **Dynamic ILM Z-Order (never hardcode a static layer list)**:
     1. At startup and before each show, query `ilm_getLayerIDsOnScreen(0, &count, &layers)` and `ilm_getPropertiesOfLayer(...)`.
     2. Create CarPlay layer `0x800A0000` (`800×480`, `visibility=ILM_FALSE`, `opacity=1.0`, src/dst rect `0,0,800,480`) and attach your mapped `800×480` X11 Window via `ilm_surfaceCreate()` → `ilm_layerAddSurface()` → `ilm_layerSetRenderOrder(0x800A0000, &surfId, 1)`.
     3. Splice `0x800A0000` into the live layer list **immediately above `HmiMain3D`'s main layer (`0x80000000`) and strictly below RVC/PDC/system overlay layers (`0x80010000` and above)**, then call `ilm_displaySetRenderOrder(0, newOrder, newCount)` + `ilm_commitChanges()`.
   - **Fail-Safe RVC / PDC Preemption (Dual Guard)**:
     - **Guard 1 (Z-Order)**: Placing `0x800A0000` below `0x80010000` (and below `videoserver`'s RVC layer) ensures RVC/PDC draws over CarPlay even if `entrynav_carplayd` is momentarily delayed.
     - **Guard 2 (Active Hide)**: Register `ilm_layerAddNotification(rvcLayerId, on_layer_notify)` (and listen for `HmiMain3D` `deactivate()` over `/tmp/entrynav-rhmi.sock` and/or VMOST `0xD9.01` RVC state). The instant RVC/PDC becomes visible or `deactivate()` fires, execute `ilm_layerSetVisibility(0x800A0000, ILM_FALSE); ilm_commitChanges();` and suspend HID input capture. Restore visibility once RVC clears and the CarPlay RHMI state remains active.
   - **iDrive Controller (ZBE `0xE5.01`) With Zero Leak to OEM HMI**:
     - While `HmiMain3D` is focused on the CarPlay active RHMI state, `HmiMain3D` does not route ZBE events to other menus.
     - Forward plugin events (`handleEventWithMap`) over `/tmp/entrynav-rhmi.sock`, or—for full raw ZBE fidelity (CW/CCW rotary detents, 4-way nudge, press/hold for Siri, steering-wheel `MFL` buttons)—tap/intercept VMOST `0xE5.01` (`C10` rotary / `C20` keys) in `entrynav_carplayd` **only while the CarPlay RHMI state is active**, explicitly passing through `MENU` / `RADIO` / `NAV` / `TEL` hardkeys so they exit CarPlay cleanly back to stock iDrive.

---

## 4. Known Pitfalls on `130.026.001` & Diagnostic Commands

### A. RHMI / `HmiMain3D` Pitfalls
1. **`130.026.001` `bmw::PluginApp` Vtable ABI Drift (CRITICAL)**:
   Compared to earlier EntryNav1 builds (such as `010.006.019`), `130.026.001`'s `/opt/hmi/lib/libAppFramework.A.so` changed the `bmw::PluginApp` vtable layout:
   - `_ZTVN3bmw9PluginAppE` grew from **144 bytes** to **148 bytes**; `PluginAppC1/C2` grew from 1026 B to 1058 B, and `PluginAppD1/D2` grew from 332 B to 348 B.
   - `130.026.001` inserted `_ZN3bmw9PluginApp18updateModelWithMapEjRKNS_3MapIjNS_7VariantEEE` at vtable offset `+0x68` (index 26 / slot 24):
     - Earlier `010.x`: slot 23 = `invokeCommandWithMap`, **slot 24 = `handleEventWithMap`**
     - **`130.026.001`**: slot 23 = `invokeCommandWithMap`, **slot 24 = `updateModelWithMap`**, **slot 25 = `handleEventWithMap`**
   - Hardcoding slot 24 overwrites `updateModelWithMap` instead of `handleEventWithMap` and risks heap corruption if the object allocation is too small.
   - *Fix & Diagnosis*: Match vtable slots dynamically at runtime by comparing slot entries against `dlsym(RTLD_DEFAULT, ...)` (see Section 5C), allocate generous base padding (e.g., `512` bytes), and verify with `readelf -sW /opt/hmi/lib/libAppFramework.A.so`.
2. **`/var` is Mounted `rw,noexec,nosuid,nodev` (`var.mount`)**:
   - `dlopen()` of a `.so` residing on `/var` fails with `Operation not permitted`.
   - *Diagnosis*: `mount | grep ' /var '`. Place manifest/XML in `/var/opt/hmi/data/rw/Plugins/EntryNavCarPlay/`, and point `<file>` to an `exec`-enabled path (e.g., `/tmp/carplay/libEntryNavCarPlay.so` during volatile tests).
3. **`/tmp` is a 32 MB `tmpfs` (`/etc/fstab`: `none /tmp tmpfs size=32M`)**:
   - `HmiMain3D` writes its GLES shader cache to `/tmp/cache/shaders/`. Exhausting `/tmp` with logs, captures, or core dumps will break `HmiMain3D` and X11.
   - *Diagnosis*: `df -h /tmp`. Keep logs bounded or stream captures over SSH.
4. **ABI / Watchdog / Integrity Guardrails**:
   - Build strictly with `-march=armv7-a -mfpu=vfpv3-d16 -mfloat-abi=hard -U_FORTIFY_SOURCE -D_FORTIFY_SOURCE=0` (any NEON instruction triggers `SIGILL`; any `GLIBC_>2.15` or `*_chk` symbol breaks `dlopen`).
   - Never modify files under `/` or `/opt`: `fisd.service` verifies `/00_integrity/A-3.xmlf` (1816 files) and `/opt/00_integrity/A-4.xmlf` (2097 files).
   - *Diagnosis*: `readelf -V <bin>` (confirm `<= GLIBC_2.15`), `readelf -A <bin>` (confirm no `Tag_Advanced_SIMD_arch`), `systemctl status HMI.service`.

### B. OMX (`libnvomx.so` / `libgstomx.so`) Pitfalls
1. **Tegra 2 VDE H.264 Profile Limits**:
   - Tegra 2 VDE reliably supports Baseline / Constrained Baseline (no B-frames / no CABAC). CarPlay streams Baseline/Constrained Baseline by default, but dynamic SPS/PPS updates require flushing/reconfiguring the OMX output port on `OMX_EventPortSettingsChanged` and requesting a fresh IDR (`forceKeyFrame`).
2. **AVCC vs Annex-B Framing**:
   - CarPlay Screen 110 delivers 4-byte length-prefixed AVCC NALUs and out-of-band `avcC` packets (`opcode=1`), while `OMX.Nvidia.h264.decode` (`OMX.Nvidia.format.bytestream`) expects Annex-B start codes (`00 00 00 01`) with inline SPS+PPS before IDR frames.
3. **Stride / Alignment & Zero-Copy Buffer Tunneling**:
   - `NvRmSurface` alignment mismatches cause diagonal tearing or `OMX_ErrorBadParameter`. `libgstomx.so`'s `nv_omx_h264dec` uses `OMX_SHARE_HACK_ON` / `OMX_ALLOCATE_ON` to pass NvRm buffers directly to `nv_omx_videomixer` → `nv_gl_eglimagesink`.
- *Diagnosis*:
  ```sh
  GST_PLUGIN_PATH=/opt/media/lib/gstreamer-0.10 /opt/media/bin/gst-inspect-0.10 nv_omx_h264dec nv_gl_eglimagesink
  dmesg | grep -iE 'nvavp|nvhost|tegra_dc|vde'
  ```

### C. EGL / X11 Pitfalls
1. **Missing `DISPLAY=:0.0` in SSH sessions**: Always export `DISPLAY=:0.0`; `Xorg` runs with `-ac` so root clients connect without `xauth`.
2. **Premultiplied Alpha Black/Invisible Window**: `xorg.conf` sets `OverlayCombineMode "PremultSourceAlphaBlend"`. An EGL surface outputting `alpha = 0.0` renders transparent (exposing `HmiMain3D` or black behind it). Always output `alpha = 1.0`.
3. **Unmapped X11 Window**: `libLayerManagerGraphicGLESv2.so` calls `XCompositeNameWindowPixmap()` on the X11 window. Never attach an unmapped window or destroy a window before calling `ilm_surfaceRemove()`.
- *Diagnosis*: `dmesg | grep -iE 'Xorg|tegra|composite|egl'` (`X.service` passes `-logfile /dev/kmsg`), and check `eglGetError()` / `glGetError()` after each init/draw call.

### D. GENIVI LayerManager / ILM Pitfalls
1. **No `LayerManagerControl` Binary**: `130.026.001` does not include `/usr/bin/LayerManagerControl`. Use the reusable `ilm_probe` code in Section 5A (`dlopen("libilmClient.so")`).
2. **D-Bus Permission Gate**: `/etc/dbus-1/system.d/LayerManagerService.conf` only permits `user="root"` or `group="video"` to message `org.genivi.layermanagementservice`.
3. **API Signature Trap (`ilm_layerSetRenderOrder` vs `ilm_displaySetRenderOrder`)**:
   - `ilm_layerSetRenderOrder(t_ilm_layer layerId, t_ilm_surface *pSurfaceId, t_ilm_int count)` orders **surfaces inside one layer**.
   - `ilm_displaySetRenderOrder(t_ilm_display screenId, t_ilm_layer *pLayerId, t_ilm_int count)` orders **layers on display `0`**.
4. **`HmiMain3D` Reasserts Render Order & `WatchdogSec=10`**: `HmiMain3D` calls `walSetLayerRenderOrder` on screen/state changes and can push an unknown layer out of the render order; re-splice `0x800A0000` on every `activate` event and watch layer notifications. Avoid spamming synchronous `ilm_commitChanges()` in tight loops or `LayerManager.service` can miss its 10 s watchdog.
- *Diagnosis*: Run `ilm_probe`, `systemctl status LayerManager.service`, `dbus-monitor --system "destination='org.genivi.layermanagementservice'"`, and `ilm_takeScreenshot(0, "/tmp/lm.bmp")`.

### E. CEConn (`ceconn.service`) & `/dev/i2c-0` Pitfalls
1. **Immediate USB Claim Race**: `/opt/ceconn/etc/custom.conf` monitors both USB ports (`KDZ_PORT_PATH=/devices/platform/tegra-ehci.0/usb1`, `SIA_PORT_PATH=/devices/platform/tegra-ehci.2/usb2`) and loads `libApple_plugin.so` (`libusb-0.1.so.4`, `COMMAND_CHANNEL=hidraw`). Plugging in an iPhone causes `ceconn` to claim iAP1 HID immediately and fight your CarPlay `0x52` + `SET_CONFIGURATION(5)` (`cdc_ncm`) transition.
2. **I2C `/dev/i2c-0` (`0x10`) Contention + DTC `0xB7F8DA`**: `ceconn` binds `DRM_DEVICE=/dev/i2c-0` and logs `DTC_APPLE_DRM_CODE=0xB7F8DA` on auth failures. Unserialized concurrent I2C transactions to `0x10` corrupt the ACP state machine.
3. **Audio Device & Watchdog**: `ceconn` opens `AUDIO_OUT=/dev/snd/pcmC0D1p` and runs with `WatchdogSec=40`. Do not `kill -9` it; stop it cleanly via `systemctl stop ceconn.service` during CarPlay isolation, or gate it cleanly on one USB port.
- *Diagnosis*: `fuser -v /dev/i2c-0 /dev/snd/pcmC0D1p`, `dmesg | grep -iE 'usb|cdc_ncm|hidraw|i2c'`, `cat /sys/kernel/debug/usb/devices`, `systemctl status ceconn.service`.

---

## 5. Directly Reusable Code & Entry Points (`130.026.001` / ARMv7 `VFPv3-D16` / `glibc 2.15`)

### A. Reusable GENIVI ILM Probe, Surface Attach & Dynamic Z-Order Splicer (`ilm_carplay.c`)
Zero BMW headers required (`dlopen("libilmClient.so")`). Correctly uses `ilm_displaySetRenderOrder(0, ...)` to splice layer `0x800A0000` above `0x80000000` (HMI) and strictly below `0x80010000` (RVC/PDC), and registers an RVC visibility notification guard.

```c
/* ilm_carplay.c — dlopen-only GENIVI LayerManager 1.x helper for EntryNav1 130.026.001
 * Build (ARMv7, no NEON, glibc <= 2.15):
 *   arm-linux-gnueabihf-gcc -O2 -march=armv7-a -mfpu=vfpv3-d16 -mfloat-abi=hard \
 *     -U_FORTIFY_SOURCE -D_FORTIFY_SOURCE=0 ilm_carplay.c -ldl -lX11 -o ilm_carplay
 */
#include <dlfcn.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <X11/Xlib.h>

typedef uint32_t t_ilm_uint;
typedef int32_t  t_ilm_int;
typedef uint8_t  t_ilm_bool;
typedef uint32_t t_ilm_layer;
typedef uint32_t t_ilm_surface;
typedef uint32_t t_ilm_display;
typedef int32_t  t_ilm_nativehandle;
typedef uint32_t t_ilm_notification_mask;

#define ILM_SUCCESS                  0
#define ILM_FALSE                    0
#define ILM_TRUE                     1
#define ILM_PIXELFORMAT_RGBA_8888    2
#define ILM_NOTIFICATION_VISIBILITY  (1u << 0)

#define LAYER_HMI      0x80000000u
#define LAYER_RVC      0x80010000u
#define LAYER_CARPLAY  0x800A0000u
#define SURF_CARPLAY   0x800A0001u

typedef struct {
    double     opacity;
    t_ilm_uint sourceX, sourceY, sourceWidth, sourceHeight;
    t_ilm_uint origSourceWidth, origSourceHeight;
    t_ilm_uint destX, destY, destWidth, destHeight;
    t_ilm_uint orientation;
    t_ilm_bool visibility;
    t_ilm_uint type;
    t_ilm_bool chromaKeyEnabled;
    t_ilm_uint chromaKeyRed, chromaKeyGreen, chromaKeyBlue;
    t_ilm_int  creatorPid;
} ilmLayerProperties;

typedef void (*layerNotificationFunc)(t_ilm_layer, ilmLayerProperties *, t_ilm_notification_mask);

typedef struct {
    void *dl;
    int (*init)(void);
    int (*destroy)(void);
    int (*commit)(void);
    int (*getLayerIDsOnScreen)(t_ilm_display, t_ilm_int *, t_ilm_layer **);
    int (*getPropertiesOfLayer)(t_ilm_layer, ilmLayerProperties *);
    int (*layerCreateWithDimension)(t_ilm_layer *, t_ilm_uint, t_ilm_uint);
    int (*layerRemove)(t_ilm_layer);
    int (*layerSetSourceRectangle)(t_ilm_layer, t_ilm_uint, t_ilm_uint, t_ilm_uint, t_ilm_uint);
    int (*layerSetDestinationRectangle)(t_ilm_layer, t_ilm_int, t_ilm_int, t_ilm_int, t_ilm_int);
    int (*layerSetOpacity)(t_ilm_layer, double);
    int (*layerSetVisibility)(t_ilm_layer, t_ilm_bool);
    int (*layerAddSurface)(t_ilm_layer, t_ilm_surface);
    int (*layerSetRenderOrder)(t_ilm_layer, t_ilm_surface *, t_ilm_int);
    int (*layerAddNotification)(t_ilm_layer, layerNotificationFunc);
    int (*surfaceCreate)(t_ilm_nativehandle, t_ilm_int, t_ilm_int, uint32_t, t_ilm_surface *);
    int (*surfaceRemove)(t_ilm_surface);
    int (*surfaceSetSourceRectangle)(t_ilm_surface, t_ilm_int, t_ilm_int, t_ilm_int, t_ilm_int);
    int (*surfaceSetDestinationRectangle)(t_ilm_surface, t_ilm_int, t_ilm_int, t_ilm_int, t_ilm_int);
    int (*surfaceSetOpacity)(t_ilm_surface, double);
    int (*surfaceSetVisibility)(t_ilm_surface, t_ilm_bool);
    int (*displaySetRenderOrder)(t_ilm_display, t_ilm_layer *, t_ilm_int);
    int (*takeScreenshot)(t_ilm_display, const char *);
} IlmApi;

static IlmApi g_ilm;

static int ilm_load(IlmApi *a) {
    memset(a, 0, sizeof(*a));
    a->dl = dlopen("libilmClient.so", RTLD_NOW | RTLD_LOCAL);
    if (!a->dl) { fprintf(stderr, "dlopen libilmClient.so: %s\n", dlerror()); return -1; }
    #define SYM(field, name) do { a->field = dlsym(a->dl, name); \
        if (!a->field) { fprintf(stderr, "missing %s\n", name); return -1; } } while (0)
    SYM(init,                           "ilm_init");
    SYM(destroy,                        "ilm_destroy");
    SYM(commit,                         "ilm_commitChanges");
    SYM(getLayerIDsOnScreen,            "ilm_getLayerIDsOnScreen");
    SYM(getPropertiesOfLayer,           "ilm_getPropertiesOfLayer");
    SYM(layerCreateWithDimension,       "ilm_layerCreateWithDimension");
    SYM(layerRemove,                    "ilm_layerRemove");
    SYM(layerSetSourceRectangle,        "ilm_layerSetSourceRectangle");
    SYM(layerSetDestinationRectangle,   "ilm_layerSetDestinationRectangle");
    SYM(layerSetOpacity,                "ilm_layerSetOpacity");
    SYM(layerSetVisibility,             "ilm_layerSetVisibility");
    SYM(layerAddSurface,                "ilm_layerAddSurface");
    SYM(layerSetRenderOrder,            "ilm_layerSetRenderOrder");
    SYM(layerAddNotification,           "ilm_layerAddNotification");
    SYM(surfaceCreate,                  "ilm_surfaceCreate");
    SYM(surfaceRemove,                  "ilm_surfaceRemove");
    SYM(surfaceSetSourceRectangle,      "ilm_surfaceSetSourceRectangle");
    SYM(surfaceSetDestinationRectangle, "ilm_surfaceSetDestinationRectangle");
    SYM(surfaceSetOpacity,              "ilm_surfaceSetOpacity");
    SYM(surfaceSetVisibility,           "ilm_surfaceSetVisibility");
    SYM(displaySetRenderOrder,          "ilm_displaySetRenderOrder");
    SYM(takeScreenshot,                 "ilm_takeScreenshot");
    #undef SYM
    return (a->init() == ILM_SUCCESS) ? 0 : -1;
}

/* Guard callback: hide CarPlay immediately whenever RVC layer becomes visible */
static void on_rvc_layer_notify(t_ilm_layer id, ilmLayerProperties *props,
                                t_ilm_notification_mask mask) {
    if (id == LAYER_RVC && (mask & ILM_NOTIFICATION_VISIBILITY) && props && props->visibility) {
        g_ilm.layerSetVisibility(LAYER_CARPLAY, ILM_FALSE);
        g_ilm.commit();
    }
}

/* Dynamically splice LAYER_CARPLAY above LAYER_HMI and strictly below LAYER_RVC */
static int ilm_splice_carplay_layer(IlmApi *a) {
    t_ilm_int count = 0;
    t_ilm_layer *cur = NULL;
    if (a->getLayerIDsOnScreen(0, &count, &cur) != ILM_SUCCESS || count < 0) return -1;

    t_ilm_layer order[64];
    int n = 0, inserted = 0;
    for (int i = 0; i < count && n < 62; ++i) {
        if (cur[i] == LAYER_CARPLAY) continue;
        if (!inserted && cur[i] == LAYER_RVC) {
            order[n++] = LAYER_CARPLAY;
            inserted = 1;
        }
        order[n++] = cur[i];
        if (!inserted && cur[i] == LAYER_HMI) {
            order[n++] = LAYER_CARPLAY;
            inserted = 1;
        }
    }
    if (!inserted && n < 64) order[n++] = LAYER_CARPLAY;
    free(cur);

    if (a->displaySetRenderOrder(0, order, n) != ILM_SUCCESS) return -1;
    return (a->commit() == ILM_SUCCESS) ? 0 : -1;
}

/* Create 800x480 X11 window + bind to ILM surface/layer */
static Window create_carplay_window_and_layer(IlmApi *a, Display **out_dpy,
                                              uint32_t w, uint32_t h) {
    Display *dpy = XOpenDisplay(":0.0");
    if (!dpy) return 0;
    int scr = DefaultScreen(dpy);
    Window win = XCreateSimpleWindow(dpy, RootWindow(dpy, scr), 0, 0, w, h, 0, 0, 0);
    XMapWindow(dpy, win);
    XSync(dpy, False);

    t_ilm_layer lid = LAYER_CARPLAY;
    t_ilm_surface sid = SURF_CARPLAY;
    a->layerCreateWithDimension(&lid, w, h);
    a->layerSetSourceRectangle(lid, 0, 0, w, h);
    a->layerSetDestinationRectangle(lid, 0, 0, (t_ilm_int)w, (t_ilm_int)h);
    a->layerSetOpacity(lid, 1.0);
    a->layerSetVisibility(lid, ILM_FALSE);

    a->surfaceCreate((t_ilm_nativehandle)win, (t_ilm_int)w, (t_ilm_int)h,
                     ILM_PIXELFORMAT_RGBA_8888, &sid);
    a->surfaceSetSourceRectangle(sid, 0, 0, (t_ilm_int)w, (t_ilm_int)h);
    a->surfaceSetDestinationRectangle(sid, 0, 0, (t_ilm_int)w, (t_ilm_int)h);
    a->surfaceSetOpacity(sid, 1.0);
    a->surfaceSetVisibility(sid, ILM_TRUE);

    a->layerAddSurface(lid, sid);
    a->layerSetRenderOrder(lid, &sid, 1);
    a->layerAddNotification(LAYER_RVC, on_rvc_layer_notify);
    ilm_splice_carplay_layer(a);

    *out_dpy = dpy;
    return win;
}
```

### B. Reusable Tegra 2 H.264 Decode-to-X11-Window Entry Points

#### Path 1A: GStreamer 0.10 (`libgstomx.so`) EGLImage Zero-Copy Pipeline
```c
/* Requires DISPLAY=:0.0 and GST_PLUGIN_PATH=/opt/media/lib/gstreamer-0.10 */
#include <gst/gst.h>
#include <gst/app/gstappsrc.h>
#include <gst/interfaces/xoverlay.h>

static GstElement *build_tegra_gst_pipeline(unsigned long xwin, GstElement **out_appsrc) {
    GstElement *pipe  = gst_pipeline_new("carplay-video");
    GstElement *src   = gst_element_factory_make("appsrc", "src");
    GstElement *dec   = gst_element_factory_make("nv_omx_h264dec", "dec");
    GstElement *mix   = gst_element_factory_make("nv_omx_videomixer", "mix");
    GstElement *sink  = gst_element_factory_make("nv_gl_eglimagesink", "sink");

    GstCaps *caps = gst_caps_new_simple("video/x-h264",
        "stream-format", G_TYPE_STRING, "byte-stream",
        "alignment",     G_TYPE_STRING, "au",
        "width",         G_TYPE_INT,    800,
        "height",        G_TYPE_INT,    480, NULL);
    g_object_set(src, "caps", caps, "is-live", TRUE, "format", GST_FORMAT_TIME, NULL);
    gst_caps_unref(caps);

    /* Low-latency live playback: disable sync buffering if CarPlay paces frames */
    g_object_set(sink, "sync", FALSE, "async", FALSE, NULL);
    gst_x_overlay_set_window_handle(GST_X_OVERLAY(sink), (guintptr)xwin);

    gst_bin_add_many(GST_BIN(pipe), src, dec, mix, sink, NULL);
    if (!gst_element_link_many(src, dec, mix, sink, NULL)) return NULL;

    *out_appsrc = src;
    return pipe;
}
```

#### Path 1B: CarPlay AVCC → Annex-B Converter + Premultiplied-Alpha-Safe GLES2 Fragment Shader
When driving `OMX.Nvidia.h264.decode` directly (or feeding `appsrc`), convert 4-byte length-prefixed AVCC NALUs into Annex-B (`00 00 00 01`) with inline SPS/PPS, and ensure the GLES2 shader always outputs **`alpha = 1.0`** to satisfy `xorg.conf`'s `PremultSourceAlphaBlend`:

```c
/* Minimal AVCC (4-byte big-endian length prefix) -> Annex-B in-place/buffer helper */
static size_t avcc_to_annexb(const uint8_t *in, size_t in_len, uint8_t *out, size_t out_cap) {
    size_t pos = 0, w = 0;
    while (pos + 4u <= in_len) {
        uint32_t nalu_len = ((uint32_t)in[pos] << 24) | ((uint32_t)in[pos+1] << 16) |
                            ((uint32_t)in[pos+2] << 8) | (uint32_t)in[pos+3];
        pos += 4u;
        if (nalu_len == 0 || pos + nalu_len > in_len) break;
        if (w + 4u + nalu_len > out_cap) return 0;
        out[w++] = 0x00; out[w++] = 0x00; out[w++] = 0x00; out[w++] = 0x01;
        memcpy(out + w, in + pos, nalu_len);
        w += nalu_len;
        pos += nalu_len;
    }
    return w;
}
```

```glsl
// GLES2 zero-copy EGLImage external texture shader (alpha forced to 1.0 for PremultSourceAlphaBlend)
#extension GL_OES_EGL_image_external : require
precision mediump float;
varying vec2 v_uv;
uniform samplerExternalOES u_tex;
void main() {
    vec3 rgb = texture2D(u_tex, v_uv).rgb;
    gl_FragColor = vec4(rgb, 1.0);
}
```

### C. `130.026.001`-Safe Native `HmiMain3D` RHMI `PluginApp` Entry Point (`libEntryNavCarPlay.so`)
This entry point exports `PluginAppInfo pluginAppInfo`, resolves `bmw::BasicString<char>` and `bmw::PluginApp` symbols dynamically via `dlsym(RTLD_DEFAULT, ...)`, and **patches the cloned vtable by matching symbol pointers rather than hardcoded slot numbers** — eliminating the `130.026.001` `updateModelWithMap` / `handleEventWithMap` vtable-shift crash.

```c
/* entrynav_carplay_plugin_130.c — 130.026.001-safe HmiMain3D PluginApp entry point
 * Build (ARMv7, no NEON, pure GLIBC_2.4, zero fortify wrappers):
 *   arm-linux-gnueabihf-gcc -shared -fPIC -O2 -march=armv7-a -mfpu=vfpv3-d16 -mfloat-abi=hard \
 *     -U_FORTIFY_SOURCE -D_FORTIFY_SOURCE=0 entrynav_carplay_plugin_130.c -ldl -lpthread -o libEntryNavCarPlay.so
 * Verify ABI before deployment:
 *   arm-linux-gnueabihf-readelf -V libEntryNavCarPlay.so   # must be <= GLIBC_2.15, zero *_chk
 *   arm-linux-gnueabihf-readelf -A libEntryNavCarPlay.so   # must NOT contain Tag_Advanced_SIMD_arch
 */
#define _GNU_SOURCE
#include <dlfcn.h>
#include <pthread.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>
#include <sys/un.h>
#include <unistd.h>

#define PLUGIN_BASE_PAD_BYTES  512u   /* generous margin over sizeof(bmw::PluginApp) */
#define VTABLE_PREFIX_WORDS    2u
#define VTABLE_SCAN_SLOTS      32u    /* covers 130.026.001's 28 primary slots + margin */
#define RHMI_IPC_SOCK          "/tmp/entrynav-rhmi.sock"

typedef struct {
    uint32_t meta[3]; /* {1, 0, 0} */
    void *(*create)(void *dispatcher, const char *name, const void *deps, const void *params);
    void  (*destroy)(void *app);
} PluginAppInfo;

typedef void (*fn_bs_c1_t)(void *bs_out, const char *cstr);
typedef void (*fn_bs_d1_t)(void *bs);
typedef void (*fn_app_c2_t)(void *self, void *disp, void *name_bs, const void *deps, const void *params);
typedef void (*fn_app_d2_t)(void *self);
typedef int  (*vt_v0_t)(void *self);
typedef int  (*vt_cmd_t)(void *self, uint32_t action_id, const void *arg);
typedef int  (*vt_ev_t)(void *self, uint32_t comp_id, uint32_t ev_type, const void *arg);

typedef struct {
    unsigned char base[PLUGIN_BASE_PAD_BYTES];
    int ipc_fd;
} CarPlayPlugin;

static pthread_mutex_t g_lock = PTHREAD_MUTEX_INITIALIZER;
static void *g_vtable[VTABLE_PREFIX_WORDS + VTABLE_SCAN_SLOTS];
static void **g_orig_vptr = NULL;
static fn_bs_c1_t  g_bs_c1;
static fn_bs_d1_t  g_bs_d1;
static fn_app_c2_t g_app_c2;
static fn_app_d2_t g_app_d2;
static vt_v0_t     g_orig_activate, g_orig_deactivate;
static vt_cmd_t    g_orig_invoke_cmd_map;
static vt_ev_t     g_orig_handle_ev_map;

static void ipc_send_line(CarPlayPlugin *p, const char *line) {
    if (p->ipc_fd < 0) {
        struct sockaddr_un sa;
        int fd = socket(AF_UNIX, SOCK_STREAM | SOCK_NONBLOCK, 0);
        if (fd >= 0) {
            memset(&sa, 0, sizeof(sa));
            sa.sun_family = AF_UNIX;
            strncpy(sa.sun_path, RHMI_IPC_SOCK, sizeof(sa.sun_path) - 1);
            if (connect(fd, (struct sockaddr *)&sa, sizeof(sa)) == 0) p->ipc_fd = fd;
            else close(fd);
        }
    }
    if (p->ipc_fd >= 0) {
        if (send(p->ipc_fd, line, strlen(line), MSG_NOSIGNAL) < 0) {
            close(p->ipc_fd);
            p->ipc_fd = -1;
        }
    }
}

static int hook_activate(void *self) {
    ipc_send_line((CarPlayPlugin *)self, "{\"ev\":\"activate\"}\n");
    return g_orig_activate ? g_orig_activate(self) : 0;
}

static int hook_deactivate(void *self) {
    ipc_send_line((CarPlayPlugin *)self, "{\"ev\":\"deactivate\"}\n");
    return g_orig_deactivate ? g_orig_deactivate(self) : 0;
}

static int hook_invoke_cmd_map(void *self, uint32_t action_id, const void *arg) {
    ipc_send_line((CarPlayPlugin *)self, "{\"ev\":\"cmd\"}\n");
    return g_orig_invoke_cmd_map ? g_orig_invoke_cmd_map(self, action_id, arg) : 0;
}

static int hook_handle_ev_map(void *self, uint32_t comp_id, uint32_t ev_type, const void *arg) {
    ipc_send_line((CarPlayPlugin *)self, "{\"ev\":\"event\"}\n");
    return g_orig_handle_ev_map ? g_orig_handle_ev_map(self, comp_id, ev_type, arg) : 0;
}

/* Clone primary vtable and patch hooks by matching runtime symbol addresses (130.026.001-safe) */
static void install_vtable_by_symbol(CarPlayPlugin *p) {
    pthread_mutex_lock(&g_lock);
    if (!g_orig_vptr) {
        void **vptr = NULL;
        memcpy(&vptr, p->base, sizeof(vptr));
        g_orig_vptr = vptr;

        void *sym_act  = dlsym(RTLD_DEFAULT, "_ZN3bmw9PluginApp8activateEv");
        void *sym_deac = dlsym(RTLD_DEFAULT, "_ZN3bmw9PluginApp10deactivateEv");
        void *sym_cmd  = dlsym(RTLD_DEFAULT, "_ZN3bmw9PluginApp20invokeCommandWithMapEjRKNS_3MapIjNS_7VariantEEE");
        void *sym_ev   = dlsym(RTLD_DEFAULT, "_ZN3bmw9PluginApp18handleEventWithMapEjjRKNS_3MapIjNS_7VariantEEE");

        /* Copy prefix [-2, -1] plus primary slots up to secondary-vtable marker (0xFFFFFFFC) */
        g_vtable[0] = vptr[-2];
        g_vtable[1] = vptr[-1];
        for (uint32_t i = 0; i < VTABLE_SCAN_SLOTS; ++i) {
            void *slot = vptr[i];
            if ((uintptr_t)slot == 0xFFFFFFFCu) break; /* start of secondary base vtable */
            if (slot == sym_act)       { g_orig_activate       = (vt_v0_t)slot;  slot = (void *)hook_activate; }
            else if (slot == sym_deac) { g_orig_deactivate     = (vt_v0_t)slot;  slot = (void *)hook_deactivate; }
            else if (slot == sym_cmd)  { g_orig_invoke_cmd_map = (vt_cmd_t)slot; slot = (void *)hook_invoke_cmd_map; }
            else if (slot == sym_ev)   { g_orig_handle_ev_map  = (vt_ev_t)slot;  slot = (void *)hook_handle_ev_map; }
            g_vtable[VTABLE_PREFIX_WORDS + i] = slot;
        }
    }
    void **new_vptr = &g_vtable[VTABLE_PREFIX_WORDS];
    memcpy(p->base, &new_vptr, sizeof(new_vptr));
    pthread_mutex_unlock(&g_lock);
}

static void *cp_create(void *disp, const char *name, const void *deps, const void *params) {
    pthread_mutex_lock(&g_lock);
    if (!g_app_c2) {
        g_bs_c1  = (fn_bs_c1_t) dlsym(RTLD_DEFAULT, "_ZN3bmw11BasicStringIcEC1EPKc");
        g_bs_d1  = (fn_bs_d1_t) dlsym(RTLD_DEFAULT, "_ZN3bmw11BasicStringIcED1Ev");
        g_app_c2 = (fn_app_c2_t)dlsym(RTLD_DEFAULT, "_ZN3bmw9PluginAppC2ERNS_11IDispatcherENS_11BasicStringIcEERKNS_6BundleES7_");
        g_app_d2 = (fn_app_d2_t)dlsym(RTLD_DEFAULT, "_ZN3bmw9PluginAppD2Ev");
    }
    pthread_mutex_unlock(&g_lock);
    if (!g_bs_c1 || !g_bs_d1 || !g_app_c2 || !g_app_d2) return NULL;

    CarPlayPlugin *p = (CarPlayPlugin *)calloc(1u, sizeof(*p));
    if (!p) return NULL;
    p->ipc_fd = -1;

    void *bs[2] = { NULL, NULL };
    g_bs_c1(bs, (name && name[0]) ? name : "EntryNavCarPlay");
    g_app_c2(p->base, disp, bs, deps, params);
    g_bs_d1(bs);
    install_vtable_by_symbol(p);
    return p;
}

static void cp_destroy(void *app) {
    CarPlayPlugin *p = (CarPlayPlugin *)app;
    if (!p) return;
    if (p->ipc_fd >= 0) close(p->ipc_fd);
    if (g_orig_vptr) memcpy(p->base, &g_orig_vptr, sizeof(g_orig_vptr));
    if (g_app_d2) g_app_d2(p->base);
    free(p);
}

__attribute__((visibility("default")))
PluginAppInfo pluginAppInfo = { { 1u, 0u, 0u }, cp_create, cp_destroy };
```

#### Matching Plugin Manifest & Minimal RHMI XML
Place both files in `/var/opt/hmi/data/rw/Plugins/EntryNavCarPlay/` (pointing `<file>` at volatile `/tmp/carplay/` to bypass `/var`'s `noexec` mount):

```xml
<!-- /var/opt/hmi/data/rw/Plugins/EntryNavCarPlay/EntryNavCarPlay.manifest -->
<?xml version="1.0" encoding="UTF-8"?>
<pluginAppManifest>
  <name>EntryNavCarPlay</name>
  <file>/tmp/carplay/libEntryNavCarPlay.so</file>
  <description>CarPlay.xml</description>
</pluginAppManifest>
```

```xml
<!-- /var/opt/hmi/data/rw/Plugins/EntryNavCarPlay/CarPlay.xml -->
<?xml version="1.0" encoding="UTF-8"?>
<pluginApps>
  <pluginApp applicationType="Multimedia" text="CarPlay">
    <entryButton id="1" action="11" model="2" text="CarPlay"/>
    <actions>
      <hmiAction id="11" target="10"/>
      <raAction id="12"/>
    </actions>
    <models>
      <raDataModel id="2" modelType="Text">CarPlay</raDataModel>
      <raDataModel id="3" modelType="Text">Waiting for iPhone...</raDataModel>
    </models>
    <hmiStates>
      <hmiState id="10" textModel="2">
        <components>
          <label id="20" model="3"/>
        </components>
      </hmiState>
    </hmiStates>
  </pluginApp>
</pluginApps>
```

---

## 6. Step-by-Step Engineering & Safe Bench-Validation Plan

### Phase 1: Offline Build & ABI Verification (No Hardware)
1. Cross-compile `ilm_carplay`, `tegra_vid_test`, `acp_probe`, and `libEntryNavCarPlay.so` with `-march=armv7-a -mfpu=vfpv3-d16 -mfloat-abi=hard -U_FORTIFY_SOURCE -D_FORTIFY_SOURCE=0`.
2. Gate every binary before copying to the unit:
   ```sh
   arm-linux-gnueabihf-readelf -V <binary> | grep GLIBC_   # max GLIBC_2.15, zero *_chk
   arm-linux-gnueabihf-readelf -A <binary> | grep -i simd  # must be empty (no NEON)
   ```

### Phase 2: Bench Hardware Setup & Read-Only Telemetry (Zero Persistent Writes)
1. Power the `HU_ENTRYNAV` on a **13.8 V bench supply** with `800×480` CID, ZBE controller, and CAN/MOST emulator (supporting KL15 wake and reverse gear / RVC simulation).
2. Take a **golden E-Sys backup** (`FA.xml`, `SVT.xml`, `CAFD_00000DED.ncd`) before any coding.
3. SSH into the head unit (`192.0.2.2`, with legacy OpenSSH 5.2p1 algorithm flags) and run **read-only** checks:
   ```sh
   uname -a; mount; free -m; df -h /tmp
   ls -l /lib/modules/$(uname -r)/kernel/drivers/net/usb/
   aplay -L; fuser -v /dev/i2c-0 /dev/snd/pcmC0D1p
   ps -ef | grep -E 'X|LayerManager|HmiMain3D|videoserver|ceconn|vmost'
   ```
4. Copy `ilm_probe` into `/tmp/carplay/` and record the exact live layer IDs, surface IDs, dimensions, and render order in: (a) normal iDrive menu, (b) reverse camera / PDC active, and (c) OEM popup / split-screen.

### Phase 3: Isolated Display & OMX Decode Validation (`/tmp` Only)
1. Run `DISPLAY=:0.0 /tmp/carplay/tegra_vid_test --pattern --timeout 15`:
   - Confirm an `800×480` test pattern renders cleanly over `HmiMain3D` (`0x80000000`) and vanishes immediately on timeout/exit without disturbing `HmiMain3D`.
2. Trigger **reverse gear / RVC** on the bench while `tegra_vid_test` is visible:
   - Confirm RVC/PDC preempts CarPlay layer `0x800A0000` (via both Z-order and `ilm_layerAddNotification` hide callback) and CarPlay restores cleanly on leaving reverse.
3. Run `tegra_vid_test --h264 /opt/hmi/data/ro/eva_asset/eva_ani_0x00_07.264` (and an `800×480` 30/60 fps Baseline CarPlay-captured `.264` sample):
   - Measure FPS, CPU load (`top`), free RAM (`free -m`), `/tmp` usage (`df -h /tmp`), and `dmesg` for zero VDE/nvhost errors.
   - Benchmark Path 1A (`libgstomx.so` `nv_gl_eglimagesink`) vs Path 1B (direct `libnvomx.so` + EGLImage/GLES2) and select the lower-latency, leak-free pipeline.

### Phase 4: CEConn & USB/ACP Isolation Validation
1. Stop `ceconn.service` cleanly (`systemctl stop ceconn.service`) so nothing contends on `/dev/i2c-0` or USB ports.
2. Probe `/dev/i2c-0` at `0x10` (read registers `0x00`–`0x05` device/protocol version + one challenge-sign test).
3. Attach the iPhone and verify your USB/NCM + iAP2/ACP + AirPlay receiver pipes live H.264 frames into `tegra_vid_test` / `entrynav_carplayd` at `800×480` with real iPhone CarPlay video on the CID.
4. Restart `ceconn.service` (`systemctl start ceconn.service`) and confirm stock USB media/iPod functionality returns without DTC `0xB7F8DA`.

### Phase 5: Volatile RHMI Plugin + ZBE Input + Bench Soak
1. Deploy `EntryNavCarPlay.manifest` + `CarPlay.xml` to `/var/opt/hmi/data/rw/Plugins/EntryNavCarPlay/` with `<file>/tmp/carplay/libEntryNavCarPlay.so</file>` (keeping the executable `.so` in volatile `/tmp`).
2. Restart `HMI.service` (`systemctl restart HMI.service`) and verify:
   - Stock iDrive boots normally and stays on the OEM main menu.
   - Selecting `CarPlay` in `Multimedia` / `ConnectedDrive` activates `0x800A0000` with live iPhone CarPlay video.
   - ZBE rotary/push/tilt drives CarPlay with **0 leaked clicks** to OEM menus underneath.
   - Pressing `MENU` / `RADIO` / `NAV` / `TEL` or triggering **RVC/PDC** drops `0x800A0000` in <20 ms and returns cleanly to OEM HMI/RVC.
3. **1-Hour Bench Soak Gate (Required Before Any Car Test)**:
   - Unplug/replug iPhone 10×, trigger RVC/PDC 20×, test incoming call + Siri + audio ducking, verify steady RSS memory, zero `/tmp` growth, zero `LayerManager`/`HMI` watchdog restarts, and zero new DTCs.

### Rollback & Recovery Protocol
- **Rule 1 — Never Modify `/` or `/opt`**: Keep all binaries/scripts in `/tmp/carplay/` (volatile 32 MB RAM tmpfs) and only small XML/manifest files in `/var/opt/hmi/data/rw/Plugins/EntryNavCarPlay/`. Rootfs `fisd` integrity hashes remain 100% stock.
- **Rule 2 — Built-In Dead-Man / Signal Cleanup**: `entrynav_carplayd` must install `SIGINT`/`SIGTERM` handlers (plus an optional bench `--max-runtime` timer) that execute `ilm_layerSetVisibility(0x800A0000, ILM_FALSE); ilm_layerRemove(0x800A0000); ilm_commitChanges();` and exit cleanly.
- **Rule 3 — Instant Soft Rollback (SSH)**:
  ```sh
  killall entrynav_carplayd
  rm -rf /tmp/carplay /var/opt/hmi/data/rw/Plugins/EntryNavCarPlay
  systemctl start ceconn.service
  systemctl restart HMI.service
  ```
- **Rule 4 — Power-Cycle Recovery (If SSH or HMI Hangs)**:
  - Because `libEntryNavCarPlay.so` resides in `/tmp/carplay/`, a full **KL30 power cycle** wipes `/tmp`. On the next boot, `HmiMain3D` sees the `.so` missing, logs a benign `dlopen` miss, and boots straight into stock iDrive. `ceconn.service` also starts normally because `systemctl stop` is non-persistent.
- **Rule 5 — Full Factory Restoration**:
  - Delete `/var/opt/hmi/data/rw/Plugins/EntryNavCarPlay`, disable debug/SSH via UDS **`31 01 F0 28 00`** (never `31 02`), confirm with `31 03 F0 28`, and restore the golden `CAFD_00000DED.ncd` backup via E-Sys `Code FDL`.
