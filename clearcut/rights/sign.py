from __future__ import annotations
from pathlib import Path

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from clearcut.config import app_data_dir

_KEY_PATH = app_data_dir() / "signing_key.pem"
_PUB_PATH = app_data_dir() / "signing_key.pub"


def _load_or_create() -> Ed25519PrivateKey:
    if _KEY_PATH.exists():
        return serialization.load_pem_private_key(_KEY_PATH.read_bytes(), password=None)
    key = Ed25519PrivateKey.generate()
    _KEY_PATH.write_bytes(key.private_bytes(
        serialization.Encoding.PEM,
        serialization.PrivateFormat.PKCS8,
        serialization.NoEncryption(),
    ))
    _KEY_PATH.chmod(0o600)
    _PUB_PATH.write_bytes(key.public_key().public_bytes(
        serialization.Encoding.PEM,
        serialization.PublicFormat.SubjectPublicKeyInfo,
    ))
    return key


def sign(data: bytes) -> bytes:
    return _load_or_create().sign(data)


def verify(data: bytes, sig: bytes, pub_pem: bytes) -> bool:
    try:
        pub = serialization.load_pem_public_key(pub_pem)
        pub.verify(sig, data)
        return True
    except Exception:
        return False


def public_key_pem() -> str:
    _load_or_create()
    return _PUB_PATH.read_text(encoding="utf-8")
