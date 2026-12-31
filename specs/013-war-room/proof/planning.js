'use strict'
const assert = require('node:assert/strict')
const fs = require('node:fs'), vm = require('node:vm'), path = require('node:path')
const A = require('../kit/core'), B = require('../kit/event'), C = require('../kit/profile')
const D = require('../kit/planning'), E = require('../kit/simulate')
const clone = x => JSON.parse(JSON.stringify(x))
const sim = {wood:100,costs:[80],capacity:60,load:60,depart:308000,deadline:330000,
  travel:[18000,18000],geometry:true,route:'main',ack:308000,third:false,retreat:false}
const get = (result,id='relief') => result.plans.find(p => p.id===id)
const exercise = (room,party) => room.parties.find(x => x.id===(party ?? room.parties[0].id))?.seats?.length===1
  ? {...sim,ack:'solo'} : sim
const run = (room,o={}) => D.read(room,{sim:exercise(room,o.party),...o})
const targets = ['赛事','系列','图','文明','全局','阶段','战术','动作']
const empty = {format:'公园赛，人数与地图现场定',parties:['甲','乙'],state:'刚开场'}
for (const party of ['甲','乙']) {
  const out = D.read(A.open(empty),{party})
  assert.equal(out.status,'conditional')
  assert.equal(out.right,null)
  assert.equal(out.preferred,null)
  assert.equal(out.formal,false)
  assert.deepEqual(out.plans.map(x => x.id),['hold','fortify'])
  for (const p of out.plans) {
    assert.equal(p.tasks.length,1)
    const t = p.tasks[0]
    assert.equal(t.seat,null)
    assert.equal(t.player,null)
    assert.ok(t.trigger && t.stop && t.fallback && t.steps.length===3)
    assert.equal(t.deadline,null)
  }
}
assert.equal(D.read(A.open({...empty,parties:null})).ok,false)
const raw = B.sample('asym'), room = A.open(raw), base = run(room)
assert.equal(D.read(room).status,'conditional')
assert.equal(get(D.read(room)).check,null)
assert.equal(get(D.read(room)).tasks[1].deadline,null)
for (const x of [null,{},[],false,'ok',undefined,{...sim,load:'60'},{...sim,wood:null}])
  assert.equal(run(room,{sim:x}).ok,false)
for (const k of Object.keys(sim)) {
  const x = clone(sim)
  delete x[k]
  assert.equal(run(room,{sim:x}).ok,false,k)
}
assert.equal(run(room,{viewer:'X'}).ok,false)
assert.equal(run(room,{party:'X'}).ok,false)
assert.equal(run(room,{sim:{...sim,ack:'solo'}}).ok,false)
assert.equal(run(room,{sim:{...sim,third:true}}).ok,false)
for (const ack of [null,308000]) {
  const independent = D.read(room,{party:'B',sim:{...sim,ack}})
  assert.deepEqual(independent.search.excluded[0].codes,['DIRECT_SIGHT'])
  assert.equal(get(independent),undefined)
}
assert.equal(get(run(room,{party:'B'})).check.stage,'solo')
const noEvent = A.open(A.sample('asym'))
const conditional = run(noEvent)
assert.equal(conditional.status,'conditional')
assert.equal(get(conditional).check.remaining,20)
assert.equal(get(conditional).scope,'conditional')
assert.equal(run(noEvent,{sim:{...sim,load:61}}).search.excluded[0].check.overload,1)
assert.equal(get(run(noEvent,{sim:{...sim,ack:null}})),undefined)
assert.deepEqual(run(noEvent),conditional)
assert.deepEqual(run(room),base)
console.log('D01 OK · text-only, two focuses, no authority, missing and malformed exercise inputs, restore')

