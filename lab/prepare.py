"""仅依赖 Python 3 标准库。校验课程原始数据、转为 UTF-8 并独立复算制片人组合。"""
import csv
import json
import pathlib
from collections import Counter, defaultdict
from itertools import combinations

here = pathlib.Path(__file__).resolve().parent
out = here / "data"
out.mkdir(exist_ok=True)
schema, files, vertices = [], [], {}

def save(name, rows):
    with (out / name).open("w", encoding="utf-8", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows(rows)

def read(name):
    raw = (here / (name + ".csv")).read_bytes()
    try:
        s = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        s = raw.decode("gb18030")
    return list(csv.reader(s.splitlines()))

for name in ["person", "movie"]:
    title, fields, *rows = read(name)
    assert title == ["LABEL=" + name]
    props = [{"name": col.split(":")[0], "type": col.split(":")[1],
              "optional": col.endswith(":OPTIONAL")} for col in fields]
    assert fields[0] == "id:INT32:ID"
    assert all(len(row) == len(props) for row in rows)
    for row in rows:
        for field,v in zip(props,row):
            assert v != "" or field["optional"]
            if field["type"] == "INT32" and v != "":
                assert -(2**31) <= int(v) < 2**31
    vertices[name] = {int(row[0]):row[1] for row in rows}
    assert len(vertices[name]) == len(rows)
    save(name+".csv",rows)
    print(name, len(rows), "unique IDs")
    schema.append(dict(label=name, type="VERTEX", primary="id",properties=props))
    files.append(dict(path="data/"+name+".csv", format="CSV", label=name, header=0,
                      columns=[p["name"] for p in props]))

people, movies = vertices["person"], vertices["movie"]
print("Names containing '?':",sum("?" in x for x in people.values()))
edges = [(int(a),int(b)) for a,b in read("produce")]
assert len(edges) == len(set(edges)), "Duplicate endpoints"
assert all(a in people and b in movies for a,b in edges), "Missing endpoint"
save("produce.csv", edges)
schema.append(dict(label="produce",type="EDGE",constraints=[["person","movie"]],properties=[]))
files.append(dict(path="data/produce.csv",format="CSV",header=0,label="produce",SRC_ID="person",
                  DST_ID="movie",columns=["SRC_ID","DST_ID"]))
(here / "import.json").write_text(json.dumps(dict(schema=schema,files=files),indent=2)+"\n",encoding="utf-8")
byfilm = {k:set() for k in movies}
for p,m in edges:
    byfilm[m].add(p)
print("produce",len(edges),"distinct people",len(set(p for p,m in edges)))
print("Number of producers per film -> films",sorted(Counter(map(len,byfilm.values())).items()))
pairs = defaultdict(list)
for m,ids in byfilm.items():
    for ab in combinations(sorted(ids),2):
        pairs[ab].append(m)
ordered = sorted(pairs, key=lambda k:(-len(pairs[k]), k))
rows = [[a,people[a],b,people[b],len(pairs[a,b])," ".join(map(str,pairs[a,b])),
         " / ".join(movies[m] for m in pairs[a,b])] for a,b in ordered]
save("pairs.csv",[["id_a","producer_a","id_b","producer_b","films","movie_ids","titles"]]+rows)
print("Pairs:",len(pairs),"Pair-film matches:",sum(map(len,pairs.values())))
for row in rows:
    if row[4]>=2:
        print(row[:5])
