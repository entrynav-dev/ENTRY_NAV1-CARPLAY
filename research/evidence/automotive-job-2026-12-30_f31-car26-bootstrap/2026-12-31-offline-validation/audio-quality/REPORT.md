# EntryNav1 CarPlay audio quality - final offline review

Offline review of daemon 130.026.001, stock rootfs and the existing tee capture; no HU/vehicle access or listening test. Decompiles: [ghidraout](/tmp/audio-quality-analysis/ghidraout); capture: [tee-sample.raw]($WORKSPACE/automotive/jobs/2026-12-30_f31-car26-bootstrap/evidence/2026-12-31-alsa-tee-run1/tee-sample.raw). 
## Signal chain

| Stage | Format, rate, channels | Evidence |
|---|---|---|
| Stream 100 ingress, `ap_audio_thread` | Encrypted RTP with LPCM S16BE stereo; decrypt and S16BE -> S16LE pair swap; no codec or gain; passes type, rate, channels, PCM. Source rate comes from SETUP `audioFormat` | [ap_audio_thread.c](/tmp/audio-quality-analysis/ghidraout/ap_audio_thread.c):74-123 |
| `cp_audio_alsa_write_pcm` | S16LE stereo. 44.1 kHz input -> direct copy; other rates -> linear interpolation to 44.1 kHz, 16-bit, saturation, no dither | [cp_audio_alsa_write_pcm.c](/tmp/ghidra-video-out/cp_audio_alsa_write_pcm.c):39-94; [cp_pcm_resample_s16.c](/tmp/audio-quality-analysis/ghidraout/cp_pcm_resample_s16.c) |
| ALSA `tee:dev_a4a` | `snd_pcm_set_params(2=S16_LE, 3=RW_INTERLEAVED, 2ch, 44100, soft_resample=1, latency 46440 us)` | [open_alsa_pcm.c](/tmp/audio-quality-analysis/ghidraout/open_alsa_pcm.c):18; [cp_audio_alsa_open.c](/tmp/ghidra-video-out/cp_audio_alsa_open.c):41,205 |
| JACK -> TDM1 -> amp | 44.1 kHz, 512 x 4 periods, 16-bit ports and `-S`, no `-z` dither; non-top-hifi stereo -> `playback_1/2` | [jack.environment]($WORKSPACE/carplay-f31-entrynav/extract/evfs_130_016_001_root/959469346/ev_fs/etc/jack.environment), [jackdrc_noTDM2]($WORKSPACE/carplay-f31-entrynav/extract/evfs_130_016_001_root/959469346/ev_fs/etc/jackdrc_noTDM2), [asound.conf]($WORKSPACE/carplay-f31-entrynav/extract/evfs_130_016_001_root/959469346/ev_fs/etc/asound.conf) |

No media-path stage adds digital gain, AGC or dither. The daemon has no volume control; CarPlay volume must come from AudioProcess/AudioRoutingManager focus binding. The direct PhysicalAllocateEvo bridge in REPORT2 allocates the physical source but does not create that binding, so it cannot make the volume knob work.

## 1. Negotiated format and actual iPhone rate

`/info` advertises only stream IDs 100 and 101 in `audioFormats`; it has no sample-rate, bit-depth or channel field. `audioLatencies` advertises 0 us (metadata, not a measurement) ([cp_airplay_build_info_bplist.c](/tmp/audio-quality-analysis/ghidraout/cp_airplay_build_info_bplist.c):159-193).

`ap_client_thread` selects rate and channels per stream from SETUP `audioFormat` (default `0x800`): `0x4000` stereo/48 kHz, `0x1000` mono/48 kHz, `0x400` mono/44.1 kHz, `0x800`/unknown stereo/44.1 kHz; other masks select 24/16/8 kHz voice formats. It stores them at stream offsets 8 and 12; `ap_audio_thread` forwards them to the writer ([ap_client_thread.c](/tmp/audio-quality-analysis/ghidraout/ap_client_thread.c):1410-1505).

No available log contains the iPhone's `audioFormat`, and the tee is post-daemon at 44.1 kHz whether the source was direct or resampled. The actual source rate is therefore not derivable from existing evidence. Hypothesis, not fact: a media stream may negotiate 48 kHz stereo as on CIC, making daemon-side 48 -> 44.1 resampling active.

## 2. ALSA path and resampler quality

