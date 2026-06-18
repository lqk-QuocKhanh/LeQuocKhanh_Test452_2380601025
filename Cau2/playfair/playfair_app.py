import sys
import os
from PyQt5 import uic
from PyQt5.QtWidgets import QApplication, QMainWindow, QMessageBox


class PlayFairApp(QMainWindow):
    def __init__(self):
        super().__init__()

        ui_path = os.path.join(os.path.dirname(__file__), "playfair.ui")
        uic.loadUi(ui_path, self)

        self.btnEncrypt.clicked.connect(self.encrypt_text)
        self.btnDecrypt.clicked.connect(self.decrypt_text)
        self.btnMatrix.clicked.connect(self.show_matrix)
        self.btnCopy.clicked.connect(self.copy_result_to_input)
        self.btnClear.clicked.connect(self.clear_all)

    def prepare_text(self, text):
        text = text.upper().replace("J", "I")
        result = ""

        for char in text:
            if char.isalpha():
                result += char

        return result

    def generate_matrix(self, key):
        key = self.prepare_text(key)
        alphabet = "ABCDEFGHIKLMNOPQRSTUVWXYZ"
        matrix_chars = []

        for char in key:
            if char not in matrix_chars:
                matrix_chars.append(char)

        for char in alphabet:
            if char not in matrix_chars:
                matrix_chars.append(char)

        matrix = []

        for i in range(0, 25, 5):
            matrix.append(matrix_chars[i:i + 5])

        return matrix

    def find_position(self, matrix, char):
        for row in range(5):
            for col in range(5):
                if matrix[row][col] == char:
                    return row, col

        return None

    def split_pairs(self, text):
        text = self.prepare_text(text)
        pairs = []
        i = 0

        while i < len(text):
            char1 = text[i]

            if i + 1 < len(text):
                char2 = text[i + 1]

                if char1 == char2:
                    pairs.append(char1 + "X")
                    i += 1
                else:
                    pairs.append(char1 + char2)
                    i += 2
            else:
                pairs.append(char1 + "X")
                i += 1

        return pairs

    def playfair_encrypt(self, plaintext, key):
        matrix = self.generate_matrix(key)
        pairs = self.split_pairs(plaintext)
        cipher_text = ""

        for pair in pairs:
            char1 = pair[0]
            char2 = pair[1]

            row1, col1 = self.find_position(matrix, char1)
            row2, col2 = self.find_position(matrix, char2)

            if row1 == row2:
                cipher_text += matrix[row1][(col1 + 1) % 5]
                cipher_text += matrix[row2][(col2 + 1) % 5]

            elif col1 == col2:
                cipher_text += matrix[(row1 + 1) % 5][col1]
                cipher_text += matrix[(row2 + 1) % 5][col2]

            else:
                cipher_text += matrix[row1][col2]
                cipher_text += matrix[row2][col1]

        return cipher_text

    def playfair_decrypt(self, ciphertext, key):
        matrix = self.generate_matrix(key)
        ciphertext = self.prepare_text(ciphertext)

        if len(ciphertext) % 2 != 0:
            ciphertext += "X"

        plain_text = ""

        for i in range(0, len(ciphertext), 2):
            char1 = ciphertext[i]
            char2 = ciphertext[i + 1]

            row1, col1 = self.find_position(matrix, char1)
            row2, col2 = self.find_position(matrix, char2)

            if row1 == row2:
                plain_text += matrix[row1][(col1 - 1) % 5]
                plain_text += matrix[row2][(col2 - 1) % 5]

            elif col1 == col2:
                plain_text += matrix[(row1 - 1) % 5][col1]
                plain_text += matrix[(row2 - 1) % 5][col2]

            else:
                plain_text += matrix[row1][col2]
                plain_text += matrix[row2][col1]

        return plain_text

    def encrypt_text(self):
        text = self.txtInput.toPlainText().strip()
        key = self.txtKey.text().strip()

        if text == "":
            QMessageBox.warning(self, "Thông báo", "Vui lòng nhập nội dung cần mã hóa")
            return

        if key == "":
            QMessageBox.warning(self, "Thông báo", "Vui lòng nhập khóa")
            return

        result = self.playfair_encrypt(text, key)
        self.txtOutput.setPlainText(result)

    def decrypt_text(self):
        text = self.txtInput.toPlainText().strip()
        key = self.txtKey.text().strip()

        if text == "":
            QMessageBox.warning(self, "Thông báo", "Vui lòng nhập nội dung cần giải mã")
            return

        if key == "":
            QMessageBox.warning(self, "Thông báo", "Vui lòng nhập khóa")
            return

        result = self.playfair_decrypt(text, key)
        self.txtOutput.setPlainText(result)

    def show_matrix(self):
        key = self.txtKey.text().strip()

        if key == "":
            QMessageBox.warning(self, "Thông báo", "Vui lòng nhập khóa")
            return

        matrix = self.generate_matrix(key)

        result = "Ma trận PlayFair:\n\n"

        for row in matrix:
            result += "  ".join(row) + "\n"

        self.txtOutput.setPlainText(result)

    def copy_result_to_input(self):
        result = self.txtOutput.toPlainText().strip()

        if result == "":
            QMessageBox.warning(self, "Thông báo", "Chưa có kết quả để copy")
            return

        self.txtInput.setPlainText(result)

    def clear_all(self):
        self.txtKey.clear()
        self.txtInput.clear()
        self.txtOutput.clear()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = PlayFairApp()
    window.show()
    sys.exit(app.exec_())