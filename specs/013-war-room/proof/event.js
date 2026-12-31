'use strict'
// Author cross-check. Expected pairs, turns and permutations are independent of kit's traversal.
const assert = require('node:assert/strict')
const fs = require('node:fs')
const vm = require('node:vm')
const c = require('../kit/core.js'), e = require('../kit/event.js')
const clone = o => JSON.parse(JSON.stringify(o))
const view = room => e.read(room)
const open = input => {
  const room = c.open(input)
  assert.equal(room.ok,true,JSON.stringify(room.errors))
  return room
}
function step(room, action) {
  const after = e.apply(room,action)
  assert.equal(after.ok,true,JSON.stringify(after.errors))
  return after
}
function reject(room, action, code) {
  const before = clone(room), bad = e.apply(room,action)
  assert.equal(bad.ok,false,JSON.stringify(action))
  assert.equal(bad.errors[0].code,code)
  assert.deepEqual(room,before)
}
const select = room => e.script(room).reduce(step,room)
const result = (room,winner,id) => step(step(select(room),{type:'report',winner,id:'r'+id}),
  {type:'confirm',id:'k'+id,target:'r'+id})

for (const kind of ['duel','asym','tri']) {
  const tri = kind === 'tri'
  const winner = tri ? 'C' : 'A'
  const zero = tri ? {A:0,B:0,C:0} : {A:0,B:0}
  const input = e.sample(kind)
  const base = open(input)
  assert.equal(view(base).status,'ready')
  assert.equal(c.sample('tri').format.stop,'all')
  assert.equal(input.format.stop,'firstMajority')
  const picks = [{party:'A',seat:'A1',civ:'C1'}]
  if (kind !== 'duel') picks.push({party:'A',seat:'A2',civ:'C2'})
  picks.push({party:'B',seat:'B1',civ:'C1'})
  if (tri) picks.push({party:'C',seat:'C1',civ:'C1'})
  const first = {type:'protect',id:'p',party:'A',value:'M1'}
  const ban = {type:'ban',id:'b',party:'B',value:'M3'}
  reject(base,ban,'TURN')
  reject(base,{...first,party:'B'},'PARTY')
  reject(base,{type:'report',id:'r',winner},'REPORT')
  const guarded = step(base,first)
  assert.equal(e.apply(guarded,first),guarded)
  reject(guarded,{...first,value:'M3'},'ID_REUSE')
  reject(guarded,{...ban,value:'M1'},'CHOICE')
  const banned = step(guarded,ban)
  const map = {type:'map',party:'A',value:'M1',id:'m'}
  reject(banned,{...map,value:'M3'},'CHOICE')
  let room = step(banned,map)
  for (const {party,seat,civ:value} of picks) {
    const a = {type:'civ',party,seat,value,id:'pick-'+seat}
    reject(room,{...a,seat:'missing'},'SEAT')
    if (seat === 'A2') reject(room,{...a,value:'C1'},'CHOICE')
    room = step(room,a)
    assert.deepEqual(view(open(clone(room.raw))),view(room))
  }
  for (const r of [room,select(base)]) {
    assert.deepEqual(view(r).picks,picks)
    assert.equal(view(r).map,'M1')
    assert.deepEqual(view(r).used,[])
    assert.deepEqual(view(r).available,['M1','M2'])
    assert.equal(view(r).right,null)
  }
  const confirm = {type:'confirm',id:'k'}
  reject(room,confirm,'TARGET')
  const pending = step(room,{type:'report',id:'r',winner})
  assert.deepEqual(view(pending).score,zero)
  assert.deepEqual(view(pending).used,[])
  reject(pending,{...confirm,target:'wrong'},'TARGET')
  reject(pending,{type:'report',id:'r2',winner:'B'},'REPORT')
  const confirmed = step(pending,confirm)
  assert.equal(step(confirmed,confirm),confirmed)
  reject(confirmed,{...confirm,id:'another'},'TARGET')
  const pre = view(confirmed)
  assert.deepEqual(pre.score,{...zero,[winner]:1})
  assert.deepEqual(pre.used,['M1'])
  assert.deepEqual(pre.available,['M2'])
  assert.equal(pre.game,2)
  assert.equal(pre.map,'M2')
  assert.deepEqual(pre.results[0].picks,picks)
  assert.deepEqual(pre.right.choices,['C1','C2','C3','C4','C5','C6'])
  const back = step(confirmed,{type:'undo',id:'u'})
  assert.deepEqual({...view(back),removed:[]},view(pending))
  assert.deepEqual(view(back).protected,['M1'])
  assert.deepEqual(view(back).banned,['M3'])
  assert.deepEqual(view(back).used,[])
  assert.deepEqual(view(back).available,['M1','M2'])
  assert.equal(step(back,confirm),back) // retry of old confirmation does not undo an undo
  assert.deepEqual(view(confirmed),pre)
  assert.deepEqual(view(open(clone(back.raw))),view(back))
  const forbidden = clone(confirmed.raw)
  if (tri) forbidden.format.maxParties = 2
  else if (kind === 'asym') forbidden.format.equal = true
  else forbidden.format.maxParties = 1
  const edited = c.revise(confirmed,forbidden,confirmed.revision)
  assert.equal(view(edited).status,'conflict')
  assert.equal(view(edited).issues[0].code,kind === 'asym' ? 'UNEQUAL' : 'TOO_MANY')
  assert.equal(view(edited).right,null)
  assert.deepEqual(e.script(edited),[])
  assert.deepEqual(view(c.restore(edited,confirmed,edited.revision)),pre)
  console.log('OK',kind,'BP, pending, confirmation, undo, revision and cold restore')
}

