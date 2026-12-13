'use strict'
const $ = id => document.getElementById(id)
const ctx = $('scene').getContext('2d')
const ground = document.createElement('canvas')
ground.width = ground.height = 1080
const ages = ['黑暗', '封建', '城堡', '帝王']
const names = ['时代', '人口', '经济人口', '军事人口', '食物', '木材', '黄金', '石料']
const time = t => [Math.floor(t / 60000), Math.floor(t / 1000) % 60].map(n => String(n).padStart(2, '0')).join(':')
let data, building, index = 0, timer, clock
function render(i) {
  if (!data) return
  index = Math.min(data.patches.length - 1, Math.max(0,i))
  const key = index - index % data.period
  const objects = new Map()
  for(let n = key; n <= index; n++) {
    const patch = data.patches[n][1]
    if(patch.frame !== n || (n === key && !patch.key)) throw new Error('数据中缺少关键帧')
    for(const id of patch.remove) objects.delete(id)
    for(const obj of patch.upsert) objects.set(obj[0], obj)
  }
  const t = data.patches[index][0]
  $('pos').value = t
  $('clock').textContent = time(t) + ' / ' + time(data.patches.at(-1)[0])
  ctx.drawImage(ground,0,0)
  for(const structure of [true, false]) {
    if(!$(structure ? 'building' : 'unit').checked) continue
    for(const [,owner,kind,x,y] of objects.values()) {
      if(structure !== building.has(kind)) continue
      const color = owner === 1 ? '#6fd6ff' : '#ffae73'
      ctx.save()
      ctx.translate(x*9, y*9)
      ctx.fillStyle = color
      ctx.strokeStyle = '#112b30'
      ctx.lineWidth = 1.5
      if(structure) {
        ctx.lineWidth = 2.8
        ctx.strokeStyle = color
        if(owner===2) ctx.setLineDash([6,3])
        ctx.strokeRect(-9,-9,18,18)
      } else {
        ctx.beginPath()
        if(owner===1) ctx.arc(0,0,6,0,Math.PI*2)
        else {ctx.rotate(Math.PI/4);ctx.rect(-5.5,-5.5,11,11)}
        ctx.fill()
        ctx.stroke()
      }
      ctx.restore()
    }
  }
  const format = (p,j) => {
    const v = data.players[index*2+p][j]
    return v == null ? '未知' : (j ? Math.floor(v) : ages[v] || '未知')
  }
  $('stats').innerHTML = names.map((n,j)=>'<tr><td>'+n+'</td><td>'+format(0,j)+'</td><td>'+format(1,j)+'</td></tr>').join('')
  $('verify').textContent = '第 '+(index+1)+' / '+data.patches.length+' 个采样点 · '+t+' 毫秒。读取第 '+(key+1)+' 帧，再应用 '+(index-key)+' 条变化。'
}
function seek(t) {
  let l=0, r=data.patches.length
  while(l+1<r) {
    const m=(l+r)>>1
    if(data.patches[m][0]<=t) l=m
    else r=m
  }
  render(l)
}
function stop() {
  clearInterval(timer)
  timer=null
  $('play').textContent='播放'
}
$('play').onclick=()=>{
  if(timer) return stop()
  if(index===data.patches.length-1) render(0)
  clock=data.patches[index][0]
  let last=performance.now()
  $('play').textContent='暂停'
  timer=setInterval(()=>{
    const now=performance.now()
    clock+=(now-last)*Number($('speed').value)
    last=now
    if(clock >= (data.patches[index+1]?.[0] ?? Infinity)) seek(clock)
    if(index===data.patches.length-1) stop()
  },30)
}
$('pos').oninput=()=>{stop(); seek(+$('pos').value)}
$('next').onclick=()=>{stop(); render(index+1)}
$('back').onclick=()=>{stop(); render(index-1)}
$('building').onchange=$('unit').onchange=()=>render(index)
async function init() {
  const stream=new Blob([Uint8Array.from(atob(localSample),c=>c.charCodeAt(0))]).stream()
  data=await new Response(stream.pipeThrough(new DecompressionStream('gzip'))).json()
  building=new Set(data.buildings)
  const g=ground.getContext('2d')
  data.map.forEach(([type,h],n)=>{
    g.fillStyle=({1:'#284658',2:'#384947',13:'#395a45',14:'#213e38',110:'#4e5341',48:'#414d38'})[type] || '#26483c'
    g.fillRect((n%120)*9,Math.floor(n/120)*9,9,9)
    g.fillStyle='rgba(215,220,169,'+h*.035+')'
    g.fillRect((n%120)*9,Math.floor(n/120)*9,9,9)
  })
  for(let j=0;j<=120;j+=10) {
    g.fillStyle='#ffffff10'
    g.fillRect(0,j*9,1080,1); g.fillRect(j*9,0,1,1080)
  }
  const marks=[]
  data.players.forEach(([age],i)=>{
    if(i<2 || age<=data.players[i-2][0]) return
    const n=Math.floor(i/2), b=document.createElement('button')
    marks.push(n)
    b.textContent=time(data.patches[n][0])+' · P'+(1+i%2)+' 进'+ages[age]
    b.onclick=()=>{stop();render(n)}
    $('marks').append(b)
  })
  $('pos').min=data.patches[0][0]
  $('pos').max=data.patches.at(-1)[0]
  $('pos').disabled=$('play').disabled=false
  render(marks[2] ?? 0)
}
init().catch(e=>{$('verify').textContent='无法读取样本。请保留同目录的 sample.js 并用新版浏览器打开。'+e.message})
for(const name of ['real','teach']) $(name).onclick=()=>{
  stop()
  $('match').hidden=name!=='real'
  $('lesson').hidden=name!=='teach'
  for(const which of ['real','teach']) $(which).setAttribute('aria-pressed',which===name)
}
let step=2
const moments=['11:40','12:05','12:36','13:26']
moments.forEach((t,i)=>{
  const b=document.createElement('button')
  b.textContent=t
  b.onclick=()=>{step=i; sketch()}
  $('stage').append(b)
})
function sketch(){
  const alt=$('case').selectedIndex, view=$('pov').selectedIndex
  const show=$('labels').checked, blind=view===1 && step===3
  const c=$('sketch').getContext('2d')
  const gold='#f2ca72', white='#e5f1e8', blue='#83d5fb', orange='#ffae73'
  function dot(x,y,r,color) {
    c.fillStyle=color;c.beginPath();c.arc(x,y,r,0,Math.PI*2);c.fill()
  }
  function text(x,y,s,color=white) {
    c.font='bold 34px system-ui';c.fillStyle=color;c.fillText(s,x,y)
  }
  function arrow(x,y,u,v,color) {
    c.save();c.translate(x,y);c.rotate(Math.atan2(v-y,u-x))
    const len=Math.hypot(u-x,v-y)
    c.strokeStyle=color;c.lineWidth=5;c.beginPath();c.moveTo(0,0);c.lineTo(len,0)
    c.lineTo(len-23,-14);c.moveTo(len,0);c.lineTo(len-23,14);c.stroke();c.restore()
  }
  c.fillStyle='#173832';c.fillRect(0,0,960,830)
  for(let i=0;i<960;i+=55){
    c.fillStyle='#ffffff0a';c.fillRect(i,0,1,830);c.fillRect(0,i,960,1)
  }
  for(let i=0;i<3;i++) $('stage').children[i].setAttribute('aria-pressed',i===step)
  $('stage').lastChild.setAttribute('aria-pressed',step===3)
  text(40,65,moments[step]+'　'+$('pov').value)
  const mine=(x,y,label)=>{
    for(let i=0;i<5;i++)dot(x+i*24,y+(i%2)*19,17,gold)
    text(x+8,y-36,label,gold)
  }
  mine(450,380,'主金')
  if(view!==1){
    mine(755,183,'背金')
    for(let i=0;i<11;i++)dot(590+i*26,694+Math.sin(i*3.7)*25,28,'#649674')
    text(655,790,'伐木区')
  }else text(615,776,'远处无视野','#a3b7ad')
  if(step>0){
    if(show){
      c.strokeStyle=blue;c.lineWidth=3;c.setLineDash(step===1?[12,10]:[])
      c.beginPath();c.arc(318,369,207,0,Math.PI*2);c.stroke();c.setLineDash([])
      text(76,123,step===1?'疑似压金':'塔已完工',blue)
      arrow(179,145,295,306,blue)
    }
    c.strokeStyle=blue;c.lineWidth=7;c.strokeRect(278,329,80,80)
    if(step>=2){c.fillStyle=blue;c.fillRect(292,343,52,52)}
  }
  if(view!==2||step>0){
    for(let i=0;i<4;i++)dot((step?278:72)+i*24,step?444:575,10,blue)
    if(step===0&&show)text(55,647,'村民前置',blue)
  }
  let x=458,y=453
  if(step===2){x=559;y=469}
  if(step===3){x=alt?734:655;y=alt?266:603}
  if(!blind){
    for(let i=0;i<5;i++)dot(x+i*24,y,11,orange)
    if(show && step>=2)arrow(504,431,x+26,y-23,orange)
    if(show && step===3)text(x-16,y+(alt?62:-44),alt?'恢复采金':'转去伐木',orange)
  }else if(show)text(558,490,'去向未知',orange)
  $('steptext').textContent=[
    view===2?'暂时没有看到进攻方的前置村民。':'四名村民离开原先的工作区。此时看不出会建什么。',
    '主金旁出现箭塔地基。可能是压金，也可能在完工前被取消。',
    '箭塔建成，五名村民离开主金。还不能判断接下来会闲置多久。',
    blind?'村民已离开当前视野。进攻方还需要侦察其他金矿。':alt?'五人离开主金 12 秒后已在背金恢复采集。主金受压，采金仍在继续。':'50 秒后，这五人正在伐木。不宜把这段时间全部算作闲置。'
  ][step]
}
for(const id of ['case','pov','labels']) $(id).onchange=sketch
Array.from($('quiz').children).forEach((b,i)=>b.onclick=()=>{
  $('answer').className='note'
  $('answer').textContent=['结局在决策时不可见。请只用当时可以验证的线索。','先看有没有替代矿。切到 13:26，对比甲乙，再切进攻方检查能否看见。','外观无法回答对方能否继续采金。'][i]
})
sketch()
