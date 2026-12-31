"""用课程制片关系绘制合作影片条形图和四名制片人的加权合作网络。"""
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
import csv
import json
import os

import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle

here = Path(__file__).resolve().parent
out = here / 'figure'
out.mkdir(exist_ok=True)
with (here/'data/pairs.csv').open(encoding='utf-8', newline='') as f:
    rows = list(csv.DictReader(f))
db = json.loads((here/'db_results.json').read_text(encoding='utf-8'))
selected = [r for r in rows if int(r['films']) >= 2]
assert [(r['producer_a'],r['producer_b'],r['films']) for r in selected] == [tuple(r) for r in db['pairs']]
assert Counter(int(r['films']) for r in rows) == {int(a):int(b) for a,b in db['distribution']}
films = {698:'护戒使者', 797:'双塔奇兵', 641:'王者归来', 3390:'国王的演讲', 805:'新的希望', 710:'帝国反击战'}
matches = [set(map(int,r['movie_ids'].split())) for r in selected]
assert set(films) == set.union(*matches)
assert all(len(ids)==int(r['films']) for ids,r in zip(matches,selected))
with (out/'matrix.csv').open('w',encoding='utf-8',newline='') as f:
    writer = csv.writer(f,lineterminator='\n')
    writer.writerow(['producer_a','producer_b',*films,'films'])
    for row, ids in zip(selected, matches):
        writer.writerow([row['producer_a'],row['producer_b'],*[int(k in ids) for k in films],len(ids)])

mpl.rcParams.update({'font.family':'sans-serif','font.sans-serif':['Arial','Microsoft YaHei','DejaVu Sans'],
    'pdf.fonttype':42,'svg.fonttype':'none','font.size':10,'axes.linewidth':0.7,
    'axes.spines.top':False,'axes.spines.right':False,'legend.frameon':False})
ink, teal, orange, blue = '#102C43', '#006E68', '#B14215', '#2E5485'
width = 168 / 25.4 * 72

def canvas(height):
    fig = plt.figure(figsize=(width/72, height/72),dpi=300,facecolor='white')
    ax = fig.add_axes([0,0,1,1],xlim=(0,width),ylim=(height,0))
    ax.set_axis_off()
    return fig, ax

def text(ax,x,y,s,*,color=ink,fs=10.5,bold=True,ha='center',zorder=5):
    family = 'Arial' if s.isascii() else 'Microsoft YaHei'
    return ax.text(x,y,s,ha=ha,va='center',fontsize=fs,color=color,fontfamily=family,
                   fontweight='bold' if bold else 'normal',zorder=zorder,linespacing=1.15)

def export(fig,name):
    fig.canvas.draw()
    if os.getenv('FIGURE_QA'):
        from audit_panel_alignment import require_matplotlib_panel_alignment
        require_matplotlib_panel_alignment(fig,json_out=out/(name+'.alignment.json'),strict=True)
        fig.savefig(out/(name+'.tiff'),dpi=600,facecolor='white',pil_kwargs={'compression':'tiff_lzw'})
    fig.savefig(out/(name+'.svg'),facecolor='white')
    fig.savefig(out/(name+'.pdf'),facecolor='white')
    fig.savefig(out/(name+'.png'),dpi=600,facecolor='white')
    plt.close(fig)

# 每格代表一部不同的影片。组合的顺序与 Cypher 查询结果一致。
fig,ax = canvas(184)
text(ax,3,11,'制片人组合',ha='left',fs=11.4)
for x,c,lab in [(134,teal,'《指环王》三部曲'),(259,orange,'《国王的演讲》'),(371,blue,'《星球大战》')]:
    ax.add_patch(Rectangle((x,6.5),9,9,facecolor=c,edgecolor='none'))
    text(ax,x+11,11,lab,ha='left',color=c,fs=10.4)
