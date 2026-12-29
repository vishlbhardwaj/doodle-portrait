"""Crayon drawing kit. Collects strokes and fills only; raster.py or blender_render.py turns them into pictures.
Units: 200 x 200 box, y down."""
import math, random, re
# ---------- paths
def path(d,step=2.2):
    """SVG subset M L C Z -> (points, closed)"""
    if not isinstance(d,str): return d
    tk=re.findall(r'[MLCZ]|-?\d*\.?\d+(?:e-?\d+)?',d); i=0; P=[]; cl=False; cmd=None
    while i<len(tk):
        if tk[i] in 'MLCZ': cmd=tk[i]; i+=1
        if cmd=='Z': cl=True; seg([P[-1],P[0]],P,step); P.pop(); continue
        n={'M':2,'L':2,'C':6}[cmd]; v=[float(x) for x in tk[i:i+n]]; i+=n
        if cmd=='M': P.append((v[0],v[1])); cmd='L'
        elif cmd=='L': seg([P[-1],(v[0],v[1])],P,step)
        else:
            a=P[-1]; b,c,e=(v[0],v[1]),(v[2],v[3]),(v[4],v[5])
            L=math.dist(a,b)+math.dist(b,c)+math.dist(c,e); k=max(4,int(L/step))
            for j in range(1,k+1):
                t=j/k; s=1-t
                P.append(tuple(s**3*a[q]+3*s*s*t*b[q]+3*s*t*t*c[q]+t**3*e[q] for q in (0,1)))
    return P,cl
def seg(ab,P,step):
    a,b=ab; k=max(1,int(math.dist(a,b)/step))
    for j in range(1,k+1): P.append((a[0]+(b[0]-a[0])*j/k,a[1]+(b[1]-a[1])*j/k))
def ell(x,y,rx,ry=None,a0=0,a1=360,n=None):
    ry=ry or rx; n=n or max(14,int((rx+ry)*1.5)); full=abs(a1-a0)>=360
    return [(x+rx*math.cos(math.radians(a0+(a1-a0)*i/n)),y+ry*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+(0 if full else 1))],full
def rot(cx,cy,deg,dx=0,dy=0,s=1):
    c,k=math.cos(math.radians(deg)),math.sin(math.radians(deg))
    return lambda p:(cx+dx+s*((p[0]-cx)*c-(p[1]-cy)*k),cy+dy+s*((p[0]-cx)*k+(p[1]-cy)*c))
def tube(d,r):
    P,_=path(d,3); A=[];B=[];N=[]
    for i,p in enumerate(P):
        a,b=P[max(0,i-1)],P[min(len(P)-1,i+1)]; l=math.dist(a,b) or 1; n=(-(b[1]-a[1])/l,(b[0]-a[0])/l); N.append(n)
        A.append((p[0]+n[0]*r,p[1]+n[1]*r)); B.append((p[0]-n[0]*r,p[1]-n[1]*r))
    return P,A,B
def smooth(rng,n,every):
    k=max(2,int(n/every)+2); v=[rng.gauss(0,1) for _ in range(k+1)]; o=[]
    for i in range(n):
        x=i/every; j=min(int(x),k-1); t=x-int(x); t=t*t*(3-2*t); o.append(v[j]*(1-t)+v[j+1]*t)
    return o
