// A target chosen in Encounter tools while a refresh waits for the server is kept, even when that
// refresh brings a turn change (e2e test_damage_preview_with_temporary_hp failed on this race).
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

async function harness() {
  const selects = new Set(['featureTarget','effectSource','effectAnchor','checkpointSelect']);
  const elements = new Map();
  class Element {
    constructor(id='') { this.id=id; this.dataset={}; this.listeners={}; this._value=''; }
    get value() { return this._value; }
    set value(value) { this._value=String(value); }
    addEventListener(name,fn) { this.listeners[name]=fn; }
    replaceChildren(...children) {
      this.children=children;
      if(selects.has(this.id)) this.value=children[0]?.value ?? '';
    }
    append(...children) { this.children=children; }
  }
  const element=id => {
    if(!elements.has(id)) elements.set(id,new Element(id));
    return elements.get(id);
  };
  const people=turn=>({
    characters:[{id:'c',name:'Borin',hp:20,max_hp:20,life_state:'standing',effects:[],active:true,in_turn:turn==='c'}],
    monsters:[{id:'m',name:'Orc',hp:15,max_hp:15,life_state:'standing',effects:[],active:true,in_turn:turn==='m'}],lairs:[]});
  let state=people(null), hold=null, tick;
  const summary={checkpoints:[],displays:[],downed:[],undo:null};
  const context={
    document:{getElementById:element,createElement:()=>new Element(),activeElement:null},
    Option:function(name,id) { this.text=name; this.value=String(id); },
    FormData:class {},window:{},console,
    setInterval:fn=>{tick=fn;},confirm:()=>true,alert:()=>{},location:{},
    fetch:async url=>{
      if(hold) await hold;  // lets a test hold the server's answer
      return {ok:true,json:async()=>JSON.parse(JSON.stringify(url==='/api/features'?summary:state))};
    }
  };
  vm.runInNewContext(fs.readFileSync(path.join(__dirname,'../static/features.js'),'utf8'),context);
  const flush=()=>new Promise(resolve=>setImmediate(resolve));
  await flush();
  const choose=id=>{element('featureTarget').value=id;element('featureTarget').onchange();};
  return {element,flush,choose,
          setState:value=>{state=value;},people,
          hold:()=>{let release;hold=new Promise(resolve=>{release=()=>{hold=null;resolve();};});return release;},
          poll:()=>tick()};
}

(async()=>{
  // The race: a refresh is waiting, the user picks Orc, and the answer starts Borin's turn.
  let h=await harness();
  const release=h.hold();
  h.setState(h.people('c'));
  const polled=h.poll();
  await h.flush();
  h.choose('m');
  release(); await polled; await h.flush();
  assert.equal(h.element('featureTarget').value,'m','A target chosen during a refresh must be kept');
  assert.match(h.element('featureHealth').textContent,/^Orc:/);
  console.log('PASS: target chosen while a refresh waits is kept');

  // Without a choice in between, a turn change still moves the target to the current turn.
  h=await harness();
  h.setState(h.people('m'));
  await h.poll(); await h.flush();
  assert.equal(h.element('featureTarget').value,'m');
  console.log('PASS: a turn change still follows the current turn');

  // The e2e case: the battle starts, the screen still shows the old data, the user picks Orc, and the
  // next refresh brings Borin's turn: the choice is kept.
  h=await harness();
  h.setState(h.people('c'));  // the server's turn changed; this screen has not refreshed yet
  h.choose('m');
  await h.poll(); await h.flush();
  assert.equal(h.element('featureTarget').value,'m','A choice made on old data must not be overruled');
  console.log('PASS: a choice made before the refresh that shows the new turn is kept');

  // Once a refresh has shown the current turn, later turn changes are followed again.
  h.setState(h.people('m'));
  await h.poll(); await h.flush();
  h.choose('c');
  await h.poll(); await h.flush();   // same turn: the choice stays
  assert.equal(h.element('featureTarget').value,'c');
  h.setState(h.people('c'));
  await h.poll(); await h.flush();
  h.setState(h.people('m'));
  await h.poll(); await h.flush();
  assert.equal(h.element('featureTarget').value,'m','A later turn change is followed');
  console.log('PASS: later turn changes are followed after a choice');
})().catch(error=>{console.error(error);process.exitCode=1;});
