// 013 / F. Expected service and game times are from the hand tables P07–09.
'use strict'
const assert = require('node:assert/strict')
const fs = require('node:fs'), vm = require('node:vm')
const A = require('../kit/core'), B = require('../kit/event')
const E = require('../kit/simulate'), F = require('../kit/team')
const {deepEqual:eq,equal:is} = assert
const cp = x => JSON.parse(JSON.stringify(x))
const at = (ms,seq=0) => ({ms,seq})
const view = (s,id,cut,options) => F.view(s,F.ticket(s,id),cut,options)
const no = x => eq(x,{ok:false,code:'DENIED'})
const g = (s,x) => s.grants.find(r => r.id === x)
const item = (s,x) => s.items.find(r => r.ref === x)
const edited = (s,fn) => { const q = cp(s); fn(q); return q }
const withTime = (s,ms,seq=0) => ({...s,clock:at(ms,seq)})
const sent = (s,from,to,ref='r1',body='北口',due=104000) => F.report(s,F.ticket(s,from),F.ticket(s,to),ref,body,due)
const step = (s,to,ref,action) => F.collect(s,F.ticket(s,to),ref,action)
const read = (s,id,ms,seq=0) => view(s,id,at(ms,seq)).inbox
const waiting = [{ref:'m1',stage:'delivered'}]
const received = [{ref:'m1',stage:'received',body:'乙换线',received:at(104000,2)}]
const confirmed = [{...received[0],stage:'confirmed',confirmed:at(104000,3)}]
const P = [{ref:'p1',kind:'public',body:'第一轮开始'}]
const v = F.sample(), backup = cp(v)
const who = F.ticket(v,'A2')
const player = (s,seat,move) => F.seal(s,F.ticket(s,seat),move)
const refs = x => x.published.map(y => y.ref)
const changed = (x,y) => assert.notDeepEqual(x,y)
const sameWire = (x,y) => { eq(x,y); is(JSON.stringify(x),JSON.stringify(y)) }

// T-Delay is a publication cutoff, distinct from cut on the game's timeline.
for (const ms of [104999,105000,105001]) {
  const shown = view(v,'observer',at(ms))
  eq(shown.published,ms < 105000 ? [] : P)
  eq(shown.actions,[])
  eq(shown.inbox,[])
  is(shown.total,ms < 105000 ? 0 : 1)
  eq(shown.export,[])
}
eq(view(v,'observer',{ms:105000}).published,[])
const late = edited(v,q => {item(q,'p1').publish = at(100000,1)})
eq(view(late,'observer',at(105000,0)).published,[])
eq(view(late,'observer',at(105000,1)).published,P)
for (const publish of [null,at(100001),at(99999),at(100000,null),at('100000')]) {
  const q = edited(v,x => {item(x,'p1').publish=publish})
  eq(view(q,'observer',at(105000,0)).published,[])
}
for (const key of ['source','active','member','observe']) {
  no(view(edited(v,q => {g(q,'observer')[key]=false}),'observer'))
}
no(view(edited(v,q => {g(q,'observer').control=true}),'observer'))
for (const bad of [true,'5000',-1,0.1,Number.MAX_SAFE_INTEGER+1,null]) {
  no(view({...v,delay:bad},'observer'))
  is(F.view(v,who,at(104000,bad ?? -1)).ok,false)
}
for (const cut of [null,{},at(-1),at(104000.1),at(105001,10),at(105002)]) {
  eq(F.view(v,who,cut),{ok:false,code:'CUTOFF'})
}
console.log('P08 publication: 104999=0, 105000/0=1, unpublished or unknown tie=0, 105001=1')

for (const [ms,seq,want] of [[103999,9,[]],[104000,0,[]],[104000,1,waiting],
  [104000,2,received],[104000,3,confirmed],[104001,0,confirmed],[105000,0,confirmed]]) {
  const shown = view(v,'A2',at(ms,seq))
  eq(shown.inbox,want)
  is(shown.total,2+want.length)
  is(shown.unread,want === waiting ? 1 : 0)
  eq(shown.page,want.length ? ['p1','l1','m1'] : ['p1','l1'])
  for (const id of ['A1','B1','C1','leader','coach','guest','observer']) eq(read(v,id,ms,seq),[])
}
eq(read(v,'A2',104000,null),[])
eq(read(v,'A2',104001,null),confirmed)
for (const stamp of [null,at(104000),at(104000,1),at(104000,null),{ms:104000},at(104000,'2')]) {
  const q = edited(v,x => {x.messages[0].received=stamp})
  eq(read(q,'A2',104000,3),waiting)
  eq(read(q,'A2',105000),waiting)
}
eq(read(edited(v,q => {q.messages[0].confirmed.seq=2}),'A2',105000),received)
eq(read(edited(v,q => {q.messages[0].delivered=at(103999)}),'A2',105000),[])
eq(read(edited(v,q => {q.messages[0].confirmed=null}),'A2',105000),received)
const unseen = edited(v,q => {q.messages[0].received=null; q.messages[0].confirmed=null})
eq(read(unseen,'A2',105000),waiting)
eq(view(v,'A2',at(104000,1),{offset:2,limit:1}).page,['m1'])
for (const opts of [{offset:-1},{limit:0},{limit:101},{limit:'1'},{mode:'full'}]) is(F.view(v,who,v.clock,opts).ok,false)
console.log('P08 delivery: no reference → m1 only → 乙换线 → confirmed. No ordered receipt, no body')

