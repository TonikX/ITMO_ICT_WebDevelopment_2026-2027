import socket

HOST = "0.0.0.0"
PORT = 5001
BUFFER_SIZE = 1024

def main():
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as server:
        server.bind((HOST, PORT))
        print(f"UDP-сервер запущен на {HOST}:{PORT}")
        while True:
            data, client_address = server.recvfrom(BUFFER_SIZE)
            message = data.decode("utf-8")
            print(f"{client_address}: {message}")
            if message == "Hello, server":
                server.sendto("Hello, client".encode("utf-8"), client_address)

if __name__ == "__main__":
    main()
