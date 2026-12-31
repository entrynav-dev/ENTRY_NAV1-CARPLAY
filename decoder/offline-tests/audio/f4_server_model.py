#!/usr/bin/env python3
"""Offline model of the AudioRoutingManager F4.01 method receiver.

Derived from the 130.026.001 AudioRoutingManager decompilation:
  fkt 0x100 PhysicalAllocate       op 6, 4 payload bytes, now rejected (0x02)
  fkt 0x101 PhysicalDeallocate     op 6, 4 payload bytes
  fkt 0x107 PhysicalAllocateEvo    op 6, 5 payload bytes [handle][source][cmd]
All method stubs require service op type 6 (StartResultAck); op 0 is invalid.
This module only parses bytes and models replies.  It sends nothing.
"""
from __future__ import annotations

import struct
from dataclasses import dataclass, field
from typing import Optional

F4_FBLOCK = 0xF4
F4_INSTANCE = 1
OP_ERROR_ACK = 0x09
OP_PROCESSING_ACK = 0x0A
OP_RESULT = 0x0C
OP_RESULT_ACK = 0x0D
OP_START_RESULT_ACK = 0x06

FKT_PHYSICAL_ALLOCATE = 0x100
FKT_PHYSICAL_DEALLOCATE = 0x101
FKT_ROUTING_TABLE = 0x102
FKT_CREATE_CONNECTION = 0x103
FKT_REMOVE_CONNECTION = 0x104
FKT_BIND = 0x105
FKT_UNBIND = 0x106
FKT_PHYSICAL_ALLOCATE_EVO = 0x107

FKT_NAMES = {
    FKT_PHYSICAL_ALLOCATE: "PhysicalAllocate",
    FKT_PHYSICAL_DEALLOCATE: "PhysicalDeallocate",
    FKT_ROUTING_TABLE: "RoutingTable",
    FKT_CREATE_CONNECTION: "CreateConnection",
    FKT_REMOVE_CONNECTION: "RemoveConnection",
    FKT_BIND: "Bind",
    FKT_UNBIND: "Unbind",
    FKT_PHYSICAL_ALLOCATE_EVO: "PhysicalAllocateEvo",
}
KNOWN_SOURCES = {0x1E, 0x1F}  # source 30 A4A_1_Ent_MultiMedia, 31 A4A_1_Int_Mix
MAX_EDSP_CMD = 0x83


def pack_frame(fblock: int, inst: int, fkt: int, op: int,
               payload: bytes = b"", addr: int = 0, channel: int = 0) -> bytes:
    """Build the 24-byte vmost_out header followed by its payload.

    Bytes 16..19 hold the data pointer on the live wire and are irrelevant to
    the receiver's framing; they are zero here and patched by the mock.
    """
    if len(payload) > 0xFFFF:
        raise ValueError("payload too long")
    header = struct.pack("<HBBHHIHHII",
                         addr, fblock, inst, fkt, 0, op, len(payload), 0, 0, channel)
    assert len(header) == 24
    return header + payload


@dataclass
class Frame:
    addr: int
    fblock: int
    inst: int
    fkt: int
    reserved: int
    op: int
    raw: bytes
    payload: bytes
    channel: int

    @property
    def fkt_name(self) -> str:
        return FKT_NAMES.get(self.fkt, f"0x{self.fkt:03x}")


def decode_frame(raw: bytes) -> Frame:
    if len(raw) < 24:
        raise ValueError("frame shorter than 24-byte header")
    addr, fblock, inst, fkt, reserved, op, length, _r2, _ptr, channel = struct.unpack_from(
        "<HBBHHIHHII", raw, 0)
    if len(raw) < 24 + length:
        raise ValueError(f"frame length {len(raw)} shorter than header length {24 + length}")
    payload = raw[24:24 + length]
    return Frame(addr, fblock, inst, fkt, reserved, op, raw[:24], payload, channel)


@dataclass
class ServerState:
    active: dict[int, int] = field(default_factory=dict)


@dataclass
class ServerResult:
    status: str
    fkt: int
    reason: str = ""
    error_code: Optional[int] = None
    handle: Optional[int] = None
    source: Optional[int] = None
    edsp_cmd: Optional[int] = None
    planned_replies: list[bytes] = field(default_factory=list)


def _error_ack(fkt: int, handle: int, code: int) -> bytes:
    return pack_frame(F4_FBLOCK, F4_INSTANCE, fkt, OP_ERROR_ACK,
                      struct.pack("<HB", handle & 0xFFFF, code & 0xFF))