// Smaller public pool. Enumerate every legal first-game prefix, also all out-of-pool peers for each right.
for (const kind of ['asym','tri']) {
  const input = e.sample(kind)
  input.format.civs = ['X','Y']
  const duties = [['protect','A',null],['ban','B',null],['map','A',null],
    ['civ','A','A1'],['civ','A','A2'],['civ','B','B1']]
  if (kind === 'tri') duties.push(['civ','C','C1'])
  let nodes = 0, leaves = 0, denied = 0
  function walk(room, path) {
    nodes++
    if (path.length === duties.length) {
      leaves++
      assert.equal(view(room).right,null)
      assert.deepEqual(view(room).picks.map(p => p.civ),path.slice(3))
      return
    }
    const [type,party,seat] = duties[path.length]
    const pool = path.length >= 3 ? ['X','Y'] : ['M1','M2','M3']
    const choices = pool.filter(v => !([1,2,4].includes(path.length) && path.at(-1) === v))
    assert.deepEqual(view(room).right,{type,party,seat,choices})
    for (const value of [...pool,'outside']) {
      const a = {id:'t'+path.length,type,party,seat,value}
      const after = e.apply(room,a)
      if (choices.includes(value)) {
        assert.equal(after.ok,true)
        walk(after,[...path,value])
      } else {
        denied++
        assert.equal(after.errors[0].code,'CHOICE')
      }
    }
  }
  walk(open(input),[])
  assert.equal(leaves,kind === 'tri' ? 96 : 48)
  console.log('OK',kind,{nodes,leaves,denied})
}

// Fixed draft path for every series score prefix, not a product with the preceding BP space.
for (const kind of ['duel','tri']) for (const stop of ['firstMajority','all']) {
  const input = e.sample(kind)
  input.format.stop = stop
  const people = kind === 'duel' ? ['A','B'] : ['A','B','C']
  let nodes = 0, terminals = 0
  function scoreTree(room, sequence) {
    nodes++
    const tally = Object.fromEntries(people.map(p => [p,sequence.filter(w => w === p).length]))
    const complete = sequence.length === 3 || (stop === 'firstMajority' &&
      sequence.length === 2 && sequence[0] === sequence[1])
    const v = view(room)
    assert.deepEqual(v.score,tally)
    assert.equal(v.completed,sequence.length)
    assert.equal(v.ended,complete)
    assert.deepEqual(v.used,['M1','M2','M4'].slice(0,sequence.length))
    if (complete) {
      terminals++
      const wins = people.filter(p => tally[p] >= 2)
      assert.equal(v.status,wins.length === 1?'ended':'ruling')
      assert.equal(v.winner,wins[0] ?? null)
      assert.equal(v.right,null)
      assert.equal(v.map,null)
      assert.deepEqual(e.script(room),[])
      reject(room,{type:'report',winner:'B',id:'late'},'ENDED')
      assert.deepEqual(view(open(clone(room.raw))),v)
    } else {
      assert.equal(v.game,sequence.length+1)
      assert.equal(v.map,[null,'M2','M4'][sequence.length])
      assert.ok(v.right)
      for (const w of people) scoreTree(result(room,w,sequence.length+1),[...sequence,w])
    }
  }
  scoreTree(open(input),[])
  console.log('OK',kind,stop,{nodes,terminals})
}

// Independent permutations checked against every valid prefix, including dead ends.
const T = ['X','Y','Z']
const all = [[],['X'],['Y'],['Z'],['X','Y'],['X','Z'],['Y','X'],['Y','Z'],['Z','X'],['Z','Y'],
  ['X','Y','Z'],['X','Z','Y'],['Y','X','Z'],['Y','Z','X'],['Z','X','Y'],['Z','Y','X']]
let checks = 0
for (let bits = 0; bits < 512; bits++) {
  const slots = [0,1,2].map(i => T.filter((_,j) => bits & (1 << (i*3+j))))
  const paths = all.filter(path => path.every((v,i) => slots[i].includes(v)))
  for (const prefix of paths) {
    const next = paths.filter(p => prefix.every((v,i) => v === p[i]))
    const solutions = next.filter(p => p.length === 3)
    const legal = next.filter(p => p.length === prefix.length+1).map(p => p.at(-1))
    const viable = legal.filter(c => solutions.some(p => p[prefix.length] === c))
    const out = e.enumerate({pool:T,slots,prefix})
    assert.ok(out.ok && out.complete)
    assert.deepEqual(out.legal,legal)
    assert.deepEqual(out.viable,viable)
    assert.deepEqual(out.solutions,solutions)
    checks++
  }
}
const small = {pool:['X','Y'],slots:[['X','Y'],['X']]}
for (const [prefix,legal,viable,status] of [
  [[],['X','Y'],['Y'],'solved'],[['X'],[],[],'dead'],[['Y'],['X'],['X'],'solved'],[['Y','X'],[],[],'finished']
]) {
  const o = e.enumerate({...small,prefix})
  assert.deepEqual([o.legal,o.viable,o.status],[legal,viable,status])
}
const skill = e.enumerate({...small,slots:[small.pool,{choices:small.pool,trained:['X']}]})
assert.deepEqual(skill.solutions,[['X','Y'],['Y','X']])
assert.deepEqual(skill.gaps,[[1],[]])
assert.equal(e.enumerate({...small,slots:[small.pool,null]}).status,'conditional')
assert.equal(e.enumerate({...small,pool:['X']}).status,'dead')
assert.equal(e.enumerate({...small,pool:['Y']}).status,'dead')
assert.equal(e.enumerate({...small,limit:2}).status,'truncated')
assert.equal(e.enumerate({...small,limit:2}).complete,false)
assert.equal(e.enumerate({...small,prefix:['X','X']}).errors[0].code,'PREFIX')
assert.deepEqual(e.enumerate({pool:['X'],slots:[{group:'A',choices:['X']},{group:'B',choices:['X']}]}).solutions,[['X','X']])
const four = ['甲','乙','丙','丁'], three = four.slice(0,3)
assert.equal(e.enumerate({pool:four,slots:[four,four,three,three],prefix:['甲','乙']}).status,'dead')
assert.ok(e.enumerate({pool:four,slots:[four,four,three,three]}).solutions.some(p => p.join('') === '甲丁乙丙'))
console.log('OK P03, X02 and 3x3 no-repeat cases',checks)

