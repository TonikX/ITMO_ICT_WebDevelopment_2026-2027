import { find, money, date, num, items, value, db, available } from './api'

export const titles = {
  products:'Товары', manufacturers:'Производители', 'product-types':'Виды товаров', units:'Единицы измерения',
  sessions:'Торговые сессии', lots:'Партии', 'lot-items':'Состав партии', deals:'Сделки', 'broker-payments':'Выплаты брокерам',
  'manufacturer-payments':'Выплаты производителям', brokers:'Брокеры', offices:'Конторы', contributions:'Взносы'
}
export const single = {
  products:'Товар', manufacturers:'Производитель', 'product-types':'Вид товара', units:'Единица измерения',
  sessions:'Торговая сессия', lots:'Партия', 'lot-items':'Позиция', deals:'Сделка', brokers:'Брокер', offices:'Контора', contributions:'Взнос',
  ship:'Отгрузка', pay:'Оплата взноса'
}
export const status = {sold:'Продана',offered:'Выставлена',closed:'Закрыта',open:'Открыта',shipped:'Отгружено',waiting:'Ждёт отгрузки',paid:'Оплачено',due:'К оплате'}
export const fields = {
  products:[['code','Код'],['name','Наименование'],['manufacturer','Производитель','manufacturers'],['type','Вид товара','product-types'],['unit','Единица измерения','units'],['produced_on','Дата производства','date'],['shelf_life_days','Срок хранения, дней','number',1,0]],
  manufacturers:[['name','Название'],['inn','ИНН'],['address','Адрес']],
  'product-types':[['name','Название'],['description','Описание']],
  units:[['name','Название'],['symbol','Обозначение']],
  sessions:[['session_number','Номер сессии'],['trading_on','Дата торгов','date'],['status','Статус','status']],
  lots:[['lot_number','Номер партии'],['session','Торговая сессия','sessions'],['broker','Брокер','brokers'],['prepayment','Предоплата','checkbox']],
  'lot-items':[['product','Товар','products'],['quantity','Количество','number',0.001,0.001],['unit_price','Цена за единицу, ₽','number',0.01,0]],
  deals:[['lot','Партия','lots'],['contract_number','Номер договора'],['signed_on','Дата договора','date']],
  contributions:[['broker','Брокер','brokers'],['period_month','Месяц начисления','month']],
  offices:[['name','Название'],['address','Адрес']],
  brokers:[['full_name','ФИО'],['office','Контора','offices'],['monthly_fee','Ежемесячный взнос, ₽','number',0.01,0]],
  ship:[['shipped_on','Дата отгрузки','date']],
  pay:[['paid_on','Дата оплаты','date']]
}
export function options(t) {
  if (t === 'status') return [['open','Открыта'],['closed','Закрыта']]
  const rows = t === 'lots' ? available() : db[t]
  return rows.map(x => {
    if (t === 'products') return [x.id,x.code+' · '+x.name+' · '+find('manufacturers',x.manufacturer).name+' ('+find('units',x.unit).symbol+')']
    if (t === 'lots') return [x.id,x.lot_number+' · '+money(value(x.id))+' · '+(x.prepayment ? 'Предоплата' : 'При отгрузке')]
    if (t === 'sessions') return [x.id,x.session_number+' · '+date(x.trading_on)+' · '+status[x.status]]
    return [x.id,x.full_name || x.symbol || x.name]
  })
}
export function brokerFor(deal) {
  return find('brokers',find('lots',deal.lot).broker).full_name
}
function sessionTotal(session) {
  const deals = db.deals.filter(d => find('lots',d.lot).session === session.id)
  return money(deals.reduce((sum,d) => sum + Number(d.total_amount),0))
}
export const columns = {
  products:[['Код','code'],['Товар','name'],['Производитель',x=>find('manufacturers',x.manufacturer).name],['Вид',x=>find('product-types',x.type).name],['Ед.',x=>find('units',x.unit).symbol],['Выпуск',x=>date(x.produced_on)],['Срок',x=>x.shelf_life_days+' дн.']],
  manufacturers:[['Название','name'],['ИНН','inn'],['Адрес','address']],
  'product-types':[['Вид','name'],['Описание','description']],
  units:[['Название','name'],['Обозначение','symbol']],
  sessions:[['Сессия','session_number'],['Дата',x=>date(x.trading_on)],['Партий',x=>db.lots.filter(l=>l.session===x.id).length],['Оборот',sessionTotal],['Статус','status']],
  lots:[['Партия','lot_number'],['Сессия',x=>find('sessions',x.session).session_number],['Брокер',x=>find('brokers',x.broker).full_name],['Позиций',x=>items(x.id).length],['Сумма',x=>money(value(x.id))],['Расчёт',x=>x.prepayment?'Предоплата':'При отгрузке'],['Статус','status']],
  'lot-items':[['Товар',x=>find('products',x.product).code+' · '+find('products',x.product).name],['Количество',x=>num(x.quantity)+' '+find('units',find('products',x.product).unit).symbol],['Цена',x=>money(x.unit_price)],['Стоимость',x=>money(x.unit_price*x.quantity)]],
  deals:[['Договор','contract_number'],['Партия',x=>find('lots',x.lot).lot_number],['Брокер',brokerFor],['Дата',x=>date(x.signed_on)],['Сумма',x=>money(x.total_amount)],['Статус',x=>x.shipped_on?'shipped':'waiting','tag']],
  'broker-payments':[['Договор',x=>find('deals',x.deal).contract_number],['Брокер',x=>brokerFor(find('deals',x.deal))],['Комиссия',x=>money(x.amount)],['Срок',x=>date(x.due_on)],['Выплачено',x=>date(x.paid_on)]],
  'manufacturer-payments':[['Договор',x=>find('deals',x.deal).contract_number],['Производитель',x=>find('manufacturers',x.manufacturer).name],['Сумма',x=>money(x.amount)],['Срок',x=>date(x.due_on)],['Выплачено',x=>date(x.paid_on)]],
  brokers:[['Брокер','full_name'],['Контора',x=>find('offices',x.office).name],['Взнос за месяц',x=>money(x.monthly_fee)]],
  offices:[['Контора','name'],['Адрес','address']],
  contributions:[['Брокер',x=>find('brokers',x.broker).full_name],['Контора',x=>find('offices',x.office).name],['Месяц',x=>date(x.period_month).slice(3)],['Взнос',x=>money(x.amount_due)],['Дата оплаты',x=>date(x.paid_on)],['Статус',x=>x.paid_on?'paid':'due','tag']]
}
export const cell = (x,k) => typeof k === 'function' ? k(x) : x[k]
