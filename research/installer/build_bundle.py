#!/usr/bin/env python3
"""Baut F31-CarPlay-Installer.zip inklusive Wissensbasis.

Der ZIP-Inhalt:
  F31-CarPlay-Installer/
    f31_carplay_installer.py, core.py, coding.py, dlt.py, obd.py, flic.py, hutr.py, web/, payload/
    exploit/flic_poc.py, exploit/flic_stock/ (Builder-Skripte, bootstrap.sh,
    root_stage.sh, vmostAuxInUSB, recovery/id_rsa.pub, _vendor/)
    elftools/, typing_extensions.py (gebundelte Python-Module, Bundle-Wurzel)
    LICENSE-pyelftools.txt, LICENSE-typing_extensions.txt, VENDORED-MODULES.md
    wissen/ (alle docs/*.md, Projekt-README, AGENTS.md, ALLES-2026-12-23)
    README.md, LIZENZEN.md, LICENSE-GPL-3.0.txt
    Start-F31-CarPlay-Installer.command/.sh
    windows/, python/ (nur ZIP)

Nicht enthalten: Tests, Evidence, __pycache__/*.pyc und der private
Recovery-Key exploit/flic_stock/recovery/id_rsa (nur die oeffentliche
id_rsa.pub wird mitgeliefert).

Auch nicht enthalten: die privaten Coding-Keys. Fuer den EXE-Build kann ein
Key-File explizit mit --coding-keys PFAD beigelegt werden; das Quell-ZIP wird
ohne diesen Schalter gebaut.

Aufruf: python3 installer/build_bundle.py [--out PFAD]
"""
from __future__ import annotations

import argparse
import hashlib
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path
from typing import Iterable

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
DEFAULT_OUT = Path("/workspace/AirDrop/EntryNav1-CarPlay-Installer.zip")
TOP = "EntryNav1-CarPlay-Installer"
WINDOWS_VENDOR = HERE / "windows" / "vendor"
PYTHON_EMBED_ZIP = WINDOWS_VENDOR / "python-3.11.9-embed-amd64.zip"
OPENSSH_ZIP = WINDOWS_VENDOR / "OpenSSH-Win64-9.5.0.0p1.zip"
FLIC_SRC = REPO / "exploit" / "flic_stock"
FLIC_VENDOR = FLIC_SRC / "_vendor"
FLIC_MAIN = (REPO / "extract" / "afs_root" / "1410191851" / "app_fs" /
             "media" / "bin" / "vmostAuxInUSB")
IGNORE_PYCACHE = shutil.ignore_patterns("__pycache__", "*.pyc")


def verify_vendor_zip(path: Path, sums: Path) -> None:
    expected = ""
    if sums.is_file():
        for line in sums.read_text(encoding="utf-8").splitlines():
            parts = line.split()
            if len(parts) == 2 and parts[1] == path.name:
                expected = parts[0]
                break
    if not expected:
        raise RuntimeError("keine SHA-256 fuer " + path.name)
    actual = sha256(path)
    if actual != expected:
        raise RuntimeError("SHA-256 weicht ab: %s (%s != %s)" % (path.name, actual, expected))


def extract_python(build: Path) -> None:
    verify_vendor_zip(PYTHON_EMBED_ZIP, WINDOWS_VENDOR / "SHA256SUMS")
    target = build / "python"
    target.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(PYTHON_EMBED_ZIP) as zf:
        zf.extractall(target)
    # Die embeddable Verteilung bringt eine ._pth mit, die das Skript-
    # verzeichnis nicht enthaelt. Der Installer liegt eine Ebene ueber python/.
    (target / "python311._pth").write_text("python311.zip\n.\n..\n", encoding="ascii")


