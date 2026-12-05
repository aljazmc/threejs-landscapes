"""Reads the Standard MIDI Files that Song.midi() writes, by the
specification and not with the writer's code, so the tests check the file
itself: the header and, for every track, its events as (tick, bytes)."""
import struct


def varlen(data, at):
    """A variable-length quantity at data[at]: (value, the index after it)."""
    value = 0
    while True:
        byte = data[at]
        at += 1
        value = (value << 7) | (byte & 0x7F)
        if not byte & 0x80:
            return value, at


def read(data):
    """{"format", "division", "tracks": [[(tick, bytes)...]...]}; raises
    ValueError on anything a MIDI file must not have."""
    if data[:4] != b"MThd":
        raise ValueError("no MThd")
    length, fmt, count, division = struct.unpack(">IHHH", data[4:14])
    if length != 6:
        raise ValueError(f"header length {length}")
    at = 8 + length
    tracks = []
    for _ in range(count):
        if data[at:at + 4] != b"MTrk":
            raise ValueError(f"no MTrk at {at}")
        (size,) = struct.unpack(">I", data[at + 4:at + 8])
        end = at + 8 + size
        at += 8
        tick, events = 0, []
        while at < end:
            delta, at = varlen(data, at)
            tick += delta
            status = data[at]
            if status == 0xFF:
                kind = data[at + 1]
                size_, after = varlen(data, at + 2)
                message = data[at:after + size_]
                at = after + size_
                events.append((tick, bytes(message)))
                if kind == 0x2F:
                    break
                continue
            if status < 0x80:
                raise ValueError("running status is not written")
            size_ = 2 if status >> 4 in (0xC, 0xD) else 3
            events.append((tick, bytes(data[at:at + size_])))
            at += size_
        if at != end or not events or events[-1][1] != b"\xff\x2f\x00":
            raise ValueError("a track must end with its end-of-track event")
        tracks.append(events)
    if at != len(data):
        raise ValueError("bytes after the last track")
    return {"format": fmt, "division": division, "tracks": tracks}
