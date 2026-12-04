class TranspositionCipher:
    def __init__(self):
        pass

    def encrypt(self, text, key):
        """Columnar transposition: đọc theo từng cột của ma trận có `key` cột."""
        key = int(key)
        if key <= 0:
            raise ValueError("key must be positive")
        return "".join(text[col::key] for col in range(key))

    def decrypt(self, text, key):
        key = int(key)
        if key <= 0:
            raise ValueError("key must be positive")
        n = len(text)
        base, extra = divmod(n, key)
        # Cột i có base + 1 ký tự nếu i < extra, ngược lại base ký tự
        lengths = [base + (1 if i < extra else 0) for i in range(key)]
        columns = []
        start = 0
        for length in lengths:
            columns.append(text[start:start + length])
            start += length
        result = []
        for row in range(base + 1):
            for col in range(key):
                if row < len(columns[col]):
                    result.append(columns[col][row])
        return "".join(result)