def extract_openssh(build: Path) -> None:
    verify_vendor_zip(OPENSSH_ZIP, WINDOWS_VENDOR / "SHA256SUMS")
    target = build / "windows" / "openssh"
    target.mkdir(parents=True, exist_ok=True)
    wanted = {
        "OpenSSH-Win64/ssh.exe": "ssh.exe",
        "OpenSSH-Win64/ssh-keygen.exe": "ssh-keygen.exe",
        "OpenSSH-Win64/libcrypto.dll": "libcrypto.dll",
        "OpenSSH-Win64/LICENSE.txt": "LICENSE.txt",
        "OpenSSH-Win64/NOTICE.txt": "NOTICE.txt",
    }
    with zipfile.ZipFile(OPENSSH_ZIP) as zf:
        for src, dst in wanted.items():
            with zf.open(src) as source, (target / dst).open("wb") as output:
                shutil.copyfileobj(source, output)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def copy(src: Path, dst: Path, mode: int | None = None) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)
    if mode is not None:
        dst.chmod(mode)


def copy_flic_assets(build: Path) -> None:
    """Copy the FLIC runtime assets; only the public recovery key is included."""
    if not FLIC_MAIN.is_file():
        raise RuntimeError("FLIC target ELF missing: %s" % FLIC_MAIN)
    flic_dir = build / "exploit" / "flic_stock"
    copy(REPO / "exploit" / "flic_poc.py", build / "exploit" / "flic_poc.py", 0o755)
    for name in ("build_usb_payload.py", "flic_stock.py", "bootstrap.sh", "root_stage.sh"):
        copy(FLIC_SRC / name, flic_dir / name, 0o755)
    # W1 payload generation reads the target ELF for fixed addresses/symbols.
    copy(FLIC_MAIN, flic_dir / "vmostAuxInUSB", 0o755)
    # Public fallback key only; exploit/flic_stock/recovery/id_rsa is never read.
    copy(FLIC_SRC / "recovery" / "id_rsa.pub", flic_dir / "recovery" / "id_rsa.pub", 0o644)


def copy_vendored_python(build: Path) -> None:
    """Place pyelftools/typing_extensions where the embeddable Python finds them.

    The Windows embeddable ._pth puts the bundle root on sys.path and ignores
    PYTHONPATH; flic_stock.py also inserts the bundle root explicitly.  A full
    copy under exploit/flic_stock/_vendor is kept as a second fallback.
    """
    if not (FLIC_VENDOR / "elftools").is_dir() or not (FLIC_VENDOR / "typing_extensions.py").is_file():
        raise RuntimeError("vendored Python modules missing under %s" % FLIC_VENDOR)
    shutil.copytree(FLIC_VENDOR / "elftools", build / "elftools", ignore=IGNORE_PYCACHE)
    copy(FLIC_VENDOR / "typing_extensions.py", build / "typing_extensions.py")
    for name in ("LICENSE-pyelftools.txt", "LICENSE-typing_extensions.txt"):
        copy(FLIC_VENDOR / name, build / name)
    if (FLIC_VENDOR / "VENDOR-README.md").is_file():
        copy(FLIC_VENDOR / "VENDOR-README.md", build / "VENDORED-MODULES.md")
    shutil.copytree(
        FLIC_VENDOR,
        build / "exploit" / "flic_stock" / "_vendor",
        ignore=IGNORE_PYCACHE,
    )


