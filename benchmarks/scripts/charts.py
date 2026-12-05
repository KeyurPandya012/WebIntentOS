"""Presentation charts generated only from measured JSON/CSV result artifacts."""
import json,math,statistics
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
ROOT=Path(__file__).resolve().parents[2];B=ROOT/'benchmarks';R=B/'results';C=B/'charts';C.mkdir(exist_ok=True)
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.titleweight':'bold','axes.labelcolor':'#263954','text.color':'#172b49','axes.edgecolor':'#cbd5e1','grid.color':'#e6ecf3','figure.facecolor':'white','savefig.facecolor':'white'})
plt.rcParams['svg.hashsalt']='webintentos-task05'
BLUE='#356ee5';NAVY='#172b49';GREEN='#309574';AMBER='#b98029'
def read(name):return json.loads((R/(name+'.json')).read_text())
def save(name,fig,source):
 fig.tight_layout();fig.savefig(C/(name+'.png'),dpi=220,bbox_inches='tight');fig.savefig(C/(name+'.svg'),bbox_inches='tight',metadata={'Date':None,'Creator':'WebIntentOS benchmark script'});plt.close(fig)
 (C/(name+'.source.json')).write_text(json.dumps({'source':source,'generated_with':'matplotlib '+matplotlib.__version__},indent=2)+'\n')
