export function rank(v){
 const name=v.name
 if(/^en[-_]US$/i.test(v.lang)&&name.startsWith('Microsoft Andrew Online (Natural)'))return 1000
 const quality=/natural|neural|premium|enhanced/i.test(name)?300:
   /google/i.test(name)||v.localService===false?180:/siri/i.test(name)?150:0
 const preferred=['Andrew','Brian','Guy','Christopher','Eric','Ryan','Daniel','Nathan','Aaron','Aria','Jenny','Samantha']
 const n=preferred.findIndex(word=>new RegExp('\\b'+word+'\\b','i').test(name))
 return quality+(n<0?0:75-5*n)+(/^en[-_]US/i.test(v.lang)?10:0)
}
export function phrases(text,group=true){
 const parts=[]
 const segmenter=typeof Intl.Segmenter==='function'?new Intl.Segmenter('en',{granularity:'sentence'}):null
 for(const line of text.split(/\n+/)){
  const sentences=segmenter?Array.from(segmenter.segment(line),x=>x.segment):[line]
  for(let sentence of sentences){
   sentence=sentence.trim()
   while(sentence.length>220){
    const begin=sentence.slice(0,220)
    const comma=Math.max(begin.lastIndexOf(', '),begin.lastIndexOf('; '),begin.lastIndexOf(': '))
    let at=comma>80?comma+1:begin.lastIndexOf(' ')
    if(at<=0)at=220
    parts.push(sentence.slice(0,at));sentence=sentence.slice(at).trimStart()
   }
   if(sentence)parts.push(sentence)
  }
 }
 if(!group)return parts
 // One utterance for connected sentences, letting the voice handle punctuation.
 const runs=[]
 for(const part of parts){
  const prev=runs.at(-1)
  if(prev && prev.length+part.length+1<=220){
   const separator=/[.!?,;:…]["'”’)]*$/u.test(prev)?' ':'\n'
   runs[runs.length-1]+=separator+part
  }else runs.push(part)
 }
 return runs
}
export function initReader(){
 const story=document.querySelector('.story')
 const buttons=[...document.querySelectorAll('.story button')].filter(b=>/^Read /.test(b.textContent))
 if(!buttons.length)return
 const panel=document.createElement('div')
 panel.className='narration'
 panel.innerHTML='<details class="voice-settings"><summary>Voice &amp; speed</summary><div class="preferences"><label>Voice<select aria-label="Narration voice"></select></label><label>Speed<select aria-label="Reading speed"><option>0.85</option><option>0.95</option><option>1</option><option>1.08</option><option>1.2</option><option>1.3</option></select></label><button type="button">Preview voice</button></div></details><button type="button" hidden>Pause</button><button type="button" hidden>Stop</button><small role="status"></small>'
 buttons[0].parentNode.after(panel)
 const [voice,speed]=panel.querySelectorAll('select')
 const [preview,pause,stop]=panel.querySelectorAll('button')
 const note=panel.querySelector('small')
 const synth=window.speechSynthesis
 if(!synth||!window.SpeechSynthesisUtterance){
  note.textContent='Speech is unavailable in this browser.'
  for(const x of [...buttons,preview,voice,speed])x.disabled=true
  return
 }
 function pref(key,value){try{if(value!==undefined)localStorage.setItem('gd-'+key,value);return localStorage.getItem('gd-'+key)}catch{return null}}
 const savedSpeed=pref('speed')
 speed.value=savedSpeed==='1.5'?'1.3':savedSpeed||'1.08'
 let voices=[],token=0,active=null,queue=[],cursor=0,paused=false,selection=null
 function update(){
  voices=synth.getVoices().filter(v=>/^en\b|^en_/i.test(v.lang)).sort((a,b)=>rank(b)-rank(a))
  const saved=pref('voice')
  voice.replaceChildren(...voices.map(v=>new Option(v.name,v.voiceURI)))
  if(voices.some(v=>v.voiceURI===saved))voice.value=saved
  if(!voices.length)voice.add(new Option('No English voices yet',''))
  if(!active)hint()
 }
 function chosen(){return voices.find(v=>v.voiceURI===voice.value)}
 function hint(){
  const v=chosen()
  note.textContent=!v?'Waiting for an English voice.':rank(v)<140?'Only a standard voice is selected. Try an enhanced voice in your device settings.':v.localService===false?'Online voice · your browser sends text to its speech service.':''
 }
 function cancel(){
  token++;synth.cancel();active=null
 }
 function finish(message=''){
  cancel();pause.hidden=stop.hidden=true;paused=false;pause.textContent='Pause'
  if(message)note.textContent=message;else hint()
 }
 function play(){
  const v=chosen()
  if(!v)return finish('No English voice available. Check your device speech settings.')
  const id=++token
  const pending=new Map()
  function show(){
   active=pending.get(cursor)
   note.textContent='Reading · '+(cursor+1)+' of '+queue.length
  }
  function enqueue(index){
   if(index>=queue.length||id!==token)return
   const u=new SpeechSynthesisUtterance(queue[index])
   pending.set(index,u)
   u.voice=v;u.lang=v.lang;u.rate=Math.min(1.3,Number(speed.value)||1);u.pitch=1
   u.onend=()=>{
    if(id!==token||index!==cursor)return
    pending.delete(cursor++)
    if(cursor===queue.length)return finish()
    show()
    enqueue(cursor+1)
   }
   u.onerror=e=>{if(id===token)finish('Voice unavailable ('+e.error+'). Choose another voice.')}
   if(index===cursor)show()
   synth.speak(u)
  }
  // Keep one additional passage ready without queueing an entire article.
  enqueue(cursor)
  enqueue(cursor+1)
 }
 function start(text){
  finish();queue=phrases(text);cursor=0
  if(!queue.length)return finish('No readable text here.')
  pause.hidden=stop.hidden=false;play()
 }
 voice.onchange=speed.onchange=()=>{
  pref('voice',voice.value);pref('speed',speed.value)
  if(active){cancel();play()}else hint()
 }
 stop.onclick=()=>finish()
 pause.onclick=()=>{
  paused=!paused
  if(paused){cancel();note.textContent='Paused';pause.textContent='Resume'}
  else{pause.textContent='Pause';play()}
 }
 preview.onclick=()=>start('Welcome to GPT Diaries. I asked AI to retrieve my work. It recreated it instead. So what happened to the original?')
 function remember(){
  const s=window.getSelection()
  if(s?.rangeCount&&!s.isCollapsed&&story.contains(s.getRangeAt(0).startContainer))selection=s.getRangeAt(0).cloneRange()
 }
 document.addEventListener('selectionchange',remember)
 for(const b of buttons){
  b.addEventListener('pointerdown',remember)
  b.onclick=()=>{
   if(b.textContent.includes('notes'))return start(story.querySelector('aside')?.innerText||'')
   let root=story
   if(b.textContent.includes('selected')){
    if(!selection)return finish('Highlight a line in the article first.')
    const range=selection.cloneRange()
    range.setEnd(story,story.childNodes.length)
    root=document.createElement('div');root.append(range.cloneContents())
   }else root=story.cloneNode(true)
   root.querySelectorAll('button,.narration,.reading-tools,aside,nav,details:not([open]),script,style,textarea,select,.counter,.sr-only,[hidden],a[href*=".docx"]').forEach(n=>n.remove())
   root.querySelectorAll('p,h1,h2,h3,h4,li,pre,div,br,tr,blockquote,a.grid').forEach(n=>n.after('\n'))
   start(root.textContent)
  }
 }
 synth.addEventListener('voiceschanged',update)
 update()
 window.addEventListener('pagehide',()=>finish())
}
