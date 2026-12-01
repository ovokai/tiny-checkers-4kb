import os,json,urllib.request
# Tiny checkers engine: 8x8 English draughts, alpha-beta + TT + quiescence.
# Board: 32 dark squares, index 0..31 in a1 c1 e1 g1 b2 ... h8 order.
# Pieces: 0 empty, 1 black man, 2 black king, -1 white man, -2 white king.
# Search is sized by a fixed node budget, never by a clock: deterministic.
SQ=[]
for r in range(8):
 for k in range(4):SQ.append(chr(97+2*k+(r&1))+str(r+1))
IX={s:i for i,s in enumerate(SQ)}
ST=[[] for _ in range(32)];JM=[[] for _ in range(32)]
for i,s in enumerate(SQ):
 f=ord(s[0])-97;r=int(s[1])-1
 for df,dr in((1,1),(1,-1),(-1,1),(-1,-1)):
  x,y=f+df,r+dr
  if 0<=x<8 and 0<=y<8:
   j=IX[chr(97+x)+str(y+1)];ST[i].append((j,dr))
   x2,y2=f+2*df,r+2*dr
   if 0<=x2<8 and 0<=y2<8:
    JM[i].append((IX[chr(97+x2)+str(y2+1)],j,dr))
def gen(b,s):
 c=[]
 def jmp(b,i,p,cp,kg):
  ex=False
  for j,m,dr in JM[i]:
   if (kg or dr==s) and b[m]*s<0 and b[j]==0:
    ex=True;v=b[i];w=b[m];b[i]=0;b[m]=0;b[j]=v
    if not kg and ((s>0 and j>27)or(s<0 and j<4)):
     c.append((tuple(p+[j]),tuple(cp+((m,w),))))
    else:
     jmp(b,j,p+[j],cp+((m,w),),kg)
    b[j]=0;b[m]=w;b[i]=v
  if not ex and len(p)>1:c.append((tuple(p),tuple(cp)))
 for i,p in enumerate(b):
  if p*s>0:jmp(b,i,[i],(),p==2*s)
 if c:return c
 q=[]
 for i,p in enumerate(b):
  if p*s>0:
   for j,dr in ST[i]:
    if b[j]==0 and (p==2*s or dr==s):q.append(((i,j),()))
 return q
K=(0,0,0,0,0,0,0,0,0,0,2,0,0,4,2,0,0,2,4,0,0,2,0,0,0,0,0,0,0,0,0,0)
def ev(b):
 t=0
 for i,p in enumerate(b):
  if p==1:t+=100+8*(i>>2)
  elif p==2:t+=180+3*K[i]
  elif p==-1:t-=100+8*(7-(i>>2))
  elif p==-2:t-=180+3*K[i]
 return t
T={};N=0;NL=9000
class X(Exception):pass
def do(b,p,cp):
 v=b[p[0]];b[p[0]]=0
 for m,_ in cp:b[m]=0
 l=p[-1];b[l]=2*(1 if v>0 else -1) if abs(v)==1 and ((v>0 and l>27)or(v<0 and l<4)) else v
 return v
def un(b,p,cp,v):
 b[p[0]]=v;b[p[-1]]=0
 for m,w in cp:b[m]=w
def q(b,s,a,be,pl):
 global N;N+=1
 if N>NL:raise X
 v=s*ev(b)
 if v>=be:return be
 if v>a:a=v
 if pl<=0:return a
 mv=gen(b,s)
 if not mv or not mv[0][1]:return a
 for p,cp in mv:
  v=do(b,p,cp)
  try:w=-q(b,-s,-be,-a,pl-1)
  except X:un(b,p,cp,v);raise
  un(b,p,cp,v)
  if w>=be:return be
  if w>a:a=w
 return a
def srch(b,s,d,a,be,pl):
 global N;N+=1
 if N>NL:raise X
 mv=gen(b,s)
 if not mv:return -9999+pl
 if d<=0:return q(b,s,a,be,6)
 key=(tuple(b),s);e=T.get(key);bm=None
 if e and e[0]>=d:
  if e[2]==0:return e[1]
  if e[2]==1:a=max(a,e[1])
  else:be=min(be,e[1])
  if a>=be:return e[1]
  bm=e[3]
 if d>1:mv.sort(key=lambda m:(m[0]!=bm,-len(m[1])))
 fl=2;bv=-99999
 for k,(p,cp) in enumerate(mv):
  v=do(b,p,cp)
  try:
   if k:w=-srch(b,-s,d-1,-a-1,-a,pl+1)
   else:w=-srch(b,-s,d-1,-be,-a,pl+1)
   if k and a<w<be:w=-srch(b,-s,d-1,-be,-a,pl+1)
  except X:un(b,p,cp,v);raise
  un(b,p,cp,v)
  if w>bv:bv=w;bm=p
  if bv>a:a=bv;fl=0
  if a>=be:fl=1;break
 T[key]=(d,bv,fl,bm)
 return bv
def best(b,s,legal):
 global N,NL
 mv=gen(b,s)
 if len(mv)==1:return ''.join(SQ[i] for i in mv[0][0])
 pc=sum(1 for p in b if p);NL=9000+90000//pc
 bm=mv[0][0]
 for d in(2,4,6,8,10,12):
  N=0
  try:
   cur=-99999;cb=bm
   for p,cp in mv:
    v=do(b,p,cp)
    try:w=-srch(b,-s,d-1,-99999,99999,1)
    except X:un(b,p,cp,v);raise
    un(b,p,cp,v)
    if w>cur:cur=w;cb=p
   bm=cb
  except X:break
 return ''.join(SQ[i] for i in bm)
U=os.environ['MAKEFUN_ENV_URL']
def post(p,o):
 r=urllib.request.Request(U+p,json.dumps(o).encode(),{'Content-Type':'application/json'})
 return json.load(urllib.request.urlopen(r,timeout=9))
while True:
 g=post('/game',{})
 if g.get('status')=='done':break
 if g.get('status')!='your_move':continue
 pos=g['position'];s=1 if pos[33]=='b' else -1
 b=[{'b':1,'B':2,'w':-1,'W':-2,'.':0}[ch] for ch in pos[:32]]
 m=best(b,s,g['legal_moves'])
 if m not in g['legal_moves']:m=g['legal_moves'][0]
 post('/move',{'game':g['game'],'move':m})
