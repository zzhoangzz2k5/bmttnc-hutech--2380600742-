import sys
from PIL import Image

def decode_image(encoded_image_path):
    img = Image.open(encoded_image_path).convert("RGB")
    width, height = img.size
    raw_bytes = bytearray()
    bit_buffer = ""

    for row in range(height):
        for col in range(width):
            pixel = img.getpixel((col, row))

            for color_channel in range(3):
                bit_buffer += str(pixel[color_channel] & 1)
                if len(bit_buffer) == 8:
                    byte_val = int(bit_buffer, 2)
                    bit_buffer = ""
                    if byte_val == 0: # Kết thúc thông điệp khi gặp byte null '\0'
                        return raw_bytes.decode("utf-8", errors="replace")
                    raw_bytes.append(byte_val)

    return raw_bytes.decode("utf-8", errors="replace")

def main():
    if len(sys.argv) != 2:
        print("Usage: python decrypt.py <encoded_image_path>")
        return

    encoded_image_path = sys.argv[1]
    decoded_message = decode_image(encoded_image_path)
    print("Decoded message:", decoded_message)

if __name__ == "__main__":
    main()
