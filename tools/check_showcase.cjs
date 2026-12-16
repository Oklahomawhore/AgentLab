// Run with node tools/check_showcase.cjs. No external dependencies or target code.
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const read = file => fs.readFileSync(path.join(__dirname,'..',file),'utf8');
const html = read('examples/showcase/index.html');
const slot = /(<script id="atlas" type="application\/json">)([\s\S]*?)<\/script>/;
assert.equal(html.replace(slot,'$1null</script>'), read('skills/map-agent-system/assets/viewer.html'));
const docs = JSON.parse(html.match(slot)[2]).catalog;
const names = ['n8n','claude','deepagents','research','langchain','nanoclaw'];
assert.equal(docs.length,names.length+1);
for(const [i,name] of names.entries()){
  const sample=JSON.parse(read('examples/showcase/'+name+'.json'));
  assert.deepEqual(docs[i],sample);
  assert.equal(sample.project.slug,name);
  assert.match(sample.project.revision,/^[0-9a-f]{40}$/);
}
assert.deepEqual(docs.at(-1),JSON.parse(read('examples/agent-atlas/agent-atlas.json')));
const elements = new Map();
const node = id=>{
  if(!elements.has(id))elements.set(id,{textContent:id==='#atlas'?html.match(slot)[2]:'',scrollLeft:0,addEventListener(){}});
  return elements.get(id);
};
const ctx=vm.createContext({assert,document:{querySelector:node,addEventListener(){}},
  location:{protocol:'file:',pathname:'/C:/work/agent-architecture-lab/examples/showcase/index.html',hash:'#deepagents'}});
vm.runInContext(html.split('<script>')[1].split('</script>')[0],ctx);
vm.runInContext(String.raw`
assert.equal(model.project.slug,'deepagents');
const valid = html => assert.doesNotMatch(html,/undefined|NaN|Infinity|<script\b/);
for(let i=0;i<catalog.length;i++){
  switchProject(i);
  assert.equal(model.roles.length,[5,4,3,2,1,1,9][i]);
  assert.equal(camera.scale,1);
  const base=repository(model.project);
  if(i<6){
    assert.ok(base);
    for(const [key,source] of Object.entries(model.sources)){
      const a=jump(key);
      assert.ok(a.includes(base+'/blob/'+model.project.revision+'/'));
      assert.ok(a.includes('#L'+source.line));
    }
  }
  for(let r=0;r<model.roles.length;r++){
    setRole(r);
    if(i<6){
      assert.equal(stage().actor,A().id);
      assert.ok(req());
    }
    for(tab of [0,1,2,3,4])valid(panel());
    for(spatial of [true,false])valid(project());
    spatial=true;
    for(const yaw of [0,.4,1.57,3.14]){
      camera.yaw=yaw;
      const text=scene3d();
      valid(text);
      assert.equal((text.match(/data-role=/g)||[]).length,model.roles.length);
      assert.ok(text.includes('aria-pressed="true"'));
    }
    camera=homeView();
  }
  for(let j=0;j<cases().length;j++){
    setBranch(j);valid(sequence());
    for(const id of cases()[j].steps){
      selectStep(id);
      if(i<6)assert.equal(stage().actor,A().id);
      for(raw of [true,false])valid(context());
    }
  }
}
assert.equal(root,'C:/work/RedRSI-Serve');
const board = model.architecture.shared;
for(const flat of [true,false]){
  spatial=!flat;
  const out=project();
  assert.equal((out.match(/class="bb-board"/g)||[]).length,1);
  assert.ok(out.indexOf('SharedOptimizationBoard')<out.indexOf('agent_schedule'));
  assert.equal((out.match(/data-role="/g)||[]).length,9);
  assert.equal((out.match(/class="bb-plate"/g)||[]).length,flat?0:9);
  assert.ok(out.includes('读取角色快照')&&out.includes('写回角色状态'));
  for(const [title,name,type] of board.fields){
    assert.ok(out.includes(title)&&out.includes(name)&&out.includes(type));
    assert.ok(model.sources[board.source].text.includes('self.'+name));
  }
  assert.ok(out.includes('data-doc="board_init"')&&out.includes('data-doc="board_snapshot"'));
  assert.ok(out.includes('vscode://file/C:/work/RedRSI-Serve/redrsi_serve/orchestration/team.py:28:1'));
}
const withBoard = shared=>({...model,architecture:{...model.architecture,shared}});
assert.throws(()=>validate(withBoard({...board,source:'missing'})));
assert.throws(()=>validate(withBoard({...board,fields:[['status',{}]]})));
const oldBoard=withBoard({title:'legacy',fields:[['progress','<pending>']]});
validate(oldBoard);
for(const size of [1,2,4,6,9,16,33]){
  const view={arch:oldBoard.architecture,selected:0,roles:Array.from({length:size},(_,i)=>model.roles[i%model.roles.length])};
  const out=boardLayout(view,true);
  valid(out);
  assert.equal((out.match(/data-role="/g)||[]).length,size);
  assert.ok(out.includes('&lt;pending&gt;'));
}
spatial=true;
for(pat=0;pat<patterns.length;pat++){
  actor=0;
  valid(gallery());
  assert.equal((scene3d().match(/data-role=/g)||[]).length,patterns[pat][7].length);
}
switchProject(2);
setRole(2);
assert.equal(cases()[branch].id,'general');
assert.equal(req().role,'gp');
assert.ok(scene3d().includes('url(#arrow-conditional)'));
switchProject(3);
selectStep('compress');
assert.equal(A().id,'researcher');
assert.ok(context().includes('raw_notes'));
assert.ok(scene3d().includes('compressed_research'));
assert.ok(scene3d().includes('class="filejump"'));
assert.ok(scene3d().includes('deep_researcher.py 379–423'));
layer=2;
assert.ok(scene3d().includes(figures.context));
switchProject(0);
setRole(2);
assert.equal(layer,0);
layer=1;
assert.ok(scene3d().includes('research_findings'));
assert.ok(context().includes('research_findings'));
assert.ok(!context().includes('raw_notes'));
assert.ok(!repository({...model.project,github:'../foo'}));
assert.ok(!repository({...model.project,revision:'main'}));
assert.throws(()=>validate({...model,architecture:{links:[{from:'ghost',to:'lead',label:'missing'}]}}));
assert.throws(()=>validate({...model,steps:[{...stage(),actor:'ghost'},...model.steps.slice(1)]}));
assert.throws(()=>validate({...model,requests:[{...req(),role:'lead'}]}));
const before=scene3d();
controlView('left');assert.notEqual(scene3d(),before);
controlView('home');assert.equal(scene3d(),before);
`,ctx);
console.log('Showcase OK: seven models, source links, role/step binding, camera, twelve patterns, 2D and 3D.');
