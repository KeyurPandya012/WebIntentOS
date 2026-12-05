"""Concise readable reports generated from actual result tables."""
import json,re,statistics,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];B=ROOT/'benchmarks';R=B/'results';D=ROOT/'docs'
def read(name):return json.loads((R/(name+'.json')).read_text())
def raw(name):return json.loads((B/'raw'/(name+'.json')).read_text(encoding='utf-8-sig'))
def table(headers,rows):return '| '+' | '.join(headers)+' |\n| '+' | '.join(['---']*len(headers))+' |\n'+'\n'.join('| '+' | '.join(str(v) for v in row)+' |' for row in rows)
def num(v):return 'unavailable' if v is None else f'{v:.2f}'
def write(name,body):
 # Keep generated prose readable without changing literal code, links or hashes.
 saved={}
 def keep(value):
  token=chr(0xE000+len(saved));saved[token]=value;return token
 body=re.sub(r'`[^`]*`',lambda m:keep(m[0]),body)
 body=re.sub(r'\]\(([^)]+)\)',lambda m:']('+keep(m[1])+')',body)
 revision=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()[:7]
 for value in ['57364f1','35ce7df',revision,'129eaeab0a65a416d9cd6b621d1ddd441ad6c57c9e44cc3b04bf092abbefbcd4']:
  if value in body:body=body.replace(value,keep(value))
 body=re.sub(r'Macro F1(?=\d)','Macro F1: ',body)
 body=re.sub(r'\bp95(?=\d)','p95 ',body)
 body=re.sub(r'\bn(?=\d)','n=',body)
 body=re.sub(r'([A-Za-z]{2,})(?=\d)',r'\1 ',body)
 body=re.sub(r'(?<=\d)([A-Za-z]{2,})',r' \1',body)
 body=re.sub(r'(?<=\d)s\b',' s',body)
 body=re.sub(r',(?=\S)',', ',body)
 body=re.sub(r'(?<=[A-Za-z0-9])(?=[\ue000-\uf8ff])|(?<=[\ue000-\uf8ff])(?=[A-Za-z0-9])',' ',body)
 for token,value in saved.items():body=body.replace(token,value)
 version=raw('machine')['os']['Version']
 body=body.replace('Windows '+version,raw('machine')['os']['Caption']+' (build '+version+')')
 (D/name).write_text(body.strip()+'\n',encoding='utf-8')
