"""portrait.json -> strokes. One front-facing crayon character; every shape comes from the file, so edit the file, not this code.
t = 0..1 over a 4 second loop. The head never turns or tilts: life comes from eyes, brows, mouth and small nods."""
import json, math, os, sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
N=48; SCALE=.9; UNITS=480; DY=-6; CALM=dict(grain=.2,still=1,boil=.7,gr=6)
FIX=dict(ink='#1C1A1F',white='#FBF7EF',teeth='#FBF6EE',lash='#33231F',name='#363942')
lum=lambda h:sum(int(h[i:i+2],16)*w for i,w in ((1,.3),(3,.59),(5,.11)))
def mix(a,b,u): return '#'+''.join('%02X'%round(int(a[i:i+2],16)*(1-u)+int(b[i:i+2],16)*u) for i in (1,3,5))
tint=lambda c,u:mix(c,'#FFFFFF' if u>0 else '#0A0810',abs(u))
contrast=lambda c:tint(c,.24) if lum(c)<95 else tint(c,-.26)     # a drawn line that shows on this colour
onwhite=lambda c:mix(c,'#8FA6BD',.3) if lum(c)>232 else c          # white clothes would vanish on white paper
# ---------- one small readable story per loop. look_x -1..1 (right +), look_y -1..1 (up +), brow_l/brow_r 0..1, smile = change from the resting smile, skew 0..1 lifts one corner, nod 0..1, blink times
REST=[(0,0),(1,0,'l')]
STORIES=dict(
 glance=dict(look_x=[(0,0),(.1,0,'l'),(.17,-1,'s'),(.34,-1,'l'),(.43,1,'s'),(.62,1,'l'),(.7,0,'s'),(1,0,'l')],brow_l=[(0,0),(.36,0,'l'),(.44,.3,'s'),(.6,.3,'l'),(.72,0,'s'),(1,0,'l')],brow_r=[(0,0),(.36,0,'l'),(.44,.8,'s'),(.6,.8,'l'),(.72,0,'s'),(1,0,'l')],blink=[.36,.82]),
 thought=dict(look_x=[(0,0),(.07,0,'l'),(.17,.8,'s'),(.4,.8,'l'),(.48,0,'s'),(1,0,'l')],look_y=[(0,0),(.07,0,'l'),(.17,1,'s'),(.4,1,'l'),(.48,0,'s'),(1,0,'l')],brow_l=[(0,0),(.07,0,'l'),(.17,.3,'s'),(.4,.3,'l'),(.5,.55,'s'),(.74,.55,'l'),(.95,0,'s'),(1,0,'l')],brow_r=[(0,0),(.07,0,'l'),(.17,1,'s'),(.4,1,'l'),(.5,.55,'s'),(.74,.55,'l'),(.95,0,'s'),(1,0,'l')],smile=[(0,0),(.4,0,'l'),(.54,.4,'s'),(.74,.4,'l'),(.97,0,'s'),(1,0,'l')],nod=[(0,0),(.4,0,'l'),(.46,1,'o'),(.56,0,'s'),(1,0,'l')],blink=[.045,.27]),
 smirk=dict(look_x=[(0,0),(.1,0,'l'),(.19,1,'s'),(.38,1,'l'),(.47,0,'s'),(1,0,'l')],brow_l=[(0,0),(.5,0,'l'),(.62,.15,'s'),(.8,.15,'l'),(.97,0,'s'),(1,0,'l')],brow_r=[(0,0),(.5,0,'l'),(.62,1,'s'),(.8,1,'l'),(.97,0,'s'),(1,0,'l')],skew=[(0,0),(.5,0,'l'),(.62,1,'s'),(.8,1,'l'),(.97,0,'s'),(1,0,'l')],blink=[.42,.88]),
 hello=dict(brow_l=[(0,0),(.16,0,'l'),(.23,1,'o'),(.33,1,'l'),(.45,.25,'s'),(.8,.25,'l'),(.95,0,'s'),(1,0,'l')],smile=[(0,0),(.16,0,'l'),(.3,.35,'s'),(.72,.35,'l'),(.97,0,'s'),(1,0,'l')],nod=[(0,0),(.16,0,'l'),(.22,1,'o'),(.3,0,'s'),(.34,.7,'o'),(.42,0,'s'),(1,0,'l')],blink=[.1,.6]),
 calm=dict(look_x=[(0,0),(.4,0,'l'),(.48,.45,'s'),(.66,.45,'l'),(.75,0,'s'),(1,0,'l')],smile=[(0,0),(.15,0,'l'),(.35,.14,'s'),(.75,.14,'l'),(1,0,'s')],blink=[.12,.38,.78]))
STORIES['hello']['brow_r']=STORIES['hello']['brow_l']
def act(J,t):
    s=J.get('story','glance'); s=STORIES[s] if isinstance(s,str) else s; g=lambda k:kf(t,*s.get(k,REST)); a={k:g(k) for k in ('look_x','look_y','brow_l','brow_r','smile','skew','nod')}; a['blink']=blink(t,*s.get('blink',[.3,.8])); return a
# ---------- parts
def eye(k,e,shut,lx,ly,side,iris,lashes):
    n=k.n; x,y,w,h=e['x'],e['y'],e['w'],e['h']; hood=e.get('hood',.08); T=e.get('tilt',0); hh=h*(1-.85*shut); a,b=(y-T*.5,y+T*.5) if side<0 else (y+T*.5,y-T*.5); q=y-hh*(1-hood)
    if shut<.7:
        k.shape(f'M{x-w} {a} C{x-w*.55} {q-1} {x+w*.55} {q-1} {x+w} {b} C{x+w*.5} {y+hh*.95} {x-w*.5} {y+hh*.95} {x-w} {a} Z','teeth',.6,0)
        r=min(h*.74,hh*.86); X,Y=x+lx,y+ly-.3; k.shape(C(X,Y,h*.72,r),iris,.6,0); k.shape(C(X,Y,h*.4,min(h*.4,r)),'ink',.5,0); k.shape(C(X-h*.24,Y-h*.26,h*.17),'white',.4,0)
        k.n=n+5; k.mark(f'M{x-w-1} {a+.4} C{x-w*.55} {q-1.4} {x+w*.55} {q-1.4} {x+w+1} {b+.4}',1.8+.9*lashes,'lash',.6)
    else: k.n=n+5; k.mark(f'M{x-w-.5} {y-.5} C{x-w*.4} {y+3} {x+w*.4} {y+3} {x+w+.5} {y-.5}',1.9+.6*lashes,'lash',.75)
    if lashes:
        o=x+side*w; oy=(a if side<0 else b) if shut<.7 else y; k.marks([f'M{o-side*1.5} {oy-.6} L{o+side*3.6*lashes} {oy-3.6*lashes*(1-1.4*shut)}',f'M{o-side*4} {oy-2.4*(1-shut)} L{o-side*.6} {oy-5.2*(1-1.5*shut)}'][:1+(lashes>.6)],1.4,'lash',.4)
    k.n=n+11