// Rebuild the same receipt by replaying four host operations, including duplicate calls.
for (const kind of ['asym','tri']) {
  const input = B.sample(kind), room = A.open(input)
  const start = withTime(F.exercise(room),100000)
  eq(view(start,'A2').inbox,[])
  const first = sent(start,'A1','A2','m1','乙换线')
  eq(sent(first,'A1','A2','m1','乙换线'),first)
  no(sent(first,'A1','A2','m1','改写'))
  no(sent(first,'coach','A2'))
  no(sent(first,'A1','B1'))
  no(step(withTime(first,103999),'A2','m1','delivered'))
  const d = step(withTime(first,104000,1),'A2','m1','delivered')
  eq(view(d,'A2').inbox,waiting)
  no(step(d,'A2','m1','received'))
  no(step(withTime(d,104000,2),'A1','m1','received'))
  no(step(withTime(d,104000,2),'A2','m1','confirmed'))
  const r = step(withTime(d,104000,2),'A2','m1','received')
  eq(step(r,'A2','m1','received'),r)
  eq(view(r,'A2').inbox,received)
  const c = step(withTime(r,104000,3),'A2','m1','confirmed')
  eq(view(c,'A2').inbox,confirmed)
  eq(view(c,'B1').inbox,[])
  no(step(F.revoke(d,'A1'),'A2','m1','received'))
  no(step(F.revoke(c,'A2'),'A2','m1','confirmed'))
  const bad = cp(input)
  if (kind === 'asym') bad.format.equal=true
  else bad.format.maxParties=2
  eq(F.exercise(A.open(bad)),{ok:false,code:'RECHECK'})
  eq(F.exercise(A.open(cp(input))),F.exercise(room))
  if (kind === 'tri') {
    const raw = edited(start,s => {Object.assign(s.relations.find(x=>x.from==='A' && x.to==='C'),{ally:true,share:true})})
    no(sent(raw,'A1','C1'))
    const ally = F.relate(start,'A','C',true,true)
    is(ally.relations.length,6)
    no(sent(ally,'C1','A1'))
    no(sent(ally,'A1','B1'))
    const m = sent(ally,'A1','C1')
    const d2 = step(withTime(m,104000,1),'C1','r1','delivered')
    eq(view(d2,'C1').inbox,[{ref:'r1',stage:'delivered'}])
    const r2 = step(withTime(d2,104000,2),'C1','r1','received')
    eq(view(r2,'C1').inbox,[{ref:'r1',stage:'received',body:'北口',received:at(104000,2)}])
    eq(view(r2,'A2').inbox,[])
    eq(view(r2,'B1').inbox,[])
    eq(view({...r2,sharing:false},'C1').inbox,[])
    for (const key of ['ally','share']) {
      const closed = F.relate(r2,'A','C',key !== 'ally',key !== 'share')
      eq(view(closed,'C1').inbox,[])
      no(sent(closed,'A1','C1','x','退',105000))
    }
    eq(r2.event.score,{A:0,B:0,C:0})
  }
}
eq(F.sample('duel').messages,[])
console.log('P01/P02: both rooms, ordered retries, enemy and reverse direction blocked, one-way alliance, rule conflict')

// SF R4. Close after every possible stage. Reopening only permits a new issue.
for (const {from,to} of v.relations) {
  const a=from+'1', b=to+'1'
  const open=F.relate(F.relate(v,from,to,true,true),to,from,true,true)
  const crossed=sent(sent(open,a,b,'r4','原报',105002),b,a,'r5','反向',105002)
  let now=step(withTime(crossed,105002,0),a,'r5','delivered')
  now=step(withTime(now,105002,1),a,'r5','received')
  is(view(now,a).inbox[0].body,'反向')
  const stages=['sent','delivered','received','confirmed']
  for (const [i,stage] of stages.entries()) {
    if (i) now=step(withTime(now,105002,i+1),b,'r4',stage)
    const source=cp(now)
    const missing=edited(now,x=>{delete x.messages.find(m=>m.ref==='r4').relationEpoch})
    eq(view(missing,b).inbox,[])
    no(sent(missing,a,b,'r4','原报',105002))
    for (const [ally,share] of [[false,true],[true,false],[false,false]]) {
      const closed=F.relate(now,from,to,ally,share)
      no(sent(closed,a,b,'r6','禁传',105003))
      eq(view(closed,b).inbox,[])
      const again=cp(F.relate(closed,from,to,true,true))
      eq(view(again,b).inbox,[])
      no(sent(again,a,b,'r4','原报',105002))
      no(F.read(again,F.ticket(again,b),'r4','retry'))
      for (const op of stages.slice(1)) no(step(withTime(again,105003),b,'r4',op))
      sameWire(view(again,a),view(source,a))
      sameWire(view(again,'A2'),view(source,'A2'))
      const fresh=sent(again,a,b,'r6','新报',105003)
      const delivered=step(withTime(fresh,105003),b,'r6','delivered')
      const received=step(withTime(delivered,105003,1),b,'r6','received')
      eq(view(received,b).inbox,[{ref:'r6',stage:'received',body:'新报',received:at(105003,1)}])
      eq(now,source)
    }
  }
}
for (const args of [['A','A',true,true],['A','X',true,true],['B','C',true,1],['A','B',null,false]]) no(F.relate(v,...args))
console.log('SF R4: 6 directed pairs × 4 delivery stages × 3 closures. Old messages stay closed, reverse and team remain')

