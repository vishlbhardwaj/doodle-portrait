"""Photo -> portrait.json: a measured first draft of the drawing.
The face is straightened, turned to the front in 3D and laid on the 200 x 200 drawing box
(eyes on y=107, chin on y=185, middle x=102), so a unit in the photo is a unit in the drawing."""
import json, math, os, sys
import numpy as np, cv2
HERE=os.path.dirname(os.path.abspath(__file__)); MODELS=os.path.join(HERE,'..','assets','models')
EYE_Y,CHIN_Y,CX=107.,185.,102.; PX=5; X0,Y0,X1,Y1=-30,-45,234,212   # aligned picture covers this part of the box
OVAL=[10,338,297,332,284,251,389,356,454,323,361,288,397,365,379,378,400,377,152,148,176,149,150,136,172,58,132,93,234,127,162,21,54,103,67,109]
EYES=dict(l=(33,133,159,145,468),r=(362,263,386,374,473)); BROW=dict(l=([70,63,105,66,107],[46,53,52,65,55]),r=([336,296,334,293,300],[285,295,282,283,276]))
# typical values: the median of a small mixed set of measured portraits; used only to say what is unusual about this one
AVERAGE=dict(eye_gap=43.0,eye_width=18.5,nose_length=34.0,nose_width=30.7,mouth_width=34.5,jaw_width=78.0,cheek_width=97.0,brow_height=15.8,chin_length=32.0)
unhex=lambda h:np.array([int(h[i:i+2],16) for i in (1,3,5)],float)
hexof=lambda c:'#%02X%02X%02X'%tuple(int(max(0,min(255,round(v)))) for v in c)
def lab(c): return cv2.cvtColor(np.uint8([[c]]),cv2.COLOR_RGB2LAB)[0,0].astype(float)
def unlab(l): return cv2.cvtColor(np.uint8([[np.clip(l,0,255)]]),cv2.COLOR_LAB2RGB)[0,0].astype(float)
def shade(c,dl,sat=1.):
    l=lab(c); l[0]+=dl*2.55; l[1:]=128+(l[1:]-128)*sat; return unlab(l)
def load(path,side=2000):
    from PIL import Image, ImageOps
    im=ImageOps.exif_transpose(Image.open(path)).convert('RGB'); s=side/max(im.size)
    if s<1: im=im.resize((round(im.width*s),round(im.height*s)),Image.LANCZOS)
    return np.array(im)
