"""Dijkstra on arbitrary finite, hashable application states with a depth resource."""
import heapq
from itertools import count
from time import perf_counter


def shortest_path(initial, goal, successors, max_states=5000, max_steps=12, timeout_ms=500):
    start=perf_counter(); serial=count(); heap=[(0,next(serial),initial,max_steps,[])];distance={(initial,max_steps):0};expanded=0
    depth_limited=False
    while heap:
        if expanded>=max_states or (perf_counter()-start)*1000>=timeout_ms:
            return {'status':'budget_exceeded','optimal':False,'expanded_states':expanded,'duration_ms':(perf_counter()-start)*1000,'steps':[]}
        cost,_,state,left,path=heapq.heappop(heap)
        if cost!=distance.get((state,left)): continue
        if goal(state): return {'status':'ready','optimal':True,'cost':cost,'steps':path,'expanded_states':expanded,'duration_ms':(perf_counter()-start)*1000}
        expanded+=1
        if left==0: depth_limited=True;continue
        for label,weight,nxt in sorted(successors(state),key=lambda e:str(e[0])):
            if type(weight) is not int or weight<0: raise ValueError('Costs must be non-negative integers')
            if nxt==state: continue
            key=(nxt,left-1);new=cost+weight
            if new<distance.get(key,float('inf')):
                distance[key]=new;heapq.heappush(heap,(new,next(serial),nxt,left-1,path+[label]))
    return {'status':'budget_exceeded' if depth_limited else 'no_path','optimal':False,'expanded_states':expanded,'duration_ms':(perf_counter()-start)*1000,'steps':[]}