// Round 14. The outgoing state of every command supports controlled property edits.
// The raw JSON form is a snapshot, not a live handle; resume before editing it.
for (const kind of ['asym','tri']) for (const key of ['sharing','team']) for (const delivered of [false,true]) {
  let s=sent(withTime(F.exercise(A.open(B.sample(kind))),100000),'A1','A2')
  if (delivered) s=step(withTime(s,104000,1),'A2','r1','delivered')
  s[key]=false
  s[key]=true
  no(step(withTime(s,104000,2),'A2','r1','received'))
  no(step(withTime(s,104001),'A2','r1','delivered'))
  eq(view(s,'A2').inbox,[])
}
for (const kind of ['asym','tri']) for (const target of ['A2','B1']) {
  const start=F.exercise(A.open(B.sample(kind)))
  start.clock=at(100000)
  const room=F.relate(start,'A','B',true,true)
  let issued=sent(room,'A1',target)
  const steps=['delivered','received','confirmed']
  for (let stage=0; stage<=3; stage++) {
    if (stage) issued=step(withTime(issued,104000,stage),target,'r1',steps[stage-1])
    const original=cp(issued)
    for (const key of ['sharing','team']) for (const path of ['field','api','json']) {
      const affected=key==='sharing'||target==='A2'
      let s=path==='field' ? sent(issued,'A1',target) : path==='json' ? F.resume(cp(issued)) : issued
      eq(s,original)
      const set=enabled => {
        if (path==='api') s=F.channel(s,key,enabled)
        else s[key]=enabled
        if (path==='json') s=F.resume(cp(s))
        is(s.ok,true)
        is(s[key],enabled)
      }
      set(true)
      eq(s,original)
      set(false)
      set(false)
      is(s.channels[key].epoch,2)
      is(F.canSend(s,F.ticket(s,'A1'),F.ticket(s,target)),!affected)
      if (affected) eq(view(s,target).inbox,[])
      else sameWire(view(s,target),view(issued,target))
      set(true)
      set(true)
      is(s.channels[key].epoch,3)
      is(s.channels[key==='team'?'sharing':'team'].epoch,1)
      eq(s.relations,room.relations)
      eq(issued,original)
      const cold=F.resume(cp(s))
      if (affected) {
        for (const copy of [s,cp(s),cold]) {
          eq(view(copy,target).inbox,[])
          no(sent(copy,'A1',target))
          for (const op of steps) no(step(withTime(copy,104001),target,'r1',op))
          for (const op of ['retry','reopen','fragment','link']) no(F.read(copy,F.ticket(copy,target),'r1',op))
        }
      } else {
        sameWire(view(cold,target),view(issued,target))
        eq(sent(cold,'A1',target),cold)
        if (stage) eq(step(cold,target,'r1',steps[stage-1]),cold)
      }
      let fresh=sent(cold,'A1',target,'r2','换代后',105000)
      for (const [i,op] of steps.entries()) {
        fresh=step(withTime(fresh,105000,i),target,'r2',op)
        eq(step(fresh,target,'r2',op),fresh)
      }
      is(view(fresh,target).inbox.at(-1).body,'换代后')
      is(view(fresh,target).inbox.at(-1).stage,'confirmed')
    }
  }
}
for (const key of ['sharing','team']) {
  const fresh=F.sample('asym')
  fresh[key]=false
  fresh[key]=true
  eq(view(fresh,'A2').inbox,[])
  no(F.resume({...v,[key]:false}))
  no(F.resume(edited(v,q=>{delete q.channels[key].epoch})))
  no(F.resume(edited(v,q=>{q.channels[key].changed=at(105002)})))
  no(F.channel(v,key,1))
  const live=F.resume(structuredClone(v))
  live[key]=false
  const reopened=F.channel(cp(live),key,true)
  eq(view(reopened,'A2').inbox,[])
  const bad=F.sample()
  bad[key]='false'
  bad[key]=true
  eq(view(bad,'A2').inbox,[])
  for (const fn of [
    q=>{delete q.messages[0][key+'Epoch']},
    q=>{q.messages[0][key+'Epoch']=2},
    q=>{q.channels[key].changed=at(100000,1)},
    q=>{q.messages[0].sent=at(105002)},
    q=>{q.messages[0].sent=at(100000,null)}
  ]) {
    const cold=F.resume(edited(v,fn))
    eq(view(cold,'A2').inbox,[])
    no(sent(cold,'A1','A2','m1','乙换线'))
    is(cold.messages[0].active,false)
  }
}
no(F.resume(edited(v,q=>{delete q.channels})))
no(F.channel(v,'other',true))
const paused=F.sample()
paused.phase='paused'
eq(view(paused,'A2').inbox,[])
const resumed=F.resume(cp(paused))
resumed.phase='drill'
eq(view(resumed,'A2').inbox,confirmed)
resumed.online=false
no(F.resume(resumed))
no(view(resumed,'A2'))
resumed.online=true
eq(view(resumed,'A2').inbox,confirmed)
const cutDuringPause=F.channel(paused,'team',false)
cutDuringPause.phase='drill'
cutDuringPause.team=true
eq(view(cutDuringPause,'A2').inbox,[])
for (const [who,key] of [['A1','send'],['A2','receive']]) {
  const s=F.sample()
  g(s,who)[key]=false
  g(s,who)[key]=true
  eq(view(s,'A2').inbox,[])
  no(step(s,'A2','m1','confirmed'))
}
const regranted=F.reissue(F.revoke(v,'A2'),'A2')
no(sent(regranted,'A1','A2','m1','乙换线'))
eq(view(F.resume(cp(regranted)),'A2').inbox,[])
const linked=F.relate(v,'A','B',true,true)
const linkedMsg=sent(linked,'A1','B1','r3','跨方',105002)
const directEdge=linkedMsg.relations.find(x=>x.from==='A'&&x.to==='B')
directEdge.share=false
directEdge.share=true
no(step(withTime(linkedMsg,105002),'B1','r3','delivered'))
no(step(withTime(F.relate(linkedMsg,'A','B',true,true),105002),'B1','r3','delivered'))
eq(view(linkedMsg,'A2').inbox,confirmed)
console.log('R14: 96 global/team changes, direct and API and cold reload. Pause, missing grants, resends and reissue')

// Keep game-clock P07 separate, never insert a service millisecond into a game receipt.
for (const [depart,slack,ok] of [[308000,4000,true],[311999,1,true],[312000,0,true],[312001,-1,false],[313000,-1000,false]]) {
  const out = E.check({...E.sample(),depart})
  is(out.ok,ok); is(out.slack,slack)
}
is(E.check({...E.sample(),ack:null}).ok,false)
is(E.check({...E.sample(),signal:{sent:300000,delivered:306000,received:308000,seq:[0,1,2,null,4]}}).ok,false)
console.log('P07 independent game clock: 308000 gives 4000 ms, deadline ±1 and missing acknowledgement checked')

