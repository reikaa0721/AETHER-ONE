import {installCinema} from './cinema.js'
import {installSeats} from './seats.js'
const $=s=>document.querySelector(s), all=s=>[...document.querySelectorAll(s)]
const el=id=>document.getElementById(id)
const say=(id,t)=>el(id).textContent=t
let zh=navigator.language.startsWith('zh')
try{zh=(localStorage.getItem('lang')??(zh?'zh':'en'))==='zh'}catch{}
const tr=(en,cn)=>zh?cn:en
const low=matchMedia('(prefers-reduced-motion: reduce)').matches
const links=all('nav a'), header=$('header'), hero=el('overview')
function menu(on){
 document.body.classList.toggle('menuOpen',on)
 el('menu').setAttribute('aria-expanded',String(on))
}
el('menu').onclick=()=>menu(!document.body.classList.contains('menuOpen'))
document.addEventListener('click',e=>{if(!e.target.closest('#menu'))menu(false)})
document.addEventListener('keydown',e=>{if(e.key==='Escape')menu(false)})
function scroll(){
 header.classList.toggle('scrolled',scrollY>40)
 let active=links.filter(a=>$(a.hash).getBoundingClientRect().top<=innerHeight*.45).pop()
 if(scrollY+innerHeight>=document.body.scrollHeight-4)active=links.at(-1)
 links.forEach(a=>a.classList.toggle('active',a===active))
 if(!low && scrollY<=innerHeight*1.25)hero.style.setProperty('--sy',scrollY*.17+'px')
}
window.addEventListener('scroll',scroll,{passive:true});scroll()
const names=[['Meridian Station','子午线站'],['Electric climber','电力攀爬器'],['Pacific Zero','太平洋零号港']]
let shot=0
function show(i){
 shot=(i+3)%3
 hero.dataset.shot=shot
 say('num','0'+(shot+1))
 $('.counter').style.setProperty('--n',shot*100+'%')
 say('place',tr(...names[shot]))
 const action=$('.actions a')
 action.href=['#engineering','#journey','#operations'][shot]
 action.querySelector('span').textContent=tr(...[['Explore system','探索系统'],['Ride along','体验上行'],['Departures','查看班次']][shot])
}
el('prev').onclick=()=>show(shot-1);el('next').onclick=()=>show(shot+1)
let swipe
hero.addEventListener('touchstart',e=>swipe=e.touches[0],{passive:true})
hero.addEventListener('touchend',e=>{
 const a=e.changedTouches[0],dx=a.clientX-swipe.clientX
 if(Math.abs(dx)>Math.max(55,Math.abs(a.clientY-swipe.clientY)*1.3))show(shot-Math.sign(dx))
},{passive:true})
if(!low){
 hero.addEventListener('pointermove',e=>{
  if(e.pointerType!=='mouse')return
  hero.style.setProperty('--px',16*(e.clientX/innerWidth-.5)+'px')
  hero.style.setProperty('--py',18*(e.clientY/innerHeight-.5)+'px')
 })
 const c=el('stars'),ctx=c.getContext('2d')
 const pts=Array.from({length:170},()=>[Math.random(),Math.random(),.3+Math.random()*.76,Math.random()*6.28])
 function resize(){c.width=hero.clientWidth;c.height=hero.clientHeight}
 window.addEventListener('resize',resize);resize()
 let animation=0,last=0
 function draw(t){
  animation=requestAnimationFrame(draw)
  if(t-last<42)return
  last=t;ctx.clearRect(0,0,c.width,c.height)
  if(shot===2)return
  for(let [x,y,r,phase] of pts){
   ctx.fillStyle='rgba(200,223,255,'+(.34+.26*Math.sin(t*.001+phase))+')'
   ctx.beginPath();ctx.arc((x*c.width+t*.00086*r)%c.width,y*c.height*.76,r,0,Math.PI*2);ctx.fill()
  }
 }
 new IntersectionObserver(([entry])=>{cancelAnimationFrame(animation);if(entry.isIntersecting)animation=requestAnimationFrame(draw)}).observe(hero)
}
const bed=el('bed'),cinema=el('cinema'),video=$('video')
bed.volume=.46
let sound=false
function soundLabel(){
 el('sound').setAttribute('aria-pressed',sound)
 el('sound').setAttribute('aria-label',tr('Ambient music','环境音乐'))
 say('soundText',sound?tr('Sound on','声音开启'):tr('Sound off','声音关闭'))
}
el('sound').onclick=async()=>{
 if(sound)bed.pause()
 else await bed.play().catch(()=>{})
 sound=!bed.paused;soundLabel()
}
all('dialog').forEach(d=>{
 d.querySelector('.close').onclick=()=>d.close()
 d.addEventListener('click',e=>{
 const r=d.getBoundingClientRect()
 if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)d.close()})
})
el('credits').onclick=()=>el('about').showModal()
const cutTitle=installCinema({tr,bed,video,cinema,el,all,resume(){
 if(sound)bed.play().catch(()=>{sound=false;soundLabel()})
}})
const specs=[
 ['35,786 km','Geostationary altitude above the equator.','赤道上方的地球静止轨道高度。'],
 ['155 m','The outer diameter of the passenger transfer ring.','旅客换乘环舱的外径。'],
 ['319 m','Tip to tip across the station’s two solar wings.','两侧太阳能翼完全展开后的总跨度。'],
 ['100,000 km','A pair of carbon composite ribbons extends from the Pacific to the counterweight.','双股碳复合缆带从太平洋一直延伸到外侧配重。']]
