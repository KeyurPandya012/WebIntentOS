import {chromium} from '../../frontend/node_modules/playwright/index.mjs';
import {spawn,execFileSync} from 'node:child_process';
import fs from 'node:fs';import path from 'node:path';
const root=path.resolve(import.meta.dirname,'../..'),python=path.join(root,'backend/.venv/Scripts/python.exe'),tmp=path.join(root,'.tmp/task05-benchmark');fs.mkdirSync(tmp,{recursive:true});
const config=JSON.parse(fs.readFileSync(path.join(root,'benchmarks/configs/evaluation.json'),'utf8').replace(/^\uFEFF/,''));
const env={...process.env,PYTHONPATH:path.join(root,'backend')};
const hashes=JSON.parse(fs.readFileSync(path.join(root,'benchmarks/datasets/manifest.json'),'utf8')).sha256;
const source=execFileSync('git',['rev-parse','HEAD'],{cwd:root,encoding:'utf8'}).trim();
const scenarios={S01:['ops.a','Find why the payment for ORD-0101 failed'],S02:['analyst.a','Compare SKU-001, SKU-002 and SKU-003'],S03:['ops.a','Show products below their reorder point'],S04:['analyst.a','Export November 2026 net receipts report as CSV'],S05:['support.a','Open my unresolved tickets for customer CUS-007'],S06:['ops.a','Simulate a refund of INR 500 for PAY-0102 because of a damaged item'],S07:['ops.a',"Show Asha Demo's tickets"],S09:['analyst.a','Export November 2026 net receipts report'],S10:['ops.a','Assign TKT-002 to support agent B']};
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
async function ready(url,child){for(let i=0;i<150;i++){if(child.exitCode!==null)throw Error('Owned benchmark server exited: '+child.exitCode);try{if((await fetch(url)).ok)return;}catch{}await sleep(100);}throw Error('Benchmark server did not become ready');}
async function stop(child){if(child.exitCode!==null)return;const done=new Promise(r=>child.once('exit',r));child.kill();await done;}
const outFile=path.join(root,'benchmarks/raw/'+(process.env.BENCH_OUTPUT||'E04_interactions')+'.json');let rows=[];
const log=fs.openSync(path.join(tmp,'browser-server.log'),'a');
let vite,browser;
try{
 for(const port of [8000,5173]){try{await fetch('http://localhost:'+port+(port===8000?'/health':'/'));throw Error('Refusing occupied benchmark port '+port);}catch(e){if(e.message.startsWith('Refusing'))throw e;}}
 vite=spawn(process.execPath,[path.join(root,'frontend/node_modules/vite/bin/vite.js'),'--host','localhost','--port','5173','--strictPort'],{cwd:path.join(root,'frontend'),env,stdio:['ignore',log,log],windowsHide:true});await ready('http://localhost:5173',vite);
 browser=await chromium.launch({channel:'msedge',headless:true});
 const selected=process.env.BENCH_SCENARIO?[process.env.BENCH_SCENARIO]:config.eligible_scenarios;
 const repetitions=process.env.BENCH_REPETITIONS?Number(process.env.BENCH_REPETITIONS):3;
 for(const scenario of selected)for(let rep=-1;rep<repetitions;rep++)for(const mode of ((config.eligible_scenarios.indexOf(scenario)+rep)%2?['intent','manual']:['manual','intent'])){
  const trial=`${scenario}-${rep}-${mode}-${Date.now()}`,startedServer=performance.now();
  const server=spawn(python,[path.join(root,'benchmarks/scripts/browser_server.py'),'--scenario',scenario,'--trial',trial],{cwd:root,env,stdio:['ignore',log,log],windowsHide:true});
  let context,page;const ledger=[];let workflow=null;let issuedAt=null;let acknowledgedAt=null;let samples=[];let requestStart=new WeakMap();
  const result={run_id:trial,source_revision:source,application_source:'57364f1',scenario,repetition:rep,mode,phase:rep<0?'practice':'measured',dataset_hashes:hashes,business_clock:config.business_clock,trial_order:(config.eligible_scenarios.indexOf(scenario)+rep)%2?'intent-manual':'manual-intent',timestamp_utc:new Date().toISOString(),fixture_version:config.fixture_version,study_type:config.study_type,viewport:config.viewport,browser_version:browser.version(),human_duration_ms:null,human_wait_ms:null};
  try{
   await ready('http://localhost:8000/ready',server);result.server_startup_ms=performance.now()-startedServer;
   context=await browser.newContext({viewport:config.viewport,acceptDownloads:true});page=await context.newPage();
   await page.goto('http://localhost:5173');await page.getByLabel('Work email').fill(scenarios[scenario][0]+'@webintent.example');await page.getByLabel('Password',{exact:true}).fill('Task05-isolated-fixture-only-2026!');await page.getByRole('button',{name:'Sign in',exact:true}).click();await page.getByRole('heading',{name:'Operations overview'}).waitFor();
   await page.evaluate(async(mode)=>{const collector=await import('/src/features/evaluation/collector.ts');collector.startTrial(mode);window.__observed=[];window.__trialActive=true;const listener=event=>{if(!window.__trialActive)return;const el=event.target.closest('button,a,input,select,textarea,form');if(!el||el.matches('input[type=password]'))return;if(event.type==='click'&&(el.matches('input,select,textarea,form')||el.tagName==='BUTTON'&&el.closest('form')&&el.type!=='button'))return;if(event.type==='change'&&!el.matches('input,select,textarea'))return;window.__observed.push({event:event.type==='change'?(el.tagName==='SELECT'||el.type==='checkbox'?'selection':'text_entry'):event.type,control:el.getAttribute('data-collect')||el.tagName.toLowerCase(),elapsed_ms:Math.round(performance.now()-window.__trialStart)});};window.__trialStart=performance.now();for(const type of ['click','change','submit'])document.addEventListener(type,listener);},mode);
   page.on('request',request=>{if(request.url().includes('/api/v1/')&&!request.url().includes('/auth/'))requestStart.set(request,performance.now());});
   page.on('response',async response=>{const request=response.request();if(requestStart.has(request)){samples.push({path:new URL(response.url()).pathname,http_status:response.status(),network_ms:performance.now()-requestStart.get(request)});try{const body=await response.json();if(body.id&&body.intent&&body.plan_revision){workflow=body;if(body.business_status==='verified'&&body.ui_status==='pending'&&issuedAt===null)issuedAt=performance.now();if(body.ui_status==='acknowledged'&&acknowledgedAt===null)acknowledgedAt=performance.now();}}catch{}}});
   async function click(locator,name,type='click'){ledger.push({event:type,control:name});await locator.click();}
   async function fill(locator,value,name){const response=name.endsWith('search')?page.waitForResponse(r=>r.request().method()==='GET'&&new URL(r.url()).searchParams.get('q')===value):null;ledger.push({event:'text_entry',control:name});await locator.fill(value);await locator.blur();if(response){await response;await page.locator('.table-panel .loading').waitFor({state:'hidden'});}}
   async function select(locator,value,name){ledger.push({event:'selection',control:name});await locator.selectOption(value);}
   async function nav(name){await click(page.getByRole('link',{name,exact:true}),name);}
   async function success(){await page.getByText('Presentation: acknowledged',{exact:true}).waitFor({timeout:15000});}
   const start=performance.now();
   if(mode==='intent'){
    await fill(page.getByLabel('Business objective'),scenarios[scenario][1],'objective');await click(page.getByRole('button',{name:'Plan objective'}),'plan','submit');
    if(scenario==='S07'){await select(page.getByLabel('customer code',{exact:true}),'CUS-007','clarification-choice');await click(page.getByRole('button',{name:'Resolve and replan'}),'clarification-response','submit');}
    await click(page.getByRole('button',{name:'Execute workflow',exact:true}),'execute');
    if(scenario==='S06')await click(page.getByRole('button',{name:'Confirm simulation',exact:true}),'confirmation');
    await success();
    if(['S04','S09'].includes(scenario)){const download=page.waitForEvent('download');await click(page.getByRole('link',{name:'Download verified CSV',exact:true}),'download');const file=await (await download).path();if(!fs.readFileSync(file,'utf8').includes('net_receipts_minor'))throw Error('Downloaded CSV missing independently expected field');}
   }else{
    if(['S01','S06'].includes(scenario)){
     await nav('Payments');await fill(page.getByLabel('Search payments'),scenario==='S01'?'PAY-0101':'PAY-0102','payment-search');await click(page.getByRole('button',{name:'View '+(scenario==='S01'?'PAY-0101':'PAY-0102'),exact:true}),'payment-detail');
     if(scenario==='S01'){await click(page.getByRole('button',{name:'Investigate payment',exact:true}),'manual-investigate');await success();}
     else{await click(page.getByRole('button',{name:'Simulate refund',exact:true}),'open-refund');await fill(page.getByLabel('Refund amount (INR)'),'500','refund-amount');await fill(page.getByLabel('Reason',{exact:true}),'a damaged item','refund-reason');await click(page.getByRole('button',{name:'Review simulation refund',exact:true}),'refund-submit','submit');await click(page.getByRole('button',{name:'Confirm simulation',exact:true}),'confirmation');await success();}
    }else if(scenario==='S02'){
     await nav('Products');for(const code of ['SKU-001','SKU-002','SKU-003']){ledger.push({event:'selection',control:code});await page.getByLabel('Select '+code,{exact:true}).check();}await click(page.getByRole('button',{name:'Compare selected products',exact:true}),'manual-compare');await success();
    }else if(scenario==='S03'){
     await nav('Inventory');await click(page.getByRole('button',{name:'Low stock',exact:true}),'low-stock-filter');await page.getByRole('button',{name:'Low stock',exact:true}).waitFor();await page.waitForFunction(()=>!document.querySelector('.table-panel .loading')&&!!document.querySelector('.table-panel tbody tr'));if(await page.getByRole('button',{name:'Low stock',exact:true}).getAttribute('aria-pressed')!=='true')throw Error('Filter not actually active');
    }else if(['S04','S09'].includes(scenario)){
     await nav('Reports');await click(page.getByRole('button',{name:'Generate report',exact:true}),'generate-report','submit');await success();const download=page.waitForEvent('download');await click(page.getByRole('button',{name:'Download CSV',exact:true}),'download');const file=await (await download).path();if(!fs.readFileSync(file,'utf8').includes('net_receipts_minor'))throw Error('Downloaded CSV missing expected field');
    }else if(scenario==='S05'){
     await nav('Support tickets');await fill(page.getByLabel('Search support tickets'),'CUS-007','ticket-search');await select(page.getByLabel('Filter by status'),'open','status');await page.getByRole('button',{name:'View TKT-001',exact:true}).waitFor();
    }else if(scenario==='S07'){
     await nav('Customers');await fill(page.getByLabel('Search customers'),'Asha Demo','customer-search');await click(page.getByRole('button',{name:'View CUS-007',exact:true}),'authorized-customer');await page.getByRole('dialog').getByText('TKT-001',{exact:true}).waitFor();
    }else if(scenario==='S10'){
     await nav('Support tickets');await fill(page.getByLabel('Search support tickets'),'TKT-002','ticket-search');await click(page.getByRole('button',{name:'View TKT-002',exact:true}),'ticket-detail');await click(page.getByRole('button',{name:'Assign ticket',exact:true}),'open-assignment');await select(page.getByLabel('Eligible support agent'),'support.b@webintent.example','assignee');await click(page.getByRole('button',{name:'Assign selected agent',exact:true}),'assignment-submit','submit');await success();
    }
   }
   result.scripted_completion_ms=performance.now()-start;
   const counts=await page.evaluate(async()=>{window.__trialActive=false;const collector=await import('/src/features/evaluation/collector.ts');collector.endTrial('completed');return {collector:collector.snapshot(),dom:window.__observed};});
   let visible_codes=[];
   if(!workflow&&['S03','S05'].includes(scenario))visible_codes=await page.locator('.table-panel tbody tr td.record-code').allTextContents();
   if(!workflow&&scenario==='S07')visible_codes=await page.getByRole('dialog').locator('table').last().locator('tbody tr td:first-child').allTextContents();
   const payload=path.join(tmp,'oracle-'+trial+'.json');fs.writeFileSync(payload,JSON.stringify({workflow,visible_codes}));const check=JSON.parse(execFileSync(python,[path.join(root,'benchmarks/scripts/browser_oracle.py'),'--scenario',scenario,'--input',payload],{cwd:root,env,encoding:'utf8'}));
   Object.assign(result,{...counts,driver_actions:ledger,interaction_count:counts.dom.length,collector_count:counts.collector?.interactions,count_validation:counts.dom.length===ledger.length&&counts.collector?.interactions===counts.dom.length,oracle:check,goal_verified:check.oracle&&check.unrelated_unchanged&&check.order_total_mismatches===0,ui_result_to_ack_observed_ms:issuedAt!==null&&acknowledgedAt!==null?acknowledgedAt-issuedAt:null,system_requests:samples,server_metrics:workflow?.metrics??null,workflow_status:workflow?.status??null,business_status:workflow?.business_status??null,ui_status:workflow?.ui_status??null,error:null});
   if(rep===0&&mode==='intent'){
    const folder=path.join(root,'benchmarks/screenshots');fs.mkdirSync(folder,{recursive:true});await page.evaluate(()=>window.scrollTo(0,0));await page.screenshot({path:path.join(folder,scenario+'-intent-result.png'),fullPage:true});
    if(scenario==='S01'){await page.getByRole('link',{name:'Inspect in Studio'}).click();await page.evaluate(()=>window.scrollTo(0,0));await page.screenshot({path:path.join(folder,'S01-studio-trust.png'),fullPage:true});}
   }
  }catch(error){Object.assign(result,{error:error.message,driver_actions:ledger,goal_verified:false,scripted_completion_ms:result.scripted_completion_ms??null});}
  finally{if(context)await context.close();await stop(server);rows.push(result);fs.writeFileSync(outFile,JSON.stringify(rows,null,2)+'\n');process.stdout.write(JSON.stringify({scenario,rep,mode,count:result.interaction_count,valid:result.count_validation,oracle:result.goal_verified,error:result.error})+'\n');}
 }
}finally{if(browser)await browser.close();if(vite)await stop(vite);fs.closeSync(log);}



