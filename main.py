import json, os, sys, urllib.request as u
E=os.environ.get("MAKEFUN_ENV_URL")or sys.exit(1)
N="abcdefgh"
SQ=[N[(i%4)*2+i//4%2]+str(i//4+1)for i in range(32)]
IX={s:i for i, s in enumerate(SQ)}
ADJ=[[]for _ in range(32)]
JMP=[[]for _ in range(32)]
for i in range(32):
  r=i//4;f=(i%4)*2+r%2
  for df, dr in((1, 1), (1, -1), (-1, 1), (-1, -1)):
    g=f+df;h=r+dr
    if 0<=g<8 and 0<=h<8:
      j=h*4+(g-h%2)//2
      ADJ[i].append((j, df, dr))
      g2=f+2*df;h2=r+2*dr
      if 0<=g2<8 and 0<=h2<8:JMP[i].append((j, h2*4+(g2-h2%2)//2))
TT={};ND=[0];BUD=12_000
class AB(Exception):pass
def mid(a, z):
  ra=a//4;fa=(a%4)*2+ra%2;rz=z//4;fz=(z%4)*2+rz%2
  r=(ra+rz)//2;f=(fa+fz)//2
  return r*4+(f-r%2)//2
def ev(b, s):
  t=0;n=0
  for i, p in enumerate(b):
    if p:
      n+=1;r=i//4;f=(i%4)*2+r%2
      v=100 if p in(1, 3)else 300
      if p==1:v+=5*r
      elif p==3:v+=5*(7-r)
      elif 2<=f<=5 and 2<=r<=5:v+=8
      t+=v if(p<3)==(s==0)else-v
  return t+t*(24-n)//24 if n<24 else t
def _cap(b, i, p, foe, path):
  r=[]
  for m, l in JMP[i]:
    if b[m] in foe and b[l]==0 and(p in(2, 4)or(l-i>0)==(p==1)):
      q=p
      if p==1 and l>=28:q=2
      elif p==3 and l<4:q=4
      nb=bytearray(b);nb[m]=0;nb[i]=0;nb[l]=q;nb=bytes(nb)
      if q!=p:r.append(tuple(path+[l]))
      else:
        x=_cap(nb, l, q, foe, path+[l])
        r+=x if x else[tuple(path+[l])]
  return r
def gen(b, s):
  own=(1, 2)if s==0 else(3, 4);foe=(3, 4)if s==0 else(1, 2)
  cap=[]
  for i, p in enumerate(b):
    if p in own:cap+=_cap(b, i, p, foe, [i])
  if cap:return cap
  mv=[]
  for i, p in enumerate(b):
    if p in own:
      for j, df, dr in ADJ[i]:
        if b[j]==0 and(p in(2, 4)or(dr==1)==(s==0)):mv.append((i, j))
  return mv
def app(b, mv):
  nb=bytearray(b);p=nb[mv[0]];nb[mv[0]]=0
  for a, z in zip(mv, mv[1:]):
    if abs(a//4-z//4)==2:nb[mid(a, z)]=0
  if p==1 and mv[-1]>=28:p=2
  elif p==3 and mv[-1]<4:p=4
  nb[mv[-1]]=p
  return bytes(nb)
def qs(b, s, a, be, qd):
  v=ev(b, s)
  if v>=be:return be
  if v>a:a=v
  if qd<=0:return a
  for m in gen(b, s):
    if abs(m[1]//4-m[0]//4)!=2:continue
    ND[0]+=1
    if ND[0]>BUD:raise AB
    v=-qs(app(b, m), 1-s, -be, -a, qd-1)
    if v>=be:return be
    if v>a:a=v
  return a
def sr(b, s, d, a, be, pl):
  ND[0]+=1
  if ND[0]>BUD:raise AB
  if d<=0:return qs(b, s, a, be, 12)
  k=(b, s, d);e=TT.get(k);bm=None
  if e:
    sc, fl, bm=e
    if fl==0:return sc
    if fl==1 and sc>=be:return sc
    if fl==2 and sc<=a:return sc
  mv=gen(b, s)
  if not mv:return-10_000+pl
  if bm in mv:mv.remove(bm);mv.insert(0, bm)
  mv.sort(key=lambda m:0 if abs(m[1]//4-m[0]//4)==2 else 1 if(s==0 and m[-1]//4==7)or(s==1 and m[-1]//4==0)else 2)
  best=-99_999;bb=None;fl=2
  for m in mv:
    v=-sr(app(b, m), 1-s, d-1, -be, -a, pl+1)
    if v>best:best=v;bb=m
    if v>a:a=v
    if a>=be:fl=1;break
  else:fl=0
  if len(TT)>150_000:TT.clear()
  TT[k]=(best, fl, bb)
  return best
def choose(b, s, legal):
  opts=[]
  for m in legal:opts.append((m, tuple(IX[m[i:i+2]]for i in range(0, len(m), 2))))
  if len(opts)==1:return opts[0][0]
  ND[0]=0;best=opts[0][0]
  for d in range(1, 12):
    try:
      a=-99_999;bm=best
      for m, p in opts:
        v=-sr(app(b, p), 1-s, d-1, -99_999, -a, 1)
        if v>a:a=v;bm=m
      best=bm
    except AB:break
  return best
def post(p, body):
  r=u.Request(E+p, data=json.dumps(body).encode(), headers={"content-type":"application/json"})
  try:
    with u.urlopen(r)as x:return json.load(x)
  except Exception as e:sys.exit(f"{p}: {e}")
def bd(pos):
  b=bytearray(32)
  for i, c in enumerate(pos.split()[0]):b[i]={'b':1, 'B':2, 'w':3, 'W':4}.get(c, 0)
  return bytes(b)
while 1:
  g=post("/game", {})
  if g["status"]=="done":break
  while g["status"]=="your_move":
    pos=g["position"];s=0 if pos.split()[1]=="b" else 1
    g=post("/move", {"game":g["game"], "move":choose(bd(pos), s, g["legal_moves"])})
  print(f"game {g['game']}: {g['outcome']} by {g['reason']}", file=sys.stderr)