// Public civilization protection, targeted removal and shared-scope reversal.
{
  const shield = {type:'protect',party:'A',targets:['A']}
  const strike = {type:'ban',party:'B',targets:['A']}
  const pools = {A:['X','Y','Z'], B:['X','Y','Z']}
  const protect = {type:'protect',party:'A',value:'X'}
  const ban = {type:'ban',party:'B',value:'X'}
  const vs = {pools,turns:[shield,strike],log:[protect]}
  assert.deepEqual(e.civDraft(vs).right.choices,['Y','Z'])
  assert.equal(e.civDraft({...vs,log:[protect,ban]}).errors[0].code,'CHOICE')
  const saved = e.civDraft({...vs,log:[protect,{...ban,value:'Z'}]})
  const lost = e.civDraft({pools,turns:[strike],log:[ban]})
  assert.deepEqual(e.enumerate({...small,pool:saved.remaining.A}).solutions,[['Y','X']])
  assert.equal(e.enumerate({...small,pool:lost.remaining.A}).status,'dead')
  assert.deepEqual(lost.remaining.B,['X','Y','Z'])
  const names = ['不列颠','法兰克','玛雅','埃塞俄比亚','条顿','葡萄牙','意大利','立陶宛','日本','蒙古']
  const cuts = {pools:{A:names,B:names},turns:[
    {type:'ban',party:'A',targets:['B']},strike],log:[
    {type:'ban',party:'A',value:'立陶宛'},{type:'ban',party:'B',value:'蒙古'}]}
  const own = e.civDraft(cuts).remaining.A
  assert.deepEqual(own,names.slice(0,-1))
  cuts.turns[0].targets = ['A','B']
  const shared = e.civDraft(cuts).remaining.A
  assert.equal(shared.length,8)
  assert.equal(shared.includes('立陶宛'),false)
  const demands = Array(9).fill(own)
  const full = e.enumerate({pool:own,slots:demands,limit:1000000})
  assert.ok(full.complete)
  assert.equal(full.solutions.length,362880)
  assert.equal(new Set(full.solutions.map(row => [0,3,6].map(i => row.slice(i,i+3).sort().join('/')).join('|'))).size,1680)
  assert.equal(e.enumerate({pool:shared,slots:demands,limit:120000}).status,'dead')
  console.log('OK P03 protection, X03, M34 named/grouped',full.solutions.length,1680)
}

// A neutral manual registration. This uses no party name, seat count or map from the kit sample.
function registered(n, bench=false) {
  const ids = ['左','右']
  const parties = ids.map(id => ({id,seats:Array.from({length:n},(_,i) => id+(i+1))}))
  const roster = parties.flatMap(({id:party,seats}) => seats.map(seat => ({
    seat,party,player:'人'+seat,bench:bench ? ['替'+seat] : []
  })))
  return {parties,format:{text:'公开合成，首局固定，首负方主场为第二局，余图决胜。全队跨局禁重。',equal:true,maxParties:2,
    maps:['竞技场','四湖'],civs:Array.from({length:3*n},(_,i) => '文'+i),stop:'firstMajority',bestOf:3,
    event:{kind:'public-1',edition:'届',series:'场',draw:'ruling',civs:'partySeries',roster,turns:[],
      order:[{fixed:'阿拉伯'},{loserHome:{左:'竞技场',右:'四湖'}},{sole:true}]}},
    state:{node:'pre',game:1,score:{左:0,右:0},log:[]}}
}
for (const n of [1,2,3,4]) {
  const base = open(registered(n,true))
  for (const [who,other,second,third] of [['左','右','四湖','竞技场'],['右','左','竞技场','四湖']]) {
    const r1 = result(base,who,1)
    assert.equal(view(r1).map,second)
    assert.equal(view(r1).right.choices.length,2*n)
    assert.equal(view(r1).right.choices.includes('文0'),false)
    assert.equal(view(result(r1,who,2)).status,'ended')
    const r2 = result(r1,other,2)
    assert.equal(view(r2).map,third)
    assert.equal(view(r2).right.choices.length,n)
    const rejudge = step(r2,{type:'correct',id:'change',target:'k1',winner:other})
    assert.equal(view(rejudge).game,2)
    assert.equal(view(rejudge).map,third)
    assert.equal(view(rejudge).removed[0].slot,2)
    assert.deepEqual(view(rejudge).used,['阿拉伯'])
    assert.equal(view(rejudge).score[other],1)
    assert.deepEqual(view(open(clone(rejudge.raw))),view(rejudge))
    const sub = {id:'sub',type:'sub',party:'左',seat:'左1',player:'替左1'}
    reject(base,sub,'WINDOW')
    reject(r1,{...sub,player:'替右1'},'PLAYER')
    const changed = step(r1,sub)
    assert.equal(view(changed).results[0].lineup[0].player,'人左1')
    assert.equal(view(changed).lineup[0].player,'替左1')
    assert.deepEqual(view(changed).lineup.slice(1),view(r1).lineup.slice(1))
    reject(select(r1),sub,'WINDOW')
  }
}
{
  const input = registered(1)
  input.format.event.order[1] = {loser:true}
  const one = result(open(input),'左',1)
  assert.deepEqual(view(one).right,{type:'map',party:'右',seat:null,choices:['竞技场','四湖']})
  const two = step(one,{id:'2',type:'map',party:'右',value:'竞技场'})
  assert.deepEqual(view(two).right.choices,['文1','文2'])
  const short = registered(3)
  short.format.civs.pop()
  const less = open(short)
  assert.deepEqual(view(less).shortages,[{party:'左',needed:9,have:8},{party:'右',needed:9,have:8}])
  assert.deepEqual(e.script(less),[])
}
console.log('OK 1v1..4v4, M13, M34, M43, first loss, substitution, stale decisions')

// Attempts, continuation and adjudication. Null means reported draw, not an unknown winner.
{
  const input = e.sample('tri')
  const started = select(open(input))
  const target = 'bp-7'
  const resumed = step(started,{type:'resume',id:'save',target})
  assert.deepEqual(view(resumed).starts,[{id:target,resumes:['save']}])
  const tied = step(resumed,{type:'report',id:'draw',winner:null})
  assert.equal(view(tied).status,'ruling')
  assert.equal(view(tied).ended,false)
  reject(tied,{type:'confirm',id:'deny'},'DRAW')
  const replay = step(tied,{type:'restart',id:'again',target})
  assert.deepEqual(view(replay).starts,[{id:target,resumes:['save'],voidBy:'again'},{id:'again',resumes:[]}])
  for (const field of ['picks','map','lineup','score','used','game']) assert.deepEqual(view(started)[field],view(replay)[field])
  const first = result(replay,'B',1)
  assert.equal(view(first).results[0].start,'again')
  assert.deepEqual(view(first).used,['M1'])
  const second = result(first,'A',2)
  const third = result(second,'C',3)
  const decided = step(third,{id:'amend',type:'correct',target:'k1',winner:'A'})
  assert.deepEqual(view(decided).score,{A:2,B:0,C:0})
  assert.deepEqual(view(decided).used,['M1','M2'])
  assert.equal(view(decided).removed[0].slot,3)
  assert.equal(view(decided).right,null)
  const repoint = step(decided,{id:'amend-2',type:'correct',target:'amend',winner:'B'})
  assert.equal(view(repoint).map,'M4')
  assert.deepEqual(view(repoint).picks,[])
  assert.deepEqual(view(third).score,{A:1,B:1,C:1})
  reject(repoint,{id:'old',type:'undo',target:'k3'},'TARGET')
  const back = step(third,{id:'u1',type:'undo',target:'k1'})
  assert.equal(view(back).status,'pending')
  assert.deepEqual(view(back).score,{A:0,B:0,C:0})
  assert.deepEqual(view(back).removed.map(g => g.slot),[2,3])
  input.format.event.draw = 'zero'
  const drawn = result(open(input),null,1)
  assert.equal(view(drawn).completed,1)
  assert.equal(view(drawn).game,2)
  assert.deepEqual(view(drawn).score,{A:0,B:0,C:0})
  assert.deepEqual(view(drawn).used,['M1'])
}
console.log('OK X01/X04, draws, resume, restart, early closure and reopening')