// Before the barrier every field of the serialized view must be independent of hidden inputs.
for (const actor of ['A1','A2','B1','C1','leader','coach','guest','observer','manager','student','reviewer']) {
  const rival = actor === 'C1' ? 'B1' : 'C1'
  const left = player(v,rival,'hold'), right = player(v,rival,'claim')
  right.items.push({...item(v,'p1'),ref:'hidden',kind:'draft',body:'隐藏行'.repeat(100)})
  item(right,'d1').body='另一份私稿'
  item(right,'n1').body='不公开评议'
  right.card.text='教练暗号'
  right.messages[0].body='未收数据'.repeat(200)
  for (const cut of [at(103999),at(104000,1)]) for (const offset of [0,1,2,12]) {
    const opts={offset,limit:1}
    sameWire(view(left,actor,cut,opts),view(right,actor,cut,opts))
  }
  sameWire(view(left,actor),view(player(v,rival,'claim'),actor))
  sameWire(view(left,actor),view(v,actor))
}
const changedBody = edited(v,q => {q.messages[0].body='撤回原岗'})
changed(view(changedBody,'A2'),view(v,'A2'))
sameWire(view(changedBody,'A1'),view(v,'A1'))
changed(view(edited(v,q => {item(q,'p1').body='公开变化'}),'observer'),view(v,'observer'))
const more = edited(v,q => {q.messages.push({...q.messages[0],ref:'m2',delivered:at(105001,8),received:null,confirmed:null})})
sameWire(view(more,'A2',at(105001,7)),view(v,'A2',at(105001,7)))
changed(view(more,'A2',at(105001,8)),view(v,'A2',at(105001,8)))
const votes = ['A1','A2','B1','C1'].reduce((s,id) => player(s,id,'hold'),v)
is(F.advance(player(v,'B1','hold')).code,'WAIT')
no(player(v,'coach','hold'))
eq(player(v,'A1','claim'),{ok:false,code:'REPLAN'})
eq(player(votes,'A2','hold'),votes)
eq(player(votes,'A2','switch'),{ok:false,code:'SEALED'})
is(view(votes,'A2').sealed,'hold')
const run = F.advance(votes)
is(run.history[0].reserve,'free')
const gone = F.revoke(votes,'C1')
is(F.advance(gone).ok,false)
const fresh = F.reissue(gone,'C1')
no(F.seal(fresh,F.ticket(v,'C1'),'hold'))
eq(fresh.seals.map(x=>x.actor.id),['A1','A2','B1'])
const changedVote = player(fresh,'C1','claim')
is(changedVote.seals.length,4)
const settled = F.advance(changedVote)
is(settled.history[0].reserve,'occupied')
eq(settled.history[0].effects.map(x=>x.fallback),['home','home','reserve'])
eq(settled.root.transfers,[])
eq(settled.root.accounts.map(x => [x.owner,x.amount]),[['A',100],['B',100],['C',100]])
eq(F.advance(votes),run)
console.log('P09 seal: 11 roles/slots × 2 cutoffs × 4 pages equal, positive control differs. One renewed vote, no deadlock')

// P09. The legal in-play seat channel survives a guidance ban. A coach cannot use it.
const playing = edited(v,s => {s.phase='play';s.messages[0].phase='play';s.card.phase='play'})
eq(read(playing,'A2',104000,2),received)
for (const actor of ['leader','coach','student','reviewer','manager','observer','guest']) {
  no(sent(playing,actor,'A2','r2','暗示',105002))
  no(player(playing,actor,'hold'))
}
for (const actor of ['A1','A2','leader','coach','student','reviewer','manager','observer','guest']) {
  const page = view(playing,actor)
  eq(page.guidance,null); eq(page.hints,[]); eq(page.actions,[]); eq(page.export,[])
  sameWire(page,view(edited(playing,q => {q.card.text='不可见指导'; q.card.note='改序'}),actor))
}
const prep=edited(playing,q => {q.policy.play=true})
eq(view(prep,'A2').guidance,null)
const allow=F.issue(withTime(prep,100000))
allow.clock=at(105001,9)
eq(view(allow,'A2').guidance,{version:1,text:'留守原岗'})
eq(view(F.issue(allow,{...allow.card,explanation:'ok'}),'A2').guidance,{version:1,text:'留守原岗',note:'原岗需要留守'})
eq(view(F.issue(allow,{...allow.card,explanation:'invalid'}),'A2').guidance,{version:1,text:'留守原岗'})
for (const fn of [q=>{q.card.plan.depart=313000},q=>{q.card.plan.load=61},q=>{q.card.approved=false},
  q=>{q.card.rights=false},q=>{q.card.publicOnly=false},q=>{q.planVersion=2},q=>{q.window.authorized=null},
  q=>{q.card.phase='pre'},q=>{q.window.paused=true},q=>{q.card.until=105001},q=>{q.card.purpose='other'},
  q=>{q.card.to=F.ticket(q,'B1')},q=>{g(q,'A2').receive=false},q=>{g(q,'A2').since=100001},
  q=>{g(q,'coach').since=100001},q=>{g(q,'coach').guidance=false},q=>{q.card.plan.ack=308000},
  q=>{q.card.issued=at(105002)},q=>{q.card.explanation='other'},q=>{q.phase='paused'}]) {
  const page = view(edited(allow,fn),'A2')
  eq(page.guidance,null); eq(page.hints,[])
}
eq(view(F.revoke(allow,'coach'),'A2').guidance,null)
no(view(F.revoke(allow,'A2'),'A2'))
no(view({...allow,online:false},'A2'))
const renew = F.reissue(F.revoke(allow,'A2'),'A2')
renew.card.to=F.ticket(renew,'A2')
eq(view(renew,'A2',at(100001)).guidance,null)
eq(view(renew,'A2').guidance,null)
eq(view(edited(renew,q=>{q.card.issued=at(105001,8)}),'A2').guidance,null)
eq(view(edited(renew,q=>{q.card.issued=at(105001,null)}),'A2').guidance,null)
eq(view(edited(renew,q=>{q.card.issued=at(105001,9)}),'A2').guidance,null)
const issuedAgain=F.issue(renew)
eq(issuedAgain.card.issued,at(105001,9))
eq(view(issuedAgain,'A2',at(105001,8)).guidance,null)
eq(view(issuedAgain,'A2',at(105001,9)).guidance,{version:1,text:'留守原岗'})
is(view(withTime(allow,108999),'A2').guidance.version,1)
for (const ms of [109000,109001]) eq(view(withTime(allow,ms),'A2').guidance,null)

