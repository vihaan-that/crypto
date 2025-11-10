#!/usr/bin/env python3
"""Generate secp256k1 keypair and derive Bitcoin testnet addresses (P2PKH and P2WPKH).

Uses `coincurve` if available to generate keys. Provides WIF export (testnet) and address derivation
without external Bitcoin libraries. This is for educational/demo use only — keep private keys safe.
"""
from __future__ import annotations

import secrets
import hashlib
from typing import Tuple

try:
    import coincurve
    HAS_COINCURVE = True
except Exception:
    coincurve = None
    HAS_COINCURVE = False


# --- crypto helpers ---
def sha256(x: bytes) -> bytes:
    return hashlib.sha256(x).digest()


def ripemd160(x: bytes) -> bytes:
    h = hashlib.new('ripemd160')
    h.update(x)
    return h.digest()


ALPHABET = b"123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"


def base58_encode(b: bytes) -> str:
    # big-endian base58
    n = int.from_bytes(b, 'big')
    res = bytearray()
    while n > 0:
        n, rem = divmod(n, 58)
        res.insert(0, ALPHABET[rem])
    # leading zeros
    pad = 0
    for c in b:
        if c == 0:
            pad += 1
        else:
            break
    return (ALPHABET[0:1] * pad + bytes(res)).decode()


def base58_check_encode(payload: bytes) -> str:
    chk = sha256(sha256(payload))[:4]
    return base58_encode(payload + chk)


def wif_from_privkey(privkey_bytes: bytes, compressed: bool = True, testnet: bool = True) -> str:
    # prefix 0xEF for testnet, 0x80 for mainnet
    prefix = b'\xef' if testnet else b'\x80'
    p = prefix + privkey_bytes
    if compressed:
        p += b'\x01'
    return base58_check_encode(p)


# --- bech32 (BIP173) implementation (encode only) ---
CHARSET = "qpzry9x8gf2tvdw0s3jn54khce6mua7l"


def bech32_polymod(values):
    GEN = [0x3b6a57b2, 0x26508e6d, 0x1ea119fa, 0x3d4233dd, 0x2a1462b3]
    chk = 1
    for v in values:
        b = (chk >> 25)
        chk = ((chk & 0x1ffffff) << 5) ^ v
        for i in range(5):
            if (b >> i) & 1:
                chk ^= GEN[i]
    return chk


def bech32_hrp_expand(hrp):
    return [ord(x) >> 5 for x in hrp] + [0] + [ord(x) & 31 for x in hrp]


def bech32_create_checksum(hrp, data):
    values = bech32_hrp_expand(hrp) + data
    polymod = bech32_polymod(values + [0, 0, 0, 0, 0, 0]) ^ 1
    return [(polymod >> 5 * (5 - i)) & 31 for i in range(6)]


def bech32_encode(hrp, data):
    combined = data + bech32_create_checksum(hrp, data)
    return hrp + "1" + "" .join([CHARSET[d] for d in combined])


def convertbits(data, frombits, tobits, pad=True):
    acc = 0
    bits = 0
    ret = []
    maxv = (1 << tobits) - 1
    for value in data:
        acc = (acc << frombits) | value
        bits += frombits
        while bits >= tobits:
            bits -= tobits
            ret.append((acc >> bits) & maxv)
    if pad:
        if bits:
            ret.append((acc << (tobits - bits)) & maxv)
    elif bits >= frombits or ((acc << (tobits - bits)) & maxv):
        return None
    return ret


def bech32_p2wpkh_address(pubkey_hash: bytes, testnet: bool = True) -> str:
    # witness version 0 and program = 20-byte pubkey_hash
    hrp = 'tb' if testnet else 'bc'
    data = [0] + convertbits(pubkey_hash, 8, 5)
    return bech32_encode(hrp, data)


# --- main key/address functions ---
def generate_secp256k1_key() -> Tuple[bytes, bytes]:
    """Return (priv_bytes, compressed_pub_bytes)."""
    if HAS_COINCURVE:
        priv = coincurve.PrivateKey()
        priv_bytes = priv.secret  # 32 bytes
        pub = priv.public_key.format(compressed=True)
        return priv_bytes, pub
    # fallback: generate random 32 bytes
    priv_bytes = secrets.token_bytes(32)
    # derive public using ecdsa library if coincurve not available (not implemented here)
    raise RuntimeError("coincurve required for key generation in this demo")


def pubkey_hash160(pubkey_bytes: bytes) -> bytes:
    return ripemd160(sha256(pubkey_bytes))


def p2pkh_address_from_pubkey(pubkey_bytes: bytes, testnet: bool = True) -> str:
    h160 = pubkey_hash160(pubkey_bytes)
    prefix = b'\x6f' if testnet else b'\x00'
    return base58_check_encode(prefix + h160)


def p2wpkh_address_from_pubkey(pubkey_bytes: bytes, testnet: bool = True) -> str:
    h160 = pubkey_hash160(pubkey_bytes)
    return bech32_p2wpkh_address(h160, testnet=testnet)


if __name__ == '__main__':
    priv, pub = generate_secp256k1_key()
    print("Private (hex):", priv.hex())
    print("WIF (testnet):", wif_from_privkey(priv, compressed=True, testnet=True))
    print("Compressed pubkey (hex):", pub.hex())
    print("P2PKH (testnet):", p2pkh_address_from_pubkey(pub, True))
    print("P2WPKH (testnet):", p2wpkh_address_from_pubkey(pub, True))
