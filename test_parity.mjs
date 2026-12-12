// Run with Node 18+ and Python 3.10+. No npm or pip dependencies.
import assert from 'node:assert/strict';
import {execFileSync, spawnSync} from 'node:child_process';
import {readFileSync, mkdtempSync, rmSync} from 'node:fs';
import {fileURLToPath} from 'node:url';
import {join} from 'node:path';
import {tmpdir} from 'node:os';
import vm from 'node:vm';
import test from 'node:test';

const here = fileURLToPath(new URL('.', import.meta.url));
const html = readFileSync(join(here,'index.html'),'utf8');
const cli = (args) => execFileSync(process.env.PYTHON || 'python3',
  ['bench_plates.py', ...args], {cwd:here, encoding:'utf8'});
const scripts = [...html.matchAll(/<script[^>]*>([\s\S]*?)<\/script>/g)].map(m=>m[1]);
assert.equal(scripts.length,2);
const engine = new Function(scripts[0]+
  '\nreturn {report,inventory,forecast,buyFor,bestLoads,purchases,protein,steps,add,zero,dot,sum};')();
const {report,inventory,forecast,buyFor,bestLoads,purchases,protein,steps,add,zero,dot,sum}=engine;
const spec='45:6,35:2,25:4,10:4,5:6,2.5:2';
const rack=inventory(spec);
const p={bar:45,start:125,goal:225,jump:5,days:[1,4],date:'2026-12-12',sets:3,reps:5,ready:4};
const dir=mkdtempSync(join(tmpdir(),'platewise-'));
process.on('exit',()=>rmSync(dir,{recursive:true,force:true}));

function parity(bar,spec,goals){
  const args=['--bar',String(bar),'--plates',spec,'--json','-'];
  if(goals) args.push('--plan',...goals.map(String));
  const expected=JSON.parse(cli(args));
  const result=report(bar,inventory(spec),goals);
  assert.deepEqual(result,expected);
  return result;
}

