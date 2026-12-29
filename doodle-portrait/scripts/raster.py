"""Crayon renderer without Blender: numpy + OpenCV. Same strokes, same wax grain idea as the Blender materials."""
import numpy as np, cv2
SS=2   # drawn at twice the size, then reduced
def noise(seed,cells,size=1024):
    g=np.random.default_rng(seed); n=np.zeros((size,size),np.float32)
    for c,a in cells: k=size//c+2; n+=a*cv2.resize(g.standard_normal((k,k)).astype(np.float32),(size,size),interpolation=cv2.INTER_LINEAR if c>2 else cv2.INTER_NEAREST)
    return (n-n.mean())/n.std()
rgb=lambda h:np.array([int(h[i:i+2],16) for i in (1,3,5)],np.float32)
def paint(buf,colors,size,units,scale,bg='#FFFFFF',dy=0):
    """buf: strokes in box units -> RGB picture; units = how many units the picture is wide"""
    N=size*SS; q=N/units*scale; I=np.empty((N,N,3),np.float32); I[:]=rgb(bg); z=max(1,round(N/2880)); 
    G=paint.g.setdefault(z,(noise(3,((2*z,.3),(4*z,.5),(8*z,.2))),noise(21,((3*z,.3),(6*z,.5),(12*z,.2))))); cov=((1.75,3.2),(-1.45,3.2))
    for P,mat,rad,op,cyc in buf:
        X=(np.asarray(P,np.float32)-[100,100+dy])*q+N/2; tooth=mat=='tooth'
        fill=mat[0]=='F'; col=rgb(bg) if tooth or mat=='paper#' else rgb(colors.get(mat[1:],mat[1:]))
        R=np.asarray(rad,np.float32)*q; m=2 if fill else R.max()+2; a=np.maximum(np.floor(X.min(0)-m),0).astype(int); b=np.minimum(np.ceil(X.max(0)+m),N).astype(int)
        if (b<=a).any(): continue
        w,h=b-a; V=X-a
        if fill:
            M=np.zeros((h,w),np.uint8); cv2.fillPoly(M,[np.int32(np.round(V*16))],255,cv2.LINE_8,4); M=cv2.morphologyEx(cv2.copyMakeBorder(M,4,4,4,4,cv2.BORDER_CONSTANT),cv2.MORPH_CLOSE,np.ones((5,5),np.uint8)); C,_=cv2.findContours(M,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); cv2.drawContours(M,C,-1,255,-1); A=(M[4:-4,4:-4]>0).astype(np.float32)   # where an outline crosses itself, fill it solid
        else:
            Y=np.full((h,w),9,np.float32); W=np.int32(np.round(V*16)); o=np.asarray(op,np.float32)
            vis=[i for i in range(len(W)-1) if max(o[i],o[i+1])>0]
            if not vis: continue
            for lev,val in ((1,.93),(.86,.76),(.66,.5),(.36,.2)):
                for i in vis: cv2.line(Y,tuple(map(int,W[i])),tuple(map(int,W[i+1])),val,max(1,int(round((R[i]+R[i+1])*lev))),cv2.LINE_8,4)
            c,k=cov[tooth]; g=G[tooth]; ox,oy=(len(P)*37)%200,(len(P)*61)%200; g=np.take(np.take(g,np.arange(oy,oy+h)%1024,0),np.arange(ox,ox+w)%1024,1)
            A=np.clip((c-1.5*Y**2.6-g*.85)*k+.5,0,1)*(Y<2)*o.max()
        J=I[a[1]:b[1],a[0]:b[0]]; J+=(col-J)*A[...,None]
    return cv2.resize(I,(size,size),interpolation=cv2.INTER_AREA).clip(0,255).astype(np.uint8)
paint.g={}
