import json,os,sys,urllib.request,urllib.error
U=os.environ.get("MAKEFUN_ENV_URL") or sys.exit("MAKEFUN_ENV_URL is not set")
def P(p,b):
    r=urllib.request.Request(U+p,data=json.dumps(b).encode(),headers={"content-type":"application/json"})
    try:
        with urllib.request.urlopen(r) as s: return json.load(s)
    except urllib.error.HTTPError as e:
        sys.exit("%s: %s"%(p,e.code))
F="abcdefgh"
RK=[i//4 for i in range(32)]
FL=[(i%4)*2+(i//4)%2 for i in range(32)]
PROM=[i for i in range(32) if RK[i] in(0,7)]
LAST=set(i for i in range(32) if RK[i]==7)
FIRST=set(i for i in range(32) if RK[i]==0)
def nm(i): return F[FL[i]]+str(RK[i]+1)
def mk(p): return "".join(nm(i) for i in p)
def load(s):
    bm=bk=wm=wk=0
    for i,ch in enumerate(s.split()[0]):
        if ch=='b':bm|=1<<i
        elif ch=='B':bk|=1<<i
        elif ch=='w':wm|=1<<i
        elif ch=='W':wk|=1<<i
    return [bm,bk,wm,wk]
def gen(mm,mk_,om,ok,blk):
    opp=om|ok; occ=opp|mm|mk_
    up=1 if blk else -1
    last=LAST if blk else FIRST
    out=[]
    def walk(i,path,cap,isK):
        got=0
        r0=RK[i];c0=FL[i]
        for dr in(-1,1):
            if not isK and dr!=up: continue
            for dc in(-1,1):
                rr,cc=r0+2*dr,c0+2*dc;r1,c1=r0+dr,c0+dc
                if not(0<=rr<8 and 0<=cc<8): continue
                land=rr*4+cc//2;over=r1*4+c1//2
                if not((opp>>over)&1): continue
                if (cap>>over)&1: continue
                if (occ>>land)&1: continue
                got=1
                walk(land,path+[land],cap|(1<<over),isK or land in last)
        if not got and len(path)>1: out.append((tuple(path),cap))
    for i in range(32):
        if (mm>>i)&1: walk(i,[i],0,0)
        elif (mk_>>i)&1: walk(i,[i],0,1)
    if out: return out
    st=[]
    for i in range(32):
        isM=(mm>>i)&1; isK=(mk_>>i)&1
        if not(isM or isK): continue
        r0=RK[i];c0=FL[i]
        for dr in(-1,1):
            if isM and not isK and dr!=up: continue
            for dc in(-1,1):
                rr,cc=r0+dr,c0+dc
                if not(0<=rr<8 and 0<=cc<8): continue
                t=rr*4+cc//2
                if (occ>>t)&1: continue
                st.append(((i,t),0))
    return st
def play(st,mv,blk):
    bm,bk,wm,wk=st
    path,cap=mv
    a=path[0];b=path[-1]
    last=LAST if blk else FIRST
    if blk:
        if (bm>>a)&1: bm&=~(1<<a)
        else: bk&=~(1<<a)
        if b in last: bk|=1<<b
        else: bm|=1<<b
        wm&=~cap;wk&=~cap
        return [bm,bk,wm,wk]
    if (wm>>a)&1: wm&=~(1<<a)
    else: wk&=~(1<<a)
    if b in FIRST: wk|=1<<b
    else: wm|=1<<b
    bm&=~cap;bk&=~cap
    return [bm,bk,wm,wk]
def ev(st,blk):
    bm,bk,wm,wk=st
    me=bin(bm).count('1')*100+bin(bk).count('1')*130
    op=bin(wm).count('1')*100+bin(wk).count('1')*130
    return (me-op) if blk else (op-me)
def srch(st,blk,d,al,be,nd):
    mm=st[0] if blk else st[2];mk_=st[1] if blk else st[3]
    om=st[2] if blk else st[0];ok=st[3] if blk else st[1]
    mv=gen(mm,mk_,om,ok,blk)
    if not mv: return -9999,None
    if d<=0 or nd[0]<=0: return ev(st,blk),mv[0]
    mv.sort(key=lambda x:-bin(x[1]).count('1'))
    best=-1e9;bm=None
    for m in mv:
        nd[0]-=1
        s,_=srch(play(st,m,blk),not blk,d-1,-be,-al,nd)
        s=-s
        if s>best: best=s;bm=m
        if best>al: al=best
        if al>=be: break
    return best,bm
def choose(pos,legal):
    st=load(pos);blk=pos.split()[1]=='b'
    nd=[90000]
    sc,m=srch(st,blk,10,-1e9,1e9,nd)
    if m is None: return legal[0]
    return mk(m[0])
while True:
    g=P("/game",{})
    if g["status"]=="done": break
    while g["status"]=="your_move":
        g=P("/move",{"game":g["game"],"move":choose(g["position"],g["legal_moves"])})
