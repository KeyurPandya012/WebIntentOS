"""Independent bounded walk enumeration, without Dijkstra's state table/heap."""
import random
import pytest
from app.planner.search import shortest_path
from app.actions.registry import REGISTRY


@pytest.mark.parametrize('seed',range(24))
def test_small_graphs_against_exhaustive_walk_oracle(seed):
    rng=random.Random(seed)
    graph={node:[(f'{node}-{target}',rng.randrange(4),target) for target in range(5) if rng.random()<.35] for node in range(5)}
    depth=4;costs=[]
    def walk(node,cost,left):
        if node==4:costs.append(cost);return
        if left:
            for _,weight,target in graph[node]:walk(target,cost+weight,left-1)
    walk(0,0,depth)
    result=shortest_path(0,lambda node:node==4,lambda node:graph[node],max_steps=depth)
    if costs:assert result['optimal'] and result['cost']==min(costs)
    else:assert result['status'] in ('no_path','budget_exceeded') and not result['optimal']
    assert shortest_path(0,lambda node:node==4,lambda node:graph[node],max_steps=depth)['steps']==result['steps']


def test_satisfied_goal_zero_cycles_and_registry_nonnegative():
    assert shortest_path('goal',lambda n:n=='goal',lambda _:[])['cost']==0
    graph={'s':[('cycle',0,'a'),('equal-b',2,'g'),('equal-a',2,'g')],'a':[('back',0,'s')]}
    result=shortest_path('s',lambda n:n=='g',lambda n:graph.get(n,[]),max_steps=4)
    assert result['cost']==2 and result['steps']==['equal-a']
    assert all(type(a.cost) is int and a.cost>=0 for a in REGISTRY.values())
