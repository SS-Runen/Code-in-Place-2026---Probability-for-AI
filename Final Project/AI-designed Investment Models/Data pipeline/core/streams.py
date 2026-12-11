"""Deterministic named independent seeded random stream generator and canonical sorting helpers.

Written on 2026-12-11 (Gemini 4 Neon in Antigravity) implementing approved Version 4 Sections 12 and 18 item 3.
"""
import hashlib
import random


def derive_stream_seed_int(master_seed_text, stream_name):
    """Deterministically derives a 256-bit unsigned integer seed from `(master_seed_text, stream_name)` using SHA-256 so adding a new named stream never shifts any existing stream. Pure function."""
    if not isinstance(master_seed_text, str) or not master_seed_text.strip():
        raise ValueError("master_seed_text must be a non-empty string")
    if not isinstance(stream_name, str) or not stream_name.strip():
        raise ValueError("stream_name must be a non-empty string")
    payload = f"PAI2026-STREAM-V1\x00{master_seed_text}\x00{stream_name}".encode("utf-8")
    return int.from_bytes(hashlib.sha256(payload).digest(), byteorder="big", signed=False)


def make_named_rng(master_seed_text, stream_name):
    """Returns an isolated `random.Random` instance seeded purely from `(master_seed_text, stream_name)`. Pure function."""
    return random.Random(derive_stream_seed_int(master_seed_text, stream_name))


def canonical_sort_records(records, key_fields):
    """Returns a new list of dict records sorted deterministically by the tuple of `key_fields` (converted to string fallback if None) so results never depend on dict/set/filesystem iteration order. Pure function."""
    return sorted(
        records,
        key=lambda rec: tuple("" if rec.get(field) is None else str(rec.get(field)) for field in key_fields),
    )
