#!/usr/bin/env python3
"""FLIC fallback payload preparation for the HUTR=0 EntryNav 1.

The installer prepares one media file (default ``p.mp4``) carrying its own SSH
public key.  The owner copies the file to the root of a FAT32 USB stick and
plays it from the car's media browser.  The default W1 ``w1-cmd`` FLIC route
arms ``g_uri_unescape_string``; the trigger fires on the second play (EOS
auto-restart or manual replay).  The embedded bootstrap/root stage is meant
to install that public key and start sshd, after which the installer continues
with its existing key-based SSH flow.  This HUTR=0 chain is not yet verified
on real hardware.

Builder interface
-----------------
A FLIC payload builder is a small adapter around the exploit assets:

    class FlicBuilder:
        name: str
        is_mock: bool
        def available(self) -> bool: ...
        def build(self, public_key: str, out_path: Path, filename: str) -> str: ...

``build`` must write a complete payload to ``out_path`` and return a short
user-facing message.  On failure it raises FlicError.  ``prepare`` writes to a
private temp file, checks the result and atomically replaces the final file;
a failing builder never leaves a half-written prepared file behind.

Default builder
---------------
Normal mode always uses the real stock builder, resolved from the source tree
or the packaged installer:

    <repo>/exploit/flic_stock/build_usb_payload.py
    <bundle>/exploit/flic_stock/build_usb_payload.py

With no extra arguments its default ``auto`` route selects ``w1-cmd``:

    python3 build_usb_payload.py --out <out_path> \
        --pubkey-file <temp_pubkey_file> --filename p.mp4

``F31_FLIC_BUILDER`` overrides the builder path for tests and bench work.
``F31_FLIC_BUILDER_ARGS`` appends explicit bench arguments such as the
known-layout frame/plugin/libc bases; the normal owner flow needs no extra
arguments.  There is no normal-mode mock fallback: a missing builder or a
failed build is reported as an error.  ``MockFlicBuilder`` is used only by
demo mode and explicit tests.

The builder subprocess gets the installer directory and its ``vendor``
subfolder on ``PYTHONPATH`` so a packaged ``pyelftools`` can be imported from
the source tree or the unpacked installer ZIP.

The filename defaults to ``p.mp4`` because the stock media indexer looks for
the media extension; override with ``F31_FLIC_FILENAME`` only if the player
requirements change.  The payload is stored below ``<installer data dir>/flic/``.
"""

from __future__ import annotations

import hashlib
import os
import shlex
import subprocess
import sys
import tempfile
from abc import ABC, abstractmethod
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Mapping, Optional

DEFAULT_FILENAME = "p.mp4"
FLIC_DIRNAME = "flic"
BUILDER_ENV = "F31_FLIC_BUILDER"
BUILDER_ARGS_ENV = "F31_FLIC_BUILDER_ARGS"
FILENAME_ENV = "F31_FLIC_FILENAME"
BUILD_TIMEOUT = 180.0

APP_DIR = Path(__file__).resolve().parent
BUNDLE_BUILDER = APP_DIR / "exploit" / "flic_stock" / "build_usb_payload.py"
SOURCE_BUILDER = APP_DIR.parent / "exploit" / "flic_stock" / "build_usb_payload.py"
FLAT_BUNDLE_BUILDER = APP_DIR / "flic_stock" / "build_usb_payload.py"
DEFAULT_BUILDER_CANDIDATES = (
    BUNDLE_BUILDER,
    SOURCE_BUILDER,
    FLAT_BUNDLE_BUILDER,
)

# Only used for the demo placeholder and for the mock builder's output.  No
# private key material is ever created or written by this module.
DEMO_PUBLIC_KEY = (
    "[SSH-PUBLIC-KEY-REDACTED] "
    "f31-carplay-demo"
)

FLIC_STEPS = (
    "Copy {filename} to the root of a FAT32 USB stick and keep it the only media file on the stick.",
    "In the car press MEDIA, select the USB source, open Directory/Folder or Music (NOT Videos), "
    "and select the entry shown as {title}. The media browser strips the extension: {filename} "
    "is listed without {suffix_text}. If playback starts by itself, let it run.",
    "Keep the stick inserted and the unit powered for at least 60 seconds. The file may restart "
    "when it ends; if it stops, play {title} again. This second play is what triggers the root stage.",
    "After the wait, remove the stick and connect the DUB-E100/AX88772B adapter and Ethernet cable.",
    "Connect the laptop and click Install CarPlay.",
)

