import base64
import os

def main():
    input_string = input("Nhập thông tin cần mã hóa: ")

    encoded_bytes = base64.b64encode(input_string.encode("utf-8"))
    encoded_string = encoded_bytes.decode("utf-8")

    data_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data.txt")
    with open(data_path, "w", encoding="utf-8") as file:
        file.write(encoded_string)

    print("Đã mã hóa và ghi vào tệp data.txt")

if __name__ == "__main__":
    main()
