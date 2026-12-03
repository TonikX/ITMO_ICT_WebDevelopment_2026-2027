import socket
import math

HOST = 'localhost'
PORT = 8080

server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server_socket.bind((HOST, PORT))
server_socket.listen(5)

print(f"TCP server listening on {HOST}:{PORT}")
print("Variant 4: Parallelogram area (S = base * height)")

while True:
    client_connection, client_address = server_socket.accept()
    print(f"Connection from {client_address}")
    
    try:
        data = client_connection.recv(1024).decode()
        if not data:
            continue
        
        base, height = map(float, data.split())
        area = base * height
        
        response = f"Parallelogram area: {area}"
        client_connection.sendall(response.encode())
        print(f"Calculated area: {area} for base={base}, height={height}")
        
    except Exception as e:
        error_msg = f"Error: {str(e)}"
        client_connection.sendall(error_msg.encode())
        print(error_msg)
    finally:
        client_connection.close()
