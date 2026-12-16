// Run with node tools/check_atlas.cjs [optional RedRSI checkout].
// Exercise the same viewer with a tiny DOM stub. Only run the trusted local asset.
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const root = path.join(__dirname, '..');
const read = p => fs.readFileSync(path.join(root, p), 'utf8');
const html = read('skills/map-agent-system/assets/viewer.html');
const model = JSON.parse(read('examples/agent-atlas/agent-atlas.json'));
const built = read('examples/agent-atlas/index.html');
assert.deepEqual(JSON.parse(built.match(/<script id="atlas" type="application\/json">([\s\S]*?)<\/script>/)[1]),model);
assert.equal(built.replace(/(<script id="atlas" type="application\/json">)[\s\S]*?<\/script>/,'$1null</script>'), html);
if(process.argv[2]) {
  const repo = path.resolve(process.argv[2]);
  for(const [key,src] of Object.entries(model.sources)){
    const file = path.resolve(repo,src.path);
    assert.ok(file.startsWith(repo+path.sep));
    const raw = fs.readFileSync(file,'utf8');
    const lines = raw.split(/\r?\n/);
    assert.ok(src.line>=1 && src.end<=lines.length,key);
    if(src.text!=null) assert.equal(src.text,src.path.endsWith('/SKILL.md')?raw:lines.slice(src.line-1,src.end).join('\n'),key);
  }
  const policy = JSON.parse(fs.readFileSync(path.join(repo,'redrsi_serve/data/workflow_policy.json'),'utf8'));
  assert.deepEqual(model.memory[0].entries.map(x=>x.content),policy.coarse_to_fine_rules);
}
const node = {textContent:'null',addEventListener(){},close(){},showModal(){throw Error('boot failed')}};
const context = vm.createContext({assert,example:model,document:{querySelector:()=>node,addEventListener(){}},
  location:{protocol:'file:',pathname:'/C:/work/agent-architecture-lab/examples/agent-atlas/index.html'}});
