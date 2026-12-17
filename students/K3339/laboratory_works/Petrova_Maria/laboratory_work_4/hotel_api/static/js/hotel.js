// Общие функции для трёх страниц. Данные выводятся как текст, без HTML.
function showMessage(text, success = false) {
    const box = document.getElementById('message');
    box.textContent = text;
    box.className = `alert alert-${success ? 'success' : 'danger'}`;
}
const fieldNames = {
    number: 'Номер', floor: 'Этаж', room_type: 'Тип номера', phone: 'Телефон',
    last_name: 'Фамилия', first_name: 'Имя', middle_name: 'Отчество',
    passport_series: 'Серия паспорта', passport_number: 'Номер паспорта',
    arrival_city: 'Город прибытия', room: 'Номер', guests: 'Гости',
    check_in: 'Дата заселения', planned_check_out: 'Дата выезда'
};
function errorText(data) {
    if (Array.isArray(data)) return data.map(errorText).join('\n');
    if (data && typeof data === 'object') {
        return Object.entries(data).map(([key, value]) =>
            `${fieldNames[key] || key}: ${errorText(value)}`).join('\n');
    }
    return String(data);
}
async function api(url, data) {
    const options = {credentials: 'same-origin', headers: {'Accept': 'application/json'}};
    if (data !== undefined) {
        options.method = 'POST';
        options.headers['Content-Type'] = 'application/json';
        options.headers['X-CSRFToken'] = document.querySelector('[name=csrfmiddlewaretoken]').value;
        options.body = JSON.stringify(data);
    }
    let response;
    try { response = await fetch(url, options); }
    catch { throw new Error('Не удалось связаться с сервером. Проверьте соединение.'); }
    const result = await response.json().catch(() => null);
    if (!response.ok) {
        if (response.status === 403) throw new Error('Нет доступа. Войдите под активной учётной записью сотрудника гостиницы.');
        throw new Error(result ? errorText(result) : `Ошибка сервера (${response.status}). Попробуйте позже.`);
    }
    return result;
}
function fillSelect(id, items, label) {
    const select = document.getElementById(id);
    select.replaceChildren();
    if (!select.multiple) select.add(new Option('Выберите…', ''));
    items.forEach(item => select.add(new Option(label(item), item.id)));
}
function fillGuestPicker(guests) {
    const picker = document.getElementById('guest-picker');
    const toggle = document.getElementById('guests-toggle');
    const panel = document.getElementById('guests-panel');
    const search = document.getElementById('guests-search');
    const options = document.getElementById('guests-options');
    const empty = document.getElementById('guests-empty');
    const select = document.getElementById('guests');
    const fullName = guest => [guest.last_name, guest.first_name, guest.middle_name].filter(Boolean).join(' ');
    fillSelect('guests', guests, fullName);
    options.replaceChildren();
    const updateLabel = () => {
        const count = select.selectedOptions.length;
        toggle.textContent = count ? `Выбрано гостей: ${count}` : 'Выберите гостей';
    };
    const setOpen = open => {
        panel.hidden = !open;
        toggle.setAttribute('aria-expanded', String(open));
        if (open) search.focus();
    };
    guests.forEach((guest, index) => {
        const label = document.createElement('label');
        label.className = 'guest-picker-option';
        const checkbox = document.createElement('input');
        checkbox.type = 'checkbox';
        checkbox.className = 'form-check-input';
        const name = document.createElement('span');
        name.textContent = fullName(guest);
        checkbox.addEventListener('change', () => {
            select.options[index].selected = checkbox.checked;
            updateLabel();
        });
        label.append(checkbox, name);
        options.append(label);
    });
    const filter = () => {
        const query = search.value.trim().toLocaleLowerCase('ru');
        let visible = 0;
        Array.from(options.children).forEach(label => {
            label.hidden = !label.textContent.toLocaleLowerCase('ru').includes(query);
            if (!label.hidden) visible++;
        });
        empty.hidden = visible > 0;
    };
    toggle.disabled = !guests.length;
    toggle.addEventListener('click', () => setOpen(panel.hidden));
    search.addEventListener('input', filter);
    document.addEventListener('click', event => {
        if (!picker.contains(event.target)) setOpen(false);
    });
    picker.addEventListener('focusout', event => {
        if (!picker.contains(event.relatedTarget)) setOpen(false);
    });
    picker.addEventListener('keydown', event => {
        if (event.key === 'Escape') {
            setOpen(false);
            toggle.focus();
        }
    });
    select.form.addEventListener('reset', () => {
        queueMicrotask(() => {
            options.querySelectorAll('input').forEach(checkbox => { checkbox.checked = false; });
            search.value = '';
            filter();
            updateLabel();
            setOpen(false);
        });
    });
    updateLabel();
    filter();
}
function fillTable(id, rows) {
    const body = document.getElementById(id);
    body.replaceChildren();
    rows.forEach(values => {
        const row = body.insertRow();
        values.forEach(value => { row.insertCell().textContent = value ?? '—'; });
    });
}
function bindForm(url, successText, afterSave) {
    const form = document.getElementById('create-form');
    form.addEventListener('submit', async event => {
        event.preventDefault();
        if (form.elements.guests && !form.elements.guests.selectedOptions.length) {
            showMessage('Выберите хотя бы одного гостя.');
            document.getElementById('guests-toggle').focus();
            return;
        }
        const button = form.querySelector('button[type=submit]');
        button.disabled = true;
        try {
            const data = Object.fromEntries(new FormData(form));
            delete data.csrfmiddlewaretoken;
            if (form.elements.guests) data.guests = Array.from(form.elements.guests.selectedOptions, option => Number(option.value));
            await api(url, data);
            form.reset();
            showMessage(successText, true);
            if (afterSave) {
                try { await afterSave(); }
                catch (error) { showMessage(`${successText} Не удалось обновить список: ${error.message}`); }
            }
        } catch (error) { showMessage(error.message); }
        finally { button.disabled = false; }
    });
}