def nose(k,v):
    x,yt,yb,w,tip=v['x'],v['top'],v['base'],v['w'],v.get('tip',1.15)
    k.shape(f'M{x-3.4} {yt} C{x-3} {yt+(yb-yt)*.5} {x-w*.55} {yb-9} {x-w*.8} {yb-3} C{x-w*.5} {yb} {x-w*.2} {yb-1} {x-1} {yb-6} C{x-1.4} {yb-16} {x-1.6} {yt+8} {x-3.4} {yt} Z','shade',1,.3)
    k.mark(f'M{x-w*.42} {yb+.6} C{x-w*.2} {yb+3.4*tip} {x+w*.2} {yb+3.4*tip} {x+w*.42} {yb+.6}',1.7,'line',.6)
    k.marks([f'M{x-w*.86} {yb-6} C{x-w*1.16} {yb-2} {x-w*.96} {yb+1.4} {x-w*.6} {yb+.4}',f'M{x+w*.86} {yb-6} C{x+w*1.16} {yb-2} {x+w*.96} {yb+1.4} {x+w*.6} {yb+.4}'],1.6,'line',.6)
def mouth(k,v,g,skew,lift=0):
    """one mouth for every state: it stretches from closed to grin, it is never swapped"""
    n=k.n; g=max(0,min(1.06,g)); m=lambda a,b:a+(b-a)*g; x,y=v['x'],v['y']; W=m(v['closed'],v['grin']); rest=v.get('rest',1.2)+3.6*min(g,.4)+lift; op=v.get('open',11.5); up,lo=v.get('upper',3),v.get('lower',5); sk=4.2*skew
    c=m(y-rest,y-7); tp=m(y+1.2+rest*.5,y-3.2); bt=m(y+1.9+rest*.5,y+op); lb=m(y+1.4+lo+rest*.4,y+op+lo*.45-1.4); ut=m(y+1-up,tp-up*.35); L=x-W-.1*sk; Rr=x+W+.6*sk; cr=c-sk
    k.shape(f'M{L+1} {c+.4} C{x-W*.5} {ut-.4} {x-W*.2} {ut-1} {x} {ut+.6} C{x+W*.2} {ut-1} {x+W*.5} {ut-.4-.4*sk} {Rr-1} {cr+.4} C{x+W*.72} {lb-1-.4*sk} {x+W*.36} {lb} {x} {lb} C{x-W*.36} {lb} {x-W*.72} {lb-1} {L+1} {c+.4} Z','lip',.9,.2)
    # closed: the lower edge runs just under the upper one, so shut lips are a line and not a hole; grin: it drops to bt
    y1=lambda q:m((q+tp)/2+1,bt-4-(.5*sk if q==cr else 0)); y2=lambda q:m((q+3*tp)/4+1.3,bt); mid=m((c+cr)/8+.75*tp+1.3,bt); a1,a2=m(.75,.82),m(.375,.42)
    k.shape(f'M{L} {c} C{x-W*.5} {tp} {x+W*.5} {tp-.3*sk} {Rr} {cr} C{x+W*a1} {y1(cr)} {x+W*a2} {y2(cr)} {x} {mid} C{x-W*a2} {y2(c)} {x-W*a1} {y1(c)} {L} {c} Z','mouth',m(.6,1.1),0)
    k.n=n+2
    if g>.14: q=min(1,(g-.14)/.86); a=c+1.6; e=tp+1.2; h=e+(op-3)*.95*q; k.shape(f'M{x-W*.88} {a} C{x-W*.45} {e+.4} {x+W*.45} {e+.4} {x+W*.88} {a} C{x+W*.7} {a+(h-a)*.85} {x+W*.36} {h} {x} {h} C{x-W*.36} {h} {x-W*.7} {a+(h-a)*.85} {x-W*.88} {a} Z','teeth',.6*q+.1,0)
    k.n=n+3
def beard(k,J):
    v=J.get('beard',{}); kind=v.get('kind','none')
    if kind=='none': return
    c=v['color']; M=J['mouth']; x,y,W=M['x'],M['y'],M['closed']; base=J['nose']['base']; P,_=path(J['face']); L,R=min(p[0] for p in P),max(p[0] for p in P); g=v.get('drop',dict(full=5,short=1.5,stubble=0).get(kind,0)); hairy=bool(J['hair'].get('front'))
    if kind in('full','short','stubble'):
        col=mix(c,J['colors']['skin'],.8) if kind=='stubble' else c; top=v.get('top',104 if hairy else 126); E=[p for p in P if p[1]>top]; l=sorted([p for p in E if p[0]<x],key=lambda p:p[1]); r=sorted([p for p in E if p[0]>=x],key=lambda p:-p[1]); jaw=[(x+(p[0]-x)*(1+.006*g),p[1]+g*max(0,(p[1]-150)/35)) for p in l+r]
        a=jaw[0]; b=jaw[-1]; ch=v.get('cheek',.5); q=(base+2)*(1-ch)+(y+4)*ch   # cheek line: 0 high on the cheek, 1 low along the jaw
        half=lambda o,E_:[(E_+o*-5.5,top+1),(E_+o*-7,(top+q)/2),(E_+o*-(10+3*ch),q-3),(x+o*(W+13),q+2),(x+o*(W+4),(q+y)/2+2),(x+o*(W*.72),base+5.5),(x+o*W*.3,base+4),(x,base+5.4)]
        rt=half(1,b[0]); lf=half(-1,a[0])[::-1]; inn=P_smooth(rt+lf[1:])[0]
        k.shape((jaw+inn,True),col,1.6,.8)
        if kind!='stubble':
            d,l_=contrast(c),tint(c,.2); r=random.Random(5); S_=[]
            for i in range(15 if kind=='full' else 9): u=(i+.5)/(15 if kind=='full' else 9)*2-1; X=x+u*(R-L)*.36; Y=172-22*u*u+r.uniform(-3,3)+g*.5; S_.append(f'M{X} {Y} C{X+u} {Y+3} {X+u} {Y+5} {X-u*2} {Y+8+g*.5}')
            k.marks(S_,1.3,mix(c,d,.6),.45); m_=mix(c,d,.22)   # moustache a shade apart, so it reads as its own shape
            k.shape(f'M{x} {base+5.5} C{x+W*.4} {base+3.6} {x+W*.9} {base+7} {x+W+3} {y+5} C{x+W*.7} {y+1} {x+W*.3} {y-2} {x} {y-1.4} C{x-W*.3} {y-2} {x-W*.7} {y+1} {x-W-3} {y+5} C{x-W*.9} {base+7} {x-W*.4} {base+3.6} {x} {base+5.5} Z',m_,1.2)
    if kind in('moustache','goatee'):
        k.shape(f'M{x} {base+5} C{x+W*.4} {base+3.6} {x+W*.9} {base+7} {x+W-.5} {y+.5} C{x+W*.6} {y-1.6} {x+W*.3} {y-2} {x} {y-1.4} C{x-W*.3} {y-2} {x-W*.6} {y-1.6} {x-W+.5} {y+.5} C{x-W*.9} {base+7} {x-W*.4} {base+3.6} {x} {base+5} Z',c,1.3)
    if kind=='goatee': k.shape(f'M{x-13} {y+9} C{x-6} {y+12} {x+6} {y+12} {x+13} {y+9} C{x+15} 178 {x+8} 188 {x} 188 C{x-8} 188 {x-15} 178 {x-13} {y+9} Z',c,1.5)