PUBLIC_KEY_PREFIXES = (
    "ssh-rsa ",
    "ssh-ed25519 ",
    "ecdsa-sha2-nistp256 ",
    "ecdsa-sha2-nistp384 ",
    "ecdsa-sha2-nistp521 ",
)


class FlicError(Exception):
    """Expected FLIC preparation error with a message for the UI."""


def clean(value: Any, limit: int = 800) -> str:
    text = str(value).replace("\r", " ").replace("\n", " ")
    return "".join(ch if 32 <= ord(ch) < 127 else "?" for ch in text)[:limit]


def empty_state() -> Dict[str, Any]:
    """Initial/error state of the FLIC panel (contract in the completion plan)."""
    return {
        "prepared": False,
        "path": "",
        "filename": "",
        "sha256": "",
        "size": 0,
        "message": "",
        "error": "",
    }


def error_state(message: str) -> Dict[str, Any]:
    state = empty_state()
    state["error"] = clean(message)
    return state


def display_title(filename: str) -> str:
    """Return the media-browser title (filename without its last extension)."""
    value = str(filename or "")
    dot = value.rfind(".")
    return value[:dot] if dot > 0 else value


def steps(filename: str = DEFAULT_FILENAME) -> List[str]:
    name = validate_filename(filename or DEFAULT_FILENAME)
    title = display_title(name)
    suffix = Path(name).suffix
    suffix_text = ("the visible %s suffix" % suffix) if suffix else "a visible file extension"
    return [step.format(filename=name, title=title, suffix_text=suffix_text) for step in FLIC_STEPS]


def steps_text(filename: str = DEFAULT_FILENAME) -> str:
    return "\n".join("%d. %s" % (index + 1, step) for index, step in enumerate(steps(filename)))


def wait_message(path: str = "", filename: str = "") -> str:
    head = (
        "FLIC fallback: no SSH (22) or DLT (3490) is open yet and no OBD2 reset was sent."
    )
    name = filename or (Path(path).name if path else DEFAULT_FILENAME)
    return head + "\n" + steps_text(name)


def validate_public_key(public_key: str) -> str:
    key = (public_key or "").strip()
    if not key:
        raise FlicError(
            "the installer SSH public key is empty; create the installer key before preparing the FLIC file"
        )
    if "\n" in key or "\r" in key:
        raise FlicError("the installer SSH public key must be a single line")
    if not key.startswith(PUBLIC_KEY_PREFIXES):
        raise FlicError("the installer SSH public key is not an OpenSSH public key")
    if len(key.split()) < 2:
        raise FlicError("the installer SSH public key is malformed")
    return key


def validate_filename(filename: str) -> str:
    name = (filename or "").strip()
    if not name or name in (".", ".."):
        raise FlicError("invalid FLIC filename")
    if "/" in name or "\\" in name or "\x00" in name:
        raise FlicError("the FLIC filename must not contain a path")
    return name


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _builder_env() -> Dict[str, str]:
    env = os.environ.copy()
    paths = [str(APP_DIR), str(APP_DIR / "vendor")]
    existing = env.get("PYTHONPATH", "")
    if existing:
        paths.append(existing)
    env["PYTHONPATH"] = os.pathsep.join(paths)
    return env


@dataclass
class PreparedPayload:
    path: Path
    filename: str
    sha256: str
    size: int
    message: str

    def state(self) -> Dict[str, Any]:
        return {
            "prepared": True,
            "path": str(self.path),
            "filename": self.filename,
            "sha256": self.sha256,
            "size": self.size,
            "message": self.message,
            "error": "",
        }


class FlicBuilder(ABC):
    """Stable adapter boundary between the installer and a FLIC exploit builder."""

    name = "builder"
    is_mock = False

    def available(self) -> bool:
        return True

    @abstractmethod
    def build(self, public_key: str, out_path: Path, filename: str) -> str:
        """Write the FLIC payload to out_path; return a short message."""


