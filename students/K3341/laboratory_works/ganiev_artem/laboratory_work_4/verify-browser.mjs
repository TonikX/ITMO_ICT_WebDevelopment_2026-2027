import assert from 'node:assert/strict';
import { randomUUID } from 'node:crypto';
import { mkdir } from 'node:fs/promises';
import { createRequire } from 'node:module';
import { join } from 'node:path';

const require = createRequire(import.meta.url);
const { chromium } = require(process.env.BOOKING_PLAYWRIGHT_MODULE || 'playwright');
const browser = await chromium.launch({
    headless: true,
    channel: process.env.BOOKING_BROWSER_CHANNEL || 'msedge',
});
const frontend = 'http://127.0.0.1:5175/';
const backend = 'http://127.0.0.1:8000/';
const staff = process.env.BOOKING_E2E_STAFF;
const staffPassword = process.env.BOOKING_E2E_PASSWORD;
const student = 'student_' + randomUUID().slice(0, 8);
const studentNew = student + '_2';
const firstPassword = 'Lab-' + randomUUID();
const newPassword = 'Lab-' + randomUUID();
const screenshots = process.env.BOOKING_SCREENSHOT_DIR;
assert(staff && staffPassword, 'Set credentials of a synthetic coordinator.');

function button(page, name) {
    return page.getByRole('button', { name, exact: true });
}

function heading(page, name) {
    return page.getByRole('heading', { name, exact: true });
}

async function signIn(page, username, password) {
    await heading(page, 'Вход').waitFor();
    await page.getByLabel('Имя для входа', { exact: true }).fill(username);
    await page.getByLabel('Пароль', { exact: true }).fill(password);
    await button(page, 'Войти').click();
    await heading(page, 'Каталог аудиторий').waitFor();
}

async function withDeferredResponse(page, url, matches, scenario) {
    let markReceived;
    let releaseResponse;
    let markDone;
    const received = new Promise((resolve) => { markReceived = resolve; });
    const released = new Promise((resolve) => { releaseResponse = resolve; });
    const done = new Promise((resolve) => { markDone = resolve; });
    async function handler(route) {
        if (!matches(route.request())) return route.continue();
        const response = await route.fetch();
        assert.equal(response.status(), 200);
        markReceived();
        await released;
        await route.fulfill({ response });
        markDone();
    }
    await page.route(url, handler);
    function bounded(promise) {
        return Promise.race([
            promise,
            new Promise((_, reject) => {
                const timer = setTimeout(() => reject(new Error('Deferred response timed out')), 10000);
                timer.unref();
            }),
        ]);
    }
    try {
        await scenario({
            arrived: () => bounded(received),
            release: async () => {
                releaseResponse();
                await bounded(done);
                await page.evaluate(() => new Promise((resolve) => requestAnimationFrame(() => requestAnimationFrame(resolve))));
            },
        });
    } finally {
        releaseResponse();
        await page.unroute(url, handler);
    }
}

