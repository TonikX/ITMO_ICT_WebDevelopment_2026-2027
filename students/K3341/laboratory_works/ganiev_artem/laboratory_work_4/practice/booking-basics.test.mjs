import assert from 'node:assert/strict';
import { test } from 'node:test';
import { campusDay, formatDay, formatSlot, slots } from '../frontend/src/booking-display.js';

test('числа, массив, функция и преобразование строк задают рабочие часы', () => {
    assert.equal(slots.length, 12);
    assert.deepEqual(slots.filter((hour) => hour >= 17).map(formatSlot), [
        '17:00–18:00', '18:00–19:00', '19:00–20:00',
    ]);
    assert.equal(formatSlot(8), '08:00–09:00');
});

test('дата формы следует дню кампуса при переходе через полночь', () => {
    const day = campusDay(new Date('2026-11-18T22:00:00Z'));
    assert.equal(day, '2026-11-19');
    assert.equal(formatDay(day), '19.11.2026');
});
