class RailFenceCipher:
    def __init__(self):
        pass

    def _rail_pattern(self, length, num_rails):
        """Trả về chỉ số hàng (rail) cho từng vị trí theo đường zigzag."""
        pattern = []
        rail = 0
        direction = 1
        for _ in range(length):
            pattern.append(rail)
            if num_rails > 1:
                if rail == 0:
                    direction = 1
                elif rail == num_rails - 1:
                    direction = -1
                rail += direction
        return pattern

    def rail_fence_encrypt(self, plain_text, num_rails):
        num_rails = int(num_rails)
        if num_rails <= 1:
            return plain_text
        pattern = self._rail_pattern(len(plain_text), num_rails)
        rails = [[] for _ in range(num_rails)]
        for char, rail in zip(plain_text, pattern):
            rails[rail].append(char)
        return "".join("".join(r) for r in rails)

    def rail_fence_decrypt(self, cipher_text, num_rails):
        num_rails = int(num_rails)
        if num_rails <= 1:
            return cipher_text
        pattern = self._rail_pattern(len(cipher_text), num_rails)
        # Số ký tự trên mỗi hàng
        counts = [pattern.count(r) for r in range(num_rails)]
        rails = []
        start = 0
        for c in counts:
            rails.append(list(cipher_text[start:start + c]))
            start += c
        positions = [0] * num_rails
        result = []
        for rail in pattern:
            result.append(rails[rail][positions[rail]])
            positions[rail] += 1
        return "".join(result)
