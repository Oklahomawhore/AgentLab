// Exercise the trusted viewer with a synthetic workflow. No examples or framework needed.
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const root = path.join(__dirname, '..', 'skills', 'map-agent-system');
const viewer = fs.readFileSync(path.join(root, 'assets', 'viewer.html'), 'utf8');
const source = {path:'flow.toml',line:7,text:'note = summarize(matches)'};
const input = {
  schemaVersion:'agent-atlas/2',
  project:{name:'Archive desk',scope:'Book request',revision:'local',analyzedAt:'unknown',skillVersion:'0.4.0'},
  roles:['desk','editor'].map(id=>({id,name:id,mission:'route or check'})),
  steps:['enter','lookup','side','return','send','exit'].map(id=>({
    id,label:id,action:id,actor:['send','exit'].includes(id)?'editor':'desk'
  })),
  sources:{rule:source,hidden:{path:'provider.js',line:2}},
  scenarios:[{id:'reserve',label:'reserve',steps:['enter','lookup','side','return','send','exit']}],
  requests:[
    {step:'enter',systemKind:'summary',system:'hidden policy',systemSource:'hidden',coverage:'partial',
      segments:[{key:'book',title:'Request',raw:'<title>?'},{key:'temp',title:'Session',raw:'ephemeral'}]},
    {step:'side',baseStep:null,segments:[{title:'Unrelated',raw:'other branch'}]},
    {step:'return',baseStep:'enter',segments:[
      {key:'book',title:'Renamed',raw:'<title>?'},{key:'found',title:'Matches',kind:'tool',raw:'{{results}}',condition:'if hits'}
    ],contextChanges:[
      {op:'drop',from:['temp'],source:'rule',title:'Omit',detail:'Session only'},
      {op:'compress',phase:'output',from:['book'],title:'Prepare',detail:'Build a note',source:'rule'}
    ]},
    {step:'send',segments:[{key:'answer',kind:'summary',title:'Note',source:'rule'}],
      contextChanges:[{op:'compress',from:['found'],to:'answer',title:'Send',detail:'Only a short note',source:'rule'}]}
  ]
};
if(process.argv.includes('--fixture')){
  process.stdout.write(JSON.stringify(input));
  process.exit(0);
}
const nodes = new Map();
function element(key){
  if(!nodes.has(key))nodes.set(key,{textContent:'null',addEventListener(){},close(){},showModal(){}});
  return nodes.get(key);
}
const scope=vm.createContext({assert,input,document:{querySelector:element,addEventListener(){}},
  location:{protocol:'file:',pathname:''},setTimeout(){},clearTimeout(){}});
vm.runInContext(viewer.split('<script>')[1].split('</script>')[0],scope);
vm.runInContext(String.raw`
loadModel(input);
assert.equal(windowState().now.parts[0].body,null);
showWindow('part',0);
assert.ok(q('#inner').innerHTML.includes('未提供正文'));
assert.equal(clip,'');
selectStep('lookup');
assert.equal(windowState().now,null);
assert.equal(windowState().removed.length,0);
selectStep('side');
assert.equal(windowState().prev,null);
selectStep('return');
assert.equal(windowState().prev.id,'enter');
assert.equal(windowState().rows[0].status,'模板相同');
assert.equal(windowState().rows[1].status,'新增');
assert.equal(windowState().removed.find(o=>o.part.key==='temp').event.op,'drop');
assert.match(context(true),/丢弃规则/);
showWindow('lost',1);
assert.equal(clip,'ephemeral');
selectStep('send');
assert.equal(windowState().rows[0].status,'压缩规则');
assert.equal(windowState().removed[0].status,'未确认传递');
showWindow('part',0);
assert.ok(q('#inner').innerHTML.includes('{{results}}'));
assert.equal(clip,'note = summarize(matches)');
assert.ok(!context(true).includes('other branch'));
for(const mutate of [
  x=>x.requests[0].segments[1].key='book',
  x=>x.requests[2].baseStep='exit',
  x=>x.requests[2].contextChanges[0].from=['missing'],
  x=>x.requests[3].contextChanges[0].op='guess',
  x=>x.requests[3].contextChanges[0].source='unknown',
  x=>x.requests[3].contextChanges[0].to='found',
  x=>x.requests[3].segments[0].tokens=-2
]){
  const bad=JSON.parse(JSON.stringify(input));mutate(bad);assert.throws(()=>validate(bad))
}
const ask={role:'user',contextKey:'ask',content:'<script>',tokens:4};
const hit={role:'tool',content:'many matches',contextKey:'hit',tokens:2};
const entry={id:'A',stepId:'enter',messages:[ask],usage:{input_tokens:6}};
const search={id:'B',stepId:'return',previousId:'A',messages:[ask,hit],usage:{input_tokens:8}};
const run={id:'r1',scenarioId:'reserve',roleId:'desk',requests:[
  entry,{stepId:'side',previousId:null,messages:[ask]},search,
  {stepId:'return',messages:[ask,{...hit,content:'few'}]},
  {stepId:'send',roleId:'editor',messages:[{role:'user',contextKey:'brief',content:'one'}],
    contextChanges:[{op:'compress',title:'Note',detail:'Summary only',from:['hit'],to:'brief'}]}
]};
const sample={revision:'local',runs:[run,{...run,id:'r2',requests:[entry]}]};
assert.throws(()=>readRuns({...sample,runs:[{...run,requests:[search]}]}));
assert.throws(()=>readMessage({messages:[ask,ask]}));
assert.throws(()=>readMessage({messages:[{...ask,tokens:-1}]}));
importData('run',JSON.stringify(sample),'case');
assert.equal(step,'enter');
assert.equal(windowState().prev,null);
assert.ok(!context().includes('<script>'));
selectStep('return');
assert.equal(windowState().prev.id,'enter');
assert.equal(windowState().rows[0].status,'保留');
assert.equal(windowState().rows[1].status,'新增');
assert.match(context(true),/cx-meter/);
assert.match(context(true),/\+2 tokens/);
activeRecord=1;
assert.equal(windowState().prev.id,'return');
assert.equal(windowState().rows[1].status,'更新');
assert.equal(windowState().rows[1].event,undefined);
selectStep('send');
assert.equal(windowState().prev.who,'desk');
assert.equal(windowState().now.who,'editor');
assert.equal(windowState().rows[0].status,'压缩');
showWindow('part',0);
assert.match(q('#inner').innerHTML,/few/);
preferredRun='r2';selectStep('return');
assert.equal(windowState().observed,false);
assert.match(context(),/无记录/);
assert.ok(!context().includes('many matches'));
importData('msg',JSON.stringify([ask]),'manual');
assert.equal(windowState().prev,null);
showWindow('part',0);
assert.equal(clip,'<script>');
assert.ok(q('#inner').innerHTML.includes('&lt;script&gt;'));
selectStep('exit');
assert.equal(windowState().now,null);
`,scope);
console.log('Context OK: independent fixture, branches, evidence, handoff, retries, isolation and original text.');
