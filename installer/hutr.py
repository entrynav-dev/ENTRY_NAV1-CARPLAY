"""Prepare a CAFD_00000DED NCD for HUTR=1 (Hybrid) on EntryNav 1.

This module only edits the local E-Sys NCD file and keeps a backup. E-Sys
remains responsible for reading the coding, re-signing the edited NCD and
writing it to the car. No network or vehicle access happens here.
"""
from __future__ import annotations

import hashlib
import os
import shutil
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


CAFD_ID = "00000DED"
TARGET_ADDRESS = (0x3000 + 4) << 8 | 0x0B


class HutrError(Exception):
    """The NCD is invalid, unsupported, or could not be changed."""


def empty_state() -> Dict[str, Any]:
    return {
        "status": "idle",
        "error": "",
        "message": "",
        "path": "",
        "cafd": "",
        "version": "",
        "hutr": None,
        "candidates": 0,
        "modified": "",
        "backup": "",
        "original_sha256": "",
        "edited_sha256": "",
        "scanned_at": "",
        "prepared_at": "",
    }


def _stamp() -> str:
    return time.strftime("%Y-%m-%d %H:%M:%S")


def _checksum(body: bytes, count: int) -> int:
    return (~(count + sum(body))) & 0xFF


def _parse_srec(line: str) -> Dict[str, Any]:
    text = line.rstrip("\r\n")
    if len(text) < 4 or text[0] != "S" or text[1] not in "0123456789":
        raise HutrError("not an S-record")
    try:
        count = int(text[2:4], 16)
        raw = bytes.fromhex(text[4:])
    except ValueError as exc:
        raise HutrError("invalid S-record hex") from exc
    if len(raw) != count:
        raise HutrError("S-record length does not match its count")
    typ = text[1]
    if typ not in "0123":
        return {"type": typ, "raw": raw}
    body = raw[:-1]
    if raw[-1] != _checksum(body, count):
        raise HutrError("bad S-record checksum")
    if typ == "0":
        if len(raw) < 4:
            raise HutrError("S0 header is too short")
        return {"type": typ, "raw": raw, "address_size": 2}
    address_size = {"1": 2, "2": 3, "3": 4}[typ]
    if len(raw) < address_size + 1:
        raise HutrError("S-record is too short")
    return {
        "type": typ,
        "raw": raw,
        "address_size": address_size,
        "address": int.from_bytes(raw[:address_size], "big"),
        "data": raw[address_size:-1],
    }


def _encode_srec(record_type: str, address: int, address_size: int, data: bytes) -> str:
    body = address.to_bytes(address_size, "big") + data
    count = len(body) + 1
    return "S%s%02X%s%02X" % (record_type, count, body.hex().upper(), _checksum(body, count))


def inspect_ncd(path: Path) -> Dict[str, Any]:
    """Validate an NCD and return CAFD id, version and current HUTR byte."""
    try:
        raw = path.read_bytes()
    except OSError as exc:
        raise HutrError("NCD cannot be read: %s" % exc) from exc
    if len(raw) > 4 * 1024 * 1024:
        raise HutrError("NCD is unexpectedly large")
    try:
        text = raw.decode("ascii")
    except UnicodeDecodeError as exc:
        raise HutrError("NCD is not plain ASCII S-record text") from exc

    cafd = ""
    version = ""
    line_count = 0
    target_hit = False
    for line_no, line in enumerate(text.splitlines(keepends=True), 1):
        if not line.strip():
            continue
        line_count += 1
        try:
            record = _parse_srec(line)
        except HutrError as exc:
            raise HutrError("line %d: %s" % (line_no, exc)) from exc
        if record["type"] == "0":
            data = record["raw"][2:-1]
            if len(data) < 7:
                raise HutrError("line %d: short S0 header" % line_no)
            cafd = data[:4].hex().upper()
            version = "%03d_%03d_%03d" % (data[4], data[5], data[6])
            continue
        if record["type"] not in "123":
            continue
        start = record["address"]
        if start <= TARGET_ADDRESS < start + len(record["data"]):
            target_hit = True
            offset = TARGET_ADDRESS - start
            value = record["data"][offset]
            break
    else:
        value = None

    if not cafd:
        raise HutrError("NCD has no S0 CAFD header")
    if not target_hit or value is None:
        raise HutrError("HUTR address 0x30040B was not found")
    if not line_count:
        raise HutrError("NCD is empty")
    return {
        "path": str(path),
        "cafd": cafd,
        "version": version,
        "hutr": value,
        "hutr_text": "%02X" % value,
        "size": len(raw),
        "mtime": path.stat().st_mtime,
    }


def _edit_text(text: str) -> str:
    lines = text.splitlines(keepends=True)
    changed = False
    for index, line in enumerate(lines):
        if not line.strip():
            continue
        record = _parse_srec(line)
        if record["type"] not in "123":
            continue
        start = record["address"]
        data = record["data"]
        if start <= TARGET_ADDRESS < start + len(data):
            offset = TARGET_ADDRESS - start
            if data[offset] == 0x01:
                return text
            if data[offset] != 0x00:
                raise HutrError("HUTR is %02X, expected 00 or 01" % data[offset])
            new_data = bytearray(data)
            new_data[offset] = 0x01
            newline = line[len(line.rstrip("\r\n")):]
            lines[index] = _encode_srec(
                record["type"], start, record["address_size"], bytes(new_data)
            ) + newline
            changed = True
            break
    if not changed:
        raise HutrError("HUTR address 0x30040B was not found")
    return "".join(lines)