// B decides the previous result. An additional, current, positive grant is still necessary.
const playRoom = A.open(B.sample('tri'))
const chosen = B.script(playRoom).reduce(B.apply,playRoom)
const pending = B.apply(chosen,{id:'report',type:'report',winner:'C'})
const confirmedRoom = B.apply(pending,{id:'confirm',type:'confirm'})
const reversed = B.apply(confirmedRoom,{id:'undo',type:'undo'})
const w = {authorized:true,between:true,finalized:true,shared:false,paused:false}
for (const room of [playRoom,chosen,pending,reversed]) is(F.guide(B.read(room),w),false)
const next = B.read(confirmedRoom)
is(next.map,'M2'); eq(next.score,{A:0,B:0,C:1})
is(F.guide(next,w),true)
for (const key of Object.keys(w)) {
  for (const x of [!w[key],null,'true',undefined]) is(F.guide(next,{...w,[key]:x}),false)
}
for (const delta of [{map:null},{ended:true},{status:'pending'},{node:'play'},{results:[]},{starts:[{id:'start'}]}]) {
  is(F.guide({...next,...delta},w),false)
}
is(F.guide(next),false)
let between = F.exercise(confirmedRoom)
between.phase='between'
between.window=w
between.card={...v.card,phase:'between',from:F.ticket(between,'coach'),to:F.ticket(between,'A2')}
eq(view(between,'A2').guidance,null)
eq(view(between,'A2',at(100000)).hints,[])
between=F.issue(between)
eq(view(between,'A2',at(105001,8)).guidance,null)
is(view(between,'A2').guidance.version,1)
eq(view({...between,window:{...w,shared:true}},'A2').guidance,null)
no(view({...between,event:B.read(reversed)},'A2'))
const duel=A.open(B.sample('duel'))
const duelEnd=B.apply(B.script(duel).reduce(B.apply,duel),{id:'duel-report',type:'report',winner:'A'})
const other=B.read(B.apply(duelEnd,{id:'duel-confirm',type:'confirm'}))
is(F.guide(other,w),true)
no(view({...between,event:other},'A2'))
no(view({...between,event:other},'coach'))
const allGames = cp(confirmedRoom.raw)
allGames.format.stop='all'
const allRoom=A.open(allGames), allState=F.exercise(allRoom)
is(F.sameOrigin(between,confirmedRoom),true)
is(F.sameOrigin(between,confirmedRoom,'other'),false)
is(F.sameOrigin(between,allRoom),false)
no(F.view(allState,F.ticket(between,'A2')))
no(F.view(between,F.ticket(allState,'A2')))
const hiddenOnly = cp(confirmedRoom.raw)
hiddenOnly.state.evidence=[{id:'hidden',kind:'fact',value:'对手私料',source:'私录',allow:['B1'],at:at(0),known:{B1:at(0)}}]
const hiddenRoom=A.revise(confirmedRoom,hiddenOnly,confirmedRoom.revision)
is(F.sameOrigin(between,hiddenRoom),true)
eq(F.ticket(F.exercise(hiddenRoom),'A2'),F.ticket(between,'A2'))
console.log('P09/X07: legal seat channel, no coach relay, independent between-game gate and same-version fallback')

// Instructor, reviewer, manager and recipient rights do not imply one another.
for (const [actor,action] of [['coach','draft'],['reviewer','review'],['manager','manage'],['leader','publish']]) {
  eq(view(v,actor).actions,[action])
}
eq(refs(view(v,'student')),['p1','l1'])
eq(refs(view(v,'B1')),['p1'])
eq(refs(view(v,'guest')),['g1'])
eq(view(v,'guest').export,[])
const personal={space:'personal'}
for (const actor of ['coach','leader','reviewer','manager','A1','B1','C1']) eq(refs(view(v,actor,v.clock,personal)),[])
for (const actor of ['guest','observer']) no(view(v,actor,v.clock,personal))
eq(refs(view(v,'A2',v.clock,personal)),['n1'])
eq(view(v,'A2',v.clock,personal).export,[])
eq(view(v,'A2',v.clock,personal).inbox,[])
eq(refs(view(v,'A2')),['p1','l1'])
eq(refs(view(edited(v,q=>{item(q,'l1').approved=false}),'A2')),['p1'])
const renewGuest=F.reissue(F.revoke(v,'guest'),'guest')
eq(refs(view(renewGuest,'guest')),[])
no(F.read(renewGuest,F.ticket(v,'guest'),'g1','link'))
no(F.read(v,F.ticket(v,'B1'),'l1','detail'))
for (const ref of ['p1','l1','n1','g1','d1','m0',true,1,'']) no(sent(v,'A1','A2',ref,'同名',105002))
const extension = edited(v,q => {item(q,'n1').ref='r2'})
is(sent(extension,'A1','A2','r2','未覆盖',105002).ok,true)
eq(F.read(extension,who,'p1','detail').row,P[0])
eq(F.read(v,who,'l1','export').row,{ref:'l1',body:'核对席位'})
for (const op of ['detail','fragment','retry','reopen','link','export']) {
  is(F.read(v,who,'l1',op).ok,true)
  for (const s of [F.revoke(v,'A2'),F.reissue(v,'A2'),{...v,version:2},{...v,room:'异房'},{...v,open:false},
    {...v,online:false},withTime(v,110000),edited(v,x=>{g(x,'A2').source=false}),
    edited(v,x=>{item(x,'l1').active=false}),edited(v,x=>{g(x,'A2').role='student'}),
    edited(v,x=>{x.lineup[1].player='新队员'})]) no(F.read(cp(s),who,'l1',op))
}
is(F.view(withTime(v,109999),who).ok,true)
for (const ms of [110000,110001]) no(F.view(withTime(v,ms),who,at(104000,2)))
for (const bad of [null,{}, {...who,party:'B'}, {...who,person:'other'}, {...who,epoch:'1'}, {...who,version:0}]) no(F.view(v,bad))
for (const mod of ['replay','knowledge','wiki','training','simulation']) {
  const opts={module:mod}, row = view(v,'A2',v.clock,opts)
  eq(refs(row),mod==='simulation'?['p1','l1']:[mod])
  if (mod !== 'simulation') eq(row.inbox,[])
  const revoked = F.revoke(v,'A2')
  no(F.view(cp(revoked),who,v.clock,opts))
  no(view(edited(v,q=>{g(q,'A2').modules=g(q,'A2').modules.filter(x=>x!==mod)}),'A2',v.clock,opts))
}
console.log('P09/P11: 5 module surfaces, role actions, excerpt, private note, 6 re-read paths, expiry and removal')