// P03, no-repeat. The training hint increases the set of legal leaves.
const small = {pool:['X','Y'],slots:[['X','Y'],['X']]}
for (const [prefix,legal,viable,solutions] of [
  [[],['X','Y'],['Y'],[['Y','X']]], [['X'],[],[],[]],
  [['Y'],['X'],['X'],[['Y','X']]], [['Y','X'],[],[],[['Y','X']]]
]) {
  const d = D.draft({...small,prefix})
  assert.deepEqual([d.legal,d.viable,d.solutions,d.count],[legal,viable,solutions,solutions.length])
}
assert.deepEqual(D.draft(small).excluded,[{value:'X',code:'NO_SUFFIX'}])
const soft = D.draft({...small,slots:[['X','Y'],{choices:['X','Y'],trained:['X']}]})
assert.equal(soft.count,2)
assert.deepEqual(soft.plans,[{path:['Y','X'],gaps:[]},{path:['X','Y'],gaps:[1]}])
assert.equal(D.draft({...small,pool:['X']}).count,0)
for (const x of [{...small,slots:[['X','Y'],null]},{...small,limit:0},{...small,limit:1}]) {
  const d = D.draft(x)
  assert.equal(d.count,null)
  assert.deepEqual(d.excluded,[])
  assert.deepEqual(d.unresolved,['X','Y'])
}
const contest = {pools:{A:['X','Y','Z'],B:['X']},turns:[
  {type:'protect',party:'A',targets:['A']},{type:'ban',party:'B',targets:['A']}],log:[]}
const ask = {party:'A',slots:[['X','Y','Z'],['X']]}
const game = D.contest(contest,ask)
for (const bad of [null,undefined,['A'],1,true,{}])
  assert.equal(D.contest(contest,{...ask,party:bad}).ok,false)
assert.equal(game.guarantee,true)
assert.deepEqual(game.branches.map(x => [x.value,x.guarantee]),[['X',true],['Y',false],['Z',false]])
assert.deepEqual(game.branches[0].branches.map(x => x.draft.solutions),[[['Z','X']],[['Y','X']]])
assert.equal(D.contest({...contest,turns:contest.turns.slice(1)},ask).guarantee,false)
assert.equal(D.contest(contest,{...ask,limit:1}).guarantee,null)
assert.equal(D.contest(contest,{...ask,slots:[null]}).guarantee,null)
assert.equal(D.draft(small).count,1)
console.log('D02 OK · P03 every prefix, 0/1/2 leaves, unknown, truncation, protection and sniping')

// P01 and P02 use a manually recorded public path and independent expected seats.
for (const kind of ['duel','asym','tri']) {
  const tri = kind==='tri', solo = kind==='duel'
  const fixture = B.sample(kind)
  fixture.format.event.roster[0].bench = ['S']
  const origin = A.open(fixture)
  const parties = tri ? ['A','B','C'] : ['A','B']
  const seats = solo ? ['A1','B1'] : tri ? ['A1','A2','B1','C1'] : ['A1','A2','B1']
  const one = run(origin)
  assert.deepEqual(one.choices.map(x => [x.map,...x.mapsAfter]),[['M1','M2'],['M2','M1'],['M3','M1']])
  assert.equal(run(origin,{next:'M2'}).plans[0].map,'M2')
  assert.equal(run(origin,{next:'M4'}).ok,false)
  const actions = [
    ['protect','A',null,'M1'],['ban','B',null,'M3'],['map','A',null,'M1'],
    ...seats.map(s => ['civ',s[0],s,s==='A2'?'C2':'C1'])]
  assert.deepEqual(one.choices[0].actions.map(x => [x.type,x.party,x.seat,x.value]),actions)
  for (const party of parties) {
    const v = run(origin,{party})
    assert.deepEqual(v.preferred,['relief'])
    assert.deepEqual(v.plans.map(x => x.id),['relief','hold','fortify'])
    for (const plan of v.plans) {
      assert.deepEqual(plan.tasks.map(t => t.seat),seats.filter(s => s[0]===party))
      assert.deepEqual(plan.reactions.map(x => x.name),['抢先','拖延','换线','佯动后撤','拒战',...(tri?['第三方转向']:[])])
      for (const t of plan.tasks) {
        for (const k of ['role','player','start','goal','steps','path','trigger','notify','stop','fallback']) assert.ok(t[k])
        assert.ok(t.notify.every(seat => seat[0]===party))
      }
      targets.forEach((label,i) => {
        const n=D.tree(v,plan.id,i)
        assert.deepEqual([n.depth,n.label,n.next],[i,label,i===7 ? null : i+1])
      })
    }
    if (tri) {
      const altered = run(origin,{party,sim:{...exercise(origin,party),third:true}})
      assert.equal(get(altered).check.fallback,'home')
      assert.ok(get(altered).tasks.every(x => !x.fallback.includes('备用区')))
      assert.deepEqual(altered.choices,v.choices)
      assert.equal(get(v).check.fallback,'reserve')
    }
  }
  let at = origin
  for (const [i,[type,party,seat,value]] of actions.entries()) {
    const d = run(at)
    assert.deepEqual([d.right.type,d.right.party,d.right.seat],[type,party,seat])
    assert.ok(d.right.choices.includes(value))
    if (i===1) assert.equal(run(at,{next:'M1'}).ok,false)
    at=B.apply(at,{type,party,seat,value,id:'s'+i})
  }
  assert.equal(run(at).right,null)
  const pending=B.apply(at,{type:'report',id:'r',winner:tri?'C':'A'})
  assert.deepEqual(run(pending).plans,[])
  const next=B.apply(pending,{type:'confirm',id:'c'})
  const out=run(next)
  assert.equal(get(out).map,'M2')
  assert.deepEqual(out.score,tri?{A:0,B:0,C:1}:{A:1,B:0})
  assert.deepEqual(out.used,['M1'])
  if (!solo) {
    assert.deepEqual(get(one).roles.map(x=>x.role),['前哨','后备'])
    assert.deepEqual(get(out).roles.map(x=>x.role),['后备','前哨'])
  }
  const sub = B.apply(next,{id:'sub',party:'A',type:'sub',seat:'A1',player:'S'})
  assert.equal(get(run(sub)).tasks[0].player,'S')
  const undo=B.apply(next,{type:'undo',id:'u'})
  assert.deepEqual(run(undo),run(pending))
  if (!solo) {
    const bad = clone(fixture)
    if (tri) bad.format.maxParties = 2
    else bad.format.equal=true
    const disabled = A.revise(origin,bad,1)
    const conflict=run(disabled)
    assert.deepEqual([conflict.status,conflict.plans,conflict.issues[0].code],['conflict',[],tri?'TOO_MANY':'UNEQUAL'])
    assert.deepEqual(run(A.restore(disabled,origin,2)),one)
  }
  assert.deepEqual(run(origin),one)
}
console.log('D03 OK · P01/P02, all seats and parties, eight levels, BP, third party, bench, conflict and rollback')

