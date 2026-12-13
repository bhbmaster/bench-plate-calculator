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
  '\nreturn {report,inventory,solveRange,parseShop,forecast,buyFor,bestLoads,purchases,protein,steps,add,zero,dot,sum};')();
const {report,inventory,solveRange,parseShop,forecast,buyFor,bestLoads,purchases,protein,steps,add,zero,dot,sum}=engine;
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
  // Only plain decimals: 4_5 must not silently become 45, and 1/4 or 1e1 are not plate sizes.
  for(const s of ['1/4:2','1e1:2','4_5:2','0x10:2']){
    assert.throws(()=>inventory(s));
    assert.notEqual(spawnSync(process.env.PYTHON||'python3',['bench_plates.py','--plates',s],{cwd:here}).status,0);
  }
  for(const args of [['--bar','4_5'],['225','--bar','1e1'],['1/2'],['--warmup','2_25'],['--work','1e2']])
    assert.notEqual(spawnSync(process.env.PYTHON||'python3',['bench_plates.py',...args],{cwd:here}).status,0);
  assert.match(cli(['--plates','.5:2,45.:2','--max']),/0\.5/);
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
function ui(hash="",search="",priorData=null){
  const elements=new Map(),listeners={},saved=new Map();
  if(priorData) saved.set('platewise-v1',JSON.stringify(priorData));
  const get=id=>{
    if(!elements.has(id)) elements.set(id,{id,style:{},clientWidth:800,dataset:{},
      scrollIntoView(){},focus(){},setAttribute(k,v){this[k]=v},querySelector(){return null},showModal(){this.open=true},close(){this.open=false}});
    return elements.get(id);
  };
  const context=vm.createContext({TextEncoder,URLSearchParams,
    document:{documentElement:{dataset:{}},getElementById:get,querySelector(){return {textContent:html.split('<style>')[1].split('</style>')[0]}},addEventListener(k,f){listeners[k]=f}},
    window:{location:{hash,search},addEventListener(){},scrollTo(){}},setTimeout(){},clearTimeout(){},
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

test('All Combos defaults to every setup and agrees with terminal reports',()=>{
  const {get,run,click}=ui('#range');
  const page=get('content').innerHTML;
  assert.match(page,/id="fullRange" checked/);
  assert.match(page,/Use full range \(45 - 560 lb\)/);
  assert.equal(page.match(/class="weight-row"/g).length,25);
  assert.equal(run('rangeLoads().length'),104);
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

test('work, comparison and session energy match the CLI in lb and kg',()=>{
  const work=ui().run('workReport');
  // Normalize cross-realm objects and allow insignificant floating-point differences.
  const plain=obj=>JSON.parse(JSON.stringify(obj,(_,x)=>typeof x==='number'?+x.toPrecision(12):x));
  const compare=(result,...args)=>assert.deepEqual(plain(result),
    plain(JSON.parse(cli(['--work', ...args, '--json','-']))));
  const base=work(225);
  compare(base,'225');
  assert.ok(Math.abs(base.work.joules_per_rep-381.32379797)<1e-7);
  assert.equal(base.work.volume_lb,5400);
  const extended=work(225,15,8,3,125,{minutes:30,body_kg:80,mets:3.5});
  compare(extended,'225','--travel','15','--reps','8','--sets','3','--compare','125',
    '--session','30','--body-kg','80','--mets','3.5');
  assert.equal(extended.session.gross_kcal,140);
  assert.equal(extended.work.joules_total,base.work.joules_total);
  compare(work(52.5,12.5,10,4,null,{minutes:45,body_kg:180*.45359237,mets:6}),
    '52.5','--travel','12.5','--reps','10','--sets','4','--session','45','--body-lb','180','--mets','6');
});

test('warm-up uses reachable totals and strips plates from the outside in',()=>{
  const warmup=ui().run('warmupReport');
  for(const [bar,s,goal,expected] of [
    [45,spec,225,[45,90,135,180,200,225]],
    [45,'45:5',225,[45,135,225]],
    [30,'10:2,5:2,2.5:2,1.25:2',57.5,[30,32.5,45,50,57.5]],
    [45,spec,45,[45]]
  ]){
    const available=inventory(s);
    const result=JSON.parse(JSON.stringify(warmup(bar,available,goal)));
    assert.deepEqual(result,JSON.parse(cli(['--bar',String(bar),'--plates',s,'--warmup',String(goal),'--json','-'])));
    assert.deepEqual(result.warmup.map(row=>row.total_lb),expected);
    assert.equal(result.warmup.at(-1).percent,100);
    const sleeve=[];
    for(const row of result.warmup){
      for(const size of row.remove_lb) assert.equal(sleeve.pop(),size);
      sleeve.push(...row.add_lb);
      assert.deepEqual(sleeve,available.sizes.flatMap((s,i)=>Array(row.per_side[i]).fill(s)));
      assert.equal(bar+2*sum(sleeve),row.total_lb);
      assert.ok(row.per_side.every((n,i)=>2*n<=available.counts[i]));
    }
    if(s===spec&&goal===225){
      const swap=result.warmup.find(row=>row.total_lb===200);
      assert.deepEqual(swap.remove_lb,[2.5,10,10]);
      assert.deepEqual(swap.add_lb,[25,5,2.5]);
    }
  }
});

test('invalid work inputs and unreachable warm-up targets are rejected',()=>{
  const {run}=ui(),work=run('workReport'),warmup=run('warmupReport');
  for(const [calculate,args] of [
    [()=>work(225,0),['--work','225','--travel','0']],
    [()=>work(225,18,1.5),['--work','225','--reps','1.5']],
    [()=>warmup(45,rack,227),['--warmup','227']]
  ]){
    assert.throws(calculate);
    assert.equal(spawnSync(process.env.PYTHON||'python3',['bench_plates.py',...args],{cwd:here}).status,2);
  }
});

test('dark links, guides and theme switching preserve form state and private data',()=>{
  const {get,run,click,listeners}=ui('#energy','?theme=dark');
  assert.equal(run('document.documentElement.dataset.theme'),'dark');
  assert.equal(get('themeBtn')['aria-label'],'Switch to light mode');
  assert.match(get('workPanel').innerHTML,/381\.32 J/);
  const input=(id,value)=>listeners.input({target:{id,value}});
  input('sessionUnit','kg');input('sessionBody','80');
  click('theme');
  assert.equal(run('document.documentElement.dataset.theme'),'light');
  assert.equal(run("localStorage.getItem('platewise-theme')"),'light');
  assert.match(get('sessionPanel').innerHTML,/140 kcal/);
  input('sessionUnit','lb');
  assert.equal(get('sessionBody').value,176.37);
  assert.equal(run('energyData().session.gross_kcal'),140);
  click('backup');
  assert.equal(JSON.parse(run('result.text')).kg,null);
  assert.doesNotMatch(run('result.text'),/sessionBody|sessionKg|theme/);
  input('sessionBody','');input('compareLb','');
  assert.equal(run('Object.keys(energyData()).join()'),'work');
  input('riseIn','0');
  assert.match(get('workPanel').innerHTML,/warning/);
  input('riseIn','21');
  assert.match(get('workPanel').innerHTML,/Per rep/);
  for(const tab of ['calc','buy','warmup','energy','plan','log','db']){
    click('tab:'+tab);
    assert.match(get('guideText').innerHTML,/<b>What to enter<\/b> .{18,}.*<b>What you get<\/b> .{18,}/);
    if(tab==='buy')assert.match(get('head').innerHTML,/All Combos/);
  }
  assert.equal(ui('#combos').run('tab'),'buy');
});
test('live UI exports match terminal CSV and JSON for warm-up and work',()=>{
  const {get,run,click,listeners}=ui('#warmup');
  const path=join(dir,'lift.csv');
  const compareFiles=args=>{
    const py=JSON.parse(cli([...args,'--csv',path,'--json','-']));
    click('csv'); assert.equal(run('result.text'),readFileSync(path,'utf8'));
    click('json'); assert.deepEqual(JSON.parse(run('result.text')),py);
  };
  click('stage:4');assert.match(get('content').innerHTML,/Step 5 of 6/);
  compareFiles(['--warmup','225']);
  click('liftEnergy');
  compareFiles(['--work','225','--compare','125']);
  const input=(id,value)=>listeners.input({target:{id,value}});
  input('sessionUnit','kg');input('sessionBody','80');input('sessionMET','5');
  compareFiles(['--work','225','--compare','125','--session','30','--body-kg','80','--mets','5']);
  input('sessionBody','');input('compareLb','');input('liftReps','5');
  compareFiles(['--work','225','--reps','5']);
  run("historyForLift().push({weight:135,sets:2,reps:7,date:today(),status:'hold',note:''})");
  click('tab:log');assert.match(get('content').innerHTML,/logEnergy:0/);
  click('logEnergy:0');compareFiles(['--work','135','--reps','7','--sets','2']);
});


test('terminal help documents both tools and dark mode preserves machine output',()=>{
  const usage=cli(['--help']);
  for(const flag of ['--work','--travel','--compare','--warmup','--session','--body-kg','--body-lb','--mets','--dark','--report','--unit','--dumbbell','--stage','--handle'])
    assert.ok(usage.includes(flag));
  for(const args of [['--work','225','--compare','125'],['--warmup','225']]){
    assert.equal(cli([...args,'--json','-']),cli([...args,'--dark','--json','-']));
  }
});

// Mixed loads use exact mass for grouping. Permit tiny differences in the last
// decimal digits when the two languages convert to the chosen display unit.
const precise=n=>+n.toPrecision(13);
const normalized=obj=>JSON.parse(JSON.stringify(obj,(_,x)=>typeof x==='number'?precise(x):x));
const normalizedCSV=text=>text.replace(/(^|,)(\d+\.\d+)(?=,|\r?$)/gm,(_,comma,value)=>comma+precise(+value));
function compareExports({click,run},args){
  const file=join(dir,'units.csv');
  const expected=JSON.parse(cli([...args,'--csv',file,'--json','-']));
  click('json');
  const result=JSON.parse(run('result.text'));
  assert.deepEqual(normalized(result),normalized(expected));
  click('csv');
  assert.equal(normalizedCSV(run('result.text')),normalizedCSV(readFileSync(file,'utf8')));
  return result;
}
function rackPage(spec,bar=45,barUnit='lb'){
  const app=ui();
  app.run('data.spec='+JSON.stringify(spec)+'; rack=inventory(data.spec); Object.assign(plan(),'+
    JSON.stringify({bar,barUnit})+'); resetLift(); render()');
  return app;
}
function rejectCli(...args){
  assert.equal(spawnSync(process.env.PYTHON||'python3',['bench_plates.py',...args],{cwd:here}).status,2);
}

test('rack editor can keep the same face value in two units',()=>{
  const {click,get,run}=ui();
  click('rack');
  get('spec').value='10kg:2,10lb:4';
  click('paste');
  const editor=get('rackRows').innerHTML;
  assert.match(editor,/10 kg/);
  assert.match(editor,/10 lb/);
  run(`document.querySelectorAll=selector=>selector==='.rackrow'?['kg','lb'].map((unit,i)=>({
    dataset:{size:'10'},querySelector:k=>({value:k==='select'?unit:String(2+i*2)})
  })):[]`);
  click('saveRack');
  click('json');
  const result=JSON.parse(run('result.text'));
  assert.deepEqual(result.sizes,['10kg','10lb']);
  assert.deepEqual(result.counts,[2,4]);
  assert.equal(result.loads.length,6);
  assert.equal(precise(result.loads.at(-1).total),precise(45+40+20/.45359237));
});

test('mixed bar and plates preserve native markings, unmatched plates and display units',()=>{
  const spec='20kg:2,45lb:3,2.5:2',app=rackPage(spec,20,'kg');
  const {click,run,get}=app;
  const args=['--bar','20kg','--plates',spec,'--max'];
  assert.equal(run('displayUnit()'),'lb');
  const inLb=compareExports(app,args);
  assert.equal(inLb.unit,'lb');
  assert.equal(inLb.bar,'20kg');
  assert.deepEqual(inLb.sizes,['45lb','20kg','2.5lb']);
  assert.deepEqual(inLb.counts,[3,2,2]);
  assert.equal(inLb.loads.length,8);
  assert.equal(precise(inLb.loads.at(-1).total),precise(60/.45359237+95));
  assert.match(run('result.text'),/45lb \+ 20kg \+ 2\.5lb/);
  click('tab:buy');
  click('display:kg');
  assert.equal(run('displayUnit()'),'kg');
  assert.match(get('content').innerHTML,/kg/);
  const inKg=compareExports(app,[...args,'--unit','kg']);
  assert.equal(inKg.unit,'kg');
  assert.deepEqual(inKg.loads.map(g=>g.per_side),inLb.loads.map(g=>g.per_side));
  assert.deepEqual(inKg.loads.map(g=>precise(g.total)),inLb.loads.map(g=>precise(g.total*.45359237)));
  assert.equal(inKg.loads[0].total,20);
  assert.equal(precise(inKg.loads.at(-1).total),precise(60+95*.45359237));
  click('backup');
  run('restoring=validated(JSON.parse(result.text)); data=fresh()');
  click('confirmRestore');
  assert.equal(run('displayUnit()'),'kg');
  assert.equal(run('plan().barUnit'),'kg');
  click('display:lb');
  assert.deepEqual(compareExports(app,args),inLb);
  run('target=groups.at(-1).total_lb');
  click('tab:warmup');
  click('display:kg');
  const guide=compareExports(app,['--bar','20kg','--plates',spec,'--unit','kg','--warmup','103.0913']);
  const sleeve=[];
  for(const row of guide.warmup){
    for(const size of row.remove) assert.equal(sleeve.pop(),size);
    sleeve.push(...row.add);
    assert.deepEqual(sleeve,guide.sizes.flatMap((s,i)=>Array(row.per_side[i]).fill(s)));
  }
  assert.equal(precise(guide.target),precise(inKg.loads.at(-1).total));
});

test('exactly equal plate sums share a load while close lb and kg values remain distinct',()=>{
  const spec='10kg:2,5kg:4,22lb:2,10lb:2';
  const app=rackPage(spec);
  const {loads}=compareExports(app,['--plates',spec,'--max']);
  assert.equal(sum(loads.map(g=>g.per_side.length)),2*3*2*2);
  const twoTens=loads.find(g=>Math.abs(g.total-(45+20/.45359237))<1e-10);
  assert.equal(twoTens.per_side.length,2);
  assert.deepEqual(twoTens.per_side.map(sum),[1,2]);
  assert.equal(loads.find(g=>g.total===89).per_side.length,1);
  for(const bad of ['10kg:2,10kg:4','5lb:2,5:2','2oz:2','lb:4','5kg:-2']){
    assert.throws(()=>inventory(bad));
    rejectCli('--plates',bad,'--max');
  }
  rejectCli('--unit','oz');
});

test('kg-only and lb-only racks support converted totals, limits and reachable warm-up stages',()=>{
  const spec='20kg:4,10kg:2,5kg:2,2.5kg:2,1.25kg:2';
  const app=rackPage(spec,20,'kg'),args=['--bar','20kg','--plates',spec];
  const {click,get,run}=app;
  const lb=compareExports(app,[...args,'--max']);
  assert.equal(precise(lb.loads.at(-1).total),precise(137.5/.45359237));
  click('display:kg');click('tab:buy');
  const metric=[...args,'--unit','kg'];
  const kg=compareExports(app,[...metric,'--max']);
  assert.deepEqual(kg.loads.map(g=>g.total),Array.from({length:48},(_,i)=>20+2.5*i));
  run('toggleFullRange(false)');
  get('goals').value='82';run('applyGoals()');click('json');
  assert.equal(JSON.parse(run('result.text')).loads.at(-1).total,80);
  run('toggleFullRange(true)');
  click('rangeView:minimum');
  const {plans}=compareExports(app,[...metric,'--plan','--max']);
  assert.equal(plans[0].goal,137.5);
  run('target=groups.at(-1).total_lb');
  click('tab:warmup');
  const {warmup}=compareExports(app,[...metric,'--warmup','137.5']);
  assert.deepEqual(warmup.map(row=>row.total),[20,55,82.5,110,122.5,137.5]);
  const other=ui();
  other.click('display:kg');
  const converted=compareExports(other,['--unit','kg','--max']);
  assert.equal(converted.loads.length,104);
  assert.equal(precise(converted.loads.at(-1).total),precise(560*.45359237));
});

test('metric energy exports keep body weight separate from the load unit',()=>{
  const app=ui('#energy'),{click,listeners}=app;
  const input=(id,value)=>listeners.input({target:{id,value}});
  click('display:kg');
  input('liftLb','60');input('compareLb','40');
  input('sessionUnit','lb');input('sessionBody','180');
  const report=compareExports(app,['--work','60','--compare','40','--unit','kg','--session','30','--body-lb','180']);
  assert.equal(report.work.total_kg,60);
  assert.equal(report.work.volume_kg,1440);
  assert.equal(report.comparison.volume_kg,960);
  assert.equal(precise(report.session.body_kg),precise(180*.45359237));
  assert.equal(precise(report.work.joules_per_rep),precise(60*9.80665*.0254*15));
});

test('a metric plan keeps old pound logs intact and exports the original unit for each visit',()=>{
  const {click,run,get}=ui();
  run("historyForLift().push({date:plusDay(today(),-1),weight:135,sets:3,reps:5,status:'hold',note:''})");
  click('backup');
  run('const old=JSON.parse(result.text); delete old.displayUnit; delete old.plans.bench.barUnit; restoring=validated(old)');
  click('confirmRestore');
  assert.equal(run('displayUnit()'),'lb');
  run("Object.assign(plan(),{bar:20,barUnit:'kg',start:60,goal:65,jump:2.5}); data.spec='45lb:2,20kg:2,2.5kg:2,1.25kg:2'; rack=inventory(data.spec); resetLift()");
  click('tab:plan');click('scheduleCSV');
  assert.match(run('result.text'),/total_kg,jump_kg/);
  assert.match(run('result.text'),/20kg/);
  assert.doesNotMatch(run('result.text'),/45lb|unavailable/);
  click('record');
  const record={status:'ready',logDate:run('today()'),actual:'60',setsDone:'3',repsDone:'5',notes:'First metric visit'};
  for(const [id,value] of Object.entries(record)) get(id).value=value;
  run('putRecord({dataset:{index:-1}})');
  click('tab:log');click('logCSV');
  assert.match(run('result.text'),/,135,lb,3,5,/);
  assert.match(run('result.text'),/,60,kg,3,5,/);
});

test('selector photos are embedded, distinct and enlarge the current model',()=>{
  const {get,run,click}=ui('#dumbbells');
  const seen=new Set();
  for(const [model,label] of [['powerblock','PowerBlock EXP 90'],['nuobell80','NUOBELL 80 lb'],['nuobell32','NUOBELL 32 kg']]){
    click('dbModel:'+model);
    const html=get('content').innerHTML;
    assert.equal((html.match(/<img src="data:image\/webp;base64,/g)||[]).length,3);
    const photo=run('modelPhotos[dbState.model]');
    const bytes=Buffer.from(photo.src.split(',')[1],'base64');
    assert.equal(bytes.toString('ascii',0,4),'RIFF');
    assert.equal(bytes.toString('ascii',8,12),'WEBP');
    assert.equal(bytes.readUInt32LE(4)+8,bytes.length);
    assert.ok(html.includes('data-do="dbModel:'+model+'" aria-pressed="true"><img src="'+photo.src+'"'));
    seen.add(photo.src);
    click('modelPhoto');
    assert.equal(get('modal').open,true);
    for(const value of [label,photo.src,photo.alt,photo.source])assert.ok(get('modal').innerHTML.includes(value));
    click('close');
  }
  assert.equal(seen.size,3);
  click('dbKind:spin');
  assert.ok(!get('content').innerHTML.includes('data-do="modelPhoto"'));
});

test('PowerBlock stages, selector settings, gaps and matching pairs match the terminal',()=>{
  const app=ui('#dumbbells'),{run,click,get}=app;
  assert.equal(run('tab'),'db');
  const page=get('content').innerHTML;
  assert.match(page,/PowerBlock EXP 90/);
  assert.match(page,/mailto:bhbmaster@gmail\.com/);
  assert.ok(page.includes('https://github.com/bhbmaster/bench-plate-calculator'));
  const args=['--dumbbell','powerblock'];
  const full=compareExports(app,args);
  assert.equal(full.stage,3);
  assert.deepEqual(full.missing,[12.5,22.5,32.5,42.5,52.5,62.5,72.5,82.5]);
  for(const [stage,count,max] of [[1,15,50],[2,21,70],[3,27,90]]){
    click('dbStage:'+stage);
    const {settings,missing}=compareExports(app,[...args,'--stage',String(stage)]);
    assert.equal(settings.length,count);
    assert.equal(new Set(settings.map(s=>s.per_hand)).size,count);
    assert.equal(settings[0].per_hand,5);
    assert.equal(settings.at(-1).pair,max*2);
    assert.deepEqual(missing,full.missing.filter(w=>w<max));
    for(const s of settings){
      assert.equal(s.per_hand,5+10*s.blocks+2.5*s.adders);
      assert.equal(s.pair,2*s.per_hand);
    }
  }
  click('dbView:pair');
  assert.match(get('content').innerHTML,/180/);
  click('display:kg');
  const kg=compareExports(app,[...args,'--unit','kg']);
  assert.equal(kg.settings.at(-1).per_hand,40.82);
  // Round after doubling, never double an already rounded per-hand figure.
  assert.equal(kg.settings.at(-1).pair,81.65);
  rejectCli(...args,'--stage','4');
});

test('other dumbbell presets retain their native selectors in either output unit',()=>{
  const app=ui('#dumbbells'),{click}=app;
  for(const [model,native,step] of [['nuobell80','lb',5],['nuobell32','kg',2]]){
    click('dbModel:'+model);
    for(const unit of ['lb','kg']){
      click('display:'+unit);
      const result=compareExports(app,['--dumbbell',model,'--unit',unit]);
      assert.equal(result.native_unit,native);
      assert.equal(result.stage,null);
      assert.deepEqual(result.missing,[]);
      assert.equal(result.settings.length,16);
      assert.equal(result.settings[0].selector,step+' '+native);
      if(unit===native)assert.equal(result.settings.at(-1).per_hand,step*16);
    }
    rejectCli('--dumbbell',model,'--stage','1');
  }
});

// Verify all balanced setups independently of the app's grouping algorithm.
// Each count is for one handle, and each vector describes one end of it.
function checkSpinLoads(report){
  const {handle,handles,sizes,counts,settings,unit}=report;
  const mass=label=>parseFloat(label)*(label.endsWith('kg')?1:.45359237);
  const seen=new Set();
  let previous=-Infinity;
  for(const {per_hand,pair,per_side} of settings){
    assert.ok(per_hand>previous);
    previous=per_hand;
    assert.ok(per_side.length);
    let plateCount=0;
    for(const v of per_side){
      assert.equal(v.length,counts.length);
      assert.ok(v.every((n,i)=>Number.isInteger(n)&&n>=0&&n*2<=counts[i]));
      assert.ok(sum(v)>=plateCount);
      plateCount=sum(v);
      assert.ok(!seen.has(v.join(',')));
      seen.add(v.join(','));
      const kg=mass(handle)+2*dot(sizes.map(mass),v);
      const total=unit==='kg'?kg:kg/.45359237;
      assert.ok(Math.abs(total-per_hand)<=.000050001);
      if(handles===1)assert.equal(pair,null);
      else assert.ok(Math.abs(2*total-pair)<=.000050001);
    }
  }
  assert.equal(seen.size,counts.reduce((n,c)=>n*(1+Math.floor(c/2)),1));
}

test('spinlock presets have the expected per-hand loads and export every setup in both units',()=>{
  const app=ui('#dumbbells');
  const weights52=Array.from({length:20},(_,i)=>5+2.5*i);
  const presets={
    d2cl:[4,10,14,20],
    'd2cl-alt':[5,10,15,20],
    d8uj:[4,10,19,25],
    d1ib:[4,14,20,30],
    dl2z:weights52,dwp2:weights52,'5zwz':weights52,
    yes4all200:Array.from({length:20},(_,i)=>5+5*i),
    golds40:[3,8,15,20]
  };
  for(const [model,expected] of Object.entries(presets)){
    app.click('dbModel:'+model);
    for(const unit of ['lb','kg']){
      app.click('display:'+unit);
      const report=compareExports(app,['--dumbbell',model,'--unit',unit]);
      assert.equal(report.model,model);
      assert.equal(report.handles,model==='dl2z'?1:2);
      assert.equal(report.unit,unit);
      checkSpinLoads(report);
      const actual=report.settings.map(s=>s.per_hand);
      if(unit==='lb')assert.deepEqual(actual,expected,model);
      else assert.deepEqual(actual,expected.map(lb=>+(lb*.45359237).toFixed(4)),model);
      if(model==='d2cl'&&unit==='lb')assert.deepEqual(report.missing,[6,8,12,16,18]);
      if(expected.length===20)assert.deepEqual(report.missing,[]);
    }
  }
});

test('custom spinlocks count handle and collars once and retain all tied setups',()=>{
  const spin=ui().run('spinReport');
  function compare(unit,handle,spec){
    const report=JSON.parse(JSON.stringify(spin('dwp2',unit,handle,spec)));
    const args=['--dumbbell','dwp2','--unit',unit,'--handle',handle,'--plates',spec,'--json','-'];
    assert.deepEqual(report,JSON.parse(cli(args)));
    checkSpinLoads(report);
    return report;
  }
  const custom=compare('lb','4.25lb','5lb:2,2.5lb:5,1.25lb:4');
  assert.equal(custom.handle,'4.25lb');
  assert.equal(custom.settings.length,11);
  assert.equal(custom.settings[0].per_hand,4.25);
  assert.equal(custom.settings.at(-1).pair,58.5);
  assert.deepEqual(custom.settings.find(s=>s.per_hand===14.25).per_side,
    [[1,0,0],[0,2,0],[0,1,2]]);
  const mixed=compare('kg','2kg','5kg:2,5lb:2,1.25kg:3');
  assert.deepEqual(mixed.sizes,['5kg','5lb','1.25kg']);
  assert.equal(mixed.settings.length,8);
  assert.equal(mixed.settings.at(-1).per_hand,19.0359);
  assert.equal(mixed.missing,null);
  const bare=compare('lb','4.125lb','2.5lb:1,5kg:1');
  assert.deepEqual(bare.settings,[{per_hand:4.125,pair:8.25,per_side:[[0,0]]}]);
  assert.deepEqual(bare.missing,[]);
});

test('the spinlock link opens DWP2 and shows the setup for 37.5 or 45 lb on each handle',async()=>{
  const {click,get,run,listeners}=ui('#spinlock');
  assert.equal(run('tab'),'db');
  click('json');
  const report=JSON.parse(run('result.text'));
  assert.equal(report.model,'dwp2');
  assert.equal(report.unit,'lb');
  assert.deepEqual(report.sizes,['5lb','2.5lb','1.25lb']);
  assert.deepEqual(report.counts,[8,2,2]);
  for(const [load,eachEnd] of [[37.5,[3,0,1]],[45,[4,0,0]]]){
    const index=report.settings.findIndex(s=>s.per_hand===load);
    assert.ok(index>=0);
    assert.deepEqual(report.settings[index].per_side,[eachEnd]);
    click('dbView:per_hand');click('dbPick:'+index);
    assert.ok(get('content').innerHTML.includes('>'+load+' lb</strong>'));
    click('dbView:pair');
    assert.ok(get('content').innerHTML.includes('>'+2*load+' lb</strong>'));
  }
  await listeners.change({target:{id:'spinModel',value:'dl2z'}});
  assert.doesNotMatch(get('content').innerHTML,/data-do="dbView:pair"/);
  assert.match(get('content').innerHTML,/Single dumbbell/);
});

test('spinlock editor exports matching pairs and resets independently of My rack',async()=>{
  const app=ui('#dumbbells'),{click,get,run}=app;
  const rackBefore=run('data.spec');
  const args=['--dumbbell','dwp2'];
  click('dbModel:dwp2');click('dbView:pair');
  get('spinHandle').value='4.5';
  get('spinUnit').value='lb';
  get('spinSpec').value='5lb:4,1.25kg:2';
  click('spinApply');
  const overrides=[...args,'--handle','4.5lb','--plates','5lb:4,1.25kg:2'];
  const result=compareExports(app,overrides);
  assert.equal(result.handle,'4.5lb');
  assert.equal(result.settings.length,6);
  assert.equal(result.settings[0].pair,9);
  checkSpinLoads(result);
  click('display:kg');
  const inKg=compareExports(app,[...overrides,'--unit','kg']);
  assert.equal(inKg.settings[0].pair,4.0823);
  assert.equal(inKg.settings.at(-1).pair,27.226);
  const spec='5lb:2,2.5lb:4,1.25lb:4';
  get('spinHandle').value='2';get('spinUnit').value='kg';
  get('spinSpec').value=spec;
  click('spinApply');
  const tied=compareExports(app,[...args,'--unit','kg','--handle','2kg','--plates',spec]);
  assert.equal(tied.settings.length,11);
  assert.equal(run('result.text').trim().split('\n').length,19); // 18 recipes and the header.
  const index=tied.settings.findIndex(row=>row.per_side.length===3);
  assert.ok(index>=0);
  click('dbPick:'+index);
  assert.match(get('content').innerHTML,/Each end takes 5lb\./);
  await app.listeners.change({target:{id:'spinChoice',value:'2'}});
  assert.match(get('content').innerHTML,/Each end takes 2\.5lb \+ 2 x 1\.25lb\./);
  click('spinReset');click('display:lb');
  const restored=compareExports(app,args);
  assert.equal(restored.handle,'5lb');
  assert.equal(restored.settings.at(-1).pair,105);
  assert.equal(run('data.spec'),rackBefore);
});

test('spinlock validation rejects invalid overrides and selector-only arguments',()=>{
  const spin=ui().run('spinReport');
  for(const handle of ['-2lb','0kg','3oz']){
    assert.throws(()=>spin('dwp2','lb',handle));
    rejectCli('--dumbbell','dwp2','--handle',handle);
  }
  for(const spec of ['5:2,5lb:2','2.5:1.5','2kg:-1']){
    assert.throws(()=>spin('dwp2','lb',null,spec));
    rejectCli('--dumbbell','dwp2','--plates',spec);
  }
  rejectCli('--dumbbell','powerblock','--handle','4lb');
  rejectCli('--dumbbell','nuobell80','--plates','5kg:2');
  rejectCli('--dumbbell','dwp2','--stage','2');
  rejectCli('--dumbbell','dwp2','--bar','5');
});

test('calculator page sizes, filters and print preserve the full export and current page',async()=>{
  const {get,run,click,listeners}=ui();
  const resize=value=>listeners.change({target:{id:'pageSize',value:String(value)}});
  const rows=html=>(html.match(/data-do="load:/g)||[]).length;
  assert.equal(rows(get('rows').innerHTML),12);
  await resize(10);
  assert.equal(rows(get('pageList').outerHTML),10);
  click('listNext');
  assert.match(get('pageList').outerHTML,/11 - 20 of 576/);
  const body=get('pageBody');
  body.childNodes=['original nodes'];
  body.replaceChildren=(...nodes)=>{body.restored=nodes};
  run("window.print=()=>{result=$('pageBody').innerHTML}");
  click('print');
  assert.equal(rows(run('result')),576);
  assert.deepEqual(body.restored,body.childNodes);
  assert.equal(run('activeList.first'),10);
  listeners.input({target:{id:'filter',value:'225,300'}});
  assert.match(get('rows').innerHTML,/1 - 10 of 14/);
  click('listNext');
  assert.equal(rows(get('pageList').outerHTML),4);
  await resize(0);
  assert.equal(rows(get('pageList').outerHTML),14);
  click('csv');
  assert.equal(run('result.text').trim().split('\n').length,577);
  click('view:art');
  assert.equal(rows(get('rows').innerHTML),6);
  await resize(25);
  assert.equal(rows(get('pageList').outerHTML),14);
});

test('All Combos pages keep global row indices and full guides, schedules and history',async()=>{
  const {get,run,click,listeners}=ui('#combos');
  const resize=value=>listeners.change({target:{id:'pageSize',value:String(value)}});
  click('listNext');
  assert.match(get('pageList').outerHTML,/id="weight-25" data-index="25"/);
  const row=get('weight-103'),box={};
  row.dataset.index=103;
  row.querySelector=selector=>selector==='.variants'?box:{focus(){}};
  click('jumpWeight:103');
  assert.equal(row.open,true);
  assert.match(box.innerHTML,/data-do="load:560:0"/);
  assert.match(get('pageList').outerHTML,/101 - 104 of 104/);
  await resize(0);
  assert.equal(get('pageList').outerHTML.match(/class="weight-row"/g).length,104);
  click('rangeView:minimum');click('listNext');
  assert.match(get('pageList').outerHTML,/26 - 50 of 104/);
  assert.match(get('pageList').outerHTML,/170 lb/);
  click('csv');
  assert.equal(run('result.text').trim().split('\n').length,105);
  click('tab:plan');click('scheduleView:sessions');await resize(10);click('listNext');
  assert.match(get('pageList').outerHTML,/11 - 20 of 81/);
  click('scheduleCSV');assert.equal(run('result.text').trim().split('\n').length,82);
  run("for(let i=0;i<30;i++)historyForLift().push({weight:125,sets:3,reps:5,status:'hold',date:plusDay(today(),i-29),note:''})");
  click('tab:log');click('listNext');
  assert.match(get('pageList').outerHTML,/26 - 30 of 30/);
  assert.match(get('pageList').outerHTML,/data-do="edit:4"/);
  assert.doesNotMatch(get('pageList').outerHTML,/data-do="edit:29"/);
  click('logCSV');assert.equal(run('result.text').trim().split('\n').length,31);
});

test('spinlock paging retains the selected load and original selector indices',async()=>{
  const {get,run,click,listeners}=ui('#spinlock');
  click('dbPick:15');
  await listeners.change({target:{id:'pageSize',value:'10'}});
  assert.match(get('pageList').outerHTML,/11 - 20 of 20/);
  assert.match(get('pageList').outerHTML,/data-do="dbPick:15"/);
  click('listPrev');
  assert.match(get('pageList').outerHTML,/1 - 10 of 20/);
  click('json');
  assert.equal(JSON.parse(run('result.text')).settings.length,20);
  click('dbPick:4');click('dbStep:1');
  assert.match(get('content').innerHTML,/>17.5 lb<\/strong>/);
});

test('terminal pages keep tied setups together and exports remain complete',()=>{
  const page=['--page-size','10','--page','2'],args=['--max','--all'];
  const file=join(dir,'paged-combinations.csv');
  const output=cli([...args,...page,'--csv',file]);
  assert.match(output,/Page 2 of 11 \(weights 11-20 of 104\)/);
  assert.equal(output.match(/^\d+ lb:/gm).length,10);
  assert.match(output,/95 lb: .*3 setup/);
  assert.match(output,/10 \+ 3 x 5 per side/);
  assert.doesNotMatch(output,/^(90|145) lb:/m);
  assert.equal(readFileSync(file,'utf8').trim().split('\n').length,577);
  assert.equal(cli([...args,...page,'--json','-']),cli([...args,'--json','-']));
  assert.equal(cli([...args,'--page-size','all']),cli(args));
  assert.match(cli(['--plan','225','300','--page-size','1','--page','2']),/Page 2 of 2 \(goals 2-2 of 2\)/);
  assert.match(cli(['--warmup','225','--page-size','2','--page','2']),/Page 2 of 3 \(steps 3-4 of 6\)/);
  assert.match(cli(['--dumbbell','dwp2',...page]),/Page 2 of 2/);
  assert.match(cli(['--dumbbell','powerblock',...page]),/Page 2 of 3/);
  rejectCli('--max','--page-size','0');
  rejectCli('--max','--page','2');
  rejectCli('--max','--page-size','10','--page','12');
});

function workWithComparisons(...args){
  return JSON.parse(cli(['--work',...args,'--equivalents','--json','-']));
}

test('height estimates agree for all lifts, with measured rise taking priority',()=>{
  const {run,get}=ui('#energy'),estimate=run('estimateRise'),work=run('workReport');
  const reference={bench:15,squat:22,deadlift:21,curl:22,
    press:24,row:14,trap:20,front:22,hip:14,custom:18};
  // Floor pulls start at a 450 mm plate's radius, so only the lockout height scales.
  const floor=225/25.4,scaled=(lift,base,h)=>['deadlift','trap'].includes(lift)?(base+floor)*h/70-floor:base*h/70;
  for(const [lift,base] of Object.entries(reference)){
    assert.equal(estimate(lift),base);
    const rise=+scaled(lift,base,183/2.54).toFixed(4);
    assert.equal(estimate(lift,183/2.54),rise);
    const result=workWithComparisons('82.5','--exercise',lift,'--height-cm','183');
    assert.deepEqual(normalized(result.work),normalized(work(82.5,rise).work),lift);
  }
  assert.deepEqual(normalized(run('limbEstimates(70)')),{arm:23.24,leg:34.37});
  // A shorter lifter keeps the same bar start on the floor, so floor pulls shrink more than proportionally.
  assert.equal(estimate('deadlift',60),+((21+225/25.4)*60/70-225/25.4).toFixed(4));
  assert.ok(estimate('deadlift',60)<21*60/70 && estimate('deadlift',80)>21*80/70);
  for(const [lift,h] of [['deadlift',60],['trap',80],['curl',65],['press',74]])
    assert.equal(workWithComparisons('100','--exercise',lift,'--height-in',String(h)).work.travel_in,estimate(lift,h),lift);
  // Rounding cm to six decimal inches first would change the last digit of the rise.
  get('heightUnit').value='cm';
  get('profileHeight').value='193.6';
  const converted=estimate('bench',run('profileHeight()'));
  assert.equal(converted,16.333);
  assert.equal(workWithComparisons('225','--height-cm','193.6').work.travel_in,converted);
  const measured=workWithComparisons('60','--exercise','row','--height-in','75','--travel','11.25');
  assert.equal(measured.work.travel_in,11.25);
  assert.throws(()=>estimate('unknown',70));
  for(const height of [23,121]){
    assert.throws(()=>estimate('bench',height));
    rejectCli('--work','200','--height-in',String(height));
  }
  rejectCli('--work','225','--height-in','70','--height-cm','177.8');
  rejectCli('--work','225','--exercise','unknown');
});

test('energy comparisons cover only attainable examples and use positive work at each scope',()=>{
  const {run,get,click,listeners}=ui('#energy'),work=run('workReport'),matches=run('workEquivalents');
  // Expected work from mass * gravity * rise, or watts * seconds.
  const g=9.80665,examples=[
    ['lifting a 1,500 kg car 10 m',1500*g*10],
    ['running a 1 kW microwave for a minute',1000*60],
    ['lifting a 1,500 kg car 1 m',1500*g],
    ['running a 1 kW kettle for 5 seconds',1000*5],
    ['lifting a 1,500 kg car 10 cm',1500*g*.1],
    ['running a 10 W light for a minute',10*60],
    ['lifting a 20 kg suitcase 1 m',20*g],
    ['lifting a 5 kg bag 1 m',5*g],
    ['lifting 1 kg 1 m',g],
    ['running a 1 W light for a second',1],
    ['lifting a 5 g coin 10 cm',.005*g*.1]
  ];
  for(const [lb,inches,reps,sets] of [[.25,.01,10,10],[225,18,8,3],[400,24,20,10]]){
    const w=work(lb,inches,reps,sets).work;
    const py=workWithComparisons(String(lb),'--travel',String(inches),'--reps',String(reps),'--sets',String(sets));
    assert.deepEqual(normalized(w),normalized(py.work));
    assert.deepEqual(normalized(matches(w)),normalized(py.equivalents));
    const rep=lb*.45359237*g*(inches*.0254);
    for(const [scope,total] of Object.entries({rep,set:rep*reps,exercise:rep*reps*sets})){
      const expected=examples.filter(([,joules])=>joules<=total)
        .map(([label,joules])=>({label,joules,count:total/joules}));
      assert.deepEqual(normalized(py.equivalents[scope]),normalized(expected),scope);
      assert.ok(py.equivalents[scope].every(item=>item.count>=1));
    }
  }
  const exact=run('energyMatches(600)');
  assert.equal(exact[0].label,'running a 10 W light for a minute');
  assert.equal(exact[0].count,1);
  // A single short rep can fall below every example even though all sets together qualify.
  for(const [id,value] of Object.entries({liftLb:'0.25',riseIn:'0.01',liftReps:'10',liftSets:'10'}))
    listeners.input({target:{id,value}});
  click('matchScope:rep');
  assert.match(get('equivalents').innerHTML,/data-do="matchScope:exercise"/);
  click('matchScope:exercise');
  assert.match(get('equivalents').innerHTML,/lifting a 5 g coin 10 cm/);
  const scopes=Object.values(matches(work(225).work));
  for(const flags of [[],['--equivalents']]){
    const text=cli(['--work','225',...flags]);
    const lines=text.split('\n').filter(line=>/^\s*(Rep|Set|Exercise)\s+/.test(line));
    const expected=scopes.flatMap(items=>flags.length?items:items.slice(0,1));
    assert.equal(lines.length,expected.length);
    lines.forEach((line,i)=>{
      const {count,label}=expected[i];
      assert.ok(line.endsWith(count.toLocaleString('en-US',{minimumFractionDigits:2,maximumFractionDigits:2})+' x '+label));
    });
  }
});

test('bench press exports compare estimated and measured rises with the terminal',()=>{
  const {click,get,listeners,run}=ui('#energy');
  click('display:kg');
  for(const [id,value] of Object.entries({liftLb:'100',compareLb:'60'})) listeners.input({target:{id,value}});
  function profile(rise){
    click('profile');
    const settings={profileHeight:'182.88',heightUnit:'cm',profileBody:'',bodyUnit:'lb',
      profileReps:'6',profileSets:'4',profileRise:rise};
    for(const [id,value] of Object.entries(settings)) get(id).value=value;
    listeners.submit({target:{id:'energyProfile'},preventDefault(){}});
    assert.equal(run('data.profile.heightIn'),72);
  }
  for(const rise of [15.4286,21.5,15.25]){
    const measured=rise!==15.4286;
    profile(measured?String(rise):'');
    assert.equal(run('motion()'),'bench');
    const opts=['100','--unit','kg','--compare','60','--height-in','72','--exercise','bench','--reps','6','--sets','4'];
    if(measured) opts.push('--travel',String(rise));
    const expected=workWithComparisons(...opts);
    click('jsonEquivalents');
    const report=JSON.parse(run('result.text'));
    assert.equal(report.work.travel_in,rise);
    assert.deepEqual(normalized(report),normalized(expected));
    for(const scope of ['rep','set','exercise']){
      click('matchScope:'+scope);
      assert.ok(get('equivalents').innerHTML.includes(expected.equivalents[scope][0].label));
      click('matchStep:-1');
      assert.ok(get('equivalents').innerHTML.includes(expected.equivalents[scope].at(-1).label));
    }
    click('json');
    assert.ok(!('equivalents' in JSON.parse(run('result.text'))));
  }
  profile('');
  assert.equal(run('energyData().work.travel_in'),15.4286);
});

test('one bench press choice across lifts, previews, energy settings and terminal',async()=>{
  const {click,get,run,listeners}=ui();
  const retired=/benchType|flat bench|incline|decline/i;
  for(const tab of ['calc','buy','warmup','plan','log','energy','db']){
    click('tab:'+tab);
    if(tab==='db') await listeners.change({target:{id:'dbMove',value:'bench'}});
    const page=get('head').innerHTML+get('content').innerHTML;
    assert.doesNotMatch(page,retired);
    assert.equal((page.match(/<option value="bench"/g)||[]).length,1);
    assert.equal(run('motionName(motion())'),'Bench press');
    if(['calc','energy','db'].includes(tab)) assert.ok(page.includes(run('benchNote')));
    click('profile');
    assert.doesNotMatch(get('modal').innerHTML,retired);
    assert.match(get('modal').innerHTML,/<h3>Bench press<\/h3>/);
    click('close');
  }
  await listeners.change({target:{id:'dbMove',value:'curl'}});
  assert.ok(!get('content').innerHTML.includes(run('benchNote')));
  assert.doesNotMatch(cli(['--help']),retired);
  for(const lift of ['incline','decline']) rejectCli('--work','125','--exercise',lift);
});

test('old bench profiles keep one shared rise, archived measurements and unrelated settings',()=>{
  const old=ui().run('fresh()');
  old.spec='45:4,10:2';
  Object.assign(old.profile,{bench:'incline',dbMove:'decline',heightIn:72,reps:12,
    rises:{bench:19,incline:21,decline:14,curl:15}});
  const {run,click}=ui('#energy','',old);
  assert.equal(run('canStore'),true);
  assert.equal(run('data.spec'),old.spec);
  assert.equal(run('energyData().work.travel_in'),21);
  assert.equal(run('energyData().work.reps'),12);
  click('tab:db');
  assert.equal(run('motion()'),'bench');
  assert.equal(run('shownWork.travel_in'),21);
  click('backup');
  const copy=JSON.parse(run('result.text'));
  assert.deepEqual(copy.profile.rises,{bench:21,curl:15});
  assert.deepEqual(copy.profile.previousBenchRises,{bench:19,incline:21,decline:14});
  assert.ok(!('bench' in copy.profile));
  delete copy.profile.rises.bench;
  assert.equal(ui('#energy','',copy).run('riseFor("bench")'),15.4286);
  for(const [rises,expected] of [[{bench:17,decline:14},17],[{decline:14},14],[{},15.4286]]){
    old.profile.rises=rises;
    assert.equal(ui('#energy','',old).run('riseFor("bench")'),expected);
  }
  assert.throws(()=>run("checkedProfile({...freshProfile(),rises:{incline:-2}})"));
});

test('dumbbell energy uses the exact per-hand or pair load across display units',async()=>{
  const {click,run,listeners}=ui('#spinlock');
  const index=run('dumbbellData().settings.findIndex(s=>s.per_hand===37.5)');
  click('dbPick:'+index);click('display:kg');
  for(const [view,weight,lift] of [['per_hand','37.5','curl'],['pair','75','press']]){
    click('dbView:'+view);
    await listeners.change({target:{id:'dbMove',value:lift}});
    const report=workWithComparisons(weight,'--exercise',lift);
    assert.equal(run('shownWork.total_lb'),+weight);
    assert.deepEqual(normalized(run('workEquivalents(shownWork)')),normalized(report.equivalents));
  }
});

test('every tab and equipment mode explains the inputs, output and a worked example',()=>{
  const {run,get,click}=ui();
  const guide=()=>get('guideText').innerHTML;
  for(const key of run('Object.keys(menus)')){
    click('tab:'+key);
    for(const heading of ['When to use it','What to enter','What you get','Example'])
      assert.match(guide(),new RegExp('<b>'+heading+'</b> [^<]{18,}'),key+' / '+heading);
    assert.doesNotMatch(guide(),/undefined|NaN/);
  }
  click('tab:buy');
  assert.match(guide(),/45, 135 and 225 lb/);
  click('rangeView:minimum');
  assert.match(guide(),/2.5 lb plates/);
  click('display:kg');
  assert.match(guide(),/1.25 kg plates/);
  click('tab:db');
  click('dbModel:nuobell32');
  assert.match(guide(),/20 kg pair/);
  click('dbKind:spin');
  assert.match(guide(),/both ends/);
});

// These are the supported plate markings, not availability in any user's rack.
const catalogSizes={
  lb:[100,55,45,35,25,15,10,5,2.5,1.25,1,.75,.5,.25],
  kg:[50,25,20,15,10,5,2.5,2,1.5,1.25,1,.5,.25]
};

test('Range Planner finds the minimum kit against exhaustive subset checks in lb and kg',()=>{
  for(const [unit,catalog] of Object.entries(catalogSizes)){
    // Each listed size should be a one-pair purchase for its own load.
    for(const size of catalog){
      const plan=solveRange(0,2*size,2*size,1,unit);
      assert.deepEqual(plan.sizes,[size]);
      assert.deepEqual(plan.counts,[2]);
    }

    // One pair each of 0.25, 0.5, 1 and 1.25 covers every half step to 6.
    // No smaller kit can need a plate above 3. Enumerate every multiset of
    // up to four pairs and try every subset, independently of the solver.
    const sizes=catalog.filter(size=>size<=3),options=[];
    function collect(pairs,first){
      const totals=new Set();
      for(let mask=0;mask<2**pairs.length;mask++){
        let weight=0;
        for(let i=0;i<pairs.length;i++) if(mask & (1<<i)) weight+=2*pairs[i];
        totals.add(weight);
      }
      options.push({pairs,totals});
      if(pairs.length<4) for(let i=first;i<sizes.length;i++) collect([...pairs,sizes[i]],i);
    }
    collect([],0);
    // Stable sort preserves the generation order (heaviest plates first) on ties.
    options.sort((a,b)=>a.pairs.length-b.pairs.length||sum(a.pairs)-sum(b.pairs));
    for(const step of [.5,1,1.5,2.5]) for(let low=0;low<=6;low+=.5) for(let high=low;high<=6;high+=step){
      const targets=Array.from({length:(high-low)/step+1},(_,i)=>low+i*step);
      const winner=options.find(o=>targets.every(w=>o.totals.has(w)));
      const {sizes,counts,steps}=solveRange(0,low,high,step,unit);
      assert.deepEqual(sizes.flatMap((s,i)=>Array(counts[i]/2).fill(s)),winner.pairs);
      assert.equal(steps.length,targets.length);
      steps.forEach(([lb,v],i)=>{
        assert.ok(v.every((n,j)=>Number.isInteger(n)&&n>=0&&2*n<=counts[j]));
        assert.equal(2*dot(sizes,v),targets[i]);
        assert.equal(precise(unit==='lb'?lb:lb*.45359237),targets[i]);
      });
    }
  }
});

test('Range Planner exports and all 37 loads are independent of an empty, small or mixed rack',()=>{
  const reference=compareExports(ui('#range-planner'),['--range','45','225']);
  const {sizes_lb,counts,range}=reference;
  assert.deepEqual(sizes_lb,[45,25,10,5,2.5]);
  assert.deepEqual(counts,[2,2,2,4,2]);
  assert.deepEqual(range.counts,counts);
  assert.equal(range.plate_count,12);
  assert.equal(range.plate_weight,185);
  assert.equal(range.steps.length,37);
  range.steps.forEach(({total,per_side},i)=>{
    assert.equal(total,45+i*5);
    assert.equal(45+2*dot(sizes_lb,per_side),total);
    assert.ok(per_side.every((n,j)=>2*n<=counts[j]));
  });
  assert.deepEqual(range.steps.find(x=>x.total===195).per_side,[1,1,0,1,0]);
  for(const spec of ['45:0','25:4,10:2,5:4,2.5:2','3:2,20kg:2']){
    const page=rackPage(spec);
    page.click('tab:planner');
    assert.equal(page.run('data.spec'),spec);
    assert.match(page.get('content').innerHTML,/37 of 37 verified/);
    assert.doesNotMatch(page.get('content').innerHTML,/Purchase limits|195 lb is unavailable/);
    assert.deepEqual(compareExports(page,['--plates',spec,'--range','45','225']),reference);
  }
});

test('Range Planner matches CLI for fractional steps, custom starts, large totals and converted bars',()=>{
  for(const [bar,barUnit,unit,min,max,step] of [
    [45,'lb','lb',135,225,90],
    [45,'lb','lb',45,45,5],
    [45,'lb','lb',45,50,.5],
    [45,'lb','lb',45,645,200],
    [20,'kg','kg',20,110,2.5],
    [20,'kg','kg',20.5,25,.5],
    [20,'kg','lb',44.0925,49.0925,5],
    [45,'lb','kg',20.4117,25.4117,2.5]
  ]){
    const page=rackPage('10:0',bar,barUnit);
    page.click('tab:planner');
    if(unit==='kg') page.click('display:kg');
    for(const [id,v] of Object.entries({rangeMin:min,rangeMax:max,rangeStep:step})) page.get(id).value=String(v);
    page.run('readPlanner(false)');
    const args=['--unit',unit,'--range',String(min),String(max)];
    if(barUnit!==unit) args.push('--bar',bar+barUnit);
    if(step!==(unit==='kg'?2.5:5)) args.push('--increment',String(step));
    const result=compareExports(page,args);
    assert.equal(result.range.steps.length,(max-min)/step+1);
    if(max===45) assert.deepEqual(result.counts,[]);
    if(max===645){
      assert.deepEqual(result.sizes_lb,[100]);
      assert.deepEqual(result.counts,[6]);
    }
  }
  const paged=cli(['--range','45','225','--page-size','5','--page','8']);
  assert.match(paged,/Verified all 37 targets/);
  assert.match(paged,/225 lb/);
  assert.doesNotMatch(paged,/215 lb/);
});

test('Range Planner rejects impossible half steps, invalid boundaries and uneven ranges',()=>{
  for(const [low,high,step] of [[40,45,5],[55,45,5],[45,226,5],[45,225,0],[45,225,-5],
    [45,45,.00001],[45.25,50.25,5],[45,46,.25],[45,2005,5]]){
    assert.throws(()=>solveRange(45,low,high,step));
    rejectCli('--range',String(low),String(high),'--increment',String(step));
  }
  rejectCli('--increment','5');
  rejectCli('--range','45','225','--plan');
});

test('Range Planner saves a new rack across tabs and can undo or reset it without changing the answer',()=>{
  const original='25:4,10:2,5:4,2.5:2';
  const {run,click}=rackPage(original);
  click('tab:planner');
  assert.equal(ui('#range').run('tab'),'buy');
  const answer=run('JSON.stringify(plannerJSON())');
  click('savePlannerRack');
  const saved=JSON.parse(run('localStorage.getItem(storageKey)'));
  assert.deepEqual(inventory(saved.spec).sizes,[45,25,10,5,2.5]);
  assert.deepEqual(inventory(saved.spec).counts,[2,2,2,4,2]);
  assert.equal(ui('#calculator','',saved).run('groups.at(-1).total_lb'),230);
  for(const tab of ['calc','buy','warmup','energy','plan','log','db','planner']){
    click('tab:'+tab);
    assert.equal(run('data.spec'),saved.spec);
    assert.equal(run('groups.length'),38);
  }
  assert.equal(run('JSON.stringify(plannerJSON())'),answer);
  click('undoPlannerRack');
  assert.equal(run('data.spec'),original);
  click('savePlannerRack');
  click('resetPlannerRack');
  assert.equal(JSON.parse(run('localStorage.getItem(storageKey)')).spec,spec);
  assert.equal(run('groups.length'),104);
  assert.equal(run('groups.at(-1).total_lb'),560);
  assert.equal(run('JSON.stringify(plannerJSON())'),answer);
});

test('Saving a metric purchase replaces unrelated lb plates and preserves the printed kg sizes',()=>{
  const {run,click}=rackPage('3:2,35:4',20,'kg');
  click('display:kg');
  click('tab:planner');
  const answer=JSON.parse(run('JSON.stringify(plannerJSON())'));
  assert.equal(answer.range.unit,'kg');
  assert.ok(answer.sizes.length>0);
  click('savePlannerRack');
  const saved=inventory(run('data.spec'));
  assert.deepEqual(saved.plates.map(p=>p.size+p.unit),answer.sizes);
  assert.ok(saved.plates.every(p=>p.unit==='kg'&&catalogSizes.kg.includes(p.size)));
  assert.deepEqual(saved.counts,answer.range.counts);
  assert.deepEqual(JSON.parse(run('JSON.stringify(plannerJSON())')),answer);
  click('undoPlannerRack');
  assert.equal(run('data.spec'),'3:2,35:4');
});

test('A saved purchase never limits the next range and invalid edits cannot overwrite the rack',()=>{
  const {run,get,click,listeners}=ui('#range-planner');
  const input=(min,max,step)=>{
    for(const [id,v] of Object.entries({rangeMin:min,rangeMax:max,rangeStep:step})) get(id).value=String(v);
    listeners.input({target:get('rangeMax')});
    assert.equal(run('rangeResult'),null);
    assert.throws(()=>click('savePlannerRack'),/Calculate/);
    listeners.submit({preventDefault(){},target:{id:'plannerForm'}});
  };
  input(135,225,90);
  assert.equal(run('rangeResult.plateCount'),4);
  click('savePlannerRack');
  const saved=run('data.spec');
  input(45,225,5);
  assert.equal(run('rangeResult.steps.length'),37);
  assert.equal(run('data.spec'),saved);
  input(45,226,5);
  assert.doesNotMatch(get('content').innerHTML,/Save as Rack/);
  assert.equal(run('data.spec'),saved);
  input(45,45,5);
  click('savePlannerRack');
  assert.equal(run('groups.length'),1);
  assert.equal(run('sum(rack.counts)'),0);
  input(45,315,5);
  assert.equal(run('rangeResult.steps.length'),55);
  assert.equal(run('rangeResult.plateCount'),14);
});

function enterRange({get,run},min,max,step){
  for(const [id,n] of Object.entries({rangeMin:min,rangeMax:max,rangeStep:step})) get(id).value=String(n);
  run('readPlanner(false)');
}
function enterShop({get,run},lb,kg){
  get('shopLb').value=lb;
  get('shopKg').value=kg;
  run('applyShop()');
}

test('Range Planner can exclude 15 lb, recalculate all 32 targets and restore the original catalog',()=>{
  const page=ui('#range-planner');
  const {run,click}=page;
  enterRange(page,45,200,5);
  const original=JSON.parse(run('JSON.stringify(plannerJSON())'));
  assert.ok(original.sizes_lb.includes(15));
  click('shop:lb:15');
  const allowed=catalogSizes.lb.filter(n=>n!==15);
  assert.deepEqual(normalized(run('shopSelection()')),{lb:allowed,kg:[]});
  const plan=compareExports(page,['--range','45','200','--shop-lb',allowed.join(',')]);
  assert.deepEqual(plan.sizes_lb,[25,10,5,2.5]);
  assert.deepEqual(plan.counts,[4,4,2,2]);
  assert.equal(plan.range.plate_count,12);
  assert.equal(plan.range.plate_weight,155);
  assert.equal(plan.range.steps.length,32);
  plan.range.steps.forEach(({total,per_side},i)=>{
    assert.equal(total,45+i*5);
    assert.equal(45+2*dot(plan.sizes_lb,per_side),total);
    assert.ok(per_side.every((n,j)=>2*n<=plan.counts[j]));
  });
  click('shop:lb:15');
  assert.deepEqual(normalized(run('plannerJSON()')),original);
  click('shop:kg:all');
  assert.deepEqual(normalized(run('shopSelection().kg')),catalogSizes.kg);
  click('shop:kg:clear');
  click('shop:lb:clear');
  assert.equal(run('rangeResult'),null);
  click('resetShop');
  assert.deepEqual(normalized(run('plannerJSON()')),original);
  assert.equal(run('data.spec'),spec);
});

test('Custom plate lists accept real fractional sizes, sort and deduplicate, and reject bad entries',()=>{
  assert.deepEqual(parseShop(' 5, 1 , 10, 5.00, .25, 7.5, 1 '),[10,7.5,5,1,.25]);
  assert.deepEqual(parseShop('  '),[]);
  assert.deepEqual(parseShop('500'),[500]);
  const tooMany=Array.from({length:25},(_,i)=>i+1).join(',');
  for(const invalid of ['0','-1','5,,10','10,','5kg','abc','0.1','500.25',tooMany]){
    assert.throws(()=>parseShop(invalid),invalid);
    rejectCli('--range','45','55','--shop-lb',invalid);
  }
  const page=ui('#range-planner');
  enterRange(page,45,75,15);
  enterShop(page,' 7.5, 7.50 ','');
  const result=compareExports(page,['--range','45','75','--increment','15','--shop-lb','7.5,7.50']);
  assert.deepEqual(result.sizes_lb,[7.5]);
  assert.deepEqual(result.counts,[4]);
  assert.deepEqual(result.range.steps.map(x=>x.per_side),[[0],[1],[2]]);
  rejectCli('--shop-lb','5');
  rejectCli('--results-unit','both');
});

test('Restricted shopping detects an impossible intermediate target without using the saved rack',()=>{
  const shop={lb:[1,5,10],kg:[20]};
  assert.throws(()=>solveRange(45,45,225,5,'lb',shop),/50 lb/);
  rejectCli('--range','45','225','--shop-lb','1,5,10','--shop-kg','20');
  assert.throws(()=>solveRange(45,45,55,5,'lb',{lb:[5],kg:[]}));
  assert.throws(()=>solveRange(45,45,55,5,'lb',{lb:[],kg:[]}));
  assert.throws(()=>solveRange(45,133.185,133.185,1,'lb',shop));
  const page=ui('#range-planner');
  enterShop(page,'1,5,10','20');
  assert.equal(page.run('rangeResult'),null);
  assert.match(page.get('content').innerHTML,/50 lb/);
  assert.throws(()=>page.click('savePlannerRack'));
  assert.equal(page.run('data.spec'),spec);
});

test('Mixed shoppers retain native plate markings while results and exports switch units',()=>{
  const page=ui('#range-planner');
  const {click,run}=page;
  enterShop(page,'1,5,10','20');
  enterRange(page,133.1849,153.1849,10);
  const initial=run('JSON.stringify(rangeResult)');
  const answer=JSON.parse(initial);
  assert.deepEqual(answer.sizes,[20,5]);
  assert.deepEqual(answer.units,['kg','lb']);
  assert.deepEqual(answer.counts,[2,4]);
  assert.equal(answer.plateCount,6);
  const args=['--range','133.1849','153.1849','--increment','10','--shop-lb','1,5,10','--shop-kg','20'];
  for(const unit of ['kg','both','lb']){
    click('resultsUnit:'+unit);
    assert.equal(run('JSON.stringify(rangeResult)'),initial);
    assert.equal(run('displayUnit()'),'lb');
    const report=compareExports(page,[...args,'--results-unit',unit]);
    assert.deepEqual(report.sizes,['20kg','5lb']);
    assert.deepEqual(report.counts,[2,4]);
    const {range}=report;
    assert.equal(range.unit,'lb');
    assert.equal(range.steps.length,3);
    assert.ok(run('result.text').startsWith(unit==='both'?'total_lb,total_kg,':'total_'+unit+','));
    if(unit!=='lb'){
      assert.equal(range.results_unit,unit);
      assert.equal(precise(range.plate_weight_lb),precise(40/.45359237+20));
      assert.equal(precise(range.plate_weight_kg),precise(40+20*.45359237));
    }
    range.steps.forEach((step,i)=>{
      const lb=45+40/.45359237+i*10;
      assert.deepEqual(step.per_side,[1,i]);
      assert.equal(precise(step.total),precise(lb));
      if(unit!=='lb'){
        assert.equal(precise(step.total_lb),precise(lb));
        assert.equal(precise(step.total_kg),precise(lb*.45359237));
      }
    });
  }
  click('savePlannerRack');
  const saved=inventory(run('data.spec'));
  assert.deepEqual(saved.plates.map(p=>[p.size,p.unit,p.count]),[[20,'kg',2],[5,'lb',4]]);
  click('undoPlannerRack');
  assert.equal(run('data.spec'),spec);
});

test('Metric targets support same-number lb and kg plates, and half-unit fractional pairs',()=>{
  for(const [bar,low,high,step,size] of [[20,24.5359,34.5359,10,5],[0,.2268,.7268,.5,.25]]){
    const page=rackPage('45:0',bar,'kg');
    page.click('display:kg');
    page.click('tab:planner');
    enterShop(page,String(size),String(size));
    enterRange(page,low,high,step);
    page.click('resultsUnit:both');
    const args=['--bar',bar+'kg','--unit','kg','--range',String(low),String(high),'--increment',String(step),
      '--shop-lb',String(size),'--shop-kg',String(size),'--results-unit','both'];
    const report=compareExports(page,args);
    assert.deepEqual(report.sizes,[size+'kg',size+'lb']);
    assert.deepEqual(report.counts,[2,2]);
    assert.deepEqual(report.range.steps.map(x=>x.per_side),[[0,1],[1,1]]);
    assert.equal(precise(report.range.steps[0].total_kg),precise(bar+2*size*.45359237));
  }
});