{
  const simple = open({format:'待议',parties:['临时甲','临时乙'],state:'待配对'})
  assert.equal(view(simple).status,'conditional')
  assert.equal(view(simple).right,null)
  assert.equal(view(simple).used,null)
  assert.equal(view(open(c.sample('duel'))).status,'conditional')
  const input = e.sample('asym')
  const first = result(open(input),'A',1)
  const variation = (change, status, code) => {
    const raw = clone(first.raw)
    change(raw)
    const v = view(open(raw))
    assert.equal(v.status,status)
    assert.equal(v.right,null)
    assert.equal(v.issues[0].code,code)
  }
  variation(r => { r.format.maps[0]='N' },'conflict','CHOICE')
  variation(r => { r.format.civs[0]='N' },'conflict','CHOICE')
  variation(r => { r.parties[0].seats.pop() },'conflict','LINEUP')
  variation(r => { r.format.event.order.pop() },'conflict','ORDER')
  variation(r => { r.state.log.splice(1,1) },'conflict','TURN')
  variation(r => { r.state.log.at(-1).winner='B' },'conditional','UNSUPPORTED')
  variation(r => { r.state.score.A=2 },'conflict','TOTAL')
  variation(r => { r.format.weirdRule='特殊条款' },'conditional','REVIEW')
  variation(r => { delete r.format.event.turns },'conditional','MISSING')
  variation(r => { delete r.state.log },'conditional','REVIEW')
  variation(r => { r.state.node='post' },'conditional','NODE')
  variation(r => { r.format.maps=[] },'conflict','MAP_CAPACITY')
  variation(r => { r.format.civs=['C1'] },'conflict','CIV_CAPACITY')
  input.format.event.tieNote = '同分时另请裁判'
  input.format.maps = ['北','南','东']
  input.format.civs = ['甲','乙']
  assert.equal(view(select(open(input))).map,'北')
  assert.deepEqual(view(select(open(input))).picks.map(p => p.civ),['甲','乙','甲'])
}
console.log('OK conditional intake, missing steps, localized conflicts, changed pools')
{
  const parties = ['A','B','C']
  const league = {parties,points:{win:3,draw:1,loss:0},games:[
    {id:'ab',a:'A',b:'B',result:'A'},{id:'bc',a:'B',b:'C',result:'B'},{id:'ca',a:'C',b:'A',result:null}],advance:2}
  const table = e.standings(league)
  assert.deepEqual(table.totals,{A:3,B:3,C:0})
  assert.equal(table.complete,true)
  assert.deepEqual(table.qualified,[])
  assert.deepEqual(table.cases.map(c => c.scores),[{A:3,B:3,C:3},{A:6,B:3,C:0},{A:4,B:3,C:1}])
  assert.deepEqual(table.cases[0].ruling,parties)
  assert.equal(table.cases[0].seats,2)
  assert.deepEqual(table.cases[1].qualified,['A','B'])
  assert.deepEqual(table.cases[2].qualified,['A','B'])
  assert.equal(e.standings({...league,limit:1}).qualified,null)
  assert.equal(e.standings({...league,games:[...league.games,league.games[0]]}).errors[0].code,'DUPLICATE')
  league.games[2].result = {draw:true}
  assert.deepEqual(e.standings(league).qualified,['A','B'])
  const fixtures = [
    {id:'u1',a:'A',b:'B',winner:'B'},{id:'u2',a:'C',b:{bye:true}},
    {id:'u3',a:{winner:'u1'},b:{winner:'u2'}},
    {id:'l1',a:{loser:'u1'},b:{loser:'u3'}},
    {id:'free',a:'A',b:null}]
  const bracket = e.schedule({parties,fixtures}).fixtures
  assert.equal(bracket[1].status,'bye')
  assert.deepEqual([bracket[2].a.party,bracket[2].b.party],['B','C'])
  assert.deepEqual([bracket[3].a.party,bracket[3].b.party],['A',null])
  assert.equal(bracket[4].status,'conditional')
  fixtures[2].winner = 'C'
  const changed = e.schedule({parties,fixtures}).fixtures
  assert.equal(changed[3].b.party,'B')
  assert.equal(changed[3].status,'ready')
  fixtures[0].winner = 'A'
  assert.equal(e.schedule({parties,fixtures}).fixtures[3].a.party,'B')
  fixtures[0].winner = 'C'
  assert.equal(e.schedule({parties,fixtures}).errors[0].code,'RESULT')
  const ctx = vm.createContext({})
  for (const file of ['core','event']) vm.runInContext(fs.readFileSync(require.resolve('../kit/'+file+'.js'),'utf8'),ctx)
  const other = vm.runInContext("WR.event.read(WR.event.script(WR.core.open(WR.event.sample('tri'))).reduce(WR.event.apply,WR.core.open(WR.event.sample('tri'))))",ctx)
  assert.deepEqual(clone(other),view(select(open(e.sample('tri')))))
  const start = vm.runInContext("const A=WR.core,B=WR.event,origin=A.open(B.sample('tri')); B.script(origin).reduce(B.apply,origin)",ctx)
  assert.equal(ctx.WR.event.openingEligible(start),true)
  assert.equal(e.openingEligible(start),false)
  assert.equal(ctx.WR.event.openingEligible(select(open(e.sample('tri')))),false)
  assert.ok(ctx.WR.event.apply(start,{type:'report',id:'r',winner:'C'}).ok)
  assert.equal(ctx.WR.event.openingEligible(start),false)
}
console.log('OK conditional standings, draw, bracket, bye, global WR')

