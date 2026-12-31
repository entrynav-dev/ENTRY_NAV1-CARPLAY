# Reproducing the working software-decoder video path

Status: 2026-12-31. This guide reconstructs the sequence from the tests on
the F31 LCI 2018, EntryNav1 (`HU_ENTRYNAV`), SW `130.026.001`, 800x480, root
SSH. The newest decoder generation is offline-validated and its live test is
still pending; the earlier live run produced visible video with the issues
listed below. It is not a supported product and has not been validated on
other cars, phones or software versions.

> **Automated route for root-SSH units:** `ssh-install/carplay130.py` performs
> this whole sequence over SSH (validation, daemon patch, stage, firewall,
> daemon start, wait for the phone, plugin install, status and cleanup). See
> [../ssh-install/README.md](../ssh-install/README.md). The manual steps below
> remain the reference and the fallback.

Read the top-level [README](../README.md) Known Issues first. The result is
**video with artifacts, no audio, high latency and frequent session
resets/crashes**; sometimes the head unit rebooted during audio experiments.
Do not run this on a car you cannot recover.

## What you need

1. An EntryNav1 unit on SW `130.026.001` with 800x480 display and root SSH.
2. The third-party native CarPlay bundle for `130.026.001`, providing:
   - `entrynav_carplayd_entrynav` (original daemon, SHA-256
     `43546736dfa797323bab3082f38487b52a093b50cd77cf75ae879308be561fbe`),
   - `libEntryNavCarPlay.so` (HMI plugin, SHA-256
     `4ea712edaf4d1f43e024f465e58b9522997663811417c6170752aacd8b5402ec`),
   - `EntryNavCarPlay.manifest` and `CarPlay.xml`.
   These binaries are **not** in this repository. Obtain the bundle from its
   author; verify the hashes before use.
3. `libnvomx.so` and `h264sb` built from `decoder/` (see
   [SOFTWARE-DECODER.md](SOFTWARE-DECODER.md)). The final offline-validated
   binaries have SHA-256:
   - `libnvomx.so`: `3230330223b0d50038ef780d27e7b3016e64df1440369a64ace4dbc6ed1bd7b7`
   - `h264sb`: `651da229abc346699988da7201eeb352c87190f0fa9e3a21559db37ec0a61de7`
   The decoder generation is offline-tested only; the live test with this
   pair is pending.
4. An iPhone with a wired CarPlay-capable cable.
5. A charged car battery / charger and a parked car.

Make a backup of anything you change. This procedure lives in `/tmp` only;
`/tmp` is cleared on reboot. It does not flash firmware or change coding.

## 1. Patch the daemon

The daemon must be patched before the old OMX ABI and 800x480 output work.
See [../daemon-patch/README.md](../daemon-patch/README.md).

```sh
python3 daemon-patch/patch_130_daemon.py \
  /path/to/bundle/entrynav_carplayd_entrynav \
  /tmp/carplay130-sw/entrynav_carplayd.v2

python3 daemon-patch/patch_130_daemon_alloc4m.py \
  /tmp/carplay130-sw/entrynav_carplayd.v2 \
  /tmp/carplay130-sw/entrynav_carplayd_entrynav.alloc4m

python3 daemon-patch/patch_130_daemon_maxfps.py \
  /tmp/carplay130-sw/entrynav_carplayd_entrynav.alloc4m \
  /tmp/carplay130-sw/entrynav_carplayd.alloc4m.maxfps
```

Stage the maxfps output under the name
`entrynav_carplayd_entrynav.alloc4m` on the head unit. Expected final SHA-256:
`0de528afa8045b44db60e25ad1c06a5f64285763bff576231102f90631052553`.
All patches refuse unexpected inputs. The maxFPS option accepts 15..60; use
`--max-fps 30` for the default or another value in that range.

## 2. Build the decoder

See [SOFTWARE-DECODER.md](SOFTWARE-DECODER.md). `libnvomx.so` and `h264sb`
must both be ARMv7 builds for the head unit; do not use host builds.

## 3. Stage the files on the head unit

The tested layout is `/tmp/carplay130-sw` (tmpfs, writable, executable). Copy
these files there and make the executable ones executable:

| File | Mode |
|---|---|
| `entrynav_carplayd_entrynav.alloc4m` | 755 |
| `libEntryNavCarPlay.so` | 755 |
| `libnvomx.so` | 755 |
| `h264sb` | 755 |
| `EntryNavCarPlay.manifest` | 644 |
| `CarPlay.xml` | 644 |

The plugin manifest shipped in the bundle points at the bundle install path.
Change its `<file>` element to the staged plugin:

```text
<file>/tmp/carplay130-sw/libEntryNavCarPlay.so</file>
```

Create the state directory (`/tmp/carplay130-sw/state`). Do not put the
binaries under `/var`: `/var` is mounted `noexec` on this unit.

## 4. Open the IPv6 path for AirPlay

IPv6 INPUT is DROP by default, so the phone's inbound AirPlay connection to
TCP port 7000 fails. The tested run added temporary rules:

```sh
ip6tables -I INPUT 1 -i usb0 -j ACCEPT
ip6tables -I OUTPUT 1 -o usb0 -j ACCEPT
```