test('all load vectors in order, including ties and fractional plates',()=>{
  const {loads}=parity(45,spec);
  assert.equal(loads.length,104);
  assert.equal(loads.at(-1).total_lb,560);
  assert.equal(sum(loads.map(g=>g.per_side.length)),576);
  assert.deepEqual(loads.find(g=>g.total_lb===225).per_side[0],[2,0,0,0,0,0]);
  assert.deepEqual(loads.find(g=>g.total_lb===300).per_side[0],[2,1,0,0,0,1]);
  for(const [bar,s] of [[0,'10:0'],[45,'45:4'],[33,'5:1,10:3,20:2,15:4,2.5:2'],
    [30,'1.25:2,2.5:2,5:6,10:2'],[15.25,'0.25:2,0.5:4,1:3,3:2'],[60,'25:4,10:6,45:6,35:2']]){
    const {loads}=parity(bar,s);
    const best=bestLoads(bar,inventory(s),loads.at(-1).total_lb);
    for(const g of loads) assert.deepEqual(best.get(g.total_lb),g.per_side[0]);
  }
});
test('all tied minimum purchases, coverage limits and full purchase curve',()=>{
  const goals=Array.from({length:104},(_,i)=>45+i*5);
  const {plans}=parity(45,spec,goals);
  const {series}=purchases(45,rack,[225,300]);
  assert.deepEqual(series,plans.map(g=>[g.goal_lb,sum(g.kits[0].counts)]));
  assert.equal(plans.find(g=>g.goal_lb===225).kits.length,2);
  assert.equal(plans.find(g=>g.goal_lb===300).kits.length,4);
  parity(30,'1.25:4,5:2,10:4,2.5:3',[30,45,60,65,60]);
  parity(45,'45:4',[45]);
  parity(0,'2.5:2,5:4,10:0',[0,10,25]);
});
test('both versions reject invalid inputs and incomplete coverage',()=>{
  const cases=[['2.5:3,2.5:2',45],['5:-2',45],['5:1.5',45],['0:5',45],['0.2:2',45],['45:4',225],[spec,226]];
  for(const [s,g] of cases){
    assert.throws(()=>report(45,inventory(s),[g]));
    assert.notEqual(spawnSync(process.env.PYTHON||'python3',['bench_plates.py','--plates',s,'--plan',String(g)],{cwd:here}).status,0);
  }
});
test('JSON file preserves terminal text, target selection and CSV output',()=>{
  const legacy=cli(['225','300','--all']);
  const file=join(dir,'report.json');
  assert.equal(cli(['225','300','--all','--json',file]),legacy);
  assert.deepEqual(JSON.parse(readFileSync(file)),report(45,rack));
  assert.match(legacy,/225 lb: 4 plates minimum/);
  assert.match(legacy,/300 lb: 8 plates minimum/);
  assert.match(cli(['--bar','30','--plates','1.25:2','32.5']),/1.25/);
});
test('time, skips, stalled sets, goal, uneven last step and protein',()=>{
  const start=p.date;
  const f=forecast(p,[],start);
  assert.equal(f.sessions.length,81);
  assert.equal(f.sessions[0].date,'2026-12-14');
  assert.equal(f.sessions.at(-1).date,'2027-09-20');
  const rows=f.sessions.slice(0,4).map(s=>({...s,status:'ready',sets:3,reps:5}));
  assert.equal(forecast(p,rows,start).sessions[0].weight,130);
  const paused=forecast(p,[rows[0],{...rows[1],status:'skip'}],start);
  assert.equal(paused.streak,1);
  assert.equal(paused.sessions.at(-1).date,'2027-09-23');
  assert.equal(forecast(p,rows.slice(0,1),'2027-03-14').sessions[0].date,'2027-03-15');
  for(const change of [{reps:4},{sets:2},{weight:135},{status:'hold'}]){
    assert.equal(forecast(p,[...rows.slice(0,3),{...rows[3],...change}],start).streak,0);
  }
  assert.ok(forecast({...p,goal:125},rows,start).done);
  assert.deepEqual(steps({...p,goal:132.5}),[125,130,132.5]);
  assert.throws(()=>steps({...p,days:[]}));
  assert.deepEqual(protein(80),[112,128,160]);
  assert.deepEqual(protein(176.37*.45359237),[112,128,160]);
});
test('purchase for exact progression and missing plates, including odd counts',()=>{
  const weights=steps(p);
  const kit=buyFor(45,rack.sizes,zero(rack.sizes),weights);
  assert.equal(sum(kit),12);
  assert.equal(sum(buyFor(45,rack.sizes,rack.counts,weights)),0);
  assert.deepEqual(buyFor(45,[45,10],[3,0],[135,225]),[1,0]);
  assert.deepEqual(buyFor(30,[5,2.5,1.25],[2,2,0],[30,32.5,35,37.5]),[0,0,2]);
  assert.throws(()=>buyFor(45,[45],[4],[50]));
  const s=rack.sizes.map((x,i)=>x+':'+kit[i]).join(',');
  const py=parity(45,s);
  const best=bestLoads(45,{sizes:rack.sizes,counts:kit},225);
  weights.forEach(w=>assert.deepEqual(best.get(w),py.loads.find(g=>g.total_lb===w).per_side[0]));
});
test('minimum top-ups agree with exhaustive small-rack search',()=>{
  const sizes=[5,2.5,1.25];
  for(const owned of [[0,0,0],[1,0,2],[0,3,1],[2,2,2]]){
    const opts=[];
    for(let i=0;i<=4;i++) for(let j=0;j<=6;j++) for(let k=0;k<=12;k++){
      const v=[i,j,k];
      opts.push({v,totals:bestLoads(30,{sizes,counts:add(owned,v)},45)});
    }
    opts.sort((a,b)=>sum(a.v)-sum(b.v)||dot(a.v,sizes)-dot(b.v,sizes));
    for(let mask=1;mask<128;mask++){
      const ws=Array.from({length:7},(_,i)=>30+2.5*i).filter((_,i)=>mask&(1<<i));
      const v=buyFor(30,sizes,owned,ws);
      const ref=opts.find(o=>ws.every(w=>o.totals.has(w))).v;
      assert.deepEqual([sum(v),dot(v,sizes)],[sum(ref),dot(ref,sizes)]);
    }
  }
});

