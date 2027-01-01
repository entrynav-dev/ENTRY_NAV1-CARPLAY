#!/usr/bin/env python3
"""Backend tests for the HUTR=0 FLIC fallback (W5/W5b)."""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))

import core  # noqa: E402
import flic  # noqa: E402

PAYLOAD = HERE / "payload"
DOCS = ROOT / "docs"
# Test-only public key (generated for this test; its private half was discarded).
PUBKEY = (
    "ssh-rsa "
    "AAAAB3NzaC1yc2EAAAADAQABAAABAQDGyvtfIg13AezG/UGNBQ016oslZUucrlFcYaF3VwtA/"
    "yvegf0bkMxyQn5UAs1ScrMV109jHDtrOQX8V2qZyJRLijef2+WQVd4FqTHZUFTaZwiHo3xekfoFKcG"
    "79SpW+tU7AYfelCJImZUEyLIr4XVM9s2zvSyj071K8VKCpddLOrGXzOh/rag04RTj/E0sDLUV3VCMDGLb"
    "4v36vGYuWU4a19IjdEnSzuYAtWoV74Nk8RP+1cP17DPtycm6gs1LOqYHmog8lSEImrXmk77cvZD9RvcCE"
    "2jm/hq3NiU8MIBpHDZrpeORAiBfjU8xsgC9oKkty8NkHGnZ2rCTCnf+7o0R "
    "f31-flic-test"
)
NORMALIZED_PUBKEY = " ".join(PUBKEY.split()[:2])
PRIVATE_MARKER = "dummy-private-not-a-real-key"


def write_installer_key(data_dir: Path, pubkey: str = PUBKEY) -> None:
    ssh_dir = data_dir / "ssh"
    ssh_dir.mkdir(parents=True, exist_ok=True)
    (ssh_dir / "id_rsa").write_text(PRIVATE_MARKER + "\n", encoding="utf-8")
    (ssh_dir / "id_rsa.pub").write_text(pubkey + "\n", encoding="utf-8")


def make_app(data_dir: Path, demo: bool = False) -> core.App:
    return core.App(
        payload_dir=PAYLOAD,
        data_dir=data_dir,
        knowledge_dir=DOCS,
        demo=demo,
    )


def fake_builder_script(path: Path, fail: bool = False) -> Path:
    body = """#!/usr/bin/env python3
import argparse
import sys
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("--out", required=True)
parser.add_argument("--pubkey-file", required=True)
parser.add_argument("--filename", required=True)
parser.add_argument("--marker", default="")
args = parser.parse_args()
if %r:
    sys.stderr.write("simulated builder failure\\n")
    raise SystemExit(3)
key = Path(args.pubkey_file).read_text(encoding="utf-8").strip()
Path(args.out).write_bytes(
    b"REALFLIC:" + args.filename.encode() + b":" + args.marker.encode() + b":" + key.encode()
)
""" % bool(fail)
    path.write_text(body, encoding="utf-8")
    return path


class FlicContractTests(unittest.TestCase):
    def test_initial_state_and_action_contract(self):
        state = core.initial_state()["flic"]
        self.assertEqual(
            set(state),
            {"prepared", "path", "filename", "sha256", "size", "message", "error"},
        )
        self.assertFalse(state["prepared"])
        self.assertEqual(state["path"], "")
        self.assertEqual(state["filename"], "")
        self.assertEqual(state["sha256"], "")
        self.assertEqual(state["size"], 0)
        self.assertEqual(state["message"], "")
        self.assertEqual(state["error"], "")
        self.assertEqual(core.App.ACTION_LABELS["flic_prepare"], "Prepare FLIC USB file")

    def test_wait_message_contains_five_ordered_steps(self):
        message = flic.wait_message("/data/flic/p.mp4", "p.mp4")
        self.assertIn("no OBD2 reset was sent", message)
        rendered = flic.steps("p.mp4")
        self.assertEqual(len(rendered), 5)
        positions = [message.index("%d. %s" % (index + 1, step)) for index, step in enumerate(rendered)]
        self.assertEqual(positions, sorted(positions))
        self.assertIn("Directory/Folder or Music (NOT Videos)", message)
        self.assertIn("when it ends", message)
        self.assertIn("triggers the root stage", message)
        self.assertNotIn("g_uri_unescape_string", message)
        self.assertIn("shown as p", message)
        self.assertIn("at least 60 seconds", message)
        self.assertIn("play p again", message)
        self.assertIn("DUB-E100/AX88772B", message)
        # The error must stay within core._fail's 800-character task error limit.
        self.assertLess(len(message), 800)

    def test_steps_use_filename_and_stripped_display_title(self):
        rendered = flic.steps("F31.flx.mp4")
        self.assertIn("Copy F31.flx.mp4 to the root of a FAT32 USB stick", rendered[0])
        self.assertIn("entry shown as F31.flx", rendered[1])
        self.assertIn("play F31.flx again", rendered[2])
        self.assertEqual(flic.display_title("p.mp4"), "p")
        self.assertEqual(flic.display_title("no-extension"), "no-extension")


class FlicBuilderTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="f31-flic-builder-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)

    def test_mock_prepare_uses_pubkey_and_installer_data_dir(self):
        payload = flic.prepare(self.tmp, PUBKEY, builder=flic.MockFlicBuilder())
        expected = self.tmp / "flic" / "p.mp4"
        self.assertEqual(payload.path, expected.resolve())
        self.assertEqual(payload.filename, "p.mp4")
        self.assertTrue(payload.path.is_file())
        data = payload.path.read_bytes()
        self.assertIn(("public_key=" + PUBKEY).encode("utf-8"), data)
        self.assertEqual(payload.size, len(data))
        self.assertEqual(payload.sha256, hashlib.sha256(data).hexdigest())
        state = payload.state()
        self.assertTrue(state["prepared"])
        self.assertEqual(state["path"], str(expected.resolve()))
        self.assertEqual(state["filename"], "p.mp4")
        self.assertEqual(state["size"], len(data))
        self.assertEqual(state["sha256"], hashlib.sha256(data).hexdigest())
        self.assertEqual(state["error"], "")
        self.assertIn("mock builder", state["message"].lower())
        self.assertIn("placeholder", state["message"].lower())
        self.assertNotIn(PRIVATE_MARKER, json.dumps(state))

    def test_invalid_public_key_is_rejected_before_writing(self):
        with self.assertRaises(flic.FlicError):
            flic.prepare(self.tmp, "", builder=flic.MockFlicBuilder())
        with self.assertRaises(flic.FlicError):
            flic.prepare(self.tmp, "not-a-key", builder=flic.MockFlicBuilder())
        self.assertFalse((self.tmp / "flic").exists())

    def test_filename_is_sanitized(self):
        with self.assertRaises(flic.FlicError):
            flic.prepare(self.tmp, PUBKEY, builder=flic.MockFlicBuilder(), filename="../evil.mp4")
        payload = flic.prepare(self.tmp, PUBKEY, builder=flic.MockFlicBuilder(), filename="F31.mp4")
        self.assertEqual(payload.filename, "F31.mp4")
        self.assertTrue((self.tmp / "flic" / "F31.mp4").is_file())

    def test_command_builder_receives_pubkey_file_filename_and_extra_args(self):
        script = fake_builder_script(self.tmp / "fake_builder.py")
        builder = flic.CommandFlicBuilder(script, extra_args=["--marker", "known-layout"])
        payload = flic.prepare(self.tmp, PUBKEY, builder=builder)
        data = payload.path.read_bytes()
        self.assertTrue(data.startswith(b"REALFLIC:p.mp4:known-layout:"))
        self.assertIn(PUBKEY.encode("utf-8"), data)
        self.assertIn("FLIC file prepared (p.mp4)", payload.message)
        self.assertNotIn("placehold", payload.message.lower())
        self.assertTrue(payload.path.is_file())

    def test_command_builder_failure_is_clean_and_leaves_no_prepared_file(self):
        script = fake_builder_script(self.tmp / "failing_builder.py", fail=True)
        builder = flic.CommandFlicBuilder(script)
        with self.assertRaises(flic.FlicError) as ctx:
            flic.prepare(self.tmp, PUBKEY, builder=builder)
        self.assertIn("simulated builder failure", str(ctx.exception))
        flic_dir = self.tmp / "flic"
        self.assertFalse((flic_dir / "p.mp4").exists())
        self.assertEqual(list(flic_dir.glob(".p.mp4.*")), [])

    def test_missing_builder_is_reported(self):
        missing = self.tmp / "missing_builder.py"
        builder = flic.CommandFlicBuilder(missing)
        self.assertFalse(builder.available())
        with self.assertRaises(flic.FlicError) as ctx:
            flic.prepare(self.tmp, PUBKEY, builder=builder)
        self.assertIn("not available", str(ctx.exception))
        self.assertIn("missing_builder.py", str(ctx.exception))

    def test_default_builder_resolves_real_source_tree_builder(self):
        builder = flic.builder_from_environment({})
        self.assertIsInstance(builder, flic.CommandFlicBuilder)
        self.assertFalse(builder.is_mock)
        self.assertTrue(builder.available())
        self.assertEqual(
            builder.command.resolve(),
            (ROOT / "exploit" / "flic_stock" / "build_usb_payload.py").resolve(),
        )
        self.assertEqual(builder.extra_args, [])

    def test_env_override_selects_builder_and_extra_args(self):
        script = fake_builder_script(self.tmp / "fake_builder.py")
        builder = flic.builder_from_environment({
            "F31_FLIC_BUILDER": str(script),
            "F31_FLIC_BUILDER_ARGS": "--marker from-env",
        })
        self.assertIsInstance(builder, flic.CommandFlicBuilder)
        self.assertEqual(builder.command, script)
        self.assertEqual(builder.extra_args, ["--marker", "from-env"])
        payload = flic.prepare(self.tmp, PUBKEY, builder=builder)
        self.assertIn(b"REALFLIC:p.mp4:from-env:", payload.path.read_bytes())

    def test_missing_default_builder_errors_clearly_without_mock_fallback(self):
        missing = self.tmp / "missing_builder.py"
        with mock.patch.object(flic, "DEFAULT_BUILDER_CANDIDATES", (missing,)), \
                mock.patch.dict(os.environ, {"F31_FLIC_BUILDER": "", "F31_FLIC_BUILDER_ARGS": ""}):
            with self.assertRaises(flic.FlicError) as ctx:
                flic.builder_from_environment()
            self.assertIn("FLIC builder is not available", str(ctx.exception))
            self.assertIn(str(missing), str(ctx.exception))
            with self.assertRaises(flic.FlicError) as prepare_ctx:
                flic.prepare(self.tmp, PUBKEY)
            self.assertIn("FLIC builder is not available", str(prepare_ctx.exception))
        self.assertFalse((self.tmp / "flic").exists())

    def test_prepare_demo_does_not_run_external_builder(self):
        with mock.patch.dict(os.environ, {"F31_FLIC_BUILDER": str(self.tmp / "missing.py")}):
            payload = flic.prepare_demo(self.tmp)
        self.assertIn("Demo", payload.message)
        self.assertTrue((self.tmp / "flic" / "p.mp4").is_file())


class FlicAppTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="f31-flic-app-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)

    def _prepared_app(self) -> core.App:
        write_installer_key(self.tmp)
        app = make_app(self.tmp, demo=False)
        app._act_flic_prepare({})
        self.assertTrue(app.snapshot()["flic"]["prepared"])
        return app

    def test_action_prepares_file_with_installer_public_key(self):
        write_installer_key(self.tmp)
        app = make_app(self.tmp, demo=False)
        self.assertFalse(app.snapshot()["flic"]["prepared"])
        app._act_flic_prepare({})
        state = app.snapshot()["flic"]
        self.assertTrue(state["prepared"])
        self.assertEqual(state["filename"], "p.mp4")
        self.assertEqual(state["error"], "")
        path = Path(state["path"])
        self.assertEqual(path, self.tmp.resolve() / "flic" / "p.mp4")
        self.assertTrue(path.is_file())
        data = path.read_bytes()
        self.assertIn(NORMALIZED_PUBKEY.encode("utf-8"), data)
        self.assertNotIn(b"F31-CARPLAY-FLIC-PLACEHOLDER", data)
        self.assertEqual(state["size"], len(data))
        self.assertEqual(state["sha256"], hashlib.sha256(data).hexdigest())
        self.assertIn("exploit=w1-cmd", state["message"])
        self.assertIn("triggers the root stage", state["message"])
        self.assertIn("Not yet verified on real hardware", state["message"])
        self.assertNotIn(PRIVATE_MARKER, json.dumps(app.snapshot()))
        self.assertIn("FLIC file prepared", "\n".join(app.snapshot()["logs"]))

    def test_action_dispatch_runs_flic_prepare(self):
        write_installer_key(self.tmp)
        app = make_app(self.tmp, demo=False)
        self.assertTrue(app.start_action("flic_prepare", {}))
        deadline = time.time() + 10
        while time.time() < deadline:
            state = app.snapshot()
            if not state["task"]["running"]:
                break
            time.sleep(0.05)
        state = app.snapshot()
        self.assertFalse(state["task"]["running"])
        self.assertEqual(state["task"]["error"], "")
        self.assertEqual(state["task"]["name"], "flic_prepare")
        self.assertTrue(state["flic"]["prepared"])
        self.assertIn("exploit=w1-cmd", state["flic"]["message"])
        self.assertIn("FLIC file prepared", "\n".join(state["logs"]))

    def test_action_uses_env_selected_builder(self):
        write_installer_key(self.tmp)
        script = fake_builder_script(self.tmp / "fake_builder.py")
        app = make_app(self.tmp, demo=False)
        with mock.patch.dict(os.environ, {"F31_FLIC_BUILDER": str(script)}):
            app._act_flic_prepare({})
        state = app.snapshot()["flic"]
        self.assertTrue(state["prepared"])
        self.assertIn(b"REALFLIC:p.mp4:", Path(state["path"]).read_bytes())

    def test_action_builder_error_sets_flic_error_state(self):
        write_installer_key(self.tmp)
        app = make_app(self.tmp, demo=False)
        app.flic_builder = flic.CommandFlicBuilder(self.tmp / "missing_builder.py")
        with self.assertRaises(core.InstallerError) as ctx:
            app._act_flic_prepare({})
        self.assertIn("FLIC file could not be prepared", str(ctx.exception))
        state = app.snapshot()["flic"]
        self.assertFalse(state["prepared"])
        self.assertEqual(state["path"], "")
        self.assertIn("not available", state["error"])

    def test_demo_prepares_without_builder(self):
        with mock.patch.dict(os.environ, {"F31_FLIC_BUILDER": str(self.tmp / "missing.py")}):
            app = make_app(self.tmp, demo=True)
        state = app.snapshot()["flic"]
        self.assertTrue(state["prepared"])
        self.assertTrue(Path(state["path"]).is_file())
        self.assertIn("Demo", state["message"])
        app._act_flic_prepare({})
        self.assertTrue(app.snapshot()["flic"]["prepared"])

    def test_install_with_prepared_flic_no_ports_fails_fast_without_obd(self):
        app = self._prepared_app()
        app.network.one_port = False
        app.access.acquire_stock_attempt = mock.Mock(side_effect=AssertionError("stock attempt must not run"))
        app.access._try_obd_reset = mock.Mock(side_effect=AssertionError("OBD2 reset must not run"))
        with mock.patch.object(app, "_ensure_network", return_value={"ssh_open": False, "dlt_open": False}):
            with self.assertRaises(core.InstallerError) as ctx:
                app._act_install({})
        message = str(ctx.exception)
        self.assertIn("FLIC", message)
        self.assertIn("no OBD2 reset was sent", message)
        for index, step in enumerate(flic.steps("p.mp4"), 1):
            self.assertIn("%d. %s" % (index, step), message)
        self.assertIn("when it ends", message)
        self.assertIn("triggers the root stage", message)
        self.assertIn("NOT Videos", message)
        self.assertNotIn("g_uri_unescape_string", message)
        self.assertLess(len(message), 800)
        app.access.acquire_stock_attempt.assert_not_called()
        app.access._try_obd_reset.assert_not_called()
        self.assertTrue(app.snapshot()["flic"]["prepared"])

    def test_install_with_prepared_flic_no_ports_one_port_also_fails_fast(self):
        app = self._prepared_app()
        app.network.one_port = True
        app.access.acquire_stock_attempt = mock.Mock(side_effect=AssertionError("stock attempt must not run"))
        with mock.patch.object(app, "_ensure_network", return_value={"ssh_open": False, "dlt_open": False}):
            with self.assertRaises(core.InstallerError) as ctx:
                app._act_install({})
        self.assertIn("FLIC fallback", str(ctx.exception))
        app.access.acquire_stock_attempt.assert_not_called()

    def test_install_with_ssh_key_uses_normal_flow_despite_prepared_flic(self):
        app = self._prepared_app()
        app.network.one_port = False
        app.access.acquire_stock_attempt = mock.Mock(side_effect=AssertionError("stock attempt must not run"))
        app.access._try_obd_reset = mock.Mock(side_effect=AssertionError("OBD2 reset must not run"))

        def fake_try_key() -> bool:
            app.access._key_ok = True
            app.access.method = "ssh-key"
            app.access.message = "Root via SSH key"
            return True

        app.access._try_key = fake_try_key
        app.installer = mock.Mock()
        app.installer.preflight.return_value = {"ok": True, "checks": [], "device": {}}
        app.installer.backup.return_value = {
            "id": "b1", "remote_dir": "/backup/b1", "local_file": "", "message": "ok",
        }
        app.installer.upload_payload.return_value = ["a", "b", "c", "d"]
        app.installer.start_service.return_value = {"active": True}
        app.installer.test.return_value = {
            "service_active": True, "supervisor_started": True, "message": "running",
        }
        with mock.patch.object(app, "_ensure_network", return_value={"ssh_open": True, "dlt_open": False}):
            app._act_install({})
        state = app.snapshot()
        self.assertEqual(state["install"]["state"], "done")
        self.assertEqual(state["access"]["method"], "ssh-key")
        self.assertTrue(state["access"]["root"])
        self.assertEqual(state["install"]["steps"][1]["state"], "done")
        app.access.acquire_stock_attempt.assert_not_called()
        app.access._try_obd_reset.assert_not_called()
        app.installer.preflight.assert_called_once()
        app.installer.backup.assert_called_once()
        app.installer.upload_payload.assert_called_once()
        app.installer.start_service.assert_called_once()
        app.installer.test.assert_called_once()

    def test_install_with_dlt_only_keeps_hybrid_path(self):
        app = self._prepared_app()
        app.network.one_port = False
        app.access.acquire_stock_attempt = mock.Mock(side_effect=AssertionError("stock attempt must not run"))
        app.access.acquire = mock.Mock(return_value=True)
        app.access.method = "ssh-key"
        app.installer = mock.Mock()
        app.installer.preflight.return_value = {"ok": True, "checks": [], "device": {}}
        app.installer.backup.return_value = {
            "id": "b1", "remote_dir": "/backup/b1", "local_file": "", "message": "ok",
        }
        app.installer.upload_payload.return_value = ["a"]
        app.installer.start_service.return_value = {"active": True}
        app.installer.test.return_value = {"service_active": True, "message": "running"}
        with mock.patch.object(app, "_ensure_network", return_value={"ssh_open": False, "dlt_open": True}):
            app._act_install({})
        self.assertEqual(app.snapshot()["install"]["state"], "done")
        app.access.acquire.assert_called_once()
        app.access.acquire_stock_attempt.assert_not_called()


if __name__ == "__main__":
    unittest.main(verbosity=2)