def validate_bundle(build: Path) -> None:
    """Fail loudly if required FLIC assets are missing or forbidden files slipped in."""
    required = (
        "flic.py",
        "hutr.py",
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
    missing = [rel for rel in required if not (build / rel).is_file()]
    if missing:
        raise RuntimeError("bundle missing required files: " + ", ".join(missing))
    for path in build.rglob("*"):
        if not path.is_file():
            continue
        rel = path.relative_to(build).as_posix()
        if path.suffix == ".pyc" or "__pycache__" in path.parts:
            raise RuntimeError("bytecode must not be packaged: " + rel)
        if path.name == "id_rsa":
            raise RuntimeError("private recovery key must not be packaged: " + rel)
        if "/evidence/" in "/" + rel or "/tests/" in "/" + rel:
            raise RuntimeError("tests/evidence must not be packaged: " + rel)


def collect_files(build: Path) -> Iterable[Path]:
    for path in sorted(build.rglob("*")):
        if path.is_file():
            yield path


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=None)
    parser.add_argument(
        "--coding-keys",
        type=Path,
        default=None,
        help="privates Coding-Key-File nur fuer den EXE-Build beilegen (nicht veroeffentlichen)",
    )
    parser.add_argument(
        "--variant",
        choices=("with-esys", "without-esys"),
        default="with-esys",
        help="Build-Variante: mit optionalem E-SYS-Pfad oder automatischer Pfad ohne E-SYS",
    )
    parser.add_argument("--no-copy", action="store_true", help="nicht nach /workspace/AirDrop kopieren")
    args = parser.parse_args(argv)
    out = args.out if args.out is not None else DEFAULT_OUT
    if args.coding_keys is not None:
        if not args.no_copy:
            raise RuntimeError(
                "--coding-keys requires --no-copy and an explicit private --out outside the "
                "repository and outside /workspace/AirDrop"
            )
        if args.out is None:
            raise RuntimeError("--coding-keys requires an explicit --out path")
        for forbidden in (DEFAULT_OUT.parent.resolve(), REPO.resolve()):
            try:
                out.resolve().relative_to(forbidden)
            except ValueError:
                continue
            raise RuntimeError(
                "--coding-keys output must be outside both the repository and /workspace/AirDrop"
            )
    with tempfile.TemporaryDirectory(prefix="f31-bundle-") as tmp:
        build = Path(tmp) / TOP
        build.mkdir(parents=True)
        copy(HERE / "f31_carplay_installer.py", build / "f31_carplay_installer.py", 0o755)
        copy(HERE / "core.py", build / "core.py")
        copy(HERE / "dlt.py", build / "dlt.py")
        copy(HERE / "obd.py", build / "obd.py")
        copy(HERE / "flic.py", build / "flic.py")
        copy(HERE / "hutr.py", build / "hutr.py")
        copy(HERE / "coding.py", build / "coding.py")
        (build / "variant.txt").write_text(args.variant + "\n", encoding="ascii")
        if args.coding_keys is not None:
            key_file = args.coding_keys.expanduser().resolve()
            if not key_file.is_file():
                raise RuntimeError("Coding-Key-File nicht gefunden: %s" % key_file)
            copy(key_file, build / "coding_keys.json", 0o600)
            print("Coding-Keys fuer den EXE-Build beigelegt: %s" % key_file)
        shutil.copytree(HERE / "web", build / "web", ignore=IGNORE_PYCACHE)
        shutil.copytree(HERE / "payload", build / "payload", ignore=IGNORE_PYCACHE)
        # FLIC-Fallback: Builder-Skripte, Ziel-ELF und oeffentlicher Key.
        copy_flic_assets(build)
        # pyelftools/typing_extensions an der Bundle-Wurzel (Windows-._pth).
        copy_vendored_python(build)
        for name in (
            "Start-EntryNav1-CarPlay-Installer.command",
            "Start-EntryNav1-CarPlay-Installer.sh",
            "Start-F31-CarPlay-Installer.command",
            "Start-F31-CarPlay-Installer.sh",
        ):
            copy(HERE / name, build / name, 0o755)
        for name in ("Start-EntryNav1-CarPlay-Installer.cmd", "Start-F31-CarPlay-Installer.cmd"):
            copy(HERE / name, build / name)
        copy(HERE / "README.md", build / "README.md")
        # Windows: portable Python-Laufzeit, OpenSSH-Client und Askpass-Helfer.
        extract_python(build)
        extract_openssh(build)
        copy(HERE / "windows" / "askpass.exe", build / "windows" / "askpass.exe", 0o755)
        copy(HERE / "windows" / "askpass.c", build / "windows" / "askpass.c")
        (build / "windows" / "README.txt").write_text(
            "Windows-Komponenten des EntryNav 1 CarPlay Installers\n"
            "==============================================\n\n"
            "- openssh/: Win32-OpenSSH 9.5p1 (ssh.exe, ssh-keygen.exe, libcrypto.dll),\n"
            "  Lizenz in openssh/LICENSE.txt und openssh/NOTICE.txt.\n"
            "- askpass.exe: projektlokaler SSH_ASKPASS-Helfer, Quelle in askpass.c.\n"
            "- Die portable Python-Laufzeit liegt eine Ebene hoeher in ../python/.\n",
            encoding="utf-8",
        )
        (build / "windows" / "SOURCE.txt").write_text(
            "Python 3.11.9 embeddable (PSF License)\n"
            "OpenSSH for Windows 9.5p1 (BSD License)\n"
            "askpass.exe: project-local helper, source in askpass.c\n",
            encoding="utf-8",
        )
        # Wissensbasis: alle Markdown-Dokumente aus docs/ plus Projekt-README,
        # AGENTS.md und die alte Gesamtsammlung.
        wissen = build / "wissen"
        wissen.mkdir()
        docs = sorted((REPO / "docs").glob("*.md"))
        for path in docs:
            copy(path, wissen / path.name)
        copy(REPO / "README.md", wissen / "README.md")
        copy(REPO / "AGENTS.md", wissen / "AGENTS.md")
        if (REPO / "knowledge" / "ALLES-2026-12-23.md").is_file():
            copy(REPO / "knowledge" / "ALLES-2026-12-23.md", wissen / "ALLES-2026-12-23.md")
        copy(REPO / "references" / "upstream-entry-carplay" / "LICENSE-GPL-3.0.txt", build / "LICENSE-GPL-3.0.txt")
        (build / "LIZENZEN.md").write_text(
            "# Lizenzen und Herkunft\n\n"
            "Die EntryNav1-HAL (`en1_carplay`), der Supervisor und das Cleanup-Skript "
            "stammen aus bzw. leiten sich ab von `entry-carplay` (GPL-3.0-only) und "
            "dem EntryNav1-HAL-Projekt dieses Repos. Der vollstaendige Lizenztext "
            "liegt in `LICENSE-GPL-3.0.txt`.\n\n"
            "Der Installer (`f31_carplay_installer.py`, `core.py`, `web/`) wurde fuer "
            "dieses Projekt geschrieben. Die Wissensbasis enthaelt den Projektstand "
            "vom 25.12.2026 und ist keine Herstellerdokumentation.\n\n"
            "Mitgelieferte Windows-Komponenten: Python 3.11.9 embeddable (PSF "
            "License, `python/LICENSE.txt`), OpenSSH for Windows 9.5p1 (BSD "
            "License, `windows/openssh/LICENSE.txt`), sowie der projektlokale "
            "Askpass-Helfer (`windows/askpass.exe`, Quelle `windows/askpass.c`).\n\n"
            "FLIC-Fallback (HUTR=0): `flic.py` und die Skripte unter `exploit/` "
            "(`flic_poc.py`, `flic_stock/build_usb_payload.py`, `flic_stock.py`, "
            "`bootstrap.sh`, `root_stage.sh`) sind projektlokaler Code. Die "
            "Ziel-ELF `exploit/flic_stock/vmostAuxInUSB` stammt aus dem "
            "Firmware-Abbild der Headunit und wird nur zur Berechnung fester "
            "Adressen und PLT-Eintraege gelesen. Der oeffentliche "
            "Recovery-Fallback-Key `exploit/flic_stock/recovery/id_rsa.pub` ist "
            "enthalten; der private Bench-Key `recovery/id_rsa` ist nicht im "
            "ZIP.\n\n"
            "Gebundelte Python-Module: pyelftools 0.33 (Public Domain) unter "
            "`elftools/` mit Lizenz `LICENSE-pyelftools.txt` (enthaelt den "
            "mitgelieferten `construct`-Parser) und typing_extensions 4.16.0 "
            "(PSF-2.0) als `typing_extensions.py` mit Lizenz "
            "`LICENSE-typing_extensions.txt`. Beide liegen an der "
            "Bundle-Wurzel, damit die portable Windows-Python-Laufzeit sie "
            "ohne site-packages importieren kann; eine Kopie liegt zusaetzlich "
            "unter `exploit/flic_stock/_vendor/`. Herkunft und Versionen: "
            "`VENDORED-MODULES.md`.\n\n"
            "Upstream-Referenzen: https://github.com/deathwalker80/entry-carplay und "
            "https://github.com/SimonRenggli1/entrynav1-carplay .\n",
            encoding="utf-8",
        )
        (build / "VERSION.txt").write_text("EntryNav 1 CarPlay Installer 0.10.0\nPayload 0.1.0\nBuild 2026-12-27\n", encoding="utf-8")

        # Einheitliche Rechte: ausfuehrbare Dateien 755, alles andere 644.
        exec_names = {
            "Start-EntryNav1-CarPlay-Installer.command",
            "Start-EntryNav1-CarPlay-Installer.sh",
            "Start-EntryNav1-CarPlay-Installer.cmd",
            "Start-F31-CarPlay-Installer.command",
            "Start-F31-CarPlay-Installer.sh",
            "Start-F31-CarPlay-Installer.cmd",
            "f31_carplay_installer.py",
            "exploit/flic_poc.py",
            "exploit/flic_stock/build_usb_payload.py",
            "exploit/flic_stock/flic_stock.py",
            "exploit/flic_stock/bootstrap.sh",
            "exploit/flic_stock/root_stage.sh",
            "exploit/flic_stock/vmostAuxInUSB",
            "python/python.exe",
            "python/pythonw.exe",
            "windows/askpass.exe",
            "windows/openssh/ssh.exe",
            "windows/openssh/ssh-keygen.exe",
        }
        for path in build.rglob("*"):
            if path.is_file():
                rel = path.relative_to(build).as_posix()
                exec_ok = rel in exec_names or rel in {
                    "payload/en1_carplay",
                    "payload/entry-carplay-supervisor",
                    "payload/entry-carplay-cleanup",
                }
                if rel.startswith("python/") and rel.endswith(".exe"):
                    exec_ok = True
                if rel == "coding_keys.json":
                    path.chmod(0o600)
                else:
                    path.chmod(0o755 if exec_ok else 0o644)

        validate_bundle(build)
        out.parent.mkdir(parents=True, exist_ok=True)
        if out.exists():
            out.unlink()
        with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
            for path in collect_files(build):
                arc = path.relative_to(Path(tmp)).as_posix()
                info = zipfile.ZipInfo(arc)
                info.create_system = 3
                info.compress_type = zipfile.ZIP_DEFLATED
                mode = path.stat().st_mode & 0o777
                info.external_attr = (0o100000 | mode) << 16
                info.date_time = (2026, 12, 27, 0, 0, 0)
                zf.writestr(info, path.read_bytes())
        mode = out.stat().st_mode & 0o777
        out.chmod(0o644)
        total = sum(p.stat().st_size for p in collect_files(build))
        count = sum(1 for _ in collect_files(build))
        print("ZIP: %s" % out)
        print("Dateien: %d, entpackt: %d Bytes, ZIP: %d Bytes" % (count, total, out.stat().st_size))
        print("SHA-256: %s" % sha256(out))
        if not args.no_copy:
            air = Path("/workspace/AirDrop/EntryNav1-CarPlay-Installer.zip")
            air.parent.mkdir(parents=True, exist_ok=True)
            if air.resolve() != out.resolve():
                shutil.copy2(out, air)
            print("AirDrop: %s" % air)
            print("SHA-256: %s" % sha256(air))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