// Run the actual page templates, events and exports against a minimal DOM adapter.
// This is a logic/markup check, not a browser layout or screenshot test.
function ui(hash=""){
  const elements=new Map(),listeners={},saved=new Map();
  const get=id=>{
    if(!elements.has(id)) elements.set(id,{id,style:{},clientWidth:800,dataset:{},
      scrollIntoView(){},focus(){},querySelector(){return null},showModal(){this.open=true},close(){this.open=false}});
    return elements.get(id);
  };
  const context=vm.createContext({TextEncoder,
    document:{getElementById:get,querySelector(){return {textContent:html.split('<style>')[1].split('</style>')[0]}},addEventListener(k,f){listeners[k]=f}},
    window:{location:{hash},addEventListener(){},scrollTo(){}},setTimeout(){},clearTimeout(){},
    localStorage:{getItem:k=>saved.get(k),setItem:(k,v)=>saved.set(k,v)}
  });
  const run=code=>vm.runInContext(code,context);
  scripts.forEach(run);
  run('var result; download=(name,text)=>result={name,text};');
  const click=action=>run('act({dataset:{do:'+JSON.stringify(action)+'}})');
  return {run,get,click,listeners};
}
test('page reports match real CLI CSV and JSON in both modes',()=>{
  const {run,get,click}=ui();
  const path=join(dir,'result.csv');
  for(const [tab,args] of [['calc',[]],['buy',['--plan','225','300']]]){
    click('tab:'+tab);
    if(tab==='buy'){
      click('rangeView:minimum');
      run('toggleFullRange(false)');
      get('goals').value='225, 300';
      run('applyGoals()');
    }
    assert.match(get('chart0').innerHTML,/<svg/);
    const py=JSON.parse(cli([...args,'--csv',path,'--json','-']));
    click('csv');
    assert.equal(run('result.text'),readFileSync(path,'utf8'));
    click('json');
    assert.deepEqual(JSON.parse(run('result.text')),py);
  }
});
test('render alternatives, log, reschedule, export, restore and switch exercises',async()=>{
  const {run,get,click,listeners}=ui();
  click('higher');assert.equal(run('target'),230);
  click('load:225:1');assert.equal(run('choice'),1);
  click('view:art');assert.match(get('rows').innerHTML,/loadArt/);
  click('tab:plan');
  assert.match(get('content').innerHTML,/125 to 225 lb/);
  click('scheduleCSV');assert.equal(run('result.text').trim().split('\n').length,82);
  click('ical');assert.equal(run('result.text').match(/BEGIN:VEVENT/g).length,81);
  click('skip');get('status').value='skip';get('logDate').value=run('current().sessions[0].date');
  get('notes').value='<img src=bad>';
  run('putRecord({dataset:{index:-1}})');
  click('tab:log');assert.match(get('content').innerHTML,/&lt;img src=bad&gt;/);
  click('backup');run('validated(JSON.parse(result.text))');
  await listeners.change({target:{id:'exercise',value:'curl'}});
  assert.equal(run('historyForLift().length'),0);
  assert.equal(run('plan().bar'),30);
  click('tab:plan');assert.match(get('content').innerHTML,/40 to 65 lb/);
});
test('full offline report, multiple target diagrams and microplate shopping',()=>{
  const {run,click,get}=ui();
  click('fullReport');
  const doc=run('result.text');
  assert.ok(!doc.includes('<script'));
  assert.equal(doc.match(/<li>/g).length,576);
  assert.equal(doc.match(/class="loadArt"/g).length,104);
  assert.equal(doc.match(/class="chart"/g).length,2);
  run('filter="225,300"');click('view:art');
  assert.equal(run('shownRows.length'),14);
  run('plan().jump=2.5');
  click('tab:plan');
  assert.match(get('content').innerHTML,/Some steps cannot be built/);
  click('includeSizes');
  assert.equal(run('sum(training.extra)'),2);
  assert.equal(run('training.extra.at(-1)'),2);
  assert.equal(run('training.m.get(127.5).at(-1)'),1);
});
test('restored local data keeps each lift separate and exported diagrams show the correct plates',async()=>{
  const {click,get,run,listeners}=ui();
  click('load:300:0');click('liftCard');
  assert.match(run('result.text'),/2 x 45 \+ 35 \+ 2.5/);
  assert.match(run('result.text'),/127.5 lb per side  \/  8 plates/);
  await listeners.input({target:{id:'body',value:'176.37'}});
  assert.match(get('protein').innerHTML,/128 g/);
  click('record');
  Object.entries({status:'ready',logDate:run('today()'),actual:'125',setsDone:'3',repsDone:'5',notes:'Good form'}).forEach(([id,v])=>get(id).value=v);
  run('putRecord({dataset:{index:-1}})');
  assert.equal(run('current().streak'),1);
  click('backup');
  run('restoring=validated(JSON.parse(result.text));data=fresh()');
  assert.equal(run('historyForLift().length'),0);
  click('confirmRestore');
  assert.equal(run('current().streak'),1);
  await listeners.change({target:{id:'exercise',value:'squat'}});
  assert.equal(run('historyForLift().length'),0);
  await listeners.change({target:{id:'exercise',value:'bench'}});
  assert.equal(run('historyForLift()[0].note'),'Good form');
});