let twin,part=0,expanded=false
function select(btns,n){btns.forEach((b,i)=>{b.classList.toggle('picked',i===n);b.setAttribute('aria-pressed',i===n)})}
function component(i){
 part=i;select(all('#parts button'),i);say('metric',specs[i][0]);say('detail',tr(...specs[i].slice(1)))
 twin?.focus(i)
}
function separate(b){
 expanded=b;twin?.explode(b)
 el('explode').setAttribute('aria-pressed',b)
 say('explode',b?tr('Reassemble','重新组装'):tr('Explode view','分解结构'))
}
all('#parts button').forEach((b,i)=>b.onclick=()=>component(i))
el('explode').onclick=()=>separate(!expanded)
el('reset').onclick=()=>{separate(false);component(0);twin?.reset()}
new IntersectionObserver(async ([entry],o)=>{
 if(!entry.isIntersecting)return
 o.disconnect()
 try{
  const {mount}=await import('./twin/index.js')
  twin=mount(el('model'))
  if(!await twin.ready)throw Error('3D unavailable')
  component(part);separate(expanded)
 }catch{
  $('.controls').hidden=true
  el('model').style.background='url(/twin/offline.webp) center / contain no-repeat'
 }
},{rootMargin:'400px'}).observe(el('engineering'))
const stops=[
 [['Day 01 · PZ0','第 1 天 · PZ0'],['Pacific Zero','太平洋零号港'],['Board at sea level. The floating port holds the tether on the equator as your cabin begins to rise.','从海面登舱。浮式港口将缆带锚定在赤道上，客舱沿着缆带缓缓上升。']],
 [['Day 03 · In transit','第 3 天 · 途中'],['A window seat','靠窗座位'],['Play the six-day time lapse or drag to explore.','播放六天的延时旅程，或拖动时间轴自由探索。']],
 [['Day 07 · GEO','第 7 天 · GEO'],['Meridian Station','子午线站'],['After 144 hours, step into the transfer ring. The port you left is still directly below you.','经过 144 小时，步入换乘环舱。出发时的港口依然在正下方。']]]