// Review regressions. A seat number or slot number alone does not identify the actor or attempt.
{
  const exercise = registered(2,true)
  exercise.state.cut = {ms:5,seq:1}
  const at = {ms:2,seq:1}
  const row = {id:'my',kind:'fact',source:'私人材料',at,value:'初始',
    allow:['左1','左2'],known:{左1:at,左2:at}}
  exercise.state.evidence = [row]
  const original = result(open(exercise),'左',1)
  const swap = {id:'sub',type:'sub',party:'左',seat:'左1',player:'替左1'}
  const fresh = step(original,swap)
  assert.equal(c.view(original,'左1').evidence.length,1)
  assert.deepEqual(c.view(fresh,'左1').evidence,[])
  assert.deepEqual(c.view(fresh,'左2'),c.view(original,'左2'))
  assert.deepEqual(fresh.raw.state.evidence[0].known,{左2:at})
  assert.deepEqual(fresh.raw.state.evidence[0].allow,['左2'])
  assert.equal(c.restore(fresh,original,fresh.revision).errors[0].code,'RECHECK')
  const noEvidence = clone(exercise)
  noEvidence.state.evidence = []
  assert.deepEqual(view(step(result(open(noEvidence),'左',1),swap)),view(fresh))
  const restored = clone(fresh.raw)
  restored.state.evidence = [{...row,value:'替补后来取得的材料'}]
  const withEvidence = c.revise(fresh,restored,fresh.revision)
  const second = select(withEvidence)
  const changed = clone(second.raw)
  changed.state.gameMs = 540000
  const underway = c.revise(second,changed,second.revision)
  assert.equal(view(underway).map,'四湖')
  assert.equal(view(underway).lineup[0].player,'替左1')
  const old = view(underway).starts[0].id
  const adjudicated = step(underway,{type:'correct',target:'k1',id:'judge',winner:'右'})
  assert.equal(view(adjudicated).map,'竞技场')
  assert.equal(view(adjudicated).node,'between')
  assert.deepEqual(view(adjudicated).starts,[])
  assert.equal(adjudicated.state.gameMs,0)
  assert.equal(underway.state.gameMs,540000)
  assert.equal(view(adjudicated).lineup[0].player,'人左1')
  assert.deepEqual(c.view(adjudicated,'左1').evidence,[])
  assert.deepEqual(c.view(adjudicated,'左2'),c.view(underway,'左2'))
  const back = step(underway,{type:'undo',target:'k1',id:'undo'})
  assert.equal(back.state.gameMs,null)
  assert.equal(view(back).lineup[0].player,'人左1')
  assert.deepEqual(c.view(back,'左1').evidence,[])
  assert.deepEqual(c.view(back,'左2'),c.view(underway,'左2'))
  const again = step(underway,{type:'restart',id:'new',target:old})
  assert.equal(again.state.gameMs,0)
  reject(again,{type:'report',id:'delayed',target:old,winner:'左'},'TARGET')
  reject(select(adjudicated),{type:'report',id:'delayed',target:old,winner:'左'},'TARGET')
  assert.equal(view(step(again,{type:'report',id:'now',target:'new',winner:'左'})).status,'pending')
  const unchanged = step(underway,{type:'resume',id:'resume',target:old})
  assert.equal(unchanged.state.gameMs,540000)
  assert.deepEqual(c.view(unchanged,'左1'),c.view(underway,'左1'))
  const clash = e.schedule({parties:['A','B'],fixtures:[
    {id:'1',a:'A',b:'B'},{id:'2',a:{winner:'1'},b:{winner:'1'}}]})
  assert.equal(clash.errors[0].code,'PAIR')
}
console.log('OK review: identity, re-grant, return, ordered reporting, clock and slot conflict')