test('Weight range defaults to every setup and agrees with terminal reports',()=>{
  const {get,run,click}=ui('#range');
  const page=get('content').innerHTML;
  assert.match(page,/id="fullRange" checked/);
  assert.match(page,/Use full range \(45 - 560 lb\)/);
  assert.equal(page.match(/class="weight-row"/g).length,104);
  assert.match(page,/>576<\/strong>/);
  const box={};
  const row={dataset:{index:36},querySelector:()=>box};
  run('populateWeight')(row);
  assert.equal(box.innerHTML.match(/data-do="load:225:/g).length,7);
  const all=cli(['--max','--all']);
  assert.equal(all,cli([...Array.from({length:104},(_,i)=>String(45+i*5)),'--all']));
  for(const mode of ['all','minimum']){
    click('rangeView:'+mode);
    const file=join(dir,mode+'.csv');
    const expected=JSON.parse(cli(['--max',...(mode==='all'?[]:['--plan']),'--csv',file,'--json','-']));
    click('json');assert.deepEqual(JSON.parse(run('result.text')),expected);
    click('csv');assert.equal(run('result.text'),readFileSync(file,'utf8'));
    assert.equal(run('result.text').trim().split('\n').length,mode==='all'?577:105);
  }
});

test('checkbox, custom limits, blank and oversized input in both views',async()=>{
  const {click,get,run,listeners}=ui();
  const toggle=checked=>listeners.change({target:{id:'fullRange',checked}});
  const submit=value=>{
    get('goals').value=value;
    listeners.submit({target:{id:'goalForm'},preventDefault(){}});
  };
  click('tab:buy');
  for(const mode of ['all','minimum']){
    click('rangeView:'+mode);
    await toggle(false);
    submit('300');
    assert.equal(run('fullRange'),false);
    click('json');
    const report=JSON.parse(run('result.text'));
    if(mode==='all'){
      assert.equal(report.loads.length,52);assert.equal(report.loads.at(-1).total_lb,300);
      click('csv');assert.ok(run('result.text').trim().split('\n').at(-1).startsWith('300,'));
      submit('227');assert.equal(run('rangeLoads().at(-1).total_lb'),225);
    }else{
      assert.equal(report.plans[0].goal_lb,300);
      submit('225, 300');assert.equal(run('purchaseInfo.plans.length'),2);
    }
    await toggle(true);assert.equal(run('fullRange'),true);
    await toggle(false);submit('   ');assert.equal(run('fullRange'),true);
    await toggle(false);submit('1000');
    assert.equal(run('fullRange'),true);
    assert.match(get('content').innerHTML,/maximum is 560 lb/);
    await toggle(false);submit('abc');
    assert.match(get('goalError').textContent,/at least 45 lb/);
    await toggle(true);
  }
});

test('gaps and microplates keep the real maximum distinct from 5 lb coverage',async()=>{
  const {click,get,run,listeners}=ui();
  click('tab:buy');
  for(const [spec,max,continuous] of [['45:5',225,45],['2.5:2,1.25:2',52.5,50],['10:1',45,45]]){
    run('rack=inventory('+JSON.stringify(spec)+');resetLift();render()');
    click('rangeView:all');
    assert.ok(get('content').innerHTML.includes('Use full range (45 - '+max+' lb)'));
    click('json');assert.deepEqual(JSON.parse(run('result.text')),JSON.parse(cli(['--plates',spec,'--max','--json','-'])));
    click('rangeView:minimum');
    assert.equal(run('purchaseInfo.plans[0].goal_lb'),continuous);
    click('json');assert.deepEqual(JSON.parse(run('result.text')),JSON.parse(cli(['--plan','--plates',spec,'--max','--json','-'])));
  }
  click('rangeView:all');
  run('rack=inventory(defaultSpec)');
  await listeners.change({target:{id:'exercise',value:'curl'}});
  assert.match(get('content').innerHTML,/Use full range \(30 - 545 lb\)/);
  assert.throws(()=>execFileSync(process.env.PYTHON||'python3',['bench_plates.py','--max','300'],{cwd:here,stdio:'pipe'}));
});
