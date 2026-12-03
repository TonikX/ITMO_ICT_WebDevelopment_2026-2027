import socket
import threading

HOST = 'localhost'
PORT = 8080

clients = {}
clients_lock = threading.Lock()

def handle_client(client_socket, address):
    username = None
    try:
        username = client_socket.recv(1024).decode().strip()
        with clients_lock:
            clients[username] = client_socket
        
        broadcast(f"[Server] {username} joined the chat", username)
        print(f"[+] {username} connected from {address}")
        
        while True:
            message = client_socket.recv(1024).decode()
            if not message:
                break
            if message.strip() == "/quit":
                break
            broadcast(f"{username}: {message}", username)
    except Exception as e:
        print(f"[-] Error with {username}: {e}")
    finally:
        if username:
            with clients_lock:
                if username in clients:
                    del clients[username]
            broadcast(f"[Server] {username} left the chat", None)
            print(f"[-] {username} disconnected")
        client_socket.close()

def broadcast(message, sender):
    with clients_lock:
        for name, sock in list(clients.items()):
            if name != sender:
                try:
                    sock.sendall(message.encode())
                except Exception:
                    pass

server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server_socket.bind((HOST, PORT))
server_socket.listen()

print(f"Chat server listening on {HOST}:{PORT}")

while True:
    client_connection, client_address = server_socket.accept()
    thread = threading.Thread(target=handle_client, args=(client_connection, client_address))
    thread.start()