class MockFlicBuilder(FlicBuilder):
    """Labelled placeholder used only by demo mode and explicit tests."""

    name = "mock"
    is_mock = True

    def __init__(self, demo: bool = False) -> None:
        self.demo = bool(demo)

    def build(self, public_key: str, out_path: Path, filename: str) -> str:
        content = (
            "F31-CARPLAY-FLIC-PLACEHOLDER\n"
            "format=placeholder-not-an-exploit\n"
            "filename=%s\n"
            "public_key=%s\n"
            "note=This file does not execute on a head unit.\n"
        ) % (filename, public_key)
        try:
            out_path.write_text(content, encoding="utf-8")
        except OSError as exc:
            raise FlicError("cannot write the placeholder FLIC file: %s" % clean(exc))
        if self.demo:
            return "Demo FLIC placeholder prepared; no FLIC builder was run."
        return (
            "Mock builder placeholder (testing only); this FLIC file will not run on the car."
        )


class CommandFlicBuilder(FlicBuilder):
    """Adapter for the real stock builder CLI.

    The builder script (``exploit/flic_stock/build_usb_payload.py``) receives
    the installer's public key as a temporary file and writes the payload to
    the temp output path.  Without extra arguments its default ``auto`` route
    selects W1 ``w1-cmd``.  Extra arguments can be supplied through
    ``F31_FLIC_BUILDER_ARGS`` for explicitly-marked bench routes such as
    known-layout (measured frame/plugin/libc bases).
    """

    name = "command"
    is_mock = False

    def __init__(self, command: Path, extra_args: Optional[List[str]] = None, timeout: float = BUILD_TIMEOUT) -> None:
        self.command = Path(command)
        self.extra_args = list(extra_args or [])
        self.timeout = float(timeout)

    def available(self) -> bool:
        return self.command.is_file()

    def build(self, public_key: str, out_path: Path, filename: str) -> str:
        if not self.command.is_file():
            raise FlicError("FLIC builder not found: %s" % self.command)
        pub_fd, pub_name = tempfile.mkstemp(prefix=".pubkey-", suffix=".pub", dir=str(out_path.parent))
        try:
            with os.fdopen(pub_fd, "w", encoding="utf-8") as handle:
                handle.write(public_key + "\n")
            if self.command.suffix == ".py":
                if getattr(sys, "frozen", False):
                    argv = [sys.executable, "--internal-script", str(self.command)]
                else:
                    argv = [sys.executable, str(self.command)]
            else:
                argv = [str(self.command)]
            argv += [
                "--out", str(out_path),
                "--pubkey-file", pub_name,
                "--filename", filename,
            ] + self.extra_args
            kwargs: Dict[str, Any] = {
                "stdout": subprocess.PIPE,
                "stderr": subprocess.PIPE,
                "text": True,
                "timeout": self.timeout,
                "env": _builder_env(),
            }
            if os.name == "nt":
                kwargs["creationflags"] = getattr(subprocess, "CREATE_NO_WINDOW", 0)
            try:
                result = subprocess.run(argv, **kwargs)
            except subprocess.TimeoutExpired:
                raise FlicError(
                    "FLIC builder timed out after %d s" % int(self.timeout)
                )
            except OSError as exc:
                raise FlicError("FLIC builder could not be started: %s" % clean(exc))
            if result.returncode != 0:
                detail = clean((result.stderr or result.stdout or "").strip(), 1200)
                if not detail:
                    detail = "exit code %d" % result.returncode
                raise FlicError("FLIC builder failed: %s" % detail)
            if not out_path.is_file():
                raise FlicError("FLIC builder exited successfully but wrote no output file")
            try:
                if out_path.stat().st_size <= 0:
                    raise FlicError("FLIC builder wrote an empty output file")
            except OSError as exc:
                raise FlicError("FLIC builder output is not readable: %s" % clean(exc))
            mode = ""
            for line in (result.stdout or "").splitlines():
                for token in line.split():
                    if token.startswith("exploit="):
                        mode = token.split("=", 1)[1]
                        break
                if mode:
                    break
            mode_text = ", exploit=%s" % clean(mode, 40) if mode else ""
            title = display_title(filename)
            return (
                "FLIC file prepared (%s%s). Play it once from the car's media browser. "
                "The file may restart when it ends; if it stops, play %s again. This second "
                "play is what triggers the root stage, which is meant to install the installer's "
                "SSH key and start sshd. After the wait, remove the stick, connect the "
                "DUB-E100/AX88772B adapter and Ethernet cable, then click Install CarPlay. "
                "Not yet verified on real hardware."
            ) % (filename, mode_text, title)
        finally:
            try:
                os.unlink(pub_name)
            except OSError:
                pass


