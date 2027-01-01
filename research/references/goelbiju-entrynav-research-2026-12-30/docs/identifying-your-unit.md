# Identifying your EntryNav1: HWEL, BTLD, CAFD and SWFL

The identifiers needed to match firmware are stored in the head unit and can
be read without coding, writing or flashing. They are separate from the ENET
diagnostic later used for the direct USB-Ethernet experiment.

## 1. Cable roles

- **OBD ENET cable:** OBD-II plug to RJ45 Ethernet, connected to the computer's
  Ethernet port. It should be a genuine F-series ENET cable with the activation
  line; an OBD-to-USB scanner cable is not equivalent.
- **D-Link DUB-E100:** plugs into the **head unit's armrest USB port** for the
  later `TRACE=01` direct-network test. It is not used to read the vehicle over
  OBD.

When the DUB-E100 is in the car, its RJ45 socket must connect to a separate
Ethernet port on the computer. A MacBook without built-in Ethernet therefore
needs a USB-C/Thunderbolt Ethernet adapter or dock for the host side. The same
host adapter can be used for the OBD ENET connection.

## 2. Minimum tooling to read the installed SVK

No paid coding application, E-Sys, ISTA or PSdZData is required to read the
inventory.

Required:

- Mac with Python 3.9+
- ENET cable with activation line
- Ethernet adapter if the Mac has no RJ45 port
- the read-only `en2_recon.py` script in this repository

With the cable connected and ignition on:

```sh
# Optional: identify the Ethernet interface
networksetup -listallhardwareports
ifconfig enX

# If macOS has not assigned a link-local address:
sudo ifconfig enX inet 203.0.113.20 netmask 255.255.0.0 up

# Read the installed SVK
python3 third_party/entrynav1-recon/en2_recon.py \
  --out reports/private/en2_recon.json
```

The script discovers the gateway, talks HSFZ/UDS to head unit `0x63`, reads DID
`0xF101`, and decodes the SVK software-component list. It does not code,
write, flash or attempt SecurityAccess.

The JSON output contains VIN and ECU serial. Keep it private and redact those
fields before sharing.

## 3. Recognising the entries

Typical entries in the SVK list:

```text
SGBMID    Version       Meaning
000019FA  004.002.001   HWEL — hardware element
00001ABA  110.003.005   BTLD — bootloader
00000DED  003.015.xxx   CAFD — coding definition
00002465  110.xxx.xxx   SWFL component
00002466  110.xxx.xxx   SWFL component
...
```

- The HWEL can differ between variants: examples include `000019F7`,
  `000019F8`, `000019FA` and `00001703`.
- The BTLD is `00001ABA`; its version identifies the software branch, for
  example 100.x, 110.x or 130.x. That branch distinction matters.
- The CAFD for `HU_ENTRYNAV` is `00000DED`, with a version such as
  `003.015.007`, `003.015.037` or `003.015.041`.
- The remaining software packages are generally the SWFL list. `0000246A` is
  IBAD and `0000246E` is FLSL; those are not application SWFL packages.
- An E-Sys SVT view labels process classes explicitly. With only the raw F101
  list, ask for the SVK lines to be classified rather than guessing.

Also record the current I-Step/I-Level if available. It helps select a matching
PSdZData set.

## 4. Optional tools for a labelled inventory, backup and coding

### BimmerCode

This is the least cumbersome route for vehicle information, an NCD backup, and
eventually changing `TRACE`.

- The official manual describes ENET cable plus Ethernet adapter use on mobile
  and a desktop application. The desktop version requires internet access for
  coding.
- The vehicle-information screen can show the current I-Level.
- Expert Mode and the control-unit coding view read the coding data and
  automatically save an NCD backup.
- It is useful for reading CAFD `00000DED` and byte `0x30040B`, and later
  coding `01`.

Check the official compatibility list and manual:
<https://bimmercode.app/manual/>.

BimmerCode may not show the complete SWFL list, so use it alongside the recon
script. A BimmerCode backup is a **coding backup only**, not a firmware/NAND
restore.

### E-Sys

E-Sys gives a labelled SVT view and is the route toward PSdZData. It is Windows
software, so on a Mac run it in a Windows VM and pass the Ethernet adapter
through to the VM.

- Install E-Sys and a compatible PSdZData Lite set.
- Connect via ENET and read the vehicle information, FA and **SVT actual**.
- Save the SVT XML. It labels process classes such as HWEL, BTLD, SWFL, CAFD,
  IBAD and FLSL.
- Do **not** activate an FA, calculate or load a TAL, or start coding/flashing.

E-Sys is not required to obtain the raw identifiers. It helps interpret them
and is useful if a Windows environment is being set up anyway.

### Not needed for the inventory

- **BimmerLink:** useful for fault codes and some module information, but not
  the complete SWFL inventory.
- **ISTA/ISTA+:** not needed for the inventory and does not provide the L5
  signing capability.
- **Tool32:** useful later for individual SGBD jobs, not necessary for the
  F101 SVK read.

## 5. PSdZData and firmware extraction

There are two different needs:

- **PSdZData Lite:** CAFD and coding data. Enough for E-Sys reading/coding.
- **PSdZData Full:** contains the SWFL binary containers. Needed for rootfs and
  binary reverse engineering.

**Current project status:** the F30 EntryNav1 v4.63.11 subset is now present
and its EVFS 00002465, BTLD and security files have been verified. No further
PSdZData acquisition is needed for the EVFS route described in this repository.

After reading the exact SVK, verify that the Full set actually contains those
versions. Do not substitute a newer firmware version and assume the binaries
are identical. For the first analysis pass the important packages are likely:

- `00002465` — early/system filesystem area
- `00002466` — application filesystem, including systemd units and daemons
- `0000246D` — APPKERN/kernel
- `0000225E` / `0000225D` — HMI/application packages, depending on variant

Use an authorised PSdZData copy. Full sets are very large and need substantial
disk space. Once the containers are available, the first targets are
`dlt-daemon`, `debug_mode_manager`, KISU update/recovery binaries,
`earlystarter`, the relevant systemd units, the SSH/PAM configuration and the
kernel configuration.

## 6. Recommended sequence

1. Run the ENET recon and save the SVK.
2. Record I-Level, HWEL, BTLD, CAFD and the full SWFL list.
3. If using BimmerCode or E-Sys, take the NCD backup and read the original
   `TRACE` value; do not change anything yet.
4. Use the matching, now-verified PSdZData set; never mix SWFL versions.
5. The current primary experiment is the EVFS bench test on a spare unit with a
   restore path. Only fall back to changing `TRACE` to `01` and running the
   DUB-E100 direct-HU probe if the EVFS route stalls.