vm.runInContext(html.split('<script>')[1].split('</script>')[0],context);
vm.runInContext(String.raw`
loadModel(example);
assert.equal(defaultRoot(),'C:/work/RedRSI-Serve');
root=defaultRoot();
assert.equal(vscodeLink('C:/中文 工程',{path:'x y/a#b.py',line:9,column:2}),
  'vscode://file/C:/%E4%B8%AD%E6%96%87%20%E5%B7%A5%E7%A8%8B/x%20y/a%23b.py:9:2');
assert.equal(vscodeLink('/home/test',{path:'src/x.py',line:1}),'vscode://file/home/test/src/x.py:1:1');
for(const bad of ['../.env','http://foo','C:/x','nested/../../x','/absolute','dir/../x','a\\b','a/.. /x'])
  assert.throws(()=>vscodeLink(root,{path:bad,line:1}));
assert.throws(()=>vscodeLink(root,{path:'x',line:0}));
assert.ok(project().includes('agent_schedule'));
for(let i=0;i<model.roles.length;i++){
  setRole(i);
  for(let b=0;b<cases().length;b++){
    setBranch(b);
    for(compact of [false,true])assert.ok(!sequence().includes('undefined'));
    for(const id of cases()[b].steps){
      step=id;
      for(raw of [true,false]){const out=context();assert.ok(!out.includes('undefined'));if(req())assert.ok(out.includes('SYSTEM PROMPT'))}
    }
  }
  for(tab of [1,2,3,4])assert.ok(!panel().includes('undefined'));
}
for(pat=0;pat<patterns.length;pat++)assert.ok(!gallery().includes('undefined'));
assert.equal(readMemory('{"role":"r","kind":"ok"}','memory.jsonl')[0].content,'{"role":"r","kind":"ok"}');
assert.equal(readMemory('{"confirmed_facts":["原文"]}','task_notes.json')[0].content,'原文');
assert.equal(readMemory('# heading\nbody','m.md')[0].content,'# heading\nbody');
assert.throws(()=>readMessage({messages:[{}]}));
const request={stepId:'a',messages:[{role:'user',content:'<script>alert(1)</scr'+'ipt>'}]};
const run={id:'test',roleId:'schedule',scenarioId:'standard',complete:true,requests:[request,request]};
const revision=model.project.revision;
const {byStep,byPath}=readRuns({runs:[run],revision});
assert.equal([...byStep.values()][0].length,2);
assert.equal([...byPath.values()][0],1);
assert.equal(readRuns({runs:[{...run,complete:false}],revision}).byPath.size,0);
assert.throws(()=>readRuns({runs:[run,run],revision}));
assert.throws(()=>readRuns({runs:[run],revision:'unknown'}));
const simple={schemaVersion:'agent-atlas/2',project:{name:'<probe>',revision:'test',scope:'demo',skillVersion:'0',analyzedAt:'unknown'},
  roles:[{id:'reviewer',name:'reviewer',mission:'<img src=x>'}],steps:[{id:'check',label:'check',action:'inspect'}],
  scenarios:[{id:'default',label:'default',steps:['check']}],requests:[{step:'check',segments:[{title:'x',raw:'<tag>'}]}],sources:{}};
loadModel(simple);assert.ok(project().includes('&lt;img src=x&gt;'));assert.ok(project().includes('&lt;tag&gt;'));
assert.ok(!project().includes('RedRSI'));
assert.throws(()=>validate({...simple,roles:[...simple.roles,...simple.roles]}));
assert.throws(()=>validate({...simple,steps:[]}));
assert.throws(()=>validate({...simple,requests:[{step:'check',segments:[{title:'x',source:'absent'}]}]}));
assert.throws(()=>validate({...simple,sources:{bad:null}}),/数据格式错误/);
assert.throws(()=>validate({...simple,steps:[{id:'check',label:'check',action:''}]}),/数据格式错误/);
assert.throws(()=>validate({...simple,architecture:{links:[{from:'reviewer',to:'missing',label:'x'}]}}),/数据格式错误/);

const biAndLoop={
  ...simple,
  roles:[
    {id:'a',name:'A',mission:'m1'},
    {id:'b',name:'B',mission:'m2'},
    {id:'c',name:'C',mission:'m3'},
  ],
  architecture:{template:'blackboard'},
  steps:[{id:'s1',label:'step1',action:'act1'},{id:'s2',label:'step2',action:'act2'}],
  scenarios:[{
    id:'main',label:'main',steps:['s1','s2'],
    events:[
      {step:'s1',from:1,to:0,kind:'control',label:'ctrl-bi',both:true},
      {step:'s1',from:3,to:3,kind:'memory',label:'self-loop',condition:'loop-cond'},
      {step:'s2',from:1,to:2,kind:'data',label:'next'}
    ]
  }],
  requests:[{step:'s1',segments:[{title:'seg',kind:'input',raw:'v'}]}],
  tools:[{name:'t1',label:'tool',instructions:'locOnly'}],
  sources:{locOnly:{path:'a.py',line:1}}
};
loadModel(biAndLoop);
spatial=false;
assert.ok(project().includes('class="sketch"'));
assert.ok(project().includes('part input'));
assert.ok(!panel().includes('undefined'));
tab=2;assert.ok(panel().includes('未附原文')&&!panel().includes('undefined'));
compact=false;const seqFull=sequence();
assert.ok(seqFull.includes('marker-start="url(#a0)"'));
assert.ok(!seqFull.includes('marker-start="url(#a2)"'));
assert.ok(seqFull.includes('fill="white"'));
assert.ok(seqFull.includes('height="'));
assert.ok(seqFull.includes('V'));
compact=true;const seqFold=sequence();
assert.ok(seqFold.includes('loop-cond')&&seqFold.includes('>02<')&&!seqFold.includes('>03<'));
`,context);
console.log('Agent Atlas: packaged data, rendering, sources, links, memory and request checks passed.');