def default_builder_path() -> Path:
    """Return the first existing real builder in source or bundle layout."""
    for candidate in DEFAULT_BUILDER_CANDIDATES:
        if candidate.is_file():
            return candidate
    searched = ", ".join(str(candidate) for candidate in DEFAULT_BUILDER_CANDIDATES)
    raise FlicError(
        "FLIC builder is not available; searched: %s. Unpack the installer with its "
        "FLIC assets or set %s." % (searched, BUILDER_ENV)
    )


def builder_from_environment(env: Optional[Mapping[str, str]] = None) -> FlicBuilder:
    """Resolve the real FLIC builder; ``F31_FLIC_BUILDER`` only overrides the path.

    Normal mode uses the builder's default ``auto`` / W1 ``w1-cmd`` route.
    ``F31_FLIC_BUILDER_ARGS`` is only for explicit bench arguments.  There is
    no mock fallback here; the demo calls ``MockFlicBuilder`` directly.
    """
    source = os.environ if env is None else env
    command = (source.get(BUILDER_ENV) or "").strip()
    try:
        extra = shlex.split(source.get(BUILDER_ARGS_ENV) or "")
    except ValueError as exc:
        raise FlicError("invalid %s: %s" % (BUILDER_ARGS_ENV, clean(exc)))
    if command:
        return CommandFlicBuilder(Path(command).expanduser(), extra)
    return CommandFlicBuilder(default_builder_path(), extra)


def _builder_message(builder: FlicBuilder, message: str) -> str:
    message = (message or "").strip()
    if message:
        return clean(message, 600)
    if getattr(builder, "is_mock", False):
        return "Mock builder placeholder (testing only); this FLIC file will not run on the car."
    return "FLIC payload prepared."


def prepare(
    data_dir: Path,
    public_key: str,
    builder: Optional[FlicBuilder] = None,
    filename: Optional[str] = None,
) -> PreparedPayload:
    """Build the FLIC payload under <data_dir>/flic and return its state data."""
    key = validate_public_key(public_key)
    name = validate_filename(filename or os.environ.get(FILENAME_ENV) or DEFAULT_FILENAME)
    chosen = builder or builder_from_environment()
    if not chosen.available():
        location = getattr(chosen, "command", getattr(chosen, "name", "builder"))
        raise FlicError(
            "FLIC builder is not available: %s. Unpack the installer with its FLIC assets "
            "or set %s." % (location, BUILDER_ENV)
        )
    try:
        directory = Path(data_dir).expanduser() / FLIC_DIRNAME
        directory.mkdir(parents=True, exist_ok=True)
        final = Path(os.path.abspath(str(directory / name)))
    except OSError as exc:
        raise FlicError("cannot create the FLIC data folder: %s" % clean(exc))
    suffix = Path(name).suffix or ".mp4"
    try:
        fd, tmp_name = tempfile.mkstemp(prefix="." + name + ".", suffix=suffix, dir=str(final.parent))
        os.close(fd)
    except OSError as exc:
        raise FlicError("cannot create a temporary FLIC file: %s" % clean(exc))
    tmp = Path(tmp_name)
    try:
        message = chosen.build(key, tmp, name)
        if not tmp.is_file():
            raise FlicError("FLIC builder did not create the output file")
        size = tmp.stat().st_size
        if size <= 0:
            raise FlicError("FLIC builder created an empty output file")
        digest = _sha256_file(tmp)
        try:
            os.chmod(tmp, 0o644)
        except OSError:
            pass
        os.replace(tmp, final)
        return PreparedPayload(
            path=final,
            filename=name,
            sha256=digest,
            size=size,
            message=_builder_message(chosen, message),
        )
    except FlicError:
        try:
            tmp.unlink()
        except OSError:
            pass
        raise
    except OSError as exc:
        try:
            tmp.unlink()
        except OSError:
            pass
        raise FlicError("FLIC payload could not be stored: %s" % clean(exc))
    except Exception as exc:
        try:
            tmp.unlink()
        except OSError:
            pass
        raise FlicError("FLIC builder failed: %s" % clean(exc))


def prepare_demo(data_dir: Path, filename: Optional[str] = None) -> PreparedPayload:
    """Create a visible prepared state for demo mode; the real builder never runs."""
    return prepare(
        data_dir,
        DEMO_PUBLIC_KEY,
        builder=MockFlicBuilder(demo=True),
        filename=filename,
    )
