"""Simple library wrappers for ECC operations using 'cryptography' and 'coincurve'.

Provides:
- generate keypairs
- ECDSA sign/verify
- ECDH shared secret

Supported backends:
- cryptography (SECP256R1)
- coincurve (secp256k1) -- optional

Usage examples (from shell):
    python3 -c "from lib_ecc import demo; demo()"

Note: requires packages from requirements.txt (cryptography, coincurve optional).
"""
from __future__ import annotations

import secrets
from typing import Optional

try:
    from cryptography.hazmat.primitives.asymmetric import ec
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import utils as asym_utils
    from cryptography.hazmat.primitives.kdf.hkdf import HKDF
    from cryptography.hazmat.backends import default_backend
    from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat
except Exception:
    raise

try:
    import coincurve
    _HAS_COINCURVE = True
except Exception:
    coincurve = None
    _HAS_COINCURVE = False


### Cryptography (SECP256R1) wrapper ###

def crypto_generate_secp256r1_key() -> ec.EllipticCurvePrivateKey:
    return ec.generate_private_key(ec.SECP256R1(), backend=default_backend())


def crypto_serialize_public(pub: ec.EllipticCurvePublicKey) -> bytes:
    return pub.public_bytes(Encoding.X962, PublicFormat.UncompressedPoint)


def crypto_sign(private_key: ec.EllipticCurvePrivateKey, data: bytes) -> bytes:
    return private_key.sign(data, ec.ECDSA(hashes.SHA256()))


def crypto_verify(public_key: ec.EllipticCurvePublicKey, signature: bytes, data: bytes) -> bool:
    try:
        public_key.verify(signature, data, ec.ECDSA(hashes.SHA256()))
        return True
    except Exception:
        return False


def crypto_compute_ecdh(private_key: ec.EllipticCurvePrivateKey, peer_public_bytes: bytes) -> bytes:
    peer_pub = ec.EllipticCurvePublicKey.from_encoded_point(ec.SECP256R1(), peer_public_bytes)
    shared = private_key.exchange(ec.ECDH(), peer_pub)
    hkdf = HKDF(algorithm=hashes.SHA256(), length=32, salt=None, info=b'ecdh-shared', backend=default_backend())
    return hkdf.derive(shared)


### Coincurve (secp256k1) wrapper ###

def coincurve_generate_key() -> Optional[coincurve.PrivateKey]:
    if not _HAS_COINCURVE:
        return None
    return coincurve.PrivateKey()


def coincurve_sign(priv: coincurve.PrivateKey, data: bytes) -> bytes:
    return priv.sign(data)


def coincurve_verify(pub_bytes: bytes, signature: bytes, data: bytes) -> bool:
    if not _HAS_COINCURVE:
        return False
    pub = coincurve.PublicKey(pub_bytes)
    try:
        return pub.verify(signature, data)
    except Exception:
        return False


def coincurve_ecdh(priv: coincurve.PrivateKey, peer_pub_bytes: bytes) -> bytes:
    if not _HAS_COINCURVE:
        raise RuntimeError("coincurve not available")
    return priv.ecdh(peer_pub_bytes)


def demo() -> None:
    msg = b"hello world"
    print("=== cryptography (SECP256R1) demo ===")
    sk = crypto_generate_secp256r1_key()
    pk = sk.public_key()
    sig = crypto_sign(sk, msg)
    print("Signature len:", len(sig), "verify OK:", crypto_verify(pk, sig, msg))
    pk_bytes = crypto_serialize_public(pk)
    sk2 = crypto_generate_secp256r1_key()
    print("ECDH derived length:", len(crypto_compute_ecdh(sk2, pk_bytes)))

    if _HAS_COINCURVE:
        print("=== coincurve (secp256k1) demo ===")
        priv = coincurve_generate_key()
        pub = priv.public_key.format(compressed=False)
        sig2 = priv.sign(msg)
        print("coincurve verify:", coincurve_verify(pub, sig2, msg))
        peer = coincurve_generate_key()
        shared = priv.ecdh(peer.public_key.format())
        print("coincurve ecdh len:", len(shared))
    else:
        print("coincurve not installed; skipping coincurve demo")


if __name__ == "__main__":
    demo()