assert.deepEqual(get(base).tasks.map(x => [x.seat,x.notify,x.relief,x.cost,x.deadline]),
  [['A1',['A2'],'A2',0,312000],['A2',['A1'],null,80,312000]])
assert.deepEqual(get(base).reactions[3].codes,['RETREAT'])
const lock = {plan:'relief',seat:'A2',role:'前哨'}
const changed=run(room,{lock})
assert.deepEqual(get(changed).tasks.map(x => x.role),['后备','前哨'])
for (const id of ['hold','fortify']) assert.deepEqual(get(changed,id),get(base,id))
assert.deepEqual(run(room),base)
for (const [depart,slack] of [[311999,1],[312000,0],[312001,-1],[313000,-1000]]) {
  const p=run(room,{sim:{...sim,depart}})
  const test = slack < 0 ? p.search.excluded[0].check : get(p).check
  assert.equal(test.slack,slack)
  assert.equal(test.ok,slack>=0)
}
for (const [edit,code] of [
  [{ack:null},'ACK'],[{retreat:true},'RETREAT'],[{route:'blocked'},'BLOCKED'],[{geometry:false},'UNKNOWN'],
  [{load:61},'OVERLOAD'],[{costs:[80,80]},'WOOD'],[{travel:[17000,19000],depart:312000},'RISK']
]) {
  const p=run(room,{sim:{...sim,...edit}})
  assert.deepEqual(p.search.excluded[0].codes,[code])
  assert.equal(get(p),undefined)
  assert.deepEqual(p.plans.map(x => x.id),['hold','fortify'])
  assert.ok(p.plans.every(x => x.tasks.every(t => !t.notify.length && !t.relief && t.deadline===null)))
  if (code==='WOOD') assert.equal(p.search.excluded[0].check.shortage,60)
  if (code==='OVERLOAD') assert.equal(p.search.excluded[0].check.overload,1)
  if (code==='UNKNOWN') assert.equal(p.search.excluded[0].check.latest,null)
  assert.deepEqual(run(room),base)
}
const short = clone(raw)
short.format.civs=['X','Y','Z']
short.format.event.civs='partySeries'
const cap = run(A.open(short))
assert.equal(cap.status,'no-full-series')
assert.deepEqual(cap.plans,[])
assert.deepEqual([cap.issues[0].needed,cap.issues[0].have],[6,3])
const quick=run(room,{mode:'quick'})
assert.deepEqual(quick.search.untested,['换线','佯动后撤','拒战'])
assert.equal(quick.status,'truncated')
assert.equal(quick.preferred,null)
assert.deepEqual(run(room,{mode:'deep'}).plans,base.plans)
const stopped=run(room,{mode:'custom',budget:{nodes:0,paths:4,replies:2}})
assert.equal(stopped.status,'truncated')
assert.deepEqual(stopped.search.open,['M1','M2','M3'])
assert.equal(run(room,{mode:'custom',budget:{nodes:-1,paths:1,replies:2}}).ok,false)
assert.equal(run(room,{mode:'override'}).ok,false)
assert.deepEqual(run(room),base)
console.log('D04 OK · lock isolation, E time, route, receipt, cost and load failures, shortage and four budgets')