ax.hlines(24,3,width-3,color='#91B2B7',lw=.75)
for i,(row,ids) in enumerate(zip(selected,matches)):
    y = 45 + 39.5*i
    text(ax,3,y-6.4,row['producer_a'],ha='left',fs=10.5)
    text(ax,3,y+6.4,row['producer_b'],ha='left',fs=10.5)
    x, unit = 112, 81.5
    for k in films:
        if k not in ids:
            continue
        c = teal if k in (698,797,641) else orange if k==3390 else blue
        ax.add_patch(Rectangle((x,y-15),unit-1,30,facecolor=c,edgecolor='none'))
        for j in range(10):
            for offset in (-12.8,10.4):
                ax.add_patch(Rectangle((x+2+j*(unit-1)/10,y+offset),4,2.4,
                                       facecolor='white',edgecolor='none'))
        text(ax,x+(unit-1)/2,y-.25,films[k],fs=10.95,color='white')
        x += unit
    text(ax,x+18,y-.35,str(len(ids))+' 部',fs=12.4,color=orange if i==0 else ink)
    if i<3:
        ax.hlines(y+19.75,3,width-3,color='#D4E2E6',lw=.55)
export(fig,'matrix')

# 只考察首位组合共同参与的四部影片。各条边的权重按不同电影编号计数。
focus = {int(a) for a,_ in db['films']}
assert focus == matches[0]
names, people = {}, defaultdict(set)
for r in rows:
    for side in ('a','b'):
        pid = int(r['id_'+side])
        names[pid] = r['producer_'+side]
        for mid in focus.intersection(map(int,r['movie_ids'].split())):
            people[mid].add(pid)
weights = Counter(pair for group in people.values() for pair in combinations(sorted(group),2))
assert people[641] == people[698] == people[797] == {664,665,666}
assert people[3390] == {665,666,3392}
with (out/'network.csv').open('w',encoding='utf-8',newline='') as f:
    writer = csv.writer(f,lineterminator='\n')
    writer.writerow(['producer_a','producer_b','films'])
    for (a,b),n in sorted(weights.items()):
        writer.writerow([names[a],names[b],n])

fig,ax = canvas(162)
mid = width/2
pos = {664:(100,81),665:(mid,25),666:(mid,137),3392:(width-100,81)}
for outside,fill in [(664,'#DCF2EC'),(3392,'#FFEDDE')]:
    ax.add_patch(Polygon([pos[outside],pos[665],pos[666]],closed=True,facecolor=fill,edgecolor='none'))
for (a,b),weight in weights.items():
    (x1,y1),(x2,y2) = pos[a],pos[b]
    c = teal if 664 in (a,b) else orange if 3392 in (a,b) else ink
    # 在边的中点给权重留出空隙，数值与线条不重叠。
    gap = 10 if x1 == x2 else 15.5
    frac = .5 - gap / ((x2-x1)**2+(y2-y1)**2)**.5
    for u,v in ((0,frac),(1-frac,1)):
        ax.plot([x1+(x2-x1)*t for t in (u,v)], [y1+(y2-y1)*t for t in (u,v)],
                color=c,lw=1.35*weight,solid_capstyle='butt',zorder=2)
    label = text(ax,(x1+x2)/2,(y1+y2)/2-.25,str(weight)+' 部',color=c,fs=12 if weight==4 else 10.8)
    label.set_bbox(dict(boxstyle='round,pad=0.16',fc='white',ec='none'))
for pid,(x,y) in pos.items():
    c = {664:teal,3392:orange}.get(pid,ink)
    ax.scatter([x],[y],s=132,c=c,edgecolors='white',linewidths=1.15,zorder=4)
    if pid in (665,666):
        text(ax,x,y+(-16 if pid==665 else 16),names[pid],fs=12)
    else:
        text(ax,x+(-12 if pid==664 else 12),y,names[pid],ha='right' if pid==664 else 'left',fs=11)
text(ax,mid-61,81,'《指环王》\n三部曲',color=teal,fs=11)
text(ax,mid+61,81,'《国王的演讲》',color=orange,fs=10.6)
export(fig,'network')
