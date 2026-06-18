import sys
import os
import base64

from PyQt5 import uic
from PyQt5.QtWidgets import (
    QApplication,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QTextEdit,
    QPlainTextEdit
)

from cryptography.hazmat.primitives.asymmetric import rsa as crypto_rsa
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives import hashes, serialization


class RSAApp(QMainWindow):
    def __init__(self):
        super().__init__()

        ui_path = os.path.join(os.path.dirname(__file__), "rsa.ui")
        uic.loadUi(ui_path, self)

        self.private_key = None
        self.public_key = None

        self.setup_text_boxes()
        self.setup_buttons()

    def setup_text_boxes(self):
        text_boxes = self.findChildren(QTextEdit) + self.findChildren(QPlainTextEdit)

        # Sắp xếp các ô theo vị trí trên giao diện: trên xuống dưới, trái sang phải
        text_boxes = sorted(
            text_boxes,
            key=lambda box: (box.geometry().y(), box.geometry().x())
        )

        if len(text_boxes) < 4:
            QMessageBox.critical(
                self,
                "Lỗi UI",
                "Không tìm đủ 4 ô nhập/xuất trong rsa.ui. Cần có Plain Text, Cipher Text, Sign, Verify."
            )
            return

        self.txtPlain = text_boxes[0]
        self.txtSign = text_boxes[1]
        self.txtCipher = text_boxes[2]
        self.txtVerify = text_boxes[3]

    def setup_buttons(self):
        buttons = self.findChildren(QPushButton)

        for button in buttons:
            text = button.text().strip().lower()

            if text == "encrypt":
                button.clicked.connect(self.encrypt_text)

            elif text == "decrypt":
                button.clicked.connect(self.decrypt_text)

            elif text == "generate":
                button.clicked.connect(self.generate_keys)

            elif text == "sign":
                button.clicked.connect(self.sign_text)

            elif text == "verify":
                button.clicked.connect(self.verify_signature)

    def set_text(self, widget, value):
        if isinstance(widget, QTextEdit):
            widget.setPlainText(value)
        else:
            widget.setPlainText(value)

    def get_text(self, widget):
        return widget.toPlainText().strip()

    def generate_keys(self):
        try:
            self.private_key = crypto_rsa.generate_private_key(
                public_exponent=65537,
                key_size=2048
            )

            self.public_key = self.private_key.public_key()

            key_dir = os.path.join(os.path.dirname(__file__), "..", "rsa", "keys")
            os.makedirs(key_dir, exist_ok=True)

            private_pem = self.private_key.private_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PrivateFormat.PKCS8,
                encryption_algorithm=serialization.NoEncryption()
            )

            public_pem = self.public_key.public_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PublicFormat.SubjectPublicKeyInfo
            )

            with open(os.path.join(key_dir, "private_key.pem"), "wb") as f:
                f.write(private_pem)

            with open(os.path.join(key_dir, "public_key.pem"), "wb") as f:
                f.write(public_pem)

            QMessageBox.information(
                self,
                "Thông báo",
                "Tạo khóa RSA thành công.\nKhóa đã lưu trong thư mục Cau3/rsa/keys."
            )

        except Exception as e:
            QMessageBox.critical(self, "Lỗi Generate", str(e))

    def check_keys(self):
        if self.private_key is None or self.public_key is None:
            QMessageBox.warning(
                self,
                "Thông báo",
                "Bạn cần bấm Generate để tạo khóa RSA trước."
            )
            return False

        return True

    def encrypt_text(self):
        try:
            if not self.check_keys():
                return

            plain_text = self.get_text(self.txtPlain)

            if plain_text == "":
                QMessageBox.warning(self, "Thông báo", "Vui lòng nhập Plain Text.")
                return

            cipher_bytes = self.public_key.encrypt(
                plain_text.encode("utf-8"),
                padding.OAEP(
                    mgf=padding.MGF1(algorithm=hashes.SHA256()),
                    algorithm=hashes.SHA256(),
                    label=None
                )
            )

            cipher_text = base64.b64encode(cipher_bytes).decode("utf-8")
            self.set_text(self.txtCipher, cipher_text)

            QMessageBox.information(self, "Thông báo", "Mã hóa RSA thành công.")

        except Exception as e:
            QMessageBox.critical(self, "Lỗi Encrypt", str(e))

    def decrypt_text(self):
        try:
            if not self.check_keys():
                return

            cipher_text = self.get_text(self.txtCipher)

            if cipher_text == "":
                QMessageBox.warning(self, "Thông báo", "Vui lòng mã hóa trước hoặc nhập Cipher Text.")
                return

            cipher_bytes = base64.b64decode(cipher_text)

            plain_bytes = self.private_key.decrypt(
                cipher_bytes,
                padding.OAEP(
                    mgf=padding.MGF1(algorithm=hashes.SHA256()),
                    algorithm=hashes.SHA256(),
                    label=None
                )
            )

            plain_text = plain_bytes.decode("utf-8")
            self.set_text(self.txtPlain, plain_text)

            QMessageBox.information(self, "Thông báo", "Giải mã RSA thành công.")

        except Exception as e:
            QMessageBox.critical(self, "Lỗi Decrypt", str(e))

    def sign_text(self):
        try:
            if not self.check_keys():
                return

            plain_text = self.get_text(self.txtPlain)

            if plain_text == "":
                QMessageBox.warning(self, "Thông báo", "Vui lòng nhập Plain Text để ký.")
                return

            signature = self.private_key.sign(
                plain_text.encode("utf-8"),
                padding.PSS(
                    mgf=padding.MGF1(hashes.SHA256()),
                    salt_length=padding.PSS.MAX_LENGTH
                ),
                hashes.SHA256()
            )

            signature_text = base64.b64encode(signature).decode("utf-8")
            self.set_text(self.txtSign, signature_text)

            QMessageBox.information(self, "Thông báo", "Ký dữ liệu thành công.")

        except Exception as e:
            QMessageBox.critical(self, "Lỗi Sign", str(e))

    def verify_signature(self):
        try:
            if not self.check_keys():
                return

            plain_text = self.get_text(self.txtPlain)
            signature_text = self.get_text(self.txtSign)

            if plain_text == "":
                QMessageBox.warning(self, "Thông báo", "Vui lòng nhập Plain Text để xác thực.")
                return

            if signature_text == "":
                QMessageBox.warning(self, "Thông báo", "Vui lòng bấm Sign trước để tạo chữ ký.")
                return

            signature = base64.b64decode(signature_text)

            self.public_key.verify(
                signature,
                plain_text.encode("utf-8"),
                padding.PSS(
                    mgf=padding.MGF1(hashes.SHA256()),
                    salt_length=padding.PSS.MAX_LENGTH
                ),
                hashes.SHA256()
            )

            self.set_text(self.txtVerify, "Xác thực chữ ký thành công. Dữ liệu hợp lệ.")
            QMessageBox.information(self, "Thông báo", "Verify thành công.")

        except Exception:
            self.set_text(self.txtVerify, "Xác thực thất bại. Dữ liệu hoặc chữ ký không hợp lệ.")
            QMessageBox.critical(self, "Lỗi Verify", "Xác thực chữ ký thất bại.")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = RSAApp()
    window.show()
    sys.exit(app.exec_())