def _detail(raw: bytes, fkt: int, op: int, payload: bytes) -> str:
    return f"addr={struct.unpack_from('<H', raw, 0)[0]:#06x} fkt={fkt:#05x} op={op:#04x} len={len(payload)} payload={payload.hex()}"


def server_process(frame: Frame, state: Optional[ServerState] = None) -> ServerResult:
    """Apply the AudioRoutingManager F4.01 receiver rules to one frame."""
    state = state if state is not None else ServerState()
    if frame.fblock != F4_FBLOCK or frame.inst != F4_INSTANCE:
        return ServerResult("not_audio_route", frame.fkt,
                            f"fblock={frame.fblock:#x} inst={frame.inst:#x}")
    if frame.op != OP_START_RESULT_ACK:
        # Generated method stub rejects any op type other than 6 (setError 0xb).
        return ServerResult("rejected", frame.fkt,
                            f"op {frame.op:#x} != {OP_START_RESULT_ACK:#x} ({_detail(frame.raw, frame.fkt, frame.op, frame.payload)})")

    if frame.fkt == FKT_PHYSICAL_ALLOCATE:
        if len(frame.payload) != 4:
            return ServerResult("rejected", frame.fkt,
                                f"invalid payload length {len(frame.payload)} for PhysicalAllocate")
        handle, source = struct.unpack("<HH", frame.payload)
        if source not in KNOWN_SOURCES:
            return ServerResult("error_ack", frame.fkt, f"unknown source {source:#06x}",
                                0x09, handle, source,
                                planned_replies=[_error_ack(frame.fkt, handle, 0x09)])
        # The 130.026.001 handler always takes the legacy branch and replies 0x02.
        return ServerResult("error_ack", frame.fkt,
                            "METHOD NO MORE SUPPORTED (legacy PhysicalAllocate)",
                            0x02, handle, source,
                            planned_replies=[_error_ack(frame.fkt, handle, 0x02)])

    if frame.fkt == FKT_PHYSICAL_ALLOCATE_EVO:
        if len(frame.payload) != 5:
            return ServerResult("rejected", frame.fkt,
                                f"invalid payload length {len(frame.payload)} for PhysicalAllocateEvo")
        handle, source, edsp_cmd = struct.unpack("<HHB", frame.payload)
        if edsp_cmd > MAX_EDSP_CMD:
            return ServerResult("rejected", frame.fkt,
                                f"edsp command {edsp_cmd:#x} outside 0..0x83")
        if source not in KNOWN_SOURCES:
            return ServerResult("error_ack", frame.fkt, f"unknown source {source:#06x}",
                                0x09, handle, source, edsp_cmd,
                                planned_replies=[_error_ack(frame.fkt, handle, 0x09)])
        if source in state.active:
            return ServerResult("accepted", frame.fkt,
                                f"source {source:#06x} already allocated", None,
                                handle, source, edsp_cmd)
        state.active[source] = handle
        return ServerResult("accepted", frame.fkt,
                            "source allocated; I2C eDSP command issued, then JACK connect",
                            None, handle, source, edsp_cmd,
                            planned_replies=[
                                pack_frame(F4_FBLOCK, F4_INSTANCE, frame.fkt,
                                           OP_PROCESSING_ACK, struct.pack("<H", handle)),
                                pack_frame(F4_FBLOCK, F4_INSTANCE, frame.fkt,
                                           OP_RESULT_ACK, struct.pack("<HH", handle, source)),
                            ])

    if frame.fkt == FKT_PHYSICAL_DEALLOCATE:
        if len(frame.payload) != 4:
            return ServerResult("rejected", frame.fkt,
                                f"invalid payload length {len(frame.payload)} for PhysicalDeallocate")
        handle, source = struct.unpack("<HH", frame.payload)
        if source not in KNOWN_SOURCES:
            return ServerResult("error_ack", frame.fkt, f"unknown source {source:#06x}",
                                0x09, handle, source,
                                planned_replies=[_error_ack(frame.fkt, handle, 0x09)])
        state.active.pop(source, None)
        return ServerResult("accepted", frame.fkt, "source deallocated", None,
                            handle, source,
                            planned_replies=[pack_frame(F4_FBLOCK, F4_INSTANCE, frame.fkt,
                                                        OP_RESULT_ACK,
                                                        struct.pack("<HH", handle, source))])

    if frame.fkt == FKT_ROUTING_TABLE:
        return ServerResult("rejected", frame.fkt,
                            "RoutingTable incoming message always answers setError 0xb")
    return ServerResult("unsupported", frame.fkt,
                        f"function {frame.fkt:#05x} not modelled by this unit test")
