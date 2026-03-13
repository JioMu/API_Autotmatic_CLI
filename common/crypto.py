import base64
from Crypto.Cipher import AES, PKCS1_v1_5
from Crypto.PublicKey import RSA


# PKCS7 padding for AES CBC.
def _pad(data: bytes, block_size: int = 16) -> bytes:
    pad_len = block_size - (len(data) % block_size)
    return data + bytes([pad_len]) * pad_len


def _unpad(data: bytes) -> bytes:
    pad_len = data[-1]
    return data[:-pad_len]


# AES-CBC encryption with base64 output.
def aes_encrypt(plain_text: str, key: str, iv: str) -> str:
    key_bytes = key.encode()
    iv_bytes = iv.encode()
    cipher = AES.new(key_bytes, AES.MODE_CBC, iv_bytes)
    padded = _pad(plain_text.encode())
    encrypted = cipher.encrypt(padded)
    return base64.b64encode(encrypted).decode()


def aes_decrypt(cipher_text: str, key: str, iv: str) -> str:
    key_bytes = key.encode()
    iv_bytes = iv.encode()
    cipher = AES.new(key_bytes, AES.MODE_CBC, iv_bytes)
    raw = base64.b64decode(cipher_text)
    plain = cipher.decrypt(raw)
    return _unpad(plain).decode()


# RSA encryption using public key.
def rsa_encrypt(plain_text: str, public_key_pem: str) -> str:
    pub_key = RSA.import_key(public_key_pem)
    cipher = PKCS1_v1_5.new(pub_key)
    encrypted = cipher.encrypt(plain_text.encode())
    return base64.b64encode(encrypted).decode()


# RSA decryption using private key.
def rsa_decrypt(cipher_text: str, private_key_pem: str) -> str:
    pri_key = RSA.import_key(private_key_pem)
    cipher = PKCS1_v1_5.new(pri_key)
    raw = base64.b64decode(cipher_text)
    decrypted = cipher.decrypt(raw, None)
    return decrypted.decode()
