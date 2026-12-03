import socket
from urllib.parse import unquote_plus

HOST = 'localhost'
PORT = 8080

grades = {}

server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server_socket.bind((HOST, PORT))
server_socket.listen(5)

print(f"Web server listening on http://{HOST}:{PORT}")

def recv_request(client_socket):
    """Прочитать запрос целиком: заголовки и тело согласно Content-Length."""
    data = b''
    while b'\r\n\r\n' not in data:
        chunk = client_socket.recv(4096)
        if not chunk:
            break
        data += chunk

    if b'\r\n\r\n' not in data:
        return data.decode('utf-8', errors='replace')

    raw_headers, raw_body = data.split(b'\r\n\r\n', 1)

    content_length = 0
    for line in raw_headers.decode('utf-8', errors='replace').split('\r\n')[1:]:
        if ':' in line:
            name, value = line.split(':', 1)
            if name.strip().lower() == 'content-length':
                try:
                    content_length = int(value.strip())
                except ValueError:
                    content_length = 0
                break

    while len(raw_body) < content_length:
        chunk = client_socket.recv(4096)
        if not chunk:
            break
        raw_body += chunk

    return (raw_headers + b'\r\n\r\n' + raw_body).decode('utf-8', errors='replace')

def parse_request(request):
    lines = request.split('\r\n')
    request_line = lines[0]
    parts = request_line.split(' ')
    method = parts[0]
    path = parts[1] if len(parts) > 1 else '/'
    
    body = ''
    if '\r\n\r\n' in request:
        body = request.split('\r\n\r\n', 1)[1]
    
    return method, path, body

def render_grades_page():
    html = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Grade Journal</title>
    <style>
        body { font-family: Arial, sans-serif; max-width: 600px; margin: 40px auto; padding: 0 20px; }
        h1 { color: #333; }
        table { width: 100%; border-collapse: collapse; margin-top: 20px; }
        th, td { border: 1px solid #ddd; padding: 8px 12px; text-align: left; }
        th { background-color: #4CAF50; color: white; }
        tr:nth-child(even) { background-color: #f2f2f2; }
        .empty { color: #999; font-style: italic; }
        form { margin-top: 30px; }
        label { display: block; margin-top: 10px; font-weight: bold; }
        input { padding: 6px; width: 250px; margin-top: 4px; }
        button { margin-top: 15px; padding: 8px 20px; background: #4CAF50; color: white; border: none; cursor: pointer; }
        button:hover { background: #45a049; }
    </style>
</head>
<body>
    <h1>Grade Journal</h1>
"""
    if not grades:
        html += '    <p class="empty">No grades yet.</p>\n'
    else:
        html += '    <table>\n        <tr><th>Subject</th><th>Grades</th></tr>\n'
        for subject, grade_list in grades.items():
            grades_str = ', '.join(grade_list)
            html += f'        <tr><td>{subject}</td><td>{grades_str}</td></tr>\n'
        html += '    </table>\n'
    
    html += """
    <form method="POST" action="/">
        <label>Subject: <input type="text" name="subject" required></label>
        <label>Grade: <input type="text" name="grade" required></label>
        <button type="submit">Add Grade</button>
    </form>
</body>
</html>"""
    return html

def send_response(client_socket, status_code, status_text, body, content_type='text/html; charset=UTF-8'):
    body_bytes = body.encode('utf-8')
    response = (
        f"HTTP/1.1 {status_code} {status_text}\r\n"
        f"Content-Type: {content_type}\r\n"
        f"Content-Length: {len(body_bytes)}\r\n"
        "Connection: close\r\n"
        "\r\n"
    )
    client_socket.sendall(response.encode('utf-8') + body_bytes)

def parse_post_body(body):
    params = {}
    for pair in body.split('&'):
        if '=' in pair:
            key, value = pair.split('=', 1)
            params[unquote_plus(key)] = unquote_plus(value)
    return params

while True:
    client_connection, client_address = server_socket.accept()
    try:
        request = recv_request(client_connection)
        method, path, body = parse_request(request)
        
        if method == 'GET':
            html = render_grades_page()
            send_response(client_connection, 200, 'OK', html)
        
        elif method == 'POST':
            params = parse_post_body(body)
            subject = params.get('subject', '').strip()
            grade = params.get('grade', '').strip()
            
            if subject and grade:
                if subject not in grades:
                    grades[subject] = []
                grades[subject].append(grade)
                print(f"Added grade: {subject} -> {grade}")
            
            html = render_grades_page()
            send_response(client_connection, 200, 'OK', html)
        
        else:
            send_response(client_connection, 405, 'Method Not Allowed', '<h1>405 Method Not Allowed</h1>')
    
    except Exception as e:
        print(f"Error: {e}")
    finally:
        client_connection.close()