def glasses(k,J):
    v=J.get('glasses',{}); kind=v.get('kind','none')
    if kind=='none': return
    c,wd,w,h=v['color'],v.get('weight',1.2),v.get('w',17),v.get('h',12); dy=v.get('dy',1.5); E=J['eyes']; ear=J['ears']
    for s in 'lr':
        x,y=E[s]['x'],E[s]['y']+dy; o=-1 if s=='l' else 1
        d=dict(round=ell(x,y,w,h,-90,275),oval=ell(x,y,w,h,-90,275)).get(kind)
        if kind=='rect': d=f'M{x-w} {y-h*.86} C{x-w*.5} {y-h} {x+w*.5} {y-h} {x+w} {y-h*.86} C{x+w*1.08} {y} {x+w*.94} {y+h*.95} {x+w*.64} {y+h} C{x+w*.24} {y+h*1.08} {x-w*.24} {y+h*1.08} {x-w*.64} {y+h} C{x-w*.94} {y+h*.95} {x-w*1.08} {y} {x-w} {y-h*.86} Z'
        if kind=='aviator': d=f'M{x-w} {y-h*.8} L{x+w} {y-h*.8} C{x+w*1.05} {y+h*.3} {x+o*w*.3+w*.5} {y+h*1.15} {x+o*w*.2} {y+h*1.15} C{x+o*w*.2-w*.7} {y+h*1.15} {x-w*1.05} {y+h*.3} {x-w} {y-h*.8} Z'
        if kind=='cat': d=f'M{x-o*w} {y-h*.7} C{x} {y-h*.95} {x+o*w*.6} {y-h*1.05} {x+o*w*1.16} {y-h*1.15} C{x+o*w*1.1} {y+h*.4} {x+o*w*.6} {y+h} {x} {y+h} C{x-o*w*.7} {y+h} {x-o*w} {y+h*.3} {x-o*w} {y-h*.7} Z'
        if v.get('lens'): k.shape(d,v['lens'],.6,0)
        k.mark(d,wd,c,.97)
        if v.get('browline'): k.mark(f'M{x-w} {y-h*.86} C{x-w*.5} {y-h*1.04} {x+w*.5} {y-h*1.04} {x+w} {y-h*.86}',wd*1.7,c,.95)
        X=x+o*w; k.mark(f'M{X} {y-h*.4} L{(ear["left"] if o<0 else ear["right"])+o*1} {y-h*.45}',wd*1.2,c,.95)
        if v.get('glint',wd>=1): k.mark(f'M{x-w*.6} {y-h*.62} L{x-w*.72} {y-h*.2}',1.1,'white',.8)
    a,b=E['l']['x']+w,E['r']['x']-w; y=E['l']['y']+dy; m=(a+b)/2
    if b>a-1: k.mark(f'M{a-.6} {y-h*.3} C{m-2} {y-h*.62} {m+2} {y-h*.62} {b+.6} {y-h*.3}',wd*1.2,c,.95)
def stripes(k,c,outline):
    """vertical bands that stay inside the garment"""
    if not c.get('stripes'): return
    P,_=path(outline); w=c.get('stripe_width',13); n=k.n
    def top(x): Y=[a[1]+(x-a[0])*(b[1]-a[1])/(b[0]-a[0]) for a,b in zip(P,P[1:]+P[:1]) if (a[0]>x)!=(b[0]>x)]; return min(Y) if Y else None
    for i in range(-4,5):
        X=102+i*2*w; Q=[(x,top(x)) for x in [X-w/2+w*j/6 for j in range(7)] if 9<x<195]; Q=[q for q in Q if q[1]]
        if len(Q)>2: k.shape(([(x,y+1.6) for x,y in Q]+[(Q[-1][0],205.5),(Q[0][0],205.5)],True),onwhite(c['stripes']),1,.8)
