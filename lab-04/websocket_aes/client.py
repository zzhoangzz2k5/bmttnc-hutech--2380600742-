import tornado.ioloop
import tornado.websocket


class AESWebSocketClient:
    def __init__(self, io_loop):
        self.io_loop = io_loop
        self.connection = None

    def start(self):
        tornado.websocket.websocket_connect(
            url="ws://localhost:8889/websocket/",
            callback=self.on_connect,
        )

    def on_connect(self, future):
        try:
            self.connection = future.result()
            print("Connected to server.")
            self.send_next_message()
        except Exception as exc:
            print(f"Connection failed: {exc}")
            self.io_loop.stop()

    def send_next_message(self):
        msg = input("Enter message ('exit' to quit): ")
        if msg == "exit":
            self.connection.close()
            self.io_loop.stop()
            return
        self.connection.write_message(msg)
        self.connection.read_message(callback=self.on_message)

    def on_message(self, future):
        encrypted_hex = future.result()
        if encrypted_hex is None:
            print("Disconnected from server.")
            self.io_loop.stop()
            return
        print(f"Encrypted (AES hex) from server: {encrypted_hex}")
        self.send_next_message()


def main():
    io_loop = tornado.ioloop.IOLoop.current()
    client = AESWebSocketClient(io_loop)
    io_loop.add_callback(client.start)
    io_loop.start()


if __name__ == "__main__":
    main()
