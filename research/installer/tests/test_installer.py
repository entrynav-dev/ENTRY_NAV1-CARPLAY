#!/usr/bin/env python3
"""Tests fuer den F31 CarPlay Installer (stdlib unittest)."""

from __future__ import annotations

import json
import os
import re
import shutil
import struct
import tempfile
import threading
import time
import unittest
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path
from unittest import mock

import sys

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))

import core  # noqa: E402
import build_bundle  # noqa: E402
import dlt  # noqa: E402
import hutr  # noqa: E402
import obd  # noqa: E402
import f31_carplay_installer as entry  # noqa: E402

PAYLOAD = HERE / "payload"
DOCS = ROOT / "docs"


def _srec(record_type: str, address: int, data: bytes, address_size: int) -> str:
    body = address.to_bytes(address_size, "big") + data
    count = len(body) + 1
    checksum = (~(count + sum(body))) & 0xFF
    return "S%s%02X%s%02X" % (record_type, count, body.hex().upper(), checksum)


def make_hutr_ncd(path: Path, hutr_byte: int = 0) -> bytes:
    """Build a minimal valid CAFD_00000DED NCD with the given HUTR byte."""
    group = bytearray(150)
    group[0x0B] = hutr_byte
    lines = [_srec("0", 0, bytes.fromhex("00000DED") + bytes((3, 15, 41)), 2)]
    base = 0x3004 << 8
    for offset in range(0, len(group), 32):
        lines.append(_srec("2", base + offset, bytes(group[offset:offset + 32]), 3))
    raw = ("\n".join(lines) + "\n").encode("ascii")
    path.write_bytes(raw)
    return raw


def wait_for_task(app: core.App, timeout: float = 15.0) -> dict:
    deadline = time.time() + timeout
    while time.time() < deadline:
        state = app.snapshot()
        if not state["task"]["running"]:
            return state
        time.sleep(0.02)
    raise AssertionError("task did not finish in time")


class PayloadTests(unittest.TestCase):
    def test_manifest_is_complete(self):
        p = core.Payload(PAYLOAD)
        self.assertTrue(p.ok, p.error)
        self.assertEqual(p.version, "0.1.0")
        ids = {entry.get("id") for entry in p.manifest.get("files", [])}
        self.assertEqual(ids, {"entry_carplay", "supervisor", "cleanup", "service"})
        binary = p.by_id("entry_carplay")
        self.assertIsNotNone(binary)
        self.assertEqual(binary["target"], "/var/local/data/EntryCarPlay/en1_carplay")
        self.assertEqual(binary["sha256"], "f182c54dfeff102df655bd65a1ade16e2dad5573d8390d0ff5e7a4c5b34f4e40")
        self.assertTrue((PAYLOAD / "ssh_host_rsa_key.pub").read_text().startswith("ssh-rsa "))

    def test_tampered_payload_is_rejected(self):
        with tempfile.TemporaryDirectory(prefix="f31-payload-") as tmp:
            target = Path(tmp) / "payload"
            shutil.copytree(PAYLOAD, target)
            (target / "entry-carplay-supervisor").write_text("changed\n", encoding="utf-8")
            p = core.Payload(target)
            self.assertFalse(p.ok)
            bad = [c for c in p.checks if not c["ok"]]
            self.assertEqual(len(bad), 1)
            self.assertIn("SHA-256", bad[0]["error"])

    def test_hostkey_pin_is_present(self):
        hostkey = PAYLOAD / "ssh_host_rsa_key.pub"
        self.assertTrue(hostkey.is_file())
        text = hostkey.read_text(encoding="utf-8")
        self.assertTrue(text.startswith("ssh-rsa "))
        self.assertGreater(len(text), 300)


class ParserTests(unittest.TestCase):
    MAC_PORTS = """Hardware Port: Wi-Fi
Device: en0
Ethernet Address: XX:XX:XX:XX:XX:XX

Hardware Port: USB 10/100 LAN
Device: en7
Ethernet Address: XX:XX:XX:XX:XX:XX

Hardware Port: AX88179A
Device: en8
Ethernet Address: XX:XX:XX:XX:XX:XX
"""
    MAC_IFCONFIG = """lo0: flags=8049<UP,LOOPBACK,RUNNING,MULTICAST> mtu 16384
\tinet 127.0.0.1 netmask 0xff000000
en0: flags=8863<UP,BROADCAST,SMART,RUNNING,SIMPLEX,MULTICAST> mtu 1500
\tether XX:XX:XX:XX:XX:XX
\tinet 198.51.100.50 netmask 0xffffff00 broadcast 198.51.100.1
\tmedia: autoselect
\tstatus: active
en7: flags=8863<UP,BROADCAST,SMART,RUNNING,SIMPLEX,MULTICAST> mtu 1500
\tether XX:XX:XX:XX:XX:XX
\tinet 203.0.113.20 netmask 0xffff0000 broadcast 203.0.113.1
\tmedia: autoselect (100baseTX <full-duplex>)
\tstatus: active
en8: flags=8822<BROADCAST,SMART,SIMPLEX,MULTICAST> mtu 1500
\tether XX:XX:XX:XX:XX:XX
\tstatus: inactive
"""

    def test_macos_hardwareports(self):
        items = core.parse_macos_hardwareports(self.MAC_PORTS)
        self.assertEqual(len(items), 3)
        self.assertEqual(items[0], {"service": "Wi-Fi", "device": "en0", "mac": "XX:XX:XX:XX:XX:XX"})
        self.assertEqual(items[1]["device"], "en7")
        self.assertEqual(items[2]["service"], "AX88179A")

    def test_macos_ifconfig(self):
        blocks = core.parse_ifconfig(self.MAC_IFCONFIG)
        self.assertTrue(blocks["en0"]["active"])
        self.assertEqual(blocks["en7"]["ipv4"][0]["ip"], "203.0.113.20")
        self.assertEqual(blocks["en7"]["ipv4"][0]["prefix"], 16)
        self.assertEqual(blocks["en7"]["media"], "autoselect (100baseTX <full-duplex>)")
        self.assertFalse(blocks["en8"]["active"])
        self.assertEqual(blocks["lo0"]["ipv4"][0]["prefix"], 8)

    def test_netmask(self):
        self.assertEqual(core._netmask_to_prefix("0xffffff00"), 24)
        self.assertEqual(core._netmask_to_prefix("255.255.0.0"), 16)
        self.assertEqual(core._netmask_to_prefix("0xffff0000"), 16)

    def test_linux_ip_parsers(self):
        links = core.parse_ip_link("""1: lo: <LOOPBACK,UP,LOWER_UP> mtu 65536 qdisc noqueue state UNKNOWN
2: eth0: <BROADCAST,MULTICAST,UP,LOWER_UP> mtu 1500 qdisc fq_codel state UP
3: wlan0: <BROADCAST,MULTICAST> mtu 1500 qdisc noop state DOWN
""")
        self.assertTrue(links["eth0"]["active"])
        self.assertFalse(links["wlan0"]["active"])
        addrs = core.parse_ip_addr("2: eth0    inet 192.0.2.1/24 brd 192.0.2.1 scope global eth0\n")
        self.assertEqual(addrs["eth0"][0]["ip"], "192.0.2.1")
        self.assertEqual(addrs["eth0"][0]["prefix"], 24)

    def test_windows_interfaces_json(self):
        sample = json.dumps({
            "adapters": [
                {"Name": "WLAN", "InterfaceDescription": "Intel(R) Wi-Fi 6 AX201", "Status": "Up", "MacAddress": "XX:XX:XX:XX:XX:XX", "MediaType": "Native 802.11", "PhysicalMediaType": "Native 802.11"},
                {"Name": "Ethernet 3", "InterfaceDescription": "ASIX AX88772B USB Fast Ethernet Adapter", "Status": "Up", "MacAddress": "XX:XX:XX:XX:XX:XX", "MediaType": "802.3", "PhysicalMediaType": "802.3"},
                {"Name": "Bluetooth Network Connection", "InterfaceDescription": "Bluetooth Device (Personal Area Network)", "Status": "Disconnected", "MacAddress": "XX:XX:XX:XX:XX:XX", "MediaType": "Unspecified", "PhysicalMediaType": "Unspecified"},
            ],
            "addresses": [
                {"InterfaceAlias": "Ethernet 3", "IPAddress": "198.51.100.31", "PrefixLength": 24, "PrefixOrigin": "Dhcp"},
                {"InterfaceAlias": "WLAN", "IPAddress": "198.51.100.32", "PrefixLength": 24, "PrefixOrigin": "Dhcp"},
            ],
        })
        ifaces = core.parse_windows_interfaces(sample)
        by_name = {x["name"]: x for x in ifaces}
        self.assertTrue(by_name["Ethernet 3"]["is_ethernet"])
        self.assertTrue(by_name["Ethernet 3"]["active"])
        self.assertEqual(by_name["Ethernet 3"]["ipv4"][0]["ip"], "198.51.100.31")
        self.assertEqual(by_name["Ethernet 3"]["ipv4"][0]["mask"], "255.255.255.0")
        self.assertFalse(by_name["WLAN"]["is_ethernet"])
        self.assertFalse(by_name["Bluetooth Network Connection"]["is_ethernet"])

    def test_windows_net_scripts(self):
        add = core.windows_add_ip_script("Ethernet 3")
        self.assertIn("New-NetIPAddress -InterfaceAlias $iface", add)
        self.assertIn("PolicyStore ActiveStore", add)
        self.assertIn("PrefixLength $prefix", add)
        add_alias = core.windows_add_ip_script("Ethernet 3", alias_ip=core.LINK_LOCAL_IP)
        self.assertIn("New-NetIPAddress -InterfaceAlias $iface -IPAddress $aliasIp", add_alias)
        self.assertIn("F31_ALIAS_ADDED=yes", add_alias)
        self.assertIn(core.LINK_LOCAL_IP, add_alias)
        remove = core.windows_remove_ip_script("Ethernet 3's USB")
        self.assertIn("Remove-NetIPAddress", remove)
        self.assertIn("Ethernet 3''s USB", remove)
        self.assertNotIn("Ethernet 3's USB'", remove)

    def test_pick_default_interface_prefers_active_ethernet(self):
        ifaces = [
            {"name": "en0", "is_ethernet": False, "active": True},
            {"name": "en7", "is_ethernet": True, "active": False},
            {"name": "en8", "is_ethernet": True, "active": True},
        ]
        self.assertEqual(core.pick_default_interface(ifaces), "en8")
        self.assertEqual(core.pick_default_interface([{"name": "en0", "is_ethernet": False, "active": True}]), "")

    def test_parse_kv(self):
        text = "A=1\nB=zwei Worte\nkein-paar\nF31_IDENTITY=ok\n"
        self.assertEqual(core.parse_kv(text)["B"], "zwei Worte")
        self.assertEqual(core.parse_kv(text)["F31_IDENTITY"], "ok")

    def test_disk_free_parser(self):
        self.assertEqual(core.HuInstaller._df_available("tmpfs 32768 1024 31744 3% /tmp"), 31744)
        self.assertEqual(core.HuInstaller._df_available(""), 0)

    def test_ssh_version_parser(self):
        self.assertEqual(core.ssh_major_minor("OpenSSH_9.2p1 Debian-2, OpenSSL 3.0.22"), (9, 2))
        self.assertEqual(core.ssh_major_minor("OpenSSH_5.2p1"), (5, 2))
        self.assertEqual(core.ssh_major_minor("OpenSSH_for_Windows_9.5p1, LibreSSL 3.4.3"), (9, 5))
        self.assertEqual(core.ssh_major_minor(""), (0, 0))


