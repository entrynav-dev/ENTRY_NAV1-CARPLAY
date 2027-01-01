# DLT boot timing - 26 car (raw capture 2026-12-28 18:24)

- Frames: 135560; capture span 0.289..45.000 s.
- Startup marker occurrences: 1; HMI connect occurrences: 1.
- Deltas are relative to the first LMSA `Initialization complete success` marker.

| Marker | Delta (s) | APID/CTID | Evidence |
| --- | ---: | --- | --- |
| first LMSA context registration | -0.035 | LMSA/LMSC | `<New context registration pid:152 loglevel:-2 tracestatus:-2` |
| renderer plugin loaded | -0.034 | LMSA/LMSC | `cLayerManagerService \| Loading Renderer plugin /usr/lib/layermanager/renderer/libTegra2Renderer.so ` |
| X11 init complete | -0.021 | LMSA/LMSC | `:X11WindowSystem       \| XServer initialisation completed ` |
| Initialization complete success | +0.000 | LMSA/LMSC | `<X11WindowSystem       \| Initialization complete success :1 ` |
| Enter render loop | +0.000 | LMSA/LMSC | `+X11WindowSystem       \| Enter render loop ` |
| Startup complete. EnterMainloop | +0.000 | LMSA/LMSC | `9LayerManagerService   \| Startup complete. EnterMainloop ` |
| first HMI context registration | +0.028 | HMI/ebab | `:New context registration pid:264 loglevel:4 tracestatus:0` |
| HMI connects to LayerManager | +0.044 | LMSA/LMSC | `ALayerManagerService   \| Connect from application HmiMain3D(264) ` |
| HMI SurfaceCreateCommand | +0.045 | LMSA/LMSC | `cLayerManagerService   \| executed SurfaceCreateCommand(idReturn=0x7eb06840=0) from HmiMain3D(264)+ ` |
| HMI SurfaceSetNativeContentCommand | +0.045 | LMSA/LMSC | `�LayerManagerService   \| executed SurfaceSetNativeContentCommand(surfaceId=0, nativeHandle=4194306, pixelformat=2, OriginalWidth=800, OriginalHeight=480) from HmiMain3D(264)+ ` |
| HMI CommitCommand | +0.054 | LMSA/LMSC | `MLayerManagerService         \| executed CommitCommand() from HmiMain3D(264)+ ` |
| X11 creates new surface | +0.055 | LMSA/LMSC | `GX11WindowSystem             \| Creating Surface for new window 4194306 ` |