There is no lossy codec stage. ALSA requests 44.1 kHz S16 stereo and JACK runs at 44.1 kHz, so the ALSA `plug`/JACK plugin needs no rate conversion; a 44.1 kHz stereo source is copied unchanged after the BE->LE swap. For a 48 kHz source, `cp_pcm_resample_s16` does linear interpolation with 16.16 phase, 16-bit quantisation and saturation, without anti-alias filtering or dither. That is low quality, not transparent. Everything is 16-bit integer; no 24-bit or float stage exists.

## 3. Is 44.1 kHz fixed? Can JACK use 48 kHz?

44.1 kHz is fixed by `JACKS_USE_CMDLINE="jackd ... -r44100 -p512 -n4"`, `/etc/jackdrc*`, the `TDM1_HW` node (`rate 44100`), the stock launcher and the daemon default `0xac44` (no CLI rate option).

Nothing proves that TDM1/codec/amp accepts 48 kHz. Using it would require stock JACK startup changes, TDM hardware reconfiguration and a daemon code patch (fixed 44100), affecting all audio clients. Best supported rate is 44.1 kHz; CIC's 48 kHz is another platform.

## 4. Tee capture

18,313,216 bytes = 4,578,304 stereo S16LE frames at 44.1 kHz = 103.816 s.

| Metric | Value |
|---|---|
| Stereo RMS | 9240.52 (-10.99 dBFS) |
| RMS L / R | 9228.12 / 9252.90 |
| DC L / R | +0.47 / +0.30 LSB |
| Full scale | L: +32767 38, -32768 96; R: +32767 70, -32768 106 |
| Full-scale total | 310 of 9,156,608 (0.0034 %) |
| L/R correlation | 0.955 |

The full-scale samples form short runs (longest -32768 runs: L 12, R 8), all in the first ~73 s: sparse peaks, not sustained flat-topping. Since the daemon adds no gain and linear interpolation cannot overshoot input endpoints, they most likely came from the source PCM; source clipping cannot be proven without a pre-daemon reference. Earlier RMS 18608.11 is wrong (byte-swapped); correct LE is 9240.52. Keep unity gain.

## 5. Latency

Configured delay: JACK buffer 512 x 4 = 2048 frames = 46.44 ms at 44.1 kHz; the daemon requests 46,440 us ALSA latency, plus ring/worker buffering. End-to-end latency was not measured. `-p512 -n4` is presumably for stability; smaller periods risk xruns.

## Ranked recommendations

1. Log the actual SETUP `audioFormat`, stream ID, rate and channels before changing code; this decides whether conversion exists.
2. If the source is 48 kHz, replace the linear converter with a quality anti-aliased resampler (e.g. libsamplerate/SpeexDSP), float or >=24-bit intermediates, and TPDF dither to 16-bit; benchmark CPU/latency on target. Negotiating 44.1 kHz at the sender is an unproven alternative.
3. Keep JACK/TDM and daemon at 44.1 kHz/S16 unless a hardware test proves 48 kHz. Never restart stock JACK at 48 kHz on a hunch.
4. Keep unity digital gain. Solve CarPlay volume via AudioProcess `RequestFocus`/`MakeAudible` for A4A and the routing-manager binding; verify the knob separately.
5. Check L/R order with left/right-only tones after routing. Direct links (`out_000 -> playback_1`) versus XML order (`playback_2, playback_1`) suggest a possible swap; unproven.

## Safe offline tests

- Host unit test of `cp_pcm_resample_s16` at 48 -> 44.1 kHz with 1 kHz, a 20 Hz-20 kHz sweep and two-tone input; compare passband, images/aliasing and quantisation with a reference.
- Mock SETUP fixture for all `audioFormat` masks and `/info`; assert the mapping and that no rate field is added without protocol evidence.
- Tee statistics with full-scale run histograms and FFT. Only after live routing, record a known -6 dBFS tone and sweep to confirm no gain, clipping or resampler spurs; that is a live test.
- Dummy-JACK + ALSA tee integration in a VM to confirm no conversion at equal rates and channel mapping.

## Open items

Actual `audioFormat`/source rate; whether 48 -> 44.1 conversion is active; TDM/amp 48 kHz capability; origin of full-scale samples; measured latency; focus/volume binding; L/R order.

Proven: `/info`, S16BE->LE swap, ALSA parameters, linear 16-bit resampler, stock 44.1 kHz config, no gain/dither, capture statistics, no volume stage. Hypothesis: 48 kHz source, its audible loss, 48 kHz hardware support, source clipping, latency, channel swap.
