import os,json,urllib.request
U=os.environ["MAKEFUN_ENV_URL"]
def nm(i): return "abcdefgh"[(i%4)*2+(i//4&1)]+str(i//4+1)
def ix(s):
 r=int(s[1])-1; return r*4+(ord(s[0])-97)//2
def rc(i): return i//4,(i%4)*2+(i//4&1)
def ti(r,f): return r*4+f//2
def own(v,s): return (v in(1,2))==(s=="b") and v
def dirs(v):
 if v==1: return((1,-1),(1,1))
 if v==3: return((-1,-1),(-1,1))
 return((1,-1),(1,1),(-1,-1),(-1,1))
def gen(b,s):
 cap=[];stp=[]
 for i,v in enumerate(b):
  if not own(v,s): continue
  r,f=rc(i)
  def rec(bb,pos,path):
   vv=bb[pos]; rr,ff=rc(pos); ext=False
   for dr,df in dirs(vv):
    mr,mf,lr,lf=rr+dr,ff+df,rr+2*dr,ff+2*df
    if not(0<=lr<8 and 0<=lf<8): continue
    mi,li=ti(mr,mf),ti(lr,lf); mid=bb[mi]
    if mid and not own(mid,s) and not bb[li]:
     ext=True; nb=list(bb); nb[pos]=0; nb[mi]=0
     if (vv==1 and lr==7) or (vv==3 and lr==0):
      nb[li]=2 if vv==1 else 4; cap.append(tuple(path+[li]))
     else:
      nb[li]=vv; rec(tuple(nb),li,path+[li])
   if not ext and len(path)>1: cap.append(tuple(path))
  rec(b,i,[i])
  for dr,df in dirs(v):
   r2,f2=r+dr,f+df
   if 0<=r2<8 and 0<=f2<8:
    j=ti(r2,f2)
    if not b[j]: stp.append((i,j))
 return cap if cap else stp
def apply(b,m):
 nb=list(b); v=nb[m[0]]; nb[m[0]]=0
 for a,c in zip(m,m[1:]):
  ra,fa=rc(a); rb,fb=rc(c)
  if abs(rb-ra)==2: nb[ti((ra+rb)//2,(fa+fb)//2)]=0
 r,f=rc(m[-1])
 if v==1 and r==7: v=2
 if v==3 and r==0: v=4
 nb[m[-1]]=v; return tuple(nb)
def ev(b,s):
 t=0;pc=0
 for i,v in enumerate(b):
  if not v: continue
  pc+=1; r,f=rc(i)
  if v==1: x=100+5*r
  elif v==3: x=100+5*(7-r)
  else: x=300+(8 if 2<=f<=5 and 2<=r<=5 else 0)
  t+=x if own(v,s) else -x
 if pc<24: t=t+t*(24-pc)//24
 return t
class TO(Exception): pass
N=[0];TT={}
def order(b,s,ms,tm):
 def k(m):
  cap=any(abs(rc(m[j+1])[0]-rc(m[j])[0])==2 for j in range(len(m)-1))
  cr=(b[m[0]]==1 and rc(m[-1])[0]==7) or (b[m[0]]==3 and rc(m[-1])[0]==0)
  return(0 if m==tm else 1,0 if cap else 1,0 if cr else 1)
 return sorted(ms,key=k)
def qs(b,s,d,al,be,ply):
 N[0]+=1
 if N[0]>12000: raise TO()
 st=ev(b,s)
 if d<=0: return st
 if st>=be: return st
 if st>al: al=st
 o="w" if s=="b" else "b"
 allm=gen(b,s)
 if not allm: return -10000+ply
 caps=[m for m in allm if abs(rc(m[1])[0]-rc(m[0])[0])==2]
 for m in order(b,s,caps,None):
  sc=-qs(apply(b,m),o,d-1,-be,-al,ply+1)
  if sc>=be: return sc
  if sc>al: al=sc
 return al
def neg(b,s,d,al,be,ply):
 N[0]+=1
 if N[0]>12000: raise TO()
 if d<=0: return qs(b,s,12,al,be,ply)
 key=(b,s,d); ent=TT.get(key); tm=None
 if ent:
  sc,fl,tm=ent
  if fl==0: return sc
  if fl==1: al=max(al,sc)
  else: be=min(be,sc)
  if al>=be: return sc
 ms=gen(b,s)
 if not ms: return -10000+ply
 a0,b0=al,be; best=None; bs=-10**9
 o="w" if s=="b" else "b"
 for m in order(b,s,ms,tm):
  sc=-neg(apply(b,m),o,d-1,-be,-al,ply+1)
  if sc>bs: bs=sc;best=m
  if sc>al: al=sc
  if al>=be: break
 fl=0 if a0<bs<b0 else(1 if bs>=b0 else 2)
 TT[key]=(bs,fl,best); return bs
def choose(b,s,legal):
 ms=[tuple(ix(x[j:j+2]) for j in range(0,len(x),2)) for x in legal]
 if len(ms)==1: return legal[0]
 global TT; TT={}; N[0]=0; best=ms[0]
 o="w" if s=="b" else "b"
 for d in range(1,12):
  N[0]=0; cb=None; cs=-10**9; al=-10**9
  try:
   for m in order(b,s,ms,best):
    sc=-neg(apply(b,m),o,d-1,-10**9,-al,1) if cb is not None else -neg(apply(b,m),o,d-1,-10**9,10**9,1)
    if sc>cs: cs=sc;cb=m
    if sc>al: al=sc
  except TO: break
  if cb is not None: best=cb
 return "".join(nm(i) for i in best)
def post(p,dat):
 req=urllib.request.Request(U+p,data=json.dumps(dat).encode(),headers={"Content-Type":"application/json"})
 return json.loads(urllib.request.urlopen(req).read())
def main():
 while True:
  g=post("/game",{})
  if g.get("status")=="done": break
  if g.get("status")!="your_move": break
  pos=g["position"]; cells,side,_=pos.split()
  mp={".":0,"b":1,"B":2,"w":3,"W":4}
  b=tuple(mp[c] for c in cells)
  mv=choose(b,side,g["legal_moves"])
  post("/move",{"game":g["game"],"move":mv})
if __name__=="__main__": main()