// R2 source regression. Matching a revision count or replaying a log cannot
// manufacture an opening. A new trusted prefix requires an actual local A root.
{
  const eligible = e.openingEligible
  const advance = (room, actions) => actions.reduce(step,room)
  const pad = (room, count) => {
    for (let i = 0; i < count; i++) {
      const input = clone(room.raw)
      input.state.cut = {ms:i+1,seq:0}
      room = c.revise(room,input,room.revision)
      assert.ok(room.ok)
    }
    return room
  }
  for (const bad of [null,undefined,0,false,'play',{},Object.freeze({revision:1})])
    assert.equal(eligible(bad),false)
  let openings = 0, imports = 0
  for (const kind of ['duel','asym','tri']) {
    const root = open(e.sample(kind))
    assert.equal(eligible(root),false)
    const actions = e.script(root)
    assert.equal(actions.length,kind === 'tri' ? 7 : kind === 'asym' ? 6 : 5)
    const played = advance(root,actions)
    assert.equal(eligible(played),true)
    assert.equal(eligible(clone(played)),false)
    assert.equal(eligible(Object.freeze({...played})),false)
    assert.equal(e.apply(Object.freeze({...root}),actions[0]).errors[0].code,'HISTORY')
    // A successful edit from pre does not depart play. The edited branch still loses provenance.
    assert.equal(eligible(select(pad(root,1))),false)
    assert.equal(eligible(played),true)
    for (let n=1;n<=actions.length;n++) {
      const partial = advance(root,actions.slice(0,n))
      const cold = open(clone(partial.raw))
      const patched = pad(cold,n)
      assert.equal(patched.revision,patched.raw.state.log.length + 1)
      for (const other of [cold,patched]) {
        const finished = advance(other,actions.slice(n))
        assert.deepEqual(view(finished),view(played))
        assert.equal(eligible(finished),false)
        assert.equal(eligible(step(finished,actions.at(-1))),false)
        const later = select(result(finished,'A',1))
        assert.equal(view(later).game,2)
        assert.equal(eligible(later),false)
        imports++
      }
    }
    // Probing any BP-only branch, idempotent retries and failed writes leave the window open.
    assert.equal(eligible(played),true)
    assert.deepEqual(e.script(root),actions)
    const preview = advance(root,actions.map(a => ({...a,id:'probe-'+a.id})))
    assert.equal(eligible(played),true)
    assert.equal(step(played,actions[0]),played)
    assert.equal(eligible(played),true)
    reject(played,{type:'report',id:'bad',winner:'A',target:'absent'},'TARGET')
    reject(played,{type:'restart',id:'bad',target:'absent'},'TARGET')
    assert.equal(eligible(played),true)
    const otherRoot = open(clone(root.raw))
    const independent = select(otherRoot)
    let cursor = root
    for (let slot=1;slot<=3;slot++) {
      const bp = e.script(cursor)
      const early = advance(cursor,bp.slice(0,-1))
      assert.equal(eligible(early),false)
      const live = step(early,bp.at(-1))
      assert.equal(view(live).game,slot)
      assert.equal(eligible(live),true)
      assert.equal(c.advancedThrough(root,'play'),slot-1)
      assert.equal(eligible(open(live.raw)),false)
      assert.equal(eligible(live),true)
      openings++
      const report = {type:'report',id:'r'+slot,target:bp.at(-1).id,winner:slot===2?'B':'A'}
      const pending = step(live,report)
      assert.equal(c.advancedThrough(root,'play'),slot)
      assert.equal(eligible(live),false)
      assert.equal(eligible(pending),false)
      assert.equal(eligible(step(live,bp.at(-1))),false)
      assert.equal(eligible(step(early,bp.at(-1))),false)
      assert.equal(eligible(advance(cursor,bp)),false)
      assert.equal(eligible(advance(root,live.raw.state.log)),false)
      assert.equal(eligible(advance(cursor,bp.map(a => ({...a,id:'copy-'+a.id})))),false)
      assert.equal(eligible(played),false)
      assert.equal(eligible(preview),false)
      assert.equal(eligible(independent),true)
      cursor = step(pending,{type:'confirm',id:'k'+slot,target:report.id})
      assert.equal(eligible(cursor),false)
    }
    assert.equal(view(cursor).ended,true)
    const retracted = step(cursor,{type:'undo',id:'u2',target:'k2'})
    const reconfirmed = step(retracted,{type:'confirm',id:'k2-alt',target:'r2'})
    assert.equal(view(reconfirmed).game,3)
    assert.equal(eligible(select(reconfirmed)),false)
    for (const type of ['restart','resume']) {
      const base = open(e.sample(kind)), first = select(base)
      const old = view(first).starts[0].id
      assert.equal(eligible(first),true)
      const changed = step(first,{type,id:'later',target:old})
      assert.equal(eligible(first),false)
      assert.equal(eligible(changed),false)
      assert.equal(eligible(select(base)),false)
      assert.equal(eligible(select(result(changed,'A',1))),true)
    }
  }
  for (const change of [
    input => { input.state.cut = {ms:1} },
    input => { delete input.state.cut },
    input => { input.state.gameMs = 1000 }
  ]) {
    const input = e.sample('duel')
    change(input)
    assert.equal(eligible(select(open(input))),false)
  }
  // Replaying a prior result into an already active game is past the first opportunity too.
  for (const type of ['correct','undo']) {
    const next = result(open(e.sample('asym')),'A',1), active = select(next)
    assert.equal(eligible(active),true)
    const late = step(active,{id:'change',type,target:'k1',...(type === 'correct' ? {winner:'B'} : {})})
    assert.equal(eligible(active),false)
    assert.equal(eligible(late),false)
    assert.equal(eligible(select(next)),false)
  }
  console.log('OK R2 opening sources, live slots',openings,'cold/padded prefix cases',imports)
}

// Second R2 return. Each ordinary edit/restore case owns a fresh A root.
// Retaining a direct start or repeating its prefix cannot undo the host's play progress.
{
  const eligible = e.openingEligible
  let cases = 0, editedReports = 0
  for (const kind of ['duel','asym','tri']) for (const slot of [1,2,3]) {
    for (const mode of ['same','cut','restore']) {
      const root = open(e.sample(kind))
      let before = root
      for (let i=1;i<slot;i++) before = result(before,i === 1 ? 'A' : 'B',i)
      const live = select(before), sibling = select(before), fresh = select(open(clone(root.raw)))
      const oldView = view(live)
      assert.equal(oldView.game,slot)
      assert.notEqual(live,sibling)
      assert.equal(c.advancedThrough(root,'play'),slot-1)
      assert.equal(eligible(live),true)
      assert.equal(eligible(sibling),true)
      assert.equal(c.revise(live,live.raw,0).errors[0].code,'STALE')
      assert.equal(c.restore(live,sibling,live.revision).errors[0].code,'HISTORY')
      assert.equal(c.revise(live,{...live.raw,parties:[]},live.revision).errors[0].code,'INVALID')
      assert.equal(c.advancedThrough(root,'play'),slot-1)
      assert.equal(eligible(live),true)
      assert.equal(eligible(sibling),true)
      const changed = clone(live.raw)
      if (mode === 'cut') changed.state.cut = {ms:1,seq:0}
      const next = mode === 'restore' ? c.restore(live,root,live.revision)
        : c.revise(live,changed,live.revision)
      assert.ok(next.ok)
      for (const r of [root,before,live,sibling,next]) {
        assert.equal(c.advancedThrough(r,'play'),slot)
        assert.equal(eligible(r),false)
      }
      if (mode === 'restore') {
        assert.equal(next.state.node,'pre')
        assert.equal(eligible(select(next)),false)
      } else {
        assert.deepEqual(view(next),oldView)
        const restored = c.restore(next,live,next.revision)
        assert.ok(restored.ok)
        assert.deepEqual(view(restored),oldView)
        assert.equal(eligible(restored),false)
        const reported = step(next,{type:'report',id:'edit-r',winner:'A',target:oldView.starts[0].id})
        const confirmed = step(reported,{type:'confirm',id:'edit-k',target:'edit-r'})
        assert.equal(view(confirmed).completed,slot)
        assert.equal(view(confirmed).results.at(-1).winner,'A')
        assert.equal(eligible(confirmed),false)
        assert.equal(eligible(select(confirmed)),false)
        editedReports++
      }
      assert.equal(eligible(live),false)
      assert.equal(eligible(sibling),false)
      assert.equal(eligible(select(before)),false)
      assert.equal(eligible(live.raw.state.log.reduce(step,root)),false)
      assert.equal(eligible(fresh),true)
      assert.deepEqual(view(live),oldView)
      assert.equal(c.advancedThrough(root,'play'),slot)
      if (slot < 3) {
        const later = select(result(live,slot === 1 ? 'A' : 'B',slot))
        assert.equal(view(later).game,slot+1)
        assert.equal(eligible(later),true)
        assert.equal(eligible(live),false)
      }
      cases++
    }
  }
  console.log('OK R2 A revision/restore, independent roots',cases,'edited reports and confirmations',editedReports)
}