// Seat identity stays fixed during substitution. The recipient and grant instance do not.
const roster = B.sample('asym')
roster.format.event.roster[1].bench=['替补甲二']
const reg = A.open(roster)
const first = B.script(reg).reduce(B.apply,reg)
const second = B.apply(B.apply(first,{id:'reported',type:'report',winner:'A'}),{id:'confirmed',type:'confirm'})
const changedSeat = B.apply(second,{type:'sub',id:'sub',party:'A',seat:'A2',player:'替补甲二'})
const oldRoom=F.exercise(second,'队甲',8),newRoom=F.exercise(changedSeat,'队甲',9)
is(F.ticket(newRoom,'A2').person,'替补甲二')
no(F.view(newRoom,F.ticket(oldRoom,'A2')))
eq(view(newRoom,'A2').inbox,[])
eq(view(newRoom,'A2',newRoom.clock,personal).published,[])
const stale = F.revoke(v,'A2'), back = F.reissue(stale,'A2')
no(F.view(back,who))
eq(view(back,'A2').inbox,[])
eq(view(back,'A2',back.clock,personal).published,[])
eq(read(back,'A2',104000,3),[])
const resent = sent(back,'A1','A2','r3','重新发送',105002)
const delivered=step(withTime(resent,105002,0),'A2','r3','delivered')
eq(view(step(withTime(delivered,105002,1),'A2','r3','received'),'A2').inbox,
  [{ref:'r3',stage:'received',body:'重新发送',received:at(105002,1)}])
eq(v,backup)
const browser = vm.createContext({})
for (const name of ['core','event','simulate','team']) {
  vm.runInContext(fs.readFileSync(require.resolve('../kit/'+name+'.js'),'utf8'),browser)
}
eq(cp(vm.runInContext("WR.team.view(WR.team.sample(), WR.team.ticket(WR.team.sample(),'A2'))",browser)),view(v,'A2'))
console.log('P09: substitution, revoke → reissue → new receipt only. Browser-style global WR matches CommonJS')


// Round 17. Reopening a window permits a new issue, never the old template.
const hasAdvice = s => {
  const x=view(s,'A2')
  eq(x.guidance,{version:1,text:'留守原岗'})
  eq(x.hints,['留守原岗'])
}
const noAdvice = s => {
  const x=view(s,'A2')
  if (!x.ok) { no(x);return }
  eq(x.guidance,null);eq(x.hints,[]);is(x.sound,false);is(x.actions.includes('guide'),false)
}
const toggles=[
  [s=>s.policy,'drill',false],
  [s=>s.window,'authorized',false],[s=>s.window,'paused',true],
  [s=>s,'online',false],[s=>s,'open',false],[s=>s,'phase','paused'],[s=>s,'phase','pre'],
  [s=>s,'planVersion',2],
  ...['coach','A2'].flatMap(id=>['guidance','active','member','source'].map(k=>[s=>g(s,id),k,false])),
  [s=>g(s,'A2'),'receive',false],[s=>g(s,'coach'),'control',true],
  [s=>g(s,'A2'),'control',false],[s=>g(s,'coach'),'role','student'],
  [s=>g(s,'A2'),'expires',105001],[s=>g(s,'coach'),'modules',['wiki']],
  ...['approved','publicOnly','rights'].map(k=>[s=>s.card,k,false]),
  [s=>s.card,'version',2],[s=>s.card,'phase','pre'],[s=>s.card,'until',105001],
  [s=>s.card,'purpose','other'],[s=>s.card.plan,'depart',313000],
  [s=>s.card.from,'epoch',2],[s=>s.card.to,'epoch',2]
]
for (const kind of ['asym','tri']) {
  const fixture=F.sample(kind)
  fixture.policy.drill=true
  hasAdvice(fixture)
  const saved=cp(fixture)
  for (const [get,key,stop] of toggles) for (const path of ['live','cold']) {
    let s=F.resume(cp(saved))
    const value=get(s)[key]
    get(s)[key]=stop
    noAdvice(s)
    no(F.issue(s))
    if (path==='cold' && !['online','open'].includes(key)) {
      s=F.resume(cp(s))
      is(s.ok,true)
      noAdvice(s)
    }
    get(s)[key]=value
    noAdvice(s)
    s=F.resume(cp(s))
    is(s.ok,true)
    noAdvice(s)
    const snapshot=cp(s)
    const fresh=F.issue(s)
    eq(s,snapshot)
    is(fresh.ok,true)
    is(fresh.guideEpoch>saved.guideEpoch,true)
    eq(fresh.card.issued,at(105001,9))
    eq(view(fresh,'A2',at(105001,8)).guidance,null)
    hasAdvice(fresh)
    hasAdvice(F.resume(cp(fresh)))
    fresh.card=cp(saved.card)
    noAdvice(fresh)
  }
  for (const field of ['policy','window','card','grants']) {
    const s=F.resume(saved),original=cp(s[field]),off=cp(original)
    if (field==='policy') off.drill=false
    if (field==='window') off.authorized=false
    if (field==='card') off.approved=false
    if (field==='grants') off.find(g=>g.id==='coach').guidance=false
    s[field]=off
    noAdvice(s)
    s[field]=original
    noAdvice(F.resume(cp(s)))
    eq(view(s,'A2').inbox,confirmed)
  }
  const closedSnapshot=edited(saved,s=>{s.policy.drill=false})
  const restored=F.resume(closedSnapshot)
  restored.policy.drill=true
  noAdvice(restored)
  restored.card.guideEpoch=restored.guideEpoch
  restored.guideClosed=false
  noAdvice(restored)
  hasAdvice(F.issue(restored))
  const lost=edited(saved,q=>{delete q.card.guideEpoch})
  noAdvice(F.resume(lost))
  const s=F.resume(saved)
  s.policy.drill=true
  s.policy.play=true
  g(s,'B1').guidance=false
  hasAdvice(s)
  s.policy.drill=false
  eq(view(s,'A2').inbox,confirmed)
  s.policy.drill=true
  noAdvice(s)
  eq(view(s,'A2').inbox,confirmed)
  const fresh=F.issue(s)
  hasAdvice(F.channel(fresh,'sharing',false))
  hasAdvice(F.channel(fresh,'team',false))
}
const shared=F.resume(cp(between))
shared.window.shared=true
noAdvice(shared)
shared.window.shared=false
noAdvice(shared)
no(F.issue(shared))
const closedBetween=F.resume(cp(shared))
closedBetween.window=cp(w)
noAdvice(closedBetween)
no(F.issue(closedBetween))
console.log('R17: 2 formats × '+toggles.length+' closures × live/cold. Fresh issue only, independent messaging and permanent first sharing')

