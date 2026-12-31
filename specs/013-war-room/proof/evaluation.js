'use strict'
const assert = require('node:assert/strict')
const fs = require('node:fs'), vm = require('node:vm'), path = require('node:path')
const A = require('../kit/core'), B = require('../kit/event'), C = require('../kit/profile')
const F = require('../kit/team'), G = require('../kit/evaluation')
const clone = x => JSON.parse(JSON.stringify(x))
const sim = {wood:100,costs:[80],capacity:60,load:60,depart:308000,deadline:330000,
  travel:[18000,18000],geometry:true,route:'main',ack:308000,third:false,retreat:false}
const coach = {authorized:true,between:true,finalized:true,shared:false,paused:false}
const main = (room,x={}) => G.read(room,{coach,sim,...x})
function step(room,action) {
  const v = B.apply(room,action)
  assert.equal(v.ok,true,JSON.stringify(v.errors))
  return v
}
const draft = r => B.script(r).reduce(step,r)
const finish = (r,winner,i) => step(step(r,{type:'report',winner,id:'r'+i}),{id:'k'+i,type:'confirm',target:'r'+i})
const relief = d => d.plans.find(x => x.id==='relief')
const closed = out => {
  assert.equal(out.ok,true)
  assert.deepEqual([out.guide,out.next,out.first,out.firstActive],[false,null,null,null])
}
const invalid = (out,code) => {
  assert.equal(out.ok,false)
  if (code) assert.equal(out.errors[0].code,code)
}
for (const tri of [false,true]) {
  const raw = B.sample(tri ? 'tri' : 'asym')
  raw.format.event.roster[0].bench=['S']
  const original = A.open(raw)
  let p = original
  const bp = [['protect','A',null,'M1'],['ban','B',null,'M3'],['map','A',null,'M1'],
    ['civ','A','A1','C1'],['civ','A','A2','C2'],['civ','B','B1','C1']]
  if (tri) bp.push(['civ','C','C1','C1'])
  for (const [i,[type,party,seat,value]] of bp.entries()) p=step(p,{id:'d'+i,type,party,seat,value})
  const first = G.freeze(p,{party:'A',sim})
  assert.equal(first.ok,true)
  assert.equal(G.freeze(p,{sim:clone(sim)}),first)
  invalid(G.freeze(p,{sim:{...sim,load:61}}),'ID_REUSE')
  invalid(G.freeze(p,{party:undefined,sim:{...sim,load:61}}))
  invalid(G.freeze(A.revise(p,p.raw,p.revision),{sim}),'WINDOW')
  const duplicate=clone(p.raw)
  duplicate.state.log.push(duplicate.state.log.at(-1))
  invalid(G.freeze(A.revise(p,duplicate,p.revision),{sim}),'WINDOW')
  invalid(G.freeze(A.open(p.raw),{sim}),'WINDOW')
  invalid(G.freeze(clone(p),{sim}),'WINDOW')
  closed(main(p,{first}))
  const one = (room,extra={}) => main(room,{first,sim:{...sim,third:tri},...extra})
  const pending = step(p,{type:'report',winner:tri?'C':'A',id:'r'})
  closed(one(pending))
  invalid(G.freeze(pending,{sim}),'WINDOW')
  assert.deepEqual(B.read(pending).used,[])
  const confirm = {type:'confirm',id:'k',target:'r'}
  const done = step(pending,confirm), after = one(done)
  assert.equal(after.guide,true)
  assert.equal(after.firstActive,true)
  assert.deepEqual(after.outcome.score,tri ? {A:0,B:0,C:1} : {A:1,B:0})
  assert.deepEqual(after.outcome.used,['M1'])
  assert.deepEqual(after.outcome.available,['M2'])
  assert.equal(after.outcome.map,'M2')
  assert.deepEqual(relief(after.first).tasks.map(x => [x.seat,x.role]),[['A1','前哨'],['A2','后备']])
  const card = relief(after.next)
  assert.deepEqual(card.tasks.map(x => [x.seat,x.role]),[['A1','后备'],['A2','前哨']])
  assert.equal(card.tasks[1].relief,'A1')
  assert.equal(card.check.fallback,tri?'home':'reserve')
  assert.equal(relief(after.first).check.fallback,'reserve')
  if (tri) {
    const ask = third => relief(one(done,{party:'B',sim:{...sim,ack:'solo',third}}).next)
    assert.equal(ask(false).check.fallback,'reserve')
    assert.equal(ask(true).check.fallback,'home')
    assert.equal(ask(true).tasks[0].role,'独立')
    assert.deepEqual(ask(true).tasks[0].notify,[])
  }
  assert.equal(step(done,confirm),done)
  invalid(B.apply(done,{...confirm,target:'x'}),'ID_REUSE')
  const corrected=step(done,{type:'correct',id:'change',target:'k',winner:'B'})
  assert.deepEqual(one(corrected).outcome.score,tri?{A:0,B:1,C:0}:{A:0,B:1})
  assert.deepEqual(one(corrected).first,after.first)
  assert.deepEqual(one(corrected).outcome.used,['M1'])
  const substitute=step(corrected,{id:'s',type:'sub',party:'A',seat:'A1',player:'S'})
  assert.equal(relief(one(substitute).next).tasks[0].player,'S')
  assert.equal(relief(one(substitute).first).tasks[0].player,'person-A1')
  const undone=step(substitute,{id:'u',type:'undo',target:'change'})
  closed(one(undone))
  assert.equal(B.read(undone).game,1)
  assert.deepEqual(B.read(undone).score,tri?{A:0,B:0,C:0}:{A:0,B:0})
  assert.deepEqual(B.read(undone).used,[])
  assert.equal(B.read(undone).map,'M1')
  const restored = step(undone,{...confirm,id:'k2'})
  const business = d => ({...d,choices:d.choices.map(c => ({...c,
    actions:c.actions.map(({id,...a}) => a)}))})
  assert.notEqual(one(restored).next.choices[0].actions[0].id,after.next.choices[0].actions[0].id)
  assert.deepEqual(business(one(restored).next),business(after.next))
  assert.deepEqual(one(restored).first,after.first)
  const reopened = step(undone,{id:'new',type:'restart',target:first.key.start})
  closed(one(reopened))
  const resumed = step(reopened,{id:'continue',type:'resume',target:'new'})
  assert.equal(B.read(resumed).starts[0].voidBy,'new')
  assert.deepEqual(B.read(resumed).starts[1],{id:'new',resumes:['continue']})
  const redone=one(finish(resumed,'A',3))
  assert.equal(redone.firstActive,false)
  assert.deepEqual(redone.first,after.first)
  assert.deepEqual(redone.outcome.used,['M1'])
  const changed=clone(done.raw)
  if (tri) changed.format.maxParties=2
  else changed.format.equal=true
  const prohibited=A.revise(done,changed,done.revision)
  closed(one(prohibited))
  assert.equal(B.read(prohibited).issues[0].code,tri?'TOO_MANY':'UNEQUAL')
  assert.deepEqual(one(A.restore(prohibited,done,prohibited.revision)),after)
  for (const k of Object.keys(coach)) {
    const missing=clone(coach)
    delete missing[k]
    for (const wrong of [missing,{...coach,[k]:!coach[k]},{...coach,[k]:1}]) {
      closed(one(done,{coach:wrong}))
      assert.deepEqual(one(done,{coach:wrong}),one(done,{coach:wrong,sim:{...sim,load:'61'},context:'hidden'}))
    }
  }
  closed(G.read(done,{first,sim}))
  for (const s of [null,{},false,{...sim,load:61},{...sim,ack:null},undefined]) closed(one(done,{sim:s}))
  assert.equal(one(done,{first:clone(first)}).first,null)
  assert.equal(one(A.open(done.raw)).first,null)
  assert.equal(one(done,{party:'B',sim:{...sim,ack:'solo'}}).first,null)
  const snapshot=one(done)
  snapshot.first.plans=[]
  assert.deepEqual(one(done),after)
  const last = draft(done), state = F.exercise(last), ticket = F.ticket(state,'A2')
  const ended = finish(last,tri?'C':'A',4)
  closed(one(ended))
  closed(one(ended,{archive:true}))
  closed(one(ended,{archive:{state,ticket}}))
  state.phase='post'
  closed(one(ended,{archive:{state,ticket}}))
  state.items.push({...state.items[0],ref:'g-review',kind:'lesson',party:'A',body:'复看开局'})
  const approved = one(ended,{archive:{state,ticket}})
  assert.deepEqual([approved.guide,approved.next,approved.first],[false,null,after.first])
  for (const viewer of ['ghost','B1']) closed(one(ended,{viewer,archive:{state,ticket}}))
  closed(one(ended,{archive:{state:F.revoke(state,'A2'),ticket}}))
  closed(one(ended,{archive:{state:F.reissue(state,'A2'),ticket}}))
  closed(one(ended,{archive:{state,ticket:F.ticket(state,'B1')}}))
  closed(one(ended,{archive:{state:{...state,items:[]},ticket}}))
  const sibling=clone(state)
  sibling.event.picks[0].civ='C4'
  closed(one(ended,{archive:{state:sibling,ticket}}))
  const otherRules=clone(last.raw)
  otherRules.format.stop='all'
  const foreign=F.exercise(A.open(otherRules))
  foreign.phase='post'
  foreign.items.push(clone(state.items.at(-1)))
  closed(one(ended,{archive:{state:foreign,ticket:F.ticket(foreign,'A2')}}))
  assert.deepEqual(one(done),after)
}
console.log('G01 OK · P01/P02, X04/05/07, seal once, amendments, window, archive, restore')

