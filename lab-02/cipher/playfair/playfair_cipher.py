class PlayfairCipher:
    def __init__(self):
        pass

    def create_playfair_matrix(self, key):
        """Tạo ma trận 5x5 từ khóa (J được gộp vào I)."""
        key = key.replace("J", "I").upper()
        seen = []
        for char in key + "ABCDEFGHIKLMNOPQRSTUVWXYZ":
            if char.isalpha() and char not in seen:
                seen.append(char)
        return [seen[i:i + 5] for i in range(0, 25, 5)]

    def find_letter_coords(self, matrix, letter):
        for row in range(5):
            for col in range(5):
                if matrix[row][col] == letter:
                    return row, col
        return None

    def _prepare(self, text):
        return "".join(c for c in text.upper().replace("J", "I") if c.isalpha())

    def playfair_encrypt(self, plain_text, matrix):
        plain_text = self._prepare(plain_text)
        # Chia cặp, chèn X giữa hai ký tự trùng nhau
        pairs = []
        i = 0
        while i < len(plain_text):
            a = plain_text[i]
            b = plain_text[i + 1] if i + 1 < len(plain_text) else "X"
            if a == b:
                pairs.append(a + "X")
                i += 1
            else:
                pairs.append(a + b)
                i += 2

        encrypted_text = ""
        for pair in pairs:
            r1, c1 = self.find_letter_coords(matrix, pair[0])
            r2, c2 = self.find_letter_coords(matrix, pair[1])
            if r1 == r2:
                encrypted_text += matrix[r1][(c1 + 1) % 5] + matrix[r2][(c2 + 1) % 5]
            elif c1 == c2:
                encrypted_text += matrix[(r1 + 1) % 5][c1] + matrix[(r2 + 1) % 5][c2]
            else:
                encrypted_text += matrix[r1][c2] + matrix[r2][c1]
        return encrypted_text

    def playfair_decrypt(self, cipher_text, matrix):
        cipher_text = self._prepare(cipher_text)
        decrypted_text = ""
        for i in range(0, len(cipher_text) - 1, 2):
            r1, c1 = self.find_letter_coords(matrix, cipher_text[i])
            r2, c2 = self.find_letter_coords(matrix, cipher_text[i + 1])
            if r1 == r2:
                decrypted_text += matrix[r1][(c1 - 1) % 5] + matrix[r2][(c2 - 1) % 5]
            elif c1 == c2:
                decrypted_text += matrix[(r1 - 1) % 5][c1] + matrix[(r2 - 1) % 5][c2]
            else:
                decrypted_text += matrix[r1][c2] + matrix[r2][c1]

        # Loại bỏ ký tự X chèn giữa hai ký tự giống nhau và X đệm cuối
        banned_x = ""
        for i in range(len(decrypted_text)):
            if (
                decrypted_text[i] == "X"
                and 0 < i < len(decrypted_text) - 1
                and decrypted_text[i - 1] == decrypted_text[i + 1]
            ):
                continue
            banned_x += decrypted_text[i]
        if banned_x.endswith("X"):
            banned_x = banned_x[:-1]
        return banned_x
