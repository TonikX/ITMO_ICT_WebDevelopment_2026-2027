export const slots = Array.from({ length: 12 }, (_, index) => index + 8);

export function formatSlot(hour) {
    const twoDigits = (number) => String(number).padStart(2, '0');
    return twoDigits(hour) + ':00–' + twoDigits(hour + 1) + ':00';
}

export function campusDay(date = new Date()) {
    return new Intl.DateTimeFormat('sv-SE', {
        timeZone: 'Europe/Moscow', year: 'numeric', month: '2-digit', day: '2-digit',
    }).format(date);
}

export function formatDay(value) {
    return value.split('-').reverse().join('.');
}