function homes(n) {
  const parties = ['A','B'].map(id => ({id,seats:Array.from({length:n},(_,i) => id+(i+1))}))
  const roster = parties.flatMap(p => p.seats.map(seat => ({party:p.id,seat,player:'p'+seat,bench:['q'+seat]})))
  const input=B.sample('duel')
  input.parties=parties
  Object.assign(input.format,{maps:['竞技场','四湖'],civs:Array.from({length:n*3},(_,i) => 'Y'+i),
    text:'首负方主场第二局，余图决胜，整队跨局禁重。'})
  Object.assign(input.format.event,{roster,series:'home'+n,civs:'partySeries',turns:[],
    order:[{fixed:'阿拉伯'},{loserHome:{A:'竞技场',B:'四湖'}},{sole:true}]})
  return A.open(input)
}
for (const n of [3,4]) for (const [win,other,next,third] of [['A','B','四湖','竞技场'],['B','A','竞技场','四湖']]) {
  const p=draft(homes(n)), first=G.freeze(p,{sim}), one=r => main(r,{first})
  const k1=finish(p,win,1)
  assert.equal(relief(one(k1).next).map,next)
  assert.equal(one(k1).outcome.right.choices.length,2*n)
  const changed=step(k1,{type:'sub',id:'sub',party:'A',seat:'A1',player:'qA1'})
  const task = r => relief(one(r).next).tasks
  assert.equal(task(changed)[0].player,'qA1')
  assert.deepEqual(task(changed).slice(1),task(k1).slice(1))
  closed(one(finish(draft(k1),win,2)))
  const tied=finish(draft(k1),other,2)
  assert.deepEqual(one(tied).outcome.score,{A:1,B:1})
  assert.equal(relief(one(tied).next).map,third)
  assert.equal(one(tied).outcome.right.choices.length,n)
  const amend=step(tied,{type:'correct',id:'c',target:'k1',winner:other})
  assert.equal(one(amend).outcome.game,2)
  assert.equal(relief(one(amend).next).map,third)
  assert.deepEqual(one(amend).outcome.used,['阿拉伯'])
  assert.deepEqual(one(amend).first,one(k1).first)
}
console.log('G02 OK · M34/M43, both home orders, 2–0 stop, 1–1 resume, substitute and dependent suffix')

