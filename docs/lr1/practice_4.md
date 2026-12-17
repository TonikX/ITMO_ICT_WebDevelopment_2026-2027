# Практическое задание 4. Многопользовательский чат

**Задача:** Создать TCP-сервер, обслуживающий нескольких клиентов одновременно, с рассылкой сообщений всем участникам через модуль `threading`.

## Сервер (`server.py`)
```python
import socket
import threading

clients = []

def broadcast(message, sender_socket):
    for client in clients:
        if client != sender_socket:
            try:
                client.send(message)
            except:
                clients.remove(client)

def handle_client(client_socket):
    while True:
        try:
            message = client_socket.recv(1024)
            if not message:
                break
            broadcast(message, client_socket)
        except:
            break
            
    if client_socket in clients:
        clients.remove(client_socket)
    client_socket.close()

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind(('127.0.0.1', 9090))
server.listen()

while True:
    client_socket, addr = server.accept()
    clients.append(client_socket)
    
    thread = threading.Thread(target=handle_client, args=(client_socket,))
    thread.start()
```

## Клиент (`client.py`)
```python
import socket
import threading
import os

def receive_messages(sock):
    while True:
        try:
            message = sock.recv(1024).decode('utf-8')
            if not message:
                break
            print(f"\n{message}")
        except:
            break

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client.connect(('127.0.0.1', 9090))

name = input("Введите ваше имя: ")

thread = threading.Thread(target=receive_messages, args=(client,))
thread.start()

while True:
    msg = input()
    
    if msg.lower() == 'exit':
        client.close()
        os._exit(0)
        
    full_message = f"{name}: {msg}"
    client.send(full_message.encode('utf-8'))
```
## Результаты работы
![Результат работы Чата](imgs/client1pw4.png)
![Результат работы Чата](imgs/client2pw4.png)

