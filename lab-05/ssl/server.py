import os
import socket
import ssl
import threading

# Thông tin server
server_address = ('localhost', 12345)
base_dir = os.path.dirname(os.path.abspath(__file__))
cert_file = os.path.join(base_dir, "certificates", "server-cert.crt")
key_file = os.path.join(base_dir, "certificates", "server-key.key")

# Danh sách các client đã kết nối
clients = []
clients_lock = threading.Lock()

def handle_client(client_socket):
    # Thêm client vào danh sách
    peer = client_socket.getpeername()
    with clients_lock:
        clients.append(client_socket)

    print("Đã kết nối với:", peer)

    try:
        # Nhận và gửi dữ liệu
        while True:
            data = client_socket.recv(1024)
            if not data:
                break
            print("Nhận:", data.decode('utf-8', errors='replace'))

            # Gửi dữ liệu đến tất cả các client khác
            with clients_lock:
                targets = list(clients)
            for client in targets:
                if client != client_socket:
                    try:
                        client.send(data)
                    except Exception:
                        with clients_lock:
                            if client in clients:
                                clients.remove(client)
    except Exception:
        pass
    finally:
        print("Đã ngắt kết nối:", peer)
        with clients_lock:
            if client_socket in clients:
                clients.remove(client_socket)
        client_socket.close()

# Tạo SSL context một lần trước khi lắng nghe
context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
context.load_cert_chain(certfile=cert_file, keyfile=key_file)

# Tạo socket server
server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
server_socket.bind(server_address)
server_socket.listen(5)

print("Server đang chờ kết nối...")

# Lắng nghe các kết nối
while True:
    client_socket, client_address = server_socket.accept()

    try:
        # Thiết lập kết nối SSL
        ssl_socket = context.wrap_socket(client_socket, server_side=True)
    except ssl.SSLError as e:
        print("Lỗi SSL handshake:", e)
        client_socket.close()
        continue

    # Bắt đầu một luồng xử lý cho mỗi client
    client_thread = threading.Thread(target=handle_client, args=(ssl_socket,), daemon=True)
    client_thread.start()
