"""E09 modest local HTTP load, with measured Windows process resources."""
import ctypes,math,socket,statistics,subprocess,threading,time
from ctypes import wintypes
from concurrent.futures import ThreadPoolExecutor
import httpx
from common import *
class Counters(ctypes.Structure):
 _fields_=[('cb',wintypes.DWORD),('PageFaultCount',wintypes.DWORD)]+[(name,ctypes.c_size_t) for name in ['PeakWorkingSetSize','WorkingSetSize','QuotaPeakPagedPoolUsage','QuotaPagedPoolUsage','QuotaPeakNonPagedPoolUsage','QuotaNonPagedPoolUsage','PagefileUsage','PeakPagefileUsage']]
def resources(pid):
 kernel=ctypes.WinDLL('kernel32',use_last_error=True);kernel.OpenProcess.restype=wintypes.HANDLE;kernel.OpenProcess.argtypes=[wintypes.DWORD,wintypes.BOOL,wintypes.DWORD];handle=kernel.OpenProcess(0x410,False,pid)
 if not handle:return {'cpu_seconds':None,'working_set_bytes':None}
 try:
  times=[ctypes.c_ulonglong() for _ in range(4)];kernel.GetProcessTimes.argtypes=[wintypes.HANDLE]+[ctypes.POINTER(ctypes.c_ulonglong)]*4
  if not kernel.GetProcessTimes(handle,*[ctypes.byref(t) for t in times]):raise OSError('Process timing unavailable')
  counter=Counters();counter.cb=ctypes.sizeof(counter);psapi=ctypes.WinDLL('psapi');psapi.GetProcessMemoryInfo.argtypes=[wintypes.HANDLE,ctypes.POINTER(Counters),wintypes.DWORD]
  if not psapi.GetProcessMemoryInfo(handle,ctypes.byref(counter),counter.cb):raise OSError('Process memory unavailable')
  return {'cpu_seconds':(times[2].value+times[3].value)/1e7,'working_set_bytes':counter.WorkingSetSize}
 finally:kernel.CloseHandle.argtypes=[wintypes.HANDLE];kernel.CloseHandle(handle)
def main():
 meta=metadata();rows=[]
 guards=[]
 try:
  for family,address in [(socket.AF_INET,('127.0.0.1',8000)),(socket.AF_INET6,('::1',8000))]:
   guard=socket.socket(family,socket.SOCK_STREAM);guards.append(guard);guard.setsockopt(socket.SOL_SOCKET,socket.SO_EXCLUSIVEADDRUSE,1)
   if family==socket.AF_INET6:guard.setsockopt(socket.IPPROTO_IPV6,socket.IPV6_V6ONLY,1)
   guard.bind(address)
 finally:
  for guard in guards:guard.close()
 server=subprocess.Popen([sys.executable,str(BENCH/'scripts/browser_server.py'),'--scenario','S01','--trial','load-'+uuid4().hex],cwd=ROOT,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
 try:
  for _ in range(200):
   try:
    if httpx.get('http://127.0.0.1:8000/ready',timeout=.5).status_code==200:break
   except httpx.HTTPError:pass
   time.sleep(.1)
  else:raise RuntimeError('Load server startup failed')
  with httpx.Client(base_url='http://127.0.0.1:8000') as control:
   response=control.post('/api/v1/auth/login',headers={'Origin':ORIGIN},json={'email':'ops.a@webintent.example','password':PASSWORD});assert response.status_code==200
   cookies=dict(control.cookies)
   for _ in range(3):assert control.get('/api/v1/products?page_size=20').status_code==200
  resource_pid=load(TMP/'active-browser.json')['pid']
  for concurrent in (1,5,10,20):
   clients=[httpx.Client(base_url='http://127.0.0.1:8000',cookies=cookies,timeout=15) for _ in range(concurrent)];barrier=threading.Barrier(concurrent);samples=[];errors=[];memory=[];done=threading.Event()
   def monitor():
    while not done.is_set():
     memory.append(resources(resource_pid)['working_set_bytes']);done.wait(.05)
   before=resources(resource_pid);monitor_thread=threading.Thread(target=monitor);monitor_thread.start()
   def worker(index):
    local=[];barrier.wait(timeout=15)
    for repetition in range(60//concurrent):
     start=time.perf_counter_ns()
     try:r=clients[index].get('/api/v1/products?page_size=20');duration=(time.perf_counter_ns()-start)/1e6;body=r.json();valid=r.status_code==200 and len(body.get('items',[]))==20;local.append({'latency_ms':duration,'http_status':r.status_code,'valid':valid})
     except Exception as exc:local.append({'latency_ms':(time.perf_counter_ns()-start)/1e6,'http_status':None,'valid':False,'error':type(exc).__name__})
    return local
   start=time.perf_counter()
   with ThreadPoolExecutor(max_workers=concurrent) as pool:
    for result in pool.map(worker,range(concurrent)):samples.extend(result)
   elapsed=time.perf_counter()-start;after=resources(resource_pid);done.set();monitor_thread.join()
   for client in clients:client.close()
   times=sorted(s['latency_ms'] for s in samples)
   rows.append({**meta,'batch_ended_utc':stamp(),'resource_pid':resource_pid,'concurrent_clients':concurrent,'sample_count':len(samples),'completed':sum(s['valid'] for s in samples),'failures':sum(not s['valid'] for s in samples),'duration_seconds':elapsed,'throughput_requests_per_second':len(samples)/elapsed,'median_ms':statistics.median(times),'p95_ms':times[math.ceil(.95*len(times))-1],'cpu_process_core_equivalent_percent':(after['cpu_seconds']-before['cpu_seconds'])/elapsed*100,'cpu_machine_capacity_percent':(after['cpu_seconds']-before['cpu_seconds'])/elapsed*100/os.cpu_count(),'peak_observed_working_set_bytes':max(v for v in memory if v is not None),'cpu_memory_source':'Windows GetProcessTimes/GetProcessMemoryInfo; 50ms RSS sampling','lock_or_timeout_responses':sum(s.get('http_status') in (500,503,504) or s.get('error') is not None for s in samples),'samples':samples,'warmup':'3 untimed server reads; fresh client connections per level'})
   print('E09',concurrent,len(samples),flush=True)
  write('E09_concurrency',rows)
 finally:server.terminate();server.wait(timeout=20)
if __name__=='__main__':logging.getLogger().setLevel(logging.ERROR);main()