// Third R2 return. Import on a sibling that has never departed play in the tested root.
// Build valid later histories in a *different* room, so their reports cannot close our test by accident.
{
  const eligible = e.openingEligible, unknown = Number.MAX_SAFE_INTEGER
  let prefixes = 0, imports = 0, bounded = 0
  let omitted = 0, rewritten = 0, added = 0, revised = 0
  const winners = room => view(room).results.map(g => g.winner)
  for (const kind of ['duel','asym','tri']) {
    const source = open(e.sample(kind)), bp = e.script(source)
    const start = bp.reduce(step,source), target = bp.at(-1).id
    const report = {type:'report',id:'r1',target,winner:'A'}
    const confirm = {type:'confirm',id:'k1',target:'r1'}
    const first = p => step(step(p,report),confirm)
    const pending = step(start,report)
    const between = step(pending,confirm)
    const undo = step(between,{type:'undo',id:'u1',target:'k1'})
    const rejudge = step(between,{type:'correct',id:'x1',target:'k1',winner:'B'})
    const restarted = step(start,{type:'restart',id:'restart',target})
    const resumed = step(start,{type:'resume',id:'resume',target})
    const clock = clone(start.raw)
    clock.state.gameMs = 1
    const second = step(select(between),{type:'report',id:'r2',winner:'B'})
    const post = result(between,'A',2)
    const cases = [
      [pending.raw,1],[between.raw,1],[restarted.raw,1],[resumed.raw,1],[clock,1],
      [second.raw,2],[post.raw,2,'2-alt'],[undo.raw,unknown],[rejudge.raw,unknown]
    ]
    for (let n=0;n<bp.length;n++) {
      prefixes++
      for (const [input,limit,gameTwoId=2] of cases) {
        const root = open(e.sample(kind)), independent = select(open(e.sample(kind)))
        const early = bp.slice(0,n).reduce(step,root)
        const live = bp.slice(n).reduce(step,early), sibling = select(root)
        const original = view(live)
        assert.notEqual(live,sibling)
        assert.equal(eligible(live),true)
        assert.equal(eligible(sibling),true)
        assert.deepEqual(e.script(early),bp.slice(n))
        assert.equal(c.revise(early,input,0).errors[0].code,'STALE')
        assert.equal(c.revise(early,{...input,parties:[]},early.revision).errors[0].code,'INVALID')
        assert.equal(c.advancedThrough(live,'play'),0)
        assert.equal(c.exposedThrough(live),0)
        assert.equal(eligible(live),true)
        const imported = c.revise(early,input,early.revision)
        assert.ok(imported.ok)
        assert.notEqual(view(imported).results,null)
        assert.equal(c.descends(imported,live),false)
        for (const r of [root,early,imported,live,sibling,select(early),select(root)]) {
          assert.equal(c.advancedThrough(r,'play'),0)
          assert.equal(c.exposedThrough(r),limit)
          assert.equal(eligible(r),false)
        }
        assert.equal(eligible(independent),true)
        assert.deepEqual(view(live),original)
        const restored = c.restore(imported,early,imported.revision)
        assert.ok(restored.ok)
        assert.equal(c.exposedThrough(restored),limit)
        assert.equal(eligible(live),false)
        assert.equal(eligible(select(root)),false)
        // Preserve the exact first report, including its explicit target.
        // The counterfactual B win following an imported A-A uses fresh IDs.
        const two = select(first(live))
        assert.equal(view(two).game,2)
        assert.deepEqual(winners(two),['A'])
        assert.equal(c.advancedThrough(two,'play'),1)
        assert.equal(c.exposedThrough(two),limit)
        assert.equal(eligible(two),limit < 2)
        const three = select(result(two,'B',gameTwoId))
        assert.equal(view(three).game,3)
        assert.deepEqual(winners(three),['A','B'])
        if (input === post.raw) {
          assert.deepEqual(winners(imported),['A','A'])
          assert.equal(view(imported).winner,'A')
        }
        assert.equal(c.advancedThrough(three,'play'),2)
        assert.equal(c.exposedThrough(three),Math.max(2,limit))
        assert.equal(eligible(three),limit < 3)
        if (limit === unknown) assert.equal(c.exposedThrough(three),unknown)
        else bounded++
        imports++
      }

      // Keep the original conflicting replay on a separate root. A result
      // valid within its own branch cannot grant a new registration window.
      for (const [later,limit,keepFirst] of [
        [pending,1,false],[between,1,false],[second,2,false],[post,2,false],[post,2,true]
      ]) {
        const root = open(e.sample(kind)), early = bp.slice(0,n).reduce(step,root)
        const live = bp.slice(n).reduce(step,early)
        const imported = c.revise(early,later.raw,early.revision)
        assert.ok(imported.ok)
        assert.ok(c.restore(imported,early,imported.revision).ok)
        assert.equal(c.exposedThrough(root),limit)
        const two = select(keepFirst ? first(live) : result(live,'A',1))
        assert.equal(c.exposedThrough(two),keepFirst ? 2 : unknown)
        assert.equal(eligible(two),false)
        const three = select(result(two,'B',2))
        assert.equal(c.exposedThrough(three),unknown)
        assert.equal(eligible(three),false)
        assert.deepEqual(winners(three),['A','B'])
        assert.deepEqual(view(imported),view(later))
        if (keepFirst) rewritten++
        else omitted++
      }
    }
    // A single, addressable undo is different from a batch of ambiguous amendments.
    function amend(one) {
      const back = step(one,{type:'undo',id:'u1',target:'k1'})
      const rechecked = step(back,{type:'confirm',id:'again',target:'r1'})
      return step(rechecked,{type:'correct',id:'rejudge',target:'again',winner:'B'})
    }
    const root = open(e.sample(kind)), amended = amend(first(select(root)))
    assert.equal(c.exposedThrough(root),1)
    assert.equal(eligible(select(root)),false)
    assert.equal(eligible(select(amended)),true)
    // At the start of slot 2, loading a prior result alone must leave slot 2 open.
    const later = select(amended)
    const evidence = c.revise(root,between.raw,root.revision)
    assert.ok(evidence.ok)
    assert.deepEqual(winners(evidence),['A'])
    assert.deepEqual(winners(later),['B'])
    assert.equal(c.exposedThrough(later),1)
    assert.equal(eligible(later),true)
    const next = c.revise(root,second.raw,root.revision)
    assert.ok(next.ok)
    assert.equal(c.advancedThrough(later,'play'),1)
    assert.equal(c.exposedThrough(later),2)
    assert.equal(eligible(later),false)
    assert.equal(eligible(select(amended)),false)
    assert.deepEqual(winners(next),['A'])
    assert.deepEqual(winners(later),['B'])

    // Original inverse conflict: first omit target, then add it to the same
    // report. Also import the second-game history directly, without a prior failure.
    for (const chain of [[between,second],[second]]) {
      const base = open(e.sample(kind)), current = amend(result(base,'A',1))
      const candidate = select(current)
      assert.equal(eligible(candidate),true)
      for (const incoming of chain) {
        const copy = c.revise(base,incoming.raw,base.revision)
        assert.ok(copy.ok)
        assert.deepEqual(view(copy),view(incoming))
        assert.equal(c.exposedThrough(candidate),unknown)
        assert.equal(eligible(candidate),false)
        assert.deepEqual(winners(candidate),['B'])
      }
      added++
    }

    // Changing an action in place is rejected by B. A separately supplied
    // self-consistent history still replays, but cannot rewrite the old result.
    for (const change of ['winner','confirmation']) {
      const base = open(e.sample(kind)), initial = select(base)
      const submitted = step(initial,report), settled = step(submitted,confirm)
      const candidate = select(settled)
      const otherReport = change === 'winner' ? {...report,winner:'B'} : report
      const otherConfirm = change === 'winner' ? {...confirm,id:'new-k'} : {type:'confirm',id:'k1'}
      if (change === 'winner') reject(submitted,otherReport,'ID_REUSE')
      else reject(settled,otherConfirm,'ID_REUSE')
      assert.equal(eligible(candidate),true)
      const alternative = step(step(select(open(e.sample(kind))),otherReport),otherConfirm)
      const imported = c.revise(base,alternative.raw,base.revision)
      assert.ok(imported.ok)
      assert.deepEqual(winners(imported),[otherReport.winner])
      assert.deepEqual(winners(settled),['A'])
      assert.equal(c.exposedThrough(candidate),unknown)
      assert.equal(eligible(candidate),false)
      revised++
    }
  }
  assert.deepEqual([prefixes,imports,bounded,imports-bounded],[18,162,126,36])
  assert.deepEqual([omitted,rewritten,added,revised],[72,18,6,6])
  console.log('OK R2 early imports, prefixes',prefixes,'cases',imports,'bounded',bounded,'unresolved',imports-bounded)
  console.log('OK R2 conflicting histories, omitted targets',omitted,'changed winners',rewritten,
    'added targets',added,'report or confirmation edits',revised)
}