const ride=el('ride')
let renderEarth,loadingEarth=false,frame=0
const run=el('runTrip')
function labelRun(){
 const label=frame?tr('Pause ascent','暂停上行'):tr('Play ascent','播放上行')
 run.title=label;run.setAttribute('aria-label',label)
 run.classList.toggle('running',!!frame)
}
function pause(){
 cancelAnimationFrame(frame);frame=0;labelRun()
}
function playTrip(){
 if(frame)return pause()
 const initial=+ride.value>=144?0:+ride.value,start=performance.now()
 function step(now){
  const t=Math.min(144,initial+(now-start)*.006)
  if(+ride.value!==Math.round(t*4)/4){ride.value=t;move()}
  if(t>=144)return pause()
  frame=requestAnimationFrame(step)
 }
 frame=requestAnimationFrame(step);labelRun()
}
run.onclick=playTrip
el('boardRide').onclick=()=>{ride.value=0;journey(1);playTrip();run.focus({preventScroll:true})}
new IntersectionObserver(([e])=>{if(!e.isIntersecting)pause()}).observe(el('trip'))
document.addEventListener('visibilitychange',()=>{if(document.hidden)pause()})
function move(){
 const t=Number(ride.value),v=35786/141
 const km=t<3?v*t*t/6:t>141?35786-v*(144-t)**2/6:v*(t-1.5)
 renderEarth?.(t,km)
 const p=t/144,zoom=2.45/(1+km/6740)+.12
 const alt=Math.round(km).toLocaleString('en-US')
 say('reading',t+' h   /   '+alt+' km')
 say('day',tr('DAY ','第 ')+String(Math.floor(t/24)+1).padStart(2,'0')+tr(' · IN TRANSIT',' 天 · 途中'))
 ride.setAttribute('aria-valuetext',el('reading').textContent)
 el('planet').style.transform='translate(10%,'+(17*(1-p)**4)+'%) rotate('+(-19+18*p)+'deg) scale('+zoom+')'
}
ride.oninput=()=>{pause();move()}
let stop=0
function journey(i){
 stop=i;select(all('.stops button'),i)
 el('scrubber').hidden=i!==1
 all('figure').forEach((f,j)=>f.hidden=i!==j)
 ;['day','tripTitle','tripDetail'].forEach((id,j)=>say(id,tr(...stops[i][j])))
 el('boardRide').hidden=i!==0
 if(i!==1)pause()
 else{
  labelRun();move()
  if(!loadingEarth){
   loadingEarth=true
   import('./globe.js').then(m=>m.globe(el('window'))).then(render=>{renderEarth=render;move()}).catch(()=>{})
  }
 }
}
all('.stops button').forEach((b,i)=>b.onclick=()=>journey(i))
$('.actions a').onclick=()=>{if(shot===1)journey(1)}
const booking=el('booking'),form=$('form'),flight=el('flight')
let board,updated,objectURL,loading
const date=t=>new Date(t).toLocaleDateString(zh?'zh-CN':'en-GB',{day:'numeric',month:'short',timeZone:'UTC'})
const utc=t=>t.slice(11,16)
function tick(){
 if(!board)return
 const now=new Date(Date.parse(board.now)+Date.now()-updated)
 $('time').textContent=now.toISOString().slice(11,19)+' UTC'
 if(Date.parse(board.departures[0].departure)<=+now)refresh()
}
function fill(){
 if(!board)return
 const {climber:c,departures:ds}=board
 say('service',c.service);say('km',Math.round(c.altitudeKm).toLocaleString('en-US'))
 say('speed',Math.round(c.speedKmh)+' km/h');$('.progress').style.setProperty('--progress',c.progress*100+'%')
 const prev=flight.value;flight.replaceChildren();el('rows').replaceChildren()
 ds.forEach((d,i)=>{
  flight.add(new Option(d.service+' · '+date(d.departure)+' · '+utc(d.departure),d.id))
  if(i>=4)return
  const b=document.createElement('button');b.className='row'
  for(const t of [d.service,date(d.departure),tr('Gate ','登舱口 ')+d.gate,utc(d.departure)]){
   const s=document.createElement('span');s.textContent=t;b.append(s)
  }
  b.insertAdjacentHTML('beforeend','<svg class="ne"><use href="#arrow"/></svg>')
  b.onclick=()=>issue(d.id);el('rows').append(b)
 })
 if(ds.some(d=>d.id===prev))flight.value=prev
 tick()
}
async function refresh(){
 if(loading)return loading
 loading=(async()=>{
  try{
   const r=await fetch('/api/status',{cache:'no-store',signal:AbortSignal.timeout(9000)})
   if(!r.ok)throw Error()
   board=await r.json();updated=Date.now();fill()
  }catch{
   board=null;flight.replaceChildren();el('rows').replaceChildren()
   const b=document.createElement('button');b.className='outline'
   b.textContent=tr('Reload departures','重新加载班次');b.onclick=refresh;el('rows').append(b)
   say('service','—');say('km','—');say('speed','—');$('time').textContent='UTC'
  }finally{loading=null}
 })()
 return loading
}
for(let i=1;i<=12;i++)for(let l of 'ABCD'){
 const seat=String(i).padStart(2,'0')+l
 el('seat').add(new Option(seat,seat,false,seat==='04A'))
}
const seatLabels=installSeats({tr,el})
async function issue(id){
 form.hidden=false;el('issued').hidden=true;say('error','')
 if(!booking.open)booking.showModal()
 if(!board)await refresh()
 if(id)flight.value=id
 if(!board)say('error',tr('Departures unavailable. Please reopen to retry.','班次暂时不可用，请重新打开重试。'))
}
$('.pass').onclick=()=>issue()
el('another').onclick=()=>issue()
function discard(){
 if(objectURL)URL.revokeObjectURL(objectURL)
 objectURL=null;el('ticket').removeAttribute('src');el('save').removeAttribute('href')
}
booking.onclose=()=>{discard();el('alias').value=''}
form.onsubmit=async e=>{
 e.preventDefault();say('error','')
 const submit=$('form button[type=submit]');submit.disabled=true
 try{
  const r=await fetch('/api/pass',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({flightId:flight.value,name:el('alias').value,seat:el('seat').value}),signal:AbortSignal.timeout(12000)})
  const p=await r.json()
  if(!booking.open)return
  if(!r.ok){
   if(r.status===409)await refresh()
   say('error',tr(p.error,p.code==='INVALID_NAME'?'请使用 1 至 32 位中文、字母或数字。':'请重新选择班次或重试。'));return
  }
  discard();objectURL=URL.createObjectURL(new Blob([p.svg],{type:'image/svg+xml'}))
  el('ticket').src=el('save').href=objectURL
  form.hidden=true;el('issued').hidden=false;el('save').focus()
 }catch{say('error',tr('Unable to issue pass. Try again.','暂时无法生成，请重试。'))}
 finally{submit.disabled=false}
}
const strings=all('[data-cn]').map(n=>[n,n.textContent])
function language(){
 document.documentElement.lang=zh?'zh-Hans':'en'
 strings.forEach(([n,en])=>n.textContent=tr(en,n.dataset.cn))
 $('#locale span').textContent=tr('EN','中')
 seatLabels();soundLabel();show(shot);journey(stop);component(part);separate(expanded);cutTitle();fill()
}
el('locale').onclick=()=>{zh=!zh;try{localStorage.setItem('lang',zh?'zh':'en')}catch{}language()}
language();refresh();setInterval(tick,1000);setInterval(()=>{if(!document.hidden)refresh()},60000)
document.addEventListener('visibilitychange',()=>{if(!document.hidden)refresh()})
