#!/usr/bin/env python3
"""Public encryption code for The Fifth Seal."""

import hashlib
import json
from pathlib import Path


ARCHIVE = json.loads(Path(__file__).with_name("archive.json").read_text())
ARCHIVE_ID = ARCHIVE["archive_id"]
N = int(ARCHIVE["rsa"]["n"], 16)
E = ARCHIVE["rsa"]["e"]
MAX_SHARED_EPOCH_BITS = ARCHIVE["maximum_shared_epoch_bits"]


def os2ip(value):
    return int.from_bytes(value, "big")


def derive_multiplier(revision_id):
    material = f"FIFTH-SEAL|{ARCHIVE_ID}|{revision_id}".encode()
    return os2ip(hashlib.sha256(material).digest()) % N


def derive_clock_map(revision_id):
    material = f"FIFTH-SEAL-CLOCK|{ARCHIVE_ID}|{revision_id}".encode()
    digest = hashlib.sha512(material).digest()
    alpha = 1 + os2ip(digest[:2])
    beta = os2ip(digest[2:14])
    return alpha, beta


def seal_revision(message, shared_epoch, revision_id):
    multiplier = derive_multiplier(revision_id)
    alpha, beta = derive_clock_map(revision_id)
    revised_message = (multiplier * message + alpha * shared_epoch + beta) % N
    return pow(revised_message, E, N)


def parse_record(record):
    """Return the flag if a recovered 336-byte record is authentic."""
    if len(record) != ARCHIVE["record_bytes"]:
        return None
    if record[:8] != b"FSEALv1\x00":
        return None
    if record[8:24].rstrip(b"\x00").decode() != ARCHIVE_ID:
        return None
    if hashlib.sha256(record[:-32]).digest() != record[-32:]:
        return None
    flag_length = int.from_bytes(record[32:34], "big")
    return record[34 : 34 + flag_length].decode()


# Exactly three of the seven ciphertexts in archive.json were produced from
# one message and one shared_epoch smaller than 2**MAX_SHARED_EPOCH_BITS.
# The other entries use unrelated messages and large unrelated epochs.
