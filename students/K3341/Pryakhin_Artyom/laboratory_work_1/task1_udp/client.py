import socket

SERVER_HOST = "127.0.0.1"
SERVER_PORT = 5001
TIMEOUT = 5

def main():
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as client:
        client.settimeout(TIMEOUT)
        client.sendto("Hello, server".encode("utf-8"), (SERVER_HOST, SERVER_PORT))
        try:
            data, server_address = client.recvfrom(1024)
            print(f"Ответ сервера {server_address}: {data.decode('utf-8')}")
        except socket.timeout:
            print("Сервер не ответил за отведённое время.")

if __name__ == "__main__":
    main()
