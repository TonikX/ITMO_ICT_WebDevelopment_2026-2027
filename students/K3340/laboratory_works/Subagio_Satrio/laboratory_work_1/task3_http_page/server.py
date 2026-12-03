import socket
from pathlib import Path

HOST = 'localhost'
PORT = 8080

server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server_socket.bind((HOST, PORT))
server_socket.listen(5)

print(f"HTTP server listening on http://{HOST}:{PORT}")

html_content = (Path(__file__).parent / 'index.html').read_text(encoding='utf-8')

while True:
    client_connection, client_address = server_socket.accept()
    print(f"Connection from {client_address}")
    
    request = client_connection.recv(1024).decode()
    print(f"Request:\n{request}")
    
    http_response = (
        "HTTP/1.1 200 OK\r\n"
        "Content-Type: text/html; charset=UTF-8\r\n"
        f"Content-Length: {len(html_content.encode('utf-8'))}\r\n"
        "Connection: close\r\n"
        "\r\n"
        + html_content
    )
    
    client_connection.sendall(http_response.encode('utf-8'))
    client_connection.close()
