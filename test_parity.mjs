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
function ui(hash="",search=""){
  const elements=new Map(),listeners={},saved=new Map();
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

test('work, comparison and session energy match the CLI in lb and kg',()=>{
  const work=ui().run('workReport');
  // Normalize cross-realm objects and allow insignificant floating-point differences.
  const plain=obj=>JSON.parse(JSON.stringify(obj,(_,x)=>typeof x==='number'?+x.toPrecision(12):x));
  const compare=(result,...args)=>assert.deepEqual(plain(result),
    plain(JSON.parse(cli(['--work', ...args, '--json','-']))));
  const base=work(225);
  compare(base,'225');
  assert.ok(Math.abs(base.work.joules_per_rep-457.58855756)<1e-7);
  assert.equal(base.work.volume_lb,5400);
  const extended=work(225,18,8,3,125,{minutes:30,body_kg:80,mets:3.5});
  compare(extended,'225','--travel','18','--reps','8','--sets','3','--compare','125',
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
  assert.match(get('workPanel').innerHTML,/457\.59 J/);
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
  for(const flag of ['--work','--travel','--compare','--warmup','--session','--body-kg','--body-lb','--mets','--dark','--report','--unit','--dumbbell','--stage'])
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
  assert.equal(precise(report.work.joules_per_rep),precise(60*9.80665*.0254*18));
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
