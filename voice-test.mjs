import {rank,phrases,initReader} from './voice.mjs'
import assert from 'node:assert/strict'
const standard={name:'Microsoft David',lang:'en-US',voiceURI:'1'}
const natural={name:'Microsoft Andrew Online (Natural)',lang:'en-US',voiceURI:'2',localService:false}
assert(rank(natural)>rank(standard))
const text='Dr. Smith said hello. Then we started.\n'+('Words, words and more words. '.repeat(40))
const chunks=phrases(text)
assert(chunks.every(s=>s.length<=220))
assert.equal(chunks.join(' '),text.trim().replace('\n',' '))
assert(rank({...natural,name:'Microsoft Andrew Multilingual Online (Natural)'})>rank(standard))
assert.equal(phrases('One. Two. Three.').length,1)
assert.equal(phrases('One. Two. Three.',false).length,3)
console.log('Voice ranking and text segmentation passed. Run reader-test.html for DOM and speech queue checks.')
