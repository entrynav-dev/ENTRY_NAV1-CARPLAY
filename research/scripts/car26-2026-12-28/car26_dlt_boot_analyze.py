#!/usr/bin/env python3
"""Summarise a captured DLT boot stream for the 26 car boot-race analysis."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

MARKERS = [
    ("lmsa_context", "first LMSA context registration", lambda e: e["apid"] == "LMSA"),
    ("renderer_plugin", "renderer plugin loaded", lambda e: "Loading Renderer plugin" in e["text"]),
    ("x11_init_done", "X11 init complete", lambda e: "XServer initialisation completed" in e["text"]),
    ("startup_marker", "Initialization complete success", lambda e: "Initialization complete success" in e["text"]),
    ("render_loop", "Enter render loop", lambda e: "Enter render loop" in e["text"]),
    ("enter_mainloop", "Startup complete. EnterMainloop", lambda e: "Startup complete. EnterMainloop" in e["text"]),
    ("hmi_context", "first HMI context registration", lambda e: e["apid"] == "HMI"),
    ("hmi_connect", "HMI connects to LayerManager", lambda e: "Connect from application HmiMain3D" in e["text"]),
    ("hmi_surface_create", "HMI SurfaceCreateCommand", lambda e: "SurfaceCreateCommand" in e["text"]),
    ("hmi_surface_set", "HMI SurfaceSetNativeContentCommand", lambda e: "SurfaceSetNativeContentCommand" in e["text"]),
    ("hmi_commit", "HMI CommitCommand", lambda e: "CommitCommand() from HmiMain3D" in e["text"]),
    ("hmi_new_surface", "X11 creates new surface", lambda e: "Creating Surface for new window" in e["text"]),
]


def first_match(events: List[Dict[str, Any]], pred: Callable[[Dict[str, Any]], bool]) -> Optional[Dict[str, Any]]:
    return next((e for e in events if pred(e)), None)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("jsonl", help="path to captured JSONL")
    ap.add_argument("--md", help="optional markdown output path")
    ap.add_argument("--json", dest="json_out", help="optional JSON output path")
    args = ap.parse_args()

    events = [json.loads(line) for line in Path(args.jsonl).open(encoding="utf-8")]
    if not events:
        raise SystemExit("empty capture")
    by_key: Dict[str, Optional[Dict[str, Any]]] = {}
    for key, _label, pred in MARKERS:
        by_key[key] = first_match(events, pred)
    base = by_key["startup_marker"]["t"] if by_key["startup_marker"] else events[0]["t"]

    timeline = []
    for key, label, _pred in MARKERS:
        e = by_key[key]
        timeline.append(
            {
                "key": key,
                "label": label,
                "found": e is not None,
                "t": None if e is None else e["t"],
                "delta_to_marker": None if e is None else round(e["t"] - base, 3),
                "apid": None if e is None else e["apid"],
                "ctid": None if e is None else e["ctid"],
                "text": None if e is None else e["text"][:240],
            }
        )

    marker_count = sum(1 for e in events if "Initialization complete success" in e["text"])
    hmi_connect_count = sum(1 for e in events if "Connect from application HmiMain3D" in e["text"])
    result = {
        "events": len(events),
        "capture_t_span": [events[0]["t"], events[-1]["t"]],
        "startup_marker_occurrences": marker_count,
        "hmi_connect_occurrences": hmi_connect_count,
        "timeline": timeline,
    }
    if args.json_out:
        Path(args.json_out).write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    lines = [
        "# DLT boot timing - 26 car (raw capture 2026-12-28 18:24)",
        "",
        f"- Frames: {len(events)}; capture span {events[0]['t']:.3f}..{events[-1]['t']:.3f} s.",
        f"- Startup marker occurrences: {marker_count}; HMI connect occurrences: {hmi_connect_count}.",
        "- Deltas are relative to the first LMSA `Initialization complete success` marker.",
        "",
        "| Marker | Delta (s) | APID/CTID | Evidence |",
        "| --- | ---: | --- | --- |",
    ]
    for row in timeline:
        if not row["found"]:
            lines.append(f"| {row['label']} | - | - | not found |")
            continue
        text = (row["text"] or "").replace("|", "\\|").replace("\n", " ")[:180]
        lines.append(
            f"| {row['label']} | {row['delta_to_marker']:+.3f} | {row['apid']}/{row['ctid']} | `{text}` |"
        )
    text_out = "\n".join(lines) + "\n"
    if args.md:
        Path(args.md).write_text(text_out, encoding="utf-8")
    print(text_out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