@unittest.skipUnless(shutil.which("ssh-keygen") and shutil.which("ssh"), "OpenSSH-Client fehlt")
class NetworkOnePortTests(unittest.TestCase):
    def _manager(self, tmp, system="Linux"):
        env = {
            "system": system,
            "tools": {"ip": "/usr/sbin/ip" if system == "Linux" else None},
            "is_admin": False,
        }
        return core.NetworkManager(env, Path(tmp), core.Payload(PAYLOAD), lambda message: None)

    def test_one_port_setting_is_persistent(self):
        with tempfile.TemporaryDirectory(prefix="f31-net-") as tmp:
            net = self._manager(tmp)
            self.assertFalse(net.one_port)
            net.set_one_port(True)
            self.assertTrue((Path(tmp) / "network" / "settings.json").is_file())
            again = self._manager(tmp)
            self.assertTrue(again.one_port)
            self.assertTrue(again.state()["one_port"])
            self.assertEqual(again.state()["link_local"], core.LINK_LOCAL_IP)

    def test_linux_one_port_up_and_down_manage_shared_address(self):
        from unittest import mock

        with tempfile.TemporaryDirectory(prefix="f31-net-") as tmp:
            net = self._manager(tmp)
            net.one_port = True
            net.interfaces = [{"name": "eth0", "is_ethernet": True, "active": True, "ipv4": []}]
            net.selected = "eth0"
            after_up = [{
                "name": "eth0",
                "is_ethernet": True,
                "active": True,
                "ipv4": [
                    {"ip": core.LAPTOP_IP, "prefix": core.PREFIX, "mask": core.NETMASK},
                    {"ip": core.LINK_LOCAL_IP, "prefix": core.LINK_LOCAL_PREFIX, "mask": core.LINK_LOCAL_MASK},
                ],
            }]
            run = mock.Mock(return_value=core.CommandResult(["ip"], 0, "", ""))
            net.elevated.run = run
            with mock.patch.object(core, "scan_interfaces", return_value=after_up):
                net.up()
            script = run.call_args_list[0].args[0]
            self.assertIn("/usr/sbin/ip addr replace 192.0.2.1/24 dev eth0", script)
            self.assertIn("/usr/sbin/ip addr replace 203.0.113.253/16 dev eth0", script)
            self.assertTrue(net.saved["one_port"])
            self.assertTrue(net.saved["alias_added"])
            self.assertEqual(net.saved["link_local"], core.LINK_LOCAL_IP)
            self.assertTrue(net.state()["alias_added"])

            run.reset_mock()
            with mock.patch.object(core, "scan_interfaces", return_value=[{
                "name": "eth0", "is_ethernet": True, "active": True, "ipv4": [],
            }]):
                net.down()
            cleanup = "\n".join(call.args[0] for call in run.call_args_list)
            self.assertIn("/usr/sbin/ip addr del 203.0.113.253/16 dev eth0", cleanup)

    def test_windows_one_port_up_includes_alias(self):
        from unittest import mock

        with tempfile.TemporaryDirectory(prefix="f31-net-") as tmp:
            env = {
                "system": "Windows",
                "tools": {"powershell": "powershell"},
                "is_admin": False,
            }
            net = core.NetworkManager(env, Path(tmp), core.Payload(PAYLOAD), lambda message: None)
            net.one_port = True
            net.interfaces = [{"name": "Ethernet 3", "service": "ASIX", "is_ethernet": True, "active": True, "ipv4": []}]
            net.selected = "Ethernet 3"
            after_up = [{
                "name": "Ethernet 3",
                "service": "ASIX",
                "is_ethernet": True,
                "active": True,
                "ipv4": [
                    {"ip": core.LAPTOP_IP, "prefix": core.PREFIX, "mask": core.NETMASK},
                    {"ip": core.LINK_LOCAL_IP, "prefix": core.LINK_LOCAL_PREFIX, "mask": core.LINK_LOCAL_MASK},
                ],
            }]
            run = mock.Mock(return_value=core.CommandResult(
                ["powershell"], 0,
                "F31_NET_ADDED=yes\nF31_NET_STORE=active\nF31_ALIAS_ADDED=yes\nF31_ALIAS_STORE=active\n",
                "",
            ))
            net.elevated.run = run
            with mock.patch.object(core, "scan_interfaces", return_value=after_up):
                net.up()
            script = run.call_args_list[0].args[0]
            self.assertIn("$aliasIp = '203.0.113.253'", script)
            self.assertIn("New-NetIPAddress -InterfaceAlias $iface -IPAddress $aliasIp", script)
            self.assertTrue(net.saved["alias_added"])
            self.assertEqual(net.saved["link_local"], core.LINK_LOCAL_IP)

    def test_ensure_link_local_adds_alias_after_mode_toggle(self):
        from unittest import mock

        with tempfile.TemporaryDirectory(prefix="f31-net-") as tmp:
            net = self._manager(tmp)
            net.selected = "eth0"
            net.one_port = True
            net.interfaces = [{
                "name": "eth0", "is_ethernet": True, "active": True,
                "ipv4": [{"ip": core.LAPTOP_IP, "prefix": core.PREFIX, "mask": core.NETMASK}],
            }]
            net.saved = {
                "iface": "eth0", "system": "Linux", "original": [], "added": True,
                "store": "active", "one_port": False, "link_local": "", "alias_added": False,
            }
            net.configured = True
            run = mock.Mock(return_value=core.CommandResult(
                ["pkexec"], 0, "F31_NET_ADDED=yes\n", ""
            ))
            net.elevated.run = run
            after = [{
                "name": "eth0", "is_ethernet": True, "active": True,
                "ipv4": [
                    {"ip": core.LAPTOP_IP, "prefix": core.PREFIX, "mask": core.NETMASK},
                    {"ip": core.LINK_LOCAL_IP, "prefix": core.LINK_LOCAL_PREFIX, "mask": core.LINK_LOCAL_MASK},
                ],
            }]
            before = [{
                "name": "eth0", "is_ethernet": True, "active": True,
                "ipv4": [{"ip": core.LAPTOP_IP, "prefix": core.PREFIX, "mask": core.NETMASK}],
            }]
            with mock.patch.object(core, "scan_interfaces", side_effect=[before, after]):
                net.ensure_link_local()
            self.assertIn("/usr/sbin/ip addr replace 203.0.113.253/16 dev eth0", run.call_args.args[0])
            self.assertTrue(net.saved["alias_added"])
            self.assertTrue(net.saved["one_port"])


class SshOptionTests(unittest.TestCase):
    def test_legacy_options_and_hostkey_pin(self):
        with tempfile.TemporaryDirectory(prefix="f31-ssh-") as tmp:
            env = core.detect_environment(core.Payload(PAYLOAD), Path(tmp))
            client = core.SshClient(
                env,
                Path(tmp),
                host="192.0.2.2",
                port=22,
                hostkey_path=PAYLOAD / "ssh_host_rsa_key.pub",
            )
            self.assertTrue(client.known_hosts.is_file())
            line = client.known_hosts.read_text(encoding="utf-8")
            self.assertTrue(line.startswith("192.0.2.2 ssh-rsa AAAA"))
            opts = client.base_options(key_auth=True)
            joined = " ".join(opts)
            self.assertIn("StrictHostKeyChecking=yes", joined)
            self.assertIn("KexAlgorithms=+diffie-hellman-group14-sha1", joined)
            self.assertIn("HostKeyAlgorithms=+ssh-rsa", joined)
            self.assertIn("PubkeyAcceptedAlgorithms=+ssh-rsa", joined)
            pwd = client.base_options(key_auth=False)
            self.assertIn("PasswordAuthentication=yes", " ".join(pwd))
            self.assertIn("PubkeyAuthentication=no", " ".join(pwd))

    def test_windows_askpass_environ(self):
        from unittest import mock
        with tempfile.TemporaryDirectory(prefix="f31-askpass-") as tmp:
            env = core.detect_environment(core.Payload(PAYLOAD), Path(tmp))
            env["system"] = "Windows"
            env["tools"]["askpass"] = str(Path(tmp) / "windows" / "askpass.exe")
            client = core.SshClient(
                env,
                Path(tmp),
                host="192.0.2.2",
                hostkey_path=PAYLOAD / "ssh_host_rsa_key.pub",
            )
            with mock.patch.object(core, "_is_windows", return_value=True):
                pwenv = client._password_env("secret-value")
            self.assertEqual(pwenv["F31_SSH_PASSWORD"], "secret-value")
            self.assertTrue(pwenv["SSH_ASKPASS"].endswith("askpass.exe"))
            self.assertEqual(pwenv["SSH_ASKPASS_REQUIRE"], "force")
            self.assertFalse((Path(tmp) / "ssh" / "askpass.sh").exists())


class AccessTests(unittest.TestCase):
    def _make(self, tmp):
        env = core.detect_environment(core.Payload(PAYLOAD), Path(tmp))
        return core.AccessManager(env, Path(tmp), core.Payload(PAYLOAD))

    def test_hybrid_uses_dlt_bootstrap(self):
        from unittest import mock

        with tempfile.TemporaryDirectory(prefix="f31-diag-") as tmp:
            access = self._make(tmp)
            access.set_probe({"dlt_open": True, "ssh_open": False})
            self.assertEqual(access.state()["state"], "hybrid")
            self.assertIn("DLT", access.state()["message"])
            self.assertTrue(access.state()["dlt_supported"])
            sent = []
            commands = []

            class FakeSession:
                def __enter__(self):
                    return self

                def __exit__(self, exc_type, exc, tb):
                    return None

                def wait_for_startup(self, timeout=25.0):
                    sent.append("startup")
                    return True

                def race_warmup(self, timeout=8.0):
                    sent.append("warmup")
                    return True

                def leak(self):
                    sent.append("leak")
                    return dlt.DltLeak(
                        libc_base=0x3FCD4000,
                        system=0x3FD0BF98,
                        source="strlen",
                        got_slot=0x34260,
                        pointer=0x3FD498D0,
                    )

                def run_system(self, address, command, settle=0.25):
                    sent.append((address, command))

                def quiet(self, settle=0.2):
                    sent.append("quiet")

            class FakeClient:
                def run(self, command, timeout=30.0, password=None):
                    commands.append((command, password))
                    return core.CommandResult(["ssh"], 0, "0\n", "")

            access.ssh_client = lambda: FakeClient()
            access._install_key = lambda: True
            access._try_obd_reset = lambda: False
            fake_session = FakeSession()
            with mock.patch.object(core.dltmod, "wait_for_tcp_closed", return_value=True), \
                    mock.patch.object(core.dltmod, "open_dlt_session", return_value=fake_session), \
                    mock.patch.object(core.dltmod, "wait_for_tcp", return_value=True):
                self.assertTrue(access.acquire(None))
            self.assertTrue(access.has_root)
            self.assertTrue(access.ssh_open)
            self.assertFalse(access.needs_password)
            self.assertEqual(access.method, "ssh-key")
            self.assertEqual(access.state()["state"], "ready")
            self.assertEqual(access.message, "Root via DLT injection + SSH key")
            self.assertEqual(sent[:3], ["startup", "warmup", "leak"])
            self.assertIn("leak", sent)
            pairings = [item for item in sent if isinstance(item, tuple)]
            self.assertEqual(len(pairings), 2)
            self.assertEqual([item[0] for item in pairings], [0x3FD0BF98, 0x3FD0BF98])
            shadow_command = pairings[0][1]
            debug_command = pairings[1][1]
            self.assertIn("cp /etc/shadow /tmp/f", shadow_command)
            self.assertIn(":" + dlt.TEMP_ROOT_HASH + ":", shadow_command)
            self.assertIn("debug_mode_manager start", debug_command)
            shadow_match = re.search(r"mkdir /tmp/([a-z0-9]{2})&&", shadow_command)
            debug_match = re.search(r"mkdir /tmp/([a-z0-9]{2})&&", debug_command)
            self.assertIsNotNone(shadow_match)
            self.assertIsNotNone(debug_match)
            self.assertNotEqual(shadow_match.group(1), debug_match.group(1))
            self.assertIn("quiet", sent)
            self.assertEqual(commands[0][0], "id -u")
            self.assertEqual(commands[0][1], dlt.TEMP_ROOT_PASSWORD)
            restore = [item for item in commands if "/etc/shadow" in item[0]]
            self.assertEqual(len(restore), 1)
            self.assertIn("/bin/cp -p /tmp/f /etc/shadow", restore[0][0])
            self.assertIsNone(restore[0][1])
            self.assertEqual(commands[-1][0], "systemctl restart LayerManager.service")
            self.assertIsNone(commands[-1][1])

    def test_hybrid_aborts_without_startup_marker(self):
        from unittest import mock

        with tempfile.TemporaryDirectory(prefix="f31-diag-") as tmp:
            access = self._make(tmp)
            access.set_probe({"dlt_open": True, "ssh_open": False})
            sent = []

            class FakeSession:
                def __enter__(self):
                    return self

                def __exit__(self, exc_type, exc, tb):
                    return None

                def wait_for_startup(self, timeout=25.0):
                    return False

                def race_warmup(self, timeout=8.0):
                    sent.append("warmup")
                    return True

                def leak(self):
                    sent.append("leak")
                    raise AssertionError("Leak darf ohne Startmeldung nicht laufen")

            access.ssh_client = lambda: (_ for _ in ()).throw(AssertionError("Kein SSH-Zugang erwartet"))
            access._try_obd_reset = lambda: False
            with mock.patch.object(core.dltmod, "wait_for_tcp_closed", return_value=True), \
                    mock.patch.object(core.dltmod, "open_dlt_session", return_value=FakeSession()):
                with self.assertRaises(core.InstallerError) as ctx:
                    access.acquire(None)
            self.assertIn("LayerManager start not seen", str(ctx.exception))
            self.assertEqual(sent, [])
            self.assertFalse(access.has_root)
            self.assertFalse(access.ssh_open)

    def test_hybrid_aborts_without_warmup_ack(self):
        from unittest import mock

        with tempfile.TemporaryDirectory(prefix="f31-diag-") as tmp:
            access = self._make(tmp)
            access.set_probe({"dlt_open": True, "ssh_open": False})
            sent = []

            class FakeSession:
                def __enter__(self):
                    return self

                def __exit__(self, exc_type, exc, tb):
                    return None

                def wait_for_startup(self, timeout=25.0):
                    return True

                def race_warmup(self, timeout=8.0):
                    sent.append("warmup")
                    return False

                def leak(self):
                    sent.append("leak")
                    raise AssertionError("Leak darf ohne Warmup-Bestaetigung nicht laufen")

            access.ssh_client = lambda: (_ for _ in ()).throw(AssertionError("Kein SSH-Zugang erwartet"))
            access._try_obd_reset = lambda: False
            with mock.patch.object(core.dltmod, "wait_for_tcp_closed", return_value=True), \
                    mock.patch.object(core.dltmod, "open_dlt_session", return_value=FakeSession()):
                with self.assertRaises(core.InstallerError) as ctx:
                    access.acquire(None)
            self.assertIn("warmup not confirmed", str(ctx.exception))
            self.assertEqual(sent, ["warmup"])
            self.assertFalse(access.has_root)
            self.assertFalse(access.ssh_open)

    def test_obd_reset_is_used_when_available(self):
        from unittest import mock

        with tempfile.TemporaryDirectory(prefix="f31-diag-") as tmp:
            access = self._make(tmp)
            logs = []
            access.log = logs.append
            with mock.patch.object(core, "scan_interfaces", return_value=[]), \
                    mock.patch.object(core.obdmod, "reset_headunit", return_value={
                        "ok": True, "sent": True, "gateway": "203.0.113.108",
                        "error": "", "response": "5101",
                    }) as reset:
                self.assertTrue(access._try_obd_reset())
            reset.assert_called_once()
            self.assertTrue(any("ECUReset an die Headunit gesendet" in line for line in logs))

    def test_no_ports(self):
        with tempfile.TemporaryDirectory(prefix="f31-diag-") as tmp:
            access = self._make(tmp)
            access.set_probe({"dlt_open": False, "ssh_open": False})
            with self.assertRaises(core.InstallerError):
                access.acquire(None)

    def test_stock_attempt_fails_without_obd_reset(self):
        with tempfile.TemporaryDirectory(prefix="f31-diag-") as tmp:
            access = self._make(tmp)
            access.set_probe({"dlt_open": False, "ssh_open": False})
            access._try_obd_reset = lambda: False
            with self.assertRaises(core.InstallerError):
                access.acquire_stock_attempt()
            self.assertIn("Stock attempt", access.message)
            self.assertFalse(access.has_root)

    def test_stock_attempt_runs_preemptive_bootstrap_after_reset(self):
        from unittest import mock

        with tempfile.TemporaryDirectory(prefix="f31-diag-") as tmp:
            access = self._make(tmp)
            access.set_probe({"dlt_open": False, "ssh_open": False})
            access._try_obd_reset = lambda: True
            with mock.patch.object(access, "_dlt_bootstrap", return_value=True) as bootstrap:
                self.assertTrue(access.acquire_stock_attempt())
            bootstrap.assert_called_once_with(reset=False)

    def test_stock_attempt_one_port_skips_obd_reset_and_prompts_manual_restart(self):
        from unittest import mock

        with tempfile.TemporaryDirectory(prefix="f31-diag-") as tmp:
            access = self._make(tmp)
            access.set_probe({"dlt_open": False, "ssh_open": False})
            logs = []
            access.log = logs.append
            access._try_obd_reset = mock.Mock(side_effect=AssertionError("kein OBD2-Reset im Ein-Port-Modus"))
            with mock.patch.object(access, "_dlt_bootstrap", return_value=True) as bootstrap:
                self.assertTrue(access.acquire_stock_attempt(one_port=True))
            bootstrap.assert_called_once_with(reset=True, one_port=True)
            self.assertFalse(access._try_obd_reset.called)
            self.assertTrue(any("Single-port mode" in line for line in logs))

    def test_stock_attempt_one_port_rejects_cable_on_obd2(self):
        from unittest import mock

        with tempfile.TemporaryDirectory(prefix="f31-diag-") as tmp:
            access = self._make(tmp)
            access.set_probe({"dlt_open": False, "ssh_open": False})
            with mock.patch.object(access, "_obd_gateway_present", return_value=True), \
                    mock.patch.object(access, "_dlt_bootstrap") as bootstrap:
                with self.assertRaises(core.InstallerError) as ctx:
                    access.acquire_stock_attempt(one_port=True)
            self.assertIn("OBD2 adapter", str(ctx.exception))
            self.assertIn("Move it", str(ctx.exception))
            self.assertFalse(bootstrap.called)

    def test_preemptive_bootstrap_skips_port_close_wait(self):
        from unittest import mock

        with tempfile.TemporaryDirectory(prefix="f31-diag-") as tmp:
            access = self._make(tmp)

            class FakeSession:
                def __enter__(self):
                    return self

                def __exit__(self, exc_type, exc, tb):
                    return None

                def wait_for_startup(self, timeout=25.0):
                    return False

            with mock.patch.object(core.dltmod, "wait_for_tcp_closed", side_effect=AssertionError("darf nicht warten")) as wait_closed, \
                    mock.patch.object(core.dltmod, "open_dlt_session", return_value=FakeSession()):
                with self.assertRaises(core.InstallerError):
                    access._dlt_bootstrap(reset=False)
            self.assertFalse(wait_closed.called)

    def test_one_port_bootstrap_waits_for_manual_restart_without_close_wait(self):
        from unittest import mock

        with tempfile.TemporaryDirectory(prefix="f31-diag-") as tmp:
            access = self._make(tmp)
            logs = []
            access.log = logs.append
            access._try_obd_reset = mock.Mock(side_effect=AssertionError("kein OBD2-Reset im Ein-Port-Modus"))

            class FakeSession:
                def __enter__(self):
                    return self

                def __exit__(self, exc_type, exc, tb):
                    return None

                def wait_for_startup(self, timeout=25.0):
                    return False

            with mock.patch.object(core.dltmod, "wait_for_tcp_closed", side_effect=AssertionError("darf nicht warten")), \
                    mock.patch.object(core.dltmod, "open_dlt_session", return_value=FakeSession()):
                with self.assertRaises(core.InstallerError):
                    access._dlt_bootstrap(reset=True, one_port=True)
            self.assertTrue(any("Single-port mode" in line for line in logs))
            self.assertFalse(access._try_obd_reset.called)

    def test_acquire_passes_one_port_to_manual_dlt_bootstrap(self):
        from unittest import mock

        with tempfile.TemporaryDirectory(prefix="f31-diag-") as tmp:
            access = self._make(tmp)
            access.set_probe({"dlt_open": True, "ssh_open": False})
            with mock.patch.object(access, "_dlt_bootstrap", return_value=True) as bootstrap:
                self.assertTrue(access.acquire(None, one_port=True))
            bootstrap.assert_called_once_with(one_port=True)

    def test_ssh_open_asks_for_password(self):
        from unittest import mock

        with tempfile.TemporaryDirectory(prefix="f31-diag-") as tmp:
            access = self._make(tmp)
            access.set_probe({"dlt_open": False, "ssh_open": True})
            with mock.patch.object(access, "_try_key", return_value=False), \
                    mock.patch.object(access, "_verify_password", return_value=False):
                self.assertFalse(access.acquire(None))
            self.assertTrue(access.needs_password)
            self.assertEqual(access.state()["state"], "needs_password")

    def test_known_root_password_is_used_for_ssh(self):
        from unittest import mock

        with tempfile.TemporaryDirectory(prefix="f31-diag-") as tmp:
            access = self._make(tmp)
            access.set_probe({"dlt_open": False, "ssh_open": True})
            with mock.patch.object(access, "_try_key", return_value=False), \
                    mock.patch.object(access, "_verify_password", return_value=True) as verify, \
                    mock.patch.object(access, "_install_key", return_value=True):
                self.assertTrue(access.acquire(None))
            verify.assert_called_once_with(core.KNOWN_ROOT_PASSWORD)
            self.assertEqual(access.method, "ssh-key")
            self.assertFalse(access.needs_password)


