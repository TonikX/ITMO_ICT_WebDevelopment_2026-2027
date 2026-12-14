export const required = (value) => Boolean(String(value ?? '').trim()) || 'Заполните поле.'
export const usernameRule = (value) =>
  /^[\p{L}\p{N}_.@+-]{1,150}$/u.test(value.trim()) || 'Используйте до 150 букв, цифр или знаков @ . + - _.'
export const emailRule = (value) =>
  /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(value.trim()) || 'Введите действительный адрес почты.'
export const passwordRule = (value) => value.length >= 8 || 'Введите не менее 8 символов.'