// R17 review. Apply one effective change through each public edit shape.
// m1 and the card were issued at 100000/0, r8 and votes at or after 105001/9.
let eligibilityChecks=0
for (const kind of ['asym','tri']) {
  let source=F.sample(kind)
  source.policy.drill=true
  source=sent(source,'A2','A1','r8','反向消息',105002)
  for (const [seq,name] of ['delivered','received','confirmed'].entries())
    source=step(withTime(source,105002,seq),'A1','r8',name)
  const all=source.lineup.map(x=>x.seat)
  for (const id of all) source=player(source,id,'hold')
  hasAdvice(source)
  eq(view(source,'A2').inbox,confirmed)
  const reverse=view(source,'A1').inbox
  is(reverse[0].body,'反向消息')
  const cases=[
    // [field, replacement, lost scope]
    ['source',false,'seat'],['member',false,'seat'],['active',false,'seat'],
    ['control',false,'seat'],['modules',['wiki'],'seat'],['party','elsewhere','seat'],
    ['person','new-user','seat'],['role','student','seat'],['expires',105002,'seat'],
    ['since',105003,'seat'],['epoch',2,'seat'],['id','vacant','seat'],
    ['send',false,'send'],['receive',false,'receive'],['guidance',false,'guide'],
    ['since',100001,'early'],['modules',['simulation'],'none'],['expires',109999,'none'],
    ['modules-index','other','seat']
  ]
  function verify(s,who,lost,tag) {
    const cold=F.resume(cp(s))
    is(cold.ok,true,tag)
    const removed=lost==='seat' || lost==='early'
    const blockIn=who==='A1' && (removed||lost==='send') || who==='A2' && (removed||lost==='receive')
    const blockOut=who==='A2' && (lost==='seat'||lost==='send') || who==='A1' && (lost==='seat'||lost==='receive')
    const blockCard=(who==='coach'||who==='A2') && (removed||lost==='guide'||who==='A2'&&lost==='receive')
    for (const state of [s,cold]) {
      eq(view(state,'A2').inbox,blockIn?[]:confirmed,tag)
      eq(view(state,'A1').inbox,blockOut?[]:reverse,tag)
      if (blockCard) noAdvice(state)
      else hasAdvice(state)
      eq(state.seals.map(v=>v.actor.id),all.filter(id=>id!==who||lost!=='seat'),tag)
    }
    if (blockIn) no(step(cold,'A2','m1','received'))
    else eq(step(cold,'A2','m1','confirmed'),cold)
    if (blockOut) no(step(cold,'A1','r8','confirmed'))
    if (blockCard) hasAdvice(F.issue(cold))
    if (all.includes(who) && lost==='seat') {
      is(F.advance(cold).code,'WAIT')
      is(F.advance(player(cold,who,'hold')).ok,true)
    }
    eligibilityChecks++
  }
  for (const who of ['A1','A2','coach','B1']) for (const [key,value,lost] of cases) {
    if (who==='coach' && ['send','receive'].includes(key)) continue
    const idx=source.grants.findIndex(g=>g.id===who)
    for (const path of key==='modules-index'?['index']:['field','entry','table']) {
      const s=F.resume(cp(source)), original=cp(s.grants[idx])
      const next=who==='coach' && key==='control' ? true : value
      function edit(v) {
        if (path==='index') s.grants[idx].modules[original.modules.indexOf('simulation')]=v
        if (path==='field') s.grants[idx][key]=v
        if (path==='entry') s.grants[idx]={...s.grants[idx],[key]:v}
        if (path==='table') s.grants=s.grants.map((g,i)=>i===idx?{...g,[key]:v}:g)
      }
      edit(next)
      edit(path==='index'?'simulation':original[key])
      verify(s,who,lost,[kind,who,key,path].join('/'))
    }
  }
  for (const path of ['clock','ms']) {
    const s=F.resume(cp(source))
    g(s,'A2').expires=105003
    if (path==='clock') s.clock=at(105003)
    else s.clock.ms=105003
    s.clock=at(105002,2)
    verify(s,'A2','seat',kind+'/'+path)
  }
  eq(source.seals.map(v=>v.actor.id),all)
  hasAdvice(source)
}
console.log('R17 eligibility: '+eligibilityChecks+' edits, directional messages, card, seal and clock rechecked')

// Empty, issued and retired are distinct even if a draft claims the current
// epoch and contains two legitimate tickets. Only the host issue time counts.
let issueCases=0
for (const kind of ['duel','asym','tri']) {
  const who=kind==='duel'?'A1':'A2'
  const base=F.exercise(A.open(B.sample(kind)))
  base.policy.drill=true
  const draft={...cp(v.card),...F.program('main'),from:F.ticket(base,'coach'),
    to:F.ticket(base,who),issued:at(100000),guideEpoch:base.guideEpoch}
  const original=view(base,who)
  function blank(s) {
    for (const cut of [at(100000),at(105001,8),s.clock]) {
      const x=view(s,who,cut)
      eq(x.guidance,null);eq(x.hints,[]);is(x.actions.includes('guide'),false)
      sameWire(x,original)
    }
  }
  is(base.guideReceipt,null);is(base.guideClosed,false)
  no(F.issue(base))
  for (const path of ['direct','resume','plain','spread']) {
    let s=path==='direct'?F.exercise(A.open(B.sample(kind))):path==='resume'?F.resume(cp(base)):
      path==='plain'?cp(base):{...base}
    s.policy.drill=true
    s.card=cp(draft)
    blank(s)
    s=F.resume(cp(s))
    blank(s)
    s.guideReceipt=v.guideReceipt
    blank(s)
    no(F.issue(s,{...draft,plan:{...draft.plan,depart:313000}}))
    no(F.issue(s,{...draft,plan:{...draft.plan,load:61}}))
    no(F.issue(s,{...draft,approved:false}))
    const first=F.issue(s)
    is(first.ok,true)
    blank(s)
    eq(first.card.issued,at(105001,9))
    eq(view(first,who,at(105001,8)).guidance,null)
    is(view(first,who).guidance.text,draft.text)
    eq(view(F.resume(cp(first)),who).hints,[draft.text])
    const missing=edited(first,x=>{delete x.guideReceipt})
    blank(F.resume(missing))
    const swapped=edited(first,x=>{x.card.text='未核正文'})
    blank(swapped);blank(F.resume(swapped))
    const older=edited(first,x=>{x.card.issued=at(100000)})
    blank(older);blank(F.resume(older))
    for (const empty of [F.resume(cp(first)),cp(first)]) {
      empty.card=null
      const retired=F.resume(empty)
      is(retired.guideClosed,true);is(retired.guideReceipt,null)
      retired.card={...cp(first.card),guideEpoch:retired.guideEpoch}
      blank(retired);blank(F.resume(cp(retired)))
      retired.clock=at(105002)
      const second=F.issue(retired)
      eq(second.card.issued,at(105002))
      eq(view(second,who,at(105001,9)).hints,[])
      eq(view(second,who).hints,[draft.text])
      second.card=cp(first.card)
      blank(F.resume(cp(second)))
    }
    issueCases++
  }
}
console.log('Empty slot: '+issueCases+' draft paths require issue, cleared or replaced cards stay unavailable')