// Independent present-day proposal. The profile sample is attached as evidence, never used as the proposal.
const c=C.sample(), joint=B.sample('tri')
joint.format.event.edition='cup-26'
joint.format.event.roster.forEach((x,i) => {x.player='p0'+(i+1)})
joint.state.cut=c.state.cut
joint.state.evidence=c.state.evidence
const evidence = (x,id) => x.state.evidence.find(r => r.id===id)
evidence(joint,'scope').value.format=clone(joint.format)
const context = {build:'demo-1',mode:'2+1+1',map:'M1',level:'demo-even',rules:'open-1',metric:'north-v1',
  roles:[{party:'A',seat:'A1',role:'机动',civ:'C1'},{party:'A',seat:'A2',role:'边路',civ:'C2'},
    {party:'B',seat:'B1',role:'独立',civ:'C3'},{party:'C',seat:'C1',role:'独立',civ:'C4'}]}
const input = {context,viewer:'A1'}
const root=A.open(joint)
const aligned=run(root,input)
assert.equal(aligned.history.status,'candidate')
assert.deepEqual(get(aligned).watch.find(x => x.seat==='A1').choices,[3,4])
for (const party of ['A','B','C']) {
  const p = run(root,{...input,party})
  assert.deepEqual(p.history,aligned.history)
  assert.ok(get(p).watch.every(w => w.from===party || w.to===party))
  const anon=run(root,{context,party})
  assert.equal(anon.history.reason,'NO_VIEWER')
  assert.deepEqual(get(anon).watch,[])
  assert.deepEqual(anon,run(root,{party}))
}
for (const change of [
  x => { x.format.text+='另录' },
  x => { x.state.evidence=[] },
  x => { evidence(x,'scope').allow=[] }
]) {
  const edited=clone(joint)
  change(edited)
  const out=run(A.open(edited),input)
  assert.equal(out.history.status,'empty')
  assert.deepEqual(get(out).watch,[])
  assert.deepEqual(out.plans,run(A.open(edited)).plans)
}
const wrong=run(root,{...input,context:{...context,build:'other'}})
assert.equal(wrong.history.reason,'CONTEXT')
assert.deepEqual(get(wrong).watch,[])
const disabled=A.open({...joint,format:{...joint.format,equal:true}})
assert.deepEqual(run(disabled,input).plans,[])
for (const hide of [
  x => {x.allow=['B1']}, x=>{delete x.known.A1},
  x=>{x.at={ms:joint.state.cut.ms+1,seq:0};x.known={}}
]) {
  const edited=clone(joint)
  hide(evidence(edited,'a2'))
  const start=A.open(edited)
  const before=run(start,input)
  assert.deepEqual(get(before).watch.find(x=>x.seat==='A1').choices,[2,3])
  evidence(edited,'a2').value={type:'profile.scope',hidden:'longer replacement'}
  assert.deepEqual(run(A.revise(start,edited,1),input),before)
}
assert.deepEqual(run(root,input),aligned)
console.log('D05 OK · B/C bridge, aligned history, focus versus viewer, hidden substitutions and stale rejection')

const ctx = vm.createContext({})
for (const f of ['core','event','profile','planning','simulate'])
  vm.runInContext(fs.readFileSync(path.join(__dirname,'../kit',f+'.js'),'utf8'),ctx)
assert.deepEqual(clone(vm.runInContext("WR.planning.read(WR.core.open(WR.event.sample('asym')), {sim:WR.simulate.sample()})",ctx)),base)
assert.deepEqual(sim,E.sample())
assert.deepEqual(raw,B.sample('asym'))
console.log('D06 OK · browser load order, fresh room and scenario unchanged')

