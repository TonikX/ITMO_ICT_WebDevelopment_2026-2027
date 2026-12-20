const origin = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000';
const base = new URL('/api/', origin);
let key = null;

function errorDetails(value) {
    if (Array.isArray(value)) return value.map(errorDetails).join(' ');
    if (value && typeof value === 'object') return Object.values(value).map(errorDetails).join(' ');
    return String(value ?? '');
}

export function setToken(value) {
    key = value;
}

export async function api(path, { method = 'GET', data, params, signal, token = key } = {}) {
    const url = new URL(path, base);
    if (url.origin !== base.origin || !url.pathname.startsWith(base.pathname)) {
        throw new Error('Недопустимый адрес API.');
    }
    for (const [name, value] of Object.entries(params || {})) {
        if (value !== '') url.searchParams.set(name, value);
    }
    const headers = { Accept: 'application/json' };
    if (data !== undefined) headers['Content-Type'] = 'application/json';
    if (token) headers.Authorization = 'Token ' + token;
    let response;
    try {
        response = await fetch(url, { method, headers, body: JSON.stringify(data), credentials: 'omit', signal });
    } catch (error) {
        if (error.name === 'AbortError') throw error;
        throw new Error('Сервер недоступен. Проверьте запуск Django и повторите запрос.');
    }
    if (response.status === 204) return null;
    const result = await response.json().catch(() => null);
    if (!response.ok) {
        const error = new Error(errorDetails(result) || ('Ошибка HTTP ' + response.status));
        error.status = response.status;
        throw error;
    }
    if (result === null) throw new Error('Сервер вернул неожиданный ответ.');
    return result;
}

export async function referenceList(path) {
    const entries = [];
    for (let page = 1; ; page += 1) {
        const result = await api(path, { params: { page } });
        entries.push(...result.results);
        if (!result.next) return entries;
    }
}
