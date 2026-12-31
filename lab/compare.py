"""独立枚举原始关系与测试副本中的制片人组合，比对两次数据库查询结果。"""
from collections import defaultdict, Counter
from itertools import combinations
from pathlib import Path
import csv
import json

here = Path(__file__).resolve().parent
with (here/'data/produce.csv').open(encoding='utf-8',newline='') as f:
    edges = [(int(p),int(m)) for p,m in csv.reader(f)]

def count_pairs(relations):
    people = defaultdict(set)
    for person,movie in relations:
        people[movie].add(person)
    return Counter(pair for crew in people.values() for pair in combinations(sorted(crew),2))

assert {p for p,m in edges if m==1} == {15}
assert all(p != 900001 for p,m in edges)
original = count_pairs(edges)
trial = count_pairs(edges+[(900001,1)])
records = json.loads((here/'db_results.json').read_text(encoding='utf-8'))
dist = records['distribution']
assert Counter(original.values()) == {int(a):int(b) for a,b in dist}
assert trial - original == {(15,900001):1} and not original - trial
print('数据\t只合作过 1 次\t合作至少 2 次\t组合数\t合作次数')
for label,counts,key in [('原始数据',original,'stats'),('测试副本',trial,'trial')]:
    once = sum(v==1 for v in counts.values())
    assert [[len(counts),sum(counts.values()),len(counts)-once]] == records[key]
    print(label,once,len(counts)-once,len(counts),sum(counts.values()),sep='\t')
print('PASS  both database queries agree with independent enumeration')