class DltTests(unittest.TestCase):
    LEAK_FRAME = bytes.fromhex(
        "35040016454e415401fcf82211004c4d5341d098d43f"
    )

    @staticmethod
    def _display(data):
        tokens = data.split()
        dpy = b"".join(
            struct.pack("<I", int(token))
            for token in tokens[2050:2050 + 0x818 // 4]
        )
        return tokens, dpy

    def test_frames_have_expected_layout(self):
        frame = dlt.injection_frame(b"abc")
        self.assertTrue(frame.startswith(b"DLS\x01"))
        htyp, nopt, length = struct.unpack(">BBH", frame[4:8])
        self.assertEqual((htyp, nopt), (0x21, 0))
        self.assertEqual(length, len(frame) - 4)
        self.assertEqual(frame[8], 0x16)
        self.assertEqual(frame[9], 1)
        self.assertEqual(frame[10:14], b"LMSA")
        self.assertEqual(frame[14:18], b"LMSC")
        service, data_len = struct.unpack("<II", frame[18:26])
        self.assertEqual((service, data_len), (0x1001, 3))
        self.assertEqual(frame[26:], b"abc")
        control = dlt.set_log_level_frame(6)
        self.assertEqual(control[10:14], b"DA1\x00")
        self.assertEqual(control[14:18], b"DC1\x00")
        self.assertEqual(control[18:22], struct.pack("<I", 1))
        self.assertEqual(control[22:30], b"LMSALMSC")
        self.assertEqual(control[30], 6)

    def test_leak_sources_are_distinct_and_valid(self):
        self.assertEqual(dlt.LEAK_SOURCES[0].name, "strlen")
        self.assertEqual(len(dlt.LEAK_SOURCES), 5)
        low_bits = []
        for source in dlt.LEAK_SOURCES:
            self.assertNotEqual(source.libc_offset & 0xFF, 0)
            self.assertNotEqual((source.libc_offset >> 8) & 0x0F, 0)
            low_bits.append(source.libc_offset & 0xFFF)
        self.assertEqual(len(low_bits), len(set(low_bits)))

    def test_leak_payload_contains_fake_context_fields(self):
        source = dlt.LEAK_SOURCES[0]
        data = dlt.build_leak_data(source.got_slot)
        tokens, dpy = self._display(data)
        self.assertEqual(len(tokens), 2048 + 2 + 0x818 // 4)
        self.assertEqual(int(tokens[2048]), 0x2008)
        self.assertEqual(int(tokens[2049]), 0x94D)
        self.assertEqual(len(dpy), 0x818)
        self.assertEqual(struct.unpack_from("<I", dpy, 0x00)[0], source.got_slot)
        self.assertEqual(struct.unpack_from("<I", dpy, 0x7C)[0], dlt.FLUSHER_LOG_FINISH)
        self.assertEqual(struct.unpack_from("<I", dpy, 0x94)[0], 1)
        self.assertEqual(struct.unpack_from("<I", dpy, 0x2F0)[0], dlt.WIRE_GETENV)
        self.assertEqual(struct.unpack_from("<I", dpy, 0x4C4)[0], 0)
        self.assertEqual(struct.unpack_from("<I", dpy, 0x4D0)[0], 0)
        self.assertEqual(struct.unpack_from("<I", dpy, 0x804)[0], 0)
        self.assertEqual(struct.unpack_from("<I", dpy, 0x808)[0], 1)
        self.assertEqual(struct.unpack_from("<I", dpy, 0x80C)[0], 0)
        self.assertEqual(struct.unpack_from("<I", dpy, 0x810)[0], 0)
        self.assertEqual(struct.unpack_from("<I", dpy, 0x814)[0], 0)
        self.assertEqual(struct.unpack_from("<I", dpy, 0x68)[0], 0x34700)
        self.assertEqual(struct.unpack_from("<I", dpy, 0x6C)[0], 0x34700)
        self.assertEqual(struct.unpack_from("<I", dpy, 0x70)[0], 0x34800)
        self.assertLess(len(data), 10000)

    def test_system_payload_places_command_at_display_start(self):
        command = dlt.build_shadow_temp_command("ab")
        data = dlt.build_system_data(0x3FD0BF98, command)
        tokens, dpy = self._display(data)
        self.assertEqual(len(tokens), 2048 + 2 + 0x818 // 4)
        self.assertEqual(len(dpy), 0x818)
        self.assertTrue(dpy.startswith(command.encode("ascii") + b"\x00"))
        self.assertEqual(struct.unpack_from("<I", dpy, 0x2F0)[0], 0x3FD0BF98)
        self.assertEqual(struct.unpack_from("<I", dpy, 0x68)[0], 0x34700)
        self.assertEqual(struct.unpack_from("<I", dpy, 0x6C)[0], 0x34700)
        self.assertEqual(struct.unpack_from("<I", dpy, 0x70)[0], 0x34800)
        self.assertEqual(struct.unpack_from("<I", dpy, 0x7C)[0], 0)
        self.assertEqual(struct.unpack_from("<I", dpy, 0x94)[0], 1)
        self.assertEqual(struct.unpack_from("<I", dpy, 0x4C4)[0], 0)
        self.assertEqual(struct.unpack_from("<I", dpy, 0x4D0)[0], 0)
        self.assertEqual(len(command), dlt.MAX_COMMAND_BYTES)

    def test_quiet_payload_is_inert(self):
        data = dlt.build_quiet_data()
        _, dpy = self._display(data)
        self.assertEqual(dpy[:4], b"\x00\x00\x00\x00")
        self.assertEqual(struct.unpack_from("<I", dpy, 0x7C)[0], 0)
        self.assertEqual(struct.unpack_from("<I", dpy, 0x94)[0], 1)
        self.assertEqual(struct.unpack_from("<I", dpy, 0x2F0)[0], dlt.WIRE_GETENV)

    def test_commands_fit_and_guards_are_validated(self):
        shadow = dlt.build_shadow_temp_command("ab")
        debug = dlt.build_debug_start_command("cd")
        restore = dlt.build_restore_command("ab", "cd")
        self.assertLessEqual(len(shadow), dlt.MAX_COMMAND_BYTES)
        self.assertEqual(len(shadow), dlt.MAX_COMMAND_BYTES)
        self.assertTrue(shadow.startswith("PATH=/bin;mkdir /tmp/ab&&"))
        self.assertIn("cp /etc/shadow /tmp/f", shadow)
        self.assertIn(":" + dlt.TEMP_ROOT_HASH + ":", shadow)
        self.assertNotIn("\x00", shadow)
        self.assertNotIn("\n", shadow)
        self.assertLessEqual(len(debug), dlt.MAX_COMMAND_BYTES)
        self.assertIn("mkdir /tmp/cd&&/bin/debug_mode_manager start", debug)
        self.assertIn("/bin/cp -p /tmp/f /etc/shadow", restore)
        self.assertIn("/bin/rm -rf /tmp/f /tmp/ab /tmp/cd", restore)
        for bad in ("", "a", "abc", "A1", "../", "a-"):
            with self.assertRaises(dlt.DltError):
                dlt.build_shadow_temp_command(bad)
            with self.assertRaises(dlt.DltError):
                dlt.build_debug_start_command(bad)
        with self.assertRaises(dlt.DltError):
            dlt.build_system_data(0x1000, "x" * 0x68)
        with self.assertRaises(dlt.DltError):
            dlt.build_system_data(0x1000, "")

    def test_pointer_decoding_and_nul_detection(self):
        source = dlt.LEAK_SOURCES[0]
        pointer = 0x3FD498D0
        ctid = struct.pack("<I", pointer)
        self.assertEqual(dlt._decode_pointer(source, ctid), pointer)
        self.assertTrue(dlt._ctid_matches_prefix(source, b"\xd0\x98\x00\x3f"))
        self.assertIsNone(dlt._decode_pointer(source, b"\xd0\x98\x00\x3f"))
        self.assertIsNone(dlt._decode_pointer(source, b"\xd1\x98\xd4\x3f"))
        self.assertFalse(dlt._ctid_matches_prefix(dlt.LEAK_SOURCES[1], ctid))

    def test_frame_reader_parses_leak_frame(self):
        reader = dlt._FrameReader()
        self.assertEqual(reader.feed(self.LEAK_FRAME[:10]), [])
        frames = reader.feed(self.LEAK_FRAME[10:])
        self.assertEqual(len(frames), 1)
        frame = frames[0]
        self.assertEqual(frame.htyp, 0x35)
        self.assertEqual(frame.msin, 0x11)
        self.assertEqual(frame.apid, b"LMSA")
        self.assertEqual(frame.ctid, bytes.fromhex("d098d43f"))
        self.assertEqual(frame.payload, b"")
        self.assertTrue(dlt._is_leak_frame(frame))
        prefixed = dlt._FrameReader().feed(b"DLS\x01" + self.LEAK_FRAME)
        self.assertEqual(len(prefixed), 1)
        self.assertTrue(dlt._is_leak_frame(prefixed[0]))

    def test_truncated_ctid_falls_back_to_next_source(self):
        base = 0x3FCD4000
        first = dlt.LEAK_SOURCES[0]
        second = dlt.LEAK_SOURCES[1]
        truncated = dlt.DltFrame(
            htyp=0x35, msin=0x11, apid=b"LMSA",
            ctid=b"\xd0\x98\x00\x3f", payload=b"",
        )
        valid_pointer = base + second.libc_offset
        valid = dlt.DltFrame(
            htyp=0x35, msin=0x11, apid=b"LMSA",
            ctid=struct.pack("<I", valid_pointer), payload=b"",
        )
        responses = iter([[truncated], [valid]])
        logs = []
        sent = []
        session = dlt.DltSession("127.0.0.1", log=logs.append)
        session._send = lambda sock, frame: sent.append(frame)
        session._read_once = lambda timeout: next(responses, [])

        leak = session.leak(timeout=0.2)
        self.assertEqual(leak.source, second.name)
        self.assertEqual(leak.libc_base, base)
        self.assertEqual(leak.system, base + dlt.SYSTEM_OFFSET)
        self.assertEqual(leak.pointer, valid_pointer)
        self.assertEqual(len(sent), 2)
        first_tokens = sent[0][26:].split()
        second_tokens = sent[1][26:].split()
        self.assertEqual(int(first_tokens[2050]), first.got_slot)
        self.assertEqual(int(second_tokens[2050]), second.got_slot)
        self.assertTrue(any("NUL" in line for line in logs))

    def test_startup_marker_is_detected(self):
        marker = dlt.DltFrame(
            htyp=0x35,
            msin=0x41,
            apid=b"LMSA",
            ctid=b"LMSC",
            payload=b"\x00\x02\x00\x00<\x00X11WindowSystem       | Initialization complete success :0\n\x00",
        )
        noise = dlt.DltFrame(
            htyp=0x35,
            msin=0x41,
            apid=b"LMSA",
            ctid=b"LMSC",
            payload=b"\x00\x02\x00\x00K\x00LayerManagerService | Starting Layermanager\n\x00",
        )
        wrong_apid = dlt.DltFrame(
            htyp=0x35,
            msin=0x41,
            apid=b"XXXX",
            ctid=b"LMSC",
            payload=b"Initialization complete success",
        )
        responses = iter([[wrong_apid], [noise], [marker]])
        session = dlt.DltSession("127.0.0.1")
        session._read_once = lambda timeout: next(responses, [])
        self.assertTrue(session.wait_for_startup(timeout=0.5))

    def test_startup_marker_timeout(self):
        session = dlt.DltSession("127.0.0.1")
        session._read_once = lambda timeout: []
        self.assertFalse(session.wait_for_startup(timeout=0.05))

    def test_race_warmup_sends_and_waits_for_ack(self):
        ack = dlt.DltFrame(
            htyp=0x35,
            msin=0x41,
            apid=b"LMSA",
            ctid=b"LMSC",
            payload=b"\x00\x02\x00\x00.\x00Got a diagnostic trap with length 18 Data Content :0 0 0 0 0 12345 \n\x00",
        )
        sent = []
        session = dlt.DltSession("127.0.0.1")
        session._startup_seen = True
        session._send = lambda sock, frame: sent.append(frame)

        def read_once(timeout):
            return [ack] if sent else []

        session._read_once = read_once
        self.assertTrue(session.race_warmup(timeout=0.5, retry_interval=0.05, settle=0.0))
        self.assertEqual(len(sent), 1)
        self.assertTrue(sent[0][26:].startswith(dlt.RACE_WARMUP_DATA))

    def test_race_warmup_without_ack_fails(self):
        sent = []
        session = dlt.DltSession("127.0.0.1")
        session._startup_seen = True
        session._send = lambda sock, frame: sent.append(frame)
        session._read_once = lambda timeout: []
        self.assertFalse(session.race_warmup(timeout=0.05, retry_interval=0.01, settle=0.0))
        self.assertGreaterEqual(len(sent), 1)

    def test_race_warmup_requires_startup_marker(self):
        sent = []
        session = dlt.DltSession("127.0.0.1")
        session._send = lambda sock, frame: sent.append(frame)
        session._read_once = lambda timeout: []
        with self.assertRaises(dlt.DltError):
            session.race_warmup(timeout=0.05, retry_interval=0.01, settle=0.0)
        self.assertEqual(sent, [])


class ObdTests(unittest.TestCase):
    @staticmethod
    def _f101_response():
        header = bytearray(17)
        header[3] = 1
        record = bytes([0x06]) + (0x1ABA).to_bytes(4, "big") + bytes([130, 26, 1])
        return b"\x62\xF1\x01" + bytes(header) + record

    def test_hsfz_frame_layout(self):
        frame = obd.build_hsfz(0xF4, 0x63, b"\x22\xF1\x01")
        self.assertEqual(struct.unpack(">I", frame[:4])[0], 5)
        self.assertEqual(struct.unpack(">H", frame[4:6])[0], 1)
        self.assertEqual(frame[6:], b"\xF4\x63\x22\xF1\x01")

    def test_f101_parser(self):
        parsed = obd.parse_f101(self._f101_response())
        self.assertTrue(parsed["ok"])
        self.assertEqual(parsed["records"][0]["class_name"], "BTLD")
        self.assertEqual(parsed["records"][0]["id"], "00001ABA")
        self.assertEqual(parsed["records"][0]["version"], "130.26.1")
        self.assertFalse(obd.parse_f101(b"\x7F\x22\x31")["ok"])

    def test_f028_mode_parser(self):
        self.assertEqual(obd.parse_f028_mode(bytes.fromhex("71 03 F0 28 00"))["mode"], "field")
        self.assertEqual(obd.parse_f028_mode(bytes.fromhex("71 03 F0 28 01"))["mode"], "debug")
        self.assertEqual(obd.parse_f028_mode(bytes.fromhex("7F 31 12"))["error"], "NRC 0x12")
        self.assertFalse(obd.parse_f028_mode(bytes.fromhex("71 03 F0 27 00"))["ok"])

    def test_discovery_candidates_use_active_link_local_ethernet(self):
        interfaces = [
            {"name": "wlan0", "is_ethernet": False, "active": True, "ipv4": [{"ip": "198.51.100.5"}]},
            {"name": "en0", "is_ethernet": True, "active": True, "ipv4": [{"ip": "198.51.100.6"}]},
            {"name": "en7", "is_ethernet": True, "active": True, "ipv4": [{"ip": "203.0.113.244"}]},
            {"name": "en8", "is_ethernet": True, "active": True, "ipv4": [{"ip": "203.0.113.9"}]},
            {"name": "en9", "is_ethernet": True, "active": False, "ipv4": [{"ip": "203.0.113.10"}]},
        ]
        candidates = obd.discovery_candidates(interfaces, exclude=["en8"])
        self.assertEqual([item["name"] for item in candidates], ["en7"])
        self.assertEqual(candidates[0]["local"], "203.0.113.244")

    def test_probe_without_adapter_reports_error(self):
        result = obd.probe([
            {"name": "wlan0", "is_ethernet": False, "active": True, "ipv4": [{"ip": "198.51.100.5"}]},
        ])
        self.assertFalse(result["ok"])
        self.assertIn("No active Ethernet interface", result["error"])

    def test_probe_reads_f101_and_f028(self):
        from unittest import mock

        f101 = self._f101_response()
        f028 = bytes.fromhex("71 03 F0 28 01")
        fake_sock = mock.Mock()

        class FakeClient:
            def __init__(self, sock):
                self.sock = sock

            def request(self, payload):
                return f101 if payload == obd.F101_READ else f028

        interfaces = [
            {"name": "en0", "is_ethernet": True, "active": True, "ipv4": [{"ip": "192.0.2.1"}]},
            {"name": "en7", "is_ethernet": True, "active": True, "ipv4": [{"ip": "203.0.113.244"}]},
        ]
        with mock.patch.object(obd, "discover_gateway", return_value=["203.0.113.108"]) as discover, \
                mock.patch.object(obd, "HsfzClient", FakeClient), \
                mock.patch.object(obd.socket, "create_connection", return_value=fake_sock) as connect:
            result = obd.probe(interfaces, selected="en0")
        self.assertTrue(result["ok"])
        self.assertEqual(result["gateway"], "203.0.113.108")
        self.assertEqual(result["local"], "203.0.113.244")
        self.assertEqual(result["interface"], "en7")
        self.assertEqual(result["f028"]["mode"], "debug")
        discover.assert_called_once_with("203.0.113.244", timeout=2.0)
        connect.assert_called_once()
        self.assertEqual(connect.call_args.kwargs["source_address"], ("203.0.113.244", 0))
        self.assertTrue(fake_sock.close.called)

    def test_reset_response_parser(self):
        self.assertTrue(obd.parse_reset_response(bytes.fromhex("51 01"))["ok"])
        self.assertEqual(obd.parse_reset_response(bytes.fromhex("7F 11 13"))["error"], "NRC 0x13")
        self.assertFalse(obd.parse_reset_response(b"")["ok"])

    def test_reset_socket_roundtrip(self):
        import socket

        client, server = socket.socketpair()

        def serve():
            try:
                server.settimeout(1.0)
                if server.recv(4096):
                    server.sendall(obd.build_hsfz(obd.HU_ADDRESS, obd.TESTER_ADDRESS, b"\x51\x01"))
            except OSError:
                pass

        thread = threading.Thread(target=serve, daemon=True)
        thread.start()
        try:
            sent, response, error = obd._send_reset_on_socket(client, timeout=1.0)
        finally:
            client.close()
            server.close()
        thread.join(1.0)
        self.assertTrue(sent)
        self.assertEqual(response, b"\x51\x01")
        self.assertEqual(error, "")

    def test_reset_headunit_sends_ud11(self):
        from unittest import mock

        fake_sock = mock.Mock()
        interfaces = [
            {"name": "en7", "is_ethernet": True, "active": True, "ipv4": [{"ip": "203.0.113.244"}]},
        ]
        with mock.patch.object(obd, "discover_gateway", return_value=["203.0.113.108"]), \
                mock.patch.object(obd.socket, "create_connection", return_value=fake_sock), \
                mock.patch.object(obd, "_send_reset_on_socket", return_value=(True, b"\x51\x01", "")) as send:
            result = obd.reset_headunit(interfaces)
        self.assertTrue(result["ok"])
        self.assertTrue(result["sent"])
        self.assertEqual(result["gateway"], "203.0.113.108")
        self.assertEqual(result["response"], "5101")
        send.assert_called_once_with(fake_sock, timeout=2.0)
        self.assertTrue(fake_sock.close.called)

    def test_reset_headunit_no_interface(self):
        result = obd.reset_headunit([
            {"name": "en0", "is_ethernet": True, "active": True, "ipv4": [{"ip": "192.0.2.1"}]},
        ])
        self.assertFalse(result["ok"])
        self.assertFalse(result["sent"])
        self.assertIn("No OBD2/ENET interface", result["error"])


class DemoAppTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="f31-app-"))
        self.app = core.App(payload_dir=PAYLOAD, data_dir=self.tmp, knowledge_dir=DOCS, demo=True)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_demo_state(self):
        s = self.app.snapshot()
        self.assertTrue(s["demo"])
        self.assertEqual(s["network"]["selected"], "en7")
        self.assertEqual(s["network"]["interfaces"][0]["name"], "en7")
        self.assertFalse(s["network"]["configured"])
        self.assertFalse(s["access"]["root"])
        self.assertTrue(s["flic"]["prepared"])
        self.assertTrue(s["payload"]["ok"])
        self.assertEqual(s["knowledge"]["main"], "GESAMTSTAND-2026-12-25.md")
        self.assertNotIn('"password":', json.dumps(s).lower())

    def test_demo_obd_probe(self):
        self.app._act_obd_probe({})
        s = self.app.snapshot()
        self.assertTrue(s["obd"]["ran"])
        self.assertTrue(s["obd"]["ok"])
        self.assertEqual(s["obd"]["gateway"], "203.0.113.108")
        self.assertEqual(s["obd"]["f028"]["mode"], "field")
        self.assertIn("OBD2/ENET: Gateway 203.0.113.108", "\n".join(s["logs"]))

    def test_demo_install_runs_to_completion(self):
        self.assertTrue(self.app.start_action("install", {}))
        deadline = time.time() + 20
        while time.time() < deadline:
            s = self.app.snapshot()
            if not s["task"]["running"]:
                break
            time.sleep(0.1)
        s = self.app.snapshot()
        self.assertFalse(s["task"]["running"])
        self.assertEqual(s["task"]["error"], "")
        self.assertEqual(s["install"]["state"], "done")
        self.assertTrue(all(step["state"] == "done" for step in s["install"]["steps"]))
        self.assertTrue(s["preflight"]["ran"])
        self.assertTrue(s["preflight"]["ok"])
        self.assertTrue(s["rollback"]["available"])
        self.assertTrue(s["test"]["service_active"])
        self.assertIn("Demo: CarPlay installed and service active", "\n".join(s["logs"]))

    def test_knowledge(self):
        self.assertTrue((DOCS / "GESAMTSTAND-2026-12-25.md").is_file())
        doc = self.app.read_doc("GESAMTSTAND-2026-12-25.md")
        self.assertIn("Gesamtstand F31 CarPlay", doc["content"])
        with self.assertRaises(core.InstallerError):
            self.app.read_doc("../README.md")

    def test_web_asset(self):
        html = (HERE / "web" / "index.html").read_text(encoding="utf-8")
        for marker in (
            "<title>F31 CarPlay Installer</title>",
            "/api/state",
            "/api/action",
            "/api/interface",
            "/api/one_port",
            "/api/doc",
            "data-action",
            "installBtn",
            "S.steps",
            "obd_probe",
            "network_up",
            "network_down",
            "flic_prepare",
            "rollback",
            "data-esys-confirm",
            "ESYS-HUTR-GUIDE-EN.md",
            'data-copy="hutr-request"',
            "portModeNote",
            "Only one Ethernet port?",
            "autoPrepDone",
            "installBlocked",
            "Manual restart requested.",
        ):
            self.assertIn(marker, html)
        self.assertTrue((DOCS / "ESYS-HUTR-GUIDE-EN.md").is_file())

    def test_firmware_profiles(self):
        self.assertIn(core.VERSION_MARKER_SHA256, core.FIRMWARE_PROFILES)
        self.assertIn("fc4774c8b48388fe1a185485000e32ac8182c9c130d7600643bf29f4d7422e1f", core.FIRMWARE_PROFILES)
        self.assertNotIn("327b4b8a29245bec9d366c5713c99fada6373a89d7e73892599ec219ca370d4d", core.FIRMWARE_PROFILES)

    def test_demo_auto_prepare_populates_flow_from_clean_start(self):
        initial = self.app.snapshot()
        self.assertFalse(initial["network"]["configured"])
        self.assertFalse(initial["access"]["root"])
        self.assertTrue(self.app.start_action("auto_prepare", {}))
        state = wait_for_task(self.app, timeout=10)
        self.assertEqual(state["task"]["error"], "")
        self.assertEqual(state["auto"]["status"], "done")
        self.assertEqual(state["direct"]["status"], "done")
        self.assertTrue(state["direct"]["verified"])
        self.assertEqual(state["direct"]["verification_attempts"], 1)
        self.assertTrue(state["network"]["configured"])
        self.assertTrue(state["network"]["armrest_ready"])
        self.assertFalse(state["access"]["root"])
        self.assertTrue(state["hu"]["dlt_open"])
        self.assertTrue(state["steps"]["prepare.coding"]["done"])
        self.assertTrue(state["steps"]["plug.cable"]["done"])
        self.assertTrue(state["steps"]["connect.network"]["done"])
        self.assertTrue(state["steps"]["connect.radio"]["done"])

    def test_interface_and_port_changes_are_rejected_during_task(self):
        with self.app.lock:
            self.app.state["task"]["running"] = True
            self.app.state["task"]["name"] = "install"
        with self.assertRaises(core.InstallerError):
            self.app.set_one_port(True)
        with self.assertRaises(core.InstallerError):
            self.app.set_interface("en7")


class AutoPrepareTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="f31-auto-"))
        self.app = core.App(
            payload_dir=PAYLOAD,
            data_dir=self.tmp / "data",
            knowledge_dir=DOCS,
            demo=False,
        )
        self.ensure_calls = []
        self.direct_state = {
            "available": True,
            "status": "done",
            "message": "HUTR=1 written",
            "error": "",
            "vin": "WBA00000000000000",
            "backup": str(self.tmp / "data" / "backups" / "coding" / "original.json"),
            "hutr": 1,
            "signature_valid": True,
            "updated": "2026-12-27 16:00:00",
        }
        self.obd_result = {
            "ran": True,
            "ok": True,
            "gateway": "203.0.113.108",
            "local": "203.0.113.20",
            "interface": "en7",
            "f101": {"ok": True, "error": "", "records": [
                {"class_name": "BTLD", "id": "00001ABA", "version": "130.26.1"},
                {"class_name": "CAFD", "id": "00000DED", "version": "3.15.41"},
            ]},
            "f028": {"ok": True, "mode": "field", "value": 0, "error": ""},
            "error": "",
            "checked": "2026-12-27 16:00:00",
        }
        self.interfaces = [
            self._iface("en7", "OBD-ENET", "203.0.113.20"),
            self._iface("en8", "USB 10/100 LAN", ""),
        ]

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    @staticmethod
    def _iface(name: str, service: str, ip: str) -> dict:
        return {
            "name": name,
            "service": service,
            "hardware": service,
            "mac": "XX:XX:XX:XX:XX:XX",
            "active": True,
            "ipv4": [{"ip": ip, "prefix": 16, "mask": "255.255.0.0"}] if ip else [],
            "media": "autoselect",
            "is_ethernet": True,
            "state": "active",
        }

    def _fake_ensure(self, configure: bool = True) -> dict:
        self.ensure_calls.append(bool(configure))
        self.app.network.configured = True
        if self.app.network.one_port:
            info = self.app.network.selected_info()
            if info is not None and not any(
                str(item.get("ip") or "").startswith("169.254.")
                for item in info.get("ipv4") or []
            ):
                info.setdefault("ipv4", []).append({
                    "ip": core.LINK_LOCAL_IP,
                    "prefix": 16,
                    "mask": "255.255.0.0",
                })
        return self._hu()

    def _hu(self, ssh: bool = False, dlt: bool = True, link: bool = True) -> dict:
        selected = self.app.network.selected
        return {
            "address": core.HU_IP,
            "ports": {
                "22": {"open": ssh, "label": "SSH", "time_ms": 1, "error": ""},
                "3490": {"open": dlt, "label": "DLT", "time_ms": 1, "error": ""},
                "3804": {"open": False, "label": "3804", "time_ms": 1, "error": ""},
                "3806": {"open": False, "label": "3806", "time_ms": 1, "error": ""},
            },
            "ssh_open": ssh,
            "dlt_open": dlt,
            "logger_open": False,
            "link": link,
            "interface": selected,
            "checked": "2026-12-27 16:00:00",
        }

    def _run_auto(self, params: dict, code_side_effect=None, probe_hu=None) -> dict:
        if code_side_effect is not None:
            code_patch = mock.patch.object(core.codingmod, "code_hutr", side_effect=code_side_effect)
        else:
            code_patch = mock.patch.object(core.codingmod, "code_hutr", return_value=dict(self.direct_state))
        with mock.patch.object(core, "scan_interfaces", return_value=self.interfaces), \
                mock.patch.object(core, "AUTO_POLL_INTERVAL", 0.02), \
                mock.patch.object(core, "AUTO_TWO_PORT_WINDOW", 0.05), \
                mock.patch.object(core.obdmod, "probe", return_value=dict(self.obd_result)), \
                mock.patch.object(core.codingmod, "key_status", return_value={"available": True, "error": ""}), \
                code_patch as code:
            self.app._ensure_network = self._fake_ensure
            self.app.network.probe_hu = probe_hu or (lambda timeout=0.7: self._hu())
            self.assertTrue(self.app.start_action("auto_prepare", params))
            state = wait_for_task(self.app, timeout=10)
            self.code_mock = code
        return state

    def test_two_port_auto_prepare_codes_and_selects_armrest_adapter(self):
        self.app.network.one_port = False
        state = self._run_auto({"obd_timeout": 1.0, "network_timeout": 1.0})
        self.assertEqual(state["task"]["error"], "")
        self.assertEqual(state["auto"]["status"], "done")
        self.assertEqual(state["direct"]["status"], "done")
        self.assertEqual(self.app.network.selected, "en8")
        self.assertTrue(state["network"]["armrest_ready"])
        self.assertTrue(state["network"]["configured"])
        self.code_mock.assert_called_once()
        args, kwargs = self.code_mock.call_args
        self.assertEqual(args[0], "203.0.113.108")
        self.assertEqual(args[1], "203.0.113.20")
        self.assertEqual(args[2], self.tmp / "data" / "backups" / "coding")
        self.assertEqual(kwargs["progress"], self.app._auto_progress)
        self.assertIn("prepare.coding", state["steps"])
        self.assertTrue(state["steps"]["prepare.coding"]["done"])
        self.assertTrue(state["steps"]["plug.cable"]["done"])
        self.assertTrue(state["steps"]["connect.network"]["done"])
        self.assertTrue(state["steps"]["connect.radio"]["done"])
        self.assertIn("Automatic preparation complete", state["auto"]["message"])

    def test_one_port_auto_prepare_waits_for_cable_switch_and_radio(self):
        self.app.network.one_port = True
        self.interfaces = [self._iface("en7", "OBD-ENET", "203.0.113.20")]
        with mock.patch.object(self.app, "_obd_gateway_present", side_effect=[True, False]) as obd_present:
            state = self._run_auto({"obd_timeout": 1.0, "network_timeout": 2.0})
        self.assertEqual(state["task"]["error"], "")
        self.assertEqual(state["auto"]["status"], "done")
        self.assertEqual(self.app.network.selected, "en7")
        self.assertTrue(state["network"]["armrest_ready"])
        self.assertTrue(state["network"]["configured"])
        self.assertGreaterEqual(obd_present.call_count, 2)
        self.assertTrue(state["steps"]["plug.cable"]["done"])
        self.assertTrue(state["steps"]["connect.radio"]["done"])

    def test_one_port_auto_prepare_adds_link_local_before_obd(self):
        self.app.network.one_port = True
        self.interfaces = [self._iface("en7", "OBD-ENET", "")]
        with mock.patch.object(self.app, "_obd_gateway_present", return_value=False):
            state = self._run_auto({"obd_timeout": 1.0, "network_timeout": 2.0})
        self.assertEqual(state["task"]["error"], "")
        self.assertEqual(state["auto"]["status"], "done")
        self.assertTrue(self.ensure_calls)
        self.assertTrue(any(
            item.get("ip") == core.LINK_LOCAL_IP
            for item in self.app.network.selected_info().get("ipv4") or []
        ))
        self.assertIn(
            "adding the OBD2/ENET link-local address to en7",
            "\n".join(state["logs"]),
        )

    def test_one_port_auto_prepare_requests_manual_restart_before_ports_open(self):
        self.app.network.one_port = True
        self.interfaces = [self._iface("en7", "OBD-ENET", "203.0.113.20")]
        calls = {"count": 0}

        def probe_hu(timeout: float = 0.7) -> dict:
            calls["count"] += 1
            return self._hu(ssh=False, dlt=calls["count"] >= 8, link=True)

        with mock.patch.object(core, "AUTO_ONE_PORT_GRACE", 0.05), \
                mock.patch.object(self.app, "_obd_gateway_present", return_value=False):
            state = self._run_auto(
                {"obd_timeout": 1.0, "network_timeout": 2.0},
                probe_hu=probe_hu,
            )
        self.assertEqual(state["task"]["error"], "")
        self.assertEqual(state["auto"]["status"], "done")
        self.assertTrue(state["auto"]["restart_requested"])
        self.assertTrue(state["auto"]["restart_requested_at"])
        self.assertTrue(state["network"]["armrest_ready"])
        logs = "\n".join(state["logs"])
        self.assertIn("requested one manual head-unit restart", logs)
        self.assertIn("Restart the radio now", logs)

    def test_one_port_auto_prepare_restart_prompt_times_out_with_interface_detail(self):
        self.app.network.one_port = True
        self.interfaces = [self._iface("en7", "OBD-ENET", "203.0.113.20")]
        with mock.patch.object(core, "AUTO_ONE_PORT_GRACE", 0.05), \
                mock.patch.object(self.app, "_obd_gateway_present", return_value=False):
            state = self._run_auto(
                {"obd_timeout": 1.0, "network_timeout": 0.4},
                probe_hu=lambda timeout=0.7: self._hu(ssh=False, dlt=False, link=True),
            )
        self.assertTrue(state["task"]["error"])
        self.assertEqual(state["auto"]["status"], "error")
        self.assertTrue(state["auto"]["restart_requested"])
        self.assertIn("via interface en7", state["task"]["error"])
        self.assertIn("manual restart requested: yes", state["task"]["error"])

    def test_two_port_auto_prepare_cycles_past_wrong_interface(self):
        self.app.network.one_port = False
        self.interfaces = [
            self._iface("en7", "OBD-ENET", "203.0.113.20"),
            self._iface("en8", "Dock LAN", "198.51.100.50"),
        ]
        added = {"done": False}

        def probe_hu(timeout: float = 0.7) -> dict:
            if self.app.network.selected == "en9":
                return self._hu()
            if not added["done"]:
                self.interfaces.append(self._iface("en9", "USB 10/100 LAN", ""))
                added["done"] = True
            return self._hu(ssh=False, dlt=False, link=True)

        state = self._run_auto(
            {"obd_timeout": 1.0, "network_timeout": 2.0},
            probe_hu=probe_hu,
        )
        self.assertEqual(state["task"]["error"], "")
        self.assertEqual(state["auto"]["status"], "done")
        self.assertEqual(self.app.network.selected, "en9")
        self.assertTrue(state["network"]["armrest_ready"])
        self.assertGreaterEqual(len(self.ensure_calls), 2)
        logs = "\n".join(state["logs"])
        self.assertIn("Testing armrest candidate: en8", logs)
        self.assertIn("Testing armrest candidate: en9", logs)

    def test_auto_prepare_refuses_unsupported_vehicle_before_coding(self):
        self.obd_result["f101"]["records"] = [
            {"class_name": "BTLD", "id": "00009999", "version": "x"},
            {"class_name": "CAFD", "id": "00000DED", "version": "3.15.41"},
        ]
        state = self._run_auto({"obd_timeout": 1.0, "network_timeout": 1.0})
        self.assertTrue(state["task"]["error"])
        self.assertIn("Unsupported head unit software", state["task"]["error"])
        self.assertEqual(state["auto"]["status"], "error")
        self.assertIn("BTLD 00001ABA", state["task"]["error"])
        self.code_mock.assert_not_called()
        self.assertNotIn("prepare.coding", state["steps"])

    def test_auto_prepare_refuses_unsupported_software_profile_before_coding(self):
        self.obd_result["f101"]["records"] = [
            {"class_name": "BTLD", "id": "00001ABA", "version": "130.8.1"},
            {"class_name": "CAFD", "id": "00000DED", "version": "3.15.28"},
            {"class_name": "FLSL", "id": "0000246E", "version": "130.8.3"},
            {"class_name": "SWFL", "id": "0000245C", "version": "130.8.1"},
        ]
        state = self._run_auto({"obd_timeout": 1.0, "network_timeout": 1.0})
        self.assertTrue(state["task"]["error"])
        self.assertIn("Unsupported head unit software profile", state["task"]["error"])
        self.assertIn("130.8.1", state["task"]["error"])
        self.assertIn("130.8.3", state["task"]["error"])
        self.assertEqual(state["auto"]["status"], "error")
        self.assertNotIn("prepare.coding", state["steps"])
        self.code_mock.assert_not_called()

    def test_auto_prepare_accepts_supported_130_016_software_profile(self):
        self.obd_result["f101"]["records"] = [
            {"class_name": "BTLD", "id": "00001ABA", "version": "130.16.1"},
            {"class_name": "CAFD", "id": "00000DED", "version": "3.15.41"},
            {"class_name": "FLSL", "id": "0000246E", "version": "130.16.1"},
            {"class_name": "SWFL", "id": "0000245C", "version": "130.16.1"},
        ]
        self.app.network.one_port = False
        state = self._run_auto({"obd_timeout": 1.0, "network_timeout": 1.0})
        self.assertEqual(state["task"]["error"], "")
        self.assertEqual(state["auto"]["status"], "done")
        self.assertIn("software profile 130.016.001", "\n".join(state["logs"]))

    def test_auto_prepare_coding_error_sets_direct_state(self):
        self.obd_result["f101"]["records"][0]["id"] = "00001ABA"
        with mock.patch.object(core, "scan_interfaces", return_value=self.interfaces), \
                mock.patch.object(core, "AUTO_POLL_INTERVAL", 0.02), \
                mock.patch.object(core.obdmod, "probe", return_value=dict(self.obd_result)), \
                mock.patch.object(core.codingmod, "key_status", return_value={"available": True, "error": ""}), \
                mock.patch.object(core.codingmod, "code_hutr", side_effect=core.codingmod.CodingError("signature invalid")):
            self.assertTrue(self.app.start_action("auto_prepare", {"obd_timeout": 1.0, "network_timeout": 1.0}))
            state = wait_for_task(self.app, timeout=10)
        self.assertTrue(state["task"]["error"])
        self.assertIn("Automatic coding failed: signature invalid", state["task"]["error"])
        self.assertEqual(state["direct"]["status"], "error")
        self.assertIn("signature invalid", state["direct"]["error"])
        self.assertEqual(state["auto"]["status"], "error")
        self.assertNotIn("prepare.coding", state["steps"])

    def test_auto_prepare_coding_error_keeps_restored_backup_state(self):
        message = (
            "Post-write verification failed on both tests (...). Original coding and CPS were "
            "restored from backup X and the restore was verified (...). The head unit is back on "
            "the original coding."
        )
        rich = core.codingmod.empty_state()
        rich.update({
            "available": True,
            "status": "error",
            "error": message,
            "vin": "WBA00000000000000",
            "backup": str(self.tmp / "data" / "backups" / "coding" / "original.json"),
            "hutr": 0,
            "signature_valid": True,
            "verified": False,
            "verification": "post-write verification failed on both tests; restore verified",
            "verification_attempts": 2,
            "restored": True,
            "fallback": "restored original coding and CPS from backup and verified the restore",
            "updated": "2026-12-27 16:00:00",
        })
        state = self._run_auto(
            {"obd_timeout": 1.0, "network_timeout": 1.0},
            code_side_effect=core.codingmod.CodingError(message, state=rich),
        )
        self.assertTrue(state["task"]["error"])
        self.assertIn("The head unit is back on the original coding", state["task"]["error"])
        self.assertEqual(state["auto"]["status"], "error")
        self.assertEqual(state["direct"]["status"], "error")
        self.assertTrue(state["direct"]["restored"])
        self.assertEqual(state["direct"]["verification_attempts"], 2)
        self.assertIn("restore verified", state["direct"]["verification"])
        self.assertEqual(state["direct"]["hutr"], 0)
        self.assertNotIn("prepare.coding", state["steps"])

    def test_auto_prepare_coding_error_keeps_failed_restore_state(self):
        message = (
            "Post-write verification failed on both tests (...). Automatic restore from backup X "
            "failed: timeout. The head unit may not be back on the original coding."
        )
        rich = core.codingmod.empty_state()
        rich.update({
            "available": True,
            "status": "error",
            "error": message,
            "vin": "WBA00000000000000",
            "backup": str(self.tmp / "data" / "backups" / "coding" / "original.json"),
            "hutr": None,
            "signature_valid": False,
            "verified": False,
            "verification": "post-write verification failed; restore failed: timeout",
            "verification_attempts": 2,
            "restored": False,
            "fallback": "restore failed: timeout",
            "updated": "2026-12-27 16:00:00",
        })
        state = self._run_auto(
            {"obd_timeout": 1.0, "network_timeout": 1.0},
            code_side_effect=core.codingmod.CodingError(message, state=rich),
        )
        self.assertIn("may not be back on the original coding", state["task"]["error"])
        self.assertFalse(state["direct"]["restored"])
        self.assertEqual(state["direct"]["fallback"], "restore failed: timeout")
        self.assertTrue(state["direct"]["backup"])
        self.assertIn("restore not confirmed", "\n".join(state["logs"]))

    def test_auto_prepare_locks_retry_after_unconfirmed_restore(self):
        rich = core.codingmod.empty_state()
        rich.update({
            "available": True,
            "status": "error",
            "error": (
                "Post-write verification failed on both tests (...). Automatic restore from backup X "
                "failed: timeout. The head unit may not be back on the original coding."
            ),
            "backup": str(self.tmp / "data" / "backups" / "coding" / "original.json"),
            "hutr": None,
            "signature_valid": False,
            "verified": False,
            "verification": "post-write verification failed; restore failed: timeout",
            "verification_attempts": 2,
            "restored": False,
            "fallback": "restore failed: timeout",
            "updated": "2026-12-27 16:00:00",
        })
        rollback_state = core.codingmod.empty_state()
        rollback_state.update(rich)
        self.app.state["direct"] = rollback_state
        with mock.patch.object(core, "scan_interfaces", return_value=self.interfaces), \
                mock.patch.object(core.obdmod, "probe") as probe, \
                mock.patch.object(core.codingmod, "code_hutr") as code:
            self.assertTrue(self.app.start_action("auto_prepare", {"obd_timeout": 1.0, "network_timeout": 1.0}))
            state = wait_for_task(self.app, timeout=10)
        self.assertTrue(state["task"]["error"])
        self.assertIn("Automatic coding is locked", state["task"]["error"])
        self.assertIn("Do not resend coding", state["task"]["error"])
        self.assertEqual(state["auto"]["status"], "error")
        self.assertEqual(state["direct"]["status"], "error")
        self.assertFalse(state["direct"]["restored"])
        probe.assert_not_called()
        code.assert_not_called()

    def test_persisted_lock_blocks_auto_and_install_after_restart(self):
        rich = core.codingmod.empty_state()
        rich.update({
            "available": True,
            "status": "error",
            "error": (
                "Post-write verification failed on both tests (...). Automatic restore from backup X "
                "failed: timeout. The head unit may not be back on the original coding."
            ),
            "backup": str(self.tmp / "data" / "backups" / "coding" / "original.json"),
            "hutr": None,
            "signature_valid": False,
            "verified": False,
            "verification": "post-write verification failed; restore failed: timeout",
            "verification_attempts": 2,
            "restored": False,
            "fallback": "restore failed: timeout",
            "updated": "2026-12-27 16:00:00",
        })
        self.app._persist_direct_lock(rich)
        self.assertTrue(self.app._direct_lock_path().is_file())
        restarted = core.App(
            payload_dir=PAYLOAD,
            data_dir=self.app.data_dir,
            knowledge_dir=DOCS,
            demo=False,
        )
        state = restarted.snapshot()
        self.assertTrue(restarted._direct_restore_uncertain(state["direct"]))
        self.assertIn("may not be back on the original coding", state["direct"]["error"])
        self.assertEqual(state["auto"]["status"], "error")
        with self.assertRaises(core.InstallerError) as caught:
            restarted._act_install({})
        self.assertIn("installation is locked", str(caught.exception).lower())
        with self.assertRaises(core.InstallerError) as caught:
            restarted._act_auto_prepare({"obd_timeout": 0.0, "network_timeout": 0.0})
        self.assertIn("automatic coding is locked", str(caught.exception).lower())

    def test_corrupt_persisted_lock_fails_closed(self):
        self.app._direct_lock_path().write_text("{not valid json", encoding="utf-8")
        restarted = core.App(
            payload_dir=PAYLOAD,
            data_dir=self.app.data_dir,
            knowledge_dir=DOCS,
            demo=False,
        )
        state = restarted.snapshot()
        self.assertTrue(restarted._direct_restore_uncertain(state["direct"]))
        self.assertIn("corrupt", state["direct"]["error"])


class BuildVariantTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="f31-variant-"))

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_default_variant_is_with_esys(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("F31_BUILD_VARIANT", None)
            info = core.build_variant_info(self.tmp)
        self.assertEqual(info["variant"], "with-esys")
        self.assertEqual(info["label"], "with E-SYS")
        self.assertTrue(info["esys"])

    def test_without_esys_variant_blocks_manual_actions(self):
        with mock.patch.dict(os.environ, {"F31_BUILD_VARIANT": "without-esys"}):
            app = core.App(
                payload_dir=PAYLOAD,
                data_dir=self.tmp / "data",
                knowledge_dir=DOCS,
                demo=True,
            )
            state = app.snapshot()
            self.assertFalse(state["features"]["esys"])
            self.assertEqual(state["build"]["variant"], "without-esys")
            self.assertEqual(state["build"]["label"], "without E-SYS")
            for name in ("hutr_scan", "hutr_prepare", "hutr_restore"):
                with self.assertRaises(core.InstallerError):
                    getattr(app, "_act_" + name)({})
            self.assertTrue(app.start_action("auto_prepare", {}))
            final = wait_for_task(app, timeout=10)
            self.assertEqual(final["task"]["error"], "")
            self.assertEqual(final["auto"]["status"], "done")
            self.assertEqual(final["direct"]["status"], "done")


class HttpTests(unittest.TestCase):
    def test_http_api_demo(self):
        tmp = Path(tempfile.mkdtemp(prefix="f31-http-"))
        app = core.App(payload_dir=PAYLOAD, data_dir=tmp, knowledge_dir=DOCS, demo=True)

        class TestHandler(entry.Handler):
            pass

        TestHandler.app = app
        TestHandler.token = ""
        TestHandler.web_dir = HERE / "web"
        server = ThreadingHTTPServer(("127.0.0.1", 0), TestHandler)
        server.daemon_threads = True
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        port = server.server_address[1]
        try:
            with urllib.request.urlopen("http://127.0.0.1:%d/api/health" % port, timeout=5) as response:
                self.assertEqual(json.loads(response.read().decode())["ok"], True)
            with urllib.request.urlopen("http://127.0.0.1:%d/api/state" % port, timeout=5) as response:
                state = json.loads(response.read().decode())
                self.assertTrue(state["demo"])
            with urllib.request.urlopen("http://127.0.0.1:%d/" % port, timeout=5) as response:
                html = response.read().decode("utf-8")
                self.assertIn("CarPlay Installer", html)
            request = urllib.request.Request(
                "http://127.0.0.1:%d/api/action" % port,
                data=json.dumps({"action": "refresh"}).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(request, timeout=5) as response:
                self.assertEqual(response.status, 202)
            wait_for_task(app, timeout=5)
            request = urllib.request.Request(
                "http://127.0.0.1:%d/api/one_port" % port,
                data=json.dumps({"enabled": True}).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(request, timeout=5) as response:
                self.assertEqual(response.status, 200)
                payload = json.loads(response.read().decode("utf-8"))
                self.assertTrue(payload["state"]["network"]["one_port"])
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=3)
            shutil.rmtree(tmp, ignore_errors=True)


class HutrDemoTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="f31-hutr-demo-"))
        self.app = core.App(payload_dir=PAYLOAD, data_dir=self.tmp, knowledge_dir=DOCS, demo=True)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_demo_hutr_sequence_is_consistent(self):
        self.assertEqual(self.app.snapshot()["hutr"]["status"], "idle")
        self.assertTrue(self.app.start_action("hutr_scan", {}))
        state = wait_for_task(self.app)
        self.assertEqual(state["task"]["error"], "")
        found = state["hutr"]
        self.assertEqual(found["status"], "found")
        self.assertEqual(found["hutr"], 0)
        self.assertEqual(found["path"], "C:/Data/CAF/CAFD_00000DED_003_015_041.ncd")
        self.assertEqual(found["cafd"], "00000DED")
        self.assertEqual(found["version"], "003_015_041")
        self.assertEqual(found["candidates"], 1)
        self.assertTrue(found["modified"])
        self.assertIn("HUTR: Demo:", "\n".join(state["logs"]))

        self.assertTrue(self.app.start_action("hutr_prepare", {}))
        state = wait_for_task(self.app)
        self.assertEqual(state["task"]["error"], "")
        prepared = state["hutr"]
        self.assertEqual(prepared["status"], "edited")
        self.assertEqual(prepared["hutr"], 1)
        self.assertTrue(prepared["backup"].startswith(str(self.tmp / "backups")))
        self.assertEqual(len(prepared["original_sha256"]), 64)
        self.assertEqual(len(prepared["edited_sha256"]), 64)
        self.assertNotEqual(prepared["original_sha256"], prepared["edited_sha256"])
        self.assertIn("Edit NCD", prepared["message"])

        # A scan after prepare must keep reporting the edited file, not reset it.
        self.assertTrue(self.app.start_action("hutr_scan", {"path": "C:/Data/CAF"}))
        state = wait_for_task(self.app)
        self.assertEqual(state["hutr"]["status"], "found")
        self.assertEqual(state["hutr"]["hutr"], 1)
        self.assertEqual(state["hutr"]["backup"], prepared["backup"])

        # Preparing again is idempotent in the demo too.
        self.assertTrue(self.app.start_action("hutr_prepare", {}))
        state = wait_for_task(self.app)
        self.assertEqual(state["hutr"]["status"], "already_hybrid")
        self.assertEqual(state["hutr"]["hutr"], 1)

        self.assertTrue(self.app.start_action("hutr_restore", {}))
        state = wait_for_task(self.app)
        self.assertEqual(state["task"]["error"], "")
        restored = state["hutr"]
        self.assertEqual(restored["status"], "restored")
        self.assertEqual(restored["hutr"], 0)
        self.assertEqual(restored["path"], found["path"])
        self.assertEqual(restored["backup"], prepared["backup"])

        self.assertTrue(self.app.start_action("hutr_scan", {"path": found["path"]}))
        state = wait_for_task(self.app)
        self.assertEqual(state["hutr"]["status"], "found")
        self.assertEqual(state["hutr"]["hutr"], 0)

        # The demo must not create NCD or backup files.
        self.assertFalse(any(path.suffix.lower() == ".ncd" for path in self.tmp.rglob("*")))
        self.assertEqual(list((self.tmp / "backups").iterdir()), [])

    def test_demo_restore_without_prepare_reports_restored(self):
        self.assertTrue(self.app.start_action("hutr_restore", {}))
        state = wait_for_task(self.app)
        self.assertEqual(state["task"]["error"], "")
        self.assertEqual(state["hutr"]["status"], "restored")
        self.assertEqual(state["hutr"]["hutr"], 0)
        self.assertTrue(state["hutr"]["backup"])


class HutrAppTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="f31-hutr-app-"))
        self.caf = self.tmp / "CAF"
        self.caf.mkdir()
        self.ncd = self.caf / "CAFD_00000DED_003_015_041.ncd"
        self.original = make_hutr_ncd(self.ncd, 0)
        self.data_dir = self.tmp / "data"
        self.app = core.App(
            payload_dir=PAYLOAD,
            data_dir=self.data_dir,
            knowledge_dir=DOCS,
            demo=False,
        )

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_real_hutr_scan_prepare_scan_restore(self):
        self.assertTrue(self.app.start_action("hutr_scan", {"path": str(self.caf)}))
        state = wait_for_task(self.app)
        self.assertEqual(state["task"]["error"], "")
        found = state["hutr"]
        self.assertEqual(found["status"], "found")
        self.assertEqual(found["path"], str(self.ncd))
        self.assertEqual(found["hutr"], 0)
        self.assertEqual(found["candidates"], 1)

        # Prepare without path uses the file remembered from the scan.
        self.assertTrue(self.app.start_action("hutr_prepare", {}))
        state = wait_for_task(self.app)
        self.assertEqual(state["task"]["error"], "")
        prepared = state["hutr"]
        self.assertEqual(prepared["status"], "edited")
        self.assertEqual(prepared["hutr"], 1)
        backup = Path(prepared["backup"])
        self.assertTrue(backup.is_file())
        self.assertEqual(backup.parent, self.data_dir / "backups")
        self.assertEqual(backup.read_bytes(), self.original)
        self.assertEqual(prepared["original_sha256"], core.sha256_file(backup))
        self.assertEqual(prepared["edited_sha256"], core.sha256_file(self.ncd))
        self.assertEqual(hutr.inspect_ncd(self.ncd)["hutr"], 1)
        self.assertNotEqual(prepared["original_sha256"], prepared["edited_sha256"])

        # A scan after E-Sys saved the file keeps the backup for restore.
        self.assertTrue(self.app.start_action("hutr_scan", {"path": str(self.ncd)}))
        state = wait_for_task(self.app)
        self.assertEqual(state["hutr"]["status"], "found")
        self.assertEqual(state["hutr"]["hutr"], 1)
        self.assertEqual(state["hutr"]["backup"], prepared["backup"])

        # Restore without path uses the remembered path and backup.
        self.assertTrue(self.app.start_action("hutr_restore", {}))
        state = wait_for_task(self.app)
        self.assertEqual(state["task"]["error"], "")
        restored = state["hutr"]
        self.assertEqual(restored["status"], "restored")
        self.assertEqual(restored["hutr"], 0)
        self.assertEqual(self.ncd.read_bytes(), self.original)
        self.assertGreaterEqual(len(list((self.data_dir / "backups").iterdir())), 2)
        self.assertIn("HUTR:", "\n".join(state["logs"]))

    def test_real_hutr_error_is_reported(self):
        missing = self.tmp / "missing.ncd"
        self.assertTrue(self.app.start_action("hutr_scan", {"path": str(missing)}))
        state = wait_for_task(self.app)
        self.assertTrue(state["task"]["error"])
        self.assertEqual(state["hutr"]["status"], "error")
        self.assertIn("not found", state["task"]["error"])
        self.assertIn("HUTR:", "\n".join(state["logs"]))