const three = A.open(B.sample('tri'))
const main = run(three)
const side = run(three,{sim:{...sim,route:'detour'}})
assert.deepEqual(main.preferred,['relief'])
assert.deepEqual(side.preferred,['hold','fortify'])
assert.deepEqual(get(side).reactions[5].codes,['BLOCKED'])
assert.deepEqual(get(side).reactions[5].lost,['备用区','外点'])
const closed = run(three,{sim:{...sim,route:'detour',third:true}})
assert.equal(get(closed),undefined)
assert.deepEqual(closed.search.excluded[0].codes,['BLOCKED'])
assert.deepEqual(run(three),main)
const inPlay = B.script(room).reduce(B.apply,room)
for (const [ms,present] of [[null,false],[307999,true],[308000,true],[308001,false]]) {
  const current = A.revise(inPlay,{...inPlay.raw,state:{...inPlay.raw.state,gameMs:ms}},inPlay.revision)
  const d = run(current)
  assert.equal(!!get(d),present)
  if (!present) assert.ok(d.search.excluded[0].codes.includes('CLOCK'))
}
const claimed = B.apply(inPlay,{id:'r1',type:'report',winner:'A'})
const won = B.apply(claimed,{id:'c1',type:'confirm'})
const second = B.script(won).reduce(B.apply,won)
const two = B.apply(B.apply(second,{id:'r2',type:'report',winner:'A'}),{id:'c2',type:'confirm'})
assert.equal(run(two).status,'ended')
assert.deepEqual(run(two).plans,[])
const all = clone(two.raw)
all.format.stop = 'all'
all.format.text = '三图打满，其余沿用合成章程'
all.state.game = 3
all.state.node = 'between'
assert.equal(get(run(A.open(all))).map,'M4')
assert.deepEqual(run(two).plans,[])
console.log('D07 OK · detour reversal, actual closure, expired start, series stop versus full length')

// A complete, already chosen BP line takes one display path but no speculative B moves.
const limited = (r,nodes,paths) => run(r,{mode:'custom',budget:{nodes,paths,replies:6}})
const free = limited(inPlay,0,1)
assert.deepEqual([free.status,free.right,free.search.open,free.search.nodes],['ready',null,[],0])
assert.equal(free.plans.length,3)
assert.equal(free.choices.length,1)
assert.deepEqual(free.choices[0].actions,[])
const oneNode = limited(inPlay,1,1)
oneNode.search.budget.nodes=0
assert.deepEqual(oneNode,free)
for (const nodes of [0,1]) {
  for (const r of [room,inPlay]) {
    const none=limited(r,nodes,0)
    assert.deepEqual([none.status,none.choices,none.plans,none.search.nodes],['truncated',[],[],0])
    assert.deepEqual(none.search.open,r===room?['M1','M2','M3']:[])
    assert.deepEqual(none.issues,[{code:'PATH_LIMIT',path:'budget.paths'}])
    assert.deepEqual(none.search.untested,['抢先','拖延','换线','佯动后撤','拒战'])
    assert.equal(none.preferred,null)
  }
  const pendingBP=limited(room,nodes,1)
  assert.equal(pendingBP.status,'truncated')
  assert.equal(pendingBP.search.nodes,nodes)
  assert.deepEqual(pendingBP.issues,[{code:'NODE_LIMIT',path:'budget.nodes'}])
  assert.deepEqual(pendingBP.search.open,['M1','M2','M3'])
}
assert.deepEqual(limited(inPlay,0,1),free)
console.log('D08 OK · zero-cost completed BP, empty path budget, outstanding BP and restore')

// H03 red case. Leave U, V, W for A2 in a second game and lock A1's duty.
const h03 = B.sample('asym')
h03.format.civs=['L0','L1','L2','U','V','W']
h03.format.event.civs='partySeries'
let mid=A.open(h03)
mid=B.script(mid).reduce(B.apply,mid)
mid=B.apply(mid,{id:'r1',type:'report',target:B.read(mid).starts.at(-1).id,winner:'A'})
mid=B.apply(mid,{id:'c1',type:'confirm',target:'r1'})
mid=B.apply(mid,{id:'s2',type:'civ',party:'A',seat:'A1',value:'L2'})
const timeline={...sim,travel:[14000,14000],depart:76000,ack:76000,deadline:90000,
  signal:{sent:54000,delivered:70000,received:75000,seq:[0,1,2,3,4]}}