// Only the current, already-public subset reaches C. The bench entry is known
// before the first game. Prior series remain bound to their own opportunities.
{
  const raw = B.sample('tri'), profile = C.sample()
  raw.format.event.edition='cup-26'
  raw.format.event.roster.forEach((x,i) => {x.player='p0'+(i+1)})
  raw.format.event.roster[0].bench=['S']
  raw.state.cut=profile.state.cut
  raw.state.evidence=profile.state.evidence
  const row=(x,id) => x.state.evidence.find(e => e.id===id)
  for (const e of raw.state.evidence) e.value.map='M2'
  row(raw,'scope').value.format=clone(raw.format)
  const o={viewer:'A2',publicRefs:raw.state.evidence.map(x => x.id),
    context:{build:'demo-1',mode:'2+1+1',map:'M2',level:'demo-even',rules:'open-1',metric:'north-v1',
      roles:[{party:'A',seat:'A1',role:'机动',civ:'C1'},{party:'A',seat:'A2',role:'边路',civ:'C2'},
        {party:'B',seat:'B1',role:'独立',civ:'C3'},{party:'C',seat:'C1',role:'独立',civ:'C4'}]}}
  const opening=draft(A.open(raw)), first=G.freeze(opening,{sim})
  const done=finish(opening,'C',1)
  const view=(r,opts={}) => main(r,{first,...o,...opts})
  const base=view(done)
  assert.equal(base.next.history.status,'candidate')
  assert.deepEqual(relief(base.next).watch.find(x => x.seat==='A1').choices,[3,4])
  assert.deepEqual(relief(base.first).watch,[])
  assert.deepEqual(relief(view(done,{publicRefs:[]}).next).watch,[])
  const moved=step(done,{id:'s',type:'sub',party:'A',seat:'A1',player:'S'})
  assert.equal(view(moved).next.history.reason,'LINEUP')
  assert.deepEqual(view(moved).first,base.first)
  assert.equal(relief(view(moved).next).tasks[0].player,'S')
  for (const hide of [r => {r.known.A2=null},r => {r.allow=[]},
    r => {r.known.A2={ms:raw.state.cut.ms+1,seq:1}}]) {
    const changed=clone(done.raw)
    hide(row(changed,'a2'))
    const a=view(A.revise(done,changed,done.revision))
    row(changed,'a2').value={type:'profile.scope',replacement:'private'}
    const d=view(A.revise(done,changed,done.revision))
    assert.deepEqual(a,d)
    assert.deepEqual(a.first,base.first)
    assert.deepEqual(relief(a.next).watch.find(x => x.seat==='A1').choices,[2,3])
  }
  const changed=clone(done.raw)
  row(changed,'a2').value.action='hold'
  assert.deepEqual(view(A.revise(done,changed,done.revision),{publicRefs:['scope']}),view(done,{publicRefs:['scope']}))
  assert.deepEqual(view(done),base)
}
console.log('G03 OK · C/D, substitution, visible removal, hidden/late/uncatalogued invariance')

