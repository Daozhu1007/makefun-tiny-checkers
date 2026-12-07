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
MASK=(1<<32)-1
# The four diagonal steps, as (dr,dc), and the two forward ones per colour.
STEP=((-1,-1),(-1,1),(1,-1),(1,1))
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

def jumps(i,own,opp,cap,blk,isK,out,path):
    """Extend path by every capture this piece can make; append complete sequences."""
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
            if (own|opp)&(1<<land): continue
            got=1
            jumps(land,own,opp,cap|b,blk,isK or land in (LAST if blk else FIRST),out,path+[land])
    if not got and len(path)>1:
        out.append((tuple(path),cap))

def gen(mm,mk_,om,ok,blk):
    """Every legal move for the side to move: captures if any exist, else steps."""
    opp=om|ok
    occ=opp|mm|mk_
    out=[]
    up=1 if blk else -1
    pcs=mm|mk_
    for i in range(32):
        if pcs>>i&1:
            jumps(i,occ,opp,0,blk,bool(mk_>>i&1),out,[i])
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
    last=LAST if blk else FIRST
    if blk:
        if bm>>a&1: bm^=1<<a
        else: bk^=1<<a
        if b in last: bk|=1<<b
        else: bm|=1<<b
        return [bm,bk,wm&~cap,wk&~cap]
    if wm>>a&1: wm^=1<<a
    else: wk^=1<<a
    if b in FIRST: wk|=1<<b
    else: wm|=1<<b
    return [bm&~cap,bk&~cap,wm,wk]

# Piece-square tables: a man's value rises as it approaches the far rank, a king's falls as it leaves
# the centre. Values are small compared with a man's 100 so material still dominates.
MPS=[RK[i]*3 if RK[i]<7 else 20 for i in range(32)]
KPS=[max(0,7-abs(3-RK[i]))*2+max(0,3-abs(3-FL[i])) for i in range(32)]

def ev(st,blk):
    bm,bk,wm,wk=st
    sc=0
    for i in range(32):
        b=1<<i
        if bm&b: sc+=100+MPS[i]
        elif bk&b: sc+=130+KPS[i]
        elif wm&b: sc-=100+MPS[31-i]
        elif wk&b: sc-=130+KPS[31-i]
    return sc if blk else -sc

def terminal(st,blk,ncap):
    """Score for a side with no move, and the 40-ply no-capture draw."""
    if ncap>=40: return 0
    return None

def srch(st,blk,d,al,be,nd,ncap):
    """Negamax alpha-beta. A node budget cut returns a static score with no move, never a random move:
    returning the first move of a tree cut off at the top would play the move that happened to be first."""
    mm=st[0] if blk else st[2];mk_=st[1] if blk else st[3]
    om=st[2] if blk else st[0];ok=st[3] if blk else st[1]
    mv=gen(mm,mk_,om,ok,blk)
    if not mv: return -30000+d,None
    if d<=0: return ev(st,blk),None
    if nd[0]<=0: return ev(st,blk),None
    mv.sort(key=lambda x:(-bin(x[1]).count('1'),-len(x[0])))
    best=-30000;bm=None
    for m in mv:
        nd[0]-=1
        nc=ncap+1 if m[1] else 0
        if nc>=40:
            s=0
        else:
            s,_=srch(play(st,m,blk),not blk,d-1,-be,-al,nd,nc)
            s=-s
        if s>best: best=s;bm=m
        if best>al: al=best
        if al>=be: break
    return best,bm

def choose(pos,legal):
    st=load(pos);blk=pos.split()[1]=='b'
    # Iterative deepening under a fixed node budget: each depth starts from the previous depth's best
    # move, so a cut costs the unfinished depth and keeps the last one that finished. The budget is a
    # count, never a clock, so the replay makes the same moves on a slower machine.
    nd=[60000]
    best=None
    for d in range(2,20,2):
        sc,m=srch(st,blk,d,-30000,30000,nd,0)
        if m is not None: best=m
        if nd[0]<=0:
            break
    if best is None: return legal[0]
    t=mk(best[0])
    return t if t in legal else legal[0]

while True:
    g=P("/game",{})
    if g["status"]=="done": break
    while g["status"]=="your_move":
        g=P("/move",{"game":g["game"],"move":choose(g["position"],g["legal_moves"])})
