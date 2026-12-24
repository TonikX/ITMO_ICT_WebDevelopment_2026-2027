export async function api(path, token, method = 'GET', data) {
    const response = await fetch(`http://localhost:5038/api${path}`, {
        method,
        headers: {
            Authorization: `Bearer ${token}`,
            'Content-Type': 'application/json'
        },
        body: JSON.stringify(data)
    })

    if (!response.ok) {
        throw new Error(`Ошибка API: ${response.status}`)
    }

    if (response.status === 204) return // у ответа на выезд нет тела

    return response.json()
}