{
  const p=draft(homes(4)), start=B.read(p).starts[0].id
  const entries=['A1','A2','A3','A4','B1','B2','B3','B4'].map((seat,i) => ({id:'d'+i,
    edition:'exercise',series:'home4',slot:1,start,party:seat[0],seat,player:'p'+seat,
    at:{ms:0,seq:0},advice:i===4?null:'relief'}))
  for (const k of Object.keys(entries[0])) {
    const missing=clone(entries)
    delete missing[0][k]
    invalid(G.register(p,missing))
  }
  for (const bad of [{at:{ms:0,seq:1}},{at:{ms:1000000,seq:1}},{seat:'A3'},{player:'pA3'},
      {advice:'unknown'},{start:'another'},{slot:'1'},{series:'other'}])
    invalid(G.register(p,[{...entries[0],...bad}]))
  invalid(G.register(p,[...entries,{...entries[0],id:'duplicate'}]),'DUPLICATE')
  const registration=G.register(p,entries)
  assert.equal(registration.ok,true)
  assert.equal(G.register(p,clone(entries)),registration)
  invalid(G.register(p,entries.slice(1)),'ID_REUSE')
  const obs=[['adopt','relief'],['reject','hold'],['miss',null],['adopt','hold'],
    ['none','fortify'],['unknown',null],['adopt',null]].map(([choice,actual],i) =>
      ({id:'d'+i,choice,actual,reason:'记录'+i,source:'独立观察'+i}))
  const before=step(p,{type:'report',winner:'A',id:'r'})
  const done=step(before,{type:'confirm',target:'r',id:'k'})
  invalid(G.register(done,entries),'WINDOW')
  const inspect = r => G.cohort(r,registration,obs)
  assert.equal(inspect(before).unresolved,8)
  assert.equal(inspect(before).labelled,0)
  const x=inspect(done)
  assert.deepEqual([x.total,x.offered,x.deviated,x.unresolved,x.labelled],[8,7,2,0,1])
  assert.deepEqual(x.choices,{adopt:3,reject:1,miss:1,none:1,unknown:1,lost:1})
  assert.deepEqual(x.rows.map(r => r.label),['win',null,null,null,null,null,null,null])
  for (const k of Object.keys(obs[0])) {
    const missing=clone(obs)
    delete missing[0][k]
    invalid(G.cohort(done,registration,missing))
  }
  invalid(G.cohort(done,registration,[...obs,obs[0]]),'DUPLICATE')
  invalid(G.cohort(done,clone(registration),obs))
  invalid(G.cohort(A.open(done.raw),registration,obs))
  invalid(G.cohort(done,registration,[{...obs[0],winner:'A'}]))
  invalid(G.cohort(done,registration,[{...obs[0],id:'d4'}]))
  const corrected=step(done,{type:'correct',id:'c',target:'k',winner:'B'})
  assert.equal(inspect(corrected).rows[0].label,'loss')
  assert.deepEqual(inspect(corrected).rows.map(r => r.advice),x.rows.map(r => r.advice))
  const undo=step(corrected,{id:'u',type:'undo',target:'c'})
  assert.equal(inspect(undo).labelled,0)
  const again=finish(step(undo,{id:'void',type:'restart',target:start}),'A',2)
  assert.equal(inspect(again).labelled,0)
  assert.equal(inspect(again).unresolved,8)
  assert.deepEqual(inspect(done),x)
}
console.log('G04 OK · P10 full denominator, later registration denied, labels only on matched decisions')

