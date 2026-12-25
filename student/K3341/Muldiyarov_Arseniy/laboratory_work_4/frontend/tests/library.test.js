import test from 'node:test'
import assert from 'node:assert/strict'
import { filterGames, entryPayload, statusLabel } from '../src/library.js'

const games=[{id:1,title:'Moon Harbor'},{id:2,title:'Forest Trail'}]
const links=[{game:1,genre:3},{game:2,genre:4}]
const releases=[{game:1,platform:2},{game:2,platform:2}]
test('search and both foreign-key filters',()=>{
  assert.deepEqual(filterGames(games,links,releases,{query:'MOON',genre:3,platform:2}),[games[0]])
  assert.deepEqual(filterGames(games,links,releases,{query:null,genre:4,platform:2}),[games[1]])
  assert.deepEqual(filterGames(games,links,releases,{query:'missing'}),[])
})
test('numeric constraints',()=>{
  assert.throws(()=>entryPayload({minutes:-5,status:'playing'}))
  assert.throws(()=>entryPayload({minutes:10,rating:11,status:'playing'}))
  assert.throws(()=>entryPayload({minutes:4.5,status:'playing'}))
})
test('completed date and null rating',()=>{
  assert.throws(()=>entryPayload({minutes:10,status:'completed',added_on:'2026-01-01'}))
  assert.throws(()=>entryPayload({minutes:10,status:'completed',added_on:'2026-01-01',completed_on:'2025-01-01'}))
  assert.deepEqual(entryPayload({minutes:'25',rating:'',status:'playing',completed_on:'2026-01-03'}),{minutes:25,rating:null,status:'playing',completed_on:null})
  assert.equal(statusLabel('completed'),'Пройдена')
})