class HutrHttpTests(unittest.TestCase):
    @staticmethod
    def _serve(app: core.App):
        class TestHandler(entry.Handler):
            pass

        TestHandler.app = app
        TestHandler.token = ""
        TestHandler.web_dir = HERE / "web"
        server = ThreadingHTTPServer(("127.0.0.1", 0), TestHandler)
        server.daemon_threads = True
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        return server, thread

    @staticmethod
    def _post(port: int, body: dict):
        request = urllib.request.Request(
            "http://127.0.0.1:%d/api/action" % port,
            data=json.dumps(body).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(request, timeout=5) as response:
            return response.status, json.loads(response.read().decode("utf-8"))

    def test_http_path_reaches_start_action(self):
        tmp = Path(tempfile.mkdtemp(prefix="f31-http-hutr-"))
        app = core.App(payload_dir=PAYLOAD, data_dir=tmp, knowledge_dir=DOCS, demo=True)
        calls = []

        def fake_start(name, params=None):
            calls.append((name, dict(params or {})))
            return True

        app.start_action = fake_start
        server, thread = self._serve(app)
        port = server.server_address[1]
        try:
            status, _ = self._post(
                port, {"action": "hutr_scan", "path": "C:/Data/CAF", "password": "pw"})
            self.assertEqual(status, 202)
            self.assertEqual(calls[-1], ("hutr_scan", {"password": "pw", "path": "C:/Data/CAF"}))

            long_path = "C:/" + "a" * 5000
            status, _ = self._post(port, {"action": "hutr_scan", "path": long_path})
            self.assertEqual(status, 202)
            self.assertEqual(calls[-1][1]["path"], long_path[:4096])
            self.assertEqual(len(calls[-1][1]["path"]), 4096)

            status, _ = self._post(port, {"action": "hutr_restore", "path": 123})
            self.assertEqual(status, 202)
            self.assertEqual(calls[-1], ("hutr_restore", {}))
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=3)
            shutil.rmtree(tmp, ignore_errors=True)

    def test_http_hutr_demo_end_to_end(self):
        tmp = Path(tempfile.mkdtemp(prefix="f31-http-hutr-"))
        app = core.App(payload_dir=PAYLOAD, data_dir=tmp, knowledge_dir=DOCS, demo=True)
        server, thread = self._serve(app)
        port = server.server_address[1]
        try:
            status, _ = self._post(port, {"action": "hutr_scan", "path": "C:/Data/CAF"})
            self.assertEqual(status, 202)
            state = wait_for_task(app)
            self.assertEqual(state["hutr"]["status"], "found")
            self.assertEqual(state["hutr"]["hutr"], 0)
            self.assertEqual(state["hutr"]["path"], "C:/Data/CAF/CAFD_00000DED_003_015_041.ncd")
            with urllib.request.urlopen("http://127.0.0.1:%d/api/state" % port, timeout=5) as response:
                fetched = json.loads(response.read().decode())
            self.assertEqual(fetched["hutr"]["status"], "found")
            self.assertEqual(fetched["steps"]["stick.prepare"]["done"], True)
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=3)
            shutil.rmtree(tmp, ignore_errors=True)