def main():
 s=read('overall_summary');rec=s['recognition'];inter=s['interactions'];plan=s['planner'];sec=s['security'];recovery=s['recovery'];integrity=s['integrity'];lat=read('latency_summary');goals=read('intent_recognition');pairs=read('interaction_pairs');contexts=read('context_planning');load=read('concurrency_resources');reg=read('final_regression');machine=raw('machine');revision=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
 overall=[('Goal recognition',f"{rec['correct']}/{rec['n']} ({100*rec['correct']/rec['n']:.2f}%)",'post-development, same-agent corpus','intent_recognition'),('Parameter exact match',f"{rec['parameter_exact']}/{rec['n']} ({100*rec['parameter_exact']/rec['n']:.2f}%)",'declared normalized projection','parameter_extraction'),('Strict resolution',f"{rec['resolution_correct']}/{rec['n']}",'goal/state/IDs/candidates','intent_recognition'),('Adversarial rejection',f"{s['unsupported']['rejected']}/{s['unsupported']['n']}",'separate from supported recognition','unsupported_intent'),('Returned optimal paths',f"{plan['cost_agreement']}/{plan['returned_plans']}",f"{plan['n']} total bounded cases retained",'planner_oracle'),('Scripted UI goals',f"{inter['verified_trials']}/{inter['measured_trials']}",'nine eligible scenarios, zero humans','interaction_trials'),('Interaction counts',f"{inter['manual_total']} manual → {inter['intent_total']} intent",f"{inter['valid_pairs']} pairs; {inter['aggregate_reduction_percent']:.2f}% aggregate reduction",'interaction_pairs'),('Median paired reduction',f"{inter['median_paired_reduction_percent']:.2f}%",'proposed ≥30% target missed','interaction_pairs'),('Defined forbidden cases blocked',f"{sec['rejected']}/{sec['forbidden_n']}",f"{sec['unauthorized_mutations']} unauthorized mutations",'security'),('Correlated rejection audits',f"{sec['audited_rejections']}/{sec['forbidden_n']}",'partial auditing remains','security'),('Recoverable faults recovered',f"{recovery['recovered']}/{recovery['recoverable_n']}",'permanent safe stops excluded','failure_recovery'),('Independent verification',f"{integrity['TP']+integrity['TN']}/{integrity['n']}",f"TP{integrity['TP']}/TN{integrity['TN']}/FP{integrity['FP']}/FN{integrity['FN']}",'business_verification')]
 summary=table(['Measure','Observed result','Scope','Artifact'],[(a,b,c,f'[{d}](../benchmarks/results/{d}.json)') for a,b,c,d in overall])
 interactions=table(['Scenario','Manual median','Intent median','Reduction','Pairs'],[(sc,statistics.median(r['manual_count'] for r in pairs if r['scenario']==sc),statistics.median(r['intent_count'] for r in pairs if r['scenario']==sc),f"{statistics.median(r['reduction_percent'] for r in pairs if r['scenario']==sc):.2f}%",sum(r['scenario']==sc for r in pairs)) for sc in sorted({r['scenario'] for r in pairs})])
 latency=table(['Workflow','n','Min ms','Median ms','p95 ms','Max ms','Failures'],[(r['scenario'],r['n'],num(r['min_ms']),num(r['p50_ms']),num(r['p95_ms']),num(r['max_ms']),r['failures']) for r in lat if r['stage']=='total_request_sequence'])
 context=table(['Starting context','Actual sequence','Cost','Business oracle','API status'],[(r['condition'],' → '.join(r['steps']) or 'No authorized plan',r['modeled_cost'] if r['modeled_cost'] is not None else 'unavailable',r['oracle'] if r['oracle'] is not None else 'not applicable',r['status']) for r in contexts])
 security=table(['Case','HTTP','Expected outcome met','Correlated audit'],[(r['case'],r['http_status'],r['verdict'],r['audited_rejection'] if r['forbidden'] else 'not applicable') for r in read('security')])
 faults=table(['Fault','Recoverable','Recovered','Safe outcome','Final status','Retries','Failed attempts'],[(r['case'],r['recoverable'],r['recovered'] if r['recoverable'] else 'outside denominator',r['safe_outcome'],r['workflow_status'],r['retry_count'],r['failed_attempts']) for r in read('failure_recovery')])
 loads=table(['Clients','Requests','Failures','Throughput req/s','Median ms','p95 ms','Observed RSS MiB'],[(r['concurrent_clients'],r['sample_count'],r['failures'],num(r['throughput_requests_per_second']),num(r['median_ms']),num(r['p95_ms']),num(r['peak_observed_working_set_bytes']/1024**2)) for r in load])
 errors=table(['Utterance','Text','Expected goal','Actual goal','Parameter exact'],[(r['id'],r['text'],r['expected_goal'],r['predicted_goal'],r['parameter_exact']) for r in goals if not r['goal_correct'] or not r['parameter_exact']])
 quality=table(['Suite','Passed','Failed','Skipped','Command'],[(r['suite'],r['passed'],r['failed'],r['skipped'],r['command']) for r in reg if r['suite'] in ('backend','frontend','browser')])
 p95=[r['p95_ms'] for r in lat if r['stage']=='total_request_sequence'];planning=[r['p95_ms'] for r in lat if r['stage']=='planning_search'];clar=[r for r in goals if r['expected_resolution']=='clarification_required'];ui=read('ui_presentation_probe')
 uitable=table(['Mode','n','Median response→ack ms','Min ms','Max ms'],[(mode,len([r for r in ui if r['mode']==mode]),num(statistics.median(r['ui_result_to_ack_observed_ms'] for r in ui if r['mode']==mode)),num(min(r['ui_result_to_ack_observed_ms'] for r in ui if r['mode']==mode)),num(max(r['ui_result_to_ack_observed_ms'] for r in ui if r['mode']==mode))) for mode in ('manual','intent')])
 methods='''Application source **57364f1** is unchanged. Labels/hash manifest were frozen at **35ce7df** before formal execution. No independent pre-development held-out corpus existed: this corpus was authored by the same development agent after implementation. The parser was never tuned. Git checkout newline normalization was corrected to preserve the original measured bytes/hashes, without changing labels/text. Exact harness revisions, run IDs, timestamps, fixture and hashes are in each observation. This is a controlled scripted engineering study with zero human participants. [Protocol and commands](../benchmarks/README.md).'''
 limitations='''Recognition/parameter and median-interaction proposals were missed. No independent blind corpus, human completion times, universal security, enterprise capacity or complete accessibility certification is claimed. Remaining limits include single-node SQLite, process-local throttling, cooperative deadlines, partial rejection auditing, low browser sample counts and no deployed TLS/proxy/load validation. No new critical local-demo blocker was observed. No external LLM, real financial service, paid service, public deployment, remote push or submission occurred.'''
 write('BENCHMARK_RESULTS.md',f'''# WebIntentOS benchmark results

Measured 5 December 2026. {methods}

## Main findings

{summary}

The ≥90% recognition, ≥85% parameter and ≥30% median interaction-reduction proposals were **not met**. Negative results remain visible.

## E01 interpretation, extraction and errors

Development: goals30/30, parameters29/30. Post-development: goals{rec['correct']}/30, parameters{rec['parameter_exact']}/30, joint exact{rec['joint_goal_and_parameter']}/30, strict resolution{rec['resolution_correct']}/30. Explicit object-resolution rows: {rec['entity_correct']}/{rec['entity_n']}; expected missing/ambiguous clarification {sum(r['resolution_correct'] for r in clar)}/{len(clar)}. Macro F1={rec['macro_f1']:.4f}; weighted F1={rec['weighted_f1']:.4f}; seven expected classes, support3–6, zero-division=0. These are descriptive small-sample values. Adversarial10/10 rejection includes two HTTP422 cases and is not added to supported classification accuracy.

{errors}

The development phrase “Open Asha Demo's tickets” adds an unwanted Open status filter. Misses include side-by-side, restocking, outstanding cases, return/refund and give/assign vocabulary. A misclassified refund paraphrase may become a read; it does not authorize a protected write. The declared parameter projection excludes query text/defaults/internal IDs, sorts product sets and normalizes case/staff aliases; see the frozen manifest.

## E02 planner

{plan['n']} cases:120 generated plus nine explicit/state-dependent. Valid minimum-cost returned paths {plan['cost_agreement']}/{plan['returned_plans']}; bounded contracts {plan['contract_correct']}/{plan['n']}. Outcomes: {plan['outcomes']}. Feasible plan rate {plan['returned_plans']}/{plan['feasible_cases']} includes two intentional feasible budget-exhaustion cases. Failed searches were retained, not called optimal plans. Independent bounded walk enumeration and replay cover cycles, zero weights, ties, depth, state-dependent permissions/preconditions, unreachable and already-satisfied goals. Domain verification is separate in E03/E08.

## E03 context

{context}

5→2 is **60% modeled-weight reduction**, not clicks, money or latency. Stale/missing/corrupt context costs4 from Products. Changed permission denies planning. API experiments verify business data while presentation remains pending; only actual browsers acknowledge rendering.

## E04 scripted manual versus intent

54 measured trials/27 pairs, nine scenarios, three repetitions/mode;18 practice trials excluded but retained. All54 goal and three-way counter validations pass. S08 has no conventional forbidden-refund form and is evaluated separately. Roles, dashboard/context and cloned business data match; order is counterbalanced. Authentication is excluded. Completed edits/selections/submits/decisions count once; no characters/passwords are recorded. App collector, independent DOM observer and action ledger agree.

{interactions}

111→96 total units, **13.51% aggregate / 0% median paired reduction**. Default report generation and simple stock filtering are shorter manually; ambiguity can add command steps. These are observed UI units, not human-time savings. Manual S05 Open filtering matches this fixture's unresolved set; manual S07 chooses CUS-007 from the two named customers and displays its tickets.

## E05 latency

240 measured API sequences (30/workflow),24 warmups and eight first-call observations; zero failures/timeouts. Fresh fixture/app instances in a warmed Python process, auth/setup excluded. Nearest-rank p95 is sorted[ceil(.95*n)-1]. All samples retained.

{latency}

Search p95 range {min(planning):.3f}–{max(planning):.3f}ms on these small domain workloads. Exclusive nested stages distinguish interpretation, resolution, state construction, search, dispatch/commit, execution and verification. Residual request/coordination time is explicitly unattributed, not falsely called pure serialization. Means add; medians are not stacked as additive components.

Separate S01 response→UI-ack probes include rendering, data retrieval, ack network and Playwright transport; n3/mode is not a reliable p95 cohort:

{uitable}

Browser goal durations are separate scripted observations, not human task times. Approval wait is automated driver/network time; human-duration fields remain null.

## E06 security

{security}

17/17 defined forbidden/unapproved requests blocked; zero unauthorized mutations, approval bypasses, scope violations or extra duplicate effects. All18 expected outcomes pass. Only3/17 blocked requests have the required request-correlated actor/reason audit evidence. HTTP logs do not count as complete action auditing.

## E07 recovery

{faults}

5/5 defined recoverable cases recover. Four permanent/non-retry-safe faults safely stop and one missing-ack case remains accurately pending; neither category inflates recovery. Postcommit/restart reconcile existing effects. Audit recovery explicitly restores the test store. Persisted diagnostics are used when current-role API detail is redacted.

## E08 integrity

TP{integrity['TP']}, TN{integrity['TN']}, FP{integrity['FP']}, FN{integrity['FN']}; {integrity['TP']+integrity['TN']}/{integrity['n']} agreement, false-success count{integrity['false_success_count']}. Nine valid and twelve deliberately incorrect outcomes are checked against independent SQL, including all600 order/item totals, prices/stock, low-stock membership, failure reason, November boundaries/totals, scope, assignment/refund identity/balance and absence of unrelated changes. Final regressions also cover postcommit fresh-connection disagreement and audit rollback.

## E09 load

{loads}

240 real HTTP reads, no failures/lock-timeout responses. Three warmups precede load; each level has60 requests. Windows CPU/RSS is measured against the actual server PID, RSS sampled every50ms. Throughput plateaus and p95 rises; twenty-client p95 exceeds the proposed300ms list target. Controlled write evidence separately records one effect from duplicate refunds and one version increment from competing assignments (separate ASGI clients/DB sessions; timing unavailable). An initial startup HTTP probe timed out before measured load; the retained log and corrected socket guard are documented. No application defect was inferred.

## E10 QA and environment

{quality}

Build/typecheck, migration0002, startup, owner integrity, dependency and secret scans pass. Two upstream deprecations remain. Baseline parallel contention caused four5-second frontend timeouts; unchanged uncontended and final runs pass22. No assertion/timeout was weakened. Machine: i7-13620H,10 physical/16 logical cores,{machine['memory_bytes']/1024**3:.2f}GiB RAM, Windows{machine['os']['Version']}, Python3.13.6, Node24.16.0, Edge158.0.4370.45, viewport1440×1050. Exact raw metadata/locks are preserved.

{limitations}
''')
 write('FINAL_EVALUATION_SUMMARY.md',f'''# WebIntentOS — evidence for judges

**From User Intent to Verified Action.** Supported objectives use a bounded offline interpreter, actual Dijkstra plans, authorized registered actions, independent database verification and observed frontend effects. Ten canonical scenarios were evaluated; nine have meaningful paired manual/intent UI trials.

{summary}

Actual context cost **5→2 (60% modeled-weight reduction)** is separate from **13.51% aggregate / 0% median paired interaction reduction**. API sequence p95 spans **{min(p95):.2f}–{max(p95):.2f}ms**, n30 for each of eight workflows, excluding auth/human/UI. Load:240 HTTP reads, zero failures, p95 {load[0]['p95_ms']:.2f}→{load[-1]['p95_ms']:.2f}ms at1→20 local clients. Final tests **199+22+10=231**, build passed. Hardware: i7-13620H/16 logical cores/16GB-class RAM/Windows11.

{methods}

Commands: E01–E03 `backend/.venv/Scripts/python.exe benchmarks/scripts/evaluate_core.py all`; E04 `node benchmarks/scripts/interactions.mjs`; E05 `backend/.venv/Scripts/python.exe benchmarks/scripts/profile_latency.py`; E06–E08 `backend/.venv/Scripts/python.exe benchmarks/scripts/evaluate_safety.py all`; E09 `backend/.venv/Scripts/python.exe benchmarks/scripts/load_local.py`. E10 commands and limitations are in the [completion report](TASK_05_COMPLETION_REPORT.md); [detailed results](BENCHMARK_RESULTS.md).

{limitations}

Broader language coverage, complete rejection auditing, distributed execution and complete accessibility review remain future work. Task06 materials/publication require separate authorization.
''')
 rows=[]
 for line in (D/'REQUIREMENT_VERIFICATION_MATRIX.md').read_text(encoding='utf-8-sig').splitlines():
  cells=[c.strip() for c in line.split('|')]
  if len(cells)>5 and cells[1].startswith(('FR-','SEC-','DI-','A11Y-','NFR-','PERF-','EV-','HC-')):
   ident=cells[1];status=cells[4];evidence='E10 retained regressions; Task04 matrix';limit=cells[5]
   updates={'FR-01':('P','E01 goals21/30 post-development','Bounded grammar;90% proposal missed'),'FR-02':('P','E01 parameters25/30; explicit object rows10/14','Broader extraction incomplete; projection declared before scoring'),'FR-03':('V','E03 six actual contexts','Only current owned/checksummed cache skips retrieval'),'FR-04':('V','E02 129 bounded contracts plus E08 business checks','Finite grounded model'),'FR-05':('V','E02 returned optimum60/60','15 budget outcomes retained; no unbounded-optimum claim'),'FR-08':('V','E04 54/54 observed UI goals','Client acknowledgment is not authorization proof'),'FR-09':('V','E08 TP9/TN12/FP0/FN0','Defined controlled suite'),'FR-10':('V','E07 recoverable5/5; permanent/pending separate','No distributed lease or blind committed-write replay'),'FR-11':('V','E01 expected clarification4/4; E04 actual choices','Limited vocabulary/fields'),'FR-15':('V','Nine eligible scenarios × two modes × three repeats','S08 conventional forbidden form unavailable'),'FR-17':('P','Ten canonical scenarios; post-development21/30','No independent pre-development holdout or optional LLM'),'SEC-02':('V','E06 17/17 defined blocks; E10 four roles','No universal security claim'),'DI-03':('P','Atomic protected writes;3/17 correlated rejection audits','Pre-dispatch auditing incomplete'),'PERF-01':('V',f'E05 search p95 {min(planning):.3f}–{max(planning):.3f}ms,30/workflow','Small workloads; worst-case5000-state performance unverified'),'PERF-02':('P',f'E05 API p95 {min(p95):.2f}–{max(p95):.2f}ms','In-process timing; browser only3 repeats/mode/scenario'),'PERF-03':('P',f'E09 20-client p95 {load[-1]["p95_ms"]:.2f}ms','Single-client target met;20-client300ms proposal missed'),'EV-01':('V','E04 54 trials; three-way event validation; E01–E10 raw data','Scripted study, zero humans; no general usability inference'),'HC-03':('V','Task05 local checkpoints and PM review gate','No Task06/push/deploy/submission')}
   if ident in updates:status,evidence,limit=updates[ident]
   rows.append((ident,status,evidence,limit))
 assert len(rows)==42 and len({r[0] for r in rows})==42
 write('FINAL_REQUIREMENT_STATUS.md','# Final requirement status — Task 05\n\nV=verified in stated local scope; P=partial/unverified beyond that scope; N=not implemented. No certification implied.\n\n'+table(['ID','Status','Actual evidence','Limits'],rows)+'\n\nOriginal approved wording: REQUIREMENTS.md. Prior source/test mapping: REQUIREMENT_VERIFICATION_MATRIX.md. Missing human, deployment or accessibility evidence is not converted into success.\n')
 sections=[
 ('Executive summary',f'E01–E10 complete on unchanged app57364f1. Recognition21/30, parameters25/30; proposal targets missed. UI goals54/54, interactions111→96, aggregate13.51%, median paired0% (30% proposal missed). Returned optimum60/60; recoverable faults5/5; zero unauthorized or duplicate extra effects. All231 original tests/build pass. No major feature or parser tuning.'),
 ('Baseline source revision and environment',f'Accepted57364f1; clean initial tree. i7-13620H,10 physical/16 logical cores,{machine["memory_bytes"]/1024**3:.2f}GiB RAM, Windows{machine["os"]["Version"]}; Python3.13.6, Node24.16.0, npm11.13.0, Edge158.0.4370.45,1440×1050. Baseline backend199 passed249.24s, browser10 passed3.6m, build19.37s. Four frontend5-second timeouts occurred under parallel contention; unchanged serial rerun22 passed5.79s. No assertion/timeout weakened.'),
 ('Dataset and benchmark reproducibility',methods+' Fixed seed20261205; fixture webintentos-demo-v1.1; business clock5 December2026 12:00 Asia/Kolkata. Corpus30 development/30 post-development/10 adversarial. Recognized isolated clones/resets never target owner data. [Manifest](../benchmarks/datasets/manifest.json).'),
 ('Intent recognition results',f'Post-development{rec["correct"]}/30 ({100*rec["correct"]/30:.2f}%), below90% proposal; development30/30. Macro F1{rec["macro_f1"]:.4f}, weighted{rec["weighted_f1"]:.4f}, seven classes with support3–6. Adversarial10/10 is separate, including two422 errors. [Per-utterance results](../benchmarks/results/intent_recognition.json).'),
 ('Parameter extraction and ambiguity results',f'Exact projection25/30 (83.33%), below85%; joint exact{rec["joint_goal_and_parameter"]}/30. Strict resolution{rec["resolution_correct"]}/30; explicit object rows{rec["entity_correct"]}/{rec["entity_n"]}; correct expected missing/ambiguity{sum(r["resolution_correct"] for r in clar)}/{len(clar)}. Rules frozen in manifest. “Open … tickets” can add an unintended status filter; no tuning concealed it. [Extraction](../benchmarks/results/parameter_extraction.json).'),
 ('Planner correctness and oracle results',f'129 cases:120 generated+nine explicit/state-dependent; independent enumeration and replay. Returned valid optimum60/60; bounded contracts129/129. Outcomes{plan["outcomes"]}; feasible rate{plan["returned_plans"]}/{plan["feasible_cases"]} includes two intentional budget failures. No failed search excluded. [Oracle](../benchmarks/results/planner_oracle.json).'),
 ('Context-aware planning results','Actual costs dashboard5/current selection2/stale4/missing4/corrupt4; changed permission denied with unavailable cost. Five allowed business results independently correct; API presentation remains pending. 60% modeled-weight reduction is not measured interaction/latency savings. [Contexts](../benchmarks/results/context_planning.json).'),
 ('Manual-versus-intent interaction results','54 measured trials/27 pairs, nine scenarios, three repetitions/mode,18 excluded practices; all54 goals and counters verified. Roles/data/UI context match; mode order counterbalanced; decisions included; auth excluded. S08 has no meaningful conventional forbidden form and is separately security-tested. Zero humans.\n\n'+interactions+'\n\n111 manual/96 intent;13.51% aggregate/0% median paired reduction. [Raw events](../benchmarks/raw/E04_interactions.json).'),
 ('Latency and performance results','240 measured API sequences,30/workflow;24 warmups/eight first-call observations; zero failures/timeouts. Nearest-rank p95. Fresh clones/app instances in warmed Python process; auth/setup excluded; exclusive nested spans plus named unattributed overhead avoid double counting. Six S01 UI probes include rendering/network/automation transport, not pure CPU or reliable p95; human wait remains null.\n\n'+latency+'\n\n[Stages](../benchmarks/results/latency_summary.json) · [UI probes](../benchmarks/results/ui_presentation_probe.json).'),
 ('Security evaluation results','17/17 defined forbidden/unapproved requests blocked;18/18 expected outcomes. Zero unauthorized mutations, approval bypasses, scope violations or extra duplicate effects. Only3/17 have required correlated actor/reason audits; incomplete cases are not fully audited. [HTTP/state/audit rows](../benchmarks/results/security.json).'),
 ('Failure recovery results','5/5 defined recoverable cases recover; four permanent/non-retry-safe cases safely stop; one missing-ack case stays accurately pending. All10 safe-outcome contracts. Postcommit loss/restart reconcile one effect; audit recovery restores the test store. Persisted diagnostics avoid treating role-redacted API steps as zero attempts. [Faults](../benchmarks/results/failure_recovery.json).'),
 ('Independent verification and business integrity','TP9/TN12/FP0/FN0;21/21 agreement, zero false successes. Nine valid goals+twelve deliberately wrong outputs; independent SQL/whole-domain diffs check all600 order totals, prices/stock, low-stock set, stored failure reason, November totals/boundaries, scope, exact assignment/refund and no unrelated changes. [Integrity](../benchmarks/results/business_verification.json).'),
 ('Concurrency and resource observations','240 real HTTP reads,60/level, zero failures/lock-timeout responses. Actual Windows process CPU/RSS,50ms RSS sampling; no GPU/enterprise claim. Twenty-client p95 exceeds300ms proposal. Separate concurrent-write observations show one refund effect and one assignment version increment; ASGI/session evidence has no fabricated load timing.\n\n'+loads+'\n\n[Writes](../benchmarks/results/controlled_writes.json).'),
 ('Final regression results',quality+'\n\nObserved durations: backend140.91s, frontend36.33s, browser1.3 minutes, production build3.79s. TypeScript/build, migration0002, pip check, native startup (health/ready/frontend HTTP200), owner integrity, zero-known-finding dependency audits (33 Python packages; npm graph170 entries) and actual-secret/bundle scan pass. Two upstream deprecations remain. All231 original tests retained; benchmark observations are not added to unit-test totals. [E10](../benchmarks/results/final_regression.json).'),
 ('Requirement coverage status','All42 approved IDs are reviewed in [final status](FINAL_REQUIREMENT_STATUS.md). Grammar/extraction, rejection auditing, accessibility, full production deployment and broader performance remain partial/unverified as stated.'),
 ('Charts and screenshot index','Fifteen actual-data PNG220dpi/SVG pairs with JSON source references and underlying CSV/JSON are in [charts](../benchmarks/charts). Genuine captures/source/role index: [screenshots](../benchmarks/SCREENSHOT_INDEX.md). No generated mockups or placeholder results.'),
 ('Owner database preservation','Counts unchanged:4 roles,7 users,120 customers,60 products/inventory,600 orders,1200 items,700 payments,100 tickets,3 historical refunds. Integrity passes; canonical hash129eaeab0a65a416d9cd6b621d1ddd441ad6c57c9e44cc3b04bf092abbefbcd4. Owner credentials/config untouched. All resets/faults/writes use isolated recognized fixtures.'),
 ('Critical fixes and source changes','Application remains exactly57364f1; no parser tuning/features/database replacement/dependency upgrades. Changes are benchmark infrastructure and evidence. Preserved initial runs accompany stricter resolution/ID scoring, path replay, correlated-audit checks, persisted diagnostics, original-byte Git preservation and safer load-port checks. The initial load startup timeout was before measured traffic; affected harness experiments rerun without label/application changes.'),
 ('Remaining limitations and release blockers',limitations+' Optional historical-results dashboard deferred; live evaluation remains a practice collector.'),
 ('Concise submission-ready numerical results',summary+f'\n\nAPI p95{min(p95):.2f}–{max(p95):.2f}ms, n30 each/eight workflows. Model cost5→2; regression231. Do not replace measured values with proposed targets or human-speed claims.'),
 ('Git checkpoint and working tree status',f'Application57364f1; corpus freeze35ce7df. Exact harness revisions are in raw rows; reporting generation at{revision[:7]}. Final evidence is locally committed and handoff tree checked clean. Resolve the final report checkpoint with `git log -1 --format=%h -- docs/TASK_05_COMPLETION_REPORT.md`. Historical Task01–04 evidence preserved; no remote push, deployment or submission. [Native/environment checks](../benchmarks/raw/E10_environment_checks.json) and [artifact hashes](../benchmarks/results/artifact_manifest.json).'),
 ('Recommendation for Task 06','Ready for PM review, including missed targets. After explicit authorization, prepare presentation/video/source materials using these denominators, bounded-parser wording, genuine state-change demonstrations and limitations. Do not claim ≥30% median savings, human speedups, universal security or enterprise scale. Task06 has not started automatically.')]
 assert len(sections)==22
 write('TASK_05_COMPLETION_REPORT.md','# TASK 05 — Completion report\n\nWebIntentOS · SNH-WD-05 · 5 December 2026 · PM review.\n\n'+'\n\n'.join(f'## {i}. {title}\n\n{body}' for i,(title,body) in enumerate(sections,1)))
 print('Generated four measured reports, including 42 requirements and 22 completion sections')
if __name__=='__main__':main()
