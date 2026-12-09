// Export campaign bundle downloads through fetch; a refusal is reported in the Admin feedback
// instead of replacing the page with the server's JSON error. DOM and HTTP are mocked.
'use strict';
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const test=require('node:test');
const vm=require('node:vm');
const {installFeedback}=require('./battle-action-feedback-fixture.cjs');
const code=fs.readFileSync(path.join(__dirname,'../static/features.js'),'utf8');
const flush=()=>new Promise(resolve=>setImmediate(resolve));
async function setup(reply) {
    const elements=new Map();
    class Element {
        constructor(){this.dataset={};this.value='';this.files=[];this.listeners={};this.clicks=0;this.removed=false;}
        addEventListener(name,fn){this.listeners[name]=fn;}
        replaceChildren(...children){this.children=children;}
        append(...children){this.children=children;}
        click(){this.clicks++;}
        remove(){this.removed=true;}
    }
    const element=id=>{if(!elements.has(id))elements.set(id,new Element());return elements.get(id);};
    const state={active_campaign_id:'fixture',active_setup:{campaign_id:'fixture',name:'setup'},characters:[],monsters:[],lairs:[]};
    const summary={checkpoints:[],displays:[],downed:[],undo:null};
    const h={calls:[],links:[],urls:[],revoked:[],location:{}};
    const body=new Element();
    const context={window:{},document:{getElementById:element,body,activeElement:null,
            createElement:tag=>{const link=new Element();link.tag=tag;h.links.push(link);return link;}},
        FormData:class{},Option:function(name,id){this.text=name;this.value=String(id);},
        confirm:()=>true,alert:()=>{},location:h.location,setInterval:()=>{},
        URL:{createObjectURL:blob=>{h.urls.push(blob);return 'blob:bundle';},revokeObjectURL:url=>h.revoked.push(url)},
        fetch:async(url,request)=>{
            h.calls.push({url,request});
            if(url==='/api/campaign-bundle')return reply();
            return {ok:true,json:async()=>url==='/api/state'?state:summary};
        }};
    const {feedback}=installFeedback(context,{setTimeout:(fn)=>0,clearTimeout(){}});
    context.document.getElementById=element;
    context.setTimeout=(fn,delay)=>{h.timeout=delay;return 0;};
    vm.runInContext(code,context,{filename:'static/features.js'});await flush();
    return Object.assign(h,{element,feedback,
        run:async()=>{await element('exportBundle').onclick();await flush();},
        records:()=>feedback.snapshot().filter(record=>record.operation==='campaign-bundle.export')});
}
const zip={ok:true,status:200,headers:{get:name=>name==='Content-Disposition'?'attachment; filename="scrying-glass-campaign.zip"':null},
    blob:async()=>'zip bytes'};

test('export downloads the bundle without leaving the page',async()=>{
    const h=await setup(()=>zip);await h.run();
    const call=h.calls.find(c=>c.url==='/api/campaign-bundle');
    assert.equal(call.request.cache,'no-store');
    assert.deepEqual(h.urls,['zip bytes']);
    const link=h.links.find(l=>l.tag==='a');
    assert.equal(link.href,'blob:bundle');assert.equal(link.download,'scrying-glass-campaign.zip');
    assert.equal(link.clicks,1);assert.equal(link.removed,true);
    assert.equal(h.location.href,undefined);
    assert.equal(h.records().length,0);assert.equal(h.element('exportBundle').disabled,false);
});

test('a refused export is shown as an error and the page stays',async()=>{
    const h=await setup(()=>({ok:false,status:413,json:async()=>({detail:'Expanded bundle exceeds 100 MiB'})}));
    await h.run();
    assert.equal(h.location.href,undefined);assert.deepEqual(h.urls,[]);
    assert.equal(h.records().length,1);
    assert.equal(h.records()[0].severity,'error');
    assert.equal(h.records()[0].text,'Export failed: Expanded bundle exceeds 100 MiB');
    assert.equal(h.element('exportBundle').disabled,false);
});

test('a lost connection is reported and a later export clears the error',async()=>{
    let fail=true;
    const h=await setup(()=>{if(fail)throw new TypeError('Failed to fetch');return zip;});
    await h.run();
    assert.equal(h.records()[0].text,'Export failed: Connection to the server was lost.');
    fail=false;await h.run();
    assert.equal(h.records().filter(r=>r.severity==='error').length,0);
    assert.equal(h.links.filter(l=>l.tag==='a').length,1);
});