const testOptions={party:'A',lock:{plan:'relief',seat:'A1',role:'前哨'},
  mode:'custom',budget:{nodes:24,paths:1,replies:6}}
const trial = (r,patch={}) => D.read(r,{...testOptions,sim:{...timeline,...patch}})
const independent = d => d.plans.filter(p => p.id!=='relief')
const target = trial(mid)
assert.deepEqual(target.right.choices,['U','V','W'])
assert.deepEqual(get(target).tasks.map(t=>[t.seat,t.deadline,t.due]),[['A1',76000,90000],['A2',76000,90000]])
assert.deepEqual(independent(target).map(p=>p.id),['hold','fortify'])
for (const [ack,depart,expected,slack] of [
  [75999,75999,[],1],[76000,76000,[],0],[76001,76000,['ACK'],0],[76001,76001,['LATE'],-1],
  [76000,76000,[],0]
]) {
  const d=trial(mid,{ack,depart})
  const result=get(d)?.check ?? d.search.excluded[0].check
  assert.deepEqual([result.codes,result.latest,result.slack],[expected,76000,slack])
  assert.equal(!!get(d),!expected.length)
  assert.deepEqual(d.search.excluded.map(x=>[x.id,x.codes]),expected.length?[['relief',expected]]:[])
  assert.deepEqual(independent(d),independent(target))
  for (const k of ['right','used','choices','score']) assert.deepEqual(d[k],target[k])
}
for (const [change,code] of [
  [{ack:null},'ACK'],[{load:61},'OVERLOAD'],[{wood:79},'WOOD'],[{geometry:false},'UNKNOWN'],
  [{route:'blocked'},'BLOCKED'],[{retreat:true},'RETREAT']
]) {
  const rejected=trial(mid,change)
  assert.deepEqual(rejected.search.excluded.map(x=>x.codes),[[code]])
  assert.deepEqual(independent(rejected),independent(target))
}
const noExercise=D.read(mid,testOptions)
assert.equal(noExercise.status,'conditional')
assert.equal(get(noExercise).check,null)
assert.deepEqual(independent(noExercise),independent(target))
for (const p of independent(target)) {
  assert.equal(p.check,null)
  assert.ok(p.tasks.every(t=>t.execution==='local-only' && t.deadline===null && t.due===null &&
    t.load===null && t.cost===0 && !t.notify.length && t.relief===null && !t.fallback.includes('备用区')))
  assert.ok(p.reactions.every(r=>!r.action.includes('只接已答复一路')))
}
assert.deepEqual(trial(A.open(clone(mid.raw))),target)
assert.deepEqual(trial(mid),target)
console.log('D09 OK · H03 76000 ± 1 ms, rejection, local plan isolation and clean restore')

// A third duty in the same plan must have its own steps, even when the handoff is feasible.
const staffed=B.sample('tri')
staffed.parties[0].seats.push('A3')
staffed.format.event.roster.splice(2,0,{party:'A',seat:'A3',player:'person-A3',bench:[]})
const larger=A.open(staffed)
const prior=trial(larger)
const seatCard = (d,seat) => D.tree(d,'relief',7).data.tasks.find(x=>x.seat===seat)
const guard=seatCard(prior,'A3')
assert.deepEqual([guard.role,guard.execution,guard.notify,guard.relief,guard.deadline,guard.due,guard.cost,guard.load],
  ['本区值守','local-only',[],null,null,null,0,null])
assert.ok(!guard.fallback.includes('备用区'))
assert.doesNotMatch(guard.steps.join(''),/接应|确认后只接|换防|交接/)
for (const [patch,field,value] of [
  [{third:true},'fallback','守本区，不假定外路可用'],[{load:55},'load',55],
  [{costs:[75]},'cost',75],[{deadline:90001},'deadline',76001],[{depart:75999,ack:75999},'slack',1]
]) {
  const d=trial(larger,patch)
  assert.deepEqual(independent(d),independent(prior))
  assert.deepEqual(seatCard(d,'A3'),guard)
  const observed = result => field==='slack' ? get(result).check.slack : seatCard(result,'A2')[field]
  assert.equal(observed(d),value)
  assert.notEqual(observed(d),observed(prior))
}
for (const seat of ['A1','A2']) {
  assert.match(seatCard(prior,seat).fallback,/备用区/)
  assert.doesNotMatch(seatCard(trial(larger,{third:true}),seat).fallback,/备用区/)
}
const rolled=D.read(larger,{...testOptions,sim:timeline,lock:{plan:'relief',seat:'A2',role:'前哨'}})
assert.equal(seatCard(rolled,'A3').role,'后备')
assert.match(seatCard(rolled,'A3').fallback,/备用区/)
assert.equal(seatCard(rolled,'A1').execution,'local-only')
assert.doesNotMatch(seatCard(rolled,'A1').fallback,/备用区/)
assert.deepEqual(independent(rolled),independent(prior))
assert.deepEqual(seatCard(D.read(larger,testOptions),'A3'),guard)
assert.deepEqual(trial(larger),prior)
console.log('D10 OK · third local duty, paired fallback, lock rotation, no inherited steps')