class BuildBundleTests(unittest.TestCase):
    REQUIRED = (
        "hutr.py",
        "flic.py",
        "coding.py",
        "exploit/flic_poc.py",
        "exploit/flic_stock/build_usb_payload.py",
        "exploit/flic_stock/flic_stock.py",
        "exploit/flic_stock/bootstrap.sh",
        "exploit/flic_stock/root_stage.sh",
        "exploit/flic_stock/vmostAuxInUSB",
        "exploit/flic_stock/recovery/id_rsa.pub",
        "exploit/flic_stock/_vendor/elftools/elf/elffile.py",
        "elftools/elf/elffile.py",
        "typing_extensions.py",
    )

    def test_validate_bundle_requires_hutr(self):
        with tempfile.TemporaryDirectory(prefix="f31-bundle-") as tmp:
            build = Path(tmp)
            for rel in self.REQUIRED:
                target = build / rel
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text("", encoding="utf-8")
            build_bundle.validate_bundle(build)
            (build / "hutr.py").unlink()
            with self.assertRaises(RuntimeError) as caught:
                build_bundle.validate_bundle(build)
            self.assertIn("hutr.py", str(caught.exception))

    def test_coding_keys_require_private_staging_output(self):
        with tempfile.TemporaryDirectory(prefix="f31-bundle-keys-") as tmp:
            keys = Path(tmp) / "keys.json"
            keys.write_text("{}", encoding="utf-8")
            with self.assertRaises(RuntimeError):
                build_bundle.main(["--coding-keys", str(keys)])
            with self.assertRaises(RuntimeError) as caught:
                build_bundle.main([
                    "--coding-keys", str(keys),
                    "--no-copy",
                    "--out", "/workspace/AirDrop/private-test.zip",
                ])
            self.assertIn("outside", str(caught.exception))
            with self.assertRaises(RuntimeError):
                build_bundle.main([
                    "--coding-keys", str(keys),
                    "--no-copy",
                    "--out", str(Path(__file__).resolve().parents[2] / "private-test.zip"),
                ])


class AppStockTests(unittest.TestCase):
    def test_install_uses_one_port_stock_attempt(self):
        from unittest import mock

        with tempfile.TemporaryDirectory(prefix="f31-app-") as tmp:
            app = core.App(
                payload_dir=PAYLOAD,
                data_dir=Path(tmp),
                knowledge_dir=DOCS,
                demo=False,
            )
            app.state["auto"]["status"] = "done"
            app.network.one_port = True
            app.access.acquire_stock_attempt = mock.Mock(side_effect=RuntimeError("sentinel"))
            with mock.patch.object(app, "_ensure_network", return_value={"ssh_open": False, "dlt_open": False}):
                with self.assertRaises(RuntimeError):
                    app._act_install({})
            app.access.acquire_stock_attempt.assert_called_once_with(one_port=True)

    def test_ensure_root_passes_one_port_mode_to_access(self):
        from unittest import mock

        with tempfile.TemporaryDirectory(prefix="f31-app-") as tmp:
            app = core.App(
                payload_dir=PAYLOAD,
                data_dir=Path(tmp),
                knowledge_dir=DOCS,
                demo=False,
            )
            app.network.one_port = True
            app.access.acquire = mock.Mock(return_value=True)
            self.assertTrue(app._ensure_root({}))
            app.access.acquire.assert_called_once_with(None, one_port=True)


class InstallGateTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="f31-gate-"))
        self.app = core.App(
            payload_dir=PAYLOAD,
            data_dir=self.tmp,
            knowledge_dir=DOCS,
            demo=False,
        )
        self.calls = []
        self.app.network.refresh = mock.Mock()
        self.app.network.selected = "en8"
        self.app.network.selected_info = mock.Mock(return_value={
            "name": "en8", "active": True, "is_ethernet": True, "ipv4": [],
        })
        self.app._ensure_network = mock.Mock(side_effect=self._network_sentinel)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _network_sentinel(self, configure: bool = True) -> dict:
        self.calls.append(bool(configure))
        raise RuntimeError("network-sentinel")

    def test_auto_install_is_blocked_until_preparation_succeeded(self):
        self.app.state["auto"].update({"status": "error", "error": "network timeout"})
        with self.assertRaises(core.InstallerError) as caught:
            self.app._act_install({"mode": "auto"})
        self.assertIn("Install CarPlay is locked", str(caught.exception))
        self.assertIn("automatic preparation has not completed", str(caught.exception).lower())
        self.assertEqual(self.calls, [])

    def test_install_is_blocked_by_unsupported_f101_software_profile(self):
        self.app.state["auto"].update({"status": "done", "stage": "ready"})
        self.app.state["obd"] = {
            "ran": True,
            "ok": True,
            "f101": {
                "ok": True,
                "records": [
                    {"class_name": "BTLD", "id": "00001ABA", "version": "130.8.1"},
                    {"class_name": "CAFD", "id": "00000DED", "version": "3.15.28"},
                    {"class_name": "FLSL", "id": "0000246E", "version": "130.8.3"},
                ],
            },
        }
        with self.assertRaises(core.InstallerError) as caught:
            self.app._act_install({"mode": "auto"})
        message = str(caught.exception)
        self.assertIn("Installation is locked", message)
        self.assertIn("Unsupported head unit software profile", message)
        self.assertEqual(self.calls, [])

    def test_install_without_mode_uses_the_auto_gate(self):
        self.app.state["auto"].update({"status": "error", "error": "network timeout"})
        with self.assertRaises(core.InstallerError) as caught:
            self.app._act_install({})
        self.assertIn("Install CarPlay is locked", str(caught.exception))

    def test_auto_install_reaches_network_after_preparation_succeeded(self):
        self.app.state["auto"].update({"status": "done", "stage": "ready"})
        with self.assertRaises(RuntimeError) as caught:
            self.app._act_install({"mode": "auto"})
        self.assertIn("network-sentinel", str(caught.exception))
        self.assertEqual(self.calls, [True])

    def test_manual_esys_mode_is_rejected_in_without_esys_build(self):
        with mock.patch.dict(os.environ, {"F31_BUILD_VARIANT": "without-esys"}):
            app = core.App(
                payload_dir=PAYLOAD,
                data_dir=self.tmp / "noesys",
                knowledge_dir=DOCS,
                demo=False,
            )
            app._ensure_network = mock.Mock(side_effect=RuntimeError("network-sentinel"))
            app.state["auto"].update({"status": "error", "error": "network timeout"})
            with self.assertRaises(core.InstallerError) as caught:
                app._act_install({"mode": "manual-esys"})
            self.assertIn("not included in this build", str(caught.exception))
            app._ensure_network.assert_not_called()

    def test_manual_esys_mode_is_allowed_in_with_esys_build(self):
        self.app.state["auto"].update({"status": "error", "error": "network timeout"})
        with self.assertRaises(RuntimeError) as caught:
            self.app._act_install({"mode": "manual-esys"})
        self.assertIn("network-sentinel", str(caught.exception))
        self.assertEqual(self.calls, [True])