{
  const s=G.sample(), base=G.review(s)
  assert.equal(base.firstDifference,'交接')
  assert.equal(base.receipt.body,'乙换线')
  assert.deepEqual(base.stages.map(x => [x.committed,x.spent,x.diff]),[[80,80,[]],[100,100,['at']],[100,100,[]]])
  assert.deepEqual(base.attribution,['执行差异'])
  const observe = change => {const v=clone(s); change(v); return G.review(v)}
  for (const seq of [1,2,3]) {
    const visible=observe(x => {x.cut.seq=seq})
    assert.deepEqual(visible.receipt,{body:seq>=2?'乙换线':null,received:seq>=2?{ms:104000,seq:2}:null,
      confirmed:seq===3?{ms:104000,seq:3}:null})
    assert.equal(visible.attribution.includes('协作待核'),seq<3)
    const changed=observe(x => {x.cut.seq=seq;x.state.messages[0].body='替换正文'})
    if (seq===1) assert.deepEqual(changed,visible)
    else assert.equal(changed.receipt.body,'替换正文')
  }
  for (const role of ['A1','B1','guest','coach','observer','leader'])
    invalid(observe(x => {x.ticket=F.ticket(x.state,role)}),'DENIED')
  invalid(observe(x => {x.state=F.revoke(x.state,'A2')}),'DENIED')
  invalid(observe(x => {x.state.phase='play'}),'DENIED')
  invalid(observe(x => {x.state.items=[]}),'DENIED')
  for (const key of ['spent','at','reply']) {
    const missing=observe(x => {x.observed[0][key]=null})
    assert.equal(missing.status,'unknown')
    assert.equal(missing.firstDifference,null)
    assert.deepEqual(missing.stages[1].diff,['at'])
    assert.ok(missing.attribution.includes('证据不足'))
    invalid(observe(x => {delete x.observed[0][key]}))
    invalid(observe(x => {x.observed[0][key]={}}))
  }
  const hole=observe(x => {x.observed.shift()})
  assert.equal(hole.stages[2].spent,null)
  assert.equal(hole.firstDifference,null)
  assert.equal(observe(x => {x.observed.pop()}).firstDifference,'交接')
  assert.equal(observe(x => {x.observed[0].spent=79}).firstDifference,'出发')
  const changed=observe(x => {x.observed[0].reply='拒战'})
  assert.equal(changed.firstDifference,'出发')
  assert.ok(changed.attribution.includes('判断假设不符'))
  for (const at of [329999,330000,330001]) {
    const q=observe(x => {x.observed[1].at=at})
    assert.equal(q.status,at===330001?'located':'aligned')
  }
  invalid(observe(x => {x.observed.push(x.observed[0])}))
  invalid(observe(x => {x.observed[1].at=309000}),'ORDER')
  invalid(observe(x => {x.observed[0].spent=Number.MAX_SAFE_INTEGER}),'OVERFLOW')
  invalid(observe(x => {x.observed[0].source=''}))
  invalid(observe(x => {x.winRate=1}))
  const rejected=observe(x => {x.choice='reject';x.actual='hold'})
  assert.deepEqual([rejected.deviation,rejected.status,rejected.firstDifference],[true,'uncommitted',null])
  assert.ok(!rejected.attribution.includes('执行差异'))
  assert.equal(observe(x => {x.choice='miss';x.actual=null}).deviation,null)
  assert.match(base.lesson.question,/放弃接手/)
  assert.deepEqual(G.review(s),base)
}
console.log('G05 OK · P08/P10, receipt ordering, commitment/arrival/reply, gaps block first difference')

{
  const a={origin:'demo',build:'b1',revision:4,start:'s',at:{ms:308000,seq:3},view:'A2',
    camera:{x:12,y:10,scale:1},object:{id:'tower',generation:1},focus:'arrival',epoch:9}
  const current={authorized:true,anchor:clone(a)}
  assert.deepEqual(G.back(a,current),{ok:true,anchor:a})
  for (const k of Object.keys(a)) {
    const missing=clone(a)
    delete missing[k]
    invalid(G.back(missing,current),'UNAVAILABLE')
  }
  const hidden=G.back(a,{...current,authorized:false})
  invalid(hidden,'UNAVAILABLE')
  assert.deepEqual(G.back({...a,epoch:0},{authorized:true,anchor:{...a,epoch:0}}),hidden)
  for (const edit of [{start:'t'},{view:'B1'},{revision:5},{epoch:10},{at:{ms:308000,seq:2}},
    {camera:{...a.camera,scale:2}},{object:{...a.object,generation:2}}])
    assert.deepEqual(G.back(a,{authorized:true,anchor:{...a,...edit}}),hidden)
  assert.deepEqual(G.back(a,current),{ok:true,anchor:a})
}
console.log('G06 OK · P11 return edge, version/epoch/clock/camera/object and revocation')

{
  const box=vm.createContext({})
  for (const name of ['core','event','profile','planning','simulate','team','evaluation'])
    vm.runInContext(fs.readFileSync(path.join(__dirname,'../kit/'+name+'.js'),'utf8'),box)
  function test(W) {
    const {core:a,event:b,evaluation:g}=W
    let r=a.open(b.sample('asym'))
    r=b.script(r).reduce(b.apply,r)
    const first=g.freeze(r,{sim})
    r=b.apply(b.apply(r,{type:'report',id:'r',winner:'A'}),{type:'confirm',id:'k',target:'r'})
    return clone({next:g.read(r,{first,coach,sim}),review:g.review(g.sample())})
  }
  const actual=test(box.WR)
  assert.equal(actual.next.guide,true)
  assert.deepEqual(actual,test({core:A,event:B,evaluation:G}))
  assert.doesNotMatch(JSON.stringify(actual),/winRate|odds|probability|胜率/i)
}
console.log('G07 OK · script globals and CommonJS agree, no win prediction field')

