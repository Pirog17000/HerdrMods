# Michael Susha aka Pirog, 2026
# Makes one lasting set of parts out of five drawn forms: gives each form its
# small works, then pairs the parts of a kind up, so that each has a place in
# every form and not far to go.
#     python forms.py        reads forms.txt, writes the skin's palindrome.wall.json
import json, pathlib, random
import numpy as np
from scipy.optimize import linear_sum_assignment as lsa
HERE = pathlib.Path(__file__).resolve().parent
plans=[];cur=None
for l in open(HERE / 'forms.txt'):
    l=l.strip()
    if l.startswith('#'): cur=[];plans.append(cur);continue
    if not l: continue
    v=[float(x) for x in l.split()]
    if v[0]>v[2]: v[0],v[2]=v[2],v[0]
    if v[1]>v[3]: v[1],v[3]=v[3],v[1]
    v[7]%=10
    cur.append(v)
def flip(v):
    s=int(v[6]); s=(s&3)<<2|(s>>2)
    return [v[1],v[0],v[3],v[2],v[4],v[5],s,v[7]]
# the first is the same about its slants too: written out in full
full=[]
for v in plans[0]:
    full.append(v)
    if not(v[0]==v[1] and v[2]==v[3]) and v[0]<64 and not (v[0]==0 and v[1]==0 and v[2]>64) and v[2]<=64: full.append(flip(v))
plans[0]=full
over=lambda a,b:min(a[2],b[2])-max(a[0],b[0])>.3 and min(a[3],b[3])-max(a[1],b[1])>.3
CAP=5
def cls(v):
    w,h=v[2]-v[0],v[3]-v[1]
    if v[7]==3: return 'rod'
    if v[7]==4: return 'label'
    if v[7]==7: return 'print'
    if min(w,h)<.05 and v[7]!=8: return 'line'
    if v[7]==8: return 'slant'
    return 'dark' if v[4]<0 else 'light'
P=[]
for pl in plans:
    out=[];lay=[]
    for i,v in enumerate(pl):
        c=cls(v)
        if c in('dark','light'):
            want=1 if c=='dark' else 0; L=want
            for j in range(i):
                if cls(pl[j]) in('dark','light') and over(pl[j],v): L=max(L,lay[j]+(lay[j]%2!=want))
            while L>CAP: L-=2
        else: L=99
        lay.append(L); out.append((c+(str(L) if L<99 else ''),v))
    P.append(out)

# Small works: how many of each a form has (four times that on the screen).
WORKS=dict(subplate=16,slot=16,chip=30,bar=22,guide=18,elbow=9,ruler=9,meter=6,cross=9,chevron=6,hatch=7,barcode=6,nest=5,sign=4,lamp=14,note=7,text=5)
def works(plan,seed):
    r=random.Random(seed); half=lambda v:round(v*2)/2
    plates=[v for v in plan if cls(v) in('dark','light') and 3<v[2]-v[0]<70 and v[3]-v[1]>3]
    weight=[(1 if v[0]<85 else .55)*min(30,(v[2]-v[0])*(v[3]-v[1]))**.5 for v in plates]
    taken=[]
    def free(b,gap=.6): return all(b[0]>=t[2]+gap or b[2]<=t[0]-gap or b[1]>=t[3]+gap or b[3]<=t[1]-gap for t in taken)
    def beside(w,h,inside):
        # Flush with an edge of a plate, somewhere along it.
        p=r.choices(plates,weight)[0]; side=r.randrange(4)
        x=half(r.uniform(p[0],max(p[0],p[2]-w))); y=half(r.uniform(p[1],max(p[1],p[3]-h)))
        if side==0: x=p[0] if inside else p[0]-w
        if side==1: x=p[2]-w if inside else p[2]
        if side==2: y=p[1] if inside else p[1]-h
        if side==3: y=p[3]-h if inside else p[3]
        return [x,y,x+w,y+h],p,side
    def put(kind,make,n):
        out=[]
        for _ in range(n*60):
            if len(out)==n: break
            v=make()
            if v is None: continue
            b=v[:4]
            if b[0]<.4 or b[1]<.4 or b[3]>63 or b[2]>165: continue
            if kind not in('guide','subplate','bar'):
                if not free(b): continue
                taken.append(b)
            # Some are missing here and there: they come and go.
            out.append((kind,v))
        return [x for x in out if kind in('subplate','slot') or r.random()>.12]
    u=r.uniform
    def subplate():
        b,p,_=beside(half(u(4,14)),half(u(3,12)),True); b[2]=min(b[2],p[2]); b[3]=min(b[3],p[3])
        return b+[u(.018,.045),u(.08,.24) if r.random()<.5 else 0,r.choice([1,2,4,8,5,10,15]),r.choice([0,0,0,1,6])]
    def slot():
        b,p,_=beside(half(u(1.5,7)),half(u(1,5)),True); return b+[-u(.35,.6),u(.08,.26) if r.random()<.6 else 0,r.choice([15,5,10,4]),0]
    def chip():
        w,h=r.choice([(1,1),(1.5,1),(1,2),(2,1),(2,2),(.8,.8),(3,1.5),(1.2,3)]); b,_,_=beside(w,h,r.random()<.5)
        return b+[u(.05,.17),0,0,0]
    def bar():
        p=r.choices(plates,weight)[0]; k=r.choice([.6,.8,1,1.2]); g=r.choice([0,.6,1.2]); a=u(0,.5); z=u(a+.3,1); s=r.randrange(4)
        if s<2: y0=p[1]+a*(p[3]-p[1]); y1=p[1]+z*(p[3]-p[1]); x=p[0]+g if s==0 else p[2]-g-k; b=[x,half(y0),x+k,half(y1)]
        else: x0=p[0]+a*(p[2]-p[0]); x1=p[0]+z*(p[2]-p[0]); y=p[1]+g if s==2 else p[3]-g-k; b=[half(x0),y,half(x1),y+k]
        return b+[u(.035,.10),0,0,0] if b[2]>b[0]+.4 and b[3]>b[1]+.4 else None
    def guide():
        # An edge drawn on past its plate.
        p=r.choices(plates,weight)[0]; s=r.randrange(4); d,e=half(u(2,16)),half(u(2,16))
        if s<2: b=[p[s*2],max(.4,p[1]-d),p[s*2]+.12,min(62.9,p[3]+e)]; m=1
        else: b=[max(.4,p[0]-d),p[(s-2)*2+1],min(164,p[2]+e),p[(s-2)*2+1]+.12]; m=4
        return b+[0,u(.07,.26),m,0]
    def small(kind,w,h,inside=.7,turn=True,tone=0,edge=0,sides=0):
        def f():
            a,b=half(u(*w)),(u(*h) if h[1]<3 else half(u(*h)))
            if turn and r.random()<.45: a,b=b,a
            return beside(a,b,r.random()<inside)[0]+[tone,edge,sides,kind]
        return f
    made=dict(subplate=subplate,slot=slot,chip=chip,bar=bar,guide=guide,
        elbow=small(16,(7,20),(5,14),.2,False),ruler=small(11,(8,20),(1,1.4)),meter=small(18,(7,14),(.9,1.1)),cross=small(12,(2,2.4),(2,2.4),.8,False),
        chevron=small(13,(6,11),(1.4,1.8),.6),hatch=small(14,(3,8),(2,5),.9,False),barcode=small(15,(3,6),(1.4,2),.7,False),nest=small(17,(4,7),(4,7),.8,False,0,.2,15),
        sign=small(19,(2.7,2.7),(4,4.4),.9,False),lamp=small(20,(1,1),(1,1),.6,False),note=small(4,(4.5,4.5),(1.6,2.8),.8,False,0,.55),text=small(7,(5,9),(2,3),.9,False))
    # The ones that must not be overlaid choose first.
    out=[]
    for k in ('sign','nest','hatch','barcode','note','text','ruler','meter','chevron','elbow','cross','lamp','slot','chip','bar','guide','subplate'): out+=put(k,made[k],WORKS[k])
    return out