try {
    const desktop = await browser.newPage({ viewport: { width: 1440, height: 900 } });
    desktop.setDefaultTimeout(10000);
    const errors = [];
    desktop.on('pageerror', (error) => errors.push(error.message));
    await desktop.goto(frontend);
    await desktop.getByText('Найдено аудиторий: 8').waitFor();
    if (screenshots) {
        await mkdir(screenshots, { recursive: true });
        await desktop.locator('select option').filter({ hasText: 'Северный' }).waitFor({ state: 'attached' });
        await desktop.screenshot({ path: join(screenshots, 'vue-desktop.png'), fullPage: true, animations: 'disabled' });
        const mobile = await browser.newPage({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true });
        await mobile.goto(frontend);
        await mobile.getByText('Найдено аудиторий: 8').waitFor();
        await mobile.locator('select option').filter({ hasText: 'Северный' }).waitFor({ state: 'attached' });
        assert(await mobile.evaluate(() => document.documentElement.scrollWidth <= innerWidth), 'Mobile catalog overflows');
        const mobileNav = await mobile.getByRole('navigation', { name: 'Основная навигация' }).boundingBox();
        const mobileBrand = await mobile.locator('.brand').boundingBox();
        assert(mobileNav.y + mobileNav.height <= mobileBrand.y, 'Mobile navigation must be above the brand');
        await mobile.screenshot({ path: join(screenshots, 'vue-mobile.png'), fullPage: true, animations: 'disabled' });
        await mobile.close();
        const jinja = await browser.newPage({ viewport: { width: 1440, height: 900 } });
        await jinja.goto(backend);
        await heading(jinja, 'Каталог аудиторий').waitFor();
        assert.equal(await jinja.locator('link[rel=stylesheet]').count(), 1);
        const jinjaNav = jinja.getByRole('navigation', { name: 'Основная навигация' });
        assert.deepEqual(await jinjaNav.getByRole('link').allTextContents(), ['Каталог', 'Вход и регистрация']);
        assert((await jinjaNav.boundingBox()).x < (await jinja.locator('.brand').boundingBox()).x);
        await jinja.getByRole('navigation', { name: 'Страницы каталога' }).getByText('1 из 2', { exact: true }).waitFor();
        await jinja.screenshot({ path: join(screenshots, 'jinja-desktop.png'), fullPage: true });
        await jinja.setViewportSize({ width: 390, height: 844 });
        const jinjaMobileNav = await jinjaNav.boundingBox();
        const jinjaMobileBrand = await jinja.locator('.brand').boundingBox();
        assert(jinjaMobileNav.y + jinjaMobileNav.height <= jinjaMobileBrand.y, 'Django mobile navigation must be above the brand');
        assert(await jinja.evaluate(() => document.documentElement.scrollWidth <= innerWidth), 'Django mobile catalog overflows');
        await jinja.screenshot({ path: join(screenshots, 'jinja-mobile.png'), fullPage: true });
        const accountLink = jinjaNav.getByRole('link', { name: 'Вход и регистрация', exact: true });
        await accountLink.click();
        await heading(jinja, 'Вход').waitFor();
        assert.equal(await accountLink.getAttribute('aria-current'), 'true');
        await jinja.getByRole('link', { name: 'Зарегистрироваться', exact: true }).click();
        await heading(jinja, 'Регистрация').waitFor();
        assert.equal(await accountLink.getAttribute('aria-current'), 'true');
        await jinja.getByRole('link', { name: 'У меня есть аккаунт', exact: true }).click();
        await heading(jinja, 'Вход').waitFor();
        await jinja.close();
    }
    const paginator = desktop.getByRole('navigation', { name: 'Страницы каталога' });
    await paginator.getByText('1 из 2', { exact: true }).waitFor();
    assert.equal(await button(paginator, 'Назад').count(), 0);
    await button(paginator, 'Вперёд').click();
    await paginator.getByText('2 из 2', { exact: true }).waitFor();
    assert.equal(await button(paginator, 'Вперёд').count(), 0);
    await button(paginator, 'Назад').click();
    await paginator.getByText('1 из 2', { exact: true }).waitFor();
    await desktop.getByLabel('Поиск', { exact: true }).fill('Нет такой аудитории');
    await button(desktop, 'Найти').click();
    await desktop.getByText('Найдено аудиторий: 0').waitFor();
    assert.equal(await paginator.count(), 0);
    await desktop.getByLabel('Поиск', { exact: true }).fill('104');
    await button(desktop, 'Найти').click();
    await desktop.getByText('Найдено аудиторий: 1').waitFor();
    assert.equal(await paginator.count(), 0);
    await button(desktop, 'Семинарская').click();
    await button(desktop, 'Забронировать').click();
    await button(desktop, 'Зарегистрироваться').click();
    await desktop.getByLabel('Имя для входа', { exact: true }).fill(student);
    await desktop.getByLabel('Пароль', { exact: true }).fill(firstPassword);
    await desktop.getByLabel('Повторите пароль').fill(firstPassword);
    await button(desktop, 'Создать аккаунт').click();
    await heading(desktop, 'Мои заявки').waitFor();
    assert.equal(await desktop.getByLabel('Аудитория').locator('option:checked').textContent(), 'Северный · 104 Семинарская');
    await desktop.getByLabel('Время', { exact: true }).selectOption('13');
    await desktop.getByLabel('Цель', { exact: true }).fill('Учебный разбор');
    await button(desktop, 'Сохранить заявку').click();
    await desktop.getByText('На рассмотрении', { exact: true }).waitFor();
    await button(desktop, 'Изменить').click();
    await desktop.getByLabel('Цель', { exact: true }).fill('Разбор курсовых');
    await button(desktop, 'Сохранить заявку').click();
    await desktop.getByText('Разбор курсовых', { exact: true }).waitFor();
    assert.equal(await button(desktop, 'Модерация').count(), 0);
    await button(desktop, 'Аккаунт').click();
    await desktop.getByLabel('Имя', { exact: true }).fill('Учебный пользователь');
    await button(desktop, 'Сохранить данные').click();
    await desktop.getByText('Контактные данные сохранены.').waitFor();
    await desktop.getByLabel('Новое имя для входа').fill(studentNew);
    await desktop.getByLabel('Пароль для подтверждения').fill(firstPassword);
    await button(desktop, 'Изменить имя для входа').click();
    await desktop.getByText('Имя для входа изменено.').waitFor();
    await desktop.getByLabel('Текущий пароль').fill(firstPassword);
    await desktop.getByLabel('Новый пароль').fill(newPassword);
    await button(desktop, 'Изменить пароль').click();
    await desktop.getByText('Пароль изменён. Войдите с новым паролем.').waitFor();
    await signIn(desktop, studentNew, newPassword);

    const worker = await browser.newPage();
    worker.setDefaultTimeout(10000);
    worker.on('pageerror', (error) => errors.push(error.message));
    await worker.goto(frontend);
    await button(worker, 'Вход и регистрация').click();
    await signIn(worker, staff, staffPassword);
    await button(worker, 'Модерация').click();
    await heading(worker, 'Модерация бронирований').waitFor();
    await button(worker, 'Подтвердить').click();
    await worker.getByText('Решение сохранено · Подтверждена').waitFor();
    for (const title of ['По аудиториям', 'По дням', 'По корпусам']) {
        await heading(worker, title).waitFor();
        assert.equal(await worker.getByRole('table', { name: title }).locator('tbody tr').count(), 1);
    }
    await button(desktop, 'Мои заявки').click();
    await desktop.getByText('Подтверждена', { exact: true }).waitFor();
    await button(desktop, 'Удалить').click();
    await button(desktop, 'Подтвердить удаление').click();
    await desktop.getByText('Заявок пока нет.').waitFor();

    await withDeferredResponse(desktop, backend + 'api/auth/users/me/', (request) => request.method() === 'PATCH', async (delay) => {
        await button(desktop, 'Аккаунт').click();
        await desktop.getByLabel('Имя', { exact: true }).fill('Отложенный профиль');
        await button(desktop, 'Сохранить данные').click();
        await delay.arrived();
        await button(desktop, 'Выйти').click();
        await desktop.getByText('Вы вышли из аккаунта.').waitFor();
        await delay.release();
        await heading(desktop, 'Вход').waitFor();
        assert.equal(await button(desktop, 'Мои заявки').count(), 0);
        assert.equal(await desktop.getByText('Отложенный профиль', { exact: true }).count(), 0);
    });
    await withDeferredResponse(
        desktop, backend + 'api/auth/token/login/',
        (request) => request.method() === 'POST' && request.postDataJSON().username === studentNew,
        async (delay) => {
            await desktop.getByLabel('Имя для входа', { exact: true }).fill(studentNew);
            await desktop.getByLabel('Пароль', { exact: true }).fill(newPassword);
            await button(desktop, 'Войти').click();
            await delay.arrived();
            await button(desktop, 'Каталог').click();
            await button(desktop, 'Вход и регистрация').click();
            await signIn(desktop, staff, staffPassword);
            await delay.release();
            assert.equal(await button(desktop, 'Модерация').count(), 1);
            await button(desktop, 'Аккаунт').click();
            await desktop.getByText('Сейчас: ' + staff, { exact: true }).waitFor();
        },
    );
    assert.deepEqual(errors, []);
    console.log('PASS: Vue catalog, pagination, signup, booking CRUD, moderation, four reports, credentials, delayed profile PATCH after logout and abandoned login response.');
} finally {
    await browser.close();
}