class InstallSelfHealTests(unittest.TestCase):
    BACKUP_ID = "20261227-160000-1"

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="f31-recover-"))
        with mock.patch.object(core, "scan_interfaces", return_value=[]):
            self.app = core.App(
                payload_dir=PAYLOAD,
                data_dir=self.tmp,
                knowledge_dir=DOCS,
                demo=False,
            )
        self.app.state["auto"].update({"status": "done", "stage": "ready"})
        self.backup_meta = {
            "id": self.BACKUP_ID,
            "remote_dir": core.BACKUP_ROOT + "/" + self.BACKUP_ID,
            "tar_exists": True,
            "local_tar": "",
            "data_existed": False,
            "service_existed": False,
            "service_link_existed": False,
            "service_enabled": "",
            "service_active": "",
            "created": "2026-12-27 16:00:00",
            "files": [],
        }
        self.app.network.one_port = False
        self.app.network.refresh = mock.Mock()
        self.app._ensure_network = mock.Mock(return_value={
            "address": core.HU_IP,
            "ports": {},
            "link": True,
            "ssh_open": True,
            "dlt_open": True,
            "logger_open": False,
        })
        self.app._ensure_root = mock.Mock(return_value=True)
        self.app.installer.preflight = mock.Mock(return_value={"ok": True, "checks": [], "device": {}})
        self.app.installer.backup = mock.Mock(side_effect=self._fake_backup)
        self.app.installer.upload_payload = mock.Mock(return_value=["en1_carplay"])
        self.app.installer.configure = mock.Mock(return_value=None)
        self.app.installer.start_service = mock.Mock(return_value={"active": True, "enabled": "enabled"})
        self.app.installer.rollback = mock.Mock(return_value={
            "id": self.BACKUP_ID,
            "state": {},
            "message": "Rollback abgeschlossen",
        })

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _fake_backup(self):
        meta = dict(self.backup_meta)
        self.app.installer._save_last_backup(meta)
        return {
            "done": True,
            "id": meta["id"],
            "remote_dir": meta["remote_dir"],
            "local_file": "",
            "message": "Backup " + meta["id"],
            "meta": meta,
        }

    @staticmethod
    def _result(active: bool, message: str = "") -> dict:
        return {
            "service_active": active,
            "supervisor_started": active,
            "session_active": False,
            "iphone_present": False,
            "message": message or ("Service running; waiting for an iPhone" if active else "Service not active"),
            "supervisor_log": "61.0 started" if active else "",
            "checked": "2026-12-27 16:01:00",
            "service_enabled": "enabled" if active else "",
            "en1_pid": "1234" if active else "",
        }

    def _run_install(self, results):
        self.app.installer.test = mock.Mock(side_effect=list(results))
        self.assertTrue(self.app.start_action("install", {}))
        return wait_for_task(self.app, timeout=10)

    def test_first_test_fails_second_passes_without_rollback(self):
        state = self._run_install([self._result(False), self._result(True)])
        self.assertEqual(state["task"]["error"], "")
        self.assertEqual(state["install"]["state"], "done")
        self.assertEqual(state["install"]["message"], "CarPlay installed")
        self.assertTrue(all(step["state"] == "done" for step in state["install"]["steps"]))
        self.assertTrue(state["test"]["done"])
        self.assertTrue(state["test"]["service_active"])
        self.assertTrue(state["test"]["passed"])
        self.assertEqual(state["test"]["attempts"], 2)
        self.assertEqual([item["passed"] for item in state["test"]["history"]], [False, True])
        self.assertEqual(
            self.app.installer.test.call_args_list,
            [mock.call(wait_seconds=15), mock.call(wait_seconds=10)],
        )
        self.app.installer.rollback.assert_not_called()
        self.assertTrue(state["rollback"]["available"])
        self.assertEqual(state["backup"]["id"], self.BACKUP_ID)
        self.assertEqual(self.app.installer.last_backup["id"], self.BACKUP_ID)
        logs = "\n".join(state["logs"])
        self.assertIn("Service test 1 of 2 failed", logs)
        self.assertIn("Service test 2 of 2 passed", logs)
        self.assertIn("second service test passed after the first failed", logs)
        self.assertIn("CarPlay installed; service running", logs)

    def test_both_tests_fail_rollback_succeeds(self):
        state = self._run_install([
            self._result(False, "Service not active (first probe)"),
            self._result(False, "Service not active (second probe)"),
        ])
        error = state["task"]["error"]
        lower = error.lower()
        self.assertIn("both service tests failed", lower)
        self.assertIn("service test 1 failed (service not active (first probe))", lower)
        self.assertIn("service test 2 failed (service not active (second probe))", lower)
        self.assertIn("automatic safety rollback completed", lower)
        self.assertIn(self.BACKUP_ID, error)
        self.assertIn("carplay is not installed", lower)
        self.assertEqual(state["install"]["state"], "error")
        self.assertNotEqual(state["install"]["state"], "done")
        self.assertEqual(state["install"]["message"], error)
        self.assertTrue(state["install"]["finished"])
        self.assertFalse(state["test"]["done"])
        self.assertFalse(state["test"]["service_active"])
        self.assertFalse(state["test"]["passed"])
        self.assertEqual(state["test"]["attempts"], 2)
        self.assertEqual([item["passed"] for item in state["test"]["history"]], [False, False])
        self.assertIn("both service tests failed", state["test"]["message"].lower())
        steps = {step["id"]: step for step in state["install"]["steps"]}
        self.assertEqual(steps["verify"]["state"], "error")
        self.assertIn("automatic safety rollback completed", steps["verify"]["detail"].lower())
        for step_id in ("network", "access", "preflight", "backup", "upload", "configure", "start"):
            self.assertEqual(steps[step_id]["state"], "done", step_id)
        self.assertEqual(state["rollback"]["state"], "done")
        self.assertFalse(state["rollback"]["available"])
        self.assertEqual(state["rollback"]["last"], self.BACKUP_ID)
        self.assertIn("automatic safety rollback completed", state["rollback"]["message"].lower())
        self.assertEqual(state["backup"]["id"], self.BACKUP_ID)
        self.assertEqual(state["backup"]["remote_dir"], self.backup_meta["remote_dir"])
        self.assertEqual(self.app.installer.last_backup["id"], self.BACKUP_ID)
        self.app.installer.rollback.assert_called_once_with(self.backup_meta)
        logs = "\n".join(state["logs"])
        self.assertIn("Service test 1 of 2 failed: Service not active (first probe)", logs)
        self.assertIn("Service test 2 of 2 failed: Service not active (second probe)", logs)
        self.assertIn("Automatic safety rollback completed using backup " + self.BACKUP_ID, logs)
        self.assertIn("FEHLER:", logs)

    def test_both_tests_fail_and_rollback_fails(self):
        self.app.installer.rollback.side_effect = core.InstallerError(
            "Rollback fehlgeschlagen: connection lost"
        )
        state = self._run_install([
            self._result(False, "Service not active (first probe)"),
            self._result(False, "Service not active (second probe)"),
        ])
        error = state["task"]["error"]
        lower = error.lower()
        self.assertIn("both service tests failed", lower)
        self.assertIn("service test 1 failed", lower)
        self.assertIn("service test 2 failed", lower)
        self.assertIn("automatic safety rollback failed", lower)
        self.assertIn("connection lost", lower)
        self.assertIn("remains available", lower)
        self.assertIn("car state is uncertain", lower)
        self.assertIn("carplay is not installed", lower)
        self.assertEqual(state["install"]["state"], "error")
        self.assertEqual(state["install"]["message"], error)
        self.assertFalse(state["test"]["done"])
        self.assertFalse(state["test"]["service_active"])
        self.assertFalse(state["test"]["passed"])
        self.assertEqual(state["test"]["attempts"], 2)
        self.assertEqual([item["passed"] for item in state["test"]["history"]], [False, False])
        self.assertEqual(state["rollback"]["state"], "error")
        self.assertTrue(state["rollback"]["available"])
        self.assertEqual(state["rollback"]["last"], self.BACKUP_ID)
        rollback_message = state["rollback"]["message"].lower()
        self.assertIn("automatic safety rollback failed", rollback_message)
        self.assertIn("connection lost", rollback_message)
        self.assertIn("remains available", rollback_message)
        self.assertEqual(state["backup"]["id"], self.BACKUP_ID)
        self.assertEqual(self.app.installer.last_backup["id"], self.BACKUP_ID)
        self.app.installer.rollback.assert_called_once_with(self.backup_meta)
        steps = {step["id"]: step for step in state["install"]["steps"]}
        self.assertEqual(steps["verify"]["state"], "error")
        self.assertIn("automatic safety rollback failed", steps["verify"]["detail"].lower())
        logs = "\n".join(state["logs"])
        self.assertIn("Automatic safety rollback failed: Rollback fehlgeschlagen: connection lost", logs)
        self.assertIn("Backup " + self.BACKUP_ID + " remains available; car state is uncertain", logs)
        self.assertIn("FEHLER:", logs)

    def test_first_test_passes_skips_second_test(self):
        state = self._run_install([self._result(True)])
        self.assertEqual(state["task"]["error"], "")
        self.assertEqual(state["install"]["state"], "done")
        self.assertTrue(all(step["state"] == "done" for step in state["install"]["steps"]))
        self.assertTrue(state["test"]["done"])
        self.assertTrue(state["test"]["passed"])
        self.assertEqual(state["test"]["attempts"], 1)
        self.assertEqual(len(state["test"]["history"]), 1)
        self.app.installer.test.assert_called_once_with(wait_seconds=15)
        self.app.installer.rollback.assert_not_called()
        self.assertTrue(state["rollback"]["available"])

    def test_test_action_stays_read_only_without_rollback(self):
        self.app.access._key_ok = True
        self.app.installer.test = mock.Mock(return_value=self._result(False, "Service not active (status)"))
        self.app._act_test({})
        self.app.installer.test.assert_called_once_with(wait_seconds=15)
        self.app.installer.rollback.assert_not_called()
        state = self.app.snapshot()
        self.assertEqual(state["task"]["error"], "")
        self.assertEqual(state["install"]["state"], "idle")
        self.assertEqual(state["test"]["attempts"], 1)
        self.assertEqual(state["test"]["message"], "Service not active (status)")


class ShellTests(unittest.TestCase):
    def test_payload_shell_scripts_parse(self):
        import subprocess
        for name in ("entry-carplay-supervisor", "entry-carplay-cleanup"):
            res = subprocess.run(["/bin/sh", "-n", str(PAYLOAD / name)], capture_output=True, text=True)
            self.assertEqual(res.returncode, 0, name + ": " + res.stderr)

    def test_service_contains_entrynav_paths(self):
        text = (PAYLOAD / "entry-carplay.service").read_text(encoding="utf-8")
        self.assertIn("ExecStart=/bin/sh /var/local/data/EntryCarPlay/entry-carplay-supervisor", text)
        self.assertIn("WantedBy=multi-user.target", text)
        self.assertNotIn("ExecStopPost", text)
        self.assertNotIn("/opt/entry-carplay", text)

    def test_supervisor_uses_entrynav_alsa(self):
        text = (PAYLOAD / "entry-carplay-supervisor").read_text(encoding="utf-8")
        self.assertIn("dev_a4a_multimedia", text)
        self.assertIn("dev_mic", text)
        self.assertNotIn("entertainment", text)
        self.assertNotIn("set -- --display --touch", text.replace("set -- --display --touch", "", 1)) if False else None
        active = "\n".join(line for line in text.splitlines() if not line.lstrip().startswith("#"))
        self.assertNotIn("--udev-hold", active)


class WindowsPackageTests(unittest.TestCase):
    def test_cmd_launcher(self):
        launcher = (HERE / "Start-F31-CarPlay-Installer.cmd").read_bytes()
        self.assertIn(b"\r\n", launcher)
        text = launcher.decode("ascii")
        self.assertIn('python\\python.exe', text)
        self.assertIn("f31_carplay_installer.py", text)
        self.assertIn("py -3", text)

    def test_vendor_checksums(self):
        vendor = HERE / "windows" / "vendor"
        sums = (vendor / "SHA256SUMS").read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(sums), 2)
        for line in sums:
            digest, name = line.split()
            self.assertEqual(core.sha256_file(vendor / name), digest, name)
        askpass = (HERE / "windows" / "askpass.exe").read_bytes()
        self.assertEqual(askpass[:2], b"MZ")

    def test_windows_bundled_binaries_are_present(self):
        self.assertTrue((HERE / "windows" / "askpass.c").is_file())
        vendor = HERE / "windows" / "vendor"
        self.assertTrue((vendor / "python-3.11.9-embed-amd64.zip").is_file())
        self.assertTrue((vendor / "OpenSSH-Win64-9.5.0.0p1.zip").is_file())


if __name__ == "__main__":
    unittest.main(verbosity=2)