// P10, round 19. The program catalogue is the only source of system guidance.
// These are independent wording and E movement expectations, not an echo of program().
const expectedOrders=[
  ['hold','留守原岗','原岗需要留守','hold',100,null,null],
  ['main','沿主路到前哨接手，主路封闭就留守原岗',
    '演练设定第 308 秒出发，直达用 18 秒，到达后距交接截止还有 4 秒。','handoff',20,326000,4000],
  ['detour','经备用区绕行到前哨，备用区被占就留守原岗',
    '演练设定第 308 秒出发，先走 4 秒，再走 18 秒，恰好赶上第 330 秒交接。','handoff',20,330000,0]
]
for (const [key,text,note,duty,remaining,arrival,slack] of expectedOrders) {
  const p=F.program(key)
  eq([p.catalog,p.order,p.text,p.note],['F19.1',key,text,note])
  let b=E.fork(E.base(),key,{plan:p.plan,ops:[]})
  for (const party of ['A','B','C']) b=E.seal(b,party,party==='A'?p.plan.move:'hold',1)
  b=E.advance(b)
  const effect=b.history[0].effects[0]
  eq([effect.duty,b.budget.accounts[0].amount],[duty,remaining])
  eq(effect.check?.arrival ?? null,arrival===null ? null : [arrival,arrival])
  eq(effect.check?.slack ?? null,slack)
  p.plan.costs[0]=999
  p.note='外部改写'
  is(F.program(key).note,note)
  is(F.program(key).plan.costs[0],100-remaining)
}
for (const bad of ['other','toString','__proto__',null,1,{},['hold']]) no(F.program(bad))
const unauthorized=[
  '本场实战预测胜率81%', '这套打法十场能赢九场', '0.81', '教练自拟的普通文本'
]
let issuedCount=0,deniedCount=0
for (const kind of ['duel','asym','tri']) for (const phase of ['drill','between']) {
  let room=A.open(B.sample(kind))
  if (phase==='between') {
    const selected=B.script(room).reduce(B.apply,room)
    room=B.apply(B.apply(selected,{type:'report',id:'pr',winner:'A'}),{type:'confirm',id:'pk'})
  }
  const host=F.exercise(room), who=kind==='duel'?'A1':'A2'
  host.phase=phase
  if (phase==='between') host.window=cp(w)
  else host.policy.drill=true
  const first=view(host,who)
  const draft={...cp(v.card),from:F.ticket(host,'coach'),to:F.ticket(host,who),phase}
  for (const explanation of ['ok','timeout','invalid']) {
    for (const [key,text,note] of expectedOrders) {
      const legitimate=F.issue(host,{...draft,...F.program(key),explanation})
      is(legitimate.ok,true)
      const page=view(F.resume(cp(legitimate)),who)
      eq(page.guidance,explanation==='ok'?{version:1,text,note}:{version:1,text})
      eq(page.hints,[text])
      eq(page.export,[])
      eq([page.origins.guidance,page.origins.hints],['program','program'])
      sameWire(view(legitimate,who,at(105001,8)),first)
      issuedCount++
    }
    const trusted=F.issue(host,{...draft,explanation})
    for (const key of ['text','note']) for (const value of unauthorized) {
      no(F.issue(host,{...draft,explanation,[key]:value}))
      no(F.issue(trusted,{...trusted.card,[key]:value}))
      const altered=edited(trusted,s=>{s.card[key]=value})
      sameWire(view(altered,who),first)
      sameWire(view(F.resume(altered),who),first)
      // Even an internally consistent forged host copy must still pass the catalogue.
      altered.guideReceipt=JSON.stringify([altered.binding,altered.guideEpoch,altered.card])
      sameWire(view(altered,who),first)
      const restored=F.resume(altered)
      sameWire(view(restored,who),first)
      no(F.issue(restored))
      eq(view(trusted,who).hints,['留守原岗'])
      deniedCount++
    }
  }
  for (const patch of [{catalog:'F99.0'},{order:'other'},{order:'main'},{text:F.program('main').text},
    {note:F.program('main').note},{plan:F.program('detour').plan},{plan:{...draft.plan,move:'support'}},
    {plan:{...draft.plan,extra:'untrusted'}},{plan:{...draft.plan,depart:307999}},
    {explanation:'unknown'},{alternate:'untrusted'},{note:null},{text:['留守原岗']}]) no(F.issue(host,{...draft,...patch}))
}
eq([issuedCount,deniedCount],[54,144])
// Participant and source quotations stay in their own authorized columns.
const originalWords=edited(v,s=>{
  s.messages[0].body=unauthorized[0]
  item(s,'l1').body=unauthorized[1]
})
const quoted=view(originalWords,'A2')
eq([quoted.origins.inbox,quoted.origins.published,quoted.origins.export],['participant','source','source'])
eq([quoted.inbox[0].body,quoted.export[0].body],[unauthorized[0],unauthorized[1]])
eq(quoted.guidance,null);eq(quoted.hints,[])
const ordinary=F.issue({...originalWords,policy:{...originalWords.policy,drill:true}})
eq(view(ordinary,'A2').hints,['留守原岗'])
console.log('R19 P10: 54 issued, 144 substitutions denied; E actions, mismatched text/plan and cold replay checked')