def body(k,J):
    c=J['clothes']; col=onwhite(c['color']); ln=contrast(col); w=J['neck']; kind=c['kind']; x=102; X=lambda d,v:x+d*v
    k.shape(f'M{x-w} 138 L{x+w} 138 C{x+w} 160 {x+w+1} 172 {x+w+7} 185 L{x-w-7} 185 C{x-w-1} 172 {x-w} 160 {x-w} 138 Z','shade',1.8); k.shape(f'M{x-w} 140 L{x+w} 140 L{x+w} 164 C{x+w*.4} 178 {x-w*.4} 178 {x-w} 164 Z','line',1.5)
    if kind=='custom': return
    if kind=='tank':   # basketball vest, athletics vest: bare shoulders
        trim=c.get('trim'); k.shape('M14 208 C16 190 44 181 74 173 L130 173 C160 181 188 190 190 208 Z','skin',2.4); k.shape(f'M{x-w-7} 172 C{x-w*.6} 186 {x+w*.6} 186 {x+w+7} 172 L{x-w} 170 Z','skin',1.4)
        d=f'M{x-w-21} 180 L{x-w-8} 176.5 C{x-w*.7} 197 {x+w*.7} 197 {x+w+8} 176.5 L{x+w+21} 180 C{x+w+20} 192 {x+w+27} 201 {x+w+33} 208 L{x-w-33} 208 C{x-w-27} 201 {x-w-20} 192 {x-w-21} 180 Z'; k.shape(d,col,2); stripes(k,c,d); e=trim or ln
        k.marks([f'M{x-w-8} 177 C{x-w*.7} 197.5 {x+w*.7} 197.5 {x+w+8} 177',f'M{x-w-21} 181 C{x-w-20} 192 {x-w-27} 201 {x-w-32} 207',f'M{x+w+21} 181 C{x+w+20} 192 {x+w+27} 201 {x+w+32} 207'],2.2,e,.9); return
    if kind in('suit','shirt','blazer'):
        in_=onwhite(c.get('inner','#F4F6FA')); il=contrast(in_); jac=kind!='shirt'
        k.shape('M6 208 C12 187 46 179 72 170 L132 170 C158 179 192 187 198 208 Z',col,2.4)
        if kind=='blazer': k.shape(f'M{X(-1,w+6)} 171 C{x-w*.8} 188 {x+w*.8} 188 {X(1,w+6)} 171 L134 178 L118 208 L86 208 L70 178 Z',in_,2); k.mark(f'M{X(-1,w+5)} 172.5 C{x-w*.7} 189 {x+w*.7} 189 {X(1,w+5)} 172.5',2,il,.85)
        else:
            s=in_ if jac else col; sl=il if jac else ln
            if jac: k.shape(f'M{x-w-4} 166 L{x+w+4} 166 L124 208 L80 208 Z',s,1.6)
            deep=jac or not c.get('open',1); k.shape(f'M{x-w+2} 164 L{x+w-2} 164 L{x} {186 if deep else 197} Z','line',1.2)
            if not jac and c.get('inner') and not deep: k.shape(f'M{x-w*.62} 176 C{x-w*.3} 182 {x+w*.3} 182 {x+w*.62} 176 L{x} 198 Z',in_,1.2)
            if c.get('bow'): t=c['bow']; k.shape(f'M{x-2} 184 L{x-14} 178.5 L{x-14.5} 192 L{x-2} 187 Z',t,1.4); k.shape(f'M{x+2} 184 L{x+14} 178.5 L{x+14.5} 192 L{x+2} 187 Z',t,1.4); k.shape(C(x,185.5,3,3.4),contrast(t),1,0)
            if c.get('tie'): t=c['tie']; tl=contrast(t); k.shape(f'M{x-6.5} 184 L{x+6.5} 184 L{x+4} 194 L{x-4} 194 Z',t,1.3); k.shape(f'M{x-4} 194 L{x+4} 194 L{x+9} 207 L{x-9} 207 Z',t,1.3); k.mark(f'M{x-4.6} 194.4 L{x+4.6} 194.4',1.4,tl,.7)
            elif not jac: k.mark(f'M{x} 197 L{x} 207',1.5,sl,.7)
            for d in(-1,1): k.shape(f'M{X(d,w+1)} 160 L{X(d,w+7)} 172 L{X(d,18)} 197 L{X(d,3)} 185 L{X(d,w-2)} 170 Z',tint(s,.08) if not jac else s,1.5); k.marks([f'M{X(d,w-2)} 170 L{X(d,3)} 185 L{X(d,18)} 197',f'M{X(d,w+7)} 173 L{X(d,19)} 197'],1.4,sl,.7)
        if jac:
            for d in(-1,1): k.shape(f'M{X(d,w+8)} 171 L{X(d,62)} 187 L{X(d,49)} 192 L{X(d,54)} 198 L{X(d,26)} 208 L{X(d,14)} 208 Z',col,1.8); k.marks([f'M{X(d,w+8)} 174 L{X(d,15)} 207',f'M{X(d,61)} 188 L{X(d,49)} 192 L{X(d,54)} 199 L{X(d,28)} 207'],1.7,ln,.8)
        return
    if kind=='band':   # bandhgala, Nehru jacket, kurta, mandarin collar
        k.shape('M6 208 C12 187 46 180 74 173 L130 173 C158 180 192 187 198 208 Z',col,2.4); k.shape(f'M{x-w-3} 167 C{x-w*.5} 178 {x+w*.5} 178 {x+w+3} 167 L{x+w+5} 178 C{x+w*.5} 190 {x-w*.5} 190 {x-w-5} 178 Z',tint(col,.07 if lum(col)<130 else -.05),1.8)
        k.marks([f'M{x-w-5} 179 C{x-w*.5} 191 {x+w*.5} 191 {x+w+5} 179',f'M{x} 178 L{x} 207'],1.5,ln,.8); k.marks(['M38 192 C42 197 43 202 43 207','M166 192 C162 197 161 202 161 207'],1.6,ln,.6)
        for Y in (193,202): k.shape(C(x+3.4,Y,1.7),c.get('button',ln),.6,0)
        return
    dip=dict(tee=186,vneck=204,crew=183,hoodie=184,turtleneck=176).get(kind,186); a,b=x-w-5,x+w+5
    if kind=='vneck': k.shape(f'M8 208 C12 187 44 180 {a} 172 L{x} {dip} L{b} 172 C160 180 192 187 196 208 Z',col,2.4); stripes(k,c,f'M8 208 C12 187 44 180 {a} 172 L{x} {dip} L{b} 172 C160 180 192 187 196 208 Z'); k.shape(f'M{a+2} 170 L{b-2} 170 L{x} {dip-3} Z','shade',1.4); k.marks([f'M{a} 172 L{x} {dip} L{b} 172'],2.4,c.get('trim',ln),.9)
    elif kind=='turtleneck': k.shape(f'M8 208 C12 187 44 180 {a+2} 174 L{x-w-1} 164 C{x-w*.4} 172 {x+w*.4} 172 {x+w+1} 164 L{b-2} 174 C160 180 192 187 196 208 Z',col,2.4); k.marks([f'M{x-w} 176 C{x-w*.4} 183 {x+w*.4} 183 {x+w} 176'],1.7,ln,.8)
    else:
        k.shape(f'M8 208 C12 187 44 180 {a} 172 C{x-w*.6} {dip} {x+w*.6} {dip} {b} 172 C160 180 192 187 196 208 Z',col,2.4); stripes(k,c,f'M8 208 C12 187 44 180 {a} 172 C{x-w*.6} {dip} {x+w*.6} {dip} {b} 172 C160 180 192 187 196 208 Z'); k.mark(f'M{a} 173 C{x-w*.6} {dip+1.5} {x+w*.6} {dip+1.5} {b} 173',2.6,c.get('trim',ln),.9)
        if kind=='crew': k.mark(f'M{a-3} 175.5 C{x-w*.7} {dip+6} {x+w*.7} {dip+6} {b+3} 175.5',1.5,ln,.8)
        if kind=='hoodie':
            for d in(-1,1): k.shape(f'M{X(d,w+4)} 164 C{X(d,w+20)} 166 {X(d,w+22)} 184 {X(d,14)} 200 C{X(d,16)} 190 {X(d,w+2)} 180 {X(d,w+4)} 164 Z',tint(col,.07 if lum(col)<130 else -.05),1.8); k.mark(f'M{X(d,w+5)} 167 C{X(d,w+18)} 170 {X(d,w+18)} 184 {X(d,15)} 198',1.5,ln,.7); k.mark(f'M{X(d,10)} 194 L{X(d,11)} 207',1.7,onwhite(c.get('cord','#F4F1EA')),.8)
    k.marks(['M38 192 C42 197 43 202 43 207','M166 192 C162 197 161 202 161 207'],1.6,ln,.6)
