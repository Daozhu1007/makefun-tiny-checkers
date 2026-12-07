import json,os,sys,urllib.request,urllib.error
U=os.environ["MAKEFUN_ENV_URL"]
def P(p,b):
    r=urllib.request.Request(U+p,data=json.dumps(b).encode(),headers={"content-type":"application/json"})
    try:
        with urllib.request.urlopen(r) as s: return json.load(s)
    except urllib.error.HTTPError as e:
        sys.exit("%s: %s %s"%(p,e.code,e.read().decode()[:200]))

F="abcdefgh"
def rc(i):
    r=i//4; return r,(i%4)*2+r%2
def ix(r,c): return r*4+c//2
def nm(i):
    r,c=rc(i); return F[c]+str(r+1)
def un(m):
    o=[]
    for k in range(0,len(m),2):
        o.append((int(m[k+1])-1)*4+(ord(m[k])-97)//2)
    return o
# diagonals
D=[]
for i in range(32):
    r,c=rc(i); o=[]
    for dr,dc in((-1,-1),(-1,1),(1,-1),(1,1)):
        rr,cc=r+dr,c+dc
        if 0<=rr<8 and 0<=cc<8: o.append((ix(rr,cc),dr,dc))
    D.append(o)
KINGROW=[0 if rc(i)[0]==7 else 1 for i in range(32)]

def load(s):
    bm=bk=wm=wk=0
    for i,ch in enumerate(s.split()[0]):
        if ch=='b':bm|=1<<i
        elif ch=='B':bk|=1<<i
        elif ch=='w':wm|=1<<i
        elif ch=='W':wk|=1<<i
    return bm,bk,wm,wk,s.split()[1]=='b'

def gen(me_m,me_k,op_m,op_k,mine_black):
    """Return list of (path_tuple, captured_mask). Captures if any, else steps."""
    opp=op_m|op_k
    occ=opp|me_m|me_k
    out=[]
    def walk(i,path,cap,isK):
        got=False
        r0,c0=rc(i)
        for (dr,dc) in ((-1,-1),(-1,1),(1,-1),(1,1)):
            if not isK:
                if mine_black and dr!=-1: continue
                if (not mine_black) and dr!=1: continue
            rr,cc=r0+2*dr,c0+2*dc
            r1,c1=r0+dr,c0+dc
            if not(0<=rr<8 and 0<=cc<8 and 0<=r1<8 and 0<=c1<8): continue
            if not(0<=rr<8 and 0<=cc<8): continue
            land=ix(rr,cc); over=ix(r1,c1)
            if not((opp>>over)&1): continue
            if (cap>>over)&1: continue
            if (occ>>land)&1: continue
            got=True
            nk=isK or (land in (0,))
            walk(land,path+[land],cap|(1<<over),nk)
        if not got and len(path)>1:
            out.append((tuple(path),cap))
    for i in range(32):
        if (me_m>>i)&1: walk(i,[i],0,False)
        elif (me_k>>i)&1: walk(i,[i],0,True)
    if out: return out
    # steps
    st=[]
    for i in range(32):
        isM=(me_m>>i)&1; isK=(me_k>>i)&1
        if not(isM or isK): continue
        r0,c0=rc(i)
        for (dr,dc) in ((-1,-1),(-1,1),(1,-1),(1,1)):
            if isM and not isK:
                if mine_black and dr!=-1: continue
                if (not mine_black) and dr!=1: continue
            rr,cc=r0+dr,c0+dc
            if not(0<=rr<8 and 0<=cc<8): continue
            t=ix(rr,cc)
            if (occ>>t)&1: continue
            st.append(((i,t),0))
    return st