// BP preview must not introduce an opening ID into the source room's host index.
// Use different IDs for the committed choices and compare independent preview/no-preview roots.
{
  assert.deepEqual(e.script(),[])
  for (const bad of [null,{},false,[],c.open({}),clone(open(e.sample('duel')))])
    assert.deepEqual(e.script(bad),[])
  let stray = 0, known = 0
  for (const kind of ['duel','asym','tri']) {
    const make = () => open(e.sample(kind))
    const scriptOne = e.script(make())
    const opening = {duel:'bp-5',asym:'bp-6',tri:'bp-7'}[kind]
    assert.equal(scriptOne.at(-1).id,opening)
    const actual = acts => acts.map(a => ({...a,id:'actual-'+a.id}))
    const commit = (p,n,winner) => {
      const submitted = step(p,{id:'r'+n,type:'report',winner,target:view(p).starts[0].id})
      return step(submitted,{id:'k'+n,type:'confirm',target:'r'+n})
    }
    const reference = commit(actual(scriptOne).reduce(step,make()),1,'A')
    const scriptTwo = e.script(reference)
    const scriptThree = e.script(commit(actual(scriptTwo).reduce(step,reference),2,'B'))
    const scripts = [scriptOne,scriptTwo,scriptThree]
    for (const slot of [1,2]) for (const real of [false,true]) {
      const observations = []
      for (const probe of [false,true]) {
        const root = make()
        const source = slot === 1 ? root : commit(actual(scriptOne).reduce(step,root),1,'A')
        const actions = scripts[slot-1]
        const original = clone(source)
        if (probe) {
          assert.deepEqual(e.script(source),actions)
          assert.deepEqual(e.script(source),actions)
          assert.deepEqual(source,original)
        }
        assert.equal(c.exposedThrough(root),slot-1)
        assert.equal(c.advancedThrough(root,'play'),slot-1)
        const p = actual(actions).reduce(step,source)
        assert.equal(e.openingEligible(p),true)
        const between = commit(p,slot,slot === 1 ? 'A' : 'B')
        const next = scripts[slot].reduce(step,between)
        assert.equal(view(next).game,slot+1)
        assert.equal(e.openingEligible(next),true)
        const v = view(next)
        const fragment = clone(between.raw)
        const target = (real ? 'actual-' : '') + actions.at(-1).id
        fragment.state.log = [{id:'stray',type:'report',winner:'B',target}]
        const amended = c.revise(between,fragment,between.revision)
        assert.ok(amended.ok)
        assert.equal(c.advancedThrough(next,'play'),slot)
        assert.equal(c.exposedThrough(next),real ? slot : Number.MAX_SAFE_INTEGER)
        assert.equal(e.openingEligible(next),real)
        assert.equal(e.openingEligible(scripts[slot].reduce(step,between)),real)
        assert.deepEqual(view(next),v)
        observations.push([view(between),v,c.exposedThrough(next),e.openingEligible(next)])
        if (real) known++
        else stray++
      }
      assert.deepEqual(observations[0],observations[1])
    }
    // A partially recorded draft may use a later default ID. The preview still skips it.
    const partial = step(make(),{...scriptOne[0],id:'bp-2'})
    assert.equal(e.script(partial)[0].id,'bp-3')
    const copy = e.script(partial)
    copy[0].value = 'changed locally'
    assert.deepEqual(e.script(partial).map(a => a.value),scriptOne.slice(1).map(a => a.value))
  }
  console.log('OK R2 BP preview independence, unknown IDs suspended',stray,'known IDs preserved',known)
}
