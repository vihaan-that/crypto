#!/usr/bin/env python3
"""Create and sign a simple Bitcoin testnet transaction skeleton (demo only).

This script demonstrates constructing a minimal transaction-like byte string,
computing its double-SHA256 digest (the 'txid' to sign), signing with secp256k1
ECDSA, and verifying the signature. This is for educational/demo purposes and
is NOT a full Bitcoin transaction implementation.
"""
from __future__ import annotations

import hashlib
import struct
from typing import Tuple

from ecdsa import SigningKey, SECP256k1, util

import btc_keys


def sha256(x: bytes) -> bytes:
    return hashlib.sha256(x).digest()


def sha256d(x: bytes) -> bytes:
    return sha256(sha256(x))


def serialize_simple_tx(prev_txid_hex: str, prev_index: int, to_address_script: bytes, value_satoshis: int) -> bytes:
    # Minimal serialization: version (4) | vin_count (1) | prev_txid (32) | prev_index (4) | script_len (1) | script | sequence (4)
    # | vout_count (1) | value (8) | script_len (1) | script | locktime (4)
    out = bytearray()
    out += struct.pack('<I', 1)  # version
    out += b'\x01'  # one input
    prev = bytes.fromhex(prev_txid_hex)
    out += prev[::-1]  # txid little-endian
    out += struct.pack('<I', prev_index)
    out += b'\x00'  # empty scriptSig for skeleton
    out += struct.pack('<I', 0xFFFFFFFF)
    out += b'\x01'  # one output
    out += struct.pack('<Q', value_satoshis)
    out += struct.pack('B', len(to_address_script))
    out += to_address_script
    out += struct.pack('<I', 0)  # locktime
    return bytes(out)


def der_sign_digest(priv_bytes: bytes, digest: bytes) -> bytes:
    sk = SigningKey.from_string(priv_bytes, curve=SECP256k1)
    sig_der = sk.sign_digest_deterministic(digest, sigencode=util.sigencode_der)
    return sig_der


def der_verify(pubkey_bytes: bytes, sig_der: bytes, digest: bytes) -> bool:
    from ecdsa import VerifyingKey
    vk = VerifyingKey.from_string(pubkey_bytes[1:] if pubkey_bytes[0] in (2,3,4) and len(pubkey_bytes)>33 else pubkey_bytes, curve=SECP256k1)
    try:
        return vk.verify_digest(sig_der, digest, sigdecode=util.sigdecode_der)
    except Exception:
        return False


def example():
    # generate keys
    priv, pub = btc_keys.generate_secp256k1_key()
    print("privhex:", priv.hex())
    print("pubhex:", pub.hex())

    # build a dummy output script for P2PKH (OP_DUP OP_HASH160 <20> <h160> OP_EQUALVERIFY OP_CHECKSIG)
    h160 = btc_keys.pubkey_hash160(pub)
    script = bytes([0x76, 0xa9, 0x14]) + h160 + bytes([0x88, 0xac])

    # simple tx skeleton
    tx = serialize_simple_tx(prev_txid_hex='00'*32, prev_index=0, to_address_script=script, value_satoshis=1000)
    print("tx hex:", tx.hex())
    digest = sha256d(tx + struct.pack('<I', 1))  # append SIGHASH_ALL (1) for demo
    print("digest:", digest.hex())

    sig_der = der_sign_digest(priv, digest)
    print("DER signature (hex):", sig_der.hex())

    # verify using ecdsa lib; need to pass raw pubkey (uncompressed) to VerifyingKey
    # Our pub is compressed; for demo we will decompress by using coincurve if available
    try:
        import coincurve
        pk = coincurve.PublicKey(pub)
        uncompressed = pk.format(compressed=False)
        ok = der_verify(uncompressed, sig_der, digest)
    except Exception:
        # attempt decode assuming pub is uncompressed
        ok = der_verify(pub, sig_der, digest)

    print("signature verifies?", ok)


if __name__ == '__main__':
    example()