def landmarks(img,face,out):
    import mediapipe as mp
    from mediapipe.tasks.python import vision, BaseOptions
    o=vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path=f'{MODELS}/face_landmarker.task'),num_faces=8,output_face_blendshapes=True,output_facial_transformation_matrixes=True,min_face_detection_confidence=.3)
    with vision.FaceLandmarker.create_from_options(o) as L:
        H_,W_=img.shape[:2]; tries=[(0,0,W_,H_,0),(0,0,W_,H_,.35),(0,0,W_,H_,1.)]
        for z in (.6,.36): e=int(z*max(H_,W_)); tries+=[(x,y,e,e,0) for y in range(0,max(1,H_-e//3),e//2) for x in range(0,max(1,W_-e//3),e//2)]
        F=[]
        for x,y,w,h,pad in tries:   # whole picture, then with room around it (face fills the frame), then in tiles (small face)
            q=img[y:y+h,x:x+w]; g=int(max(q.shape[:2])*pad); J=cv2.copyMakeBorder(q,g,g,g,g,cv2.BORDER_REPLICATE) if g else q; z=max(1,900/max(J.shape[:2])); J=cv2.resize(J,None,fx=z,fy=z) if z>1 else J; jh,jw=J.shape[:2]
            r=L.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=np.ascontiguousarray(J)))
            F+=[(np.array([(q.x*jw/z-g+x,q.y*jh/z-g+y,q.z*jw/z) for q in f]),{b.category_name:b.score for b in bs},np.array(m)) for f,bs,m in zip(r.face_landmarks,r.face_blendshapes,r.facial_transformation_matrixes)]
            if F and (w==W_ or (x,y)==tries[-1][:2]): break
        if not F: raise SystemExit('NO FACE FOUND. Ask for a clearer photo: one face, both eyes visible, not a full profile.')
    G=[]
    for f in sorted(F,key=lambda f:-np.ptp(f[0][:,1])):   # tiles overlap: keep each face once
        if all(np.linalg.norm(f[0][1,:2]-g[0][1,:2])>.5*np.ptp(g[0][:,1]) for g in G): G.append(f)
    F=G
    F.sort(key=lambda f:-np.ptp(f[0][:,1])); 
    if len(F)>1:
        v=img.copy()
        for i,f in enumerate(F): a,c=f[0][:,:2].min(0).astype(int),f[0][:,:2].max(0).astype(int); t=max(2,img.shape[1]//500); cv2.rectangle(v,tuple(map(int,a)),tuple(map(int,c)),(255,0,90),t); cv2.putText(v,str(i),(int(a[0]),int(a[1])-6),0,max(.8,img.shape[1]/900),(255,0,90),t+1)
        cv2.imwrite(f'{out}/faces.png',v[...,::-1]); print(f'{len(F)} faces found, numbered in {out}/faces.png')
        if face is None and np.ptp(F[1][0][:,1])>.6*np.ptp(F[0][0][:,1]): raise SystemExit(f'WHICH PERSON? Open {out}/faces.png, find the one who is meant and add --face N. If nobody there fits, ask the user; do not guess.')
    face=face or 0
    if face>=len(F): raise SystemExit(f'There is no face {face}: this photo has {len(F)}, numbered from 0.')
    return F[face]
def segment(img):
    """hair 1, body skin 2, face skin 3, clothes 4, accessories 5: soft masks the size of img"""
    import mediapipe as mp
    from mediapipe.tasks.python import vision, BaseOptions
    o=vision.ImageSegmenterOptions(base_options=BaseOptions(model_asset_path=f'{MODELS}/selfie_multiclass_256x256.tflite'),output_confidence_masks=True)
    with vision.ImageSegmenter.create_from_options(o) as g: r=g.segment(mp.Image(image_format=mp.ImageFormat.SRGB,data=np.ascontiguousarray(img)))
    return [cv2.resize(np.squeeze(m.numpy_view()),img.shape[1::-1],interpolation=cv2.INTER_CUBIC) for m in r.confidence_masks]
def front(P,M):
    """undo the head's turn: rotate the 3D points back by the measured pose"""
    R=M[:3,:3]/np.cbrt(np.linalg.det(M[:3,:3])); Q=P*[1,-1,-1]; Q=(Q-Q.mean(0))@R; ang=(math.degrees(math.atan2(R[0,2],R[2,2])),math.degrees(math.asin(-max(-1,min(1,R[1,2])))),math.degrees(math.atan2(R[1,0],R[1,1])))
    return Q*[1,-1,-1],ang
def curve(P,tol=.6,dec=1):
    """closed points -> smooth SVG path"""
    P=cv2.approxPolyDP(np.float32(P).reshape(-1,1,2),tol,True)[:,0]; n=len(P)
    if n<4: return None
    f=lambda v:f'{v:.{dec}f}'; d=f'M{f(P[0][0])} {f(P[0][1])}'
    for i in range(n):
        a,b,c,e=P[i-1],P[i],P[(i+1)%n],P[(i+2)%n]; L_=np.linalg.norm(c-b); lim=lambda t:t*min(1,.34*L_/max(np.linalg.norm(t),1e-6)); u,v=b+lim((c-a)/6),c-lim((e-b)/6); d+=f' C{f(u[0])} {f(u[1])} {f(v[0])} {f(v[1])} {f(c[0])} {f(c[1])}'
    return d+' Z'
def regions(mask,least=60,tol=.6,most=6):
    C,_=cv2.findContours(mask.astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); C=[c for c in C if cv2.contourArea(c)>least*PX*PX]; C.sort(key=lambda c:-cv2.contourArea(c))
    return [d for d in (curve(c[:,0]/PX+[X0,Y0],tol) for c in C[:most]) if d]
def smooth(mask,r):
    k=int(r*PX)*2+1; return cv2.GaussianBlur(mask.astype(np.float32),(k,k),0)>.5
def thin(mask,r):
    """the crayon edge adds about this much back"""
    k=int(r*PX)*2+1; return cv2.erode(mask.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k)))>0