for n,pl in enumerate(P): pl+=works(plans[n],100+n)
keys=sorted({k for pl in P for k,_ in pl}); print({k:[sum(a==k for a,_ in pl) for pl in P] for k in keys})
ORD=['light0','dark1','light2','subplate','dark3','slot','light4','chip','bar','line','guide','elbow','rod','slant','hatch','barcode','nest','ruler','meter','cross','chevron','sign','print','text','label','note','lamp']
def cost(a,b):
    if a is None or b is None: return 34
    d=sum(abs(a[i]-b[i]) for i in range(4)); wa=(a[2]-a[0])>(a[3]-a[1]); wb=(b[2]-b[0])>(b[3]-b[1])
    return d+ (10 if wa!=wb else 0)+(8 if a[7]!=b[7] else 0)+80*abs(a[4]-b[4])
slots=[]
for k in ORD:
    per=[[v for a,v in pl if a==k] for pl in P]; n=max(map(len,per))
    S=[[None]*5 for _ in range(n)]
    start=max(range(5),key=lambda s:len(per[s]))
    for i,v in enumerate(per[start]): S[i][start]=v
    for step in range(1,5):
        s=(start+step)%5
        if per[s]:
            nb=[(s-1)%5,(s+1)%5]; done=[(start+q)%5 for q in range(step)]
            M=np.array([[np.mean([cost(S[i][q],v) for q in nb if q in done]) for i in range(n)] for v in per[s]])
            for r,c in zip(*lsa(M)): S[c][s]=per[s][r]
    # a few rounds more: each plan matched again to both its neighbours
    for _ in range(12):
        for s in range(5):
            if not per[s]: continue
            M=np.array([[cost(S[i][(s-1)%5],v)+cost(v,S[i][(s+1)%5]) for i in range(n)] for v in per[s]])
            for i in range(n): S[i][s]=None
            for r,c in zip(*lsa(M)): S[c][s]=per[s][r]
    for x in S: slots.append((k,x))
print(len(slots),'parts;', 'moves, units:',np.round(np.mean([[cost(x[s],x[(s+1)%5]) for s in range(5) if x[s] and x[(s+1)%5]] or [0] for k,x in slots for _ in [0]][0]),1))
absent=np.mean([x[s] is None for _,x in slots for s in range(5)]); print('absent %.0f%%'%(absent*100))
json.dump([dict(k='dark' if k in('slot',) or k.startswith('dark') else k,at=[v and [round(q,2) for q in v] for v in x]) for k,x in slots],open(HERE.parent / 'home/backgrounds/palindrome.wall.json','w'))
