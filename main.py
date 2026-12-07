import json,os,sys,urllib.request as Q
U=os.environ.get("MAKEFUN_ENV_URL") or sys.exit("no env")
def P(p,b):
    r=Q.Request(U+p,data=json.dumps(b).encode(),headers={"content-type":"application/json"})
    with Q.urlopen(r) as s: return json.load(s)
F="abcdefgh"
RK=[i//4 for i in range(32)]
FL=[(i%4)*2+(i//4)%2 for i in range(32)]
LAST=frozenset(i for i in range(32) if RK[i]==7)
FIRST=frozenset(i for i in range(32) if RK[i]==0)
MIR=[(7-RK[i])*4+(7-FL[i])//2 for i in range(32)]
def nm(i):return F[FL[i]]+str(RK[i]+1)
def mk(p):return "".join(nm(i) for i in p)
def load(s):
    bm=bk=wm=wk=0
    for i,ch in enumerate(s.split()[0]):
        if ch=='b':bm|=1<<i
        elif ch=='B':bk|=1<<i
        elif ch=='w':wm|=1<<i
        elif ch=='W':wk|=1<<i
    return [bm,bk,wm,wk]

def ext(i,occ,opp,cap,up,isK,out,path):
    r0=RK[i];c0=FL[i]
    got=0
    for dr in(-1,1):
        if not isK and dr!=up: continue
        for dc in(-1,1):
            rr=r0+2*dr;cc=c0+2*dc
            if not(0<=rr<8 and 0<=cc<8): continue
            land=rr*4+cc//2;over=(r0+dr)*4+(c0+dc)//2;b=1<<over
            if not(opp&b) or cap&b or occ&(1<<land): continue
            got=1
            ext(land,occ,opp,cap|b,up,isK or land in (LAST if up==1 else FIRST),out,path+[land])
    if not got and len(path)>1: out.append((tuple(path),cap))

def gen(mm,mk_,om,ok,blk):
    opp=om|ok;occ=opp|mm|mk_;out=[];pcs=mm|mk_;up=1 if blk else -1
    for i in range(32):
        if pcs>>i&1: ext(i,occ,opp,0,up,bool(mk_>>i&1),out,[i])
    if out: return out
    st=[]
    for i in range(32):
        isM=mm>>i&1;isK=mk_>>i&1
        if not(isM or isK): continue
        r0=RK[i];c0=FL[i]
        for dr in(-1,1):
            if isM and not isK and dr!=up: continue
            for dc in(-1,1):
                rr=r0+dr;cc=c0+dc
                if not(0<=rr<8 and 0<=cc<8): continue
                t=rr*4+cc//2
                if occ>>t&1: continue
                st.append(((i,t),0))
    return st

def play(st,mv,blk):
    bm,bk,wm,wk=st
    path,cap=mv
    a=path[0];b=path[-1]
    if blk:
        if bm>>a&1: bm^=1<<a
        else: bk^=1<<a
        if b in LAST: bk|=1<<b
        else: bm|=1<<b
        return [bm,bk,wm&~cap,wk&~cap]
    if wm>>a&1: wm^=1<<a
    else: wk^=1<<a
    if b in FIRST: wk|=1<<b
    else: wm|=1<<b
    return [bm&~cap,bk&~cap,wm,wk]

ADV=(0,2,4,6,9,12,15,18)
MAN=[ADV[RK[i]]+(3 if RK[i]==0 else 0) for i in range(32)]
KIN=[16-(abs(3-RK[i])*3+abs(3-FL[i])*2) for i in range(32)]

def ev(st,blk):
    s=n=0
    for k in (0,1,2,3):
        bb=st[k];sg=1 if k<2 else -1;base=100 if k%2==0 else 165
        while bb:
            i=(bb&-bb).bit_length()-1;bb^=1<<i
            s+=sg*(base+(MAN[i] if k%2==0 else KIN[i]) if k<2 else base+(MAN[MIR[i]] if k%2==0 else KIN[MIR[i]]))
            if k%2==0: n+=1
    # A lead grows as the board empties: a king against a lone man is a win, and a flat count calls it 65.
    v=s*(13-n)//4 if n<=12 else s
    return v if blk else -v
def srch(st,blk,d,al,be,nd,nc):
    mm=st[0] if blk else st[2];mk_=st[1] if blk else st[3]
    om=st[2] if blk else st[0];ok=st[3] if blk else st[1]
    mv=gen(mm,mk_,om,ok,blk)
    if not mv: return -30000+d,None
    if d<=0 or nd[0]<=0: return ev(st,blk),None
    mv.sort(key=lambda x:(-bin(x[1]).count('1'),-len(x[0])))
    best=-30000;bm=None
    for m in mv:
        nd[0]-=1
        n2=nc+1 if m[1] else 0
        s=0 if n2>=40 else -srch(play(st,m,blk),not blk,d-1,-be,-al,nd,n2)[0]
        if s>best: best=s;bm=m
        if best>al: al=best
        if al>=be: break
    return best,bm

def choose(pos,legal):
    st=load(pos);blk=pos.split()[1]=='b'
    nd=[12000];best=None
    for d in range(3,26,2):
        sc,m=srch(st,blk,d,-30000,30000,nd,0)
        if nd[0]<=0: break
        if m is not None: best=m
    if best is None: return legal[0]
    t=mk(best[0])
    return t if t in legal else legal[0]

while True:
    g=P("/game",{})
    if g["status"]=="done": break
    while g["status"]=="your_move":
        g=P("/move",{"game":g["game"],"move":choose(g["position"],g["legal_moves"])})