// G08. Independently derive the expected opening window from the input path.
// A cut edit changes the revision but cannot turn an imported log into a live opening.
{
  const totals={cold:0,matched:0,second:0,closed:0,real:0,afterReport:0}
  const pad=(room,n) => {
    for (let i=1;i<=n;i++) {
      const raw=clone(room.raw)
      raw.state.cut={ms:i,seq:0}
      room=A.revise(room,raw,room.revision)
      assert.ok(room.ok)
    }
    return room
  }
  for (const [kind,steps] of [['duel',5],['asym',6],['tri',7]]) {
    const solo=kind==='duel', seat=solo?'A1':'A2', exercise=solo?{...sim,ack:'solo'}:sim
    const row=(room,advice) => [{id:'focus',edition:'exercise',series:kind,slot:room.state.game,
      start:B.read(room).starts.at(-1)?.id ?? 'not-started',party:'A',seat,player:'person-'+seat,
      at:room.state.cut,advice}]
    const used=actual => [{id:'focus',choice:'adopt',actual,source:'合成记录',reason:'逐席复核'}]
    const closedWrites=room => {
      assert.equal(B.openingEligible(room),false)
      const first=G.freeze(room,{party:'A',sim:{...exercise,load:61}})
      const reg=G.register(room,row(room,'hold'))
      invalid(first,'WINDOW')
      invalid(reg,'WINDOW')
      totals.closed++
      return {first,reg}
    }
    const labels=(room,reg) => G.cohort(room,reg,used('relief')).rows.map(x => x.label)
    const board=B.sample(kind), root=A.open(board), actions=B.script(root)
    assert.equal(actions.length,steps)
    const play=actions.reduce(step,root), winner=kind==='tri'?'C':'A'
    assert.ok(B.openingEligible(play))
    const result=finish(play,winner,1)
    const checkLate=(p,k) => {
      const denied=closedWrites(p)
      const out=main(k,{sim:exercise,first:denied.first})
      assert.equal(out.guide,true)
      assert.equal(out.first,null)
      invalid(G.cohort(k,denied.reg,used('hold')),'UNVERIFIED')
      totals.afterReport++
    }
    // No pre-existing G receipt. A successful report alone expires the old reference.
    checkLate(play,result)
    closedWrites(actions.reduce(step,root))
    closedWrites(actions.map(x => ({...x,id:'another-'+x.id})).reduce(step,root))
    closedWrites(step(play,actions.at(-1)))
    closedWrites(pad(play,1))
    closedWrites(A.restore(result,play,result.revision))
    closedWrites(draft(A.restore(result,root,result.revision)))
    closedWrites(draft(pad(A.open(board),1)))
    closedWrites(A.open(result.raw))
    closedWrites(draft(A.open(result.raw)))
    for (let n=1;n<=steps;n++) {
      const source=actions.slice(0,n).reduce(step,root)
      for (const count of new Set([0,n-1,n,n+1])) {
        const imported=pad(A.open(clone(source.raw)),count)
        const candidate=actions.slice(n).reduce(step,imported)
        assert.deepEqual(B.read(candidate),B.read(play))
        assert.equal(candidate.revision===candidate.raw.state.log.length+1,count===n)
        totals.cold++
        if (count===n) {
          totals.matched++
          // Attempt to write before reporting on the cold branch, after the true result is known.
          const denied=closedWrites(candidate)
          const replayed=finish(candidate,winner,1)
          invalid(G.cohort(replayed,denied.reg,used('hold')),'UNVERIFIED')
          if (n===steps) {
            assert.equal(main(replayed,{sim:exercise,first:denied.first}).first,null)
            checkLate(candidate,replayed)
          }
          const next=draft(replayed)
          assert.equal(next.state.game,2)
          assert.equal(next.revision,next.raw.state.log.length+1)
          closedWrites(next)
          totals.second++
        } else closedWrites(candidate)
      }
    }
    // A fresh independent exercise has its own windows, but cannot relabel the old one.
    const fresh=A.open(board)
    let r=fresh, first, original
    const regs=[]
    for (const [i,w] of ['A','B','A'].entries()) {
      const slot=i+1, bp=B.script(r), early=bp.slice(0,-1).reduce(step,r)
      closedWrites(early)
      const p=step(early,bp.at(-1))
      assert.equal(p.state.game,slot)
      invalid(B.apply(p,{type:'report',id:'bad',target:'not-this-start',winner:w}),'TARGET')
      assert.equal(step(p,bp.at(-1)),p)
      assert.equal(B.openingEligible(p),true)
      const entry=row(p,'relief')
      if (slot===1) {
        first=G.freeze(p,{sim:exercise})
        assert.ok(first.ok)
        assert.equal(G.freeze(p,{party:'A',sim:clone(exercise)}),first)
        invalid(G.freeze(p,{sim:{...exercise,load:61}}),'ID_REUSE')
      } else invalid(G.freeze(p,{sim:exercise}),'WINDOW')
      const reg=G.register(p,entry)
      assert.ok(reg.ok)
      assert.equal(G.register(p,clone(entry)),reg)
      invalid(G.register(p,row(p,'hold')),'ID_REUSE')
      regs.push(reg)
      totals.real++
      const report={id:'r'+slot,type:'report',target:entry[0].start,winner:w}
      const pending=step(p,report)
      assert.equal(step(pending,report),pending)
      closedWrites(p)
      closedWrites(step(early,bp.at(-1)))
      closedWrites(bp.reduce(step,r))
      closedWrites(bp.map(x => ({...x,id:'renamed-'+x.id})).reduce(step,r))
      closedWrites(pending)
      invalid(G.register(p,entry),'WINDOW')
      if (slot===1) invalid(G.freeze(p,{sim:exercise}),'WINDOW')
      assert.deepEqual(labels(pending,reg),[null])
      r=step(pending,{id:'k'+slot,type:'confirm',target:report.id})
      assert.deepEqual(labels(r,reg),[slot===2?'loss':'win'])
      if (slot===1) {
        original=main(r,{sim:exercise,first}).first
        assert.ok(relief(original))
        assert.deepEqual(relief(original).tasks.find(t => t.seat===seat).load,60)
        assert.equal(main(result,{sim:exercise,first}).first,null)
        invalid(G.cohort(result,reg,used('relief')),'UNVERIFIED')
        const correction=step(r,{id:'change',type:'correct',target:'k1',winner:'B'})
        assert.deepEqual(labels(correction,reg),['loss'])
        const undone=step(correction,{id:'undo',type:'undo',target:'change'})
        assert.deepEqual(labels(undone,reg),[null])
        const restored=step(undone,{id:'again',type:'confirm',target:'r1'})
        assert.deepEqual(labels(restored,reg),['win'])
        assert.deepEqual(main(restored,{sim:exercise,first}).first,original)
      } else if (slot===2) assert.deepEqual(main(r,{sim:exercise,first}).first,original)
    }
    assert.deepEqual(regs.flatMap(reg => labels(r,reg)),['win','loss','win'])
    const undo=step(r,{id:'remove',type:'undo',target:'k2'})
    assert.deepEqual(regs.flatMap(reg => labels(undo,reg)),['win',null,null])
    const replay=step(undo,{id:'restore',type:'confirm',target:'r2'})
    assert.deepEqual(main(replay,{sim:exercise,first}).first,original)
    closedWrites(draft(replay))
    for (const type of ['restart','resume']) {
      const live=draft(A.open(board))
      const after=step(live,{type,id:'different',target:live.raw.state.log.at(-1).id})
      closedWrites(live)
      closedWrites(after)
    }
  }
  // 69 cold paths + 18 second slots + 3 × (10 stale/edit cases, one post-report
  // cold path, 3 slots × 6 closed checks, one replay, 4 restart/resume checks).
  assert.deepEqual(totals,{cold:69,matched:18,second:18,closed:69+18+3*(10+1+3*6+1+4),real:9,afterReport:6})
  console.log('G08 OK · live openings, imports, stale references, per-slot labels and rollback',JSON.stringify(totals))
}

