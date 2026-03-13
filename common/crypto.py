"""加密工具：支持 AES/RSA，用于敏感字段或请求体加密。"""
import base64
from Crypto.Cipher import AES, PKCS1_v1_5
from Crypto.PublicKey import RSA


# AES CBC 的 PKCS7 填充。
def _pad(data: bytes, block_size: int = 16) -> bytes:
    pad_len = block_size - (len(data) % block_size)
    return data + bytes([pad_len]) * pad_len


def _unpad(data: bytes) -> bytes:
    pad_len = data[-1]
    return data[:-pad_len]


# AES-CBC 加密，输出 base64。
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


# RSA 公钥加密，输出 base64。
def rsa_encrypt(plain_text: str, public_key_pem: str) -> str:
    pub_key = RSA.import_key(public_key_pem)
    cipher = PKCS1_v1_5.new(pub_key)
    encrypted = cipher.encrypt(plain_text.encode())
    return base64.b64encode(encrypted).decode()


# RSA 私钥解密，输入 base64。
def rsa_decrypt(cipher_text: str, private_key_pem: str) -> str:
    pri_key = RSA.import_key(private_key_pem)
    cipher = PKCS1_v1_5.new(pri_key)
    raw = base64.b64decode(cipher_text)
    decrypted = cipher.decrypt(raw, None)
    return decrypted.decode()
