const search=document.querySelector('input[type=search]')
if(search){
 function filter(){
  const words=search.value.toLowerCase().trim().split(/\s+/)
  let count=0
  for(const row of document.querySelectorAll('.shelf .row')){
   row.hidden=!words.every(w=>row.dataset.search.toLowerCase().includes(w))
   if(!row.hidden)count++
  }
  for(const s of document.querySelectorAll('.shelf'))s.hidden=!s.querySelector('.row:not([hidden])')
  document.querySelector('output').textContent=count+' matching '+(count===1?'entry':'entries')
 }
 search.oninput=filter
 filter()
}
for(const el of document.querySelectorAll('.counter')){
 const input=el.querySelector('textarea'),select=el.querySelector('select'),output=el.querySelector('p')
 let n=0
 async function update(){
  const id=++n
  const lib=await import('/assets/'+select.value+'.js')
  if(id!==n)return
  const tokens=lib.encode(input.value)
  output.textContent=tokens.length+' tokens · '+tokens.map(t=>lib.decode([t]).replaceAll(' ','·')).join(' | ')
 }
 input.oninput=select.onchange=update;update()
}
import {initReader} from './voice.mjs'
initReader()

// Keep the article title first when there is no room for a side column.
const tools=document.querySelector('.story.entry .reading-tools')
if(tools){
 const entry=tools.parentElement,body=entry.firstElementChild
 const wide=matchMedia('(min-width: 64rem)')
 function placeTools(){
  if(wide.matches)entry.append(tools)
  else (body.querySelector(':scope > details')||body.querySelector('h1')).after(tools)
 }
 wide.addEventListener('change',placeTools)
 placeTools()
}