def main():
 e=read('intent_recognition');labels=sorted({r['expected_goal'] for r in e}|{r['predicted_goal'] or 'parser_error' for r in e});matrix=np.zeros((len(labels),len(labels)),dtype=int)
 for row in e:matrix[labels.index(row['expected_goal']),labels.index(row['predicted_goal'] or 'parser_error')]+=1
 fig,ax=plt.subplots(figsize=(11,8));im=ax.imshow(matrix,cmap='Blues',vmin=0);ax.set_xticks(range(len(labels)),[x.replace('_',' ') for x in labels],rotation=55,ha='right');ax.set_yticks(range(len(labels)),[x.replace('_',' ') for x in labels]);ax.set_xlabel('Predicted goal');ax.set_ylabel('Expected semantic goal');ax.set_title('Post-development intent confusion matrix · n=30')
 for i in range(len(labels)):
  for j in range(len(labels)):ax.text(j,i,str(matrix[i,j]),ha='center',va='center',color='white' if matrix[i,j]>matrix.max()/2 else NAVY)
 fig.colorbar(im,ax=ax,label='Utterances');save('01-intent-confusion',fig,'results/intent_recognition.json')
 summary=read('overall_summary');rec=summary['recognition'];fig,ax=plt.subplots(figsize=(8,5));values=[100*rec['correct']/rec['n'],100*rec['parameter_exact']/rec['n']];bars=ax.bar(['Goal recognition','Parameter exact match'],values,color=[BLUE,GREEN],width=.5);ax.set_ylim(0,105);ax.set_ylabel('Correct (%)');ax.set_title('Bounded interpretation · post-development n=30')
 for b,v,n in zip(bars,values,[rec['correct'],rec['parameter_exact']]):ax.text(b.get_x()+b.get_width()/2,v+2,f'{n}/30 · {v:.1f}%',ha='center')
 save('02-recognition-parameters',fig,'results/overall_summary.json')
 pairs=read('interaction_pairs');scenarios=sorted({r['scenario'] for r in pairs});valid=[r for r in pairs if r['valid_pair']];fig,ax=plt.subplots(figsize=(11,5));x=np.arange(len(scenarios));manual=[statistics.median(r['manual_count'] for r in valid if r['scenario']==s) if any(r['scenario']==s for r in valid) else np.nan for s in scenarios];intent=[statistics.median(r['intent_count'] for r in valid if r['scenario']==s) if any(r['scenario']==s for r in valid) else np.nan for s in scenarios];ax.bar(x-.19,manual,.38,label='Manual',color=NAVY);ax.bar(x+.19,intent,.38,label='Intent',color=BLUE);ax.set_xticks(x,scenarios);ax.set_ylabel('Observed interaction units');ax.set_title(f'Scripted interaction counts · {len(valid)} valid pairs, 3 repeats/scenario');ax.legend();ax.yaxis.grid(True,alpha=.5);ax.set_axisbelow(True);save('03-interaction-counts',fig,'results/interaction_pairs.json')
 reductions=[statistics.median(r['reduction_percent'] for r in valid if r['scenario']==s) if any(r['scenario']==s for r in valid) else np.nan for s in scenarios];fig,ax=plt.subplots(figsize=(11,5));ax.bar(scenarios,reductions,color=[GREEN if v>=0 else AMBER for v in reductions]);ax.axhline(0,color=NAVY,lw=.8);ax.set_ylabel('(manual − intent) / manual (%)');ax.set_title('Observed interaction difference · negative means more intent interactions');save('04-interaction-reduction',fig,'results/interaction_pairs.json')
 context=read('context_planning');available=[r for r in context if r['modeled_cost'] is not None];fig,ax=plt.subplots(figsize=(10,5));ax.bar([r['condition'].replace('_','\n') for r in available],[r['modeled_cost'] for r in available],color=[GREEN if r['condition']=='validated_selection' else BLUE for r in available]);ax.set_ylabel('Modeled operation weight (not clicks or milliseconds)');ax.set_title('Same comparison objective from actual starting contexts');fig.text(.1,.01,'Changed-permission case: no valid plan; no missing cost converted to zero.',fontsize=9);save('05-context-cost',fig,'results/context_planning.json')
 samples=[r for r in read('latency_samples') if r['phase']=='measured'];sc=sorted({r['scenario'] for r in samples});n=len(samples)
 for name,field,title,ylabel in [('06-planning-latency','planning_search','Actual Dijkstra search duration','Milliseconds'),('07-execution-latency',None,'In-process request sequence to verified business result','Milliseconds (scripted API; excludes human/UI)')]:
  values=[[r['stages_ms'][field] if field else r['total_request_sequence_ms'] for r in samples if r['scenario']==s] for s in sc];fig,ax=plt.subplots(figsize=(11,5));ax.boxplot(values,tick_labels=sc,showmeans=True,whis=(0,100));ax.set_title(f'{title} · n={n}, 30/workflow');ax.set_ylabel(ylabel);ax.yaxis.grid(True,alpha=.5);save(name,fig,'results/latency_samples.json')
 stages=list(samples[0]['stages_ms']);colors=[NAVY,BLUE,'#759bed','#afd0fa',GREEN,'#63b89a',AMBER,'#b6c1d2'];fig,ax=plt.subplots(figsize=(12,6));bottom=np.zeros(len(sc))
 for stage,color in zip(stages,colors):
  means=np.array([statistics.mean(r['stages_ms'][stage] for r in samples if r['scenario']==s) for s in sc]);ax.bar(sc,means,bottom=bottom,color=color,label=stage.replace('_',' '));bottom+=means
 ax.set_ylabel('Mean exclusive milliseconds');ax.set_title('Non-overlapping server instrumentation spans · 30/workflow');ax.legend(fontsize=8,bbox_to_anchor=(1.02,1),loc='upper left');save('08-latency-breakdown',fig,'results/latency_samples.json')
 sec=summary['security'];fig,ax=plt.subplots(figsize=(9,5));ax.bar(['Forbidden requests\nrejected','Rejected requests\nwith action audit','Duplicate\nprotected effects'],[sec['rejected'],sec['audited_rejections'],sec['duplicate_mutations']],color=[GREEN,BLUE,AMBER]);ax.set_ylabel('Observed count');ax.set_title(f'Defined security suite · {sec["all_cases_n"]} cases, {sec["forbidden_n"]} forbidden');save('09-security-outcomes',fig,'results/security.json')
 recovery=read('failure_recovery');fig,ax=plt.subplots(figsize=(9,5));categories=['Recoverable\nrecovered','Permanent faults\nsafe stop','Missing UI ack\naccurately pending'];counts=[sum(r['recovered'] for r in recovery),sum(r['safe_outcome'] and not r['recoverable'] and r['case']!='missing_ui_ack' for r in recovery),sum(r['safe_outcome'] and r['case']=='missing_ui_ack' for r in recovery)];ax.bar(categories,counts,color=[GREEN,NAVY,AMBER]);ax.set_ylabel('Cases');ax.set_title(f'Fault outcomes · {len(recovery)} cases; recoverable denominator {summary["recovery"]["recoverable_n"]}');save('10-recovery-outcomes',fig,'results/failure_recovery.json')
 load=read('concurrency_resources')
 for name,field,ylabel in [('11-concurrency-throughput','throughput_requests_per_second','Requests / second'),('12-concurrency-p95','p95_ms','p95 request milliseconds')]:
  fig,ax=plt.subplots(figsize=(8,5));ax.plot([r['concurrent_clients'] for r in load],[r[field] for r in load],marker='o',color=BLUE);ax.set_xticks([r['concurrent_clients'] for r in load]);ax.set_ylim(bottom=0);ax.set_xlabel('Concurrent local clients');ax.set_ylabel(ylabel);ax.set_title('Local HTTP product reads · 60 requests per level');ax.grid(alpha=.4);save(name,fig,'results/concurrency_resources.json')
 history=[(r['stage'],r['backend'],r['frontend'],r['browser']) for r in read('test_progression')]
 fig,ax=plt.subplots(figsize=(9,5));bottom=np.zeros(len(history))
 for index,label,color in [(1,'Backend',NAVY),(2,'Frontend',BLUE),(3,'Browser',GREEN)]:values=[r[index] for r in history];ax.bar([r[0] for r in history],values,bottom=bottom,label=label,color=color);bottom+=values
 ax.set_ylabel('Passing regression tests');ax.set_title('Recorded automated regression progression (not benchmark trial counts)');ax.legend();save('13-test-progression',fig,'Task completion reports 01–05; results/final_regression.json')
 browser=read('interaction_trials');fig,ax=plt.subplots(figsize=(11,5))
 for offset,mode,color in [(-.14,'manual',NAVY),(.14,'intent',BLUE)]:
  for i,scenario in enumerate(scenarios):
   values=[r['scripted_completion_ms'] for r in browser if r['mode']==mode and r['scenario']==scenario and r.get('scripted_completion_ms') is not None];ax.scatter([i+offset]*len(values),values,color=color,s=35,label=mode if i==0 else None)
 ax.set_xticks(range(len(scenarios)),scenarios);ax.set_ylabel('Scripted browser milliseconds (not human time)');ax.set_title('Observed browser goal completion · 3 samples/mode/scenario');ax.legend();ax.set_ylim(bottom=0);save('14-browser-scripted-times',fig,'results/interaction_trials.json')
 probes=read('ui_presentation_probe');fig,ax=plt.subplots(figsize=(8,5))
 for i,mode in enumerate(['manual','intent']):
  values=[r['ui_result_to_ack_observed_ms'] for r in probes if r['mode']==mode and r.get('ui_result_to_ack_observed_ms') is not None];ax.scatter([i]*len(values),values,color=NAVY if i==0 else BLUE,s=50)
 ax.set_xticks([0,1],['Manual','Intent']);ax.set_ylabel('Observed result-response to UI-ack milliseconds');ax.set_title('Presentation probe · S01, 3 samples/mode; no p95 claim');ax.set_xlim(-.6,1.6);ax.set_ylim(bottom=0);save('15-ui-presentation-probe',fig,'results/ui_presentation_probe.json')
 print('Generated 15 measured PNG/SVG chart pairs')
if __name__=='__main__':main()


