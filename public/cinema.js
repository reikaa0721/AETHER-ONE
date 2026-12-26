// Both cuts share the same editorial timeline and caption file.
export function installCinema({tr,bed,video,cinema,el,all,resume}) {
  const chapters=all('#cinema .chapters button')
  const tools=cinema.querySelector('.filmTools')
  const track=video.querySelector('track').track
  const step=5
  const timecode=s=>'0'+Math.floor(s/60)+':'+String(Math.floor(s%60)).padStart(2,'0')
  let original=false, captions, active=-1, pending=null, timer

  const button=id=>{
    const b=document.createElement('button')
    b.type='button'
    b.id=id
    return b
  }
  const cc=button('filmCC'),share=button('shareChapter'),retry=button('filmRetry')
  const feedback=document.createElement('div')
  feedback.setAttribute('role','status')
  feedback.className='filmStatus'
  const link=document.createElement('input')
  link.readOnly=true
  link.hidden=true
  link.onclick=()=>link.select()
  const ccDownload=tools.querySelector('a')
  tools.insertBefore(cc,ccDownload)
  tools.insertBefore(share,el('download'))
  cinema.append(link,feedback)
  video.before(retry)
  retry.hidden=true
  const close=cinema.querySelector('.close')
  cinema.setAttribute('aria-labelledby','cutName')
  video.setAttribute('aria-keyshortcuts','K C ArrowLeft ArrowRight')
  for(const b of chapters)b.dataset.time=timecode(+b.dataset.t)
  function captionLabel(){
    cc.textContent=tr('中文 CC','中文字幕')
    cc.setAttribute('aria-pressed',String(captions))
    cc.title=tr('Chinese subtitles (C)','切换中文字幕 (C)')
  }
  function setCC(on){
    captions=on
    for(const t of Array.from(video.textTracks)){
      if(t.kind==='subtitles'||t.kind==='captions')t.mode=t===track&&on?'showing':'disabled'
    }
    captionLabel()
  }
  video.textTracks.addEventListener('change',()=>{
    if(!cinema.open)return
    captions=Array.from(video.textTracks).some(t=>t.mode==='showing'&&['subtitles','captions'].includes(t.kind))
    captionLabel()
  })
  cc.onclick=()=>setCC(!captions)
  function labels(){
    el('switchCut').textContent=original?tr('Play director’s cut','切换到导演版'):tr('Play original','切换到原版')
    el('cutName').textContent=original?tr('Original','原版'):tr('Director’s cut','导演版')
    el('download').href=video.src
    ccDownload.textContent=tr('VTT ↓','下载 VTT ↓')
    ccDownload.title=tr('Download Chinese subtitles','下载中文字幕')
    close.setAttribute('aria-label',tr('Close film','关闭影片'))
    share.textContent=tr('Share chapter','分享章节')
    link.setAttribute('aria-label',tr('Chapter link','章节链接'))
    retry.textContent=tr('Retry playback','重新播放')
    captionLabel()
  }
  function notify(s){
    clearTimeout(timer)
    feedback.textContent=s
    timer=setTimeout(()=>feedback.textContent='',2600)
  }
  function progress(){
    const t=pending??video.currentTime
    const i=Math.max(0,chapters.findLastIndex(b=>+b.dataset.t<=t))
    if(active!==i){
      active=i
      chapters.forEach((b,j)=>{
        b.classList.toggle('current',i===j)
        if(i===j)b.setAttribute('aria-current','step')
        else b.removeAttribute('aria-current')
      })
    }
    const b=chapters[i],start=+b.dataset.t,end=+(chapters[i+1]?.dataset.t??76)
    b.style.setProperty('--played',Math.min(100,100*(t-start)/(end-start))+'%')
  }
  video.ontimeupdate=progress
  video.onloadedmetadata=()=>{
    if(pending!==null){
      video.currentTime=pending
      pending=null
    }
    progress()
  }
  video.onerror=()=>{retry.hidden=false}
  const start=()=>video.play().catch(err=>{
    if(err.name==='NotAllowedError')notify(tr('Press play to begin','点击播放开始观看'))
  })
  const outro=el('afterFilm')
  video.addEventListener('ended',()=>{
    if(cinema.open)outro.hidden=false
  })
  video.addEventListener('play',()=>outro.hidden=true)
  el('replay').onclick=()=>seek(0,true)
  el('fromFilm').onclick=()=>{
    cinema.close()
    document.querySelector('.pass').click()
  }
  function seek(t,autoplay){
    outro.hidden=true
    pending=video.readyState?null:t
    video.currentTime=t
    progress()
    if(autoplay)start()
  }
  function changeCut(useOriginal,t,autoplay){
    original=useOriginal
    const captionsPath=original?'/original.zh-Hans.vtt':'/zh-Hans.vtt'
    video.querySelector('track').src=ccDownload.href=captionsPath
    retry.hidden=true
    const src=original?'/AETHER-ONE.mp4':'/Director.mp4'
    if(!video.src.endsWith(src)||video.error){
      video.src=src
      video.load()
    }
    labels()
    setCC(captions)
    seek(t,autoplay)
  }
  function open(useOriginal=false,t=0,autoplay=true){
    bed.pause()
    cinema.showModal()
    video.preload='metadata'
    captions=tr(false,true)
    changeCut(useOriginal,t,autoplay)
  }
  retry.onclick=()=>changeCut(original,pending??video.currentTime,true)
  all('.watch').forEach(b=>b.onclick=()=>open())
  el('switchCut').onclick=()=>changeCut(!original,video.ended?0:(pending??video.currentTime),!video.paused||video.ended)
  chapters.forEach(b=>b.onclick=()=>seek(+b.dataset.t,true))

  share.onclick=async()=>{
    const url=new URL(location.pathname,location.origin)
    url.searchParams.set('film',original?'original':'director')
    url.searchParams.set('t',chapters[active].dataset.t)
    link.hidden=true
    try{
      await navigator.clipboard.writeText(url.href)
      notify(tr('Chapter link copied','章节链接已复制'))
    }catch{
      link.value=url.href
      link.hidden=false
      link.select()
    }
  }
  cinema.addEventListener('keydown',e=>{
    if(e.ctrlKey||e.metaKey||e.altKey||e.target===link)return
    const key=e.key.toLowerCase()
    if(key==='c')setCC(!captions)
    else if(key==='k')video.paused?start():video.pause()
    else if(e.target!==video&&['ArrowLeft','ArrowRight'].includes(e.key)){
      seek(Math.max(0,Math.min(76,(pending??video.currentTime)+(e.key==='ArrowRight'?step:-step))),!video.paused)
    }else return
    e.preventDefault()
  })
  const url=new URL(location.href),cut=url.searchParams.get('film')
  let deep=['director','original'].includes(cut)
  cinema.onclose=()=>{
    outro.hidden=true
    video.pause()
    link.hidden=true
    feedback.textContent=''
    if(deep){
      deep=false
      const clean=new URL(location.href)
      clean.searchParams.delete('film')
      clean.searchParams.delete('t')
      history.replaceState(history.state,'',clean)
    }
    resume()
  }
  if(deep)queueMicrotask(()=>open(cut==='original',Math.min(75,Math.max(0,Number(url.searchParams.get('t'))||0)),false))
  return labels
}
