"""读取本地 film 图，逐项比对源表。运行前先用 prepare.py 处理原始 CSV。只读。"""
from pathlib import Path
import csv
import json
import getpass
from collections import Counter
from urllib.request import build_opener, ProxyHandler, Request

here = Path(__file__).resolve().parent
base = 'http://127.0.0.1:7070/'
opener = build_opener(ProxyHandler({}))
headers = {'Content-Type':'application/json'}

def post(path, payload):
    req = Request(base+path, data=json.dumps(payload).encode(), headers=headers)
    with opener.open(req,timeout=15) as res:
        return json.load(res)

def run(script):
    return post("cypher", {"graph":"film","script":script})["result"]

def data(label):
    with (here/"data"/(label+".csv")).open(encoding="utf-8",newline="") as f:
        return list(csv.reader(f))

def compare(label, expected, actual):
    left = Counter(tuple(map(str,row)) for row in expected)
    right = Counter(tuple(map(str,row)) for row in actual)
    if left != right:
        raise ValueError(f"{label}: {sum((left-right).values())} missing and {sum((right-left).values())} unexpected rows")
    print(f"PASS  {label}: {len(expected)} rows")

def check(password):
    jwt=post("login",{"user":"admin","password":password})['jwt']
    headers["Authorization"]="Bearer "+jwt
    config=json.loads((here/"import.json").read_text(encoding="utf-8"))
    for schema in config['schema']:
        label=schema['label']
        if schema['type']=='VERTEX':
            props=", ".join("n."+p['name'] for p in schema['properties'])
            rows=run(f"MATCH (n:{label}) RETURN {props}")
        else:
            rows=run("MATCH (p:person)-[:produce]->(m:movie) RETURN p.id, m.id")
        compare(label,data(label),rows)
    q=json.loads((here/"queries.json").read_text(encoding="utf-8"))
    pairs=data("pairs")[1:]
    expected=[[a,b,num] for _,a,_,b,num,_,_ in pairs if int(num)>=2]
    dist=sorted(Counter(int(row[4]) for row in pairs).items())
    compare("pairs",expected,run(q["pairs"]))
    compare("distribution",dist,run(q["distribution"]))
    compare("film titles",list(zip(pairs[0][5].split(),pairs[0][6].split(" / "))),run(q["films"]))
    compare("after cleanup",[["test",0],["vertices",719],["edges",60]],run(q["verify"]))
    compare("import totals",[(label,len(data(label))) for label in ("person","movie","produce")],run(q["counts"]))
    crew=Counter(movie for person,movie in data("produce"))
    histogram=Counter(crew.values())
    compare("producer counts by movie",sorted(histogram.items()),run(q["crew"]))
    people=dict((p[0],p[1]) for p in data("person"))
    triples=[[p,people[p],m] for p,m in data("produce") if m=="641"]
    compare("movie 641",triples,run("MATCH (p:person)-[:produce]->(m:movie {id:641}) RETURN p.id,p.name,m.id"))
    by_movie=sum(n*(n-1)//2 for n in crew.values())
    by_pair=sum(k*count for k,count in dist)
    assert by_movie == by_pair == 31 and len(data("movie"))-len(crew)==18
    compare("after cleanup pairs, collaborations, repeated",[[len(pairs),by_movie,len(expected)]],run(q["stats"]))
    print("PASS  two independent collaboration totals:",by_movie,by_pair)
    print("All data and aggregate checks passed.")

if __name__ == "__main__":
    check(getpass.getpass("Local film graph admin password: "))