def _caf_dirs() -> List[Path]:
    home = Path.home()
    candidates: List[Path] = []
    for env_name in ("F31_ESYS_CAF", "ESYS_CAF_DIR"):
        value = os.environ.get(env_name)
        if value:
            candidates.append(Path(value).expanduser())
    candidates += [
        Path("C:/Data/CAF"),
        Path("C:/ESysData/CAF"),
        Path("C:/E-Sys/Data/CAF"),
        Path("C:/EC-Apps/ESG/E-Sys/Data/CAF"),
        home / "ESysData" / "CAF",
        home / "Data" / "CAF",
        home / ".ESysData" / "CAF",
    ]
    result: List[Path] = []
    seen = set()
    for candidate in candidates:
        key = str(candidate).lower()
        if key in seen:
            continue
        seen.add(key)
        if candidate.is_dir():
            result.append(candidate)
    return result


def _collect_files(search: Optional[str]) -> Tuple[List[Path], List[Path]]:
    if search and search.strip():
        raw = os.path.expandvars(os.path.expanduser(search.strip().strip('"')))
        target = Path(raw)
        if not target.exists():
            raise HutrError("E-Sys path not found: %s" % target)
        if target.is_file():
            if target.suffix.lower() != ".ncd":
                raise HutrError("Path is not an .ncd file: %s" % target)
            return [target], []
        dirs = [target]
    else:
        dirs = _caf_dirs()
    files: List[Path] = []
    seen = set()
    for directory in dirs:
        try:
            matches = sorted(directory.rglob("*.ncd"), key=lambda item: item.stat().st_mtime, reverse=True)
        except OSError:
            continue
        for item in matches[:2000]:
            if not item.is_file():
                continue
            key = str(item.resolve()).lower()
            if key in seen:
                continue
            seen.add(key)
            files.append(item)
    return files, dirs


def scan(search: Optional[str] = None) -> Dict[str, Any]:
    """Find the newest valid CAFD_00000DED NCD and report its HUTR value."""
    state = empty_state()
    state["scanned_at"] = _stamp()
    try:
        files, dirs = _collect_files(search)
        if not files:
            if search and search.strip():
                raise HutrError("No .ncd files found in %s" % search.strip())
            raise HutrError(
                "No E-Sys NCD found. Run Read coding data in E-Sys first, "
                "or enter the E-Sys CAF folder or .ncd file."
            )
        valid: List[Dict[str, Any]] = []
        ignored = 0
        for path in files:
            try:
                info = inspect_ncd(path)
            except HutrError:
                ignored += 1
                continue
            if info["cafd"] == CAFD_ID:
                valid.append(info)
            else:
                ignored += 1
        if not valid:
            where = ", ".join(str(item) for item in dirs[:3]) or "the given path"
            raise HutrError(
                "No CAFD_%s NCD found in %s (%d other or invalid NCD skipped)."
                % (CAFD_ID, where, ignored)
            )
        valid.sort(key=lambda item: item["mtime"], reverse=True)
        chosen = valid[0]
        state.update({
            "status": "found",
            "path": chosen["path"],
            "cafd": chosen["cafd"],
            "version": chosen["version"],
            "hutr": chosen["hutr"],
            "hutr_text": chosen["hutr_text"],
            "candidates": len(valid),
            "modified": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(chosen["mtime"])),
            "message": "Selected %s (HUTR %s)." % (
                chosen["path"],
                "Hybrid" if chosen["hutr"] == 1 else (
                    "Standard" if chosen["hutr"] == 0 else "0x%02X" % chosen["hutr"]
                ),
            ),
        })
        if chosen["hutr"] not in (0, 1):
            state["message"] = "Found %s, but HUTR is 0x%02X (expected 00 or 01)." % (
                chosen["path"], chosen["hutr"]
            )
        return state
    except HutrError as exc:
        state.update({"status": "error", "error": str(exc), "message": str(exc)})
        return state


def _target_from_state(path_value: Optional[str], state: Optional[Dict[str, Any]]) -> Dict[str, Any]:
    if path_value and path_value.strip():
        return scan(path_value)
    current = state or {}
    current_path = current.get("path")
    if current_path and Path(str(current_path)).is_file():
        try:
            info = inspect_ncd(Path(str(current_path)))
            if info["cafd"] != CAFD_ID:
                return scan(path_value)
            info.update({
                "status": "found",
                "error": "",
                "message": "Selected %s." % info["path"],
                "candidates": 1,
                "modified": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(info["mtime"])),
                "scanned_at": _stamp(),
                "backup": current.get("backup", ""),
                "original_sha256": current.get("original_sha256", ""),
                "edited_sha256": current.get("edited_sha256", ""),
                "prepared_at": current.get("prepared_at", ""),
            })
            return info
        except HutrError:
            pass
    return scan(None)