def extras(k,J,layer,moves):
    for i,e in enumerate(J.get('extras',[])):
        if e.get('layer','top')!=layer: continue
        n=k.n; k.n=500+i*4
        with k.at(moves.get(e.get('move','head' if layer!='body' else 'body'),lambda p:p)):
            d=e['d']; d=ell(*d['ellipse']) if isinstance(d,dict) else d
            if e.get('type','shape')=='shape': k.shape(d,e['color'],e.get('edge',1.6),e.get('tooth',1))
            else: k.mark(d,e.get('width',1.6),e['color'],e.get('taper',.6))
        k.n=n
def brow(k,b,lift,col):
    P=[(p[0],p[1]-lift*(5 if i in(1,2) else 4)) for i,p in enumerate(b['pts'])]; k.mark(P_smooth(P),b.get('thick',2.2),col,.55)
def P_smooth(P):
    o=[]
    for i in range(len(P)-1):
        a,b,c,d=P[max(0,i-1)],P[i],P[i+1],P[min(len(P)-1,i+2)]
        for j in range(5): u=j/5; o.append(tuple(.5*(2*b[q]+(c[q]-a[q])*u+(2*a[q]-5*b[q]+4*c[q]-d[q])*u*u+(3*b[q]-a[q]-3*c[q]+d[q])*u**3) for q in(0,1)))
    return o+[P[-1]],False
def person(k,J,t):
    A=act(J,t); H=J['hair']; ear=J['ears']; nod=2.6*A['nod']-.7*A['look_y']+.5*S(t,1)
    u_=nod*HS; head=lambda p:(102+(p[0]-102)*HS,min(206.5,FOOT-LIFT+(p[1]-FOOT)*HS+u_*min(1,max(0,(206-p[1])/40)) if p[1]<=185 else FOOT-LIFT+(185-FOOT)*HS+(p[1]-185)*1.5+u_*max(0,(206-p[1])/40)))
    sway=lambda p:(p[0]+1.1*S(t,1,.1)*max(0,min(1.4,abs(p[1]-95)/60)),p[1]); hair_=lambda p:head(sway(p))
    still=dict(head=head,hair=hair_); F=k.at
    k.n=0
    with F(head):
        extras(k,J,'behind',{})
    for i,d in enumerate(H.get('back',[])):
        k.n=20+i
        with F(hair_): k.shape(d,mix(J['colors']['hair'],J['colors']['hair_dark'],.45),2.1)
    k.n=30; body(k,J); extras(k,J,'body',still); k.n=70
    with F(head):
        for x,on,s in((ear['left'],ear['show'][0],-1),(ear['right'],ear['show'][1],1)):
            k.n+=3
            if on: y,h,w=ear['y'],ear['h'],ear['w']; k.shape(C(x,y,w,h),'skin',1.8,0); k.shape(C(x,y,w*.82,h*.9),'skin',2.2,0); k.mark(f'M{x+s*2} {y-h*.55} C{x+s*5} {y-2} {x+s*3} {y+h*.35} {x} {y+h*.45}',1.5,'line')
        k.n=90; k.shape(J['face'],'skin',2.1,0); k.shape(J['face'],'skin',2.1)   # two coats, or gaps in the wax look like scratches
        E=J['eyes']; k.n=94
        for s,o in(('l',-1),('r',1)): k.shape(C(E[s]['x']+o*11,J['nose']['base']-1,7.5,5),'blush',1.6,.5)
        k.n=100; beard(k,J); extras(k,J,'skin',{}); k.n=140; g=J.get('smile',0)+A['smile']; sh=max(A['blink'],.17*max(0,min(1,g)),.2*A['skew'])
        for s,o in(('l',-1),('r',1)): e=E[s]; eye(k,e,sh,2.7*A['look_x']*e['w']/8.5,-1.8*A['look_y'],o,'iris',J.get('lashes',0))
        k.n=170; brow(k,J['brows']['l'],A['brow_l'],'brow'); brow(k,J['brows']['r'],A['brow_r'],'brow')
        k.n=180; nose(k,J['nose']); k.n=190; shy=not J.get('teeth',True); mouth(k,J['mouth'],min(g,.12) if shy else g,A['skew'],5*max(0,g-.12) if shy else 0); m=J['mouth']; k.mark(f'M{m["x"]-6.5} 176 C{m["x"]-2} 178 {m["x"]+3} 178 {m["x"]+7.5} 176',1.4,'shade' if J.get('beard',{}).get('kind','none') in('none','stubble','moustache') else J['beard']['color'],.6)
    k.n=200
    with F(hair_):
        for d in H.get('front',[]): k.shape(d,'hair',2.1)
        k.n=215; k.marks(H.get('dark',[]),H.get('width',1.55),'hair_dark',.5); k.n=260; k.marks(H.get('light',[]),H.get('width',1.55),'hair_light',.45)
    k.n=310; extras(k,J,'hair',dict(head=hair_,hair=hair_))
    with F(head): k.n=330; glasses(k,J)
    k.n=360; extras(k,J,'top',still)
