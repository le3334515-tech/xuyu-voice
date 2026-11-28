import assert from 'node:assert/strict';
import {SpeechSession} from './lib/speech/zh-tts.ts';

let active;
class Utterance {constructor(text) {this.text=text;}}
const voice={name:'English voice',lang:'en-GB',voiceURI:'en-gb'};
Object.assign(globalThis,{SpeechSynthesisUtterance:Utterance,window:{speechSynthesis:{getVoices:()=>[voice],cancel(){},speak(utterance){active=utterance;}}}});

async function scenario(run) {
  const errors=[], words=[], frames=[];
  let completions=0;
  const session=new SpeechSession({
    onError: value=>errors.push(value),
    onWord: (_, index)=>words.push(index),
    onFrame: (type, detail)=>frames.push([type,detail]),
    onPlaybackComplete: ()=>completions++,
  });
  await session.connect('en-gb','english');
  await session.speakStreamed('I would like more time, please.');
  try {await run({errors,words,frames,completed:()=>completions,utterance:active});}
  finally {session.close();}
}

await scenario(async ({utterance,errors,words,completed,frames})=>{
  const details=frames.map(([,detail])=>detail).join(' ');
  const before=words.slice();
  utterance.onerror({error:'voice-unavailable'});
  await new Promise(resolve=>setTimeout(resolve,450));
  assert.deepEqual(words,before,'visual progress continued after speech failed');
  assert.match(errors[0], /voice|speech/i);
  assert.doesNotMatch(errors[0]+details, /\p{Script=Han}/u);
  assert.equal(completed(),0);
});

await scenario(({utterance,errors,completed})=>{
  utterance.onend({elapsedTime:0});
  assert.equal(completed(),0,'the engine ended without audible playback');
  assert.equal(errors.length,1);
});

await scenario(({utterance,errors,words,completed})=>{
  assert.equal(utterance.lang,'en-GB');
  utterance.onstart();
  utterance.onboundary({charIndex:0,name:'word'});
  utterance.onend({elapsedTime:0.9});
  assert.equal(errors.length,0);
  assert.equal(completed(),1);
  assert.deepEqual(words,[0,5]);
});
console.log('English speech start, error, and completion regression checks passed.');
