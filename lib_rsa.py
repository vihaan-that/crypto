"""RSA utilities: key generation, OAEP encrypt/decrypt, PSS sign/verify using cryptography.

Usage example:
    python3 -c "from lib_rsa import demo; demo()"
"""
from __future__ import annotations

from typing import Tuple
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.backends import default_backend


def generate_rsa_key(key_size: int = 2048) -> rsa.RSAPrivateKey:
    return rsa.generate_private_key(public_exponent=65537, key_size=key_size, backend=default_backend())


def rsa_oaep_encrypt(public_key: rsa.RSAPublicKey, plaintext: bytes) -> bytes:
    return public_key.encrypt(plaintext, padding.OAEP(mgf=padding.MGF1(algorithm=hashes.SHA256()), algorithm=hashes.SHA256(), label=None))


def rsa_oaep_decrypt(private_key: rsa.RSAPrivateKey, ciphertext: bytes) -> bytes:
    return private_key.decrypt(ciphertext, padding.OAEP(mgf=padding.MGF1(algorithm=hashes.SHA256()), algorithm=hashes.SHA256(), label=None))


def rsa_pss_sign(private_key: rsa.RSAPrivateKey, data: bytes) -> bytes:
    return private_key.sign(data, padding.PSS(mgf=padding.MGF1(hashes.SHA256()), salt_length=padding.PSS.MAX_LENGTH), hashes.SHA256())


def rsa_pss_verify(public_key: rsa.RSAPublicKey, signature: bytes, data: bytes) -> bool:
    try:
        public_key.verify(signature, data, padding.PSS(mgf=padding.MGF1(hashes.SHA256()), salt_length=padding.PSS.MAX_LENGTH), hashes.SHA256())
        return True
    except Exception:
        return False


def demo() -> None:
    msg = b"hello rsa"
    sk = generate_rsa_key(2048)
    pk = sk.public_key()
    ct = rsa_oaep_encrypt(pk, msg)
    pt = rsa_oaep_decrypt(sk, ct)
    sig = rsa_pss_sign(sk, msg)
    ok = rsa_pss_verify(pk, sig, msg)
    print("Encrypt/decrypt OK:", pt == msg, "PSS verify OK:", ok)


if __name__ == "__main__":
    demo()