HS,FOOT,LIFT=.88,178,16     # the head is drawn a little smaller than the box so tall hair fits
# ---------- one-line handwriting for the name
PENS=dict(a=(9.5,['M7.5 -8.6 C4 -11 .6 -8 .8 -4 C1 .6 5.6 .8 7.4 -4 L7.8 -9 C7.4 -4 7.6 -.6 9.2 -.4']),b=(9,['M1.4 -18 C1 -12 1 -6 1.2 -.4','M1.2 -5.4 C3 -10.4 8 -9.6 7.8 -4.8 C7.6 .4 3 1 1.2 -2']),c=(8,['M7 -8 C4 -11 .6 -8 .8 -4.2 C1 .4 5 .6 7.2 -1.8']),d=(9.6,['M7.2 -7.6 C4 -10.6 .6 -8 .8 -4 C1 .6 5.6 .6 7.2 -4','M7.8 -18 C7.2 -12 7 -5 8 -.2']),e=(8.4,['M1.2 -4.8 C4 -4.8 7.4 -6 6.8 -8.2 C6 -10.8 1 -9.8 .9 -4.6 C.8 .8 5 .6 7.6 -1.8']),g=(9.4,['M7.2 -8.2 C4 -10.8 .6 -8 .8 -4.4 C1 .2 5.6 .2 7.2 -4','M7.6 -9 C7.4 -3 8 3 6.4 5.4 C4.8 7.4 1.6 6.6 1 4.4']),i=(4.4,['M2 -9 C1.6 -6 1.6 -2 2.6 -.2','M2.4 -13.6 L2.8 -12.8']),k=(8.6,['M1.4 -18 C1 -12 1 -6 1.2 0','M7 -9.4 C5 -7 3 -5.4 1.4 -4.8 C4 -4.6 6 -2 8 0']),l=(4.6,['M2 -18 C1.4 -12 1.2 -5 1.8 -1.6 C2.2 -.2 3.2 -.2 4 -.8']),m=(13.6,['M1.2 -9.4 L1.4 0','M1.4 -5.4 C2.6 -10 6.4 -10.4 6.6 -6 L6.6 0','M6.6 -5.4 C7.8 -10 11.8 -10.4 12 -6 C12 -3 11.8 -.8 13 0']),n=(9.4,['M1.2 -9.4 L1.4 0','M1.4 -5.2 C2.8 -10 7.2 -10.6 7.4 -6 C7.4 -3 7.2 -.8 8.6 0']),o=(9,['M4.4 -9.4 C.6 -9 0 -.4 4.2 0 C8.6 0 8.8 -9.2 4.2 -9.4 C3.6 -9.4 3.4 -9 3.2 -8.6']),r=(7,['M1.2 -9.4 L1.4 0','M1.4 -5 C2.4 -8.6 4.2 -10 6.4 -9']),s=(7.4,['M6.2 -8.6 C3.8 -10.6 .8 -8.8 1.6 -6.6 C2.4 -4.6 6.4 -5 6.2 -2.4 C6 .4 2.4 .8 .6 -1.2']),t=(6.6,['M3 -15 C2.6 -10 2.4 -4 3 -1.4 C3.4 0 4.8 0 5.8 -.8','M.4 -10 L6 -10.6']),u=(9.6,['M1.2 -9.2 C.8 -4 1 .2 4 0 C6.4 -.2 7.2 -4 7.4 -9.2 C7.2 -5 7.4 -1 8.8 -.2']),
 S=(11,['M9.4 -15 C6.4 -18.6 1.4 -16.4 2.2 -12.6 C3 -8.6 9.8 -9.4 9.4 -4.4 C9 .6 3 1 .8 -2.4']),A=(12.6,['M.6 0 C2.6 -6 4.6 -12 6 -17 C7.6 -12 9.4 -6 11.6 0','M2.6 -5.8 C5 -6.4 7.6 -6.4 9.8 -6']),E=(10.4,['M8.8 -16.6 C6 -16.8 3.6 -16.6 1.6 -16.2 C1.4 -10 1.2 -5 1.4 -.4 C4 0 6.8 -.2 9.4 -.6','M1.6 -8.6 L7.8 -9']),M=(15,['M1 0 C1.6 -6 2.2 -12 2.8 -17 C4.6 -12 6.2 -8 7.4 -5 C8.8 -8.6 10.4 -12.6 12 -17 C12.4 -12 13 -6 13.8 0']),Z=(11.6,['M1.2 -16 C4.4 -16.6 7.6 -16.6 10 -16.2 C7 -10.6 3.6 -5 .8 -.4 C4 -.6 7.6 -.4 10.8 -.4']),D=(12.4,['M2 -16.8 C1.6 -11 1.6 -5 1.6 0','M.4 -16.4 C7 -18.6 11.8 -13.6 11.2 -8 C10.6 -2 6 .8 .8 -.2']))