// G09. Crossing play via A (including a no-op edit) expires the whole slot.
// G10. Looking up a receipt must not itself advance any of A's progress counters.
{
  let roots=0, denied=0, histories=0, pure=0
  for (const kind of ['duel','asym','tri']) {
    const seat=kind==='duel'?'A1':'A2', exercise=kind==='duel'?{...sim,ack:'solo'}:sim
    const winner=kind==='tri'?'C':'A', verdict=kind==='tri'?'loss':'win'
    const entry=(p,advice='relief') => [{id:'one',edition:'exercise',series:kind,
      slot:p.state.game,start:B.read(p).starts.at(-1).id,party:'A',seat,
      player:'person-'+seat,at:p.state.cut,advice}]
    const use=actual => [{id:'one',choice:'adopt',actual,source:'实收演练',reason:'核对是否执行'}]
    const blocked=p => {
      assert.equal(B.openingEligible(p),false)
      const first=G.freeze(p,{sim:{...exercise,load:61}}), reg=G.register(p,entry(p,'hold'))
      invalid(first,'WINDOW')
      invalid(reg,'WINDOW')
      denied++
      return {first,reg}
    }
    const read=(r,first) => main(r,{first,sim:exercise})
    for (const edit of ['cut','same','restore']) for (const enrolled of [false,true]) {
      const root=A.open(B.sample(kind)), live=draft(root), sibling=draft(root)
      roots++
      assert.deepEqual(live.raw,sibling.raw)
      assert.equal(A.descends(sibling,live),false)
      assert.ok(B.openingEligible(live) && B.openingEligible(sibling))
      const first=enrolled?G.freeze(live,{sim:exercise}):null
      const reg=enrolled?G.register(live,entry(live)):null
      if (enrolled) assert.ok(first.ok && reg.ok)
      const raw=clone(live.raw)
      if (edit==='cut') raw.state.cut={ms:1,seq:0}
      const changed=edit==='restore'?A.restore(live,root,live.revision):A.revise(live,raw,live.revision)
      assert.ok(changed.ok)
      assert.equal(A.advancedThrough(root,'play'),1)
      const altered=edit==='restore'?draft(changed):changed
      for (const x of [live,sibling,altered,draft(root)]) blocked(x)
      if (edit==='restore') {
        assert.equal(changed.state.node,'pre')
        assert.equal(changed.restoredFrom,root.revision)
      }
      // Restoring to pre only tests closing the window. Settle the original live
      // branch in that case. Both other cases report from the actual revised room.
      const source=edit==='restore'?live:altered
      const done=finish(source,winner,1)
      const late=blocked(live)
      blocked(sibling)
      blocked(draft(root))
      assert.equal(read(done,late.first).first,null)
      invalid(G.cohort(done,late.reg,use('hold')),'UNVERIFIED')
      if (enrolled) {
        assert.equal(A.descends(done,live),true)
        const out=read(done,first)
        assert.equal(out.firstActive,true)
        assert.deepEqual(out.first.cut,{ms:0,seq:0})
        assert.equal(relief(out.first).tasks.find(t => t.seat===seat).load,60)
        assert.equal(G.cohort(done,reg,use('relief')).rows[0].label,verdict)
        assert.equal(G.cohort(done,reg,use('hold')).rows[0].label,null)
        const parallel=finish(sibling,winner,1)
        assert.equal(read(parallel,first).first,null)
        invalid(G.cohort(parallel,reg,use('relief')),'UNVERIFIED')
        assert.deepEqual(read(done,first),out)
        histories++
      }
    }
    // The former restore-based lookup changed between from 0 to 2 and play
    // from 1 to 2, closing the second window before a legitimate registration.
    const root=A.open(B.sample(kind)), live=draft(root)
    const first=G.freeze(live,{sim:exercise}), reg=G.register(live,entry(live))
    assert.ok(first.ok && reg.ok)
    const done=finish(live,winner,1)
    assert.equal(A.advancedThrough(done,'between'),0)
    assert.ok(read(done,first).first)
    assert.equal(A.advancedThrough(done,'between'),0)
    const second=draft(done)
    assert.equal(A.advancedThrough(second,'play'),1)
    assert.ok(B.openingEligible(second))
    assert.equal(G.cohort(second,reg,use('relief')).rows[0].label,verdict)
    assert.equal(A.advancedThrough(second,'play'),1)
    assert.ok(B.openingEligible(second))
    const next=G.register(second,entry(second))
    assert.ok(next.ok)
    assert.equal(G.register(second,entry(second)),next)
    assert.equal(G.cohort(second,next,use('relief')).rows[0].label,null)
    assert.ok(B.openingEligible(second))
    pure++
  }
  assert.deepEqual([roots,denied,histories,pure],[18,126,9,3])
  console.log('G09 OK · ordinary edit, unchanged edit, restore, sibling and replay',JSON.stringify({roots,denied,histories}))
  console.log('G10 OK · receipt reads preserve progress and subsequent registration',pure)
}