def strokes(rgb,mask,want=26,seed=4):
    """follow how the hair really falls: walk along the photo's own strand direction, dark and light strokes apart"""
    L=cv2.cvtColor(rgb,cv2.COLOR_RGB2LAB)[...,0].astype(np.float32); g=cv2.GaussianBlur(L,(0,0),1.2*PX/2)
    gx,gy=cv2.Sobel(g,5,1,0,ksize=5),cv2.Sobel(g,5,0,1,ksize=5); b=lambda a:cv2.GaussianBlur(a,(0,0),3*PX)
    xx,yy,xy=b(gx*gx),b(gy*gy),b(gx*gy); ang=.5*np.arctan2(2*xy,xx-yy)+math.pi/2; coh=np.sqrt((xx-yy)**2+4*xy**2)/(xx+yy+1e-3)
    ins=cv2.erode(mask.astype(np.uint8),np.ones((int(3.4*PX),)*2))>0; ys,xs=np.nonzero(ins)
    if len(xs)<200: return [],[],0
    tone=cv2.GaussianBlur(L,(0,0),1.6*PX)-cv2.GaussianBlur(L,(0,0),9*PX); rg=np.random.default_rng(seed); S=[]; ok=lambda x,y:0<=int(y)<ins.shape[0] and 0<=int(x)<ins.shape[1] and ins[int(y),int(x)]
    for i in rg.permutation(len(xs))[:900]:
        side=[]
        for sg in (1,-1):
            x,y=float(xs[i]),float(ys[i]); a=ang[ys[i],xs[i]]+(0 if sg>0 else math.pi); Q=[]
            for _ in range(int(19*PX/4)):
                q=ang[int(y),int(x)]; q+=math.pi*round((a-q)/math.pi); a=a+.6*(q-a); x+=4*math.cos(a); y+=4*math.sin(a)
                if not ok(x,y): break
                Q.append((x,y))
            side.append(Q)
        Q=side[1][::-1]+[(float(xs[i]),float(ys[i]))]+side[0]
        if len(Q)<9: continue
        T=np.mean([tone[int(y),int(x)] for x,y in Q]); S.append((abs(T)*(.4+coh[ys[i],xs[i]]),T>0,np.array(Q)))
    S.sort(key=lambda s:-s[0]); out=([],[]); used=[]
    for _,light,Q in S:
        m=Q[::3]
        if any(np.min(np.linalg.norm(m[:,None]-u[None],axis=2))<5.4*PX for u in used): continue
        if len(out[int(light)])>=want//2+1: continue
        used.append(m); p=Q/PX+[X0,Y0]; a,c,e=p[0],p[len(p)//2],p[-1]; u,v=p[len(p)//3],p[2*len(p)//3]
        b1=(-5*a+18*u-9*v+2*e)/6; b2=(2*a-9*u+18*v-5*e)/6; out[int(light)].append('M%.1f %.1f C%.1f %.1f %.1f %.1f %.1f %.1f'%(*a,*b1,*b2,*e))
        if len(used)>=want: break
    return out[0],out[1],float(np.median(coh[ins]))
def pick(rgb,mask,lo=40,hi=80):
    """typical colour of an area, leaving out shadows and shine"""
    c=rgb[mask]
    if len(c)<40: return None
    y=c@[.3,.59,.11]; a,b=np.percentile(y,[lo,hi]); return np.median(c[(y>=a)&(y<=b)],0).astype(float)
def disc(shape,x,y,r): m=np.zeros(shape,np.uint8); cv2.circle(m,(int((x-X0)*PX),int((y-Y0)*PX)),int(r*PX),1,-1); return m>0
def skin_tone(c):
    """keep how light or dark the skin is; only take out grey, and the pink or orange cast of coloured light"""
    l=lab(c); ab=(l[1:]-128)*1.18; ab[0]=min(ab[0],.5*ab[0]+.5*ab[1]*.95) if ab[1]>0 else ab[0]; ab[0]=min(ab[0],max(.78*ab[1],15)); ab*=min(max(1,min(1.6,23/max(np.hypot(*ab),6))),40/max(np.hypot(*ab),1)); l[1:]=128+ab; return unlab(l)
def around(base):
    """the other face colours that follow from the skin"""
    deep=lab(base)[0]<140; return dict(skin=hexof(base),line=hexof(shade(base,-19 if deep else -21,1.12)),shade=hexof(shade(base,-9 if deep else -8,1.08)),blush=hexof(.9*shade(base,-3,1.2)+.1*np.array([232,105,95])))
def dome(face,top=None):
    """replace everything above the brows with an even, rounded crown; `top` is its highest point (default: where the tracing ended)"""
    import draw
    P=np.array(draw.path(face)[0]); q=5; M=np.zeros((1300,1300),np.uint8); g=lambda v:np.int32((np.asarray(v)+[30,45])*q); cv2.fillPoly(M,[g(P)],1); top=P[:,1].min() if top is None else top
    S=P[(P[:,1]>95)&(P[:,1]<125)]; S=S if len(S)>3 else P[P[:,1]>95]; half=(S[:,0].max()-S[:,0].min())/2-1; mid=(S[:,0].max()+S[:,0].min())/2; U=np.zeros_like(M)
    E=[(np.sign(math.cos(a))*abs(math.cos(a))**.86*half+mid,104-(104-top)*np.sign(math.sin(a))*abs(math.sin(a))**.94) for a in np.linspace(0,2*math.pi,200)]; cv2.fillPoly(U,[g(E)],1)
    U[g([0,104])[1]:]=0; M[:g([0,96])[1]]=0; M|=U; M=cv2.morphologyEx(M,cv2.MORPH_CLOSE,np.ones((25,25),np.uint8)); C,_=cv2.findContours(M,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); C=max(C,key=cv2.contourArea)[:,0]
    return curve(C/q-[30,45],.5)
def measure(photo,out,face=None,name=''):
    os.makedirs(out,exist_ok=True); img=load(photo); P,bs,M=landmarks(img,face,out); F,(yaw,pitch,roll)=front(P,M); warn=[]
    if np.ptp(P[:,1])<180: warn.append(f'the face is only {int(np.ptp(P[:,1]))} px tall: small features and colours are guesses'+(', ask for a closer photo before going on' if np.ptp(P[:,1])<90 else ''))
    if abs(yaw)>25: warn.append(f'head turned {abs(yaw):.0f} degrees: hair and widths are guesses and the outline panel cannot be used to judge them. Ask for a front photo if one is easy to get; otherwise go on, start the hair from a template (hair command)')
    if abs(pitch)>25: warn.append('camera well above or below the face: check forehead and chin by eye')
    eye=(F[468,:2]+F[473,:2])/2; k=(CHIN_Y-EYE_Y)/(F[152,1]-eye[1]); B=(F[:,:2]-eye)*k+[CX,EYE_Y]
    gap=max(0,B[14,1]-B[13,1]); jaw=bs.get('jawOpen',0)
    if gap>2.5:   # an open mouth drops the chin: close it, then refit eye-to-chin
        low=B[:,1]>B[14,1]-.1; drop=.75*gap; B[low,1]-=drop; k2=(CHIN_Y-EYE_Y)/(B[152,1]-EYE_Y); B=(B-[CX,EYE_Y])*k2+[CX,EYE_Y]
    mid=(B[234,0]+B[454,0])/2; B[:,0]+=(CX-mid)*.5
    keep=[i for i in range(468) if P[i,1]<P[13,1]]; A,_,_,_=np.linalg.lstsq(np.c_[P[keep,:2],np.ones(len(keep))],B[keep],rcond=None)
    T=np.float32((A.T)); T=np.float32([[T[0,0]*PX,T[0,1]*PX,(T[0,2]-X0)*PX],[T[1,0]*PX,T[1,1]*PX,(T[1,2]-Y0)*PX]]); size=((X1-X0)*PX,(Y1-Y0)*PX)
    al=cv2.warpAffine(img,T,size,flags=cv2.INTER_AREA,borderMode=cv2.BORDER_CONSTANT,borderValue=(255,255,255)); inside=cv2.warpAffine(np.ones(img.shape[:2],np.uint8),T,size)>0
    seg=segment(al); lab_=np.argmax(np.stack(seg),0); lab_[~inside]=0; sh=lab_.shape; al_h=al
    top=(~inside[:, int((CX-X0)*PX)]).nonzero()[0]; hair=lab_==1
    if hair[inside.argmax(0).clip(0,sh[0]-1),np.arange(sh[1])].sum()>25*PX: warn.append('the photo cuts off the top of the hair: finish the outline by hand')
    p=lambda i:B[i]; r1=lambda v:round(float(v),1); f={}
    # ---- features
    E={}
    for s,(a,b,u,d,c) in EYES.items():
        w=abs(B[b,0]-B[a,0])/2; h=(B[d,1]-B[u,1])/2; out_,inn=(a,b) if s=='l' else (b,a)
        E[s]=dict(x=r1((B[a,0]+B[b,0])/2),y=r1((B[u,1]+B[d,1])/2),w=r1(np.clip(w*.92,6.8,10.5)),h=r1(np.clip(h*1.4+.6,4.8,7.2)),tilt=r1(np.clip((B[inn,1]-B[out_,1]),-3,4)),open=r1(h))
    f['eyes']=E
    f['brows']={s:dict(pts=[[r1(v) for v in (B[a]+B[b])/2] for a,b in zip(*BROW[s])],thick=r1(np.clip(np.mean([abs(B[b,1]-B[a,1]) for a,b in zip(*BROW[s])])*.78,1.7,3.5))) for s in 'lr'}
    for s,o in (('l','r'),('r','l')):   # half way to mirrored: light and lens make one side look odd, a real difference still shows
        f['brows'][s]['pts']=[[r1(a[0]),r1(a[1])] for a in f['brows'][s]['pts']]
    Lp,Rp=np.array(f['brows']['l']['pts']),np.array(f['brows']['r']['pts']); mir=lambda q:(q*[-1,1]+[2*CX,0])[::-1]; L2,R2=.6*Lp+.4*mir(Rp),.6*Rp+.4*mir(Lp); f['brows']['l']['pts']=np.round(L2,1).tolist(); f['brows']['r']['pts']=np.round(R2,1).tolist()
    for q in ('w','h','y'): a,b_=E['l'][q],E['r'][q]; E['l'][q],E['r'][q]=r1(.65*a+.35*b_),r1(.65*b_+.35*a)
    f['nose']=dict(x=r1(B[2,0]*.6+CX*.4),top=r1(B[168,1]+3),base=r1(B[2,1]+.5),w=r1(np.clip(abs(B[358,0]-B[129,0])/2*.73,9,14)))
    smile=(bs.get('mouthSmileLeft',0)+bs.get('mouthSmileRight',0))/2; teeth=gap>1.6; W=abs(B[291,0]-B[61,0])/2
    my=(B[13,1]+B[14,1])/2; wide=W if smile>.45 else W*1.36; rest=W*(1-.27*min(1,smile/.9)) if smile>.2 else W
    f['mouth']=dict(x=r1((B[61,0]+B[291,0])/2*.5+CX*.5),y=r1(min(my+(1.5 if teeth else 0),168)),closed=r1(np.clip(rest,12,20)),grin=r1(np.clip(wide,18,27)),upper=r1(np.clip(B[13,1]-B[0,1],1.5,6)),lower=r1(np.clip(B[17,1]-B[14,1],2.5,8)))
    O=B[OVAL].copy(); u=np.clip((O[:,1]-B[2,1])/(CHIN_Y-B[2,1]),0,1); O[:,0]=CX+(O[:,0]-CX)*(1-.075*np.sin(math.pi*u)**1.5)   # the landmarks run outside the visible jaw
    f['mouth']['open']=r1(np.clip(3.5+1.1*gap,8,12)); f['ears']=dict(y=r1((EYE_Y+B[2,1])/2-2),h=r1(np.clip((B[2,1]-EYE_Y)*.5,13,18)),w=8,left=r1(B[234,0]+1),right=r1(B[454,0]-1),show=[True,True])
    if abs(yaw)>12:   # both halves of a turned face made to agree
        n_=len(O); O=np.array([(O[i]+(O[-i%n_]*[-1,1]+[2*CX,0]))/2 for i in range(n_)])
    face_m=np.zeros(sh,np.uint8); cv2.fillPoly(face_m,[np.int32((O-[X0,Y0])*PX)],1); face_m=face_m>0
    yy=np.arange(sh[0])[:,None]/PX+Y0; xx=np.arange(sh[1])[None]/PX+X0
    skin_=(lab_==3)|(lab_==2)
    if abs(yaw)>12:   # turned head: slide the hair back over the middle of the face
        z=(((lab_==1)|(lab_==3))&(yy>50)&(yy<100)).any(0).nonzero()[0]
        if len(z): dx=int(np.clip((CX-X0)*PX-(z.min()+z.max())/2,-34*PX,34*PX)*.85); hair=np.roll(hair,dx,1); al_h=np.roll(al,dx,1); skin_=np.roll(lab_==3,dx,1)
    scalp=skin_&(np.abs(xx-CX)<58)&((yy<70)|((yy<112)&(xx>O[:,0].min()-1)&(xx<O[:,0].max()+1)))   # forehead or bald crown above the landmarks
    skull=np.zeros(sh,np.uint8); C,_=cv2.findContours(thin(smooth(face_m|scalp,4),1.9).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); C=max(C,key=cv2.contourArea); cv2.drawContours(skull,[C],-1,1,-1); f['face']=curve(C[:,0]/PX+[X0,Y0],.5); face_m=skull>0
    # ---- ears: how far the skin really reaches past the face at ear height
    bare=((lab_==3)|(lab_==2))&~(skull>0)&(yy>EYE_Y-6)&(yy<B[2,1]+2) if abs(yaw)<=12 else np.zeros(sh,bool)
    for s_,key in ((-1,'left'),(1,'right')):
        ex=(B[234,0] if s_<0 else B[454,0]); z=bare&((xx<ex+4)&(xx>ex-16) if s_<0 else (xx>ex-4)&(xx<ex+16)); w_=z.any(0).nonzero()[0]
        if z.sum()>30*PX*PX: tip=(w_.min() if s_<0 else w_.max())/PX+X0; f['ears'][key]=r1(tip-s_*6.5); f['ears']['found']=True
    # ---- colours
    def cheeks(a,b_,lo,hi): ch=(lab_==3)&(yy>a)&(yy<b_)&(np.abs(xx-CX)>17)&(np.abs(xx-CX)<43.5); return [pick(al,ch&(xx<CX),lo,hi),pick(al,ch&(xx>=CX),lo,hi)]
    two=cheeks(112,148,30,60); up=cheeks(116,B[2,1]-2,30,60); L_=lambda c:lab(c)[0]/2.55
    # a beard or red jaw darkens BOTH cheeks low down while the skin above is evenly lit: only then read the upper cheek. Side light changes one cheek, and must not trigger this
    if all(c is not None for c in two+up) and abs(L_(up[0])-L_(up[1]))<8 and min(L_(u)-L_(t) for u,t in zip(up,two))>7.5: two=up
    two=sorted([c for c in two if c is not None],key=lambda c:-lab(c)[0])
    # middle tones of both cheeks, never the shine; if one cheek is in deep shadow, the lit one a touch deeper
    skin=pick(al,face_m,30,60) if not two else two[0] if len(two)<2 else .6*two[0]+.4*two[1] if lab(two[0])[0]-lab(two[1])[0]<64 else shade(two[0],-3)
    base=skin_tone(skin); deep=lab(base)[0]<140
    lipm=np.zeros(sh,np.uint8); cv2.fillPoly(lipm,[np.int32((B[[61,185,40,39,37,0,267,269,270,409,291,375,321,405,314,17,84,181,91,146]]-[X0,Y0])*PX)],1); inn=np.zeros(sh,np.uint8); cv2.fillPoly(inn,[np.int32((B[[78,191,80,81,82,13,312,311,310,415,308,324,318,402,317,14,87,178,88,95]]-[X0,Y0])*PX)],1); lip=pick(al,(lipm>0)&(inn==0),30,80)
    if lip is None: lip=shade(base,-14,1.5)
    lip=.6*lip+.4*shade(base,-12,1.55)
    c=lambda i:pick(al,disc(sh,*B[i],1.9),25,75); iris=np.mean([c(468),c(473)],0); L=lab(iris); L[0]=max(L[0],78); L[1:]=128+(L[1:]-128)*1.7
    dim=L[0]<=80; iris=unlab(L); iris=.35*iris+.65*np.array([94,66,50]) if dim and lab(np.mean([c(468),c(473)],0))[0]<72 else iris
    col=dict(**around(base),lip=hexof(lip),mouth=hexof(shade(lip,-30,1.1)),iris=hexof(iris))
    # ---- hair
    beardish=hair&face_m&(yy>B[2,1]-3); head=hair&~beardish&(yy<Y1-2); head=smooth(head,1.3); n,cc,st,_=cv2.connectedComponentsWithStats(head.astype(np.uint8)); head=np.isin(cc,[i for i in range(1,n) if st[i,4]>90*PX*PX])
    k_=int(7*PX)|1; full=cv2.morphologyEx(cv2.copyMakeBorder(head.astype(np.uint8),k_,k_,k_,k_,cv2.BORDER_CONSTANT),cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k_,k_)))[k_:-k_,k_:-k_]>0; head|=full&(yy<62)&(skull==0)   # close nicks along the top
    area=head.sum()/PX**2; H=dict(kind='none')
    if area>250:
        whole=np.zeros(sh,np.uint8); C,_=cv2.findContours(head.astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); cv2.drawContours(whole,C,-1,1,-1); hug=(yy<EYE_Y+8)&cv2.dilate(face_m.astype(np.uint8),np.ones((int(5*PX),)*2)).astype(bool)
        back=thin(smooth((whole>0)|((face_m|hug)&(yy>35)&(yy<EYE_Y)),1.2),1.4)
        cut=int((CX-X0)*PX); low=np.nonzero(head.any(1))[0].max()/PX+Y0
        if low>150:   # long hair also hangs behind the neck
            for q in range(int((EYE_Y-Y0)*PX),min(sh[0],int((min(low,200)-Y0)*PX))):
                z=np.nonzero(head[q])[0]
                if len(z) and z[0]<cut-20*PX and z[-1]>cut+20*PX: whole[q,z[0]:z[-1]]=1
            back=thin(smooth(back|(whole>0),1.2),1.4)
        soft=thin(smooth(head,2.2),.8); fl,fr=soft.copy(),soft.copy(); fl[:,cut+2*PX:]=0; fr[:,:cut-2*PX]=0
        hc=pick(al_h,head,30,70); hp=al_h[head]; y_=hp@[.3,.59,.11]; q=lambda a:np.median(hp[np.abs(y_-np.percentile(y_,a))<=4],0).astype(float); bL=max(lab(hc)[0],52); u=lab(hc); u[0]=bL; u[1:]=128+(u[1:]-128)*1.3+[1,2]; hb=unlab(u); dk,lt=lab(q(10)),lab(q(90)); dk[0]=min(dk[0],bL-24); dk[0]=max(dk[0],22); lt[0]=np.clip(lt[0],bL+26,bL+62); lt[1:]=.5*lt[1:]+.5*(128+(lab(hb)[1:]-128)*1.25)
        for c_ in (u,dk,lt):   # natural hair is never faintly green or lilac, that is the light; strong (dyed) colours stay
            t=c_[1:]-128
            if np.hypot(*t)<15: a_=max(t[0],1); c_[1:]=128+np.array([a_,max(t[1],a_*1.2)])
        hb=unlab(u); dark,light,coh=strokes(al_h,head)
        H=dict(kind='traced',length='long' if low>175 else 'chin' if low>145 else 'short',back=regions(back,most=1),front=regions(fl)+regions(fr),dark=dark,light=light)
        col.update(hair=hexof(hb),hair_dark=hexof(unlab(dk)),hair_light=hexof(unlab(lt)))
        for i,s in ((0,-1),(1,1)):
            ex=B[234,0]-3 if s<0 else B[454,0]+3; z=disc(sh,ex,f['ears']['y'],6)&~face_m; f['ears']['show'][i]=bool((head&z).sum()<.75*z.sum())
    else: col.update(hair='#3A2B25',hair_dark='#241A17',hair_light='#6B5248'); f['face']=dome(f['face'])   # a bald crown is the silhouette, so keep it even
    bc=[pick(al,cv2.dilate(np.uint8(disc(sh,*((B[a]+B[b])/2),1.4)),None)>0,3,22) for s in 'lr' for a,b in list(zip(*BROW[s]))[1:4]]; br=np.median([b for b in bc if b is not None],0); bl=lab(br); hl=lab(unhex(col['hair'])); bl=bl if bl[0]<=hl[0]+12 or H['kind']=='none' else .35*bl+.65*hl; bl[0]=np.clip(bl[0],40,lab(base)[0]-38 if not deep else lab(base)[0]-30); col['brow']=hexof(unlab(bl))
    # ---- beard: is the jaw darker or greyer than the cheeks?
    jm=face_m&(yy>B[2,1]+4)&(lipm==0)&cv2.erode(face_m.astype(np.uint8),np.ones((int(4*PX),)*2)).astype(bool); jc=pick(al,jm,20,70); dl=(lab(skin)[0]-lab(jc)[0])/2.55; share=beardish.sum()/max(1,jm.sum())
    kind='full' if share>.35 else 'none'; bcol=pick(al,beardish if share>.1 else jm,10,60); bcol=hexof(bcol) if bcol is not None else col['hair']
    f['beard']=dict(kind=kind,color=bcol)
    ch_=lambda c:np.hypot(*(lab(c)[1:]-128))
    if kind=='none' and dl>20 and ch_(jc)<.75*ch_(skin): warn.append('the jaw is much darker and less coloured than the cheeks: very likely a dark beard. LOOK, set beard.kind and beard.color, then check smile and teeth, which a beard confuses')
    elif kind=='none' and (dl<-7 or (dl<13 and ch_(jc)<.68*ch_(skin))): warn.append('the jaw is paler or greyer than the cheeks: LOOK for a white or grey beard and set beard.kind; then check brow colour, smile and teeth, which a beard confuses')
    elif kind=='none' and dl>13: warn.append('the jaw is darker than the cheeks: LOOK at the photo. If you see facial hair set beard.kind; if it is only shadow, ignore this')
    # ---- neck and clothes
    nm=(lab_==2)&(yy>188)&(yy<198); nw=np.ptp(np.nonzero(nm.any(0))[0])/PX/2 if nm.any() else 0; nw=nw if 15<nw<34 else abs(B[288,0]-B[58,0])*.29
    cl=(lab_==4)&(np.abs(xx-CX)>24); cl=cl if cl.sum()>2000 else lab_==4; cc=[]
    if cl.sum()>400:
        z=np.float32(al[cl]); z=z[np.random.default_rng(1).permutation(len(z))[:6000]]; _,lb,ct=cv2.kmeans(z,3,None,(3,20,1),2,cv2.KMEANS_PP_CENTERS); o=np.argsort(-np.bincount(lb[:,0],minlength=3)); cc=[hexof(ct[i]) for i in o]
    f['neck']=r1(np.clip(nw,18,28.5)); f['clothes']=dict(kind='tee',color=cc[0] if cc else '#3C4A63',seen=cc)
    f['glasses']=dict(kind='none',color='#231E1D',weight=1.2,w=17,h=12); f['extras']=[]
    # ---- what makes this face this face
    d=lambda a,b:float(np.linalg.norm(B[a]-B[b])); mw=2*f['mouth']['closed']
    got=dict(eye_gap=d(468,473),eye_width=(d(33,133)+d(362,263))/2,nose_length=B[2,1]-B[168,1],nose_width=d(129,358),mouth_width=mw,jaw_width=d(172,397),cheek_width=d(234,454),brow_height=EYE_Y-(B[105,1]+B[334,1])/2,chin_length=B[152,1]-B[14,1])
    note=[]
    for a,v in got.items():
        z=v/AVERAGE[a]-1
        if abs(yaw)>12 and a in('eye_gap','eye_width','nose_width','jaw_width','cheek_width'): continue   # widths from a turned head are not to be trusted
        if abs(z)>.07 and a!='mouth_width': note.append(f"{a.replace('_',' ')} {'larger' if z>0 else 'smaller'} than average by {abs(z)*100:.0f}%")
    grin=.85 if teeth and smile>.35 else .1 if smile>.3 else 0; f['mouth']['rest']=1.2 if grin!=.1 else 3.4
    J=dict(name=name,photo=os.path.abspath(photo),story='glance' if grin>.6 else 'hello' if grin else 'thought',smile=grin,teeth=bool(teeth and smile>.35),colors=col,**f,hair=H,measured=dict(turn=r1(yaw),pitch=r1(pitch),smiling=round(smile,2),teeth=bool(teeth),jaw_minus_cheek=r1(dl),distinctive=note,numbers={a:r1(v) for a,v in got.items()}),warnings=warn)
    json.dump(J,open(f'{out}/portrait.json','w'),indent=1); cv2.imwrite(f'{out}/aligned.png',al[...,::-1]); cv2.imwrite(f'{out}/parts.png',np.uint8(lab_))
    # ---- picture to look at: straightened photo with the box's grid and what was traced
    v=al.copy(); 
    for g in range(-20,240,20):
        a=int((g-X0)*PX); b=int((g-Y0)*PX); cv2.line(v,(a,0),(a,sh[0]),(255,255,255),1); cv2.putText(v,str(g),(a+3,14),0,.45,(255,60,60),1); 
        if b<sh[0]: cv2.line(v,(0,b),(sh[1],b),(255,255,255),1); cv2.putText(v,str(g),(3,b-3),0,.45,(255,60,60),1)
    C,_=cv2.findContours(head.astype(np.uint8),cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE); cv2.drawContours(v,C,-1,(255,0,200),2); cv2.polylines(v,[np.int32((O-[X0,Y0])*PX)],True,(0,220,255),2)
    for i in (468,473,2,168,61,291,152,13,14): cv2.circle(v,tuple(np.int32((B[i]-[X0,Y0])*PX)),4,(0,255,0),-1)
    cv2.imwrite(f'{out}/measured.png',v[...,::-1]); return J
