"""Проверка CORS без изменения данных библиотеки."""
import os
from urllib.request import Request, urlopen
from urllib.error import HTTPError

base = os.environ.get('VITE_API_URL', 'http://127.0.0.1:8000/api/v1/')
for origin in ['http://localhost:5173', 'http://127.0.0.1:5173', 'https://example.org']:
    for method in ['GET', 'OPTIONS', 'POST']:
        headers = {'Origin': origin}
        path = 'books/' if method == 'GET' else 'token/login/'
        body = None
        if method == 'OPTIONS':
            headers.update({'Access-Control-Request-Method': 'POST',
                            'Access-Control-Request-Headers': 'content-type, authorization'})
        if method == 'POST':
            body = b'{}'
            headers['Content-Type'] = 'application/json'
        try:
            response = urlopen(Request(base + path, body, headers, method=method), timeout=10)
        except HTTPError as error:
            response = error
        with response:
            allowed = response.headers.get('Access-Control-Allow-Origin')
            print(origin, method, response.status, allowed)
            assert response.status == (400 if method == 'POST' else 200)
            assert allowed == (None if origin.startswith('https') else origin)
            if method == 'OPTIONS' and allowed:
                assert 'POST' in response.headers['Access-Control-Allow-Methods']
                for header in ['content-type', 'authorization']:
                    assert header in response.headers['Access-Control-Allow-Headers'].lower()