PENS.update(f=(6.4,['M6.4 -16.4 C4 -18.6 2.8 -16 2.8 -12 C2.8 -7 2.6 -3 2.4 0','M.4 -9.6 L5.8 -10']),h=(9.4,['M1.4 -18 C1 -12 1 -6 1.2 0','M1.4 -5.2 C2.8 -10 7.2 -10.6 7.4 -6 C7.4 -3 7.2 -.8 8.6 0']),j=(4.8,['M2.8 -9 C2.8 -3 3.2 3 1.8 5.4 C.8 6.8 -.8 6.2 -1.2 5','M3 -13.6 L3.4 -12.8']),p=(9.2,['M1.2 -9.4 C1.4 -4 1.2 2 1.2 6.6','M1.4 -6 C3 -10.6 8 -9.8 7.9 -4.9 C7.8 .2 3.2 .8 1.4 -2']),q=(9.4,['M7.2 -8 C4 -10.8 .6 -8 .8 -4.2 C1 .4 5.6 .4 7.2 -4','M7.6 -9 C7.4 -3 7.4 3 7.6 6.6 L9.4 4.6']),v=(8.6,['M.8 -9.2 C2 -6 3 -3 4.2 -.2 C5.4 -3.4 6.6 -6.4 7.8 -9.4']),w=(12.6,['M.8 -9.2 C1.6 -6 2.4 -3 3.4 -.2 C4.6 -3 5.4 -5.4 6.2 -7.6 C7 -5 7.8 -2.6 8.8 -.2 C10 -3.4 11 -6.4 11.8 -9.4']),x=(8.6,['M1 -9.2 C3.4 -6 5.6 -3 7.8 -.2','M7.6 -9.4 C5.4 -6 3 -3 .8 0']),y=(8.8,['M1 -9.2 C1.6 -5.4 2.8 -2.6 4.4 -2','M7.8 -9.4 C6.6 -4 5 2 2.6 6 C1.8 7 .6 6.6 0 5.8']),z=(8.6,['M1 -9 C3.4 -9.4 5.4 -9.4 7.4 -9 C5.2 -6 3 -3 .8 -.4 C3.2 -.6 5.6 -.6 8 -.4']),
 B=(11,['M1.8 -16.8 C1.4 -11 1.4 -5 1.4 0','M.6 -16.2 C6 -18.4 9.6 -16 9 -12.8 C8.6 -10 5 -9.2 2 -9 C7 -9.6 10.6 -7.6 10 -4 C9.4 -.4 5 .6 .8 -.2']),C=(11.6,['M10.4 -13.8 C8 -18 2.4 -17 1.2 -10 C.2 -3 3.4 .4 7 0 C8.8 -.2 10 -1.4 10.8 -2.8']),F=(9.8,['M9 -16.6 C6.2 -16.8 3.8 -16.6 1.6 -16.2 C1.4 -10 1.2 -5 1.4 0','M1.6 -8.8 L7.4 -9.2']),G=(12.6,['M10.6 -14 C8 -18 2.4 -17 1.2 -10 C.2 -3 3.4 .4 7 0 C9.6 -.4 11 -3 11 -6.8 L6.6 -6.6']),H=(12.8,['M1.6 -17 C1.4 -11 1.4 -5 1.4 0','M10.8 -17 C10.6 -11 10.8 -5 11 0','M1.6 -8.6 L10.6 -9']),I=(5,['M2.4 -17 C2.2 -11 2.2 -5 2.4 0']),J=(9.4,['M7.4 -17 C7.6 -10 7.8 -4 6 -1.4 C4.4 .8 1.4 .4 .6 -2.4']),K=(11.4,['M1.6 -17 C1.4 -11 1.4 -5 1.4 0','M9.8 -16.8 C7 -13 4.2 -10.2 1.8 -8.4 C5 -7.4 7.8 -3.6 10.6 0']),L=(9.6,['M1.8 -17 C1.4 -11 1.2 -5 1.4 -.6 C4 0 6.6 -.2 9 -.6']),N=(13,['M1.4 0 C1.4 -6 1.4 -12 1.8 -17 C5 -11.4 8 -5.6 10.8 -.2 C11 -6 11 -11.6 11.2 -17']),O=(13.4,['M6.6 -17 C1.2 -16.6 -.2 -.6 6 0 C12.8 .2 13.2 -16.6 6.4 -17 C5.6 -17 5 -16.6 4.6 -16']),P=(10.6,['M1.8 -16.8 C1.4 -11 1.4 -5 1.4 0','M.6 -16.2 C6.6 -18.6 10.4 -15.8 9.8 -12 C9.2 -8.4 5 -7.4 1.8 -7.6']),Q=(13.4,['M6.6 -17 C1.2 -16.6 -.2 -.6 6 0 C12.8 .2 13.2 -16.6 6.4 -17','M7.6 -4.4 C9.2 -2.6 11 -.6 12.8 1.2']),R=(11.4,['M1.8 -16.8 C1.4 -11 1.4 -5 1.4 0','M.6 -16.2 C6.4 -18.6 10 -15.8 9.4 -12.2 C8.8 -9 5 -8.2 2 -8.2 C5.2 -7.4 7.8 -3.6 10.4 0']),T=(11,['M.6 -16.4 C4 -16.8 7.4 -16.8 10.6 -16.6','M5.6 -16.4 C5.4 -11 5.4 -5 5.6 0']),U=(12.4,['M1.4 -17 C1 -8 1.4 0 6 0 C10.4 0 10.8 -8 10.8 -17']),V=(11.6,['M.8 -17 C2.6 -11 4.2 -5 5.8 0 C7.4 -5.4 9.2 -11.4 11 -17']),W=(16.6,['M.8 -17 C2 -11 3.2 -5 4.6 -.2 C6 -5 7.2 -9 8.4 -12.6 C9.4 -8.6 10.6 -4.4 12 -.2 C13.4 -5.4 14.6 -11.4 15.8 -17']),X=(11.8,['M1 -17 C4.4 -11 7.6 -5.4 10.8 0','M10.6 -17 C7.4 -11 4 -5.4 .8 0']),Y=(11,['M.8 -17 C2.2 -13 3.6 -10.4 5.4 -8.6','M10.2 -17 C8.6 -13 7 -10.6 5.4 -8.6 C5.2 -5.6 5.2 -2.6 5.4 0']))
PENS.update({'-':(7,['M1.2 -5.2 L6 -5.5']),'.':(4,['M1.6 -.8 L2.2 -.4']),"'":(4,['M2.4 -17.4 L1.6 -13.8']),'&':(12,['M10.4 -.2 C7 -4 3.4 -9 3.6 -13 C4 -17.4 8.6 -16.6 8 -13 C7.4 -9.6 1 -8.4 1 -4 C1 1 7.6 1 9.8 -6'])})
for _i,_d in enumerate(('M4.6 -16 C.4 -15.6 0 -.4 4.4 0 C9 0 9 -16 4.4 -16','M1.4 -13 C2.8 -14 3.6 -15 4.2 -16.4 C4 -11 4 -5 4.2 0','M1 -12.6 C2 -17.4 8.4 -17 7.8 -12.4 C7.2 -8.4 3.6 -4 .8 -.4 C3.6 -.6 6.2 -.6 8.8 -.4','M1 -15 C4 -18 8.6 -16 7.6 -12 C7 -9.6 5 -9 3.4 -8.8 C7 -9 9.2 -6.6 8.2 -3 C7 .8 2.4 .8 .6 -2','M6.4 -16.4 C4.6 -12 2.6 -8.4 .6 -5 C3.4 -5.2 6.4 -5.4 9 -5.4 M6.6 -10 C6.4 -6 6.4 -3 6.4 0','M8 -16.4 L2.4 -16.2 C2 -13.6 1.8 -11.4 1.6 -9.4 C5 -11 8.8 -9 8.2 -4.8 C7.6 .6 2.6 .8 .8 -1.8','M7.4 -16 C3 -14 .8 -9 1 -5 C1.4 1 8 .8 8 -4.4 C8 -9 2.6 -9.4 1.2 -5','M.8 -16 C3.4 -16.4 6 -16.4 8.4 -16 C6 -11 4.2 -5.6 3 0','M7.4 -14.4 C5.8 -17.6 1.6 -16.6 1.8 -13 C2 -9.6 8 -8.4 8 -4 C7.8 .8 1 .8 1 -3.8 C1 -8 7.6 -9.4 7.4 -14.4','M7.8 -11.6 C6.4 -7 1 -7.4 1.2 -12 C1.6 -17.6 7.8 -17 7.8 -11.6 C7.8 -7 7.2 -3 6.4 0')):
    PENS[str(_i)]=(9.6,['M'+p for p in _d.split('M') if p.strip()])
