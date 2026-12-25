/* Запуск только на отдельной учебной тестовой БД, не на рабочей коллекции. */
import assert from 'node:assert/strict'
import { api, list } from '../src/api.js'
import { auth, login, logout, refreshUser, clearAuth } from '../src/auth.js'
import { filterGames, entryPayload } from '../src/library.js'

if (!process.env.API_TEST_URL || !process.env.API_TEST_ADMIN || !process.env.API_TEST_ADMIN_PASSWORD) {
  console.error('Укажите API_TEST_URL, API_TEST_ADMIN, API_TEST_ADMIN_PASSWORD для отдельной тестовой базы.')
  process.exit(1)
}
api.defaults.baseURL = process.env.API_TEST_URL
api.defaults.headers.common.Origin = 'http://localhost:5173'
process.on('uncaughtException', e => { console.error(e.response?.status, e.response?.data || e.message); process.exit(1) })
const suffix = Date.now()
const username = 'test_shelf_' + suffix
const password = 'Shelf_Test_8z!456'
const newPassword = 'R4!qM7zV2pK9w'
const assertStatus = async (fn, status) => {
  try { const r = await fn(); assert.equal(r.status, status); return r }
  catch(e) { if(!e.response) throw e; assert.equal(e.response.status,status); return e.response }
}

const preflight = await api.options('/api/library/', {headers:{
  'Access-Control-Request-Method':'POST','Access-Control-Request-Headers':'authorization,content-type'
}})
assert.equal(preflight.headers['access-control-allow-origin'], 'http://localhost:5173')
assert.match(preflight.headers['access-control-allow-headers'], /authorization/)
const initial = await api.get('/api/games/')
assert.equal(initial.headers['access-control-allow-origin'], 'http://localhost:5173')
await assertStatus(()=>api.get('/api/library/'),401)
console.log('PASS CORS, preflight, anonymous permissions')

await api.post('/auth/users/', {username, email:'test@example.com', password})
await login(username,password)
assert.equal(auth.user.username,username)
assert.equal(auth.user.is_staff,false)
await api.patch('/auth/users/me/',{email:'updated@example.com',is_staff:true})
await refreshUser()
assert.equal(auth.user.email,'updated@example.com')
assert.equal(auth.user.is_staff,false)
await assertStatus(()=>api.post('/api/genres/',{name:'Forbidden'}),403)
const games = await list('games'), links = await list('game-genres'), releases = await list('game-platforms')
const detail = (await api.get(`/api/games/${games[0].id}/details/`)).data
assert.ok(detail.genres.length && detail.platforms.length)
const studios = (await api.get(`/api/studios/${detail.studio.id}/games/`)).data
assert.ok(studios.games.some(g=>g.id===detail.id))
assert.equal(filterGames(games,links,releases,{query:detail.title}).length,1)
const entry = (await api.post('/api/library/',{game_platform:detail.platforms[0].id,status:'planned',minutes:0})).data
await api.patch(`/api/library/${entry.id}/`,entryPayload({...entry,status:'playing',minutes:55,rating:8}))
const personal = (await api.get('/api/stats/my/')).data
assert.ok(personal.some(r=>r.total_minutes===55))
for(const key of ['genres','platforms','popularity']) assert.ok(Array.isArray((await api.get(`/api/stats/${key}/`)).data))
await api.delete(`/api/library/${entry.id}/`)
console.log('PASS registration, profile, read-only role, nested GET, library CRUD, analytics')
await api.post('/auth/users/set_username/',{new_username:username+'_new',current_password:password})
await refreshUser()
assert.equal(auth.user.username,username+'_new')
const oldToken = auth.token
await api.post('/auth/users/set_password/',{new_password:newPassword,current_password:password})
await assertStatus(()=>api.get('/auth/users/me/'),401)
assert.equal(auth.token,'')
await login(username+'_new',newPassword)
assert.notEqual(auth.token,oldToken)
await logout()
assert.equal(auth.token,'')
console.log('PASS username, password change, token revocation, login/logout')

await login(process.env.API_TEST_ADMIN,process.env.API_TEST_ADMIN_PASSWORD)
assert.equal(auth.user.is_staff,true)
const studio = (await api.post('/api/studios/',{name:'Test Studio '+suffix,country:'Test'})).data
const genre = (await api.post('/api/genres/',{name:'Test Genre '+suffix})).data
const platform = (await api.post('/api/platforms/',{name:'Test Platform '+suffix})).data
const game = (await api.post('/api/games/',{title:'Test Game '+suffix,studio:studio.id,description:'Test'})).data
const link = (await api.post('/api/game-genres/',{game:game.id,genre:genre.id})).data
const release = (await api.post('/api/game-platforms/',{game:game.id,platform:platform.id,release_date:null})).data
await api.patch(`/api/games/${game.id}/`,{description:'Updated'})
await assertStatus(()=>api.delete(`/api/games/${game.id}/`),409)
for (const [resource,id] of [['game-platforms',release.id],['game-genres',link.id],['games',game.id],['studios',studio.id],['genres',genre.id],['platforms',platform.id]]) {
  await api.delete(`/api/${resource}/${id}/`)
}
await logout()
console.log('PASS staff catalog CRUD, relation CRUD and protected delete')
clearAuth()
