import base64
import os

def main():
    try:
        data_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data.txt")
        with open(data_path, "r", encoding="utf-8") as file:
            encoded_string = file.read().strip()

        decoded_bytes = base64.b64decode(encoded_string)
        decoded_string = decoded_bytes.decode("utf-8")

        print("Chuỗi sau khi giải mã:", decoded_string)
    except Exception as e:
        print("Lỗi:", e)

if __name__ == "__main__":
    main()