// G11. Import on a pre-match sibling without first leaving play in this root.
{
  let refused=0, open=0
  for (const kind of ['duel','asym','tri']) {
    const exercise=kind==='duel'?{...sim,ack:'solo'}:sim, seat=kind==='duel'?'A1':'A2'
    const entry=p => [{id:'focus',edition:'exercise',series:kind,slot:p.state.game,
      start:B.read(p).starts[0].id,party:'A',seat,player:'person-'+seat,at:p.state.cut,advice:'relief'}]
    const source=draft(A.open(B.sample(kind)))
    const pending=step(source,{id:'r',type:'report',winner:'A'})
    const between=step(pending,{id:'k',type:'confirm',target:'r'})
    for (const later of [pending,between]) {
      const root=A.open(B.sample(kind)), live=draft(root), sibling=draft(root)
      assert.ok(B.openingEligible(live) && B.openingEligible(sibling))
      const imported=A.revise(root,later.raw,root.revision)
      assert.ok(imported.ok)
      assert.equal(A.advancedThrough(live,'play'),0)
      assert.equal(A.exposedThrough(live),1)
      const reject=p => {
        invalid(G.freeze(p,{sim:exercise}),'WINDOW')
        invalid(G.register(p,entry(p)),'WINDOW')
        refused++
      }
      reject(live)
      reject(sibling)
      reject(draft(root))
      reject(B.script(root).map(a => ({...a,id:'new-'+a.id})).reduce(step,root))
      const restored=A.restore(imported,root,imported.revision)
      assert.ok(restored.ok)
      reject(live)
    }
    // Re-receiving the same first report/confirmation from between must not
    // expire the genuine second opening or permit a second score.
    const second=draft(between), raw=clone(between.raw)
    raw.state.log.push(...raw.state.log.slice(-2))
    const retried=A.revise(between,raw,between.revision)
    assert.ok(retried.ok)
    assert.deepEqual(B.read(retried).score,B.read(between).score)
    assert.equal(A.exposedThrough(second),1)
    assert.equal(G.register(second,entry(second)).ok,true)
    open++
  }
  assert.deepEqual([refused,open],[30,3])
  console.log('G11 OK · pre-match imports, rejected pairs',refused,'repeat first results, genuine next registrations',open)
}
