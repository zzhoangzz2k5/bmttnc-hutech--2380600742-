import tornado.ioloop
import tornado.web
import tornado.websocket
from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes
from Crypto.Util.Padding import pad

AES_KEY = get_random_bytes(16)


def encrypt_aes(message: str) -> str:
    cipher = AES.new(AES_KEY, AES.MODE_CBC)
    ciphertext = cipher.encrypt(pad(message.encode("utf-8"), AES.block_size))
    return (cipher.iv + ciphertext).hex()


class AESWebSocketServer(tornado.websocket.WebSocketHandler):
    def open(self):
        print("Client connected")

    def on_message(self, message):
        print(f"Received from client: {message}")
        encrypted_hex = encrypt_aes(message)
        self.write_message(encrypted_hex)

    def on_close(self):
        print("Client disconnected")


def main():
    app = tornado.web.Application([(r"/websocket/", AESWebSocketServer)])
    app.listen(8889)
    print("WebSocket AES Server listening on ws://localhost:8889/websocket/")
    tornado.ioloop.IOLoop.current().start()


if __name__ == "__main__":
    main()
