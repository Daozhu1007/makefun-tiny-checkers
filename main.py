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
LAST=frozenset(i for i in range(32) if RK[i]==7)
FIRST=frozenset(i for i in range(32) if RK[i]==0)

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

def jumps(i,occ,opp,cap,blk,isK,out,path):
    r0=RK[i];c0=FL[i]
    up=1 if blk else -1
    got=0
    for dr in(-1,1):
        if not isK and dr!=up: continue
        for dc in(-1,1):
            rr=r0+2*dr;cc=c0+2*dc
            if not(0<=rr<8 and 0<=cc<8): continue
            land=rr*4+cc//2
            over=(r0+dr)*4+(c0+dc)//2
            b=1<<over
            if not(opp&b) or (cap&b): continue
            if occ&(1<<land): continue
            got=1
            jumps(land,occ,opp,cap|b,blk,isK or land in (LAST if blk else FIRST),out,path+[land])
    if not got and len(path)>1:
        out.append((tuple(path),cap))

def gen(mm,mk_,om,ok,blk):
    opp=om|ok
    occ=opp|mm|mk_
    out=[]
    pcs=mm|mk_
    up=1 if blk else -1
    for i in range(32):
        if pcs>>i&1: jumps(i,occ,opp,0,blk,bool(mk_>>i&1),out,[i])
    if out: return out
    st=[]
    for i in range(32):
        isM=mm>>i&1; isK=mk_>>i&1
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

# The classical checkers shape: a man is worth more the further it has advanced, a man on its own back
# row is worth a little more again because it blocks, and a king is worth the most near the centre.
ADV=[0,2,4,6,9,12,15,18]
MAN=[ADV[RK[i]]+(3 if RK[i]==0 else 0) for i in range(32)]
KING=[16-(abs(3-RK[i])*3+abs(3-FL[i])*2) for i in range(32)]

# A white piece on square i stands where a black piece on the mirrored square would: rank 8-r, file 7-c.
MIR=[(7-RK[i])*4+(7-FL[i])//2 for i in range(32)]

def ev(st,blk):
    s=0
    bb=st[0]
    while bb:
        i=(bb&-bb).bit_length()-1; bb^=1<<i; s+=100+MAN[i]
    bb=st[1]
    while bb:
        i=(bb&-bb).bit_length()-1; bb^=1<<i; s+=165+KING[i]
    bb=st[2]
    while bb:
        i=(bb&-bb).bit_length()-1; bb^=1<<i; s-=100+MAN[MIR[i]]
    bb=st[3]
    while bb:
        i=(bb&-bb).bit_length()-1; bb^=1<<i; s-=165+KING[MIR[i]]
    return s if blk else -s

def srch(st,blk,d,al,be,nd,ncap):
    mm=st[0] if blk else st[2];mk_=st[1] if blk else st[3]
    om=st[2] if blk else st[0];ok=st[3] if blk else st[1]
    mv=gen(mm,mk_,om,ok,blk)
    if not mv: return -30000+d,None
    if d<=0 or nd[0]<=0: return ev(st,blk),None
    # A pure function of the position: captures first, then the longest sequence, then the generator's own
    # order. No table, because a table's contents depend on which searches ran before this one, and a
    # replay that reached the same position by a different route would then order moves differently.
    mv.sort(key=lambda x:(-bin(x[1]).count('1'),-len(x[0])))
    best=-30000;bm=None
    for m in mv:
        nd[0]-=1
        nc=ncap+1 if m[1] else 0
        s=0 if nc>=40 else -srch(play(st,m,blk),not blk,d-1,-be,-al,nd,nc)[0]
        if s>best: best=s;bm=m
        if best>al: al=best
        if al>=be: break
    return best,bm

def choose(pos,legal,left_ms=360000):
    st=load(pos);blk=pos.split()[1]=='b'
    # The budget is a count, never a clock, so the replay on a slower machine makes the same moves. But the
    # clock a trial gives is shared by every move of every game, and a long trial (up to 24 games of 80-160
    # plies) needs roughly a thousand of them: 360 s over 1500 moves is 0.24 s, so the budget is sized from
    # that, and it steps down again when the clock the env reports says the trial is running long. The step
    # is a function of clock_left_ms, which is the same on the replay because the replay is the same game.
    nd=[22000 if left_ms>180000 else 9000 if left_ms>90000 else 3500]
    best=None
    # Iterative deepening. A depth is only adopted when it FINISHED: a search cut off by the budget returns
    # the best move of whatever fraction of the tree it reached, and discarding the last depth that
    # completed is the whole point of deepening rather than searching once at a guessed depth.
    for d in range(3,26,2):
        sc,m=srch(st,blk,d,-30000,30000,nd,0)
        finished=nd[0]>0
        if finished and m is not None: best=m
        if not finished: break
    if best is None: return legal[0]
    t=mk(best[0])
    return t if t in legal else legal[0]

while True:
    g=P("/game",{})
    if g["status"]=="done": break
    while g["status"]=="your_move":
        g=P("/move",{"game":g["game"],"move":choose(g["position"],g["legal_moves"],g.get("clock_left_ms",360000))})