# ---------- one drawing
class Pen:
    fid=0
    def __init__(s,gp,drawing,mats,ox,oy,scale,seed,boil,opt):
        s.d=drawing;s.m=mats;s.o=(ox,oy,scale);s.seed=seed;s.boil=boil;s.k=0;s.T=[];s.buf=[];s.opt=opt
    def push(s,f): s.T.append(f)
    def pop(s): s.T.pop()
    def tf(s,p):
        for f in reversed(s.T): p=f(p)
        return p
    def _r(s,b=False): return random.Random(f'{s.seed}/{s.k}/{s.boil if b else "x"}')
    def raw(s,P,mat,rad,op,cyc=False): s.buf.append((P,mat,rad,op,cyc))
    def fill(s,d,col,off=(1.6,1.4),paper=True,loose=1):
        col=getattr(s,'cmap',{}).get(col,col); P,_=path(d); P=[s.tf(p) for p in P]; s.k+=1
        if paper: s.raw(P,'paper#',[.1]*len(P),[1]*len(P),True)
        if s.opt.get('line_only') or not col: return
        r=s._r(); w=smooth(r,len(P),9); v=smooth(r,len(P),9); r2=s._r(True); jx,jy=r2.gauss(0,.3)*loose,r2.gauss(0,.3)*loose
        s.raw([(p[0]+off[0]+w[i]*.7*loose+jx,p[1]+off[1]+v[i]*.7*loose+jy) for i,p in enumerate(P)],'F'+col,[.1]*len(P),[1]*len(P),True)
    def line(s,d,w=1.7,col='ink',wob=.45,over=2.2,split=True,taper=.35,op=1,mat=None):
        col=getattr(s,'cmap',{}).get(col,col); w*=getattr(s,'wk',1)*s.opt.get('ws',1); bo=s.opt.get('boil',1)
        P,cl=path(d); P=[s.tf(p) for p in P]; runs=[]
        if cl: P=P+[P[0]]
        if split and len(P)>6:
            cut=[0]
            for i in range(2,len(P)-2):
                a=math.atan2(P[i][1]-P[i-2][1],P[i][0]-P[i-2][0]); b=math.atan2(P[i+2][1]-P[i][1],P[i+2][0]-P[i][0])
                if abs((b-a+math.pi)%(2*math.pi)-math.pi)>.75 and i-cut[-1]>3: cut.append(i)
            cut.append(len(P)-1); runs=[P[a:b+1] for a,b in zip(cut,cut[1:]) if b>a]
        else: runs=[P]
        for R in runs:
            s.k+=1; r=s._r(); rb=s._r(True); n=len(R)
            if n<2: continue
            if over and n>4:
                def ext(a,b,e): l=math.dist(a,b) or 1; return (a[0]+(a[0]-b[0])/l*e,a[1]+(a[1]-b[1])/l*e)
                R=[ext(R[0],R[1],over*r.uniform(.2,1))]+R+[ext(R[-1],R[-2],over*r.uniform(.2,1))]; n+=2
            X,Y,W=smooth(r,n,8),smooth(r,n,8),smooth(r,n,7); bx,by=smooth(rb,n,7),smooth(rb,n,7)
            if cl and not split:   # a closed line must meet itself
                m=max(1,n//4)
                for v in (X,Y,W,bx,by):
                    for i in range(n-m,n): u=(i-(n-m)+1)/m; v[i]=v[i]*(1-u)+v[0]*u
            Q=[(p[0]+X[i]*wob+bx[i]*.22*bo,p[1]+Y[i]*wob+by[i]*.22*bo) for i,p in enumerate(R)]
            rad=[]
            for i in range(n):
                t=i/(n-1); e=1 if cl and not split and taper>.9 else min(1,(t/.12)**.6 if t<.12 else 1,((1-t)/.2)**.7 if t>.8 else 1)
                rad.append(max(.18,1.2*w*(taper+(1-taper)*e)*(1+.17*W[i])))
            s.raw(Q,mat or 'L'+col,rad,[op]*n)
    def hatch(s,d,ang=-58,gap=5,w=.9,col='ink',clip=None,op=1,jit=.9,inset=1.5):
        """parallel pencil strokes clipped to a shape (clip: extra test on untransformed points)"""
        if s.opt.get('line_only'): col='ink'; w*=.75
        P,_=path(d); a=math.radians(ang); c,k=math.cos(a),math.sin(a)
        R=[(p[0]*c+p[1]*k,-p[0]*k+p[1]*c) for p in P]; lo,hi=min(q[1] for q in R),max(q[1] for q in R)
        r=random.Random(f'{s.seed}/h{s.k}'); y=lo+gap*.6
        while y<hi:
            xs=sorted(p[0]+(y-p[1])*(q[0]-p[0])/(q[1]-p[1]) for p,q in zip(R,R[1:]+R[:1]) if (p[1]>y)!=(q[1]>y))
            for x0,x1 in zip(xs[::2],xs[1::2]):
                x0+=inset+r.random()*2; x1-=inset+r.random()*2; run=[]; n=max(2,int((x1-x0)/2.4))
                if x1-x0<2.5: continue
                for i in range(n+1):
                    x=x0+(x1-x0)*i/n; q=(x*c-y*k,x*k+y*c)
                    if not clip or clip(q): run.append(q)
                if len(run)>1: s.line((run,False),w,col,wob=.3,over=0,split=False,taper=.45,op=op)
            y+=gap*(1+r.uniform(-.22,.22)*jit)
# ---------- timing and the crayon hand
EASE=dict(o=lambda u:1-(1-u)**3,i=lambda u:u**2.6,s=lambda u:u*u*(3-2*u),l=lambda u:u,b=lambda u:1+2.4*(u-1)**3+1.4*(u-1)**2,h=lambda u:0 if u<1 else 1)
def kf(t,*pts):
    for a,b in zip(pts,pts[1:]):
        if t<=b[0]: return a[1]+(b[1]-a[1])*EASE[b[2]]((t-a[0])/(b[0]-a[0]))
    return pts[-1][1]
S=lambda t,n=1,p=0:math.sin(2*math.pi*(n*t+p))
C=lambda x,y,rx,ry=None:ell(x,y,rx,ry)
class K:
    """crayon hand on top of Pen; every call takes a fixed seed slot so drawings only flicker, never jump"""
    def __init__(s,pen): s.p=pen; s.n=0
    def slot(s): s.n+=1; s.p.k=s.n*40
    def at(s,f): s.p.push(f); return s
    def __enter__(s): return s
    def __exit__(s,*a): s.p.pop()
    def shape(s,d,col,edge=2.1,tooth=1):
        s.slot(); p=s.p; P,_=path(d); p.fill((P,True),col,off=(0,0),paper=False,loose=min(1,edge/2)**2)
        p.k=s.n*40+5; p.line((P,True),edge,col,wob=min(.55,edge*.3),over=0,split=False,taper=.95)
        g=p.opt.get('grain',.62)
        if tooth and g:
            T=[p.tf(q) for q in P]; ys=[q[1] for q in T]; r=p.opt.get('gr',7); y=min(ys)+r*.8; still=p.opt.get('still'); row=0
            while y<max(ys)-r*.4:  # calm mode: grain is pinned to the shape and never redrawn
                xs=sorted(a[0]+(y-a[1])*(b[0]-a[0])/(b[1]-a[1]) for a,b in zip(T,T[1:]+T[:1]) if (a[1]>y)!=(b[1]>y)); row+=1
                rg=random.Random(f'{s.n}/{row}/{0 if still else p.boil}')
                for x0,x1 in zip(xs[::2],xs[1::2]):
                    x0+=2;x1-=2
                    while x1-x0>6:
                        e=min(x1,x0+rg.uniform(18,46)); ld=rg.uniform(4,170); rr=rg.uniform(-3,3); m=int((e-x0)/6)+1
                        p.raw([(x0-ld,y+rr),(x0-.05,y+rr)]+[(x0+(e-x0)*i/m,y+rr) for i in range(m+1)],'tooth',[r]*(m+3),[0,0]+[g*tooth]*(m+1)); x0=e+rg.uniform(0,5)
                y+=r*(1.55+.5*random.Random(f'{s.n}{row}').random())
    def mark(s,d,w=2,col='ink',taper=.7,wob=.4,op=1): s.slot(); s.p.line(d,w,col,wob=wob,over=0,split=False,taper=taper,op=op)
    def marks(s,L,w=1.5,col='ink',taper=.55):
        for d in L: s.mark(d,w,col,taper)
def blink(t,*at):
    """quick shut, slower open"""
    for a in at:
        d=(t-a)*48
        if 0<=d<4.5: return (.55,1,1,.45,0)[int(d)]
    return 0
