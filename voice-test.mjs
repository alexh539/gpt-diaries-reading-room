import {rank,phrases,initReader} from './voice.mjs'
import assert from 'node:assert/strict'
const standard={name:'Microsoft David',lang:'en-US',voiceURI:'1'}
const natural={name:'Microsoft Andrew Online (Natural)',lang:'en-US',voiceURI:'2',localService:false}
assert(rank(natural)>rank(standard))
const text='Dr. Smith said hello. Then we started.\n'+('Words, words and more words. '.repeat(40))
const chunks=phrases(text)
assert(chunks.every(s=>s.length<=220))
assert.equal(chunks.join(' '),text.trim().replace('\n',' '))
const [voice,speed,preview,pause,stop,note]=Array.from({length:6},()=>({}))
voice.replaceChildren=(...list)=>voice.value=list[0]?.value
voice.add=x=>voice.value=x.value
global.Option=class{constructor(name,value){this.value=value}}
let available=[],changed,u
global.window={addEventListener(){},SpeechSynthesisUtterance:global.SpeechSynthesisUtterance=class{constructor(text){this.text=text}},speechSynthesis:{getVoices:()=>available,addEventListener:(e,f)=>changed=f,speak:x=>u=x,cancel(){}}}
const panel={querySelectorAll:q=>q==='select'?[voice,speed]:[preview,pause,stop],querySelector:()=>note}
global.document={addEventListener(){},querySelector:()=>({}),querySelectorAll:()=>[{textContent:'Read this page aloud',parentNode:{after(){}},addEventListener(){}}],createElement:()=>panel}
initReader()
const multilingual={...natural,name:'Microsoft Andrew Multilingual Online (Natural) - English (United States)',voiceURI:'3'}
available=[multilingual,standard,natural];changed()
preview.onclick();assert.equal(u.voice,natural)
const old=u;pause.onclick();old.onend();assert.equal(u,old)
pause.onclick();assert.equal(u.text,old.text)
assert.match(u.text,/Diaries[.] I asked/);assert.equal(u.rate,1.08)
voice.value='1';voice.onchange();assert.equal(u.voice,standard)
stop.onclick();const last=u;u.onend();assert.equal(u,last)
console.log('Voice ranking, sentence boundaries, late loading, pause, resume, selection, stop passed')

assert.equal(phrases('One. Two. Three.').length,1)
assert.equal(phrases('One. Two. Three.',false).length,3)
const spoken=[]
window.speechSynthesis.speak=x=>spoken.push(x)
speed.value='1.5'
const notes={textContent:'Read the notes'}
const page={querySelector:()=>({innerText:text})}
document.querySelector=()=>page
notes.parentNode={after(){}};notes.addEventListener=()=>{}
document.querySelectorAll=()=>[notes]
initReader()
speed.value='1.5'
notes.onclick()
assert.equal(spoken.length,2)
for(let i=0;i<spoken.length;i++){
 assert.equal(spoken[i].rate,1.3)
 spoken[i].onend()
}
assert.deepEqual(spoken.map(x=>x.text),chunks)
assert.equal(stop.hidden,true)
console.log('Queue order, speed cap and connected speech passed')

global.localStorage={getItem:key=>key==='gd-speed'?'0.95':'3'}
initReader()
assert.equal(voice.value,'3')
assert.equal(speed.value,'0.95')