def signature(k,name,y=247,h=.64,x=102):
    """small crayon name; every letter sits a touch differently"""
    import unicodedata
    n=''.join(c for c in unicodedata.normalize('NFD',name) if not unicodedata.combining(c)); lost=[c for c in n if c!=' ' and c not in PENS]
    if lost: n=''.join(c for c in n if c not in lost)
    if not n.strip(): return
    width=lambda s:sum((PENS[c][0] if c!=' ' else 6)+3 for c in s); h=min(h,170/max(1,width(n))); r=random.Random(n); X=x-width(n)*h/2; k.n=700
    for c in n:
        if c==' ': X+=9*h; continue
        a,L=PENS[c]; dy,ro,sc=r.uniform(-.7,.7),r.uniform(-4,4),h*r.uniform(.95,1.06)
        with k.at(lambda p,X=X,dy=dy,ro=math.radians(ro),sc=sc:(X+sc*(p[0]*math.cos(ro)-p[1]*math.sin(ro)),y+dy+sc*(p[0]*math.sin(ro)+p[1]*math.cos(ro)))):
            for d in L: k.mark(d,.95,'name',.75,wob=.05)
        X+=(a+3)*h
# ---------- whole drawings
def strokes(J,t,f=0,name=True,at=(0,0)):
    p=Pen(None,None,None,0,0,1,J.get('name') or 'me',int(f//4)%4,CALM); k=K(p); person(k,J,t)
    if name and J.get('name'): signature(k,J['name'])
    return [([(a+at[0],b+at[1]) for a,b in q[0]],*q[1:]) for q in p.buf]
def palette(J): return {**FIX,**J['colors']}
def middle(J):
    """how far to move one person so figure and name sit in the middle of the page; the same for every drawing"""
    H=J['hair']; ys=[p[1] for d in [J['face'],*H.get('back',[]),*H.get('front',[])] for p in path(d)[0]]+[p[1] for e in J.get('extras',[]) if e.get('layer')!='body' for p in (ell(*e['d']['ellipse']) if isinstance(e['d'],dict) else path(e['d']))[0]]
    top=FOOT-LIFT+(min(ys)-FOOT)*HS; low=252 if J.get('name') else 209; return max(-45,min(25,100-(top+low)/2+6))
def sheet(Js,t,f=0,centre=True):
    """one person, or several in a grid; returns strokes with every colour written out, and how many units wide the picture is"""
    B=[]; n=len(Js); cols=1 if n==1 else 2 if n<=4 else 3; rows=-(-n//cols); G=262
    for i,J in enumerate(Js):
        r=i//cols; inrow=min(cols,n-r*cols); at=(0,middle(J) if centre else 0) if n==1 else ((i%cols-(inrow-1)/2)*G,(r-(rows-1)/2)*G+(-8 if any(j.get('name') for j in Js) else 0)); pal=palette(J)
        B+=[(P,m if m in('tooth','paper#') else m[0]+pal.get(m[1:],m[1:]),*z) for P,m,*z in strokes(J,t,f,True,(at[0]-2,at[1]))]
    return B,UNITS if n==1 else 540 if cols==2 else 800

# ---------- plain words when the file has a mistake in it
KINDS=dict(beard='none stubble short full moustache goatee',glasses='none round oval rect aviator cat',clothes='tee crew vneck turtleneck hoodie shirt suit blazer band tank custom')
def validate(J,where=''):
    bad=[]
    for f,ks in KINDS.items():
        v=J.get(f,{}).get('kind','none' if f!='clothes' else '?')
        if v not in ks.split(): bad.append(f'{f}.kind is "{v}"; use one of: {ks}')
    st=J.get('story')
    if isinstance(st,str) and st not in STORIES: bad.append(f'story is "{st}"; use one of: {" ".join(STORIES)}, or keyframes')
    if isinstance(st,dict):
        for q,v in st.items():
            if q not in ('look_x','look_y','brow_l','brow_r','smile','skew','nod','blink'): bad.append(f'story has no track "{q}"')
            elif q!='blink' and (v[0][0]!=0 or v[-1][0]!=1): bad.append(f'story.{q} must run from time 0 to time 1')
            elif q!='blink' and v[0][1]!=v[-1][1]: bad.append(f'story.{q} starts at {v[0][1]} and ends at {v[-1][1]}: the loop will jump')
    cols=[(f'colors.{a}',c) for a,c in J['colors'].items()]+[(f'{a}.{q}',c) for a in('beard','glasses','clothes') for q,c in J.get(a,{}).items() if q in('color','inner','tie','cord','lens','button','stripes','trim','bow')]+[(f'extras[{i}].color',e.get('color','')) for i,e in enumerate(J.get('extras',[]))]
    bad+=[f'{a} is "{c}"; write colours as #RRGGBB' for a,c in cols if not re.fullmatch('#[0-9A-Fa-f]{6}',str(c)) and not(a.startswith('extras') and c in J['colors'])]
    for i,e in enumerate(J.get('extras',[])):
        if e.get('layer','top') not in('behind','body','skin','hair','top'): bad.append(f'extras[{i}].layer "{e["layer"]}"; use behind body skin hair top')
    if bad: raise SystemExit(f'FIX {where}:\n  '+'\n  '.join(bad))
    import unicodedata
    n=''.join(c for c in unicodedata.normalize('NFD',J.get('name','')) if not unicodedata.combining(c)); lost=[c for c in n if c!=' ' and c not in PENS]
    if lost: print(f'NAME WARNING: only Latin letters can be handwritten; "{"".join(lost)}" will be missing. Ask how they spell the name in Latin letters.')
    return J