def _unique_backup(backup_dir: Path, name: str) -> Path:
    stamp = time.strftime("%Y%m%d-%H%M%S")
    base = backup_dir / ("%s_%s" % (stamp, name))
    candidate = base
    counter = 1
    while candidate.exists():
        candidate = base.with_name("%s_%d%s" % (base.stem, counter, base.suffix))
        counter += 1
    return candidate


def prepare(
    path_value: Optional[str] = None,
    state: Optional[Dict[str, Any]] = None,
    backup_dir: Optional[Path] = None,
) -> Dict[str, Any]:
    """Change HUTR 00 -> 01 in the local NCD, keeping the original backup."""
    current = _target_from_state(path_value, state)
    if current.get("status") == "error":
        return current
    path = Path(str(current["path"]))
    if current["hutr"] == 1:
        current.update({
            "status": "already_hybrid",
            "error": "",
            "message": "HUTR is already 01 (Hybrid). No file change needed.",
            "prepared_at": _stamp(),
        })
        return current
    if current["hutr"] != 0:
        current.update({
            "status": "error",
            "error": "HUTR is 0x%02X, expected 00 or 01." % current["hutr"],
            "message": "HUTR is 0x%02X, expected 00 or 01." % current["hutr"],
        })
        return current
    if backup_dir is None:
        current.update({
            "status": "error",
            "error": "Internal error: no backup directory.",
            "message": "Internal error: no backup directory.",
        })
        return current
    backup_dir = Path(backup_dir)
    backup_dir.mkdir(parents=True, exist_ok=True)

    backup: Optional[Path] = None
    try:
        before = path.read_bytes()
        text = before.decode("ascii")
        new_text = _edit_text(text)
        backup = _unique_backup(backup_dir, path.name)
        shutil.copy2(path, backup)
        temp = path.with_name(path.name + ".hutr.tmp")
        try:
            temp.write_bytes(new_text.encode("ascii"))
            try:
                os.chmod(temp, path.stat().st_mode)
            except OSError:
                pass
            os.replace(temp, path)
        finally:
            try:
                if temp.exists():
                    temp.unlink()
            except OSError:
                pass
        after = inspect_ncd(path)
        if after["hutr"] != 1:
            raise HutrError("verification after write failed: HUTR is not 01")
    except (OSError, UnicodeError, HutrError) as exc:
        current.update({
            "status": "error",
            "error": "Could not update the E-Sys NCD: %s" % exc,
            "message": "Could not update the E-Sys NCD: %s" % exc,
        })
        if backup is not None and backup.exists():
            current["backup"] = str(backup)
        return current

    current.update({
        "status": "edited",
        "error": "",
        "path": str(path),
        "hutr": 1,
        "hutr_text": "01",
        "backup": str(backup),
        "original_sha256": hashlib.sha256(before).hexdigest(),
        "edited_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "prepared_at": _stamp(),
        "message": (
            "HUTR is now 01 (Hybrid) in the local E-Sys NCD. "
            "In E-Sys: Edit NCD/Edit FDL -> Save -> Code NCD, then reboot."
        ),
    })
    return current


def restore(
    path_value: Optional[str] = None,
    state: Optional[Dict[str, Any]] = None,
    backup_dir: Optional[Path] = None,
) -> Dict[str, Any]:
    """Restore the original NCD backup into the E-Sys CAF folder."""
    current = dict(state or empty_state())
    path_text = path_value or current.get("path")
    backup_text = current.get("backup")
    if not path_text or not backup_text:
        return {
            **current,
            "status": "error",
            "error": "No NCD backup is recorded in this installer session.",
            "message": "No NCD backup is recorded in this installer session.",
        }
    path = Path(str(path_text))
    backup = Path(str(backup_text))
    if not path.is_file() or not backup.is_file():
        return {
            **current,
            "status": "error",
            "error": "The NCD or its backup is missing.",
            "message": "The NCD or its backup is missing.",
        }
    try:
        if backup_dir is not None:
            backup_dir = Path(backup_dir)
            backup_dir.mkdir(parents=True, exist_ok=True)
            safety = _unique_backup(backup_dir, "replaced_" + path.name)
            shutil.copy2(path, safety)
        temp = path.with_name(path.name + ".hutr.restore.tmp")
        try:
            shutil.copy2(backup, temp)
            os.replace(temp, path)
        finally:
            try:
                if temp.exists():
                    temp.unlink()
            except OSError:
                pass
        info = inspect_ncd(path)
    except (OSError, HutrError) as exc:
        return {
            **current,
            "status": "error",
            "error": "Could not restore the NCD backup: %s" % exc,
            "message": "Could not restore the NCD backup: %s" % exc,
        }
    return {
        **current,
        "status": "restored",
        "error": "",
        "path": str(path),
        "hutr": info["hutr"],
        "hutr_text": info["hutr_text"],
        "message": "Original NCD restored in the E-Sys CAF folder. Re-open it in E-Sys and code it to revert.",
    }