Remove them when done. A narrow rule for TCP port 7000 is preferable for
long-term use but was not what was tested. Check first whether a rule is
already present; `ip6tables` 1.4.7 on this unit does not support `-C`, so the
test automation inspected `ip6tables -S`.

## 5. Start the daemon with the shim

The daemon must load `libnvomx.so` through `LD_LIBRARY_PATH` instead of the
stock OMX library. In an SSH shell on the head unit:

```sh
cd /tmp/carplay130-sw
rm -f /tmp/entrynav-rhmi.sock
mkdir -p /tmp/carplay130-sw/state
: > daemon.log

export JACK_NO_START_SERVER=1
export JACK_PROMISCUOUS_SERVER=1
export JACKS_USE_CMDLINE='jackd -v -p %p -d alsa -d %d -D -S -r44100 -p512 -n4'
export LD_LIBRARY_PATH=/tmp/carplay130-sw:/opt/system/lib:/opt/system/lib/jack:/opt/media/lib:/usr/lib:/lib
export DISPLAY=:0.0

nohup ./entrynav_carplayd_entrynav.alloc4m --mode usb \
  --state-dir /tmp/carplay130-sw/state \
  --rhmi-sock /tmp/entrynav-rhmi.sock \
  --acp-i2c /dev/i2c-0 --width 800 --height 480 \
  --video-backend tegra --audio-backend null \
  --audio-main dev_a4a --audio-alt dev_a4a_mix --audio-mic dev_mic \
  --vmost-mode none --max-fps 30 < /dev/null >> daemon.log 2>&1 &

echo $! > daemon.pid
```

`--audio-backend null` was used for the software-decoder run; audio is not
working. Check the log and process:

```sh
grep -E 'swomx: GetHandle|helper started|video: backend=1 ready|ready mode=usb' daemon.log
grep libnvomx.so /proc/$(cat daemon.pid)/maps
```

You should see the shim mapped and `helper started`. If `libnvomx.so` is not
in the maps, the stock decoder was loaded; stop the daemon and check
`LD_LIBRARY_PATH`.

Do not start a second daemon. A daemon from an earlier run must be stopped
first.

## 6. Pair the phone

Connect the iPhone over USB and wait until CarPlay has started its USB/session
stage. The test automation waited for `CarPlayStartSession` in `daemon.log`
before installing the plugin, so that the stock iDrive stays visible during
pairing:

```sh
grep -a -c 'CarPlayStartSession' /tmp/carplay130-sw/daemon.log
```

A count of at least 1 was the gate. If pairing does not happen, this guide
cannot help; check the daemon log and the USB connection. The daemon must be
running with `--video-backend tegra` and the shim present.

## 7. Install the HMI plugin and restart HMI

Once the CarPlay session exists, copy the two metadata files and restart HMI:

```sh
mkdir -p /var/opt/hmi/data/rw/Plugins/EntryNavCarPlay
cp /tmp/carplay130-sw/CarPlay.xml \
   /tmp/carplay130-sw/EntryNavCarPlay.manifest \
   /var/opt/hmi/data/rw/Plugins/EntryNavCarPlay/

systemctl restart HMI.service
systemctl is-active HMI.service
```

Verify that the running `HmiMain3D` has the plugin mapped:

```sh
grep libEntryNavCarPlay.so /proc/$(pidof HmiMain3D)/maps
```

Then open CarPlay from the iDrive Media menu. On the test car, video became
visible with this setup; the picture has artifacts and the latency is high.
The known reset/crash behaviour also applies. The Blitzer speed-camera app
auto-starting over CarPlay was often correlated with session resets.

The iDrive controller bridge (`decoder/tools/vmost_bridge.c`) and the RHMI
diagnostic proxy are separate tools, described in
[ARCHITECTURE.md](ARCHITECTURE.md). The verified result here is the video
path; do not assume the control bridge is required or that it is itself
tested to a finished state.

## 8. Cleanup

After the test:

```sh
# Stop the daemon by its exact PID and let it stop its helper.
kill "$(cat /tmp/carplay130-sw/daemon.pid)"
sleep 2
pgrep -a h264sb || true

# Remove only the plugin directory you installed, then restart HMI.
D=/tmp/EntryNavCarPlay.disabled.$(date +%s)
mv /var/opt/hmi/data/rw/Plugins/EntryNavCarPlay "$D"
systemctl restart HMI.service

# Remove only the firewall rules you added.
ip6tables -D INPUT -i usb0 -j ACCEPT
ip6tables -D OUTPUT -o usb0 -j ACCEPT

rm -rf /tmp/carplay130-sw /tmp/entrynav-rhmi.sock
```

If a leftover `h264sb` process remains after the daemon exits, terminate
only that process after checking its parent. Do not remove a plugin directory
you did not install; move it only if its manifest points at your staged copy.
The moved directory remains in `/tmp` until reboot.

## Limits of this guide

- Reconstructed from the project's 2026-12-31 test automation; the automation
  itself is not published. The tested run used exactly the hashes above.
- No persistent installation, no systemd unit, no permanent firewall rule.
- No audio, no long-session validation, no other phone or SW version.
- The bundle binaries are not redistributable here; obtaining them is your
  responsibility.
- The FLIC/HUTR=0 route is separate, experimental and not required when root
  SSH is available. See [../exploit/README.md](../exploit/README.md).
