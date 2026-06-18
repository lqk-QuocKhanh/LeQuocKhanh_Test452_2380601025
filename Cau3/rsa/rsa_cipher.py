import os
import rsa
import base64


class RSACipher:
    def __init__(self):
        # Thư mục hiện tại của rsa_cipher.py
        base_dir = os.path.dirname(os.path.abspath(__file__))

        # cipher/rsa/keys
        self.key_dir = os.path.join(base_dir, "keys")

        self.public_key_path = os.path.join(
            self.key_dir,
            "publicKey.pem"
        )

        self.private_key_path = os.path.join(
            self.key_dir,
            "privateKey.pem"
        )

        os.makedirs(self.key_dir, exist_ok=True)

    def generate_keys(self):
        public_key, private_key = rsa.newkeys(1024)

        with open(self.public_key_path, "wb") as f:
            f.write(public_key.save_pkcs1("PEM"))

        with open(self.private_key_path, "wb") as f:
            f.write(private_key.save_pkcs1("PEM"))

        print("Keys generated successfully")
        print("Public Key :", self.public_key_path)
        print("Private Key:", self.private_key_path)

        return True

    def load_keys(self):
        if not os.path.exists(self.public_key_path):
            raise FileNotFoundError(
                f"Public key not found: {self.public_key_path}"
            )

        if not os.path.exists(self.private_key_path):
            raise FileNotFoundError(
                f"Private key not found: {self.private_key_path}"
            )

        with open(self.public_key_path, "rb") as f:
            public_key = rsa.PublicKey.load_pkcs1(f.read())

        with open(self.private_key_path, "rb") as f:
            private_key = rsa.PrivateKey.load_pkcs1(f.read())

        return private_key, public_key

    def encrypt(self, message, public_key):
        encrypted = rsa.encrypt(
            message.encode("utf-8"),
            public_key
        )

        return base64.b64encode(
            encrypted
        ).decode("utf-8")

    def decrypt(self, ciphertext, private_key):
        try:
            encrypted_data = base64.b64decode(ciphertext)

            decrypted = rsa.decrypt(
                encrypted_data,
                private_key
            )

            return decrypted.decode("utf-8")

        except Exception:
            return False

    def sign(self, message, private_key):
        signature = rsa.sign(
            message.encode("utf-8"),
            private_key,
            "SHA-1"
        )

        return base64.b64encode(
            signature
        ).decode("utf-8")

    def verify(self, message, signature, public_key):
        try:
            signature_data = base64.b64decode(signature)

            result = rsa.verify(
                message.encode("utf-8"),
                signature_data,
                public_key
            )

            return result == "SHA-1"

        except Exception:
            return False