// D11. Speculative actions must not register even a discarded opening under the real root.
// Obtain all official moves from a separate room. Only the positive collision case
// deliberately gives the final real pick the same ID as D's preview.
{
  const ids={duel:['d-4','d-8'],asym:['d-5','d-10'],tri:['d-6','d-12']}
  const marks=r=>['pre','between','play'].map(node=>A.advancedThrough(r,node)).concat(A.exposedThrough(r))
  const soloOptions={mode:'deep',sim:{...E.sample(),ack:'solo'}}
  let controls=0
  for (const kind of ['duel','asym','tri']) {
    const fresh=()=>A.open(B.sample(kind))
    const solo=kind==='duel' ? soloOptions : {...soloOptions,party:'B'}
    assert.deepEqual(D.read(clone(fresh()),solo).errors,[{code:'HISTORY',path:'revision'}])
    for (const slot of [1,2]) for (const targetType of ['unknown','prefixed','same-id']) {
      const controlsForTarget=[]
      for (const probe of [false,true]) {
        const root=fresh()
        let next=root
        const temp=ids[kind][slot-1]
        const play=(r,collision=false)=>{
          const actions=B.script(A.open(r.raw)).map(x=>({...x,id:'actual-'+x.id}))
          if (collision) actions.at(-1).id=temp
          const opened=actions.reduce(B.apply,r)
          assert.equal(B.openingEligible(opened),true)
          return opened
        }
        const confirm=(p,n)=>{
          const target=B.read(p).starts.at(-1).id
          const submitted=B.apply(p,{type:'report',id:'report-'+n,winner:n===1?'A':'B',target})
          const accepted=B.apply(submitted,{type:'confirm',id:'confirm-'+n,target:'report-'+n})
          assert.equal(B.read(accepted).game,n+1)
          return accepted
        }
        if (slot===2) next=confirm(play(root),1)
        const previous=marks(root), snapshot=clone(next)
        if (probe) {
          if (kind!=='duel') assert.equal(D.read(next,soloOptions).errors[0].code,'PAIR')
          const d=D.read(next,solo)
          assert.equal(d.choices[0].actions.at(-1).id,temp)
          assert.deepEqual(D.read(next,solo),d)
          assert.deepEqual(run(next,{mode:'deep'}).choices,d.choices)
          assert.deepEqual(next,snapshot)
          assert.deepEqual(marks(root),previous)
        }
        const played=play(next,targetType==='same-id')
        const real=B.read(played).starts[0].id
        assert.equal(real===temp,targetType==='same-id')
        const between=confirm(played,slot)
        const following=play(between)
        const target=targetType==='prefixed'?real:temp
        const unknown=targetType==='unknown'
        const visible=A.view(following,'A1'), priorEvent=B.read(following)
        const fragment=clone(between.raw)
        fragment.state.log=[{type:'report',id:'stray',winner:'B',target}]
        assert.equal(A.revise(between,fragment,between.revision).ok,true)
        assert.equal(A.advancedThrough(following,'play'),slot)
        assert.equal(A.exposedThrough(following),unknown?Number.MAX_SAFE_INTEGER:slot)
        assert.equal(B.openingEligible(following),!unknown)
        assert.deepEqual(B.read(following),priorEvent)
        assert.deepEqual(A.view(following,'A1'),visible)
        controlsForTarget.push([marks(root),priorEvent,visible,B.openingEligible(following)])
        controls++
      }
      assert.deepEqual(controlsForTarget[0],controlsForTarget[1])
    }
  }
  assert.equal(controls,36)
  console.log('D11 OK · independent preview roots, two entry points, unknown / real / same-ID controls',controls)
}
