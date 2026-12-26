from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives import serialization

from pathlib import Path

# Keys folder
key_folder = Path("data_proxy/keys")
key_folder.mkdir(parents=True, exist_ok=True)

# Generate RSA private key
private_key = rsa.generate_private_key(
    public_exponent=65537,
    key_size=2048
)

# Save private key
private_pem = private_key.private_bytes(
    encoding=serialization.Encoding.PEM,
    format=serialization.PrivateFormat.PKCS8,
    encryption_algorithm=serialization.NoEncryption()
)

(key_folder / "private_key.pem").write_bytes(private_pem)

# Generate public key
public_key = private_key.public_key()

public_pem = public_key.public_bytes(
    encoding=serialization.Encoding.PEM,
    format=serialization.PublicFormat.SubjectPublicKeyInfo
)

(key_folder / "public_key.pem").write_bytes(public_pem)

print("RSA keys generated successfully!")
print("Private key:", key_folder / "private_key.pem")
print("Public key:", key_folder / "public_key.pem")